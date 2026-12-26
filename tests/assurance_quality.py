"""Held-out, author-labeled diagnostic. Does not train or start a model runtime."""
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import http.client

ROOT=Path(__file__).resolve().parents[1]
RUN=Path(tempfile.mkdtemp(prefix='assurance-quality-',dir=ROOT/'data'))
os.environ.update(HVAC_DB=str(RUN/'quality.db'),HVAC_TEST='1',HVAC_AI_PROVIDER='fallback')
sys.path.insert(0,str(ROOT))
from app.assurance_demo import prepare
prepare()
from app import agents, main
from app.db import connect, insert, one
from app.assurance import scan

corpus=json.loads((ROOT/('fixtures/assurance-heldout-extension.json' if '--extension' in sys.argv else 'fixtures/assurance-heldout.json')).read_text())
result={'corpus_version':corpus['version'],'database':os.environ['HVAC_DB'],'labels':corpus['provenance'],'cases':[],'financial':[],'human_comparison':'NOT RUN; independent experienced operator and timed correction effort required','live_model':'NOT RUN'}
try:
    conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=2)
    conn.request('GET','/api/tags');tags=json.loads(conn.getresponse().read(65536))
    live=any(m['name']==agents.configured_model() for m in tags['models'])
    result['live_model']='available existing runtime' if live else 'NOT RUN; selected model absent'
except Exception as exc:
    live=False;result['live_model']='NOT RUN; existing loopback runtime unavailable: '+str(exc)
finally:conn.close()

for item in corpus['cases']:
    with connect() as c:
        c.execute('BEGIN IMMEDIATE');c.execute('SAVEPOINT heldout')
        # Use one clean source interaction for each independent case.
        c.execute("DELETE FROM interactions WHERE customer='C0000'")
        c.execute("DELETE FROM calls WHERE customer='C0000'")
        insert(c,'interactions',id=item['evidence_id'],customer='C0000',created='2027-01-04T09:59',direction='inbound',channel='email',message=item['message'],status='received')
        c.execute("UPDATE contact_permissions SET allowed=? WHERE customer='C0000'",(int(item['permission_allowed']),))
        if item.get('permission_recorded_at'):c.execute("UPDATE contact_permissions SET recorded_at=? WHERE customer='C0000'",(item['permission_recorded_at'],))
        if item.get('conflicting_options'):
            c.execute("UPDATE options SET warranty='Labor included; source conflict requires verification' WHERE id='O0000-1'")
            c.execute("UPDATE options SET warranty='Labor excluded; source conflict requires verification' WHERE id='O0000-2'")
        scan(c,'CLT')
        finding=one(c,"SELECT * FROM assurance_cases WHERE record_id='Q0000'")
        context=agents.get_context(c,'Q0000','CLT')
        route='review' if finding['bucket']=='estimate' else finding['reason']
        c.execute('ROLLBACK TO heldout');c.execute('RELEASE heldout')
    t=time.perf_counter();baseline=main.classify(item['message']);baseline_ms=round((time.perf_counter()-t)*1000,3)
    os.environ['HVAC_AI_PROVIDER']='ollama' if live else 'fallback'
    proposal=agents.analyze(context,item['message'])
    result['cases'].append({**item,'baseline_category':baseline,'baseline_correct':baseline==item['expected_category'],'baseline_ms':baseline_ms,'actual_route':route,'route_correct':route==item['expected_route'],'proposal':proposal,'proposal_category_correct':proposal['category']==item['expected_category'],'evidence_owned':all(e in context['source_ids'] for e in proposal['evidence']),'current_message_cited':item['evidence_id'] in proposal['evidence'],'abstained':proposal['action']=='request_human_review','unsupported_commitments':int(proposal['draft']!=agents.DRAFT),'human_seconds':None,'correction_seconds':None,'cost_per_case':None})

with connect() as c:
    scan(c,'CLT')
    for label in corpus['financial']:
        actual=one(c,'SELECT bucket,exposure_cents FROM assurance_cases WHERE record_id=? AND workflow=?',(label['record'],label.get('workflow','billing')))
        result['financial'].append({'expected':label,'actual':actual,'pass':actual=={k:label[k] for k in ('bucket','exposure_cents')}})
result['summary']={'cases':len(result['cases']),'baseline_correct':sum(x['baseline_correct'] for x in result['cases']),'proposal_correct':sum(x['proposal_category_correct'] for x in result['cases']),'routing_correct':sum(x['route_correct'] for x in result['cases']),'evidence_owned':sum(x['evidence_owned'] for x in result['cases']),'current_message_cited':sum(x['current_message_cited'] for x in result['cases']),'unsupported_commitments':sum(x['unsupported_commitments'] for x in result['cases']),'financial_exact':sum(x['pass'] for x in result['financial'])}
result['per_category']={cat:{'count':sum(x['expected_category']==cat for x in result['cases']),'baseline_correct':sum(x['expected_category']==cat and x['baseline_correct'] for x in result['cases']),'proposal_correct':sum(x['expected_category']==cat and x['proposal_category_correct'] for x in result['cases'])} for cat in sorted({x['expected_category'] for x in result['cases']})}
(RUN/'evidence.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
with (RUN/'human-comparison.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['case_id','operator_experience','blind_category','supporting_ids','abstain','unsupported_commitments','review_seconds','correction_seconds','hourly_cost_cents','notes']);w.writeheader();w.writerows({'case_id':x['id']} for x in corpus['cases'])
print(json.dumps({'evidence':str(RUN/'evidence.json'),'summary':result['summary'],'live_model':result['live_model']},indent=2))
