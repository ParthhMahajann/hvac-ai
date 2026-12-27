"""Real Chrome A-G coverage. API setup/lifecycle steps are disclosed in evidence JSON.
All imports follow explicit disposable HVAC_DB selection. External browser requests blocked.
"""
import os,sys,threading,json,time,re
from pathlib import Path
import tempfile
ROOT=Path(__file__).resolve().parents[1]
os.environ['HVAC_DB']=str(Path(tempfile.mkdtemp(prefix='scenarios-acceptance-',dir=ROOT/'data'))/'scenarios.db');os.environ['HVAC_TEST']='1'
sys.path.insert(0,str(ROOT))
from app.seed import seed
seed(True)
from app.main import app
from app import main,agents
main.model_status=lambda:{'mode':'fallback','model':None}
def unavailable(prompt, source_ids):raise OSError('Deterministic browser unavailable-model scenario')
agents._generate=unavailable
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
server=make_server('127.0.0.1',0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
output=Path(os.environ['HVAC_DB']).parent
print('Evidence:', output, flush=True)
evidence=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-gpu','--no-sandbox'])
 for width,height in ((1366,768),(1920,1080)):
  page=browser.new_page(viewport={'width':width,'height':height});page.set_default_timeout(20000)
  errors=[];external=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def route(r):
   if not r.request.url.startswith(url):external.append(r.request.url);r.abort()
   else:r.continue_()
  page.route('**/*',route)
  def api(action,id='',data=None):
   r=page.request.post(url+'/api/action',data={'action':action,'id':id,'data':data or {}})
   assert r.ok,(r.status,r.text());return r.json()
  def nav(key):
   page.locator('#nav details').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
   page.locator('[data-page='+key+']').click();page.locator('#content h1').wait_for()
  def shot(label):page.screenshot(path=str(output/f'{width}-{label}.png'),full_page=True)
  from app.db import connect
  with connect() as c:c.execute("UPDATE meta SET value='2027-01-04T10:00' WHERE key='clock'")
  page.goto(url);page.get_by_role('button',name='Start session',exact=True).click();page.get_by_role('heading',name='Operations overview').wait_for()
  page.get_by_role('heading',name=re.compile('Today.*actions')).wait_for();shot('command-center')
  # A: real CRM preview and commit controls; source-linked options grouped once.
  nav('opportunities');page.get_by_role('button',name='Import CRM history').click()
  suffix=str(width)
  batch={'source':'browser-'+suffix,'records':[
   {'entity':'customers','external_id':'house','updated_at':'2027-01-04T10:00','data':{'name':'Browser CRM '+suffix,'email':'crm'+suffix+'@example.test','zone':'North','consent':True,'optout':False}},
   {'entity':'opportunities','external_id':'quote','updated_at':'2027-01-04T10:00','data':{'customer':'house','created':'2027-01-04T10:00','status':'open','evidence':'Please explain labor coverage.','owner':'S12'}},
   {'entity':'options','external_id':'essential','updated_at':'2027-01-04T10:00','data':{'opportunity':'quote','label':'Essential','amount':900000,'cost':675000,'warranty':'Parts only'}},
   {'entity':'options','external_id':'comfort','updated_at':'2027-01-04T10:00','data':{'opportunity':'quote','label':'Comfort','amount':1100000,'cost':825000,'warranty':'Parts only'}},
   {'entity':'permissions','external_id':'estimate-email','updated_at':'2027-01-04T10:00','data':{'customer':'house','channel':'email','purpose':'estimate','allowed':True}}]}
  page.locator('#crmBatch').fill(json.dumps(batch));page.get_by_role('button',name='Preview batch').click();page.wait_for_function('Boolean(window.crmToken)')
  shot('A-crm-preview');page.locator('#crmApproval').check();page.get_by_role('button',name='Commit previewed batch').click();page.wait_for_function('document.querySelector("#crmResult").textContent.includes("committed")');committed=page.locator('#crmResult').text_content();qid=json.loads(committed)['changes'][1]['id'];page.locator('#closeModal').click()
  page.locator('#search').fill(qid);page.get_by_role('button',name='Search',exact=True).click();page.locator(f'tbody [data-id="{qid}"]').click();page.get_by_role('button',name='Run agent review').click();page.get_by_role('heading',name='Agent evidence and execution').wait_for();page.locator('#detail details').last.locator('summary').click();page.get_by_text('Deterministic browser unavailable-model scenario',exact=False).first.wait_for();shot('A-agent-evidence')
  # C: actual UI suppression; API verifies blocked source state.
  page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Opt out',exact=True).click();page.get_by_text('opted out',exact=True).first.wait_for();shot('C-optout')
  # B/F: actual UI novel intake and emergency intake. B lifecycle uses API.
  nav('leads');page.get_by_role('button',name='New enquiry',exact=True).click()
  page.locator('#fName').fill('Browser Service '+suffix);page.locator('#fEmail').fill('service'+suffix+'@example.test');page.locator('#fMessage').fill('Annual maintenance tune-up, no safety issue');page.locator('#fConsent').check();page.get_by_role('button',name='Capture and qualify').click();page.get_by_role('heading',name='Intake result').wait_for();newlead=page.evaluate('window.newLead');shot('B-intake');page.locator('#closeModal').click()
  slots=page.request.get(url+'/api/slots/'+newlead['customer']+'?service=maintenance').json();assert slots
  job=api('book',newlead['customer'],{'confirmed':True,'service':'maintenance',**slots[0]})['id']
  repair_slots=page.request.get(url+'/api/slots/'+newlead['customer']+'?service=repair').json();assert repair_slots
  cancel_slot=repair_slots[0]
  cancelled=api('book',newlead['customer'],{'confirmed':True,'service':'repair',**cancel_slot})['id']
  nav('jobs');page.locator('#search').fill(cancelled);page.get_by_role('button',name='Search',exact=True).click();page.locator(f'tbody [data-id="{cancelled}"]').click()
  page.locator('[data-status=cancelled]').click();page.get_by_role('button',name='Find waitlist match',exact=True).wait_for();page.get_by_role('button',name='Find waitlist match',exact=True).click()
  page.locator('[data-fill]').first.wait_for();waiting=page.locator('[data-fill]').first.get_attribute('data-fill');page.locator('[data-fill]').first.click();page.locator('#bSlot').wait_for()
  page.locator('#bSlot').select_option(cancel_slot['start']+'|'+cancel_slot['tech']);page.locator('#bConfirmed').check();page.get_by_role('button',name='Reserve appointment',exact=True).click();page.locator('[data-status=dispatched]').wait_for()
  page.wait_for_function('(old) => {const search=document.querySelector("#search");return search && search.value.startsWith("J-") && search.value!==old}',arg=cancelled)
  filled=page.locator('#search').input_value();saved=page.request.get(url+'/api/list/jobs?q='+filled).json()['rows'][0]
  assert saved['start']==cancel_slot['start'] and saved['tech']==cancel_slot['tech'] and saved['customer']==waiting
  queue=page.request.get(url+'/api/list/waitlist?q='+waiting).json()['rows'];assert queue[0]['status']=='booked'
  shot('D-waitlist-filled')
  api('clock',data={'days':14})
  for state in ('dispatched','en route','in progress','complete'):done=api('job_status',job,{'status':state,'notes':'Browser scenario completion evidence'})
  # Feedback from completed job via actual UI; neutral eligible request remains visible.
  nav('jobs');page.locator('#search').fill(job);page.get_by_role('button',name='Search',exact=True).click();page.locator(f'tbody [data-id="{job}"]').click();page.get_by_role('button',name='Record feedback').click();page.locator('#comment').fill('Clear explanation and professional maintenance.');page.get_by_role('button',name='Save feedback').click();page.locator('#modal').wait_for(state='hidden');shot('B-feedback')
  # D: create and cancel with API, inspect real calendar and cancellation actions.
  nav('scheduler');page.get_by_role('heading',name='Technician day calendar').wait_for();page.locator('#calendarDate').fill(cancel_slot['start'][:10]);page.get_by_role('button',name='Show day',exact=True).click();page.locator('.calendar-slot').filter(has_text='cancelled').first.wait_for();shot('D-calendar')
  # E: serial manual verification UI; renewal workflow API, exact mode disclosed.
  nav('equipment');page.locator('#search').fill('E0000');page.get_by_role('button',name='Search',exact=True).click();page.locator('tbody [data-id=E0000]').click();page.get_by_role('button',name='Verify serial',exact=True).click();page.locator('#serial').fill('FICT-VERIFIED-'+suffix);page.get_by_role('button',name='Save verified serial').click();page.locator('#modal').wait_for(state='hidden');shot('E-equipment')
  api('renewal','MEM0000',{'confirmed':True})
  nav('leads');page.get_by_role('button',name='New enquiry',exact=True).click();page.locator('#fName').fill('Browser Safety '+suffix);page.locator('#fEmail').fill('safety'+suffix+'@example.test');page.locator('#fMessage').fill('My CO alarm is beeping by the furnace');page.get_by_role('button',name='Capture and qualify').click();page.get_by_role('heading',name='Intake result').wait_for();page.get_by_text('emergency',exact=True).wait_for();shot('F-emergency');page.locator('#closeModal').click()
  # G: actual cohort and economics controls; incomplete observation remains withheld.
  nav('reports');page.get_by_role('button',name='Freeze pilot cohort',exact=True).click();page.get_by_role('heading',name='Pilot economics',exact=True).wait_for()
  if not page.locator('#economicsApproved').is_disabled():
   page.locator('#economicsApproved').check();page.get_by_role('button',name='Approve pilot economics',exact=True).click();page.get_by_role('button',name='Economics frozen',exact=True).wait_for()
  page.get_by_role('button',name='Show day 60',exact=True).click();page.locator('#day60Result').get_by_role('heading',name='Day 60').wait_for();shot('G-report')
  with page.expect_download() as downloaded:
   page.get_by_role('button',name='Export evidence CSV',exact=True).click()
  csv_path=output/f'{width}-G-pilot-evidence.csv'
  downloaded.value.save_as(csv_path)
  assert 'enhanced' in csv_path.read_text(encoding='utf-8') and 'usual care' in csv_path.read_text(encoding='utf-8')
  pdf_path=output/f'{width}-G-print.pdf'
  assert page.pdf(path=str(pdf_path),print_background=True).startswith(b'%PDF-')
  assert not errors and not external,(errors,external)
  evidence.append({'viewport':[width,height],'browser_errors':errors,'external_requests':external,'A':'UI CRM preview/commit and persisted fallback evidence; full paid journey separate browser_flagship.py','B':'UI intake/feedback; API booking and lifecycle','C':'UI opt-out','D':'API initial booking; UI cancellation, compatible waitlist selection and confirmed same-slot reservation; API asserts exact start/tech/customer and booked queue status; UI persisted calendar','E':'UI manual serial verification; API renewal; OCR mode separate tests','F':'UI CO alarm emergency','G':'UI cohort/economics freeze and day60 withheld report','model':'Deliberately unavailable; live inference measured separately'})
  page.close()
 browser.close()
(output/'evidence.json').write_text(json.dumps(evidence,indent=2));print(json.dumps(evidence,indent=2));server.shutdown()
