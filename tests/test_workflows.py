from app.main import app
from app.db import connect, one
from app.seed import seed
import pytest
@pytest.fixture
def client():
    seed(True)
    from app.migrate import migrate
    migrate()
    c=app.test_client()
    c.post('/api/session',json={'branch':'CLT','role':'owner','confirmed':True})
    return c
def post(c,k,id='',data=None,event_id='',headers=None,expected=200):
    r=c.post('/api/action',json={'action':k,'id':id,'data':data or {},'event_id':event_id},headers=headers or {})
    assert r.status_code==expected,(r.status_code,r.json)
    return r.json
def test_seed_integrity(client):
    with connect() as c:
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        for table,minimum in {'customers':1200,'equipment':1400,'leads':1800,'opportunities':650,'options':1000,'jobs':1200,'invoices':900,'payments':950,'interactions':6000,'calls':350,'staff':17,'memberships':250,'reviews':200,'warranties':100,'audit':4000}.items():
            assert c.execute(f'SELECT count(*) FROM {table}').fetchone()[0]>=minimum
    seed()
    assert client.get('/api/health').status_code==200
    assert client.get('/').status_code==200
def test_flagship(client):
    q=client.get('/api/quote/Q0000').json
    assert q['eligibility']=='eligible' and [x['amount'] for x in q['options']]==[900000,1100000,1300000]
    assert client.get('/api/quote/Q0001').json['eligibility']=='sold'
    a=post(client,'review_quote','Q0000');assert a['proposal']['category']=='warranty'
    post(client,'verify_quote','Q0000',{'facts':'Staff verified labor coverage requires advisor discussion.'})
    post(client,'approve',a['task'],{'draft':'Advisor verified labor terms; please arrange callback.'})
    post(client,'reply','C0000',{'message':'I accept comfort option.'})
    with connect() as c:
        evidence=one(c,"SELECT id FROM interactions WHERE customer='C0000' AND direction='inbound' ORDER BY created DESC,rowid DESC")['id']
    post(client,'select_option','Q0000',{'option':'O0000-2','confirmed':True,'evidence':evidence})
    slots=client.get('/api/slots/C0000?service=replacement').json;assert slots
    j=post(client,'book','C0000',{'service':'replacement','opportunity':'Q0000','confirmed':True,**slots[0]})['id']
    post(client,'book','C0000',{'service':'replacement','confirmed':True,**slots[0]},expected=409)
    post(client,'clock',data={'days':14})
    for state in ['dispatched','en route','in progress','complete']:r=post(client,'job_status',j,{'status':state,'notes':'Work verified complete in simulation'})
    inv=r['invoice']
    post(client,'job_status',j,{'status':'complete'},expected=409)
    baseline=client.get('/api/dashboard').json['metrics']['collected']
    assert post(client,'payment',inv,{'amount':100000,'approved':True},'evt1')['balance']==1000000
    assert post(client,'payment',inv,{'amount':100000,'approved':True},'evt1')['message']=='Duplicate event ignored'
    assert post(client,'payment',inv,{'amount':1000000,'approved':True},'evt2')['status']=='paid'
    assert client.get('/api/dashboard').json['metrics']['collected']==baseline+1100000
    assert post(client,'payment',inv,{'amount':-50000,'approved':True},'evt3')['balance']==50000
    assert client.get('/api/dashboard').json['metrics']['collected']==baseline+1050000
    assert client.get('/api/list/invoices?q='+inv).json['rows'][0]['paid']==1050000
def test_optout(client):
    a=post(client,'review_quote','Q0000');post(client,'verify_quote','Q0000',{'facts':'Verified parts coverage only'});post(client,'approve',a['task'])
    post(client,'optout','C0000')
    post(client,'clock',data={'days':7})
    with connect() as c:
        assert one(c,"SELECT status FROM tasks WHERE kind='reminder' AND customer='C0000'")['status']=='blocked'
def test_intake_emergency_roles(client):
    r=post(client,'lead',data={'name':'Demo novel','message':'I smell gas near furnace','email':'novel@example.test','consent':True},event_id='lead-event')
    assert r['proposal']['category']=='emergency'
    assert post(client,'lead',data={'name':'duplicate','message':'same'},event_id='lead-event')['message']=='Duplicate event ignored'
    assert client.get('/api/customer/'+r['customer']).status_code==200
    assert client.get('/api/customer/'+r['customer'],headers={'X-Demo-Branch':'RDU'}).status_code==403
    post(client,'lead',data={'name':'Denied','message':'repair'},headers={'X-Demo-Role':'technician'},expected=403)
    assert client.get('/api/list/leads?q='+r['id']).json['total']==1
def test_retention_equipment_pilot(client):
    t=post(client,'renewal','MEM0000')['task'];post(client,'approve',t)
    post(client,'renewal','MEM0000',{'confirmed':True})
    post(client,'equipment_verify','E0000',{'serial':'FICT-VERIFIED'})
    post(client,'pilot');p=client.get('/api/pilot').json
    assert sum(r['assigned'] for r in p)==50 and len(p)==2
    post(client,'pilot');assert client.get('/api/pilot').json==p
def test_intake_complete_feedback(client):
    a=post(client,'lead',data={'name':'Synthetic repair','message':'AC not cooling','consent':True,'zone':'North'})
    slots=client.get('/api/slots/'+a['customer']).json;assert slots
    j=post(client,'book',a['customer'],{'confirmed':True,**slots[0]})['id']
    post(client,'clock',data={'days':14})
    for state in ['dispatched','en route','in progress','complete']:r=post(client,'job_status',j,{'status':state,'notes':'Work verified complete in simulation'})
    post(client,'approve',r['review_task'])
    post(client,'payment',r['invoice'],{'approved':True,'amount':35000},'payment-repair')
    assert post(client,'feedback',j,{'rating':2,'comment':'Please resolve'})['task']
def test_cancel_booking(client):
    slots=client.get('/api/slots/C0000').json;assert slots
    j=post(client,'book','C0000',{'confirmed':True,**slots[0]})['id']
    post(client,'job_status',j,{'status':'cancelled'})
    j2=post(client,'book','C0700',{'confirmed':True,**slots[0]})['id']
    assert j!=j2
def test_crm_import(client):
    text='external_id,name,email,zone,message,consent\nX1,Test,house@test.test,North,AC repair,1\n'
    payload={'action':'import','data':{'csv':text}}
    assert client.post('/api/import',json=payload).json['valid']==1
    payload['data']['confirm']=True
    assert client.post('/api/import',json=payload).json['imported']==1
    assert client.post('/api/import',json=payload).json['duplicates']==1
def test_financial_example():
    from app.finance import calculator
    r=calculator(65000,10000,1000000,750000,20,20,2,1)
    assert r=={'reliable':True,'lift_pp':5.0,'extra_jobs':1.0,'net_contribution':175000,'break_even':1}
    assert calculator(65000,10000,1000000,750000,20,20,1,1)['net_contribution']==-75000
    assert calculator(65000,10000,1000000,750000,20,20,1,2)['extra_jobs']==-1
    assert not calculator(65000,10000,1000000,750000,20,0,1,0)['reliable']
    assert calculator(65000,10000,1000000,1000000,20,20,1,1)['break_even'] is None
    assert calculator(65000,10000,1000000,1200000,20,20,1,1)['break_even'] is None
def test_pilot_windows(client):
    post(client,'pilot')
    sc=client.get('/api/pilot-scorecard').json
    assert not sc['30']['complete'] and sc['30']['incremental_contribution'] is None
    post(client,'clock',data={'days':30})
    sc=client.get('/api/pilot-scorecard').json
    assert sc['30']['complete'] and not sc['60']['complete']
    post(client,'clock',data={'days':30})
    sc=client.get('/api/pilot-scorecard').json
    assert sc['60']['complete']
def test_concurrent_slot_and_safety(client):
    from concurrent.futures import ThreadPoolExecutor
    slot=client.get('/api/slots/C0000').json[0]
    def attempt(customer):
        with app.test_client() as c:
            c.post('/api/session',json={'branch':'CLT','role':'owner','confirmed':True})
            return c.post('/api/action',json={'action':'book','id':customer,'data':{'confirmed':True,**slot}}).status_code
    with ThreadPoolExecutor(max_workers=2) as ex:res=list(ex.map(attempt,['C0000','C0002']))
    assert sorted(res)==[200,409]
    x=post(client,'lead',data={'name':'Hazardous intake','message':'Possible carbon monoxide','consent':True})
    post(client,'book',x['customer'],{'confirmed':True,**slot},expected=409)
