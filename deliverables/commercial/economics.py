"""Illustrative dollar inputs. Run with Python and an optional JSON scenario path."""
import json,sys
from pathlib import Path
from decimal import Decimal as D
def calculate(x):
    def n(k):return D(str(x[k]))
    staff=n('onboarding_hours')+n('review_hours_including_corrections')
    if not 0<=n('correction_hours')<=n('review_hours_including_corrections'):raise ValueError('Correction hours must be included in review hours')
    cost=staff*n('hourly_rate')+sum(n(k) for k in ('provider','infrastructure','acquisition'))
    unit=n('paid_per_job_before_refund')-n('refund_per_job')-n('direct_cost_per_job')
    benefit=None if x['incremental_jobs'] is None else n('incremental_jobs')*unit-n('fee')-n('buyer_added_expenses')
    return dict(agency_contribution=n('fee')-cost,buyer_illustrative_net=benefit,agency_cost_per_case=cost/n('cases') if n('cases') else None)
if __name__=='__main__':
    print(calculate(json.loads(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('scenario.json')).read_text())))
