from concurrent.futures import ThreadPoolExecutor

from app import outreach
from app.db import connect, insert, one
from app.main import app
from test_workflows import client, post


def approved_draft(client, quote='Q0000'):
    action=post(client,'review_quote',quote)
    post(client,'verify_quote',quote,{'facts':'Advisor confirmed parts warranty only.'})
    return action['task']


def grant(client, customer='C0000', channel='sms', purpose='estimate', allowed=True):
    return post(client,'contact_permission',customer,{'channel':channel,'purpose':purpose,'allowed':allowed,'confirmed':True})


def test_permissions_fail_closed_by_channel_purpose_and_recipient(client):
    draft=approved_draft(client)
    grant(client,purpose='feedback')
    post(client,'approve',draft,{'channel':'sms'},expected=409)
    grant(client,channel='email',allowed=False)
    post(client,'approve',draft,{'channel':'email'},expected=409)
    grant(client)
    assert post(client,'approve',draft,{'channel':'sms','draft':'Staff verified these terms.'})['status']=='sent'
    with connect() as c:
        row=one(c,'SELECT * FROM outreach_deliveries WHERE task=?',(draft,))
        assert (row['channel'],row['purpose'],row['draft'],row['attempts'])==('sms','estimate','Staff verified these terms.',1)
        assert one(c,'SELECT channel FROM interactions WHERE id=?',('OUT-'+draft,))['channel']=='sms'


def test_legacy_crm_consent_needs_purpose_specific_grant(client):
    records=[{'entity':'customers','external_id':'home','updated_at':'2027-01-04T10:00',
              'data':{'name':'Fictional import','email':'home@example.test','zone':'North','consent':True}},
             {'entity':'opportunities','external_id':'quote','updated_at':'2027-01-04T10:00',
              'data':{'customer':'home','created':'2027-01-04T10:00','status':'open','owner':'S12'}}]
    def commit(records):
        preview=client.post('/api/crm/preview',json={'source':'sample','records':records}).json
        assert not preview['errors']
        response=client.post('/api/crm/commit',json={'token':preview['token'],'confirmed':True})
        assert response.status_code==200
        return response.json['changes']
    home,quote=commit(records)
    post(client,'review_quote',quote['id'],expected=409)
    commit([{'entity':'permissions','external_id':'opt-in','updated_at':'2027-01-04T10:00',
             'data':{'customer':'home','channel':'email','purpose':'estimate','allowed':True}}])
    assert client.get('/api/quote/'+quote['id']).json['eligibility']=='eligible'
    assert client.get('/api/customer/'+home['id']).json['permissions'][0]['source']=='CRM sample'


def test_retry_rolls_back_failed_attempt_and_commits_once_after_clock(client, monkeypatch):
    draft=approved_draft(client)
    real=outreach.record_delivery
    def fail_after_write(c,t,d):
        real(c,t,d)
        raise outreach.TransientDeliveryError('Injected local failure')
    monkeypatch.setattr(outreach,'record_delivery',fail_after_write)
    assert post(client,'approve',draft,{'channel':'email','draft':'Approved once.'})['status']=='retry_pending'
    post(client,'retry_outreach',draft,expected=409)
    post(client,'approve',draft,{'draft':'Changed on retry'},expected=409)
    with connect() as c:
        assert not one(c,'SELECT id FROM interactions WHERE id=?',('OUT-'+draft,))
        assert not one(c,"SELECT id FROM tasks WHERE kind='reminder' AND evidence=?",(draft,))
    monkeypatch.setattr(outreach,'record_delivery',real)
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[{'task':draft,'status':'sent'}]
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[]
    with connect() as c:
        assert one(c,'SELECT message FROM interactions WHERE id=?',('OUT-'+draft,))['message']=='Approved once.'
        assert c.execute("SELECT count(*) FROM tasks WHERE kind='reminder' AND evidence=?",(draft,)).fetchone()[0]==1
        assert one(c,'SELECT attempts FROM outreach_deliveries WHERE task=?',(draft,))['attempts']==2


def test_retry_queue_bounds_and_permission_revocation(client):
    draft=approved_draft(client)
    post(client,'simulate_delivery_fault',draft,{'attempts':3})
    assert post(client,'approve',draft)['status']=='retry_pending'
    assert post(client,'clock',data={'minutes':5})['processed_retries'][0]['status']=='retry_pending'
    assert post(client,'clock',data={'minutes':10})['processed_retries'][0]['status']=='failed'
    assert post(client,'clock',data={'minutes':15})['processed_retries']==[]
    post(client,'retry_outreach',draft,expected=409)
    # The failed attempt requires staff disposition before a new approval.
    assert post(client,'review_quote','Q0000')['task']==draft
    post(client,'reject',draft)
    draft2=approved_draft(client)
    post(client,'simulate_delivery_fault',draft2,{'attempts':1})
    post(client,'approve',draft2)
    grant(client,channel='email',allowed=False)
    grant(client,channel='email',allowed=True)
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[]
    with connect() as c:
        assert one(c,'SELECT status FROM tasks WHERE id=?',(draft2,))['status']=='blocked'
        assert not one(c,'SELECT id FROM interactions WHERE id=?',('OUT-'+draft2,))


def test_advisor_capacity_is_atomic_and_branch_scoped(client):
    with connect() as c:
        insert(c,'opportunities',id='Q-CAPACITY',customer='C0002',created='2027-01-04T10:00',status='open',owner='S12',evidence='Warranty?')
    first=approved_draft(client)
    second=approved_draft(client,'Q-CAPACITY')
    post(client,'advisor_capacity','S15',{'enabled':True,'daily_limit':1},expected=404)
    post(client,'advisor_capacity','S12',{'enabled':False,'daily_limit':1})
    post(client,'approve',first,expected=409)
    post(client,'advisor_capacity','S12',{'enabled':True,'daily_limit':1})
    def approve(task_id):
        with app.test_client() as office:
            office.post('/api/session',json={'branch':'CLT','role':'owner','confirmed':True})
            return office.post('/api/action',json={'action':'approve','id':task_id}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(approve,[first,second]))==[200,409]
    with connect() as c:
        assert c.execute("SELECT count(*) FROM outreach_deliveries WHERE advisor='S12' AND sent_at IS NOT NULL").fetchone()[0]==1
    advisor=next(a for a in client.get('/api/recovery-summary').json['advisor_capacity'] if a['id']=='S12')
    assert (advisor['used'],advisor['daily_limit'])==(1,1)


def test_retry_pauses_on_reply_and_waits_for_advisor(client):
    draft=approved_draft(client)
    post(client,'simulate_delivery_fault',draft,{'attempts':1})
    post(client,'approve',draft)
    post(client,'advisor_capacity','S12',{'enabled':False,'daily_limit':12})
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[]
    with connect() as c:
        assert one(c,'SELECT last_reason FROM outreach_deliveries WHERE task=?',(draft,))['last_reason'].startswith('Assigned advisor')
    post(client,'reply','C0000',{'message':'Please wait until I check with my family.'})
    post(client,'advisor_capacity','S12',{'enabled':True,'daily_limit':12})
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[]
    with connect() as c:
        assert one(c,'SELECT status FROM tasks WHERE id=?',(draft,))['status']=='paused'


def test_retry_cannot_change_recipient_even_with_new_permission(client):
    draft=approved_draft(client)
    post(client,'simulate_delivery_fault',draft,{'attempts':1})
    assert post(client,'approve',draft)['status']=='retry_pending'
    with connect() as c:
        c.execute("UPDATE customers SET email='updated@example.test' WHERE id='C0000'")
    grant(client,channel='email')
    assert post(client,'clock',data={'minutes':5})['processed_retries']==[{'task':draft,'status':'blocked'}]
    with connect() as c:
        assert not one(c,'SELECT id FROM interactions WHERE id=?',('OUT-'+draft,))
        assert one(c,'SELECT recipient,attempts FROM outreach_deliveries WHERE task=?',(draft,))=={'recipient':'household0@example.test','attempts':1}
