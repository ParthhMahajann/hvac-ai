"""Disposable arithmetic and worksheet validation. Never a human measurement."""
import csv
from pathlib import Path
import shutil
import sys
import tempfile
from collections import Counter

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from deliverables.commercial import operator_study as study


def run():
    with tempfile.TemporaryDirectory(dir=ROOT/'data') as temp:
        path = Path(temp)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(study.tempfile,'mkdtemp',lambda **kw: str(path))
            study.prepare()
        with pytest.raises(ValueError):
            study.score(path,3600)
        conditions = Counter()
        for person in 'AB':
            file=path/(person+'.csv')
            with file.open(encoding='utf-8-sig', newline='') as f:
                rows=list(csv.DictReader(f))
            assert len(rows)==104 and set(Counter((r['condition'],r['kind']) for r in rows).values())=={26}
            for row in rows:
                assert bool(row['suggestion']) == (row['condition']=='assisted')
                assert not any(row[k] for k in study.INPUTS)
                conditions[row['record'],row['condition']] += 1
                row.update(category='uncertain',cited_record=row['record'],
                           review_seconds='30' if row['condition']=='blind' else '20',correction_seconds='3')
            def save():
                with file.open('w',newline='',encoding='utf-8-sig') as out:
                    w=csv.DictWriter(out,fieldnames=list(rows[0]))
                    w.writeheader()
                    w.writerows(rows)
            save()
        assert len(conditions)==208 and set(conditions.values())=={1}
        result=study.score(path,3600)
        for arm, seconds in [('blind',30),('assisted',20)]:
            assert result[arm]==dict(count=104,correct=13,citations=104,seconds=104*seconds,
                                     corrections=312,labor_cents_per_case=seconds)
        for key, value in [('correction_seconds','31'),('category',''),('record','changed'),('suggestion','fabricated')]:
            original=rows[0][key]
            rows[0][key]=value
            save()
            with pytest.raises(ValueError):
                study.score(path,3600)
            rows[0][key]=original
        shutil.copyfile(path/'A.csv',path/'B.csv')
        with pytest.raises(ValueError):
            study.score(path,3600)
    print('PASS balanced assignments, held-back hints, inclusive cost arithmetic and invalid input rejection')


if __name__=='__main__':
    run()
