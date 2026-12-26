"""Create a NEW isolated fictional assurance database, never reset an existing one."""
import os
from pathlib import Path


def prepare():
    root=Path(__file__).resolve().parents[1]
    target=Path(os.environ.get('HVAC_DB','')).resolve()
    reserved={'demo.db','demo.backup.db','pre-isolation-fix.db','pre-isolation-backup.db','original-seed-snapshot.db'}
    if os.environ.get('HVAC_TEST')!='1' or not target.is_relative_to(root/'data') or target.exists() or target.suffix!='.db' or target.name in reserved or any(Path(str(target)+suffix).exists() for suffix in ('-wal','-shm')):
        raise RuntimeError('Select a NEW .db under project data/ with HVAC_TEST=1 before importing application modules')
    from .main import app
    import json
    batch=json.loads((root/'fixtures'/'assurance-valid.json').read_text(encoding='utf-8'))
    client=app.test_client();client.post('/api/session',json={'branch':'CLT','role':'owner','confirmed':True})
    preview=client.post('/api/crm/preview',json=batch)
    if preview.status_code!=200 or preview.json['errors']:raise RuntimeError(str(preview.json))
    committed=client.post('/api/crm/commit',json={'token':preview.json['token'],'confirmed':True,'approved':True})
    if committed.status_code!=200:raise RuntimeError(str(committed.json))
    scan=client.post('/api/assurance/scan',json={})
    if scan.status_code!=200:raise RuntimeError(str(scan.json))
    from . import codex_provider
    from .db import connect
    with connect() as c:codex_provider.mark_ready(c)
    print('Prepared fictional assurance database:',target)
    print('Imported',len(batch['records']),'records; cases',scan.json['cases_scanned'])


if __name__=='__main__':prepare()
