/* Revenue assurance: source-backed review and draft-only decisions. */
let assuranceData=null, assuranceStatus='working', assuranceWorkflow='all', assuranceBucket='all', assuranceSearch='', assuranceCase=null, assuranceRequest=0, assuranceDetailRequest=0;
let assurancePage=0;
const assuranceAmount=v=>v===null?'UNKNOWN':money(v);
async function assuranceView(){
    const revision=viewRevision;
    const request=++assuranceRequest;
    const r=await api('assurance');
    if(page!=='assurance'||revision!==viewRevision||request!==assuranceRequest)return;
    assuranceData=r;const m=r.metrics;
    $('#content').innerHTML=title('Revenue assurance','Review unresolved estimates and billing exceptions against the source.',
      '<button class="primary" data-ra="scan">Run daily review</button><button class="secondary" data-fn="crm_mapping">Map a CSV</button>')+
      '<section class="ra-summary"><div><h2>Potential work</h2><dl><dt>Eligible estimate value</dt><dd>'+money(m.estimate_cents)+'</dd><dt>Supported unbilled exposure</dt><dd>'+money(m.unbilled_cents)+'</dd><dt>Outstanding receivables</dt><dd>'+money(m.receivable_cents)+'</dd></dl><p>Separate categories. Estimate value uses the lowest alternative once.</p></div><div><h2>Requires reconciliation</h2><dl><dt>Disputed balances</dt><dd>'+money(m.disputed_cents)+'</dd><dt>Unknown exposure</dt><dd>'+num(m.unknown_cases)+' cases</dd><dt>Overdue for review</dt><dd>'+num(m.overdue_cases)+' cases</dd></dl><p>Disputes overlap invoice balances and are excluded from receivables above.</p></div><div><h2>Recorded actuals</h2><dl><dt>Collections after refunds</dt><dd>'+money(m.net_collected_cents)+'</dd><dt>Recorded direct costs</dt><dd>'+assuranceAmount(m.direct_cost_cents)+'</dd><dt>Contribution</dt><dd>'+assuranceAmount(m.contribution_cents)+'</dd></dl><p>Fictional ledger totals. No incremental value claim.</p></div></section>'+
      '<section class="panel ra-queue"><h2>Operator exception queue</h2><div class="toolbar"><label>Status <select id="raStatus"><option value="working">Open work</option><option value="all">All statuses</option>'+['NEW','NEEDS_EVIDENCE','READY_FOR_REVIEW','APPROVED_FOR_SIMULATION','WAITING_FOR_REPLY','RESOLVED','SUPPRESSED','DISPUTED','FAILED'].map(x=>'<option>'+x+'</option>').join('')+'</select></label><label>Workflow <select id="raWorkflow"><option value="all">Both workflows</option><option value="estimate">Estimates</option><option value="billing">Billing</option><option value="billing_extra">Authorized charge gaps</option></select></label><label>Category <select id="raBucket"><option value="all">All categories</option>'+['estimate','unbilled','receivable','uncertain','disputed','excluded'].map(x=>'<option>'+x+'</option>').join('')+'</select></label><label>Find source or household <input id="raSearch" type="search" placeholder="Try RA-J-missing or Q0000"></label><button class="secondary" data-ra="export">Export filtered evidence</button></div><p id="raCount" role="status"></p><div class="toolbar"><button id="raPrevious" class="secondary">Previous page</button><button id="raNext" class="secondary">Next page</button></div><div class="tablewrap"><table><thead><tr><th>Source / household</th><th>Category / exposure</th><th>Reason and next action</th><th>Responsibility / status</th><th>Review</th></tr></thead><tbody id="raRows"></tbody></table></div></section><section id="raDetail"></section>'+
      '<details class="panel ra-method"><summary>Operating metrics and measurement definitions</summary>'+kv({resolved_cases:m.resolved_cases,outstanding_cases:m.outstanding_cases,actions_completed:m.actions_completed,mean_review_delay_seconds:m.mean_time_to_review_seconds??'UNKNOWN',recorded_staff_seconds:m.staff_seconds??'UNKNOWN',included_correction_seconds:m.correction_seconds??'UNKNOWN',recorded_sample_cases_per_hour:m.measured_cases_per_hour??'UNKNOWN'})+'<p>'+esc(r.definitions)+'</p><details><summary>Payment and cost source rows</summary><pre>'+esc(JSON.stringify({payments:r.ledger,costs:r.cost_rows},null,2))+'</pre></details><h3>Frozen pilot comparison</h3><p>Day 30: '+esc(r.pilot_day30.status)+'</p><p>Day 60: '+esc(r.pilot_day60.status)+'</p><details><summary>Observed cohort evidence</summary><pre>'+esc(JSON.stringify({day30:r.pilot_day30,day60:r.pilot_day60},null,2))+'</pre></details></details>'+
      '<details class="panel ra-method"><summary>Editable pricing sensitivity</summary><p>Illustrative scenario math. Enter genuinely incremental jobs only when comparison evidence is reliable. This does not change the pilot price or recorded outcomes.</p><div class="formgrid">'+[['lift','Incremental jobs',2],['paid','Paid value per job (cents)',1000000],['cost','Direct cost per job (cents)',750000],['fee','Service fee (cents)',125000],['expenses','Added expenses (cents)',15000]].map(([id,label,value])=>'<label>'+label+'<input id="ra-'+id+'" type="number" step="1" value="'+value+'"></label>').join('')+'</div><label><input id="raReliable" type="checkbox" checked> Reliable comparison assumed for this illustration</label><button class="secondary" data-ra="sensitivity">Calculate scenario</button><p id="raScenario" role="status"></p></details>';
    const health=document.createElement('details');
    health.className='panel ra-method';
    const revisions=r.cases.flatMap(x=>JSON.parse(x.source).source_revisions||[]);
    const latest=revisions.map(x=>x.updated_at).sort().at(-1);
    const failed=r.cases.filter(x=>x.status==='FAILED').length;
    health.innerHTML='<summary>Source and review health</summary>'+kv({branch:r.branch,role:$('#role').value,latest_imported_revision:latest||'UNKNOWN',failed_cases:failed,overdue_cases:m.overdue_cases,model:ds.model?.mode||'UNKNOWN',provider_cost:'UNKNOWN'})+(['owner','manager'].includes($('#role').value)?'<a href="/api/assurance/templates" download>Download fictional onboarding templates</a>':'');
    $('#content').append(health);
    if (officeAccess?.office) {
        if (officeAccess.user.role === 'owner') accessPanel();
        if (officeAccess.user.role === 'advisor') {
            $('[data-ra="scan"]').remove();
            $('[data-fn="crm_mapping"]').remove();
        }
        $('.ra-queue').insertAdjacentHTML('beforebegin',
            '<details class="panel" id="reviewPanel"><summary>Scheduled reviews</summary></details>');
        showSchedule().catch(error => toast(error.message));
    }
    $('#raStatus').value=assuranceStatus;$('#raWorkflow').value=assuranceWorkflow;$('#raBucket').value=assuranceBucket;$('#raSearch').value=assuranceSearch;
    ['raStatus','raWorkflow','raBucket','raSearch'].forEach(id=>$('#'+id).oninput=()=>{assuranceStatus=$('#raStatus').value;assuranceWorkflow=$('#raWorkflow').value;assuranceBucket=$('#raBucket').value;assuranceSearch=$('#raSearch').value;assurancePage=0;assuranceRows();});
    $('#raPrevious').onclick=()=>{assurancePage--;assuranceRows();};
    $('#raNext').onclick=()=>{assurancePage++;assuranceRows();};
    assuranceRows();
}
function assuranceRows(){
    const data=assuranceData.cases.filter(x=>(assuranceStatus==='all'||(assuranceStatus==='working'&&!['RESOLVED','SUPPRESSED'].includes(x.status))||x.status===assuranceStatus)&&(assuranceWorkflow==='all'||x.workflow===assuranceWorkflow)&&(assuranceBucket==='all'||x.bucket===assuranceBucket)&&(!assuranceSearch||JSON.stringify(x).toLowerCase().includes(assuranceSearch.toLowerCase())));
    const pages=Math.max(1,Math.ceil(data.length/100));
    assurancePage=Math.max(0,Math.min(assurancePage,pages-1));
    $('#raPrevious').disabled=assurancePage===0;
    $('#raNext').disabled=assurancePage===pages-1;
    $('#raCount').textContent=data.length+' matching cases. Page '+(assurancePage+1)+' of '+pages+'.';
    $('#raRows').innerHTML=data.slice(assurancePage*100,(assurancePage+1)*100).map(x=>'<tr><td><b>'+esc(x.record_id)+'</b><small>'+esc(x.customer)+'</small></td><td>'+esc(x.bucket)+'<strong>'+assuranceAmount(x.exposure_cents)+'</strong></td><td class="ra-reason">'+esc(x.reason)+'<small>'+esc(x.required_evidence)+'</small></td><td>'+esc(x.owner)+'<small>'+esc(x.status)+'</small><small>Due '+esc(x.due)+'</small></td><td><button class="secondary" data-ra-case="'+esc(x.id)+'">Review<span class="sr-only"> '+esc(x.record_id)+'</span></button></td></tr>').join('')||'<tr><td colspan="5">No matching cases. Adjust the filters or import fictional source records.</td></tr>';
}
async function assuranceDetail(id){
    const revision=viewRevision,request=++assuranceDetailRequest;const r=await api('assurance/case/'+id);
    if(page!=='assurance'||viewRevision!==revision||request!==assuranceDetailRequest)return;
    assuranceCase=r.case;const x=r.case;
    $('#raDetail').innerHTML='<section class="panel ra-case"><h2>'+esc(x.record_id)+' · '+esc(x.type)+'</h2><p>'+esc(x.reason)+'</p><p>Exposure '+assuranceAmount(x.exposure_cents)+' / '+esc(x.bucket)+' / '+esc(x.status)+'</p><p>Required evidence: '+esc(x.required_evidence)+'</p><div class="actions">'+(x.workflow==='estimate'&&x.bucket==='estimate'&&!['RESOLVED','SUPPRESSED','APPROVED_FOR_SIMULATION','WAITING_FOR_REPLY'].includes(x.status)?'<button class="primary" data-ra="analyze">Analyze latest evidence locally</button>'+(r.codex_demo_available?'<button class="secondary" data-ra="codex-analyze">Review with GPT-6.1 Terra (Codex plan)</button>':''):'')+'</div>'+
      (x.proposal?'<div class="callout"><h3>'+esc(x.proposal.mode)+' recommendation</h3><p>'+esc(x.proposal.category)+' · '+esc(x.proposal.model||x.proposal.mode)+' · '+esc(x.proposal.category_source||'staff review')+' / '+esc(x.proposal.uncertainty)+' uncertainty / '+esc(x.proposal.action.replaceAll('_',' '))+'</p><p>'+esc(x.proposal.review_step||'Verify source facts')+'</p><p>Evidence: '+esc(x.proposal.evidence.join(', '))+'</p><p>'+esc(x.proposal.reason)+'</p></div>':'<p>Staff must verify source facts before a decision.</p>')+
      '<div class="formgrid"><label>Responsible role<select id="raOwner">'+['manager','advisor','owner'].map(role=>'<option '+(role===x.owner?'selected':'')+'>'+role+'</option>').join('')+'</select></label><label>Decision<select id="raDecision"><option value="evidence">Record review evidence</option><option value="assign">Assign responsible role</option><option value="approve">Approve callback draft only</option><option value="reject">Reject / suppress</option><option value="resolve">Resolve case</option><option value="wait">Wait for reply</option></select></label></div><label for="raNote">Verification, decision or resolution evidence</label><textarea id="raNote" placeholder="Record what was checked and what remains unknown"></textarea><div class="formgrid"><label>Actual total staff seconds (optional)<input id="raSeconds" type="number" min="1" step="1" placeholder="Leave blank if unmeasured"></label><label>Included AI correction seconds<input id="raCorrection" type="number" min="0" step="1" value="0"></label></div><label>Callback channel<select id="raChannel"><option value="email">Email</option><option value="sms">SMS</option></select></label><p id="raRecipient"></p><p>Exact safe draft: Please arrange an advisor callback.</p><label><input id="raConfirmed" type="checkbox"> I verified the latest evidence, unknown terms and exact recipient/channel/purpose for this draft</label><button class="primary" data-ra="decision">Record decision</button><p>Approval records a draft only. No delivery, invoice or charge is created.</p>'+
      (x.approval?'<h3>Recorded exact approval</h3><pre>'+esc(JSON.stringify(x.approval,null,2))+'</pre>':'')+'<details open><summary>Source evidence</summary><pre>'+esc(JSON.stringify(r.source,null,2))+'</pre></details><details open><summary>Timestamped case audit</summary>'+r.events.map(e=>'<div class="log"><div><b>'+esc(e.action)+'</b> '+esc(e.actor)+'<p>'+esc(e.detail)+'</p></div><small>'+esc(e.created)+'</small></div>').join('')+'</details></section>';
    if (officeAccess?.user.role === 'advisor') $('#raDecision option[value=assign]').remove();
    const canApprove = x.workflow === 'estimate' && x.bucket === 'estimate' &&
        x.status === 'READY_FOR_REVIEW' && x.proposal && x.proposal.category_source !== 'policy hold' &&
        !r.source.existing_sequence;
    if (!canApprove) $('#raDecision option[value=approve]').remove();
    if (x.status !== 'APPROVED_FOR_SIMULATION') $('#raDecision option[value=wait]').remove();
    if (officeAccess?.office && !canApprove) {
        $('#raChannel').closest('label').hidden = true;
        $('#raRecipient').hidden = true;
        $('#raRecipient').nextElementSibling.hidden = true;
        $('#raConfirmed').closest('label').hidden = true;
    }
    const source=r.source;
    const evidence=document.createElement('div');
    evidence.className='callout';
    if (x.workflow==='estimate') {
        const inbound=(source.interactions||[]).filter(m=>m.direction==='inbound');
        const latest=[...inbound,...(source.calls||[])].sort((a,b)=>b.created.localeCompare(a.created))[0];
        evidence.innerHTML='<h3>Latest customer evidence</h3><p>'+esc(latest?.message||latest?.transcript||source.quote?.evidence||'Missing customer history')+'</p><small>'+esc(latest?.id||source.quote?.id)+' · '+esc(latest?.created||source.quote?.created)+'</small>';
    } else if(source.invoice) {
        evidence.innerHTML='<h3>Invoice reconciliation</h3>'+kv({invoice:source.invoice.id,issued:source.invoice.issued,total:money(source.invoice.total),net_receipts:money(source.net_collected_cents),balance:money(source.balance_cents)});
    } else {
        evidence.innerHTML='<h3>Work order evidence</h3>'+kv({work_order:source.billing_evidence?.work_order||'UNKNOWN',authorization:source.billing_evidence?.authorization_ref||'UNKNOWN',source_date:source.billing_evidence?.source_date||'UNKNOWN'});
    }
    $('#raDetail h2').after(evidence);
    const recipientPreview=()=>{
        const channel=$('#raChannel').value;
        const recipient=r.source.contact?.[channel==='sms'?'phone':'email'];
        $('#raRecipient').textContent=x.workflow==='estimate'?'Estimate callback via '+channel+' to '+(recipient||'UNKNOWN'):'Billing review only';
        $('#raConfirmed').checked=false;
    };
    $('#raChannel').onchange=recipientPreview;recipientPreview();
    $('#raDetail').scrollIntoView({block:'start'});
}
document.addEventListener('click',async e=>{
    const b=e.target.closest('button');if(!b)return;
    try{
        if(b.dataset.raCase)await assuranceDetail(b.dataset.raCase);
        const action=b.dataset.ra;if(!action)return;
        b.disabled=true;
        if(action==='scan'){await api('assurance/scan',{});await assuranceView();toast('Daily review recorded; source changes re-evaluated');}
        if(action==='analyze'){toast('Reviewing local evidence; unavailable model uses bounded fallback');await api('assurance/case/'+assuranceCase.id+'/analyze',{});await assuranceDetail(assuranceCase.id);}
        if(action==='codex-analyze'){if(!window.confirm('Use your personal signed-in Codex allowance for this fictional case only? Confirm no real customer data is present.'))return;const id=assuranceCase.id;toast('Reviewing fictional evidence with Codex Terra; unavailable model falls back');await api('assurance/case/'+id+'/analyze',{provider:'codex',confirmed_demo:true});await assuranceDetail(id);}
        if(action==='decision'){
            const id=assuranceCase.id;const seconds=$('#raSeconds').value;
            await api('assurance/case/'+id,{revision:assuranceCase.revision,action:$('#raDecision').value,owner:$('#raOwner').value,note:$('#raNote').value,confirmed:$('#raConfirmed').checked,channel:$('#raChannel').value,draft:'Please arrange an advisor callback.',...(seconds?{seconds:Number(seconds),correction_seconds:Number($('#raCorrection').value)}:{})});
            await assuranceView();await assuranceDetail(id);toast('Decision recorded; no financial or delivery effect');
        }
        if(action==='sensitivity'){
            const r=await api('assurance/sensitivity',{incremental_jobs:Number($('#ra-lift').value),paid_cents:Number($('#ra-paid').value),cost_cents:Number($('#ra-cost').value),fee_cents:Number($('#ra-fee').value),expenses_cents:Number($('#ra-expenses').value),reliable_comparison:$('#raReliable').checked});
            $('#raScenario').textContent=r.illustrative_net_cents===null?'No reliable comparison: incremental value withheld.':assuranceAmount(r.illustrative_net_cents)+' illustrative net benefit; '+r.label;
        }
        if(action==='export'){
            const query=new URLSearchParams({status:assuranceStatus,workflow:assuranceWorkflow,bucket:assuranceBucket,q:assuranceSearch});
            const r=await fetch('/api/assurance/export?'+query,{headers:headers()});if(!r.ok)throw Error('Evidence export failed');
            const url=URL.createObjectURL(await r.blob());const link=document.createElement('a');link.href=url;link.download='fictional-assurance.csv';link.click();URL.revokeObjectURL(url);
        }
    }catch(error){toast(error.message);}finally{b.disabled=false;}
});
