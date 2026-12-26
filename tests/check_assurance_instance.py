"""Verify only the recorded isolated review instance; no reset or application import."""
import json
import os
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
instance=json.loads((ROOT/'data/revenue-assurance/running-instance.json').read_text(encoding='utf-8-sig'))
os.environ.update(HVAC_DB=instance['database'],HVAC_TEST='1')
run=Path(instance['directory'])
url='http://127.0.0.1:8093'
errors=[];external=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        if r.request.url.startswith(url+'/'):r.continue_()
        else:external.append(r.request.url);r.abort()
    page.route('**/*',route)
    page.goto(url+'/?view=assurance');page.get_by_role('button',name='Start session',exact=True).click()
    page.get_by_role('heading',name='Revenue assurance',exact=True).wait_for()
    page.locator('#raRows tr').first.wait_for()
    health=page.request.get(url+'/api/health').json();assert health['status']=='ok' and health['local_only']
    summary=page.request.get(url+'/api/assurance').json()
    assert summary['metrics']['unbilled_cents']==100000
    assert summary['metrics']['disputed_cents']==100000
    for width,height in [(1366,768),(1920,1080),(390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(run/f'final-dashboard-{width}.png'),full_page=True)
    assert not errors and not external
    browser.close()
evidence={'verified_url':url+'/?view=assurance','database':instance['database'],'health':health,'metrics':summary['metrics'],'case_count':len(summary['cases']),'errors':errors,'external_requests':external}
(run/'launch-check.json').write_text(json.dumps(evidence,indent=2))
print(json.dumps(evidence,indent=2))
