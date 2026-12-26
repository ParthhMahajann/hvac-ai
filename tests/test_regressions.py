from test_workflows import client, post
from app.db import connect, insert, one
from app.main import app
import pytest


@pytest.mark.parametrize('message', ['My CO alarm is going off', 'Rotten-egg smell near furnace', 'There is a strong burning electrical odor and a white haze pouring out of the air handler.'])
def test_hazard_paraphrases(client, message):
    result=post(client,'lead',data={'name':'Fictional hazard','message':message})
    assert result['proposal']['category']=='emergency'


def test_suppression_blocks_queued_outreach(client):
    review=post(client,'review_quote','Q0000')
    post(client,'reply','C0000',{'message':'Please do not contact me again'})
    with connect() as c:
        assert one(c,"SELECT optout FROM customers WHERE id='C0000'")['optout']==1
        assert one(c,'SELECT status FROM tasks WHERE id=?',(review['task'],))['status']=='blocked'


def test_review_replay_and_verification(client):
    first=post(client,'review_quote','Q0000')
    assert post(client,'review_quote','Q0000')['task']==first['task']
    post(client,'approve',first['task'],expected=409)
    post(client,'verify_quote','Q0000',{'facts':'Verified parts coverage. Labor requires separate agreement.'})
    post(client,'approve',first['task'])
    post(client,'approve',first['task'],expected=409)


def test_acceptance_requires_evidence(client):
    post(client,'select_option','Q0000',{'option':'O0000-2'},expected=409)


def test_payment_strict_approval_and_identity(client):
    post(client,'payment','I0000',{'amount':100,'approved':'false'},'bad-approval',expected=422)
    post(client,'payment','I0000',{'amount':100,'approved':True},expected=422)
    post(client,'payment','I0000',{'amount':1.2,'approved':True},'bad-cents',expected=422)


def test_session_and_technician_financial_access(client):
    anonymous=app.test_client()
    assert anonymous.get('/api/dashboard').status_code==401
    client.post('/api/session',json={'role':'technician','branch':'CLT','confirmed':True})
    assert client.get('/api/list/payments').status_code==403
    assert client.get('/api/export/payments').status_code==403
    assert client.get('/api/dashboard',headers={'X-Demo-Role':'owner'}).status_code==403


def test_future_completion_blocked(client):
    slot=client.get('/api/slots/C0000').json[0]
    job=post(client,'book','C0000',{'confirmed':True,**slot})['id']
    post(client,'job_status',job,{'status':'dispatched'})
    post(client,'job_status',job,{'status':'en route'},expected=409)


def test_reply_pauses_pending_and_hazard_blocks_booking(client):
    review=post(client,'review_quote','Q0000')
    post(client,'reply','C0000',{'message':'There is a gas smell by the furnace'})
    with connect() as c:
        assert one(c,'SELECT status FROM tasks WHERE id=?',(review['task'],))['status']=='blocked'
        assert one(c,"SELECT id FROM leads WHERE customer='C0000' AND status='escalated'")
    slot=client.get('/api/slots/C0000').json[0]
    post(client,'book','C0000',{'confirmed':True,**slot},expected=409)


def test_generic_reply_cannot_accept_option(client):
    post(client,'reply','C0000',{'message':'Please arrange a visit'})
    with connect() as c:
        evidence=one(c,"SELECT id FROM interactions WHERE customer='C0000' ORDER BY rowid DESC")['id']
    post(client,'select_option','Q0000',{'option':'O0000-2','confirmed':True,'evidence':evidence},expected=409)


def test_declined_option_cannot_be_accepted(client):
    post(client,'reply','C0000',{'message':'I accept the Essential option, but I do not accept the Comfort option.'})
    with connect() as c:
        evidence=one(c,"SELECT id FROM interactions WHERE customer='C0000' ORDER BY rowid DESC")['id']
    post(client,'select_option','Q0000',{'option':'O0000-2','confirmed':True,'evidence':evidence},expected=409)
    with connect() as c:
        assert one(c,"SELECT status,selected FROM opportunities WHERE id='Q0000'")=={'status':'open','selected':None}


def test_outside_service_area_holds_intake_and_booking(client):
    result=post(client,'lead',data={'name':'Fictional outside-area household','message':'AC is broken','zone':'Outside demo coverage'})
    assert result['proposal']['category']=='service_area_review'
    assert client.get('/api/slots/'+result['customer']).json==[]
    known_slot=client.get('/api/slots/C0000').json[0]
    post(client,'book',result['customer'],{'confirmed':True,**known_slot},expected=409)
    urgent=post(client,'lead',data={'name':'Outside-area urgent household','message':'CO alarm is sounding','zone':'Outside demo coverage'})
    assert urgent['proposal']['category']=='emergency'


def test_renewal_reminder_and_confirmation_repeat_safely(client):
    first=post(client,'renewal','MEM0000')['task']
    assert post(client,'renewal','MEM0000')['task']==first
    post(client,'renewal','MEM0000',{'confirmed':'false'},expected=422)
    renewed=post(client,'renewal','MEM0000',{'confirmed':True})['expires']
    assert post(client,'renewal','MEM0000',{'confirmed':True})['expires']==renewed
    with connect() as c:
        assert one(c,'SELECT status FROM tasks WHERE id=?',(first,))['status']=='complete'


def test_other_recovery_sequence_blocks_second_household_send(client):
    with connect() as c:
        insert(c,'opportunities',id='Q-SECOND',customer='C0000',created='2027-01-04T10:00',status='open',evidence='What is the warranty?')
    first=post(client,'review_quote','Q0000')['task']
    second=post(client,'review_quote','Q-SECOND')['task']
    post(client,'verify_quote','Q0000',{'facts':'Advisor will confirm labor coverage.'})
    post(client,'verify_quote','Q-SECOND',{'facts':'Advisor will confirm labor coverage.'})
    assert post(client,'approve',first)['status']=='sent'
    post(client,'approve',second,expected=409)
    with connect() as c:
        assert c.execute("SELECT count(*) FROM interactions WHERE customer='C0000' AND direction='outbound' AND status='simulated'").fetchone()[0]==1


def test_reschedule_requires_confirmation_and_honors_safety_hold(client):
    slot=client.get('/api/slots/C0000').json[0]
    job=post(client,'book','C0000',{'confirmed':True,**slot})['id']
    choices=client.get('/api/slots/C0000?reschedule_job='+job).json
    assert slot in choices
    new_slot=next(candidate for candidate in choices if candidate['start']!=slot['start'])
    post(client,'reschedule',job,{**new_slot,'confirmed':'true'},expected=409)
    assert post(client,'reschedule',job,{**new_slot,'confirmed':True})['id']==job
    post(client,'reply','C0000',{'message':'CO alarm is sounding'})
    post(client,'reschedule',job,{**slot,'confirmed':True},expected=409)
    with connect() as c:
        assert one(c,'SELECT start,tech FROM jobs WHERE id=?',(job,))=={'start':new_slot['start'],'tech':new_slot['tech']}


def test_payment_identity_cannot_change_amount(client):
    post(client,'payment','I0000',{'amount':100,'approved':True},'same-payment')
    post(client,'payment','I0000',{'amount':200,'approved':True},'same-payment',expected=409)


def test_technician_cannot_read_quote_or_pilot(client):
    client.post('/api/session',json={'role':'technician','branch':'CLT','confirmed':True})
    for path in ('quote/Q0000','pilot','pilot-scorecard'):
        assert client.get('/api/'+path).status_code==403


def test_five_business_day_reminder_requires_its_own_approval(client):
    review=post(client,'review_quote','Q0000')
    post(client,'verify_quote','Q0000',{'facts':'Parts coverage verified.'})
    assert post(client,'approve',review['task'])['status']=='sent'
    with connect() as c:
        reminder=one(c,"SELECT * FROM tasks WHERE opportunity='Q0000' AND kind='reminder'")
    assert reminder['due']=='2027-01-11T10:00'
    post(client,'clock',data={'days':5})
    post(client,'approve',reminder['id'],expected=409)
    post(client,'clock',data={'days':2})
    with connect() as c:
        assert one(c,'SELECT status FROM tasks WHERE id=?',(reminder['id'],))['status']=='pending'
        c.execute("UPDATE meta SET value='2027-01-11T19:00' WHERE key='clock'")
    post(client,'approve',reminder['id'],expected=409)
    post(client,'clock',data={'days':1})
    with connect() as c:
        c.execute("UPDATE meta SET value='2027-01-12T10:00' WHERE key='clock'")
    assert post(client,'approve',reminder['id'])['status']=='sent'
    post(client,'approve',reminder['id'],expected=409)


def test_pilot_freezes_unique_households_and_excludes_usual_care(client):
    with connect() as c:
        # Two very old but still eligible opportunities for the same household.
        for index in range(2):
            quote=f'EXTRA-{index}'
            insert(c,'opportunities',id=quote,customer='C0000',created='2026-11-07T10:00',status='open')
            insert(c,'options',id=f'EXTRA-OPTION-{index}',opportunity=quote,amount=900000,cost=675000)
    post(client,'pilot')
    with connect() as c:
        assert c.execute('SELECT count(*) FROM pilot').fetchone()[0]==50
        assert c.execute("SELECT count(*) FROM pilot WHERE customer='C0000'").fetchone()[0]==1
        usual=one(c,"SELECT opportunity FROM pilot WHERE cohort='usual care'")
    post(client,'review_quote',usual['opportunity'],expected=409)
