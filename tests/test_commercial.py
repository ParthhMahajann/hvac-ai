from test_assurance import client, job_fixture, scan
from app.db import connect, insert

def test_future_receipt_and_open_filter(client):
    job_fixture()
    with connect() as c:
        insert(c,'payments',id='LATER',invoice='RA-I',created='2027-02-10',amount=50000,kind='payment')
    report=scan(client)
    case=next(x for x in report['cases'] if x['record_id']=='RA-balance')
    assert case['exposure_cents']==50000
    work=client.get('/api/assurance?status=working')
    assert work.status_code==200
    assert all(x['status'] not in ('RESOLVED','SUPPRESSED') for x in work.json['cases'])
