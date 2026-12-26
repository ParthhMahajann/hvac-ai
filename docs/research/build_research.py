"""Reproduce the dated public-source catalog; no network or customer data."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE = '2026-12-22'
U = 'UNKNOWN'
sources = []
companies = []

def source(key, url, evidence, status='VERIFIED', limits='Vendor disclosure; functionality and outcomes not independently exercised'):
    sources.append(dict(id=key,url=url,accessed=DATE,evidence=evidence,confidence=status,uncertainty=limits))
    return key

def company(name,category,url,offer,price=U,deep=False,workflow='',limits='',tech=U,channels=U,crm=U):
    key='C'+str(len(companies)+1).zfill(2)
    source(key,url,offer)
    companies.append(dict(id=key,company=name,category=category,depth='deep' if deep else 'discovery',
        target='US residential HVAC / home services' if category not in ('infrastructure','substitute') else 'Cross-industry',
        size='UNKNOWN; inferred relevance to 5–20 technician buyer',buyer='Owner / operations manager (INFERRED)',
        offer=offer,price_usd=price,channels=channels,crm_compatibility=crm,workflow=workflow,
        onboarding=U,implementation_time=U,setup_fee=U,contract_cancellation=U,guarantee=U,
        operational_limits=limits or U,frontend=U,backend=U,model_providers=tech,storage=U,observability=U,
        security=U,sentiment='No representative independent sample',source_id=key,source_url=url,
        observed=DATE,confidence='VERIFIED',uncertainty='Verified public offer/disclosure only; no trial or integration test'))

company('Jobber','FSM','https://www.getjobber.com/pricing/','Connect includes quote/invoice follow-ups; Grow adds custom workflows.',
 'Connect solo: 99/month annual prepay after promo; 139 monthly shown; team pricing must be selected',True,
 'Quote -> automated follow-up -> client approval -> scheduled work -> invoice',
 'Existing subscriber may need configuration rather than another vendor.',channels='email/SMS',crm='Native Jobber')
company('Housecall Pro','FSM','https://www.housecallpro.com/features/pipeline/','Pipeline combines intake, opportunity stages and follow-up automation.',
 'Base Basic 59/month annual or 79 monthly; Pipeline incremental price UNKNOWN',True,
 'Intake -> estimate board -> follow-up -> job; customer and staff use native records',
 'Base subscription is not a quote for Pipeline or CSR AI.',channels='email/SMS',crm='Native Housecall Pro')
company('ServiceTitan','FSM','https://help.servicetitan.com/commercial/docs/use-the-follow-up-screen-1','Permission-controlled unsold/sold estimate queue with filters and manual follow-up logging.',U,True,
 'Unsold estimate -> CSR follow-up -> log next action or sell/dismiss -> job',
 'Commercial help page; residential account entitlements require verification.',crm='Native ServiceTitan')
company('Hatch','recovery and communications','https://www.usehatchapp.com/','Voice, messaging, estimate follow-up, rehash and human handoff with reporting.',U,True,
 'Source lead/estimate -> configured channel journey -> conversation -> human handoff/booking -> reporting',
 'Revenue case studies are vendor claims, not causal evidence.',tech='Homepage explicitly names OpenAI GPT-Live-1 for Voice AI; disclosure only',channels='voice/SMS/email',crm='ServiceTitan logo observed; exact objects/permissions UNKNOWN')
company('Chiirp','recovery and communications','https://chiirp.com/estimate-conversion','Promotes estimate follow-up through text, email and voicemail.',U,True,
 'Estimate event -> multi-touch follow-up -> response -> scheduling/handoff',
 'Page extraction varied between older generic page and specific estimate copy; exact stop rules untested.',channels='SMS/email/voicemail',crm='Homepage names ServiceTitan, Housecall Pro, Jobber, FieldEdge; not tested')
company('Avoca','AI front office','https://www.avoca.ai/','AI CSR, human-in-loop, speed-to-lead, outbound and coaching; dispatch-capacity booking claim.',U,True,
 'Call/lead -> CSR -> configured capacity -> appointment/human transfer',
 'Changelog link opened but article body absent; capacity details UNKNOWN.',channels='voice/web chat',crm=U)
company('Sameday','AI front office','https://sameday.ai/pricing','Launch starts with 500 minutes; Scale includes pro scheduling; enterprise includes API access.',
 'Launch from 449/month; Scale from 789/month with 1000 minutes; overage rate UNKNOWN',True,
 'Inbound call -> qualification -> scheduling -> CRM record',
 'HVAC landing page and pricing differ on where pro scheduling starts; confirm in quote.',channels='voice/text',crm='ServiceTitan named on Scale pricing')
company('Lace','AI front office','https://www.lace.ai/','AI CSR plus call-center revenue insights and coaching.',U,True,
 'Call -> AI CSR -> booking or staff -> call analysis',
 'Customer booking percentages are vendor-selected testimonials; API and retry semantics UNKNOWN.',channels='voice')
company('Workiz','FSM','https://www.workiz.com/','Integrated calls, scheduling, invoicing and payments for home services.',U,True,
 'Call -> job board -> field work -> invoice -> payment',
 'Broader replacement system creates switching friction; exact AI plan pricing not established.',channels='voice',crm='Native Workiz')
company('Broccoli','AI front office','https://www.broccoli.com/industries/hvac','Residential HVAC intake, estimate/member follow-up and booking; claims two-day onboarding.',U,True,
 'Symptoms/timing/property -> urgency -> booking or next step',
 'Onboarding claim is not our implementation commitment; safe escalation details UNKNOWN.',channels='voice/chat',crm='CRM integration claimed; account compatibility untested')
company('ScheduleBot','booking','https://www.getschedulebot.com/','Online scheduling, CSR, web chat, outbound and speed-to-lead connected to CRM.',U,True,
 'Call/click/message -> configured booking rules -> CRM appointment',
 'Homepage explicitly labels illustrative UI; not a tested booking environment.',channels='voice/chat/text',crm='ServiceTitan illustrated; exact integration access UNKNOWN')
company('Scorpion','managed marketing','https://www.scorpion.co/hvac/','HVAC marketing across search, advertising, intake and booked-job reporting.',U,True,
 'Marketing campaign -> inbound lead -> intake -> booked job -> attributed reporting',
 'Attribution and customer testimonials do not prove incremental contribution.',crm=U)
company('Tradesly','managed AI and humans','https://www.tradesly.ai/solutions/estimate-follow-up','Estimate conversations use calls/texts with configurable human help.',
 '49/month + 1.50/AI conversation; human plan 199/month + 10/human call instead of 1.50',True,
 'Open estimate -> configured follow-up -> objection -> human assistance/booking',
 'Human support depends on plan; third-party CRM write compatibility untested.',channels='voice/SMS/email')
company('RecaptureHVAC','managed recovery','https://recapturehvac.com/','CRM audit, dormant-list segmentation, outreach and booked jobs; custom campaign fee.',U,True,
 'CRM access -> map dormant records -> segment -> outreach -> staff approval/booking',
 'Headline recovery ranges coexist with footer projection disclaimer; guarantee terms need contract review.',crm='ServiceTitan, Housecall Pro, FieldEdge named')
company('InServiSync','managed recovery','https://inservisync.com/product/','Controlled inquiry/estimate recovery, human exception inbox and weekly outcome matching.',
 '500 setup + 350 founding pilot; 599/month Recover; usage/integration fees additional',True,
 'Eligible inquiry/estimate -> policy sequence -> exception handoff -> completed/revenue match',
 'Offer closely overlaps ours; public promises do not establish customers or operating maturity.',channels='messaging; exact channel scope must be agreed')

for args in [
 ('FieldEdge','FSM','https://fieldedge.com/','Multi-truck HVAC/plumbing/electrical dispatch, proposals and QuickBooks workflows.'),
 ('Service Fusion','FSM','https://www.servicefusion.com/','Scheduling, estimates, payments, service agreements and phone products.'),
 ('Goodcall','AI receptionist','https://www.goodcall.com/pricing','Starter 79/month for 100 unique customers, then 0.79 each; not minute pricing.'),
 ('Smith.ai','substitute','https://smith.ai/pricing/receptionists','AI-first, hybrid and human-first answering services.'),
 ('Rosie','AI receptionist','https://heyrosie.com/industries/hvac','HVAC answering service configured from business information.'),
 ('ServiceAgent','AI receptionist','https://serviceagent.ai/industries/hvac/ai-receptionist','HVAC answering, booking and CRM updates claimed; setup-time assertions unverified.'),
 ('Invertops','managed recovery','https://www.invertops.com/hvac','Public search extract promotes estimate, missed-call and capacity recovery; direct page inaccessible.'),
 ('ProfitGuard.ai','recovery','https://profitguard.ai/','Search extract promotes ServiceTitan unsold-estimate recovery; page body unreadable.'),
 ('SiftSolve','recovery','https://www.siftsolve.com/industries/hvac','Search extract promotes explainable recovery scoring; page body unreadable.'),
 ('Escloser','recovery','https://escloser.com/guides/hatch-alternatives-for-contractor-estimate-follow-up','Vendor comparison discusses managed calling and estimate objections; claims require demo.'),
 ('LeadsNearby','managed marketing','https://www.leadsnearby.com/','Home-service websites, marketing and dispatch integrations; one-truck to fleet positioning.'),
 ('CAMP Digital','managed marketing','https://marketplace.servicetitan.com/partner/camp-digital','Marketplace describes capacity-informed HVAC marketing; direct home extraction failed.'),
 ('Hook Agency','managed marketing','https://hookagency.com/blog/chiirp-hatch-automated-follow-up/','Publishes contractor follow-up comparisons; 2024 comparative assertions are dated and promotional.'),
 ('Relentless Digital','managed marketing','https://www.relentless-digital.com/faq/email-sms-campaign-faqs','Managed email/SMS systems using existing FSM and follow-up vendors.'),
 ('HVAC Scalers','managed marketing','https://www.hvacscalers.com/','SEO, ads, websites and CRM follow-up; not the similarly named Service Scalers.'),
 ('Upfirst','AI receptionist','https://upfirst.ai/blog/ai-tools-for-hvac','Inbound answering vendor publishes HVAC comparison; competitor price claims not adopted.'),
 ('Retell','infrastructure','https://www.retellai.com/pricing','Configurable voice platform; model, voice, telephony and feature charges vary.'),
 ('Vapi','infrastructure','https://vapi.ai/pricing','Voice orchestration with selectable transcriber, model and voice costs; not an HVAC service.'),
 ('Twilio','infrastructure','https://www.twilio.com/en-us/sms/pricing/us','US long-code SMS base 0.0083 per segment each direction; additional fees apply.'),
 ('HighLevel','infrastructure','https://www.gohighlevel.com/pricing','Starter 97/month; agency accounts and workflow builder; AI/telecom add-ons.'),
 ('n8n','infrastructure','https://github.com/n8n-io/n8n/blob/master/LICENSE.md','Sustainable Use License permits internal business/noncommercial uses with restrictions; enterprise files have separate licensing. No code reused.'),
 ('Make','infrastructure','https://www.make.com/pricing','Automation platform with app integrations and usage-priced plans.'),
 ('Zapier','infrastructure','https://zapier.com/pricing','App automation and developer ecosystem; usage and support limits differ by plan.'),
]:company(*args)

for c in companies:
    if c['company'] in ('Invertops','ProfitGuard.ai','SiftSolve'):
        c['confidence']='OBSERVED';c['uncertainty']='Search-index extract only; full page unavailable'
        sources[int(c['id'][1:])-1]['confidence']='OBSERVED'

source('S01','https://developer.getjobber.com/docs/','GraphQL API; OAuth scoped access; published marketplace review; private integrations above five paying accounts require review.')
source('S02','https://developer.servicetitan.io/docs/faqs/app-keys-and-client-keys','Tenant credentials plus app key; default 600 calls/10 seconds/app/tenant; report limit differs; respect Retry-After.')
source('S03','https://www.housecallpro.com/pricing/','Basic 59 annual/79 monthly; 14-day trial; base subscription is distinct from add-ons.')
source('S04','https://www.tradesly.ai/pricing','AI 49 plus 1.50/conversation; human plan 199 plus 10/human call; month to month; 20 free test calls.')
source('S05','https://inservisync.com/pricing/','Founding pilot 500 setup + 350 pilot; Recover 599/month; usage and integration fees confirmed separately.')
source('S06','https://community.getjobber.com/discussions/finances-forum/you-don%E2%80%99t-have-a-lead-problem-you-have-a-follow-up-system-problem/9934','One community user reports Chiirp setup difficulty and switching; not representative pricing or sentiment.','OBSERVED','Single anecdote, self-selection and possible promotion')
source('S07','https://homepros.news/an-inside-look-at-genz-ryans-tech-stack/','Contractor interview describes Hatch nurture and Buck.ai dispatch usage.','OBSERVED','2024 interview; not current product parity or representative evidence')
source('S08','https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf','FCC ruling includes AI-generated voices under artificial/prerecorded voice restrictions; exceptions and current application need counsel.','VERIFIED','Authoritative 2024 ruling; not a complete current legal opinion')
source('S09','https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business','Commercial email obligations include honest sender/subject, postal address and opt-out; transactional classification is narrow.','VERIFIED','Counsel must classify actual campaigns')
source('S10','https://www.twilio.com/docs/messaging/compliance/a2p-10dlc/collect-business-info','Campaign registration needs business information and a documented opt-in flow naming brand and message types.','VERIFIED','Registration is not legal permission or a delivery guarantee')
source('S11','https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_15A/GS_15A-287.html','Recording-consent source identified but retrieval did not establish the current text.','UNKNOWN','No legal conclusion verified; interstate calls and other states require qualified review')
source('S12','https://oag.ca.gov/privacy/ccpa','California consumer privacy rights include access, deletion and sale/sharing opt-out where applicable.','VERIFIED','Applicability and processor duties require counsel')
source('S13','https://www.avoca.ai/changelog/custom-capacity-booking-windows','Capacity booking headline visible; article body absent.','OBSERVED','No retry, locking or capacity algorithm evidence')
source('S14','https://app.chiirp.com/welcome/join/GWDmPXg1tWcsthkjpd37','Public indexed Partner Searchlight Bundle shows 1000 setup and 850/month.','OBSERVED','Specific partner bundle, not general list price; no form submitted')
source('S15','https://www.usehatchapp.com/solutions/estimate-follow-up','Estimate-follow-up solution page publicly linked from homepage.','VERIFIED','No authenticated workflow exercised')

def write_csv(name, rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
write_csv('competitors.csv',companies)
write_csv('source-register.csv',sources)
write_csv('feature-pricing-matrix.csv',[dict(company=c['company'],offer=c['offer'],price=c['price_usd'],
    CRM=c['crm_compatibility'],channels=c['channels'],outcome='Public offer only; paid incrementality UNKNOWN',
    human_control='UNKNOWN unless stated in offer',source=c['source_url'],confidence=c['confidence']) for c in companies])

deep=['# Direct competitor investigations — 2026-12-22\n',
 'Fifteen selected by overlap with estimate recovery, current CRM workflows, phone intake or managed fulfillment. '
 'VERIFIED means the vendor publicly discloses it, not that we tested it. Buyer/size fit and weaknesses are analyst judgments. '
 'Across all entries: exact internal architecture, prompts, databases, retries, SLAs, cancellation and legal guarantees are UNKNOWN unless stated. '
 'We submitted no demo forms, placed no calls and used no logged-in account. Prices exclude unverified usage/taxes.\n']
for c in companies[:15]:
    deep.append(f"## {c['company']}\n\n[{c['source_id']}: primary evidence]({c['source_url']}). {c['offer']}\n\n"
      f"Public workflow: {c['workflow']}. Pricing: {c['price_usd']}.\n\n"
      f"Buyer test / limits: {c['operational_limits']} Integration evidence: {c['crm_compatibility']}. "
      f"Technology: {c['model_providers']}. Entry funnel observed: product explanation and demo/trial/audit CTA; "
      'paid acquisition spend and conversion are UNKNOWN. Reliability and switching cost need customer interviews; no representative sentiment score assigned.\n')
deep.append('## Commercial contradictions and interview follow-ups\n\n'
 'Chiirp has a partner-bundle price (S14) and an older community price (S06); neither establishes a general current quote. '
 'Sameday HVAC copy and pricing differ on scheduling tier. RecaptureHVAC pairs a $20K recovery/extra-service guarantee with a projection disclaimer; request complete terms. '
 'Tradesly human-call billing must not be added twice to the AI conversation charge. '
 'Hatch model naming is a vendor disclosure, not proof of implementation. No inference about other vendors sharing it is justified. '
 'Ask every finalist to show sale-after-import suppression, simultaneous booking, permission revocation, refund reconciliation, and account access in a permitted sandbox before purchase.\n')
(ROOT/'direct-competitor-deep-dives.md').write_text('\n'.join(deep),encoding='utf-8')
write_csv('technical-evidence-matrix.csv',[dict(company=c['company'],public_frontend=c['frontend'],backend='UNKNOWN',
    interface=c['crm_compatibility'],model=c['model_providers'],database='UNKNOWN',retries='UNKNOWN',
    human_journey=c['workflow'],proof=c['source_url'],confidence=c['confidence'],
    inference='A CRM write needs an authorized integration boundary; implementation unknown') for c in companies[:15]])
print(f'{len(companies)} companies; {len(sources)} source records; 15 deep investigations')
