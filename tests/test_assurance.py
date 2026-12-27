"""Independent expected cents and policy checks for the assurance upgrade."""
import json
from concurrent.futures import ThreadPoolExecutor
from test_workflows import client, post
from app.db import connect, insert, one


def scan(client):
    r=client.post('/api/assurance/scan',json={})
    assert r.status_code==200,r.json
    return client.get('/api/assurance').json


def test_older_inbound_controls_survive_outbound_burst(client):
    from app.policy import recovery_eligibility
    with connect() as c:
        c.execute("DELETE FROM calls WHERE customer='C0000'")
        c.execute("DELETE FROM interactions WHERE customer='C0000'")
        for i in range(11):
            insert(c,'interactions',id=f'burst-{i}',customer='C0000',created=f'2027-01-03T09:{i:02d}',
                   direction='outbound' if i else 'inbound',channel='email',status='received',
                   message='Our CO alarm is going off' if not i else 'Checking in')
        q=one(c,"SELECT * FROM opportunities WHERE id='Q0000'")
        assert recovery_eligibility(c,q)=='safety escalation'
    def estimate():
        return next(row for row in scan(client)['cases'] if row['record_id']=='Q0000')
    assert estimate()['reason']=='safety escalation'
    with connect() as c:
        c.execute("UPDATE interactions SET message='Do not contact us' WHERE id='burst-0'")
        assert recovery_eligibility(c,q)=='opted out'
    assert estimate()['reason']=='opted out'
    with connect() as c:
        c.execute("UPDATE interactions SET message='Can I pay in installments?' WHERE id='burst-0'")
    case=estimate()
    result=client.post('/api/assurance/case/'+case['id']+'/analyze',json={})
    assert result.status_code==200 and result.json['evidence']==['burst-0']


def job_fixture():
    with connect() as c:
        for suffix,kind,total in [('missing','billable',80000),('warranty','warranty',0),('balance','billable',100000),('extra','billable',90000),('uncertain','uncertain',None),('consolidated','consolidated',80000),('dispute','billable',100000)]:
            insert(c,'jobs',id='RA-'+suffix,customer='C0000',status='complete',start='2027-01-02T10:00',amount=total,cost=10000,service='repair')
            insert(c,'billing_evidence',id='BE-'+suffix,job='RA-'+suffix,customer='C0000',classification=kind,authorized_total=total,authorization_ref='AUTH-'+suffix,work_order='WO-'+suffix,source_date='2027-01-03T10:00',extras_state='unapproved' if suffix=='extra' else 'none',disputed=int(suffix=='dispute'))
        insert(c,'invoices',id='RA-I',job='RA-balance',issued='2027-01-02T11:00',due='2027-01-10',total=100000,status='partial')
        insert(c,'payments',id='RA-P',invoice='RA-I',created='2027-01-03T10:00',amount=60000,kind='payment')
        insert(c,'payments',id='RA-R',invoice='RA-I',created='2027-01-03T11:00',amount=-10000,kind='refund')
        insert(c,'invoices',id='RA-D',job='RA-dispute',issued='2027-01-02',due='2027-01-10',total=100000,status='unpaid')
        c.execute("UPDATE billing_evidence SET invoice_ref='RA-I' WHERE id='BE-consolidated'")


def test_financial_exact_disjoint_buckets(client):
    job_fixture();r=scan(client);cases={x['record_id']:x for x in r['cases'] if x['record_id'].startswith('RA-')}
    assert cases['RA-missing']['exposure_cents']==80000
    assert cases['RA-missing']['bucket']=='unbilled'
    assert cases['RA-warranty']['bucket']=='excluded' and cases['RA-warranty']['exposure_cents']==0
    assert cases['RA-balance']['exposure_cents']==50000 and cases['RA-balance']['bucket']=='receivable'
    assert cases['RA-extra']['exposure_cents'] is None and cases['RA-uncertain']['exposure_cents'] is None
    assert cases['RA-consolidated']['bucket']=='excluded'
    assert cases['RA-dispute']['bucket']=='disputed' and cases['RA-dispute']['exposure_cents']==100000
    assert len([x for x in cases.values() if x['record_id']=='RA-balance'])==1
    detail=client.get('/api/assurance/case/'+cases['RA-balance']['id']).json
    assert detail['source']['net_collected_cents']==50000
    assert detail['source']['balance_cents']==50000


def test_quote_once_approval_draft_only_and_invalidation(client):
    r=scan(client);q=next(x for x in r['cases'] if x['record_id']=='Q0000')
    assert q['exposure_cents']==900000
    path='/api/assurance/case/'+q['id']
    analyzed=client.post(path+'/analyze',json={});assert analyzed.status_code==200
    rev=client.get(path).json['case']['revision']
    with connect() as c:before=c.execute('SELECT count(*) FROM interactions').fetchone()[0]
    body={'action':'approve','revision':rev,'confirmed':True,'note':'Advisor verified; callback only','draft':'Please arrange an advisor callback.','channel':'email'}
    assert client.post(path,json=body).status_code==200
    with connect() as c:assert c.execute('SELECT count(*) FROM interactions').fetchone()[0]==before
    post(client,'reply','C0000',{'message':'Actually please explain the other option first.'})
    d=client.get(path).json
    assert d['case']['approval'] is None and d['case']['status']!='APPROVED_FOR_SIMULATION'
    assert client.post(path,json=body).status_code==409


def test_repeat_parallel_restart_and_branch_roles(client):
    job_fixture();r=scan(client);ids={x['id'] for x in r['cases']}
    from app.assurance import scan as engine
    def run():
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');engine(c,'CLT')
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(lambda _:run(),range(3)))
    from app.migrate import migrate
    migrate()
    assert {x['id'] for x in scan(client)['cases']}==ids
    target=next(x['id'] for x in r['cases'] if x['record_id']=='RA-missing')
    client.post('/api/session',json={'branch':'RDU','role':'owner','confirmed':True})
    assert client.get('/api/assurance/case/'+target).status_code==404
    assert target not in {x['id'] for x in client.get('/api/assurance').json['cases']}
    client.post('/api/session',json={'branch':'CLT','role':'technician','confirmed':True})
    assert client.get('/api/assurance').status_code==403
    assert client.post('/api/assurance/scan',json={}).status_code==403


def test_queue_rules_time_and_exports(client):
    job_fixture();r=scan(client);q=next(x for x in r['cases'] if x['record_id']=='RA-missing');path='/api/assurance/case/'+q['id']
    def action(**kw):return client.post(path,json={'revision':client.get(path).json['case']['revision'],**kw})
    assert action(action='approve',confirmed=True,note='bill now').status_code==409
    assert action(action='resolve',note='').status_code==422
    assert action(action='assign',owner='technician').status_code==422
    assert action(action='evidence',note='=SUM(A1:A2)',seconds=35,correction_seconds=12).status_code==200
    assert action(action='resolve',note='Source reviewed; no autonomous invoice').status_code==200
    detail=client.get(path).json
    assert detail['case']['status']=='RESOLVED' and len(detail['events'])>=3
    post(client,'clock',data={'days':3})
    r=client.get('/api/assurance').json
    assert r['metrics']['staff_seconds']==35 and r['metrics']['correction_seconds']==12
    assert r['metrics']['unbilled_cents']>=80000  # resolving staff work does not collect money
    assert r['metrics']['overdue_cases']>0
    out=client.get('/api/assurance/export?status=RESOLVED')
    assert out.status_code==200 and 'RA-missing' in out.text and "'=SUM" in out.text


def test_crm_evidence_contract_and_revision_history(client):
    job_fixture()
    records=[{'entity':'billing_evidence','external_id':'new-evidence','updated_at':'2027-01-04T09:00','data':{'job':'RA-uncertain','customer':'C0000','classification':'billable','authorized_total':80000,'authorization_ref':'AUTH','work_order':'WO','source_date':'2027-01-03','extras_state':'none','disputed':False}}]
    # One canonical evidence record per job: do not silently replace conflicting evidence.
    p=client.post('/api/crm/preview',json={'source':'ra','records':records}).json
    assert p['errors']
    records[0]['local_id']='BE-uncertain'
    p=client.post('/api/crm/preview',json={'source':'ra','records':records}).json;assert not p['errors'],p
    assert client.post('/api/crm/commit',json={'token':p['token'],'confirmed':True}).status_code==422
    assert client.post('/api/crm/commit',json={'token':p['token'],'confirmed':True,'approved':True}).status_code==200
    with connect() as c:assert c.execute("SELECT count(*) FROM crm_history WHERE source='ra'").fetchone()[0]==1
    assert client.post('/api/crm/commit',json={'token':p['token'],'confirmed':True,'approved':True}).status_code==200


def test_sensitivity(client):
    body={'incremental_jobs':2,'paid_cents':1000000,'cost_cents':750000,'fee_cents':125000,'expenses_cents':15000,'reliable_comparison':True}
    r=client.post('/api/assurance/sensitivity',json=body);assert r.status_code==200 and r.json['illustrative_net_cents']==360000
    for jobs,expected in [(0,-140000),(-1,-390000)]:
        assert client.post('/api/assurance/sensitivity',json={**body,'incremental_jobs':jobs}).json['illustrative_net_cents']==expected
    assert client.post('/api/assurance/sensitivity',json={**body,'reliable_comparison':False}).json['illustrative_net_cents'] is None


def test_import_lists_semantic_errors_without_partial_effects(client):
    batch=json.loads((__import__('pathlib').Path(__file__).resolve().parents[1]/'fixtures/assurance-invalid.json').read_text())
    r=client.post('/api/crm/preview',json=batch)
    assert r.status_code==200 and len(r.json['errors'])==2 and not r.json['token']


def test_config_age_window_and_expired_approval(client):
    assert client.post('/api/assurance/settings',json={'age_days':61}).status_code==200
    r=scan(client);q=next(x for x in r['cases'] if x['record_id']=='Q0000');path='/api/assurance/case/'+q['id']
    client.post(path+'/analyze',json={})
    def approve():return client.post(path,json={'revision':client.get(path).json['case']['revision'],'action':'approve','confirmed':True,'note':'Verified facts for callback','draft':'Please arrange an advisor callback.'})
    assert approve().status_code==200
    post(client,'clock',data={'days':3})
    d=client.get(path).json['case'];assert d['approval'] is None and d['status']!='APPROVED_FOR_SIMULATION'
    assert client.post('/api/assurance/settings',json={'age_days':1}).status_code==200
    assert client.get(path).json['case']['bucket']=='excluded'


def test_source_updates_safety_permission_and_charge_gaps(client):
    job_fixture()
    with connect() as c:
        c.execute("UPDATE billing_evidence SET authorized_total=120000 WHERE id='BE-balance'")
    r=scan(client)
    gap=next(x for x in r['cases'] if x['record_id']=='RA-balance' and x['workflow']=='billing_extra')
    assert gap['exposure_cents']==20000
    path='/api/assurance/case/'+next(x['id'] for x in r['cases'] if x['record_id']=='Q0000')
    for change in ('permission','option','hazard'):
        if change!='hazard':
            client.post(path+'/analyze',json={})
            d=client.get(path).json['case']
            assert client.post(path,json={'action':'approve','revision':d['revision'],'confirmed':True,'note':'Advisor checked latest facts'}).status_code==200
        with connect() as c:
            if change=='permission':c.execute("UPDATE contact_permissions SET allowed=0 WHERE customer='C0000'")
            if change=='option':c.execute("UPDATE options SET amount=910000 WHERE id='O0000-1'")
            if change=='hazard':insert(c,'interactions',id='RA-HAZARD',customer='C0000',created='2027-01-04T10:00',direction='inbound',message='We smell gas by the unit',channel='email',status='received')
        d=client.get(path).json['case'];assert d['approval'] is None
        if change=='permission':
            with connect() as c:c.execute("UPDATE contact_permissions SET allowed=1 WHERE customer='C0000'")
        if change=='hazard':assert d['status']=='NEEDS_EVIDENCE' and d['reason']=='safety escalation'


def test_resolved_gap_disappears_only_when_source_reconciles(client):
    job_fixture()
    with connect() as c:c.execute("UPDATE billing_evidence SET authorized_total=120000 WHERE id='BE-balance'")
    r=scan(client);gap=next(x for x in r['cases'] if x['record_id']=='RA-balance' and x['workflow']=='billing_extra')
    client.post('/api/assurance/case/'+gap['id'],json={'action':'resolve','revision':gap['revision'],'note':'Office review complete; source update still pending'})
    with connect() as c:c.execute("UPDATE invoices SET total=120000 WHERE id='RA-I'")
    cleared=client.get('/api/assurance/case/'+gap['id']).json['case']
    assert cleared['bucket']=='excluded' and cleared['exposure_cents']==0


def test_stale_permission_and_concurrent_import(client):
    with connect() as c:c.execute("UPDATE contact_permissions SET recorded_at='2026-01-01' WHERE customer='C0000'")
    r=scan(client);q=next(x for x in r['cases'] if x['record_id']=='Q0000')
    assert q['status']=='SUPPRESSED' and 'stale permission' in q['reason']
    batch={'source':'concurrent','records':[{'entity':'customers','external_id':'house','updated_at':'2027-01-03','data':{'name':'Concurrent fictional','email':'concurrent@example.test'}}]}
    tokens=[client.post('/api/crm/preview',json=batch).json['token'] for _ in range(2)]
    from app.main import app
    def commit(token):
        with app.test_client() as other:
            other.post('/api/session',json={'branch':'CLT','role':'owner','confirmed':True})
            return other.post('/api/crm/commit',json={'token':token,'confirmed':True}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:assert sorted(pool.map(commit,tokens))==[200,409]
    with connect() as c:
        assert c.execute("SELECT count(*) FROM customers WHERE email='concurrent@example.test'").fetchone()[0]==1
        assert c.execute("SELECT count(*) FROM crm_history WHERE source='concurrent'").fetchone()[0]==1


def test_demo_builder_refuses_existing_or_reserved_path(client,monkeypatch):
    import pytest
    from app.assurance_demo import prepare
    from app.db import ROOT, DB
    for path in (DB,ROOT/'data/demo.db',ROOT/'data/pre-isolation-fix.db'):
        monkeypatch.setenv('HVAC_DB',str(path))
        with pytest.raises(RuntimeError,match='NEW .db'):prepare()


def test_exported_billing_csv_templates_replay(client):
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    batch=json.loads((root/'fixtures/assurance-valid.json').read_text())
    preview=client.post('/api/crm/preview',json=batch).json
    assert not preview['errors'],preview
    assert client.post('/api/crm/commit',json={'token':preview['token'],'confirmed':True,'approved':True}).status_code==200
    files=[{'entity':entity,'csv':(root/f'fixtures/assurance-{entity}.csv').read_text()} for entity in ('customers','jobs','invoices','payments','billing_evidence')]
    result=client.post('/api/crm/preview',json={'source':'fictional-assurance','files':files}).json
    assert not result['errors'],result
