import sys, threading, os
from pathlib import Path
import tempfile
os.environ["HVAC_DB"]=str(Path(tempfile.mkdtemp(prefix="smoke-acceptance-",dir=Path(__file__).resolve().parents[1]/"data"))/"smoke.db")
os.environ["HVAC_TEST"]="1"
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from app.main import app
from app import main, agents
main.model_status=lambda:{'mode':'fallback','model':None}
def unavailable(prompt, source_ids):raise OSError('Deterministic browser fallback test')
agents._generate=unavailable
from werkzeug.serving import make_server
server=make_server('127.0.0.1',0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
from playwright.sync_api import sync_playwright
import time
from pathlib import Path
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-gpu','--no-sandbox'])
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.set_default_timeout(30000)
    errors=[]; external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        if not r.request.url.startswith(url):external.append(r.request.url);r.abort()
        else:r.continue_()
    page.route('**/*',route)
    t=time.perf_counter();page.goto(url+'/',wait_until='networkidle');page.get_by_role('button',name='Start session',exact=True).click();page.get_by_role('heading',name='Operations overview').wait_for()
    print('dashboard seconds',round(time.perf_counter()-t,2))
    page.screenshot(path='data/browser-dashboard.png',full_page=True)
    page.get_by_role('button',name='Estimate recovery').click()
    page.get_by_role('button',name='Flagship opportunity').click()
    page.get_by_text('Does labor warranty differ between the three options?').wait_for()
    page.get_by_role('button',name='Run agent review').click()
    page.get_by_text('Advisor verify unknown terms').wait_for()
    page.screenshot(path='data/browser-estimate.png',full_page=True)
    page.get_by_text('Conversations',exact=True).click()
    page.get_by_role('button',name='Lead inbox').click()
    page.get_by_role('button',name='New enquiry').click()
    page.locator('#fName').fill('Browser QA fictional')
    page.locator('#fEmail').fill('browserqa@example.test')
    page.locator('#fMessage').fill('Need tune-up this week')
    page.locator('#fConsent').check()
    page.get_by_role('button',name='Capture and qualify').click()
    page.get_by_role('heading',name='Intake result').wait_for()
    page.get_by_role('button',name='Open lead').click()
    page.get_by_text('Browser QA fictional',exact=True).first.wait_for()
    page.reload();page.get_by_role('heading',name='Operations overview').wait_for()
    for name in ['AI command center','Customer 360','Communications','Voice console','Scheduler & dispatch','Job board','Invoices & payments','Memberships','Reviews & feedback','Equipment & warranty','Reports & pilot','Settings','Live demo']:
        page.locator('#nav details').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
        page.locator('#nav button').filter(has_text=name).first.click()
        page.locator('#content h1').wait_for()
    print('browser console errors:',errors,'external requests:',external)
    assert not errors and not external
    browser.close()


