import json, os, sys, threading, tempfile, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
run_dir=Path(tempfile.mkdtemp(prefix='flagship-acceptance-',dir=root/'data'))
os.environ['HVAC_DB']=str(run_dir/'demo.db')
live_model='--live-model' in sys.argv
os.environ.update(HVAC_TEST='1', HVAC_CODEX_DEMO='0',
                  HVAC_AI_PROVIDER='ollama' if live_model else 'fallback')
from app.seed import seed
seed(True)
from app.main import app
from app import main, agents
def unavailable(prompt, source_ids):raise OSError('Deterministic browser fallback test')
crm_mode='--crm' in sys.argv
retry_mode='--retry' in sys.argv
if not live_model:
    main.model_status=lambda:{'mode':'fallback','model':None}
    agents._generate=unavailable
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
server=make_server('127.0.0.1',0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-gpu','--no-sandbox'])
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.set_default_timeout(70000 if live_model else 30000)
    errors=[];external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def local_route(route):
        if route.request.url.startswith(url+'/'):route.continue_()
        else:
            external.append(route.request.url)
            route.abort()
    page.route('**/*',local_route)
    began=time.perf_counter()
    page.goto(url)
    page.get_by_role("button",name="Start session",exact=True).click()
    page.get_by_role('heading',name='Operations overview').wait_for()
    overview_seconds=time.perf_counter()-began
    def metrics():return page.request.get(url+'/api/dashboard').json()['metrics']
    baseline=metrics()['collected']
    page.locator('[data-page=opportunities]').click()
    quote_id='Q0000';option_id='O0000-2'
    if crm_mode:
        timestamp='2027-01-04T10:00'
        def record(entity,external_id,**data):
            return dict(entity=entity,external_id=external_id,updated_at=timestamp,data=data)
        records=[
            record('customers','house',name='Fictional CRM Acceptance',email='acceptance@example.test',zone='North',consent=True,optout=False),
            record('opportunities','quote',customer='house',created=timestamp,status='open',owner='S12',evidence='Our quote mentions parts coverage. If the replacement needs another visit next winter, would labor be included?'),
        ]
        for label,amount in [('Essential',900000),('Comfort',1100000),('Premier',1300000)]:
            records.append(record('options',label,opportunity='quote',label=label,amount=amount,cost=amount*3//4,warranty='Parts coverage recorded. Labor unverified.'))
        records.append(record('permissions','estimate-email',customer='house',channel='email',purpose='estimate',allowed=True))
        open_before=metrics()['pipeline']
        page.get_by_role('button',name='Import CRM history').click()
        page.locator('#crmBatch').fill(json.dumps({'source':'flagship-acceptance','records':records}))
        page.get_by_role('button',name='Preview batch').click()
        page.wait_for_function('Boolean(window.crmToken)')
        page.locator('#crmApproval').check()
        page.get_by_role('button',name='Commit previewed batch').click()
        page.wait_for_function('document.querySelector("#crmResult").textContent.includes("committed")')
        changes=json.loads(page.locator('#crmResult').text_content())['changes']
        quote_id=changes[1]['id'];option_id=changes[3]['id']
        page.locator('#closeModal').click()
        assert metrics()['pipeline']-open_before==900000
    def open_quote():
        if not crm_mode:
            page.get_by_role('button',name='Flagship opportunity').click()
        else:
            page.locator('#search').fill(quote_id)
            page.get_by_role('button',name='Search',exact=True).click()
            page.locator(f'tbody [data-id="{quote_id}"]').click()
    open_quote()
    page.get_by_role('button',name='Run agent review').click()
    page.locator('[data-task]').first.wait_for()
    runs=page.request.get(url+'/api/quote/'+quote_id).json()['agent_runs']
    assert runs[0]['mode']==('local' if live_model else 'fallback'),runs[0]
    print('Persisted recovery model mode',runs[0]['mode'],'milliseconds',runs[0]['duration_ms'])
    page.locator('[data-task]').first.click()
    if retry_mode:
        page.get_by_role('button',name='Advisor capacity',exact=True).click()
        page.locator('#limit-S12').fill('1')
        with page.expect_response(lambda response:response.url.endswith('/api/action') and response.request.post_data_json['action']=='advisor_capacity') as capacity_save:
            page.locator('[data-advisor=S12]').click()
        assert capacity_save.value.ok
        page.locator('#closeModal').click()
        page.get_by_role('button',name='Simulate delivery failure',exact=True).click()
        page.get_by_role('button',name='Apply simulation',exact=True).click()
        page.locator('#modal').wait_for(state='hidden')
    page.on('dialog',lambda d:d.accept('Staff verified parts coverage and requested advisor callback.'))
    page.get_by_role('button',name='Approve / edit').click()
    page.locator('#draft').fill('Advisor verified the labor question and will explain the details on a callback.')
    page.get_by_role('button',name='Approve',exact=True).click()
    if retry_mode:
        page.get_by_text('retry_pending',exact=True).first.wait_for()
        page.get_by_role('button',name='Advance 5 minutes',exact=True).click()
    page.get_by_text('sent',exact=True).first.wait_for()
    if retry_mode:
        summary=page.request.get(url+'/api/advisor-capacity').json()
        assert next(a for a in summary['advisors'] if a['id']=='S12')['used']==1
    page.locator('[data-page=opportunities]').click()
    open_quote()
    page.get_by_role('button',name='Customer reply').click()
    page.get_by_role('button',name='Submit reply').click()
    page.get_by_role('button',name='Run agent review').wait_for()
    page.locator(f'[data-option="{option_id}"]').click()
    page.get_by_text('accepted',exact=True).first.wait_for()
    page.get_by_role('button',name='Book installation').click()
    page.locator('#bSlot').wait_for()
    page.locator('#bConfirmed').check()
    page.get_by_role('button',name='Reserve appointment').click()
    page.locator('[data-status=dispatched]').wait_for()
    job=page.locator('#search').input_value()
    page.request.post(url+'/api/action',data={'action':'clock','data':{'days':14}})
    for state in ['dispatched','en route','in progress','complete']:
        page.locator('[data-status="'+state+'"]').click()
        page.get_by_text(state,exact=True).first.wait_for()
        page.wait_for_timeout(400)
    page.locator('#nav details').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
    page.locator('[data-page=invoices]').click()
    page.locator('#search').fill(job)
    page.get_by_role('button',name='Search',exact=True).click()
    page.locator('tbody tr').filter(has_text=job).wait_for()
    page.locator('tbody tr').filter(has_text=job).click()
    page.get_by_role('button',name='Payment / refund').click()
    page.locator('#amount').fill('1000')
    page.locator('#payApprove').check()
    page.get_by_role('button',name='Record ledger event').click()
    page.locator('tbody tr').filter(has_text=job).get_by_text('partial',exact=True).wait_for()
    page.get_by_role('button',name='Payment / refund').click()
    page.locator('#payApprove').check()
    page.get_by_role('button',name='Record ledger event').click()
    page.locator('tbody tr').filter(has_text=job).get_by_text('paid',exact=True).wait_for()
    assert metrics()['collected']-baseline==1100000
    page.screenshot(path=str(run_dir/'paid.png'),full_page=True)
    page.get_by_role('button',name='Payment / refund').click()
    page.locator('#amount').fill('-500')
    page.locator('#payApprove').check()
    page.get_by_role('button',name='Record ledger event').click()
    page.locator('tbody tr').filter(has_text=job).get_by_text('partial',exact=True).wait_for()
    assert metrics()['collected']-baseline==1050000
    import sqlite3
    with sqlite3.connect(os.environ['HVAC_DB']) as db:
        entries=db.execute('SELECT p.amount FROM payments p JOIN invoices i ON i.id=p.invoice WHERE i.job=? ORDER BY p.rowid',(job,)).fetchall()
    assert [row[0] for row in entries]==[100000,1000000,-50000]
    assert not errors and not external,(errors,external)
    (run_dir/'evidence.json').write_text(json.dumps({'quote':quote_id,'job':job,'crm_import':crm_mode,'model':runs[0]['mode'],'model_ms':runs[0]['duration_ms'],'simulator_retry':retry_mode,'overview_seconds':round(overview_seconds,2),'ledger_cents':[row[0] for row in entries],'browser_errors':errors,'external_requests':external},indent=2))
    print('Full flagship browser workflow passed',job,'errors',errors)
    print('Acceptance evidence',run_dir/'evidence.json')
    browser.close()

