"""Compare independent cents labels to actual assurance findings on disposable rows."""
import csv,os,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.environ.update(HVAC_DB=str(Path(tempfile.mkdtemp(dir=root/'data'))/'finance.db'),HVAC_TEST='1',HVAC_AI_PROVIDER='fallback',HVAC_CODEX_DEMO='0')
sys.path.insert(0,str(root))
from app.main import app
from app.db import connect,insert
from app.assurance import findings
with Path(__file__).with_name('financial-labels.csv').open() as f:
    cases=list(csv.DictReader(line for line in f if not line.startswith('#')))
with connect() as c:
    for r in cases:
        j=r['job'];kind=r['classification'];amount=int(r['total'])
        insert(c,'jobs',id=j,customer='C0000',status='complete',start='2027-01-02',amount=amount)
        insert(c,'billing_evidence',id='B'+j,job=j,customer='C0000',classification=kind if kind in ('warranty','no_charge') else 'billable',authorized_total=amount,authorization_ref='A'+j,work_order=None if kind=='missing_order' else 'W'+j,source_date='2027-01-03',disputed=int(kind=='disputed'))
        if kind in ('billable','disputed'):
            insert(c,'invoices',id='I'+j,job=j,issued='2027-01-02',total=amount,status='partial')
            for field,sign in [('paid',1),('refund',-1)]:
                if int(r[field]):insert(c,'payments',id=field+j,invoice='I'+j,created='2027-01-03',amount=sign*int(r[field]),kind=field)
    results={r['record_id']:r for r in findings(c,'CLT')}
    for case in cases:
        actual=results[case['job']]
        assert actual['bucket']==case['expected_bucket'] and actual['exposure_cents']==(int(case['expected_exposure']) if case['expected_exposure'] else None),case
print(len(cases),'independent financial labels matched')
