/* Original recovery workbench and explicit CSV mapping. Local records only. */
let recoveryState='all', recoveryRows=[], recoveryRequest=0;
async function recoveryWorkbench(){
    const revision=viewRevision;
    const request=++recoveryRequest;
    const r=await api('recovery-workbench?state='+encodeURIComponent(recoveryState));
    if(page!=='recovery'||revision!==viewRevision||request!==recoveryRequest)return;
    recoveryRows=r.records;
    const labels={all:'All decisions',exception:'Delivery exceptions',reply:'Replies to review',approval:'Draft approvals',review:'Advisor review',waiting:'Waiting',excluded:'Excluded'};
    $('#content').innerHTML=title('Recovery workbench','Decide what deserves a conversation. Keep the evidence beside the decision.',button('Map a CSV','crm_mapping')+button('Import CRM history','crm_import',true))+
      '<section class="recovery-brief"><div><h2>'+num(r.eligible_households)+' households ready for advisor review</h2><p>'+num(r.eligible_opportunities)+' eligible decisions · '+money(r.eligible_pipeline_cents)+' in estimate value</p><p>Estimate value is potential work. It is not collected revenue.</p></div><div class="recovery-actual"><span>Recorded collections on linked estimates</span><strong>'+money(r.net_collected_cents)+'</strong><small>After refunds · historical and new fictional records</small></div></section>'+
      '<section class="panel recovery-ledger"><div class="toolbar"><label for="recoveryFilter">Work to review</label><select id="recoveryFilter">'+Object.entries(labels).map(([k,v])=>'<option value="'+k+'" '+(k===recoveryState?'selected':'')+'>'+v+(k==='all'?'':' ('+r.counts[k]+')')+'</option>').join('')+'</select><button class="secondary" data-recovery-export>Export this evidence</button><span>'+r.records.length+' decisions</span></div><div class="tablewrap"><table><caption class="sr-only">Recovery decisions and supporting records</caption><thead><tr><th>Household / decision</th><th>Estimate value</th><th>Next action</th><th>Reason / evidence</th><th>Open</th></tr></thead><tbody>'+r.records.map(x=>'<tr><td><b>'+esc(x.name)+'</b><small>'+esc(x.id)+'</small></td><td>'+money(x.value_cents)+'</td><td>'+badge(x.state)+'<small>'+esc(x.next_action)+'</small></td><td class="reason-cell">'+esc(x.reason||'Eligible; final delivery checks still required')+'<small>'+esc(x.source)+' · '+esc(x.source_updated_at||'No imported revision')+'</small></td><td><button class="secondary" data-recovery-id="'+esc(x.id)+'">Review<span class="sr-only"> '+esc(x.name)+'</span></button></td></tr>').join('')+(r.records.length?'':'<tr><td colspan="5">No decisions in this state. Choose another filter or import fictional history.</td></tr>')+'</tbody></table></div></section>'+
      '<details class="recovery-definitions"><summary>What these figures mean</summary><p>'+esc(r.definition)+'</p><p>'+esc(r.source_warning)+'</p><p>Branch '+esc(r.branch)+' · effective '+esc(r.as_of)+'. No external delivery or authenticated CRM connection.</p></details>';
    $('#recoveryFilter').onchange=()=>{recoveryState=$('#recoveryFilter').value;recoveryWorkbench().catch(e=>toast(e.message));};
}

async function mappingForm(){
    const schema=await api('crm/schema');
    form('<h2>Map a fictional CRM CSV</h2><p>Import one entity at a time, starting with households, then estimates and options. References use stable source IDs. Your CRM remains the system of record.</p><div class="formgrid"><div><label for="mapSource">Source name</label><input id="mapSource" value="fictional-crm"></div><div><label for="mapEntity">Record type</label><select id="mapEntity">'+Object.keys(schema.entities).map(e=>'<option>'+e+'</option>').join('')+'</select></div></div><label for="mapFile">Choose a fictional CSV file</label><input id="mapFile" type="file" accept=".csv,text/csv"><label for="mapCSV">Or paste CSV</label><textarea id="mapCSV" rows="5">Customer reference,Updated,Full name,Email,Zone,Consent\nmap-house,2027-01-04T09:00,Fictional Mapping Household,mapping@example.test,North,true</textarea><p>Amounts use integer cents. Permission booleans use true/false. Ignored columns are discarded only after you review the mapping.</p><button class="primary" data-map-headers>Read columns</button><div id="mapFields"></div><div id="mapResult" role="status"></div><label><input id="mapApprove" type="checkbox" disabled> Approve this exact preview, including financial changes if present</label><button class="primary" id="mapCommit" data-map-commit disabled>Commit approved preview</button>');
    $('#mapEntity').value='customers';
    window.mapToken=null;window.mapRevision=(window.mapRevision||0)+1;
    const invalidate=()=>{window.mapRevision++;window.mapToken=null;$('#mapCommit').disabled=true;$('#mapApprove').checked=false;$('#mapApprove').disabled=true;};
    ['mapCSV','mapSource','mapEntity'].forEach(id=>$('#'+id).addEventListener('input',()=>{invalidate();$('#mapFields').innerHTML='';$('#mapResult').textContent='Inputs changed. Read columns and preview again.';}));
    $('#mapFile').onchange=async()=>{const file=$('#mapFile').files[0];if(!file)return;if(file.size>4000000){toast('CSV must be under 4 MB');return;}$('#mapCSV').value=await file.text();$('#mapCSV').dispatchEvent(new Event('input'));};
    $('#mapApprove').onchange=()=>{$('#mapCommit').disabled=!window.mapToken||!$('#mapApprove').checked;};
}

document.addEventListener('click',async e=>{
    const b=e.target.closest('button');if(!b)return;
    try{
        if(b.hasAttribute('data-recovery-id')){const id=b.dataset.recoveryId;await go('opportunities',id);await showDetail(id);}
        if(b.hasAttribute('data-recovery-export')){
            const res=await fetch('/api/recovery-workbench/export?state='+encodeURIComponent(recoveryState),{headers:headers()});
            if(!res.ok)throw Error('Evidence export failed');
            const url=URL.createObjectURL(await res.blob()),a=document.createElement('a');a.href=url;a.download='fictional-recovery-audit.csv';a.click();URL.revokeObjectURL(url);
        }
        if(b.hasAttribute('data-map-headers')){
            const revision=++window.mapRevision, input=$('#mapCSV');
            window.mapToken=null;$('#mapCommit').disabled=true;$('#mapApprove').checked=false;$('#mapApprove').disabled=true;
            const r=await api('crm/headers',{entity:$('#mapEntity').value,csv:$('#mapCSV').value});
            if(revision!==window.mapRevision||input!==$('#mapCSV'))return;
            window.mapHeaders=r.headers;
            $('#mapFields').innerHTML='<h3>Choose each destination field</h3><div class="mapping-grid">'+r.headers.map((h,i)=>'<label for="map-'+i+'">'+esc(h)+'</label><select id="map-'+i+'"><option value="">Ignore this column</option>'+r.fields.map(f=>'<option value="'+esc(f)+'" '+(r.suggestions[h]===f?'selected':'')+'>'+esc(f)+'</option>').join('')+'</select>').join('')+'</div><button class="primary" data-map-preview>Validate mapped rows</button>';
            $('#mapResult').textContent='Review every mapping. No records have changed.';
            $('#mapFields').onchange=()=>{window.mapRevision++;window.mapToken=null;$('#mapCommit').disabled=true;$('#mapApprove').checked=false;$('#mapApprove').disabled=true;$('#mapResult').textContent='Mapping changed. Validate again.';};
        }
        if(b.hasAttribute('data-map-preview')){
            const revision=++window.mapRevision, input=$('#mapCSV');
            window.mapToken=null;$('#mapCommit').disabled=true;$('#mapApprove').checked=false;$('#mapApprove').disabled=true;
            const mapping=Object.fromEntries(window.mapHeaders.map((h,i)=>[h,$('#map-'+i).value]));
            const r=await api('crm/preview',{source:$('#mapSource').value,files:[{entity:$('#mapEntity').value,csv:$('#mapCSV').value,mapping}]});
            if(revision!==window.mapRevision||input!==$('#mapCSV'))return;
            window.mapToken=r.token;
            $('#mapResult').innerHTML=r.errors.length?'<h3>Resolve these rows before importing</h3><ul>'+r.errors.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>':'<h3>Preview ready · '+r.changes.length+' records</h3><ul>'+r.changes.slice(0,30).map(x=>'<li>Row '+x.row+': '+esc(x.status)+' · '+esc(x.id)+'</li>').join('')+'</ul>'+(r.changes.length>30?'<p>First 30 shown; approval covers all '+r.changes.length+' previewed records.</p>':'');
            $('#mapApprove').disabled=!r.token;
        }
        if(b.hasAttribute('data-map-commit')){
            if(!window.mapToken||!$('#mapApprove').checked)throw Error('Validate and approve the exact batch first');
            b.disabled=true;
            const r=await api('crm/commit',{token:window.mapToken,confirmed:true,approved:true});
            window.mapToken=null;$('#mapApprove').disabled=true;
            $('#mapResult').textContent='Committed locally: '+(r.changes?.length||0)+' records. Reimporting the same source revisions does not duplicate them.';
        }
    }catch(error){toast(error.message);if(b.hasAttribute('data-map-commit')){window.mapToken=null;$('#mapResult').textContent=error.message+' Validate again before committing.';}}
});
