import pytest
from app import db
from app.http_local import LocalAPI
from app.reports import register,recovery_summary,pilot_report
from app.outreach import migrate_outreach, record_permission

@pytest.fixture
def report(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DB',tmp_path/'reports.db')
    with db.connect() as c:
        c.executescript(db.SCHEMA);db.insert(c,'meta',key='clock',value='2027-02-05T10:00')
        migrate_outreach(c)
        for n in range(40):
            id=f'C{n}';q=f'Q{n}'
            db.insert(c,'customers',id=id,branch='CLT',name='Fictional',zone='North',consent=1,optout=0,email=f'household{n}@example.test')
            record_permission(c,db.one(c,'SELECT * FROM customers WHERE id=?',(id,)),'email','estimate',True,'fixture')
            db.insert(c,'opportunities',id=q,customer=id,created='2027-01-01T10:00',status='open')
            db.insert(c,'options',id=f'O{n}',opportunity=q,amount=1000000,cost=750000)
            db.insert(c,'pilot',customer=id,opportunity=q,cohort='enhanced' if n<20 else 'usual care',assigned='2027-01-01T10:00')
        for n in (0,1,20):
            db.insert(c,'jobs',id=f'J{n}',customer=f'C{n}',opportunity=f'Q{n}',start='2027-01-10T08:00',status='complete',cost=750000)
            db.insert(c,'invoices',id=f'I{n}',job=f'J{n}',total=1000000,issued='2027-01-10T11:00',status='paid')
            db.insert(c,'payments',id=f'P{n}',invoice=f'I{n}',amount=1000000,created='2027-01-10T12:00',kind='payment')
    app=LocalAPI('reports');app.secret_key='test';register(app,lambda b,r:(b,r))
    return app.test_client()

def test_example_and_economics_freeze(report):
    assert report.post('/api/pilot-economics',json={'approved':'true','fee_cents':65000,'expenses_cents':10000}).status_code==422
    assert report.post('/api/pilot-economics',json={'approved':True,'fee_cents':65000,'expenses_cents':10000}).json['status']=='frozen'
    assert report.post('/api/pilot-economics',json={'approved':True,'fee_cents':50000,'expenses_cents':0}).status_code==409
    r=report.get('/api/recovery-report').json
    assert r['incremental_contribution_cents']==175000
    assert r['lift_pp']==5 and r['extra_paid_households']==1
    assert r['groups']['enhanced']['assigned']==20
    assert r['groups']['enhanced']['paid']==2
    assert report.get('/api/recovery-report?as_of=2027-01-20T10:00').json['incremental_contribution_cents'] is None
    assert report.get('/api/recovery-report?as_of=2028-01-01').status_code==422

def test_missing_refund_zero_negative(report):
    report.post('/api/pilot-economics',json={'approved':True,'fee_cents':65000,'expenses_cents':10000})
    with db.connect() as c:
        db.insert(c,'payments',id='REFUND',invoice='I1',amount=-1000000,created='2027-01-20T10:00',kind='refund')
    r=report.get('/api/recovery-report').json
    assert r['groups']['enhanced']['paid']==1 and r['lift_pp']==0
    assert r['incremental_contribution_cents']<0
    with db.connect() as c:
        c.execute("DELETE FROM pilot WHERE cohort='usual care'")
    assert report.get('/api/recovery-report').json['incremental_contribution_cents'] is None

def test_summary_option_grouping_branch_scope(report):
    with db.connect() as c:
        db.insert(c,'options',id='OALT',opportunity='Q0',amount=1300000,cost=900000)
        c.execute("UPDATE customers SET optout=1 WHERE id='C1'")
    r=report.get('/api/recovery-summary').json
    assert r['open']['count']==40 and r['open']['cents']==40000000
    assert 'Q1' in r['exclusions']['opted out']
    assert r['eligible']['count']==19
    assert r['contactable_now']['count']==0
    with report.session_transaction() as session:session['branch']='RDU'
    assert report.get('/api/recovery-summary').json['open']['count']==0
    with report.session_transaction() as session:session['role']='technician'
    assert report.get('/api/recovery-report').status_code==403
