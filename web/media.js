/* Microphone stays local. Only locally installed browser voices may speak. */
(()=>{
let recording=null;
const content=document.querySelector('#content');
async function local(url,options){const r=await fetch('/api/'+url,options);const j=await r.json();if(!r.ok)throw Error(j.detail||'Local action failed');return j}
function stopRecording(cancel=false){if(recording){recording.cancel=cancel;recording.finish()}}
function mount(){
 const voice=typeof page!=='undefined'&&page==='calls',equipment=typeof page!=='undefined'&&page==='equipment';
 if(!voice&&!equipment){stopRecording(true);return}
 if(content.querySelector('#mediaPanel'))return;
 const panel=document.createElement('div');panel.id='mediaPanel';panel.className='panel';
 panel.innerHTML=voice?'<h2>Local automated voice assistant</h2><p>Fictional conversations only. Record up to 15 seconds, review the transcript, then capture intake. Microphone permission requires your device. No telephone network.</p><div class="actions"><button id="micStart">Record microphone</button><button id="micStop" class="secondary">Stop</button><button id="micCancel" class="secondary">Cancel / end</button><button id="micFixture" class="secondary">Transcribe fixture</button></div><p id="mediaStatus" role="status">Typed input and fixture remain available.</p><label>Fictional customer name<input id="micName" value="Fictional voice customer"></label><label>Transcript / typed turn<textarea id="micText"></textarea></label><label><input type="checkbox" id="micConsent"> Allow demo email for estimate follow-up and feedback</label><div class="actions"><button id="micSave">Capture turn as enquiry</button><button id="micSpeak" class="secondary">Read assistant response locally</button></div><p id="micReply"></p>':'<h2>Fictional label scan</h2><img src="/equipment-label.png" alt="Synthetic equipment label" style="max-width:100%;max-height:200px"><p>OCR is a proposed reading. Verify missing or ambiguous characters using the record’s Verify serial action.</p><button id="ocrScan">Try local Windows OCR</button><p id="mediaStatus" role="status"></p>';
 content.prepend(panel);
 const status=t=>{const n=panel.querySelector('#mediaStatus');if(n)n.textContent=t};
 panel.addEventListener('click',async event=>{const id=event.target.id;try{
 if(id==='ocrScan'){status('Reading fixed synthetic fixture…');const r=await local('media/ocr-fixture');status(r.available?r.engine+': '+r.text+' — staff verification required':r.reason)}
 if(id==='micFixture'){status('Transcribing local fixture…');const r=await local('voice-fixture');panel.querySelector('#micText').value=r.text;status(r.model+' · '+r.inference_seconds+' seconds')}
 if(id==='micStop')stopRecording();
 if(id==='micCancel'){stopRecording(true);window.speechSynthesis?.cancel();status('Call ended. Unsaved text is not submitted.')}
 if(id==='micStart'){
  if(recording)throw Error('A recording is already active');
  const stream=await navigator.mediaDevices.getUserMedia({audio:true});
  if(!panel.isConnected){stream.getTracks().forEach(t=>t.stop());return}
  let context,source,processor;
  try{context=new AudioContext();await context.resume();source=context.createMediaStreamSource(stream);processor=context.createScriptProcessor(4096,1,1)}catch(e){stream.getTracks().forEach(t=>t.stop());if(context)await context.close();throw e}
  const chunks=[];
  let timer,finished=false;const state={cancel:false};recording=state;
  processor.onaudioprocess=e=>{if(!finished)chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)))};
  source.connect(processor);processor.connect(context.destination);
  state.finish=async()=>{if(finished)return;finished=true;clearTimeout(timer);source.disconnect();processor.disconnect();stream.getTracks().forEach(t=>t.stop());const rate=context.sampleRate;await context.close();recording=null;if(state.cancel)return;
   try{status('Transcribing microphone WAV locally…');const n=chunks.reduce((a,b)=>a+b.length,0),buffer=new ArrayBuffer(44+n*2),view=new DataView(buffer);let offset=0;
   const str=(at,s)=>[...s].forEach((c,i)=>view.setUint8(at+i,c.charCodeAt(0)));str(0,'RIFF');view.setUint32(4,36+n*2,true);str(8,'WAVE');str(12,'fmt ');view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);view.setUint32(24,rate,true);view.setUint32(28,rate*2,true);view.setUint16(32,2,true);view.setUint16(34,16,true);str(36,'data');view.setUint32(40,n*2,true);chunks.forEach(c=>c.forEach(s=>{view.setInt16(44+offset++*2,Math.max(-1,Math.min(1,s))*32767,true)}));
   const r=await local('media/transcribe',{method:'POST',headers:{'Content-Type':'audio/wav'},body:buffer});if(panel.isConnected)panel.querySelector('#micText').value=r.text;status(r.model+' · '+r.inference_seconds+' seconds; review before capture.')}catch(e){status(e.message)}
  };timer=setTimeout(()=>state.finish(),15000);status('Recording locally; stops after 15 seconds.');
 }
 if(id==='micSave'){const r=await local('action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'lead',data:{name:panel.querySelector('#micName').value,message:panel.querySelector('#micText').value,consent:panel.querySelector('#micConsent').checked,source:'call'}})});panel.querySelector('#micReply').textContent=r.proposal.draft;status('Saved transcript and '+r.proposal.category+' intake; '+r.proposal.mode+'.')}
 if(id==='micSpeak'){const voices=window.speechSynthesis?.getVoices().filter(v=>v.localService&&v.lang.startsWith('en'));if(!voices?.length)throw Error('No verified local English browser voice available; read the response text.');const text=panel.querySelector('#micReply').textContent;if(!text)throw Error('Capture a turn first');const speech=new SpeechSynthesisUtterance(text);speech.voice=voices[0];window.speechSynthesis.cancel();window.speechSynthesis.speak(speech);status('Playing installed local voice: '+voices[0].name)}
 }catch(e){status(e.message)}});
}
new MutationObserver(mount).observe(content,{childList:true});
window.addEventListener('pagehide',()=>stopRecording(true));mount();
})();
