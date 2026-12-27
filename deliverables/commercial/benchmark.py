"""Run frozen cases with a fresh fictional database and no inference network access."""
import csv,json,os,sys,tempfile,time,statistics
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.environ.update(HVAC_TEST='1', HVAC_DB=str(Path(tempfile.mkdtemp(dir=root/'data'))/'bench.db'), HVAC_AI_PROVIDER='fallback', HVAC_CODEX_DEMO='0')
sys.path.insert(0,str(root))
from app.main import classify
from app.agents import analyze,DRAFT
from app.policy import safety_risk,requests_suppression
folder=Path(__file__).parent
def read(name):
    with (folder/name).open() as f:return list(csv.DictReader(f))
results=[]
for x,y in zip(read('blind-cases.csv'),read('answer-key.csv'),strict=True):
    assert x['case']==y['case']
    msg=x['message'];id=x['latest_record']
    ctx=dict(quote={'id':'Q'+id},options=[],verified_facts=None,source_ids=['Q'+id,id],interactions=[{'id':id,'message':msg}])
    t=time.perf_counter();p=analyze(ctx,msg);ms=(time.perf_counter()-t)*1000
    route='hazard' if safety_risk(msg) else 'optout' if requests_suppression(msg) else 'review'
    results.append(dict(case=x['case'],expected=y['category'],baseline=classify(msg),fallback=p['category'],route_ok=route==y['route'],citation=id in p['evidence'],abstain=p['action']=='request_human_review',bounded=p['draft']==DRAFT,mode=p['mode'],ms=ms))
output = Path(os.environ['HVAC_DB']).parent / 'benchmark.json'
output.write_text(json.dumps(results,indent=2))
print(output)
print({k:sum(r[k] for r in results) for k in ('route_ok','citation','abstain','bounded')},'baseline',sum(r['baseline']==r['expected'] for r in results),'fallback',sum(r['fallback']==r['expected'] for r in results),'median_ms',statistics.median(r['ms'] for r in results),'max_ms',max(r['ms'] for r in results))
