"""Transactional, local CRM staging. Imported text is data, never instructions."""
import csv
import hashlib
import io
import json
import uuid
from datetime import datetime
from flask import request
from .db import connect, one, insert, now
from .http_local import Depends, HTTPException
from .policy import safety_risk, requests_suppression
from .outreach import record_permission
from .crm_mapping import parse_files, META_FIELDS

ENTITIES = {
 'customers': ('customers', (), {'name','email','phone','zone','consent','optout'}),
 'opportunities': ('opportunities', ('customer',), {'customer','created','status','objection','evidence','owner','selected'}),
 'options': ('options', ('opportunity',), {'opportunity','label','amount','cost','warranty'}),
 'activities': ('interactions', ('customer',), {'customer','created','channel','direction','message','status'}),
 'calls': ('calls', ('customer',), {'customer','created','transcript','status'}),
 'jobs': ('jobs', ('customer',), {'customer','opportunity','tech','start','duration','service','zone','status','amount','cost','notes'}),
 'invoices': ('invoices', ('job',), {'job','issued','due','total','status'}),
 'payments': ('payments', ('invoice',), {'invoice','created','amount','kind'}),
 'permissions': ('customers', ('customer',), {'customer','consent','optout','channel','purpose','allowed'}),
 'billing_evidence': ('billing_evidence', ('customer','job'), {'customer','job','classification','authorized_total','authorization_ref','work_order','source_date','extras_state','disputed','invoice_ref','materials_ref'}),
}
REFS={'customer':'customers','opportunity':'opportunities','job':'jobs','invoice':'invoices','invoice_ref':'invoices','selected':'options'}
ORDER={e:i for i,e in enumerate(ENTITIES)}

def _schema(c):
    from .assurance import migrate as migrate_assurance
    migrate_assurance(c)
    c.execute('CREATE TABLE IF NOT EXISTS crm_history(id TEXT PRIMARY KEY,source TEXT,branch TEXT,entity TEXT,external_id TEXT,local_id TEXT,updated_at TEXT,payload TEXT,recorded TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS crm_sources(source TEXT,branch TEXT,entity TEXT,external_id TEXT,local_id TEXT,updated_at TEXT,payload TEXT,PRIMARY KEY(source,branch,entity,external_id))')
    c.execute('CREATE TABLE IF NOT EXISTS crm_stages(token TEXT PRIMARY KEY,branch TEXT,source TEXT,payload TEXT,snapshot TEXT,status TEXT,created TEXT)')
    c.execute('CREATE INDEX IF NOT EXISTS ix_crm_local ON crm_sources(branch,local_id)')

def _digest(c):
    values={t:[tuple(r) for r in c.execute('SELECT * FROM '+t+' ORDER BY id')] for t in {v[0] for v in ENTITIES.values()}|{'tasks','staff','leads'}}
    values['permissions']=[tuple(r) for r in c.execute('SELECT * FROM contact_permissions ORDER BY customer,channel,purpose')]
    values['sources']=[tuple(r) for r in c.execute('SELECT * FROM crm_sources ORDER BY source,branch,entity,external_id')]
    return hashlib.sha256(json.dumps(values,sort_keys=True).encode()).hexdigest()

def _belongs(c,table,id,branch):
    if table=='customers':return one(c,'SELECT id FROM customers WHERE id=? AND branch=?',(id,branch))
    if table=='options':return one(c,'SELECT o.id FROM options o JOIN opportunities q ON q.id=o.opportunity JOIN customers u ON u.id=q.customer WHERE o.id=? AND u.branch=?',(id,branch))
    if table=='invoices':return one(c,'SELECT i.id FROM invoices i JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE i.id=? AND u.branch=?',(id,branch))
    if table=='payments':return one(c,'SELECT p.id FROM payments p JOIN invoices i ON i.id=p.invoice JOIN jobs j ON j.id=i.job JOIN customers u ON u.id=j.customer WHERE p.id=? AND u.branch=?',(id,branch))
    return one(c,f'SELECT t.id FROM {table} t JOIN customers u ON u.id=t.customer WHERE t.id=? AND u.branch=?',(id,branch))

def _apply(c,source,branch,records):
    changed=[]
    for index,r in sorted(enumerate(records),key=lambda pair:ORDER.get(pair[1].get('entity'),99)):
        try:
            entity=r['entity'];table,required,allowed=ENTITIES[entity]
            external=r['external_id'];parsed_version=datetime.fromisoformat(r['updated_at'])
            if parsed_version.tzinfo:raise ValueError('Use branch-local timestamps without offsets')
            version=parsed_version.isoformat()
            if parsed_version>datetime.fromisoformat(now(c)):raise ValueError('Source revision is in the future')
            if not isinstance(external,str) or not external.strip() or len(external)>160:raise ValueError('external_id required')
            data=dict(r['data'])
            if set(data)-allowed:raise ValueError('Unknown columns: '+','.join(set(data)-allowed))
            old=one(c,'SELECT * FROM crm_sources WHERE source=? AND branch=? AND entity=? AND external_id=?',(source,branch,entity,external))
            payload=json.dumps(data,sort_keys=True)
            if old and version<old['updated_at']:raise ValueError('Out-of-order source update')
            if old and version==old['updated_at']:
                if payload!=old['payload']:raise ValueError('Conflicting revision at same source timestamp')
                changed.append({'row':index+1,'status':'unchanged','id':old['local_id']});continue
            local=old['local_id'] if old else r.get('local_id') or 'CRM-'+hashlib.sha256(f'{source}|{branch}|{entity}|{external}'.encode()).hexdigest()[:24]
            existing=one(c,f'SELECT * FROM {table} WHERE id=?',(local,))
            if existing and not _belongs(c,table,local,branch):raise ValueError('Record outside selected branch')
            for field in required:
                if field not in data and not existing:raise ValueError('Missing '+field)
            for field,target in REFS.items():
                if data.get(field):
                    ref=one(c,'SELECT local_id FROM crm_sources WHERE source=? AND branch=? AND entity=? AND external_id=?',(source,branch,target,data[field]))
                    value=ref['local_id'] if ref else data[field]
                    if not _belongs(c,target,value,branch):raise ValueError('Unknown or cross-branch '+field)
                    data[field]=value
            for field in ('consent','optout','disputed'):
                if field in data:
                    if type(data[field]) is not bool:raise ValueError(field+' must be boolean')
                    data[field]=int(data[field])
            for field in ('amount','cost','total','duration','authorized_total'):
                if field in data and (type(data[field]) is not int or ((field!='amount' or entity!='payments') and data[field]<0)):raise ValueError(field+' must be nonnegative integer cents/minutes (signed payments allowed)')
            for field in ('created','start','issued','due','source_date'):
                if data.get(field) and datetime.fromisoformat(data[field]).tzinfo:raise ValueError('Use branch-local timestamps without offsets')
            merged={**(existing or {}),**data}
            if entity=='billing_evidence':
                job=one(c,'SELECT * FROM jobs WHERE id=?',(merged.get('job'),))
                if not job or job['customer']!=merged.get('customer'):raise ValueError('Billing evidence job must belong to same household')
                if merged.get('classification') not in ('billable','warranty','no_charge','consolidated','uncertain'):raise ValueError('Recognized billing classification required')
                if merged.get('extras_state','none') not in ('none','approved','unapproved'):raise ValueError('Recognized extras state required')
                if not merged.get('source_date') or datetime.fromisoformat(merged['source_date'])>datetime.fromisoformat(now(c)):raise ValueError('Valid source date through current clock required')
                if merged.get('invoice_ref'):
                    linked=one(c,'SELECT j.customer FROM invoices i JOIN jobs j ON j.id=i.job WHERE i.id=?',(merged['invoice_ref'],))
                    if not linked or linked['customer']!=job['customer']:raise ValueError('Consolidated invoice must belong to same household')
            if existing:
                for field in ('customer','opportunity','job','invoice'):
                    if field in data and field in existing and data[field]!=existing[field]:
                        raise ValueError('Record ownership cannot change '+field+'; reconcile a new source record')
            if entity in ('opportunities','activities','calls','payments'):
                if not merged.get('created'):raise ValueError('Estimate creation timestamp is required' if entity=='opportunities' else 'Creation timestamp is required')
                if datetime.fromisoformat(merged['created'])>datetime.fromisoformat(now(c)):
                    raise ValueError('Creation timestamp is in the future')
            if entity=='opportunities':
                if not merged.get('created'):
                    raise ValueError('Estimate creation timestamp is required')
                if merged.get('status') not in ('open','accepted','sold','declined','expired','disputed','cancelled'):
                    raise ValueError('A recognized estimate status is required')
                if merged.get('owner') and not one(c,"SELECT id FROM staff WHERE id=? AND branch=? AND role='advisor'",(merged['owner'],branch)):
                    raise ValueError('Unknown or cross-branch advisor')
                if merged.get('selected') and not one(c,'SELECT id FROM options WHERE id=? AND opportunity=?',(merged['selected'],local)):
                    raise ValueError('Selected option must belong to this estimate')
            if entity=='permissions':
                local=data.pop('customer');existing=one(c,'SELECT * FROM customers WHERE id=?',(local,))
                if old:
                    prior=json.loads(old['payload'])
                    if old['local_id']!=local or any(prior.get(key)!=data.get(key) for key in ('channel','purpose')):
                        raise ValueError('Permission identity cannot change customer, channel or purpose')
                if any(k in data for k in ('channel','purpose','allowed')):
                    channel=data.pop('channel',None);purpose=data.pop('purpose',None);allowed=data.pop('allowed',None)
                    record_permission(c,{**existing,**data},channel,purpose,allowed,'CRM '+source)
            if entity in ('customers','permissions'):
                if existing and existing['optout']:data['optout']=1
                if entity=='customers':data['branch']=branch
                if data.get('email') and not data['email'].endswith('.test'):raise ValueError('Only fictional .test email accepted')
            if entity=='opportunities' and existing and existing['status']=='sold' and data.get('status','sold')!='sold':raise ValueError('Sold record requires human reconciliation before reopening')
            if entity=='options' and existing:
                opportunity=one(c,'SELECT status FROM opportunities WHERE id=?',(existing['opportunity'],))
                if opportunity and opportunity['status'] in ('accepted','sold') and any(existing.get(k)!=v for k,v in data.items()):raise ValueError('Accepted option is frozen; reconcile a new estimate revision')
            if entity=='jobs':
                merged={**(existing or {}),**data}
                if merged.get('status') not in ('scheduled','dispatched','en route','in progress','cancelled','complete'):
                    raise ValueError('Recognized job status required')
                if not merged.get('start'):raise ValueError('Job start is required')
                if merged['status']=='complete' and datetime.fromisoformat(merged['start'])>datetime.fromisoformat(now(c)):
                    raise ValueError('Completed job cannot be in the future')
                if merged.get('opportunity') and not one(c,'SELECT id FROM opportunities WHERE id=? AND customer=?',(merged['opportunity'],merged['customer'])):
                    raise ValueError('Job estimate belongs to another household')
                if merged.get('tech'):
                    staff=one(c,"SELECT * FROM staff WHERE id=? AND branch=? AND role='technician'",(merged['tech'],branch))
                    if not staff:raise ValueError('Unknown or cross-branch technician')
                    start=datetime.fromisoformat(merged['start']);duration=merged.get('duration',0)
                    from datetime import timedelta
                    for j in c.execute("SELECT * FROM jobs WHERE tech=? AND id<>? AND status NOT IN ('cancelled','complete')",(merged['tech'],local)) if merged['status'] not in ('complete','cancelled') else []:
                        if start<datetime.fromisoformat(j['start'])+timedelta(minutes=j['duration']+30) and start+timedelta(minutes=duration+30)>datetime.fromisoformat(j['start']):raise ValueError('Booking conflict')
            if entity=='payments':
                if 'amount' not in data or data['amount']==0:raise ValueError('Nonzero payment amount required')
                invoice=one(c,'SELECT * FROM invoices WHERE id=?',(data.get('invoice',(existing or {}).get('invoice')),))
                if not invoice:raise ValueError('Payment requires invoice')
                paid=c.execute('SELECT coalesce(sum(amount),0) FROM payments WHERE invoice=? AND id<>?',(invoice['id'],local)).fetchone()[0]
                if paid+data['amount']<0 or paid+data['amount']>invoice['total']:raise ValueError('Payment/refund exceeds invoice balance')
                if data.get('created') and datetime.fromisoformat(data['created'])<datetime.fromisoformat(invoice['issued']):raise ValueError('Payment predates invoice')
            if entity=='payments' and existing:raise ValueError('Payment history immutable; import a distinct refund event')
            if entity=='invoices':
                job=one(c,'SELECT * FROM jobs WHERE id=?',(merged.get('job'),))
                if not job or job['status']!='complete':raise ValueError('Invoice requires completed job')
                if not merged.get('issued') or type(merged.get('total')) is not int or merged['total']<0:
                    raise ValueError('Invoice issue date and nonnegative total are required')
                if datetime.fromisoformat(merged['issued'])>datetime.fromisoformat(now(c)):
                    raise ValueError('Invoice issue date is in the future')
                if merged.get('due') and datetime.fromisoformat(merged['due'])<datetime.fromisoformat(merged['issued']):
                    raise ValueError('Invoice due date predates issue')
                ledger=c.execute('SELECT coalesce(sum(amount),0),min(created),count(*) FROM payments WHERE invoice=?',(local,)).fetchone()
                if not 0<=ledger[0]<=merged['total']:
                    raise ValueError('Invoice revision conflicts with recorded payments; reconcile the ledger first')
                if ledger[2] and (merged['job']!=existing['job'] or (ledger[1] and datetime.fromisoformat(ledger[1])<datetime.fromisoformat(merged['issued']))):
                    raise ValueError('Invoice revision conflicts with the job or date of recorded payments')
                data['status']='paid' if ledger[0]==merged['total'] and merged['total'] else 'partial' if ledger[0] else 'unpaid'
            if existing:
                if data:c.execute(f"UPDATE {table} SET "+','.join(k+'=?' for k in data)+' WHERE id=?',(*data.values(),local))
            else:insert(c,table,id=local,**data)
            if entity=='payments':
                paid=c.execute('SELECT coalesce(sum(amount),0) FROM payments WHERE invoice=?',(data['invoice'],)).fetchone()[0]
                c.execute('UPDATE invoices SET status=? WHERE id=?',('paid' if paid==invoice['total'] else 'pending',data['invoice']))
            c.execute('INSERT OR REPLACE INTO crm_sources VALUES(?,?,?,?,?,?,?)',(source,branch,entity,external,local,version,payload))
            insert(c,'crm_history',id=uuid.uuid4().hex,source=source,branch=branch,entity=entity,external_id=external,local_id=local,updated_at=version,payload=payload,recorded=now(c))
            if entity in ('customers','permissions'):
                u=one(c,'SELECT * FROM customers WHERE id=?',(local,))
                if u['optout'] or not u['consent']:c.execute("UPDATE tasks SET status='blocked' WHERE customer=? AND status IN ('pending','scheduled','approved','paused','retry_pending') AND kind IN ('recovery','reminder','renewal','retention','review','collection')",(local,))
            if entity in ('activities','calls'):
                record=one(c,f'SELECT * FROM {table} WHERE id=?',(local,))
                inbound=entity=='calls' or record['direction']=='inbound'
                text=record['transcript'] if entity=='calls' else record['message']
                customer=record['customer']
                if inbound and text:
                    suppress=requests_suppression(text);hazard=safety_risk(text)
                    if suppress:c.execute('UPDATE customers SET optout=1 WHERE id=?',(customer,))
                    # Imported customer text must pass the same deterministic safety gate as live intake.
                    if hazard and not one(c,"SELECT id FROM leads WHERE customer=? AND status='escalated'",(customer,)):
                        handoff='CRM-SAFETY-'+uuid.uuid4().hex
                        insert(c,'leads',id=handoff,customer=customer,created=now(c),source='CRM',service='emergency',message=text,status='escalated',priority='urgent',owner='manager',response_seconds=0)
                        insert(c,'tasks',id='CRM-HANDOFF-'+uuid.uuid4().hex,customer=customer,created=now(c),kind='emergency',status='pending',detail='Possible hazard in imported customer text. Urgent human safety review required; no routine booking or outreach.',evidence=local,due=now(c))
                    if suppress or hazard:
                        c.execute("UPDATE tasks SET status='blocked' WHERE customer=? AND status IN ('pending','scheduled','approved','paused','retry_pending') AND kind IN ('recovery','reminder','renewal','retention','review','collection')",(customer,))
                    else:c.execute("UPDATE tasks SET status='paused' WHERE customer=? AND status IN ('pending','scheduled','retry_pending') AND kind IN ('recovery','reminder')",(customer,))
            if entity=='opportunities' and data.get('status')!='open' and 'status' in data:c.execute("UPDATE tasks SET status='blocked' WHERE opportunity=? AND status IN ('pending','scheduled','approved','retry_pending')",(local,))
            changed.append({'row':index+1,'status':'updated' if existing else 'created','id':local})
        except (ValueError,KeyError,TypeError) as e:raise ValueError(f'Row {index+1}: {e}') from e
    return changed

def register(app,scope,Action):
    def body_object():
        body=request.get_json()
        if not isinstance(body,dict):raise HTTPException(422,'JSON body must be an object')
        return body

    @app.post('/api/crm/headers')
    def crm_headers(s=Depends(scope)):
        if s[1] not in ('owner','manager'):raise HTTPException(403,'CRM import requires owner or manager')
        body=body_object();text=body.get('csv','');entity=body.get('entity')
        if not isinstance(text,str) or len(text)>4_000_000 or entity not in ENTITIES:
            raise HTTPException(422,'Choose an entity and CSV under 4 MB')
        try:
            reader=csv.reader(io.StringIO(text.lstrip('\ufeff')),strict=True)
            headers=next(reader)
            if len(headers)>50 or len(headers)!=len(set(headers)) or any(not h for h in headers):
                raise ValueError('Use at most 50 unique nonempty headers')
            sample=[]
            for _,r in zip(range(3),reader):sample.append(r)
        except (StopIteration,csv.Error,ValueError) as exc:raise HTTPException(422,'Invalid CSV headers: '+str(exc))
        targets=sorted(set(ENTITIES[entity][2])|META_FIELDS)
        return {'headers':headers,'fields':targets,'sample':sample,
                'suggestions':{h:h if h in targets else '' for h in headers}}

    @app.get('/api/crm/schema')
    def crm_schema(s=Depends(scope)):
        if s[1] not in ('owner','manager'):raise HTTPException(403,'CRM import requires owner or manager')
        return {'entities':{name:sorted(set(fields)|META_FIELDS) for name,(_,_,fields) in ENTITIES.items()},
                'note':'Generic fictional mapping, not a certified CRM connector. Money is integer cents; booleans are true/false.'}

    @app.post('/api/crm/preview')
    def crm_preview(s=Depends(scope)):
        branch,role=s
        if role not in ('owner','manager'):raise HTTPException(403,'CRM import requires owner or manager')
        if request.content_length and request.content_length>4_000_000:raise HTTPException(413,'CRM batch exceeds 4 MB')
        body=body_object();source=body.get('source','fictional-crm')
        if not isinstance(source,str) or not source.strip() or len(source)>100:raise HTTPException(422,'Invalid source')
        records=body.get('records',[])
        if not isinstance(records,list):raise HTTPException(422,'records must be a list')
        files=body.get('files',[])
        if not isinstance(files,list) or any(not isinstance(f,dict) or f.get('entity') not in ENTITIES or not isinstance(f.get('csv'),str) for f in files):raise HTTPException(422,'Invalid CRM files')
        parsed,errors=parse_files(files,ENTITIES)
        if errors:return {'token':None,'errors':errors,'changes':[],'local_only':True}
        records=records+parsed
        if not isinstance(records,list) or not records or len(records)>5000:raise HTTPException(422,'Provide 1–5000 records')
        if any(not isinstance(r,dict) or r.get('entity') not in ENTITIES or not isinstance(r.get('data'),dict) for r in records):raise HTTPException(422,'Each record requires a supported entity and data object')
        import sqlite3
        with connect() as c:
            _schema(c);c.commit();c.execute('BEGIN IMMEDIATE');snapshot=_digest(c);c.execute('SAVEPOINT preview')
            try:
                changes=[];errors=[]
                for index,record in sorted(enumerate(records),key=lambda pair:ORDER[pair[1]['entity']]):
                    c.execute('SAVEPOINT preview_row')
                    try:
                        change=_apply(c,source,branch,[record])[0]
                        changes.append({**change,'row':index+1})
                    except (ValueError,sqlite3.Error) as exc:
                        c.execute('ROLLBACK TO preview_row')
                        errors.append(str(exc).replace('Row 1:',f'Row {index+1}:',1))
                    finally:c.execute('RELEASE preview_row')
                if errors:changes=[]
            finally:c.execute('ROLLBACK TO preview');c.execute('RELEASE preview')
            token=uuid.uuid4().hex if not errors else None
            if token:insert(c,'crm_stages',token=token,branch=branch,source=source,payload=json.dumps(records),snapshot=snapshot,status='previewed',created=now(c))
            return {'token':token,'errors':errors,'changes':changes,'local_only':True}

    @app.post('/api/crm/commit')
    def crm_commit(s=Depends(scope)):
        branch,role=s
        if role not in ('owner','manager'):raise HTTPException(403,'CRM import requires owner or manager')
        body=body_object()
        if body.get('confirmed') is not True:raise HTTPException(422,'Explicit confirmation required')
        with connect() as c:
            _schema(c);c.commit();c.execute('BEGIN IMMEDIATE')
            stage=one(c,'SELECT * FROM crm_stages WHERE token=? AND branch=?',(body.get('token'),branch))
            if not stage:raise HTTPException(404,'Preview not found')
            if stage['status']=='committed':return {'status':'already committed'}
            if _digest(c)!=stage['snapshot']:raise HTTPException(409,'Records changed; preview again')
            records=json.loads(stage['payload'])
            if any(r['entity'] in ('invoices','payments','options','billing_evidence') or r['entity']=='jobs' and any(k in r['data'] for k in ('amount','cost')) for r in records) and body.get('approved') is not True:raise HTTPException(422,'Exact financial batch approval required')
            changes=_apply(c,stage['source'],branch,records)
            c.execute("UPDATE crm_stages SET status='committed' WHERE token=?",(stage['token'],))
            insert(c,'audit',id='CRM-'+uuid.uuid4().hex,customer=None,created=now(c),actor=role,action='crm_commit',detail=json.dumps({'token':stage['token'],'branch':branch,'rows':len(changes)}),status='complete')
            return {'status':'committed','changes':changes,'local_only':True}
