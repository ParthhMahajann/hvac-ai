"""Rebuild UI acceptance on a disposable DB with no external requests."""
import csv
import io
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RUN=Path(tempfile.mkdtemp(prefix='rebuild-browser-',dir=ROOT/'data'))
os.environ['HVAC_DB']=str(RUN/'demo.db')
os.environ['HVAC_TEST']='1'
os.environ['HVAC_AI_PROVIDER']='fallback'
sys.path.insert(0,str(ROOT))
from app.main import app
from app.db import connect,one
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
import psutil

server=make_server('127.0.0.1',0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
evidence={'url_during_test':url,'database':str(RUN/'demo.db'),'mode':'configured deterministic fallback',
          'checks':[],'errors':[],'external_requests':[],'timings':{}}
process=psutil.Process();cpu_before=sum(process.cpu_times()[:2]);started=time.perf_counter()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.on('pageerror',lambda e:evidence['errors'].append(str(e)))
    def route(r):
        if r.request.url.startswith(url+'/'):r.continue_()
        else:evidence['external_requests'].append(r.request.url);r.abort()
    page.route('**/*',route)
    t=time.perf_counter();page.goto(url);page.get_by_role('button',name='Start session',exact=True).click()
    page.get_by_role('heading',name='Operations overview').wait_for()
    evidence['timings']['login_overview_seconds']=round(time.perf_counter()-t,3)
    t=time.perf_counter();page.locator('[data-page=recovery]').click()
    page.get_by_role('heading',name='Recovery workbench',exact=True).wait_for()
    page.locator('#recoveryFilter').wait_for()
    evidence['timings']['workbench_seconds']=round(time.perf_counter()-t,3)
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    assert page.evaluate('document.documentElement.scrollHeight<2000')
    page.screenshot(path=str(RUN/'workbench-1366.png'),full_page=True)
    r=page.request.get(url+'/api/recovery-workbench').json()
    assert len(r['records'])==650 and sum(r['counts'].values())==650
    page.locator('#recoveryFilter').select_option('excluded')
    page.wait_for_function("document.querySelectorAll('.recovery-ledger tbody tr').length === "+str(r['counts']['excluded']))
    with page.expect_download() as download:page.get_by_role('button',name='Export this evidence').click()
    download.value.save_as(str(RUN/'excluded.csv'))
    exported=list(csv.DictReader(io.StringIO((RUN/'excluded.csv').read_text())))
    assert len(exported)==r['counts']['excluded'] and all(x['branch']=='CLT' for x in exported)
    evidence['checks'].append('Filtered evidence CSV count and branch reconcile')
    page.locator('#recoveryFilter').select_option('review')
    page.locator('[data-recovery-id=Q0000]').wait_for()
    page.locator('[data-recovery-id=Q0000]').focus();page.keyboard.press('Enter')
    page.get_by_role('heading',name='Mutually exclusive choices').wait_for()
    evidence['checks'].append('Keyboard review opens source quote and exact options')
    page.get_by_role('button',name='Map a CSV',exact=True).click()
    page.locator('#mapEntity').select_option('customers')
    page.get_by_role('button',name='Read columns',exact=True).click()
    for i,value in enumerate(['external_id','updated_at','name','email','zone','consent']):page.locator('#map-'+str(i)).select_option(value)
    page.get_by_role('button',name='Validate mapped rows').click()
    page.get_by_role('heading',name='Preview ready · 1 records').wait_for()
    assert page.locator('#mapCommit').is_disabled()
    page.locator('#mapApprove').check();page.locator('#mapCommit').click()
    page.get_by_text('Committed locally: 1 records.',exact=False).wait_for()
    with connect() as c:
        assert c.execute("SELECT count(*) FROM customers WHERE email='mapping@example.test'").fetchone()[0]==1
    page.get_by_role('button',name='Validate mapped rows').click()
    page.get_by_text('Row 1: unchanged',exact=False).wait_for()
    page.locator('#mapApprove').check();page.locator('#mapCommit').click()
    page.get_by_text('Committed locally: 1 records.',exact=False).wait_for()
    with connect() as c:assert c.execute("SELECT count(*) FROM customers WHERE email='mapping@example.test'").fetchone()[0]==1
    evidence['checks'].append('Mapped CSV preview approval commit and replay without duplicate')
    page.locator('#mapCSV').fill('external_id,updated_at,opportunity,amount\nbad1,2027-01-04,Q0000,no\nbad2,2027-01-04,Q0000,12.50\n')
    page.locator('#mapEntity').select_option('options')
    page.get_by_role('button',name='Read columns',exact=True).click()
    page.get_by_role('button',name='Validate mapped rows').click()
    page.get_by_role('heading',name='Resolve these rows before importing').wait_for()
    assert page.locator('#mapResult li').count()==2 and page.locator('#mapCommit').is_disabled()
    page.screenshot(path=str(RUN/'mapping-errors-1366.png'))
    # File-picker path uses a fictional fixture and exact names.
    page.locator('#mapEntity').select_option('customers')
    page.locator('#mapFile').set_input_files({'name':'fictional.csv','mimeType':'text/csv',
        'buffer':b'external_id,updated_at,name,email\nfile-house,2027-01-04,File Demo,file@example.test\n'})
    page.wait_for_function("document.querySelector('#mapCSV').value.includes('file-house')")
    page.get_by_role('button',name='Read columns',exact=True).click()
    page.get_by_role('button',name='Validate mapped rows').click()
    page.get_by_role('heading',name='Preview ready · 1 records').wait_for()
    page.locator('#mapSource').fill('changed-source')
    assert page.locator('#mapCommit').is_disabled() and not page.locator('#mapApprove').is_checked()
    evidence['checks'].append('Malformed rows all shown; file upload works; edits invalidate approval')
    page.get_by_role('button',name='Read columns',exact=True).click()
    def stale_preview(route):
        response=route.fetch()
        page.locator('#mapSource').fill('edited-during-preview')
        route.fulfill(response=response)
    page.route('**/api/crm/preview',stale_preview,times=1)
    with page.expect_response('**/api/crm/preview'):
        page.get_by_role('button',name='Validate mapped rows').click()
    page.wait_for_function('window.mapToken === null')
    assert page.locator('#mapApprove').is_disabled() and page.locator('#mapCommit').is_disabled()
    evidence['checks'].append('In-flight preview discarded after input edit; cannot approve stale batch')
    page.locator('#closeModal').click()
    page.locator('#role').select_option('technician')
    page.get_by_role('heading',name='Job board',exact=True).wait_for()
    assert page.request.get(url+'/api/dashboard').status==403
    evidence['checks'].append('Technician can view jobs while financial API remains forbidden')
    page.locator('#role').select_option('owner');page.get_by_role('heading',name='Operations overview').wait_for()
    page.locator('#branch').select_option('RDU');page.get_by_role('heading',name='Operations overview').wait_for()
    page.locator('[data-page=recovery]').click();page.get_by_role('heading',name='Recovery workbench',exact=True).wait_for()
    page.get_by_text('No decisions in this state.',exact=False).wait_for()
    evidence['checks'].append('Other branch empty state')
    page.locator('#branch').select_option('CLT');page.get_by_role('heading',name='Operations overview').wait_for()
    page.locator('[data-page=recovery]').click();page.get_by_role('heading',name='Recovery workbench',exact=True).wait_for()
    page.locator('#recoveryFilter').select_option('all')
    for width,height in ((1920,1080),(390,844)):
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        page.screenshot(path=str(RUN/f'workbench-{width}.png'),full_page=True)
    assert not evidence['errors'],evidence['errors']
    assert not evidence['external_requests'],evidence['external_requests']
    browser.close()
server.shutdown()
evidence['elapsed_seconds']=round(time.perf_counter()-started,3)
evidence['app_cpu_seconds']=round(sum(process.cpu_times()[:2])-cpu_before,3)
evidence['app_rss_bytes']=process.memory_info().rss
(RUN/'evidence.json').write_text(json.dumps(evidence,indent=2))
print(json.dumps(evidence,indent=2));print('Evidence:',RUN)
