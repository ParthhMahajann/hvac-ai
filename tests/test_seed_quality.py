from app import db
from app import seed as seeder
from datetime import datetime,timedelta

def test_seed_linked_history(tmp_path,monkeypatch):
    path=tmp_path/'quality.db'
    monkeypatch.setattr(db,'DB',path);monkeypatch.setattr(seeder,'DB',path)
    seeder.seed()
    with db.connect() as c:
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        assert c.execute('SELECT count(*) FROM customers').fetchone()[0]>=1200
        assert c.execute('SELECT count(*) FROM payments').fetchone()[0]>=950
        assert c.execute('SELECT count(DISTINCT message) FROM interactions').fetchone()[0]==6000
        assert c.execute('SELECT count(DISTINCT transcript) FROM calls').fetchone()[0]==350
        assert not c.execute('SELECT j.id FROM jobs j JOIN customers u ON u.id=j.customer JOIN staff s ON s.id=j.tech WHERE u.branch<>s.branch OR j.service<>s.skill').fetchall()
        for branch in ('CLT','RDU'):
            assert c.execute("SELECT count(DISTINCT skill) FROM staff WHERE branch=? AND role='technician'",(branch,)).fetchone()[0]==3
        for invoice in c.execute('SELECT i.issued,j.start,j.status FROM invoices i JOIN jobs j ON j.id=i.job'):
            assert invoice['status']=='complete'
            assert datetime.fromisoformat(invoice['issued'])>=datetime.fromisoformat(invoice['start'])+timedelta(hours=2)
        assert not c.execute('SELECT j.id FROM jobs j JOIN opportunities q ON q.id=j.opportunity WHERE j.start<q.created').fetchall()
        assert not c.execute('SELECT p.id FROM payments p JOIN invoices i ON i.id=p.invoice WHERE p.created<i.issued').fetchall()
        assert not c.execute('SELECT r.id FROM reviews r JOIN jobs j ON j.id=r.job WHERE r.created<j.start OR r.customer<>j.customer').fetchall()
        assert c.execute("SELECT count(*) FROM payments WHERE kind='refund' AND amount<0").fetchone()[0]>0
        assert not c.execute("SELECT i.id FROM invoices i JOIN payments p ON p.invoice=i.id GROUP BY i.id HAVING sum(p.amount)<0 OR sum(p.amount)>i.total OR (i.status='paid' AND sum(p.amount)<>i.total)").fetchall()
        for staff in c.execute("SELECT id FROM staff WHERE role='technician'"):
            jobs=c.execute("SELECT * FROM jobs WHERE tech=? ORDER BY start",(staff['id'],)).fetchall()
            for a,b in zip(jobs,jobs[1:]):assert datetime.fromisoformat(a['start'])+timedelta(minutes=a['duration']+30)<=datetime.fromisoformat(b['start'])
        assert db.one(c,"SELECT status FROM opportunities WHERE id='Q0000'")['status']=='open'
        assert [r[0] for r in c.execute("SELECT amount FROM options WHERE opportunity='Q0000' ORDER BY amount")]==[900000,1100000,1300000]
