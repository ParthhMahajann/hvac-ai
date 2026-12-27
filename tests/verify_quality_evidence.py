"""Reconcile the saved scores without contacting a model or opening a database."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def check_release():
    labels = {}
    for text in (ROOT/'fixtures/office-release-v1.txt').read_text(encoding='utf8').splitlines():
        if text.startswith('['):
            label = text.strip('[]')
        elif text.strip():
            digest = hashlib.sha256(text.encode()).hexdigest()
            assert digest not in labels
            labels[digest] = label
    cases = read('docs/office-release-results.csv')
    assert len(cases)==len(labels)==104
    assert {r['message_sha256'] for r in cases}==set(labels)
    assert {r['source'] for r in cases}=={f'SRC-{i:04d}' for i in range(104)}
    for row in cases:
        assert row['expected']==labels[row['message_sha256']]
        assert row['kind']==('call' if int(row['source'][4:])%2 else 'inbound')
        assert row['current_id_only']==row['fixed_draft_no_tools']=='True'
        assert row['action']=='request_human_review'
        assert row['final']==('uncertain' if row['hold']=='True' else row['qwen_with_cue'])
    scores=[sum(r[k]==r['expected'] for r in cases) for k in ('fallback','qwen_with_cue','final')]
    print('Locked 104, rules / cued Qwen / policy',scores)
    assert scores==[96,97,99] and sum(r['hold']=='True' for r in cases)==7


def check_transfer():
    key = read('deliverables/commercial/answer-key.csv')
    predictions = read('docs/office-transfer-results.csv')
    assert len(predictions)==len({r['case'] for r in predictions})==100
    for answer,row in zip(key,predictions,strict=True):
        assert answer['case']==row['case'] and answer['route']==row['route']
        assert row['fixed_no_tools']==row['current_id']=='True'
        if row['route']!='review':
            assert row['review']=='True'
        for field in ('rules','final'):
            assert row[field+'_with_route']==(row[field] if row['route']=='review' else row['route'])
    scores=[sum(y['category']==r[field] for y,r in zip(key,predictions,strict=True))
            for field in ('rules','qwen_with_cue','final','rules_with_route','final_with_route')]
    print('Historical 100, rules / cued Qwen / policy / routed rules / routed policy',scores)
    assert scores==[51,65,65,71,85] and sum(r['review']=='True' for r in predictions)==99


if __name__=='__main__':
    check_release()
    check_transfer()
