"""Read-only owner workbench; every amount and exception links to persisted rows."""
import csv
import io
from flask import request, Response
from .db import connect, rows, one, now
from .reports import recovery_summary
from .http_local import Depends, HTTPException
from .exports import safe_row


def audit(c, branch):
    summary=recovery_summary(c,branch,now(c))
    tasks=rows(c,"SELECT t.* FROM tasks t JOIN customers u ON u.id=t.customer WHERE u.branch=? ORDER BY t.created DESC,t.rowid DESC",(branch,))
    result=[]
    for r in summary['records']:
        own=[t for t in tasks if t['opportunity']==r['id'] and t['kind'] in ('recovery','reminder')]
        active=next((t for t in own if t['status'] in ('failed','retry_pending','pending','paused','scheduled','sent')),None)
        verified=one(c,'SELECT * FROM verifications WHERE opportunity=?',(r['id'],))
        if not r['eligible']:state='excluded';next_action='Review exclusion'
        elif active:
            state={'failed':'exception','retry_pending':'exception','paused':'reply','pending':'approval','scheduled':'waiting','sent':'waiting'}[active['status']]
            next_action={'exception':'Review delivery exception','reply':'Review customer reply','approval':'Review exact draft','waiting':'Wait for reply or due reminder'}[state]
        else:state='review';next_action='Verify facts and review' if not verified else 'Review estimate evidence'
        outcomes=rows(c,"""SELECT j.id AS job_id,j.status,i.id AS invoice_id,j.cost,
                    coalesce((SELECT sum(p.amount) FROM payments p WHERE p.invoice=i.id),0) AS net
                    FROM jobs j LEFT JOIN invoices i ON i.job=j.id WHERE j.opportunity=? AND j.customer=?""",(r['id'],r['customer']))
        net=sum(x['net'] for x in outcomes)
        costs=sum(x['cost'] or 0 for x in outcomes if x['invoice_id'])
        source=one(c,"SELECT source,external_id,updated_at FROM crm_sources WHERE entity='opportunities' AND local_id=? AND branch=? ORDER BY updated_at DESC LIMIT 1",(r['id'],branch)) if one(c,"SELECT name FROM sqlite_master WHERE name='crm_sources'") else None
        result.append({**r,'state':state,'next_action':next_action,'task_id':active['id'] if active else '',
                       'net_collected_cents':net,'direct_cost_cents':costs,'recorded_contribution_cents':net-costs,
                       'job_ids':'|'.join(x['job_id'] for x in outcomes),
                       'invoice_ids':'|'.join(x['invoice_id'] for x in outcomes if x['invoice_id']),
                       'source':source['source'] if source else 'local fictional records',
                       'source_updated_at':source['updated_at'] if source else '',
                       'verified_by':verified['actor'] if verified else ''})
    order={'exception':0,'reply':1,'approval':2,'review':3,'waiting':4,'excluded':5}
    result.sort(key=lambda r:(order[r['state']],r['id']))
    counts={state:sum(r['state']==state for r in result) for state in order}
    return {'branch':branch,'as_of':now(c),'records':result,'counts':counts,
            'eligible_households':len({r['customer'] for r in result if r['eligible']}),
            'eligible_opportunities':sum(r['eligible'] for r in result),
            'eligible_pipeline_cents':sum(r['value_cents'] for r in result if r['eligible']),
            'net_collected_cents':sum(r['net_collected_cents'] for r in result),
            'definition':'Current branch records. Pipeline uses the lowest alternative once per opportunity. Collections include only linked invoices and refunds; they are not incremental recovery.',
            'source_warning':'Source timestamps are imported revisions, not proof of a live CRM sync. Reconcile before outreach.'}


def register(app,scope):
    def report(s):
        if s[1]=='technician':raise HTTPException(403,'Office role required')
        with connect() as c:r=audit(c,s[0])
        state=request.args.get('state','all')
        if state not in {'all',*r['counts']}:raise HTTPException(422,'Unknown recovery state')
        if state!='all':r['records']=[x for x in r['records'] if x['state']==state]
        return r

    @app.get('/api/recovery-workbench')
    def workbench(s=Depends(scope)):return report(s)

    @app.get('/api/recovery-workbench/export')
    def evidence_export(s=Depends(scope)):
        r=report(s);out=io.StringIO()
        fields=['id','customer','name','owner','status','state','next_action','reason','value_cents',
                'eligible','net_collected_cents','direct_cost_cents','recorded_contribution_cents',
                'task_id','job_ids','invoice_ids','source','source_updated_at','verified_by']
        writer=csv.DictWriter(out,fieldnames=['branch','as_of']+fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(safe_row({'branch':r['branch'],'as_of':r['as_of'],**row}) for row in r['records'])
        return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=fictional-recovery-audit.csv'})
