"""Additive schema upgrades preserve existing demonstration records."""
from .db import connect
from .outreach import migrate_outreach


def migrate():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS verifications (
            opportunity TEXT PRIMARY KEY REFERENCES opportunities(id),
            facts TEXT NOT NULL, actor TEXT NOT NULL, created TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS acceptances (
            opportunity TEXT PRIMARY KEY REFERENCES opportunities(id),
            option TEXT NOT NULL REFERENCES options(id),
            evidence TEXT NOT NULL REFERENCES interactions(id), created TEXT NOT NULL)''')
        migrate_outreach(c)
        from .assurance import migrate as migrate_assurance
        from .crm import _schema
        migrate_assurance(c)
        _schema(c)
        c.execute("INSERT OR REPLACE INTO meta(key,value) VALUES ('schema','3')")
