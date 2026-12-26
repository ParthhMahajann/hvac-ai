"""Chrome acceptance using the same importer and real source-backed queue."""
import csv
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time

ROOT=Path(__file__).resolve().parents[1]
RUN=Path(tempfile.mkdtemp(prefix='assurance-browser-',dir=ROOT/'data'))
LIVE='--live-model' in sys.argv
os.environ.update(HVAC_DB=str(RUN/'browser.db'),HVAC_TEST='1',HVAC_AI_PROVIDER='ollama' if LIVE else 'fallback')
sys.path.insert(0,str(ROOT))
from app.assurance_demo import prepare
prepare()
from app.main import app
from app.db import connect
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
import psutil

server=make_server('127.0.0.1',0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
evidence={'database':os.environ['HVAC_DB'],'mode_requested':'live local model' if LIVE else 'deterministic fallback','checks':[],'errors':[],'external_requests':[],'timings':{},'url_during_test':url}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.on('pageerror',lambda e:evidence['errors'].append(str(e)))
    def route(r):
        if r.request.url.startswith(url):r.continue_()
        else:evidence['external_requests'].append(r.request.url);r.abort()
    page.route('**/*',route)
    t=time.perf_counter();page.goto(url+'/?view=assurance');page.get_by_role('button',name='Start session',exact=True).click()
    page.get_by_role('heading',name='Revenue assurance',exact=True).wait_for()
    page.locator('#raRows tr').first.wait_for();evidence['timings']['initial_seconds']=round(time.perf_counter()-t,3)
    for width,height in [(1366,768),(1920,1080),(390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(RUN/f'dashboard-{width}.png'),full_page=True)
    page.set_viewport_size({'width':1366,'height':768})
    page.locator('#raWorkflow').select_option('billing');page.locator('#raSearch').fill('RA-J-missing')
    assert page.locator('#raRows tr').count()==1
    assert '$800.00' in page.locator('#raRows').inner_text()
    page.locator('[data-ra-case]').click();page.get_by_role('heading',name='RA-J-missing · MISSING_INVOICE').wait_for()
    assert 'RA-AUTH-missing' in page.locator('#raDetail').inner_text()
    page.locator('#raNote').fill('Verified fictional work order and supported amount. Billing stays with staff.')
    page.locator('#raDecision').select_option('assign');page.locator('#raOwner').select_option('owner');page.locator('[data-ra=decision]').click()
    page.wait_for_function("document.querySelector('#raDetail')?.innerText.includes('Assigned') || document.querySelector('#raDetail')?.innerText.includes('assign')")
    page.locator('#raNote').fill('Source reviewed; follow up with billing owner.')
    page.locator('#raDecision').select_option('evidence');page.locator('[data-ra=decision]').click()
    page.wait_for_function("document.querySelector('#raDetail')?.innerText.includes('READY_FOR_REVIEW')")
    evidence['checks'].append('Source drilldown, responsible role assignment, evidence and timestamped audit via UI')
    with page.expect_download() as download:page.locator('[data-ra=export]').click()
    download.value.save_as(str(RUN/'filtered.csv'))
    exported=list(csv.DictReader(io.StringIO((RUN/'filtered.csv').read_text())))
    assert len(exported)==1 and exported[0]['record_id']=='RA-J-missing' and exported[0]['exposure_cents']=='80000'
    page.locator('#raWorkflow').select_option('all');page.locator('#raSearch').fill('Q0000');page.locator('[data-ra-case]').click()
    page.get_by_role('heading',name='Q0000 · UNRESOLVED_ESTIMATE').wait_for()
    t=time.perf_counter();page.locator('[data-ra=analyze]').click();page.get_by_role('heading',name=('local' if LIVE else 'fallback')+' recommendation').wait_for(timeout=75000)
    evidence['timings']['analysis_seconds']=round(time.perf_counter()-t,3)
    page.locator('#raDecision').select_option('approve');page.locator('#raNote').fill('Advisor checked all available quote facts; unknown labor terms require callback.');page.locator('#raConfirmed').check()
    page.locator('[data-ra=decision]').click();page.get_by_role('heading',name='Recorded exact approval').wait_for()
    assert 'household0@example.test' in page.locator('#raDetail').inner_text()
    page.screenshot(path=str(RUN/'approved-1366.png'),full_page=True)
    evidence['checks'].append('Latest evidence analyzed in '+('live local model' if LIVE else 'fallback')+', exact recipient safe draft approval recorded with no send')
    assert page.request.post(url+'/api/action',data={'action':'reply','id':'C0000','data':{'message':'Please compare the other package first'}}).ok
    with page.expect_response(lambda r:'/api/assurance' in r.url and r.request.method=='GET'):
        page.locator('[data-ra=scan]').click()
    page.locator('[data-ra-case]').wait_for();page.locator('[data-ra-case]').click()
    page.wait_for_function("document.querySelector('#raDetail')?.innerText.includes('source_changed')")
    assert page.get_by_role('heading',name='Recorded exact approval').count()==0
    assert 'source_changed' in page.locator('#raDetail').inner_text()
    evidence['checks'].append('API reply invalidates prior UI approval and preserves audit history')
    page.locator('.ra-method').nth(1).locator('summary').first.click();page.locator('[data-ra=sensitivity]').click();page.get_by_text('$3,600.00 illustrative net benefit;',exact=False).wait_for()
    page.locator('#raReliable').uncheck();page.locator('[data-ra=sensitivity]').click();page.get_by_text('No reliable comparison: incremental value withheld.',exact=True).wait_for()
    evidence['checks'].append('Sensitivity exact $3600 and missing-comparison withholding via UI')
    # Demonstrate valid + rejected staged CRM batches using existing JSON importer API.
    valid=json.loads((ROOT/'fixtures/assurance-valid.json').read_text())
    preview=page.request.post(url+'/api/crm/preview',data=valid).json();assert not preview['errors']
    assert all(x['status']=='unchanged' for x in preview['changes'])
    assert page.request.post(url+'/api/crm/commit',data={'token':preview['token'],'confirmed':True,'approved':True}).ok
    bad=page.request.post(url+'/api/crm/preview',data=json.loads((ROOT/'fixtures/assurance-invalid.json').read_text())).json()
    assert len(bad['errors'])==2 and not bad['token']
    evidence['checks'].append('Canonical fixture replay idempotent and two semantic errors rejected (API); mapping UI covered by existing browser_rebuild')
    page.locator('#raWorkflow').select_option('billing');page.locator('#raSearch').fill('RA-J-balance');page.get_by_role('button',name='Review RA-J-balance',exact=True).click()
    page.get_by_role('heading',name='RA-J-balance · INVOICE_BALANCE').wait_for()
    assert '$500.00' in page.locator('#raDetail').inner_text()
    page.locator('#raStatus').select_option('all');page.locator('#raSearch').fill('RA-J-warranty');page.locator('[data-ra-case]').click()
    page.get_by_role('heading',name='RA-J-warranty · ZERO_CHARGE').wait_for()
    assert 'ZERO_CHARGE' in page.locator('#raDetail').inner_text()
    for width,height in [(1920,1080),(390,844)]:
        page.set_viewport_size({'width':width,'height':height});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(RUN/f'evidence-{width}.png'),full_page=True)
    evidence['checks'].append('Real invoice balance and zero-charge exclusion rendered at desktop and phone widths')
    with connect() as c:
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    evidence['app_rss_bytes']=psutil.Process().memory_info().rss
    assert not evidence['errors'] and not evidence['external_requests'],evidence
    browser.close()
server.shutdown()
(RUN/'evidence.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps(evidence,indent=2))
