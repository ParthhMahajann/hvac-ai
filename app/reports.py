"""Branch-scoped recovery metrics and conservative, ledger-backed pilot reports."""
import json
import uuid
from datetime import datetime,timedelta
from flask import request
from .db import connect,rows,one,insert,now,dt,stamp
from .http_local import Depends,HTTPException
from .policy import SERVICE_ZONES, recovery_eligibility
from . import outreach

def _table(c,name):return bool(one(c,"SELECT name FROM sqlite_master WHERE type='table' AND name=?",(name,)))
def _date(c):
    value=request.args.get('as_of') or now(c)
    try:
        date=dt(value)
        if date.tzinfo:raise ValueError('Use local naive time')
        if date>dt(now(c)):raise ValueError('Cannot report future actuals')
        return stamp(date)
    except ValueError as e:raise HTTPException(422,str(e))

def _allowed(s):
    if s[1]=='technician':raise HTTPException(403,'Financial and recovery reports require office access')

def recovery_summary(c,branch,as_of):
    quotes=rows(c,'SELECT q.*,u.name,u.consent,u.optout,u.zone,u.email,u.phone FROM opportunities q JOIN customers u ON u.id=q.customer WHERE u.branch=? AND (q.created<=? OR q.created IS NULL) ORDER BY q.created,q.id',(branch,as_of))
    advisor_capacity=outreach.capacity(c,branch,as_of)
    available_ids={a['id'] for a in advisor_capacity if a['enabled'] and a['used']<a['daily_limit']}
    detail=[];exclusions={};workload={}
    for q in quotes:
        value=c.execute('SELECT coalesce(min(amount),0) FROM options WHERE opportunity=?',(q['id'],)).fetchone()[0]
        policy=recovery_eligibility(c,q,as_of=as_of)
        reason=None if policy=='eligible' else policy
        contact_reason=reason
        if not reason:
            if not _table(c,'verifications') or not one(c,'SELECT opportunity FROM verifications WHERE opportunity=?',(q['id'],)):contact_reason='advisor verification required'
            elif dt(as_of).weekday()>=5 or not 8<=dt(as_of).hour<18:contact_reason='outside business hours'
            elif not available_ids or q['owner'] and q['owner'] not in available_ids:contact_reason='advisor capacity unavailable'
            elif one(c,"SELECT id FROM interactions WHERE customer=? AND direction='inbound' AND created>? AND created<=?",(q['customer'],q['created'],as_of)):contact_reason='customer reply requires review'
        if reason:exclusions.setdefault(reason,[]).append(q['id'])
        detail.append({'id':q['id'],'customer':q['customer'],'name':q['name'],'owner':q['owner'],'status':q['status'],'value_cents':value,'eligible':reason is None,'contactable_now':contact_reason is None,'reason':contact_reason})
    tasks=rows(c,"SELECT t.*,d.attempts,d.next_attempt,d.last_reason FROM tasks t JOIN customers u ON u.id=t.customer LEFT JOIN outreach_deliveries d ON d.task=t.id WHERE u.branch=? AND t.created<=? AND t.status IN ('pending','scheduled','approved','retry_pending','failed') ORDER BY t.due,t.id",(branch,as_of))
    for t in tasks:
        owner=next((q['owner'] for q in quotes if q['id']==t['opportunity']),None) or 'unassigned'
        workload[owner]=workload.get(owner,0)+1
    def total(items):return {'count':len(items),'cents':sum(x['value_cents'] for x in items),'ids':[x['id'] for x in items]}
    return {'branch':branch,'as_of':as_of,'status_basis':'Current recorded states, quotes created through cutoff; historical state reconstruction unavailable','pipeline_convention':'Minimum option per unique opportunity; alternatives never summed','open':total([x for x in detail if x['status']=='open']),'eligible':total([x for x in detail if x['eligible']]),'contactable_now':total([x for x in detail if x['contactable_now']]),'exclusions':exclusions,'records':detail,'tasks':tasks,'advisor_workload':workload,'advisor_capacity':advisor_capacity,'contactable_definition':'Conservative review readiness; final send authorization must recheck all current policy and capacity'}

def pilot_report(c,branch,as_of,days=30):
    assigned=rows(c,'SELECT p.* FROM pilot p JOIN customers u ON u.id=p.customer WHERE u.branch=? ORDER BY p.customer',(branch,))
    economics=one(c,'SELECT * FROM pilot_economics WHERE branch=?',(branch,)) if _table(c,'pilot_economics') else None
    result={'branch':branch,'as_of':as_of,'days':days,'groups':{},'incremental_contribution_cents':None,'lift_pp':None,'extra_paid_households':None,'economics':economics,'limitations':['Fictional demo outcomes; observational comparison, no guaranteed agency attribution.','Small cohorts have substantial uncertainty.','Current completed-job states with invoice/payment timestamps; historical job transitions unavailable.']}
    if not assigned:return {**result,'status':'No frozen cohort'}
    start=min(m['assigned'] for m in assigned);cutoff=min(dt(as_of),dt(start)+timedelta(days=days));complete=dt(as_of)>=dt(start)+timedelta(days=days)
    result.update(start=start,through=stamp(cutoff),observation_complete=complete)
    for cohort in ('enhanced','usual care'):
        members=[m for m in assigned if m['cohort']==cohort];households=[];collected=0;cost=0;invoice_ids=[];payment_ids=[]
        for member in members:
            jobs=rows(c,"SELECT j.id,j.cost,i.id AS invoice,i.total,i.issued FROM jobs j JOIN invoices i ON i.job=j.id WHERE j.customer=? AND j.opportunity=? AND j.status='complete' AND i.issued>=? AND i.issued<=?",(member['customer'],member['opportunity'],member['assigned'],stamp(cutoff)))
            paid=False
            for j in jobs:
                payments=rows(c,'SELECT id,amount FROM payments WHERE invoice=? AND created>=? AND created<=?',(j['invoice'],member['assigned'],stamp(cutoff)))
                net=sum(p['amount'] for p in payments);collected+=net;cost+=j['cost'];invoice_ids.append(j['invoice']);payment_ids.extend(p['id'] for p in payments)
                if net>=j['total'] and j['total']>0:paid=True
            if paid:households.append(member['customer'])
        result['groups'][cohort]={'assigned':len(members),'paid':len(households),'paid_household_ids':households,'assigned_household_ids':[m['customer'] for m in members],'collected_cents':collected,'direct_cost_cents':cost,'contribution_cents':collected-cost,'invoice_ids':invoice_ids,'payment_ids':payment_ids}
    e=result['groups']['enhanced'];u=result['groups']['usual care']
    if not e['assigned'] or not u['assigned']:result['status']='Missing comparison group'
    elif not complete:result['status']='Incomplete observation; incremental estimate withheld'
    elif not economics or not economics['frozen']:result['status']='Frozen fee and expenses required; incremental estimate withheld'
    else:
        lift=e['paid']/e['assigned']-u['paid']/u['assigned']
        net=round(e['contribution_cents']-u['contribution_cents']/u['assigned']*e['assigned']-economics['fee_cents']-economics['expenses_cents'])
        result.update(status='Complete descriptive comparison',lift_pp=round(lift*100,3),extra_paid_households=round(lift*e['assigned'],3),incremental_contribution_cents=net)
    return result

def register(app,scope):
    @app.get('/api/recovery-summary')
    def recovery_summary_route(s=Depends(scope)):
        _allowed(s)
        with connect() as c:return recovery_summary(c,s[0],_date(c))
    @app.get('/api/recovery-report')
    def recovery_report_route(s=Depends(scope)):
        _allowed(s)
        try:days=int(request.args.get('days','30'))
        except ValueError:raise HTTPException(422,'days must be 30 or 60')
        if days not in (30,60):raise HTTPException(422,'days must be 30 or 60')
        with connect() as c:return pilot_report(c,s[0],_date(c),days)
    @app.post('/api/pilot-economics')
    def pilot_economics_route(s=Depends(scope)):
        if s[1] not in ('owner','manager'):raise HTTPException(403,'Manager required')
        body=request.get_json() or {}
        if body.get('approved') is not True:raise HTTPException(422,'Explicit financial approval required')
        for field in ('fee_cents','expenses_cents'):
            if type(body.get(field)) is not int or body[field]<0:raise HTTPException(422,'Nonnegative integer cents required')
        with connect() as c:
            c.execute('CREATE TABLE IF NOT EXISTS pilot_economics(branch TEXT PRIMARY KEY,fee_cents INTEGER,expenses_cents INTEGER,frozen INTEGER,approved_by TEXT,approved_at TEXT,window_version TEXT)')
            old=one(c,'SELECT * FROM pilot_economics WHERE branch=?',(s[0],))
            if old and old['frozen']:raise HTTPException(409,'Frozen pilot economics cannot be changed')
            frozen=bool(one(c,'SELECT p.customer FROM pilot p JOIN customers u ON u.id=p.customer WHERE u.branch=?',(s[0],)))
            c.execute('INSERT OR REPLACE INTO pilot_economics VALUES(?,?,?,?,?,?,?)',(s[0],body['fee_cents'],body['expenses_cents'],int(frozen),s[1],now(c),'pilot-v1'))
            insert(c,'audit',id='ECON-'+uuid.uuid4().hex,customer=None,created=now(c),actor=s[1],action='pilot_economics',detail=json.dumps({'branch':s[0],**body}),status='complete')
            return {'status':'frozen' if frozen else 'configured','fee_cents':body['fee_cents'],'expenses_cents':body['expenses_cents']}
