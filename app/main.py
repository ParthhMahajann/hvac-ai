import uuid, json, http.client, csv, io, time
import secrets
from flask import request, session
from datetime import timedelta
from .http_local import LocalAPI, HTTPException, Header, Depends, StreamingResponse, StaticFiles


from pydantic import BaseModel
from .db import *
from .seed import seed
from .policy import SERVICE_ZONES, accepts_option, safety_risk, requests_suppression, recovery_eligibility
from .migrate import migrate
from .agents import get_context, analyze, persist_run, configured_model, provider_mode
from .exports import safe_row
from . import outreach
app=LocalAPI(title="HVAC Revenue Operations")
app.secret_key = secrets.token_bytes(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Strict', MAX_CONTENT_LENGTH=4_000_000)

seed()
migrate()
from . import office, reviews
office.register(app)
reviews.register(app)
if os.environ.get('HVAC_EXPECT_OFFICE') and app.config.get('OFFICE') != os.environ['HVAC_EXPECT_OFFICE']:
    raise RuntimeError('Office identity mismatch')

@app.post('/api/session')
def demo_session():
    payload=request.get_json(silent=True) or {}
    if not isinstance(payload,dict):fail('Session must be an object',422)
    branch=payload.get('branch')
    role=payload.get('role')
    if payload.get('confirmed') is not True or branch not in ('CLT','RDU') or role not in ('owner','manager','advisor','technician'):
        fail('Choose and confirm a local demo identity',422)
    session.clear()
    session.update(branch=branch,role=role)
    return {'message':'Local demo session started'}

@app.before_request
def require_demo_session():
    if request.method=='POST':
        origin=request.headers.get('Origin')
        if origin and origin!=request.host_url.rstrip('/'):
            fail('Cross-origin action rejected',403)
    if request.path.startswith('/api/') and request.path not in ('/api/health','/api/session','/api/access','/api/login'):
        if 'role' not in session:fail('Start a local demo session',401)
        if request.headers.get('X-Demo-Role',session['role'])!=session['role'] or request.headers.get('X-Demo-Branch',session['branch'])!=session['branch']:
            fail('Demo identity differs from session',403)
def uid(prefix):return prefix+uuid.uuid4().hex[:10]
def fail(msg,code=409):raise HTTPException(code,msg)
def scope(x_demo_branch:str=Header('CLT'),x_demo_role:str=Header('owner')):
    if x_demo_branch not in ('CLT','RDU') or x_demo_role not in ('owner','manager','advisor','technician'):fail('Invalid demo role or branch',403)
    return x_demo_branch,x_demo_role
def scoped(c,table,id,branch):
    joins={'customers':'','jobs':'','opportunities':'','leads':'','tasks':'','memberships':'','equipment':'','reviews':'','calls':''}
    if table=='customers':r=one(c,"SELECT * FROM customers WHERE id=? AND branch=?",(id,branch))
    elif table=='invoices':r=one(c,"SELECT i.* FROM invoices i JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE i.id=? AND u.branch=?",(id,branch))
    else:r=one(c,f"SELECT t.* FROM {table} t JOIN customers u ON t.customer=u.id WHERE t.id=? AND u.branch=?",(id,branch))
    if not r:fail('Record not found in branch',404)
    return r
def audit(c,customer,action,detail,role='system',status='complete'):
    insert(c,'audit',id=uid('A-'),customer=customer,created=now(c),actor=role,action=action,detail=detail,status=status)
def task(c,customer,kind,detail,evidence='',opp=None,due=None,status='pending'):
    t=uid('T-');insert(c,'tasks',id=t,customer=customer,created=now(c),kind=kind,status=status,detail=detail,evidence=evidence,due=due or now(c),opportunity=opp);return t
def model_status():
    if provider_mode()!='ollama':return {'mode':'fallback','model':None,'reason':'Local inference disabled'}
    try:
        conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=.5)
        try:
            conn.request('GET','/api/tags'); models=json.loads(conn.getresponse().read())['models']
        finally:conn.close()
        selected=configured_model()
        present=any(m['name']==selected for m in models)
        return {'mode':'local' if present else 'fallback','model':selected if present else None}
    except Exception:return {'mode':'fallback','model':None}
def classify(message):
    m=message.lower()
    if safety_risk(message):return 'emergency'
    if any(s in m for s in ['warranty','labor','coverage']):return 'warranty'
    if any(s in m for s in ['financ','price','cost','expensive']):return 'financing'
    if 'maintenance' in m or 'tune-up' in m:return 'maintenance'
    if 'replace' in m:return 'replacement'
    if 'callback' in m or 'call me' in m:return 'timing'
    return 'repair'
def proposal(message,evidence):
    category=classify(message)
    base={'category':category,'mode':'fallback','draft':'An advisor will verify your question and contact you. No terms or appointment have been confirmed.','reason':'Deterministic safety and evidence rules; human review required','evidence':evidence}
    if category=='emergency':
        base['draft']='Leave the affected area if safe, contact emergency services or the gas utility from a safe location, and await qualified help. A human manager will be alerted.';return base
    if requests_suppression(message):
        return {**base,'category':'suppression','mode':'policy','draft':'Contact suppression recorded. Staff review required; no outreach will be sent.','reason':'Customer requested no contact'}
    if model_status()['mode']=='local':
        context={'quote':{'id':evidence},'options':[],'verified_facts':None,
                 'source_ids':[evidence],'interactions':[]}
        result=analyze(context,message)
        if result['mode']=='fallback':result['category']=category
        base.update(result)
    return base
def eligibility(c,q,channel=None):
    return recovery_eligibility(c,q,channel)
def send(c,t,role,channel='email',delivery=None):
    u=one(c,'SELECT * FROM customers WHERE id=?',(t['customer'],))
    purpose=outreach.PURPOSES[t['kind']]
    if delivery:
        channel=delivery['channel']
    if channel not in outreach.CHANNELS:fail('Choose email or SMS',422)
    recipient=outreach.permission(c,u,channel,purpose)
    q=one(c,'SELECT * FROM opportunities WHERE id=?',(t['opportunity'],)) if t['opportunity'] else None
    reason=eligibility(c,q,channel) if q else 'eligible'
    if reason=='eligible' and (not recipient or delivery and delivery['recipient']!=recipient):
        reason='Recipient or channel/purpose permission changed'
    if reason=='eligible' and delivery and dt(now(c))>dt(delivery['approved_at'])+timedelta(hours=48):
        reason='Approval expired during the retry window'
    if reason=='eligible' and delivery and q and q['owner'] and q['owner']!=delivery['advisor']:
        reason='Assigned advisor changed after approval'
    if reason!='eligible':
        if delivery or u['optout'] or reason not in ('Recipient or channel/purpose permission changed','permission missing for estimate channel'):
            c.execute("UPDATE tasks SET status='blocked' WHERE id=?",(t['id'],))
            if delivery:c.execute('UPDATE outreach_deliveries SET last_reason=?,next_attempt=NULL WHERE task=?',(reason,t['id']))
            audit(c,u['id'],'send_blocked',reason,role,'blocked');return 'blocked'
        fail(reason)
    if one(c, "SELECT id FROM leads WHERE customer=? AND status='escalated'", (u['id'],)):
        fail('Safety escalation requires human resolution')
    if t['kind'] in ('recovery','reminder') and not one(c,'SELECT opportunity FROM verifications WHERE opportunity=?',(t['opportunity'],)):
        fail('Advisor verification required')
    cutoff=stamp(dt(now(c))-timedelta(days=7))
    if q and t['kind'] in ('recovery','reminder'):
        conflicting=one(c,"""SELECT id FROM tasks WHERE customer=? AND opportunity<>?
                              AND kind IN ('recovery','reminder') AND
                              (status='sent' AND created>=? OR status IN ('scheduled','retry_pending'))""",(u['id'],q['id'],cutoff))
        if conflicting:fail('A different recovery sequence is active for this household')
    if t['kind']=='reminder' and dt(now(c))<dt(t['due']):fail('Reminder is not due')
    if t['kind']=='reminder' and one(c,"SELECT id FROM interactions WHERE customer=? AND direction='inbound' AND rowid>coalesce((SELECT max(rowid) FROM interactions WHERE customer=? AND direction='outbound'),0)",(u['id'],u['id'])):
        fail('Customer reply requires a fresh advisor review')
    d=dt(now(c))
    if d.weekday()>=5 or not 8<=d.hour<18:fail('Outside local business hours')
    advisor=outreach.available_advisor(c,u['branch'],delivery['advisor'] if delivery else q['owner'] if q else None)
    if not advisor:fail('Assigned advisor is unavailable or has reached daily outreach capacity')
    if not delivery:
        delivery=dict(task=t['id'],branch=u['branch'],channel=channel,purpose=purpose,
                      recipient=recipient,draft=t['detail'],approved_by=role,approved_at=now(c),advisor=advisor,attempts=0)
        insert(c,'outreach_deliveries',**delivery)
    status=outreach.attempt(c,t,delivery)
    if status=='sent' and t['kind']=='recovery':
        task(c,u['id'],'reminder','Checking whether you would like an advisor callback.',t['id'],t['opportunity'],business_days(now(c),5),'scheduled')
    return status


def retry_outreach(c,t,role):
    delivery=one(c,'SELECT * FROM outreach_deliveries WHERE task=?',(t['id'],))
    if not delivery or t['status']!='retry_pending' or not delivery['next_attempt'] or delivery['next_attempt']>now(c):
        fail('No approved retry is due')
    return send(c,t,role,delivery=delivery)
def available(c,branch,customer,service,start,duration,tech=None,exclude_job=None):
    d=dt(start)
    if d.weekday()>=5 or d.hour<8 or d+timedelta(minutes=duration)>d.replace(hour=17,minute=0):return []
    u=scoped(c,'customers',customer,branch)
    if u['zone'] not in SERVICE_ZONES:return []
    latest=one(c,'SELECT service FROM leads WHERE customer=? ORDER BY created DESC,rowid DESC LIMIT 1',(customer,))
    if latest and latest['service']=='service_area_review':return []
    staff=rows(c,"SELECT * FROM staff WHERE branch=? AND role='technician' AND skill=? AND (zone=? OR zone='all')",(branch,service,u['zone']))
    result=[]
    for s in staff:
        if tech and s['id']!=tech:continue
        jobs=rows(c,"SELECT * FROM jobs WHERE tech=? AND id<>? AND status NOT IN ('cancelled','complete')",(s['id'],exclude_job or ''))
        if not any(d<dt(j['start'])+timedelta(minutes=j['duration']+30) and d+timedelta(minutes=duration+30)>dt(j['start']) for j in jobs):result.append(s)
    return result
def summary(c,branch):
    def scalar(sql):return c.execute(sql,(branch,)).fetchone()[0] or 0
    return {'customers':scalar('SELECT count(*) FROM customers WHERE branch=?'),'leads':scalar("SELECT count(*) FROM leads l JOIN customers u ON u.id=l.customer WHERE u.branch=?"),'pipeline':scalar("SELECT sum((SELECT min(amount) FROM options WHERE opportunity=q.id)) FROM opportunities q JOIN customers u ON u.id=q.customer WHERE u.branch=? AND q.status='open'"),'open_quotes':scalar("SELECT count(*) FROM opportunities q JOIN customers u ON u.id=q.customer WHERE u.branch=? AND q.status='open'"),'collected':scalar("SELECT sum(p.amount) FROM payments p JOIN invoices i ON i.id=p.invoice JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE u.branch=?"),'completed':scalar("SELECT count(*) FROM jobs j JOIN customers u ON u.id=j.customer WHERE u.branch=? AND j.status='complete'"),'contribution':scalar("SELECT sum((SELECT coalesce(sum(amount),0) FROM payments WHERE invoice=i.id)-j.cost) FROM invoices i JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE u.branch=?"),'pending':scalar("SELECT count(*) FROM tasks t JOIN customers u ON u.id=t.customer WHERE u.branch=? AND t.status='pending'"),'scheduled':scalar("SELECT count(*) FROM jobs j JOIN customers u ON u.id=j.customer WHERE u.branch=? AND j.status='scheduled'")}
@app.get('/api/health')
def health():return {'status':'ok','local_only':True,'model':model_status()}
@app.get('/api/workspace')
def workspace(s=Depends(scope)):
    with connect() as c:
        return {'clock':now(c),'brand':one(c,"SELECT value FROM meta WHERE key='brand'")['value'],
                'branch':s[0],'role':s[1],'local_only':True}
@app.get('/api/dashboard')
def dashboard(s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    with connect() as c:
        metrics=summary(c,s[0])
        quotes=listing(c,'opportunities',s[0])
        eligible=[q for q in quotes if q['eligibility']=='eligible']
        metrics.update(eligible_count=len(eligible),eligible_pipeline=sum(q['value'] or 0 for q in eligible))
        return {'metrics':metrics,'clock':now(c),'brand':one(c,"SELECT value FROM meta WHERE key='brand'")['value'],'model':model_status(),'activity':rows(c,"SELECT a.* FROM audit a JOIN customers u ON u.id=a.customer WHERE u.branch=? ORDER BY a.created DESC,a.id DESC LIMIT 12",(s[0],))}

@app.get('/api/advisor-capacity')
def advisor_capacity(s=Depends(scope)):
    if s[1]=='technician':fail('Office role required',403)
    with connect() as c:return {'advisors':outreach.capacity(c,s[0],now(c))}
TABLES={'leads','customers','opportunities','jobs','invoices','payments','interactions','calls','memberships','reviews','equipment','tasks','audit','staff','pilot','waitlist','warranties'}
def listing(c,table,branch):
    if table in ('customers','staff'):return rows(c,f'SELECT * FROM {table} WHERE branch=?',(branch,))
    if table=='invoices':return rows(c,"SELECT i.*,j.customer,u.name,(SELECT coalesce(sum(amount),0) FROM payments WHERE invoice=i.id) AS paid FROM invoices i JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE u.branch=?",(branch,))
    if table=='payments':return rows(c,"SELECT p.* FROM payments p JOIN invoices i ON i.id=p.invoice JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE u.branch=?",(branch,))
    if table=='warranties':return rows(c,"SELECT w.* FROM warranties w JOIN equipment e ON e.id=w.equipment JOIN customers u ON u.id=e.customer WHERE u.branch=?",(branch,))
    if table=='tasks':
        return rows(c,"""SELECT t.*,u.name,u.zone AS customer_zone,d.channel,d.purpose,d.advisor,
                         d.attempts,d.next_attempt,d.last_reason FROM tasks t JOIN customers u ON u.id=t.customer
                         LEFT JOIN outreach_deliveries d ON d.task=t.id WHERE u.branch=?""",(branch,))
    result=rows(c,f'SELECT t.*,u.name,u.zone AS customer_zone FROM {table} t JOIN customers u ON u.id=t.customer WHERE u.branch=?',(branch,))
    if table=='opportunities':
        for q in result:
            age=(dt(now(c))-dt(q['created'])).days if q['created'] else None
            q.update(eligibility=eligibility(c,q),value=one(c,'SELECT min(amount) AS value FROM options WHERE opportunity=?',(q['id'],))['value'])
            q['priority']=max(0,60-age)+(20 if q['objection']=='timing' else 10) if age is not None else 0
            q['priority_reason']=f"Estimate age {age} days; recorded objection {q['objection']}; eligibility {q['eligibility']}" if age is not None else 'Estimate date missing. Review source record.'
        result.sort(key=lambda q:(q['eligibility']!='eligible',-q['priority'],q['id']))
    return result
@app.get('/api/list/{table}')
def list_records(table:str,q:str='',page:int=1,limit:int=25,s=Depends(scope)):
    if s[1]=='technician' and table not in ('jobs','equipment','staff'):fail('Role not permitted',403)
    if table not in TABLES:fail('Unknown table',404)
    with connect() as c:
        data=listing(c,table,s[0])
        if q:data=[r for r in data if q.lower() in json.dumps(r).lower()]
        return {'total':len(data),'rows':data[max(0,page-1)*limit:max(0,page-1)*limit+min(limit,100)]}
@app.get('/api/export/{table}')
def export(table:str,s=Depends(scope)):
    if s[1]=='technician' and table not in ('jobs','equipment','staff'):fail('Role not permitted',403)
    if table not in TABLES:fail('Unknown table',404)
    with connect() as c:data=listing(c,table,s[0])
    out=io.StringIO()
    if data:
        w=csv.DictWriter(out,fieldnames=list(data[0]));w.writeheader();w.writerows(safe_row(r) for r in data)
    return StreamingResponse(iter([out.getvalue()]),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename={table}.csv'})
@app.get('/api/customer/{id}')
def customer(id:str,s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    with connect() as c:
        u=scoped(c,'customers',id,s[0])
        return {'customer':u,**{t:rows(c,f'SELECT * FROM {t} WHERE customer=?',(id,)) for t in ['equipment','leads','opportunities','jobs','interactions','calls','memberships','reviews','tasks']},'invoices':rows(c,'SELECT i.* FROM invoices i JOIN jobs j ON j.id=i.job WHERE j.customer=?',(id,)),'permissions':rows(c,'SELECT * FROM contact_permissions WHERE customer=? ORDER BY channel,purpose',(id,))}
@app.get('/api/quote/{id}')
def quote(id:str,s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    with connect() as c:
        q=scoped(c,'opportunities',id,s[0])
        runs=rows(c,'SELECT * FROM agent_runs WHERE opportunity=? AND branch=? ORDER BY created DESC',(id,s[0])) if one(c,"SELECT name FROM sqlite_master WHERE name='agent_runs'") else []
        options=rows(c,'SELECT * FROM options WHERE opportunity=?',(id,))
        reply=one(c,"SELECT id,message,created FROM interactions WHERE customer=? AND direction='inbound' ORDER BY created DESC,rowid DESC LIMIT 1",(q['customer'],))
        eligible_options=[]
        if q['status']=='open' and q['created'] and reply and reply['created'] and dt(reply['created'])>=dt(q['created']) and not one(c,'SELECT opportunity FROM acceptances WHERE evidence=?',(reply['id'],)):
            eligible_options=[option['id'] for option in options if accepts_option(reply['message'],option['label'])]
        return {'quote':q,'eligibility':eligibility(c,q),'options':options,'tasks':rows(c,'SELECT * FROM tasks WHERE opportunity=?',(id,)),'agent_runs':runs,'acceptance_options':eligible_options}
class Action(BaseModel):
    action:str
    id:str=''
    data:dict={}
    event_id:str=''
@app.post('/api/action')
def action(a:Action,s=Depends(scope)):
    branch,role=s; d=a.data;k=a.action; id=a.id
    if role=='technician' and k not in ('job_status','equipment_verify'):fail('Role not permitted',403)
    if k in ('reset','clock','pilot','settings','payment','advisor_capacity','simulate_delivery_fault') and role not in ('owner','manager'):fail('Manager required',403)
    if k=='reset':
        if d.get('confirm')!='RESET':fail('Confirmation required')
        seed(True);migrate();return {'message':'Demo restored'}
    context=None;analysis=None
    intake=None;intake_id=None;intake_started=time.monotonic()
    if k=='lead':
        message=str(d.get('message','')).strip()
        if not message or not d.get('name') or len(message)>5000:fail('Name and message (up to 5000 characters) required',422)
        email=str(d.get('email','')).strip().lower()
        if email and not outreach.recipient_for({'email':email},'email'):fail('Use a fictional .test email',422)
        intake_id=uid('L-')
        # Inference is read-only and must not hold SQLite's write lock.
        intake=proposal(message,intake_id)
    if k=='review_quote':
        with connect() as reader:
            q=scoped(reader,'opportunities',id,branch)
            if eligibility(reader,q)!='eligible':fail(eligibility(reader,q))
            active=one(reader,"SELECT id FROM tasks WHERE opportunity=? AND kind='recovery' AND status IN ('pending','sent','scheduled','retry_pending','failed')",(id,))
            if not active:context=get_context(reader,id,branch)
        if context:
            analysis=analyze(context,context['quote']['evidence'])
            if analysis['mode']=='fallback':analysis['category']=classify(context['quote']['evidence'])
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        prior=one(c,'SELECT * FROM events WHERE id=?',(a.event_id,)) if a.event_id else None
        if prior:
            if k=='payment' and prior['detail']!=json.dumps({'branch':branch,'invoice':id,'data':d},sort_keys=True):fail('Payment identity already used for a different action')
            return {'message':'Duplicate event ignored'}
        result={};u=None
        if k=='lead':
            message=str(d.get('message','')).strip()
            if not message or not d.get('name'):fail('Name and message required',422)
            email=str(d.get('email','')).strip().lower()
            found=one(c,'SELECT * FROM customers WHERE email=? AND branch=?',(email,branch)) if email else None
            u=found['id'] if found else uid('C-')
            zone=d.get('zone',found['zone'] if found else 'North')
            if not found:insert(c,'customers',id=u,branch=branch,name=str(d['name'])[:100],email=email or u+'@example.test',phone='704-555-0100',zone=zone,consent=int(d.get('consent') is True))
            if not found and d.get('consent') is True:
                customer_record=scoped(c,'customers',u,branch)
                if outreach.recipient_for(customer_record,'email'):
                    for purpose in ('estimate','feedback'):
                        outreach.record_permission(c,customer_record,'email',purpose,True,'fictional intake confirmation')
            if zone not in SERVICE_ZONES and not safety_risk(message):
                p={'category':'service_area_review','mode':'policy','draft':'Staff must confirm service coverage before offering an appointment.','evidence':u,'reason':'Outside or unknown service area'}
            else:
                p=intake
            lid=intake_id
            emergency=p['category']=='emergency'
            suppressed=requests_suppression(message)
            if suppressed:c.execute('UPDATE customers SET optout=1 WHERE id=?',(u,))
            if suppressed or emergency:
                c.execute("UPDATE tasks SET status='blocked' WHERE customer=? AND kind IN ('recovery','reminder','retention','review','collection') AND status IN ('pending','scheduled','paused','retry_pending','approved')",(u,))
            else:
                c.execute("UPDATE tasks SET status='paused' WHERE customer=? AND kind IN ('recovery','reminder') AND status IN ('pending','scheduled','retry_pending')",(u,))
            if suppressed and not emergency:
                p={'category':'suppression','mode':'policy','draft':'Contact suppression recorded. Staff review required; no outreach will be sent.','evidence':lid,'reason':'Customer requested no contact'}
            lead_status='escalated' if emergency else 'needs review' if p['category']=='service_area_review' else 'qualified'
            advisor=one(c,"SELECT id FROM staff WHERE branch=? AND role='advisor' ORDER BY id LIMIT 1",(branch,))
            owner='manager' if emergency or not advisor else advisor['id']
            insert(c,'leads',id=lid,customer=u,created=now(c),source=d.get('source','web'),service=p['category'],message=message,status=lead_status,priority='urgent' if emergency else 'normal',owner=owner,response_seconds=round(time.monotonic()-intake_started))
            insert(c,'interactions',id=uid('M-'),customer=u,created=now(c),channel=d.get('source','web'),direction='inbound',message=message,status='demo')
            if d.get('source')=='call':insert(c,'calls',id=uid('CALL-'),customer=u,created=now(c),transcript=message,status='recorded')
            result={'id':lid,'customer':u,'proposal':p,'task':task(c,u,'emergency' if p['category']=='emergency' else 'intake',p['draft'],lid)}
        elif k=='review_quote':
            q=scoped(c,'opportunities',id,branch);u=q['customer']
            if eligibility(c,q)!='eligible':fail(eligibility(c,q))
            existing = one(c,"SELECT id FROM tasks WHERE opportunity=? AND kind='recovery' AND status IN ('pending','sent','scheduled','retry_pending','failed')",(id,))
            if existing:
                return {'message':'Existing recovery review','task':existing['id'],'proposal':{'mode':'existing'}}
            if context is None:fail('Recovery context changed; review again')
            run_id=persist_run(c,analysis,context)
            p=analysis
            result={'proposal':p,'task':task(c,u,'recovery',p['draft'],q['evidence'],id),'callback':task(c,u,'callback','Advisor verify unknown terms',id,id)}
            result['run']=run_id
        elif k=='verify_quote':
            q=scoped(c,'opportunities',id,branch);u=q['customer']
            facts=str(d.get('facts','')).strip()
            if role not in ('owner','manager','advisor') or not facts:fail('Advisor and verified facts required')
            c.execute('INSERT OR REPLACE INTO verifications VALUES (?,?,?,?)',(id,facts,role,now(c)))
        elif k=='approve':
            t=scoped(c,'tasks',id,branch);u=t['customer']
            if t['status']!='pending':fail('Task is not pending')
            if d.get('draft'):c.execute('UPDATE tasks SET detail=? WHERE id=?',(str(d['draft']),id));t['detail']=str(d['draft'])
            if t['kind'] in outreach.PURPOSES:result={'status':send(c,t,role,d.get('channel','email'))}
            else:c.execute("UPDATE tasks SET status='complete' WHERE id=?",(id,))
        elif k=='retry_outreach':
            t=scoped(c,'tasks',id,branch);u=t['customer']
            result={'status':retry_outreach(c,t,role)}
        elif k=='contact_permission':
            customer_record=scoped(c,'customers',id,branch);u=id
            if d.get('confirmed') is not True:fail('Confirm the recorded customer permission',422)
            outreach.record_permission(c,customer_record,d.get('channel'),d.get('purpose'),d.get('allowed'),'staff confirmation')
            result={'channel':d['channel'],'purpose':d['purpose'],'allowed':d['allowed']}
        elif k=='advisor_capacity':
            advisor=one(c,"SELECT id FROM staff WHERE id=? AND branch=? AND role='advisor'",(id,branch))
            if not advisor:fail('Advisor not found in this branch',404)
            limit=d.get('daily_limit');enabled=d.get('enabled')
            if type(limit) is not int or not 0<=limit<=100 or type(enabled) is not bool:
                fail('Select availability and a whole daily limit from 0 to 100',422)
            c.execute('INSERT OR REPLACE INTO advisor_capacity VALUES (?,?,?)',(id,int(enabled),limit))
            audit(c,None,'advisor_capacity',json.dumps({'branch':branch,'advisor':id,**d}),role)
        elif k=='simulate_delivery_fault':
            t=scoped(c,'tasks',id,branch);u=t['customer']
            count=d.get('attempts')
            if t['kind'] not in outreach.PURPOSES or t['status'] not in ('pending','retry_pending'):
                fail('Choose a pending local outreach delivery')
            if type(count) is not int or not 0<=count<=outreach.MAX_ATTEMPTS:
                fail('Choose between zero and three simulated failures',422)
            c.execute('INSERT OR REPLACE INTO simulated_delivery_faults VALUES (?,?)',(id,count))
            result={'simulated_failures':count}
        elif k=='reject':
            t=scoped(c,'tasks',id,branch);u=t['customer'];c.execute("UPDATE tasks SET status='rejected' WHERE id=? AND status IN ('pending','retry_pending','failed')",(id,))
        elif k in ('reply','optout'):
            u=scoped(c,'customers',id,branch)['id'];message=str(d.get('message','Opt out' if k=='optout' else 'Interested'))
            if k=='optout' or requests_suppression(message):
                c.execute('UPDATE customers SET optout=1 WHERE id=?',(u,))
                c.execute("UPDATE tasks SET status='blocked' WHERE customer=? AND status IN ('pending','scheduled','retry_pending')",(u,))
            else:c.execute("UPDATE tasks SET status='paused' WHERE customer=? AND kind IN ('recovery','reminder') AND status IN ('scheduled','pending','retry_pending')",(u,))
            insert(c,'interactions',id=uid('M-'),customer=u,created=now(c),channel='email',direction='inbound',message=message,status='simulated')
            if safety_risk(message):
                if not one(c,"SELECT id FROM leads WHERE customer=? AND status='escalated'",(u,)):
                    lid=uid('L-')
                    insert(c,'leads',id=lid,customer=u,created=now(c),source='reply',service='emergency',message=message,status='escalated',priority='urgent',owner='manager',response_seconds=0)
                    result={'proposal':proposal(message,u),'task':task(c,u,'emergency',proposal(message,u)['draft'],lid)}
                c.execute("UPDATE tasks SET status='blocked' WHERE customer=? AND kind IN ('recovery','reminder','retention','review','collection') AND status IN ('scheduled','pending','paused','retry_pending')",(u,))
        elif k=='select_option':
            q=scoped(c,'opportunities',id,branch);u=q['customer']
            if q['status']!='open':fail('Quote not open')
            opt=one(c,'SELECT * FROM options WHERE id=? AND opportunity=?',(d.get('option'),id))
            if not opt:fail('Invalid option')
            evidence=one(c,"SELECT * FROM interactions WHERE id=? AND customer=? AND direction='inbound'",(d.get('evidence'),u))
            if d.get('confirmed') is not True or not evidence:fail('Recorded customer acceptance and confirmation required')
            latest=one(c,"SELECT id FROM interactions WHERE customer=? AND direction='inbound' ORDER BY created DESC,rowid DESC LIMIT 1",(u,))
            if not q['created'] or not evidence['created'] or not latest or latest['id']!=evidence['id'] or dt(evidence['created'])<dt(q['created']):
                fail('Use the latest customer reply recorded after this estimate')
            if one(c,'SELECT opportunity FROM acceptances WHERE evidence=?',(evidence['id'],)):
                fail('This customer reply was already used to record an acceptance')
            if not accepts_option(evidence['message'],opt['label']):
                fail('Record a clear standalone customer acceptance of the exact option')
            insert(c,'acceptances',opportunity=id,option=opt['id'],evidence=evidence['id'],created=now(c))
            c.execute("UPDATE opportunities SET selected=?,status='accepted' WHERE id=?",(opt['id'],id))
        elif k=='book':
            u=scoped(c,'customers',id,branch)['id'];service=d.get('service','repair');start=d.get('start');duration=int(d.get('duration',120))
            if one(c,"SELECT id FROM leads WHERE customer=? AND status='escalated'",(u,)):fail('Safety escalation requires human resolution before booking')
            if d.get('waitlist'):
                original=scoped(c,'jobs',d.get('cancelled_job'),branch)
                if original['status']!='cancelled' or original['service']!=service or original['start']!=start or original['tech']!=d.get('tech'):
                    fail('Confirm the original cancelled slot to fill it from the waitlist')
                duration=original['duration']
                w=one(c,'SELECT * FROM waitlist WHERE customer=?',(u,))
                customer_record=scoped(c,'customers',u,branch)
                if not w or w['status']!='waiting' or w['service']!=service or not customer_record['consent'] or customer_record['optout']:fail('Waitlist permission or fit invalid')
            if d.get('confirmed') is not True or duration not in (60,90,120,180,240) or not start or dt(start)<dt(now(c)):fail('Valid customer confirmation and future slot required')
            ts=available(c,branch,u,service,start,duration,d.get('tech'))
            if not ts:fail('No eligible technician / slot')
            opp=d.get('opportunity') or None;amount=35000;cost=18000
            if opp:
                q=scoped(c,'opportunities',opp,branch)
                if q['customer']!=u or q['status']!='accepted':fail('Accepted quote required')
                if not one(c,'SELECT opportunity FROM acceptances WHERE opportunity=? AND option=?',(opp,q['selected'])):fail('Recorded exact-option customer acceptance required before booking')
                o=one(c,'SELECT * FROM options WHERE id=?',(q['selected'],));amount=o['amount'];cost=o['cost']
                c.execute("UPDATE opportunities SET status='sold' WHERE id=?",(opp,))
            j=uid('J-');insert(c,'jobs',id=j,customer=u,opportunity=opp,tech=ts[0]['id'],start=start,duration=duration,service=service,zone=ts[0]['zone'],status='scheduled',amount=amount,cost=cost,notes='Customer confirmed locally');result={'id':j,'tech':ts[0]['name']}
            if d.get('waitlist'):c.execute("UPDATE waitlist SET status='booked' WHERE customer=?",(u,))
        elif k=='reschedule':
            j=scoped(c,'jobs',id,branch);u=j['customer']
            if j['status']!='scheduled' or d.get('confirmed') is not True:fail('Scheduled job and customer confirmation required')
            if one(c,"SELECT id FROM leads WHERE customer=? AND status='escalated'",(u,)):fail('Safety escalation requires human resolution before rescheduling')
            start=d.get('start','')
            if dt(start)<dt(now(c)):fail('Future slot required')
            ts=available(c,branch,u,j['service'],start,j['duration'],d.get('tech'),exclude_job=id)
            if not ts:fail('Slot not available')
            c.execute('UPDATE jobs SET start=?,tech=? WHERE id=?',(start,ts[0]['id'],id));result={'id':id}
        elif k=='job_status':
            j=scoped(c,'jobs',id,branch);u=j['customer'];target=d.get('status')
            transitions={'scheduled':['dispatched','cancelled'],'dispatched':['en route','cancelled'],'en route':['in progress'],'in progress':['complete']}
            if target not in transitions.get(j['status'],[]):fail('Invalid job transition')
            if target in ('en route','in progress','complete') and dt(now(c))<dt(j['start']):
                fail('Advance demo clock to scheduled start before field work')
            if target=='complete' and not str(d.get('notes','')).strip():fail('Completion notes required')
            c.execute('UPDATE jobs SET status=?,notes=? WHERE id=?',(target,d.get('notes',j['notes']),id))
            if target=='cancelled' and j['opportunity']:
                c.execute("UPDATE opportunities SET status='accepted' WHERE id=? AND status='sold'",(j['opportunity'],))
            if target=='complete':
                inv=uid('I-');insert(c,'invoices',id=inv,job=id,issued=now(c),due=stamp(dt(now(c))+timedelta(days=15)),total=j['amount'],status='unpaid');result={'invoice':inv}
                result['review_task']=task(c,u,'review','Please share your honest feedback about your service.',id)
        elif k=='payment':
            i=scoped(c,'invoices',id,branch);j=one(c,'SELECT * FROM jobs WHERE id=?',(i['job'],));u=j['customer']
            if not a.event_id:fail('Payment event identity required',422)
            if type(d.get('amount')) is not int or d.get('approved') is not True:fail('Strict approval and integer cents required',422)
            amt=d['amount']; paid=c.execute('SELECT coalesce(sum(amount),0) FROM payments WHERE invoice=?',(id,)).fetchone()[0]
            if not d.get('approved') or amt==0 or not 0<=paid+amt<=i['total']:fail('Approval required; amount outside invoice balance')
            insert(c,'payments',id=uid('P-'),invoice=id,created=now(c),amount=amt,kind='payment' if amt>0 else 'refund')
            net=paid+amt;status='paid' if net==i['total'] else 'partial' if net else 'unpaid'
            c.execute('UPDATE invoices SET status=? WHERE id=?',(status,id));result={'paid':net,'balance':i['total']-net,'status':status}
        elif k=='renewal':
            m=scoped(c,'memberships',id,branch);u=m['customer']
            if 'confirmed' in d and type(d['confirmed']) is not bool:fail('Use explicit renewal confirmation',422)
            if dt(m['expires'])>dt(now(c))+timedelta(days=30):
                return {'message':'Current membership term is active and not yet due','expires':m['expires']}
            evidence=f'{id}|{m["expires"]}'
            if d.get('confirmed') is True:
                expires=stamp(max(dt(m['expires']),dt(now(c)))+timedelta(days=365))
                c.execute("UPDATE memberships SET expires=?,status='active' WHERE id=?",(expires,id))
                c.execute("UPDATE tasks SET status='complete' WHERE kind='retention' AND evidence IN (?,?) AND status IN ('pending','scheduled')",(id,evidence))
                result={'expires':expires}
            else:
                customer_record=scoped(c,'customers',u,branch)
                if not customer_record['consent'] or customer_record['optout']:fail('Renewal outreach permission required')
                existing=one(c,"SELECT id FROM tasks WHERE customer=? AND kind='retention' AND evidence IN (?,?) AND status IN ('pending','scheduled','sent')",(u,id,evidence))
                result={'task':existing['id'] if existing else task(c,u,'retention','Your maintenance plan is due for renewal.',evidence)}
        elif k=='equipment_verify':
            e=scoped(c,'equipment',id,branch);u=e['customer']
            if not d.get('serial'):fail('Serial must be verified')
            c.execute('UPDATE equipment SET serial=?,verified=1 WHERE id=?',(d['serial'],id))
        elif k=='feedback':
            j=scoped(c,'jobs',id,branch);u=j['customer'];rating=int(d.get('rating',0))
            if j['status']!='complete' or not 1<=rating<=5:fail('Valid completed job and rating required')
            insert(c,'reviews',id=uid('R-'),customer=u,job=id,created=now(c),rating=rating,comment=str(d.get('comment','')),status='complaint' if rating<4 else 'received')
            if rating<4:result={'task':task(c,u,'complaint','Manager review feedback',id)}
        elif k=='clock':
            if 'minutes' in d:
                minutes=d['minutes']
                if 'days' in d or type(minutes) is not int or not 1<=minutes<=1440:
                    fail('Choose one advance of 1–1440 minutes',422)
                advance=timedelta(minutes=minutes)
            else:
                days=d.get('days',1)
                if type(days) is not int or not 1<=days<=60:fail('Choose 1–60 days',422)
                advance=timedelta(days=days)
            c.execute("UPDATE meta SET value=? WHERE key='clock'",(stamp(dt(now(c))+advance),))
            for t in rows(c,"SELECT t.* FROM tasks t JOIN customers u ON u.id=t.customer WHERE u.branch=? AND t.status='scheduled' AND due<=?",(branch,now(c))):
                customer=one(c,'SELECT * FROM customers WHERE id=?',(t['customer'],))
                status='blocked' if customer['optout'] or not customer['consent'] else 'pending'
                c.execute('UPDATE tasks SET status=? WHERE id=?',(status,t['id']))
            retries=[]
            for t in rows(c,"""SELECT t.* FROM tasks t JOIN outreach_deliveries d ON d.task=t.id
                               WHERE d.branch=? AND t.status='retry_pending' AND d.next_attempt<=?
                               ORDER BY d.next_attempt,t.id LIMIT 50""",(branch,now(c))):
                try:
                    retries.append({'task':t['id'],'status':retry_outreach(c,t,role)})
                except HTTPException as exc:
                    next_check=stamp(dt(now(c))+timedelta(minutes=15))
                    c.execute('UPDATE outreach_deliveries SET last_reason=?,next_attempt=? WHERE task=?',(exc.detail,next_check,t['id']))
            result={'clock':now(c),'processed_retries':retries}
            from .assurance import daily_scan
            daily_scan(c,branch)
        elif k=='pilot':
            existing=rows(c,'SELECT p.* FROM pilot p JOIN customers u ON u.id=p.customer WHERE u.branch=?',(branch,))
            if not existing:
                eligible=[q for q in listing(c,'opportunities',branch) if q['eligibility']=='eligible']
                households={}
                for quote in sorted(eligible,key=lambda q:(q['created'],q['value'] or 0,q['id'])):
                    households.setdefault(quote['customer'],quote)
                    if len(households)==50:
                        break
                for index,quote in enumerate(households.values()):
                    cohort='enhanced' if index%2==0 else 'usual care'
                    insert(c,'pilot',customer=quote['customer'],opportunity=quote['id'],cohort=cohort,assigned=now(c))
            result={'message':'Frozen assignment saved'}
        elif k=='settings':
            c.execute("UPDATE meta SET value=? WHERE key='brand'",(str(d.get('brand','Cedar Ridge Heating & Air'))[:80],))
        else:fail('Unknown action',400)
        if u:audit(c,u,k,json.dumps(result),role)
        if a.event_id:insert(c,'events',id=a.event_id,created=now(c),kind=k,status='complete',detail=json.dumps({'branch':branch,'invoice':id,'data':d},sort_keys=True) if k=='payment' else json.dumps(result))
        return {'message':'Saved locally',**result}
@app.get('/api/slots/{customer_id}')
def slots(customer_id:str,service:str='repair',reschedule_job:str='',s=Depends(scope)):
    with connect() as c:
        duration=120
        if reschedule_job:
            job=scoped(c,'jobs',reschedule_job,s[0])
            if job['customer']!=customer_id or job['status']!='scheduled':fail('Scheduled appointment required')
            service=job['service']
            duration=job['duration']
        result=[];base=dt(now(c))
        for day in range(1,15):
            for hour in (8,11,14):
                st=stamp((base+timedelta(days=day)).replace(hour=hour,minute=0))
                for t in available(c,s[0],customer_id,service,st,duration,exclude_job=reschedule_job):result.append({'start':st,'tech':t['id'],'name':t['name']})
                if len(result)>=12:return result[:12]
        return result
@app.get('/api/pilot')
def pilot(s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    with connect() as c:
        return rows(c,"SELECT p.cohort,count(*) AS assigned,sum(CASE WHEN EXISTS(SELECT 1 FROM jobs j JOIN invoices i ON i.job=j.id WHERE j.customer=p.customer AND j.opportunity=p.opportunity AND j.status='complete' AND i.status='paid' AND i.issued>=p.assigned) THEN 1 ELSE 0 END) AS paid FROM pilot p JOIN customers u ON u.id=p.customer WHERE u.branch=? GROUP BY p.cohort",(s[0],))
@app.get('/api/waitlist/<job_id>')
def cancellation_candidates(job_id:str,s=Depends(scope)):
    with connect() as c:
        j=scoped(c,'jobs',job_id,s[0])
        if j['status']!='cancelled':fail('Cancel the job first')
        if dt(j['start'])<dt(now(c)):return []
        return [u for u in rows(c,"SELECT w.*,u.name,u.zone FROM waitlist w JOIN customers u ON u.id=w.customer WHERE u.branch=? AND u.consent=1 AND u.optout=0 AND w.status='waiting' AND w.service=? AND NOT EXISTS (SELECT 1 FROM leads l WHERE l.customer=u.id AND l.status='escalated')",(s[0],j['service'])) if available(c,s[0],u['customer'],j['service'],j['start'],j['duration'],j['tech'])]
@app.post('/api/import')
def import_csv(a:Action,s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    # Restricted fictional CRM lead fixture mapping, validate then commit.
    text=str(a.data.get('csv',''))
    if len(text)>250000:fail('CSV too large',422)
    reader=csv.DictReader(io.StringIO(text))
    expected={'external_id','name','email','zone','message','consent'}
    if not reader.fieldnames or set(reader.fieldnames)!=expected:fail('Expected columns: '+', '.join(sorted(expected)),422)
    valid=[];errors=[];seen=set()
    for n,r in enumerate(reader,2):
        if not r.get('external_id') or r['external_id'] in seen or not r.get('name') or not r.get('message') or not r.get('email','').endswith('.test') or r.get('consent') not in ('0','1') or r.get('zone') not in ('North','South','West'):errors.append(f'Row {n}: invalid or duplicate fields')
        else:valid.append(r);seen.add(r['external_id'])
    if not a.data.get('confirm'):return {'valid':len(valid),'errors':errors,'sample':valid[:5]}
    if errors:fail('Resolve validation errors before import',422)
    imported=0;duplicates=0
    for r in valid:
        result=action(Action(action='lead',data={'name':r['name'],'email':r['email'],'zone':r['zone'],'source':'CRM','message':r['message'],'consent':r['consent']=='1'},event_id='crm-'+s[0]+'-'+r['external_id']),s)
        if result['message']=='Duplicate event ignored':duplicates+=1
        else:imported+=1
    return {'imported':imported,'duplicates':duplicates,'errors':[]}
@app.get('/api/pilot-scorecard')
def pilot_scorecard(s=Depends(scope)):
    if s[1]=='technician':fail('Role not permitted',403)
    from .reports import pilot_report
    with connect() as c:
        result={}
        for days in (30,60):
            r=pilot_report(c,s[0],now(c),days)
            result[str(days)]={'complete':r.get('observation_complete',False),
                'through':r.get('through',r['as_of']), 'status':r['status'],
                'groups':{k:{'assigned':v['assigned'],'paid':v['paid'],'contribution':v['contribution_cents']} for k,v in r['groups'].items()},
                'lift_pp':r['lift_pp'],'extra_jobs':r['extra_paid_households'],
                'incremental_contribution':r['incremental_contribution_cents']}
        return result
@app.get('/api/voice-fixture')
def voice_fixture(s=Depends(scope)):
    try:
        from .voice import transcribe_fixture
        return transcribe_fixture()
    except Exception as e:fail('Offline transcription unavailable: '+str(e),503)
from .crm import register as register_crm
register_crm(app, scope, Action)
from .reports import register as register_reports
register_reports(app, scope)
from .media import register as register_media
register_media(app, scope)
from .recovery import register as register_recovery
register_recovery(app, scope)
from .assurance import register as register_assurance
register_assurance(app, scope)
app.mount('/',StaticFiles(directory=ROOT/'web',html=True),name='web')





