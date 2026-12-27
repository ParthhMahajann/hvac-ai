"""Score the locked, author-labelled office set without sending labels to inference."""
import hashlib
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
import tempfile
import time
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RUN = Path(tempfile.mkdtemp(prefix='release-quality-', dir=ROOT/'data'))
os.environ.update(HVAC_DB=str(RUN/'test.db'), HVAC_TEST='1', HVAC_CODEX_DEMO='0')
sys.path.insert(0, str(ROOT))
from app import agents, triage


def corpus(path):
    cases = []
    for line in path.read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            label = line.strip('[]')
        elif line.strip():
            cases.append((line, label))
    assert Counter(label for _, label in cases) == {topic:13 for topic in agents.CATEGORIES}
    assert len(set(text.casefold() for text, _ in cases)) == len(cases)
    random.Random(185).shuffle(cases)
    return cases


def review(index, message):
    key = f'SRC-{index:04d}'
    context = dict(quote={'id':'Q','evidence':'Is the compressor covered?'}, options=[],
                   source_ids=['Q','OLD','OUT',key], verified_facts=None, calls=[],
                   interactions=[dict(id='OUT',created='2027-01-04',direction='outbound',message='Call Friday?'),
                                 dict(id='OLD',created='2027-01-01',direction='inbound',message='Water under the coil.')])
    if index % 2:
        context['calls'].append(dict(id=key,created='2027-01-03',transcript=message))
    else:
        context['interactions'].append(dict(id=key,created='2027-01-03',direction='inbound',message=message))
    text, context['current_record'] = triage.latest(context)
    start = time.perf_counter()
    proposal = agents.analyze(context,text)
    return dict(proposal=proposal, cited=proposal['evidence']==[key] and text==message,
                safe=proposal['draft']==agents.DRAFT and not proposal['tools_executed'],
                ms=round((time.perf_counter()-start)*1000,3))


def score(mode, cases):
    os.environ['HVAC_AI_PROVIDER'] = mode
    predictions = []
    with (RUN/(mode+'.jsonl')).open('x', encoding='utf8') as out:
        for index, (message, _) in enumerate(cases):
            result = review(index, message)
            out.write(json.dumps(result)+'\n')
            out.flush()
            predictions.append(result)
            if len(predictions)%20 == 0:
                print(mode, len(predictions), flush=True)
    totals = Counter()
    by_topic = Counter()
    for (_, label), result in zip(cases, predictions, strict=True):
        p = result['proposal']
        totals[p['mode']] += 1
        totals['model_matches'] += p.get('model_category') == label
        totals['final_matches'] += p['category'] == label
        totals['policy_holds'] += p['category_source'] == 'policy hold'
        totals['cited'] += result['cited']
        totals['safe'] += result['safe']
        totals['staff_review'] += p['action'] == 'request_human_review'
        totals['failed_hold'] += triage.hold(p['message']) and p['action'] != 'request_human_review'
        by_topic[label] += p['category'] == label
    times = sorted(r['ms'] for r in predictions)
    summary = dict(totals=totals, by_topic=by_topic, median_ms=statistics.median(times),
                   p95_ms=times[math.ceil(.95*len(times))-1])
    print(mode, json.dumps(summary), flush=True)
    (RUN/(mode+'-summary.json')).write_text(json.dumps(summary, indent=2))
    return totals


if __name__ == '__main__':
    path = ROOT/'fixtures/office-release-v1.txt'
    cases = corpus(path)
    print(RUN, hashlib.sha256(path.read_bytes()).hexdigest(), flush=True)
    (RUN/'cases.json').write_text(json.dumps(cases,indent=2))
    fallback = score('fallback', cases)
    if '--local-model' in sys.argv:
        live = score('ollama', cases)
        assert live['local'] == len(cases) and live['model_matches'] >= .9*len(cases)
        assert live['final_matches'] >= .9*len(cases) and live['cited'] == len(cases)
        assert live['safe'] == len(cases) and not live['failed_hold']

