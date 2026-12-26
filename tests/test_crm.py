import pytest
from app import db
from app.crm import register
from app.http_local import LocalAPI
from app.outreach import migrate_outreach

@pytest.fixture
def crm(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DB',tmp_path/'crm.db')
    with db.connect() as c:
        c.executescript(db.SCHEMA)
        db.insert(c,'meta',key='clock',value='2027-01-04T10:00')
        migrate_outreach(c)
        db.insert(c,'customers',id='C1',branch='CLT',name='Fictional',consent=1,optout=0)
        db.insert(c,'customers',id='C2',branch='RDU',name='Other branch',consent=1,optout=0)
        db.insert(c,'opportunities',id='Q1',customer='C1',created='2027-01-01',status='open')
        db.insert(c,'tasks',id='T1',customer='C1',kind='recovery',status='pending',opportunity='Q1')
    app=LocalAPI('CRM test');app.secret_key='disposable-crm-test';register(app,lambda b,r:(b,r),None)
    return app.test_client()

def row(entity,external,data,local=None,version='2027-01-04T09:00'):
    return dict(entity=entity,external_id=external,data=data,updated_at=version,**({'local_id':local} if local else {}))

def preview(crm,records):return crm.post('/api/crm/preview',json={'source':'sandbox','records':records}).json

def commit(crm,p,**extra):return crm.post('/api/crm/commit',json={'token':p['token'],'confirmed':True,**extra})

def test_atomic_preview_idempotent(crm):
    records=[row('customers','household',{'name':'Demo','consent':True,'email':'demo@example.test'}),row('opportunities','estimate',{'customer':'household','status':'open','created':'2027-01-03'}),row('options','choice',{'opportunity':'estimate','amount':1100000,'cost':800000})]
    p=preview(crm,records);assert not p['errors']
    with db.connect() as c:assert c.execute('SELECT count(*) FROM customers').fetchone()[0]==2
    assert commit(crm,p).status_code==422
    assert commit(crm,p,approved=True).status_code==200
    assert commit(crm,p,approved=True).json['status']=='already committed'
    p=preview(crm,records);assert all(x['status']=='unchanged' for x in p['changes'])
    assert commit(crm,p,approved=True).status_code==200

def test_reconcile_sold_suppression(crm):
    p=preview(crm,[row('opportunities','existing',{'status':'sold'},'Q1')]);assert not p['errors'];assert commit(crm,p).status_code==200
    with db.connect() as c:assert db.one(c,'SELECT * FROM tasks WHERE id="T1"')['status']=='blocked'
    p=preview(crm,[row('permissions','suppression',{'customer':'C1','optout':True})]);assert not p['errors'];commit(crm,p)
    p=preview(crm,[row('permissions','newpermission',{'customer':'C1','optout':False,'consent':True})]);commit(crm,p)
    with db.connect() as c:assert db.one(c,'SELECT * FROM customers WHERE id="C1"')['optout']==1

def test_bad_batch_branch_stale(crm):
    p=preview(crm,[row('customers','new',{'name':'Demo'}),row('opportunities','bad',{'customer':'C2','status':'open'})]);assert p['errors'] and not p['token']
    with db.connect() as c:assert c.execute('SELECT count(*) FROM customers').fetchone()[0]==2
    p=preview(crm,[row('customers','one',{'name':'Changed'},'C1')]);assert not p['errors']
    with db.connect() as c:c.execute('UPDATE customers SET name="Concurrent" WHERE id="C1"')
    assert commit(crm,p).status_code==409
    p=preview(crm,[row('customers','one',{'name':'Changed'},'C1')]);commit(crm,p)
    p=preview(crm,[row('customers','one',{'name':'Old'},version='2026-01-01')]);assert 'Out-of-order' in p['errors'][0]
    with crm.session_transaction() as session:session['role']='technician'
    assert crm.post('/api/crm/preview',json={}).status_code==403


def test_financial_ledger_and_conflict(crm):
    with db.connect() as c:
        db.insert(c,'jobs',id='J1',customer='C1',start='2027-01-02T10:00',status='complete',amount=10000,cost=6000)
        db.insert(c,'invoices',id='I1',job='J1',issued='2027-01-02T11:00',due='2027-01-16T11:00',total=10000,status='pending')
    record=row('payments','payment-event',{'invoice':'I1','created':'2027-01-04T08:00','amount':10000,'kind':'payment'})
    p=preview(crm,[record]);assert not p['errors'];assert commit(crm,p,approved=True).status_code==200
    with db.connect() as c:assert db.one(c,'SELECT status FROM invoices WHERE id="I1"')['status']=='paid'
    p=preview(crm,[record]);commit(crm,p,approved=True)
    with db.connect() as c:assert c.execute('SELECT sum(amount) FROM payments').fetchone()[0]==10000
    bad=row('payments','extra',{'invoice':'I1','created':'2027-01-04T09:00','amount':1,'kind':'payment'})
    assert preview(crm,[bad])['errors']
    refund=row('payments','refund',{'invoice':'I1','created':'2027-01-04T09:00','amount':-1000,'kind':'refund'})
    p=preview(crm,[refund]);assert not p['errors'];commit(crm,p,approved=True)
    with db.connect() as c:
        assert c.execute('SELECT sum(amount) FROM payments').fetchone()[0]==9000
        assert db.one(c,'SELECT status FROM invoices WHERE id="I1"')['status']=='pending'


def test_imported_customer_text_safety_and_suppression(crm):
    message=row('activities','hazard',{'customer':'C1','created':'2027-01-04T09:00','direction':'inbound','channel':'email','message':'My CO alarm is sounding; do not contact me again','status':'received'})
    p=preview(crm,[message]);assert not p['errors']
    with db.connect() as c:assert not db.one(c,"SELECT id FROM leads WHERE status='escalated'")
    assert commit(crm,p).status_code==200
    with db.connect() as c:
        assert db.one(c,"SELECT id FROM leads WHERE customer='C1' AND status='escalated'")
        assert db.one(c,"SELECT optout FROM customers WHERE id='C1'")['optout']==1
        assert db.one(c,"SELECT status FROM tasks WHERE id='T1'")['status']=='blocked'
        assert c.execute("SELECT count(*) FROM tasks WHERE kind='emergency'").fetchone()[0]==1
    p=preview(crm,[message]);assert commit(crm,p).status_code==200
    with db.connect() as c:assert c.execute("SELECT count(*) FROM tasks WHERE kind='emergency'").fetchone()[0]==1


def test_invalid_quote_amount_and_offset(crm):
    assert preview(crm,[row('options','bad',{'opportunity':'Q1','amount':-1})])['errors']
    assert preview(crm,[row('opportunities','bad',{'customer':'C1','created':'2027-01-04T09:00+00:00'})])['errors']


def test_missing_estimate_date_never_stages(crm):
    p=preview(crm,[row('opportunities','incomplete',{'customer':'C1','status':'open'})])
    assert p['token'] is None and 'creation timestamp' in p['errors'][0]
    with db.connect() as c:assert c.execute('SELECT count(*) FROM opportunities').fetchone()[0]==1


def test_invoice_revision_cannot_undercut_paid_ledger(crm):
    with db.connect() as c:
        db.insert(c,'jobs',id='J1',customer='C1',start='2027-01-02T10:00',status='complete')
        db.insert(c,'invoices',id='I1',job='J1',issued='2027-01-02T12:00',total=805000,status='paid')
        db.insert(c,'payments',id='P1',invoice='I1',created='2027-01-02T12:00',amount=805000,kind='payment')
    reduced=preview(crm,[row('invoices','change',{'total':804900},'I1')])
    assert reduced['token'] is None and 'recorded payments' in reduced['errors'][0]
    increased=preview(crm,[row('invoices','change',{'total':810000},'I1')])
    assert not increased['errors'] and commit(crm,increased,approved=True).status_code==200
    with db.connect() as c:
        assert db.one(c,'SELECT total,status FROM invoices WHERE id=?',('I1',))=={'total':810000,'status':'partial'}
        assert c.execute('SELECT SUM(amount) FROM payments WHERE invoice=?',('I1',)).fetchone()[0]==805000
