"""Read-only financial detection and persisted, draft-only operator decisions."""
import csv
import hashlib
import io
import json
import uuid
from datetime import timedelta
from flask import request, Response
from .db import connect, rows, one, insert, now, dt, stamp
from .http_local import Depends, HTTPException
from .exports import safe_row
from . import agents, outreach, codex_provider
from .policy import recovery_eligibility, safety_risk, requests_suppression
from .reports import pilot_report

STATUSES={'NEW','NEEDS_EVIDENCE','READY_FOR_REVIEW','APPROVED_FOR_SIMULATION','WAITING_FOR_REPLY','RESOLVED','SUPPRESSED','DISPUTED','FAILED'}
ROLES={'owner','manager','advisor'}


def migrate(c):
    c.execute('''CREATE TABLE IF NOT EXISTS billing_evidence(
        id TEXT PRIMARY KEY,job TEXT NOT NULL UNIQUE REFERENCES jobs(id),customer TEXT NOT NULL REFERENCES customers(id),
        classification TEXT NOT NULL,authorized_total INTEGER,authorization_ref TEXT,work_order TEXT,
        source_date TEXT NOT NULL,extras_state TEXT NOT NULL DEFAULT 'none',disputed INTEGER NOT NULL DEFAULT 0,
        invoice_ref TEXT REFERENCES invoices(id),materials_ref TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS assurance_cases(
        id TEXT PRIMARY KEY,branch TEXT NOT NULL,customer TEXT NOT NULL,workflow TEXT NOT NULL,record_id TEXT NOT NULL,
        bucket TEXT NOT NULL,type TEXT NOT NULL,exposure_cents INTEGER,reason TEXT NOT NULL,required_evidence TEXT NOT NULL,
        status TEXT NOT NULL,owner TEXT NOT NULL,created TEXT NOT NULL,updated TEXT NOT NULL,due TEXT NOT NULL,
        revision TEXT NOT NULL,source TEXT NOT NULL,approval TEXT,proposal TEXT,notes TEXT NOT NULL DEFAULT '',
        reviewed TEXT,UNIQUE(branch,workflow,record_id))''')
    c.execute('''CREATE TABLE IF NOT EXISTS assurance_events(
        id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES assurance_cases(id),created TEXT NOT NULL,
        actor TEXT NOT NULL,action TEXT NOT NULL,detail TEXT NOT NULL,seconds INTEGER,correction_seconds INTEGER)''')
    c.execute('CREATE TABLE IF NOT EXISTS assurance_scans(branch TEXT PRIMARY KEY,scanned TEXT NOT NULL)')


def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,default=str).encode()).hexdigest()


def event(c,case,action,actor,detail,seconds=None,correction_seconds=None):
    insert(c,'assurance_events',id='AE-'+uuid.uuid4().hex,case_id=case,created=now(c),actor=actor,action=action,detail=detail,seconds=seconds,correction_seconds=correction_seconds)


def sources(c,ids,branch):
    return rows(c,'SELECT * FROM crm_sources WHERE branch=? AND local_id IN ('+','.join('?' for _ in ids)+') ORDER BY entity,external_id',(branch,*ids)) if ids else []


def fresh_permission(c, p):
    if not p:return False
    try:return timedelta(0)<=dt(now(c))-dt(p['recorded_at'])<=timedelta(days=90)
    except (ValueError,TypeError,KeyError):return False


def findings(c,branch):
    for q in rows(c,'SELECT q.* FROM opportunities q JOIN customers u ON u.id=q.customer WHERE u.branch=?',(branch,)):
        context=agents.get_context(c,q['id'],branch)
        context.pop('effective_time',None)
        context['permissions']=rows(c,'SELECT * FROM contact_permissions WHERE customer=? ORDER BY channel,purpose',(q['customer'],))
        context['contact']=one(c,'SELECT * FROM customers WHERE id=?',(q['customer'],))
        context['calls']=rows(c,'SELECT * FROM calls WHERE customer=? ORDER BY created DESC,rowid DESC LIMIT 8',(q['customer'],))
        context['source_revisions']=sources(c,context['source_ids'],branch)
        policy=recovery_eligibility(c,q)
        context['age_window']=one(c,"SELECT value FROM meta WHERE key=?",('recovery_age_days:'+branch,)) or {'value':'60'}
        if policy=='eligible':
            grants=[p for p in context['permissions'] if p['allowed'] and p['purpose']=='estimate' and outreach.permission(c,context['contact'],p['channel'],'estimate')==p['recipient']]
            if not any(fresh_permission(c,p) for p in grants):policy='stale permission; verify provenance'
        texts=[q['evidence'] or '']+[m['message'] or '' for m in context['interactions'] if m['direction']=='inbound']+[m['transcript'] or '' for m in context['calls']]
        if any(safety_risk(t) for t in texts):policy='safety escalation'
        elif any(requests_suppression(t) for t in texts):policy='opted out'
        value=min((o['amount'] for o in context['options'] if o['amount'] is not None),default=None)
        if value is None and policy=='eligible':policy='missing quote options'
        active=one(c,"SELECT id,status FROM tasks WHERE opportunity=? AND kind IN ('recovery','reminder') AND status IN ('pending','scheduled','retry_pending','sent','paused') ORDER BY rowid DESC LIMIT 1",(q['id'],))
        context['existing_sequence']=active
        status='NEW' if policy=='eligible' else 'NEEDS_EVIDENCE' if policy in ('safety escalation','missing quote options','missing estimate date','invalid estimate date') else 'SUPPRESSED'
        if active and status=='NEW':status='WAITING_FOR_REPLY' if active['status']=='sent' else 'NEEDS_EVIDENCE'
        reason=policy if policy!='eligible' else 'Open decision: review latest question, callback or missing next action; minimum alternative only'
        yield dict(workflow='estimate',record_id=q['id'],customer=q['customer'],bucket='estimate' if policy=='eligible' else 'excluded',type='UNRESOLVED_ESTIMATE',exposure_cents=value if policy=='eligible' else 0,reason=reason,required_evidence='Advisor verification of unknown terms; exact permission and latest reply review',status=status,source=context)
    for j in rows(c,'SELECT j.* FROM jobs j JOIN customers u ON u.id=j.customer WHERE u.branch=?',(branch,)):
        b=one(c,'SELECT * FROM billing_evidence WHERE job=?',(j['id'],))
        i=one(c,'SELECT * FROM invoices WHERE job=?',(j['id'],))
        if j['status'] not in ('complete','cancelled'):continue
        payments=rows(c,'SELECT * FROM payments WHERE invoice=? AND created<=? ORDER BY created,id',(i['id'],now(c))) if i else []
        net=sum(p['amount'] for p in payments)
        source={'job':j,'billing_evidence':b,'invoice':i,'payments':payments,'net_collected_cents':net,'balance_cents':i['total']-net if i else None}
        ids=[j['id']]+([b['id']] if b else [])+([i['id']] if i else [])+[p['id'] for p in payments]
        source['source_revisions']=sources(c,ids,branch)
        bucket='uncertain';kind='MISSING_BILLING_EVIDENCE';value=None;status='NEEDS_EVIDENCE'
        reason='Missing work order, billing classification or contractual authorization; no charge inferred from notes'
        valid=bool(b and b['classification']=='billable' and b['work_order'] and b['authorization_ref'] and b['authorized_total'] is not None and b['extras_state']!='unapproved')
        fresh=False
        if b:
            try:fresh=timedelta(0)<=dt(now(c))-dt(b['source_date'])<=timedelta(days=30)
            except (ValueError,TypeError):pass
        if j['status']=='cancelled':bucket='excluded';kind='CANCELLED';value=0;status='SUPPRESSED';reason='Cancelled work is excluded'
        elif b and b['disputed']:
            bucket='disputed';kind='DISPUTED';value=max(0,i['total']-net) if i else None;status='DISPUTED';reason='Disputed invoice balance overlaps the receivable in full; excluded from receivable total'
        elif b and b['classification'] in ('warranty','no_charge') and b['authorized_total']==0 and b['authorization_ref']:
            bucket='excluded';kind='ZERO_CHARGE';value=0;status='SUPPRESSED';reason='Authorized zero-charge/warranty work'
            if i and i['total']>0:bucket='uncertain';kind='CONFLICT';value=None;status='NEEDS_EVIDENCE';reason='Positive invoice conflicts with authorized zero-charge work'
        elif b and b['classification']=='consolidated':
            linked=one(c,'SELECT i.* FROM invoices i JOIN jobs j ON j.id=i.job WHERE i.id=? AND j.customer=?',(b['invoice_ref'],j['customer']))
            source['consolidated_invoice']=linked
            if linked and not i:bucket='excluded';kind='CONSOLIDATED';value=0;status='SUPPRESSED';reason='Covered by referenced same-household consolidated invoice; balance belongs only to that invoice'
            else:reason='Missing or conflicting consolidated invoice reference'
        elif i:
            if net<0 or net>i['total']:kind='LEDGER_CONFLICT';reason='Payment/refund sum conflicts with invoice; reconcile source events'
            elif b and (b['extras_state']=='unapproved' or b['classification']=='uncertain'):
                kind='UNAPPROVED_OR_UNCERTAIN';reason='Unapproved extras or uncertain pricing; no supported exposure assigned'
            else:
                bucket='receivable';kind='INVOICE_BALANCE';value=i['total']-net;status='NEW' if value else 'RESOLVED';reason='Invoice total less signed payment/refund ledger; not unbilled work'
                if valid and fresh and b['authorized_total']!=i['total']:
                    # Missing authorized charges and balance are separate, disjoint amounts.
                    difference=b['authorized_total']-i['total']
                    if difference>0:
                        yield dict(workflow='billing_extra',record_id=j['id'],customer=j['customer'],bucket='unbilled',type='AUTHORIZED_CHARGE_GAP',exposure_cents=difference,reason='Authorized inclusive total exceeds invoice; gap excludes existing invoice balance',required_evidence='Human reconcile invoice revision and approved inclusive charges before any simulator edit',status='NEW',source=source)
                    else:bucket='uncertain';kind='INVOICE_OVER_AUTHORIZATION';value=None;status='NEEDS_EVIDENCE';reason='Invoice exceeds authorized total; verify price and source revisions'
        elif valid and fresh:
            bucket='unbilled';kind='MISSING_INVOICE';value=b['authorized_total'];status='NEW';reason='Completed billable work with current work order and contractual authorization, no invoice'
        elif b and not fresh:reason='Stale or invalid billing source date; refresh evidence before estimating exposure'
        yield dict(workflow='billing',record_id=j['id'],customer=j['customer'],bucket=bucket,type=kind,exposure_cents=value,reason=reason,required_evidence='Work order, contractual inclusive price, approved extras, billing classification and source reconciliation',status=status,source=source)


def scan(c,branch):
    """Caller owns the immediate transaction; no financial or outreach writes."""
    seen=[]
    for f in findings(c,branch):
        source=f.pop('source');revision=digest({'finding':f,'source':source})
        id='RA-'+digest([branch,f['workflow'],f['record_id']])[:24];seen.append(id)
        old=one(c,'SELECT * FROM assurance_cases WHERE id=?',(id,))
        if not old:
            insert(c,'assurance_cases',id=id,branch=branch,**f,owner='advisor' if f['workflow']=='estimate' else 'manager',created=now(c),updated=now(c),due=stamp(dt(now(c))+timedelta(days=1)),revision=revision,source=json.dumps(source))
            event(c,id,'detected','system',f['reason'])
        elif old['revision']!=revision:
            c.execute('UPDATE assurance_cases SET bucket=?,type=?,exposure_cents=?,reason=?,required_evidence=?,status=?,revision=?,source=?,approval=NULL,proposal=NULL,updated=?,due=? WHERE id=?',(f['bucket'],f['type'],f['exposure_cents'],f['reason'],f['required_evidence'],f['status'],revision,json.dumps(source),now(c),stamp(dt(now(c))+timedelta(days=1)),id))
            event(c,id,'source_changed','system',json.dumps({'reason':'Evidence revision changed; previous approval and proposal invalidated','previous_revision':old['revision'],'previous_source':json.loads(old['source'])}))
        elif old['approval'] and dt(now(c))-dt(json.loads(old['approval'])['created'])>timedelta(hours=48):
            c.execute("UPDATE assurance_cases SET approval=NULL,status='READY_FOR_REVIEW',updated=? WHERE id=?",(now(c),id))
            event(c,id,'approval_expired','system','48-hour draft review expired; renewed human decision required')
    for old in rows(c,'SELECT * FROM assurance_cases WHERE branch=?',(branch,)):
        if old['id'] not in seen and (old['status']!='RESOLVED' or old['bucket']!='excluded' or old['exposure_cents']!=0):
            cleared=json.dumps({'prior_source':json.loads(old['source']),'current_finding':None,'cleared_at':now(c)})
            c.execute("UPDATE assurance_cases SET status='RESOLVED',bucket='excluded',exposure_cents=0,approval=NULL,proposal=NULL,source=?,revision=?,reason='Source reconciliation cleared finding; no new collection implied',updated=? WHERE id=?",(cleared,digest(cleared),now(c),old['id']))
            event(c,old['id'],'source_cleared','system','Finding no longer present; no financial effect implied')
    c.execute('INSERT OR REPLACE INTO assurance_scans VALUES(?,?)',(branch,now(c)))
    return len(seen)


def daily_scan(c,branch):
    old=one(c,'SELECT scanned FROM assurance_scans WHERE branch=?',(branch,))
    if not old or old['scanned'][:10]!=now(c)[:10]:scan(c,branch)
    for case in rows(c,"SELECT * FROM assurance_cases WHERE branch=? AND due<? AND status NOT IN ('RESOLVED','SUPPRESSED')",(branch,now(c))):
        day=now(c)[:10]
        if not one(c,"SELECT id FROM assurance_events WHERE case_id=? AND action='escalated' AND substr(created,1,10)=?",(case['id'],day)):
            event(c,case['id'],'escalated','system','Overdue; manager review required')


def unpack(case):
    return {**case,'approval':json.loads(case['approval']) if case['approval'] else None,'proposal':json.loads(case['proposal']) if case['proposal'] else None}


def report(c,branch):
    cases=rows(c,"SELECT * FROM assurance_cases WHERE branch=? ORDER BY CASE status WHEN 'DISPUTED' THEN 0 WHEN 'NEEDS_EVIDENCE' THEN 1 WHEN 'NEW' THEN 2 WHEN 'FAILED' THEN 3 WHEN 'READY_FOR_REVIEW' THEN 4 ELSE 5 END,due,record_id",(branch,))
    active=[x for x in cases if x['status'] not in ('RESOLVED','SUPPRESSED')]
    ledger=rows(c,'SELECT p.*,i.job FROM payments p JOIN invoices i ON i.id=p.invoice JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE u.branch=? AND p.created<=? ORDER BY p.id',(branch,now(c)))
    costs=rows(c,'SELECT j.id,j.cost FROM jobs j JOIN customers u ON u.id=j.customer WHERE u.branch=? AND EXISTS(SELECT 1 FROM invoices i WHERE i.job=j.id AND i.issued<=?)',(branch,now(c)))
    net=sum(p['amount'] for p in ledger);cost=None if any(j['cost'] is None for j in costs) else sum(j['cost'] for j in costs)
    times=rows(c,'SELECT e.* FROM assurance_events e JOIN assurance_cases a ON a.id=e.case_id WHERE a.branch=?',(branch,))
    recorded=[e for e in times if e['seconds'] is not None]
    reviewed=[(dt(x['reviewed'])-dt(x['created'])).total_seconds() for x in cases if x['reviewed']]
    # Closing a review case is not proof of a sale, invoice or payment.
    metrics={b+'_cents':sum(x['exposure_cents'] or 0 for x in cases if x['bucket']==b) for b in ('estimate','unbilled','receivable','disputed')}
    metrics.update(unknown_cases=sum(x['exposure_cents'] is None for x in active),resolved_cases=sum(x['status']=='RESOLVED' for x in cases),outstanding_cases=len(active),overdue_cases=sum(x['due']<now(c) for x in active),net_collected_cents=net,direct_cost_cents=cost,contribution_cents=net-cost if cost is not None else None,staff_seconds=sum(e['seconds'] for e in recorded) if recorded else None,correction_seconds=sum(e['correction_seconds'] or 0 for e in recorded) if recorded else None,mean_time_to_review_seconds=round(sum(reviewed)/len(reviewed),2) if reviewed else None,actions_completed=sum(e['action'] in ('approve','resolve','evidence','assign','reject') for e in times),measured_cases_per_hour=round(len(recorded)*3600/sum(e['seconds'] for e in recorded),2) if recorded and sum(e['seconds'] for e in recorded)>0 else None)
    return dict(branch=branch,as_of=now(c),cases=[unpack(x) for x in cases],metrics=metrics,ledger=ledger,cost_rows=costs,pilot_day30=pilot_report(c,branch,now(c),30),pilot_day60=pilot_report(c,branch,now(c),60),definitions='Current source states. Minimum alternative once per estimate. Disputed balances are excluded from receivables; authorized charge gaps exclude invoice totals. Potential is never added to collections. Costs counted once per invoiced job; staff seconds are operator-entered inclusive of correction time. Missing times are UNKNOWN; recorded sample productivity is not a human comparison.')


def register(app,scope):
    from flask import session
    def allowed(s,manage=False):
        if s[1] not in (('owner','manager') if manage else ROLES):raise HTTPException(403,'Office manager/owner required' if manage else 'Office role required')
    def body():
        b=request.get_json()
        if not isinstance(b,dict):raise HTTPException(422,'JSON object required')
        return b
    def getcase(c,id,s):
        r=one(c,'SELECT * FROM assurance_cases WHERE id=? AND branch=?',(id,s[0]))
        if not r:raise HTTPException(404,'Case outside selected branch')
        return r
    def filtered(r):
        for key in ('status','workflow','bucket'):
            value=request.args.get(key,'all')
            if key=='status' and value=='working':
                r['cases']=[x for x in r['cases'] if x['status'] not in ('RESOLVED','SUPPRESSED')]
                continue
            if key=='status' and value not in STATUSES|{'all'}:raise HTTPException(422,'Unknown status')
            if value!='all':r['cases']=[x for x in r['cases'] if x[key]==value]
        query=request.args.get('q','').lower()[:200]
        if query:r['cases']=[x for x in r['cases'] if query in json.dumps(x).lower()]
        return r

    @app.get('/api/assurance/templates')
    def assurance_templates(s=Depends(scope)):
        allowed(s,True)
        from pathlib import Path
        from zipfile import ZipFile
        archive=io.BytesIO()
        folder=Path(__file__).resolve().parents[1]/'deliverables'/'commercial'/'templates'
        with ZipFile(archive,'w') as files:
            for path in sorted(folder.iterdir()):
                if path.suffix in ('.json','.csv'):
                    files.write(path,path.name)
        return Response(archive.getvalue(),mimetype='application/zip',headers={'Content-Disposition':'attachment; filename=fictional-pilot-templates.zip'})

    @app.post('/api/assurance/scan')
    def assurance_scan(s=Depends(scope)):
        allowed(s,True);body()
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');count=scan(c,s[0]);daily_scan(c,s[0])
        return {'cases_scanned':count,'local_only':True}

    @app.post('/api/assurance/settings')
    def assurance_settings(s=Depends(scope)):
        allowed(s,True);b=body();age=b.get('age_days')
        if type(age) is not int or not 1<=age<=180:raise HTTPException(422,'Age window must be 1–180 days')
        with connect() as c:
            c.execute('BEGIN IMMEDIATE')
            c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)",('recovery_age_days:'+s[0],str(age)))
            scan(c,s[0])
            insert(c,'audit',id='AS-'+uuid.uuid4().hex,customer=None,created=now(c),actor=s[1],action='assurance_settings',detail=json.dumps({'branch':s[0],'age_days':age}),status='complete')
        return {'age_days':age,'scope':'Selected branch eligibility window'}

    @app.get('/api/assurance')
    def assurance_report(s=Depends(scope)):
        allowed(s)
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');scan(c,s[0]);daily_scan(c,s[0]);return filtered(report(c,s[0]))

    @app.get('/api/assurance/export')
    def assurance_export(s=Depends(scope)):
        allowed(s)
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');scan(c,s[0]);r=filtered(report(c,s[0]))
            out=io.StringIO();fields=['id','branch','customer','workflow','record_id','bucket','type','exposure_cents','status','owner','reason','required_evidence','revision','due','notes','source']
            w=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(safe_row({**x,'exposure_cents':'UNKNOWN' if x['exposure_cents'] is None else x['exposure_cents']}) for x in r['cases'])
            return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=fictional-assurance.csv'})

    @app.get('/api/assurance/case/{id}')
    def assurance_detail(id,s=Depends(scope)):
        allowed(s)
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');scan(c,s[0]);case=getcase(c,id,s)
            return {'case':unpack(case),'source':json.loads(case['source']),'events':rows(c,'SELECT * FROM assurance_events WHERE case_id=? ORDER BY rowid',(id,)),'codex_demo_available':s[1]=='owner' and codex_provider.enabled(c)}

    @app.post('/api/assurance/case/{id}/analyze')
    def assurance_analyze(id,s=Depends(scope)):
        allowed(s);b=body();provider=b.get('provider','local');use_codex=provider=='codex'
        if provider not in ('local','codex'):raise HTTPException(422,'Unknown review provider')
        if use_codex and (s[1]!='owner' or b.get('confirmed_demo') is not True):raise HTTPException(403,'Personal owner demo and explicit fictional-data confirmation required')
        with connect() as c:
            c.execute('BEGIN IMMEDIATE')
            if use_codex and not codex_provider.enabled(c):raise HTTPException(403,'Use a fresh explicitly enabled personal Codex demo')
            scan(c,s[0]);case=getcase(c,id,s)
            if case['status'] in ('RESOLVED','SUPPRESSED','APPROVED_FOR_SIMULATION','WAITING_FOR_REPLY') or case['workflow']!='estimate' or case['bucket']!='estimate':raise HTTPException(409,'Only eligible estimates can be analyzed')
            if use_codex:
                customer=one(c,'SELECT email FROM customers WHERE id=?',(case['customer'],))
                if not customer or not str(customer.get('email') or '').lower().endswith('.test'):raise HTTPException(403,'Codex demo requires fictional .test household')
            context=agents.get_context(c,case['record_id'],s[0])
            source=json.loads(case['source'])
            from .triage import latest
            message, context['current_record'] = latest(source)
            context['calls'] = source['calls']
            context['source_ids'] += [m['id'] for m in source['calls']]
        result=agents.analyze(context,message,codex_demo=use_codex) if use_codex else agents.analyze(context,message)
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');scan(c,s[0]);current=getcase(c,id,s)
            if current != case:raise HTTPException(409,'Evidence changed during analysis')
            # No task or send is created. Persist exact proposal for staff review.
            c.execute("UPDATE assurance_cases SET proposal=?,status='READY_FOR_REVIEW',updated=? WHERE id=?",(json.dumps(result),now(c),id))
            event(c,id,'analyze',session.get('username',s[1]),json.dumps(result))
        return result

    @app.post('/api/assurance/case/{id}')
    def assurance_decision(id,s=Depends(scope)):
        allowed(s);b=body()
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');scan(c,s[0]);case=getcase(c,id,s)
            if b.get('revision')!=case['revision']:raise HTTPException(409,'Source revision changed; review again')
            action=b.get('action');note=b.get('note','')
            if not isinstance(note,str) or len(note)>4000:raise HTTPException(422,'Bounded note required')
            if action not in ('assign','evidence','approve','reject','resolve','wait'):raise HTTPException(422,'Unknown decision')
            if action!='assign' and not note.strip():raise HTTPException(422,'Decision evidence note required')
            seconds=b.get('seconds');correction=b.get('correction_seconds',0)
            if seconds is not None and (type(seconds) is not int or not 1<=seconds<=86400 or type(correction) is not int or not 0<=correction<=seconds):raise HTTPException(422,'Actual inclusive seconds and correction subset required')
            if seconds is None and correction:raise HTTPException(422,'Correction time requires inclusive staff time')
            status=case['status'];approval=None
            if action=='assign':
                if s[1] not in ('owner','manager'):raise HTTPException(403,'Manager assigns responsible roles')
                if b.get('owner') not in ROLES:raise HTTPException(422,'Choose a responsible office role')
                c.execute('UPDATE assurance_cases SET owner=? WHERE id=?',(b['owner'],id))
            elif action=='evidence':
                if status not in ('SUPPRESSED','DISPUTED','RESOLVED'):status='READY_FOR_REVIEW'
            elif action=='approve':
                if case['workflow']!='estimate' or case['bucket']!='estimate' or status!='READY_FOR_REVIEW' or not case['proposal']:raise HTTPException(409,'Review eligible estimate proposal first; billing remains read-only')
                source=json.loads(case['source'])
                if json.loads(case['proposal']).get('category_source') == 'policy hold':
                    raise HTTPException(409,'Manager review and updated evidence required before approval')
                if source['existing_sequence']:raise HTTPException(409,'Existing recovery sequence must be reviewed in workbench')
                u=one(c,'SELECT * FROM customers WHERE id=?',(case['customer'],));channel=b.get('channel','email');recipient=outreach.permission(c,u,channel,'estimate') if channel in outreach.CHANNELS else None
                grant=one(c,'SELECT recorded_at FROM contact_permissions WHERE customer=? AND channel=? AND purpose=? AND recipient=? AND allowed=1',(u['id'],channel,'estimate',recipient)) if recipient else None
                if not recipient or not fresh_permission(c,grant) or b.get('confirmed') is not True:raise HTTPException(409,'Confirm fresh permission for exact recipient/channel/purpose and advisor facts')
                # Deliberately bounded draft: free-form commitments cannot enter this workflow.
                draft=b.get('draft',agents.DRAFT)
                if draft not in (agents.DRAFT,'Please arrange an advisor callback.'):raise HTTPException(422,'Choose the verified commitment-free callback draft')
                approval=json.dumps(dict(draft=draft,recipient=recipient,channel=channel,purpose='estimate',revision=case['revision'],actor=session.get('username',s[1]),created=now(c),verification=note))
                status='APPROVED_FOR_SIMULATION'
            elif action=='reject':status='SUPPRESSED'
            elif action=='resolve':status='RESOLVED'
            elif action=='wait':
                if status!='APPROVED_FOR_SIMULATION':raise HTTPException(409,'Approve draft before marking waiting')
                status='WAITING_FOR_REPLY'
            if action == 'wait' or (action == 'assign' and b['owner'] == case['owner']):
                approval = case['approval']
            elif action == 'assign' and case['approval']:
                status = 'READY_FOR_REVIEW'
                event(c,id,'approval_revoked','system','Responsible role changed')
            c.execute('UPDATE assurance_cases SET status=?,approval=?,notes=?,updated=?,reviewed=coalesce(reviewed,?) WHERE id=?',(status,approval,case['notes']+('\n' if case['notes'] else '')+note,now(c),now(c),id))
            event(c,id,action,session.get('username',s[1]),note or 'Assigned '+b['owner'],seconds,correction if seconds is not None else None)
        return {'status':status,'local_only':True,'effects':'Case metadata only; no bill, charge or delivery'}

    @app.post('/api/assurance/sensitivity')
    def assurance_sensitivity(s=Depends(scope)):
        allowed(s);b=body()
        for key in ('incremental_jobs','paid_cents','cost_cents','fee_cents','expenses_cents'):
            if type(b.get(key)) is not int or abs(b[key])>1000000000 or key!='incremental_jobs' and b[key]<0:raise HTTPException(422,'Bounded integer scenario inputs required')
        net=b['incremental_jobs']*(b['paid_cents']-b['cost_cents'])-b['fee_cents']-b['expenses_cents'] if b.get('reliable_comparison') is True else None
        return {'illustrative_net_cents':net,'label':'Illustrative scenario, not observed customer outcome or incremental claim'}
