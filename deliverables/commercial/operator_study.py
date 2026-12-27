"""Counterbalanced fictional operator worksheets and strict local scoring. No application imports."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import random
import tempfile

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ('category', 'cited_record', 'review_seconds', 'correction_seconds')
TOPICS = {'comparison','financing','maintenance','repair','replacement','timing','uncertain','warranty'}


def cases():
    messages = {}
    for text in (ROOT/'fixtures/office-release-v1.txt').read_text(encoding='utf8').splitlines():
        if text.strip() and not text.startswith('['):
            messages[hashlib.sha256(text.encode()).hexdigest()] = text
    with (ROOT/'docs/office-release-results.csv').open(encoding='utf8') as f:
        source = list(csv.DictReader(f))
    if (len(source)!=104 or len({r['source'] for r in source})!=104 or
            set(messages)!={r['message_sha256'] for r in source} or len(messages)!=104):
        raise ValueError('Mismatched release fixtures')
    for row in source:
        row['message'] = messages[row['message_sha256']]
        if row['message'].lstrip().startswith(('=','+','-','@')):
            raise ValueError('Unsafe spreadsheet field')
    return source


def worksheet(source, participant):
    # Each message appears once per reviewer and once per condition across reviewers.
    rows = []
    for index, case in enumerate(source):
        assisted = (index%4 in (0,3)) == (participant=='A')
        rows.append(dict(record=case['source'], kind=case['kind'], message=case['message'],
                         condition='assisted' if assisted else 'blind',
                         suggestion=case['final'] if assisted else '',
                         **dict.fromkeys(INPUTS,'')))
    random.Random('office-study-'+participant).shuffle(rows)
    return rows


def prepare():
    source = cases()
    path = Path(tempfile.mkdtemp(prefix='operator-study-',dir=ROOT/'data'))
    for person in 'AB':
        rows = worksheet(source, person)
        with (path/(person+'.csv')).open('x',newline='',encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return path


def score(path, hourly_cents):
    if not 0 < hourly_cents <= 1000000:
        raise ValueError('Enter the agreed hourly labor rate in integer cents')
    source = cases()
    key = {r['source']:r['expected'] for r in source}
    results = {arm:dict(count=0, correct=0, citations=0, seconds=0, corrections=0)
               for arm in ('blind','assisted')}
    for person in 'AB':
        with (path/(person+'.csv')).open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            expected = worksheet(source, person)
            if reader.fieldnames!=list(expected[0]):
                raise ValueError('Keep the original header')
            for row, original in zip(reader, expected, strict=True):
                if None in row or any(row[k]!=v for k,v in original.items() if k not in INPUTS):
                    raise ValueError('Keep original records, order, assistance and condition')
                if (row['category'] not in TOPICS or not row['cited_record'] or
                        not all((row[k] or '').isascii() and row[k].isdigit()
                                for k in ('review_seconds','correction_seconds'))):
                    raise ValueError(f"Missing or invalid response in {person} {original['record']}")
                seconds, correction = int(row['review_seconds']),int(row['correction_seconds'])
                if not (1<=seconds<=86400 and 0<=correction<=seconds):
                    raise ValueError('Corrections must be included within total time')
                arm = results[row['condition']]
                arm['count'] += 1
                arm['correct'] += row['category']==key[row['record']]
                arm['citations'] += row['cited_record']==row['record']
                arm['seconds'] += seconds
                arm['corrections'] += correction
    for arm in results.values():
        divisor = 3600*arm['count']
        arm['labor_cents_per_case'] = (hourly_cents*arm['seconds']+divisor//2)//divisor
    return results


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score',type=Path)
    parser.add_argument('--hourly-cents',type=int)
    args = parser.parse_args()
    if args.score:
        path=args.score.resolve()
        if path.parent!=ROOT/'data' or not path.name.startswith('operator-study-') or not args.hourly_cents:
            parser.error('Select an existing study in data and provide --hourly-cents')
        print(json.dumps(score(path,args.hourly_cents),indent=2))
    else:
        print(prepare())
