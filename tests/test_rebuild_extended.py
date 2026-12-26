import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor
from test_workflows import client, post
from test_crm import crm, row, preview, commit
from test_reports import report
from app import db, main
from app.exports import safe_cell


def test_crm_rejects_non_object_requests(crm):
    for endpoint in ('headers','preview','commit'):
        for body in ([],['invalid'],'invalid',42):
            assert crm.post('/api/crm/'+endpoint,json=body).status_code==422


def test_mapping_preview_replay_and_errors(crm):
    mapping={'Ref':'external_id','Revision':'updated_at','Person':'name','Mail':'email','Ignore':'','Consent':'consent'}
    body={'source':'mapped','files':[{'entity':'customers','mapping':mapping,
        'csv':'Ref,Revision,Person,Mail,Ignore,Consent\nm1,2027-01-04T09:00,Demo,mapped@example.test,unused,true\n'}]}
    p=crm.post('/api/crm/preview',json=body).json
    assert not p['errors'];assert commit(crm,p).status_code==200
    p=crm.post('/api/crm/preview',json=body).json
    assert p['changes'][0]['status']=='unchanged'
    assert commit(crm,p).status_code==200
    body['files'][0]['mapping']['Ignore']='name'
    p=crm.post('/api/crm/preview',json=body).json
    assert p['token'] is None and 'once' in p['errors'][0]
    body['files'][0]['mapping']=mapping|{'Ignore':''}
    body['files'][0]['csv']='Ref,Ref\na,b\n'
    assert crm.post('/api/crm/preview',json=body).json['errors']


def test_headers_authorization_and_quoted_fields(crm):
    r=crm.post('/api/crm/headers',json={'entity':'customers','csv':'"Customer, name",external_id,updated_at\n"Demo, Person",d1,2027-01-04\n'})
    assert r.json['headers'][0]=='Customer, name'
    assert r.json['sample'][0][0]=='Demo, Person'
    with crm.session_transaction() as s:s['role']='advisor'
    assert crm.get('/api/crm/schema').status_code==403
    assert crm.post('/api/crm/headers',json={}).status_code==403


def test_inference_does_not_hold_writer_lock(client,monkeypatch):
    def proposal(message,evidence):
        def writer():
            with db.connect() as c:
                c.execute('PRAGMA busy_timeout=100')
                c.execute("UPDATE meta SET value=value WHERE key='clock'")
            return True
        with ThreadPoolExecutor(max_workers=1) as pool:assert pool.submit(writer).result(timeout=2)
        return {'category':'repair','mode':'fallback','draft':'Staff review required','evidence':evidence}
    monkeypatch.setattr(main,'proposal',proposal)
    r=post(client,'lead',data={'name':'Writer test','email':'writer@example.test','message':'The fan is rattling'})
    assert r['proposal']['category']=='repair'


def test_safety_and_suppression_skip_model(monkeypatch):
    def forbidden():raise AssertionError('Model should not be queried')
    monkeypatch.setattr(main,'model_status',forbidden)
    assert main.proposal('Stop emailing me','source')['category']=='suppression'
    assert main.proposal('CO alarm sounding, stop emailing','source')['category']=='emergency'


def test_workbench_reconciles_and_scopes(client):
    r=client.get('/api/recovery-workbench').json
    assert len(r['records'])==650
    assert sum(r['counts'].values())==len(r['records'])
    flagship=next(x for x in r['records'] if x['id']=='Q0000')
    assert flagship['value_cents']==900000
    with db.connect() as c:
        net=c.execute('''SELECT coalesce(sum(p.amount),0) FROM payments p JOIN invoices i ON i.id=p.invoice
                         JOIN jobs j ON j.id=i.job JOIN opportunities q ON q.id=j.opportunity
                         JOIN customers u ON u.id=q.customer WHERE u.branch='CLT' AND j.customer=q.customer''').fetchone()[0]
    assert r['net_collected_cents']==net
    review=post(client,'review_quote','Q0000')
    filtered=client.get('/api/recovery-workbench?state=approval').json['records']
    assert next(x for x in filtered if x['id']=='Q0000')['task_id']==review['task']
    exported=list(csv.DictReader(io.StringIO(client.get('/api/recovery-workbench/export?state=approval').text)))
    assert len(exported)==len(filtered)
    assert client.get('/api/recovery-workbench?state=bad').status_code==422
    client.post('/api/session',json={'confirmed':True,'role':'owner','branch':'RDU'})
    assert client.get('/api/recovery-workbench').json['records']==[]
    client.post('/api/session',json={'confirmed':True,'role':'technician','branch':'CLT'})
    assert client.get('/api/workspace').status_code==200
    assert client.get('/api/recovery-workbench/export').status_code==403
    assert client.get('/api/dashboard').status_code==403


def test_export_formulas_inert(client):
    with db.connect() as c:c.execute("UPDATE customers SET name=? WHERE id='C0000'",('=1+1',))
    exported=list(csv.DictReader(io.StringIO(client.get('/api/export/customers').text)))
    assert next(x for x in exported if x['id']=='C0000')['name']=="'=1+1"
    assert safe_cell(-100)==-100
    assert safe_cell('  @SUM(1)')=="'  @SUM(1)"


def test_legacy_and_canonical_report_agree_after_refund(report):
    report.post('/api/pilot-economics',json={'approved':True,'fee_cents':65000,'expenses_cents':10000})
    with db.connect() as c:db.insert(c,'payments',id='REF',invoice='I1',amount=-50000,created='2027-01-20T12:00',kind='refund')
    canonical=report.get('/api/recovery-report').json
    c=main.app.test_client();c.post('/api/session',json={'confirmed':True,'branch':'CLT','role':'owner'})
    legacy=c.get('/api/pilot-scorecard').json['30']
    assert legacy['incremental_contribution']==canonical['incremental_contribution_cents']
    assert legacy['groups']['enhanced']['contribution']==canonical['groups']['enhanced']['contribution_cents']


def test_age_boundary_same_queue_and_send_policy(client):
    from app.reports import recovery_summary
    with db.connect() as c:
        c.execute("UPDATE opportunities SET created='2026-11-05T09:59' WHERE id='Q0000'")
        q=db.one(c,"SELECT * FROM opportunities WHERE id='Q0000'")
        assert main.eligibility(c,q)=='stale'
        r=recovery_summary(c,'CLT',db.now(c))
        assert 'Q0000' in r['exclusions']['stale']


def test_valid_complete_job_import_still_works(crm):
    p=preview(crm,[row('jobs','good-job',{'customer':'C1','opportunity':'Q1','status':'complete','start':'2027-01-02T10:00','duration':120})])
    assert not p['errors'] and commit(crm,p).status_code==200


def test_local_adapter_model_status_matches_config(monkeypatch):
    monkeypatch.setenv('HVAC_AI_PROVIDER','fallback')
    assert main.model_status()['mode']=='fallback'
