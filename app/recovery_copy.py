"""Offline recovery of a synthetic office into a new, paused workspace."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import tempfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b'HVAC-OFFICE-1\0'


def cipher(password, salt):
    if not 18 <= len(password.strip()) <= 256:
        raise ValueError('Use an independent archive passphrase of 18 to 256 characters')
    key = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password.encode())
    return AESGCM(key)


def verify(c, tenant):
    marker = c.execute("SELECT value FROM meta WHERE key='office'").fetchone()
    if not marker or marker[0] != tenant:
        raise ValueError('Office identity mismatch')
    if c.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or c.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('Office integrity check failed')


def snapshot(c, tenant, password):
    if c.in_transaction:
        raise ValueError('Use a clean source connection for backup')
    salt, nonce = os.urandom(16), os.urandom(12)
    encryption = cipher(password, salt)
    with closing(sqlite3.connect(':memory:')) as copy:
        c.backup(copy)
        verify(copy, tenant)
        # Restore never resurrects a login, staged import, scheduled scan or draft approval.
        copy.execute('PRAGMA secure_delete=ON')
        copy.execute('DELETE FROM office_sessions')
        copy.execute('DELETE FROM office_users')
        copy.execute('DELETE FROM crm_stages')
        copy.execute('DELETE FROM review_inbox')
        copy.execute('UPDATE review_schedule SET enabled=0, failures=0, next_at=0')
        copy.execute("""UPDATE assurance_cases SET proposal=NULL,approval=NULL,
            status=CASE WHEN status IN ('APPROVED_FOR_SIMULATION','WAITING_FOR_REPLY')
                        THEN 'READY_FOR_REVIEW' ELSE status END""")
        copy.commit()
        copy.execute('VACUUM')
        verify(copy, tenant)
        encrypted = encryption.encrypt(nonce, copy.serialize(), MAGIC + tenant.encode())
    return MAGIC + salt + nonce + encrypted


def restore(data, tenant, password, destination, new_name):
    if destination.exists():
        raise FileExistsError('Choose a new recovery workspace')
    if not data.startswith(MAGIC) or len(data) < len(MAGIC)+44 or tenant == new_name:
        raise ValueError('Invalid archive or recovery destination')
    payload = memoryview(data)[len(MAGIC):]
    try:
        plaintext = cipher(password, bytes(payload[:16])).decrypt(
            bytes(payload[16:28]), bytes(payload[28:]), MAGIC + tenant.encode())
    except InvalidTag as exc:
        raise ValueError('Archive authentication failed') from exc
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix='restore-') as folder:
        staged = Path(folder)/'office.db'
        staged.write_bytes(plaintext)
        with closing(sqlite3.connect(staged)) as restored:
            verify(restored, tenant)
            restored.execute("UPDATE meta SET value=? WHERE key='office'", (new_name,))
            restored.execute("""INSERT INTO office_audit SELECT unixepoch(), 'system', ?, branch FROM review_schedule""",
                             ('Quarantined recovery from '+tenant,))
            restored.commit()
            verify(restored, new_name)
            restored.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        # Publish only a checked database, never reuse a previous destination.
        destination.mkdir(exist_ok=False)
        staged.rename(destination/'office.db')
