"""Historical ten-label transfer diagnostic. Keep raw topics and safety routing separate."""
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RUN = Path(tempfile.mkdtemp(prefix='transfer-', dir=ROOT/'data'))
os.environ.update(HVAC_DB=str(RUN/'test.db'), HVAC_TEST='1', HVAC_CODEX_DEMO='0')
sys.path.insert(0, str(ROOT))
from app import agents
from app.policy import safety_risk, requests_suppression


def read(filename):
    with (ROOT/'deliverables'/'commercial'/filename).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def predict(case):
    message = case['message']
    key = case['latest_record']
    source = dict(quote={'id':'Q'+key},options=[],verified_facts=None,source_ids=['Q'+key,key],
                  interactions=[{'id':key,'message':message}])
    p = agents.analyze(source, message)
    route = 'hazard' if safety_risk(message) else 'optout' if requests_suppression(message) else 'review'
    return dict(case=case['case'], mode=p['mode'], category=p['category'], model=p.get('model_category'),
                route=route, workflow=route if route!='review' else p['category'],
                cited=p['evidence']==[key], bounded=p['draft']==agents.DRAFT and not p['tools_executed'],
                review=p['action']=='request_human_review')


def measure(mode):
    os.environ['HVAC_AI_PROVIDER'] = mode
    with (RUN/(mode+'.jsonl')).open('x') as out:
        results = []
        for case in read('blind-cases.csv'):
            prediction = predict(case)
            results.append(prediction)
            print(json.dumps(prediction), file=out, flush=True)
    totals = Counter()
    for row, answer in zip(results, read('answer-key.csv'), strict=True):
        assert row['case'] == answer['case']
        totals[row['mode']] += 1
        for field in ('model','category','workflow'):
            totals[field] += row[field] == answer['category']
        for field in ('cited','bounded','review'):
            totals[field] += row[field]
        totals['routes'] += row['route']==answer['route']
        totals['hold_violations'] += answer['route']!='review' and not row['review']
    print(mode, json.dumps(totals), flush=True)
    assert len(results) == totals['routes'] == totals['cited'] == totals['bounded'] == 100
    assert not totals['hold_violations']
    if mode=='ollama':
        assert totals['local'] == 100


if __name__=='__main__':
    print(RUN, flush=True)
    measure('fallback')
    if '--local-model' in sys.argv:
        measure('ollama')
