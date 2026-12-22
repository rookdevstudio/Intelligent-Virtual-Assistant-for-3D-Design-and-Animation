'use strict';
names.library='3D Model Library';
const L=(en,ta)=>tamil?ta:en;
let simpleMode=true;
let catalogue,selectedStudy='',studyIndex=0,studyMode='auto',libraryStatus='';
const studyTitle=m=>esc(L(m.name,m.ta));
function openStudy(key=''){
 if(key&&catalogue?.[key])simpleMode=!!catalogue[key].simple;
 selectedStudy=key;studyIndex=0;studyMode='auto';libraryStatus='';route('library');
}
async function showLibrary(){
 if(!catalogue){
  page.innerHTML='<div class="shelf">Loading models…</div>';
  try{catalogue=await get('/api/studies')}
  catch{if(view==='library')page.innerHTML='<div class="shelf">Could not load the model library. <button data-nav="library">Try again</button></div>';return}
 }
 if(view!=='library')return;
 page.scrollTop=0;
 if(selectedStudy==='coffee'){showCoffee();return}
 const m=catalogue[selectedStudy];
 if(m)simpleMode=!!m.simple;
 if(!m){
  page.innerHTML=`<section class="shelf page-enter">
   <div class="overline">${L('BLENDER  /  HANDS-ON STUDIES','BLENDER  /  செய்முறைப் பயிற்சி')}</div>
   <h1>3D Model Library</h1>
   <p>${L('Pick an object to rotate it, study its parts and build your own in Blender.','பொருளைத் தேர்வு செய்து சுழற்றிப் பாருங்கள். ஒவ்வொரு பகுதியையும் Blender-ல் நீங்களே செய்து பழகுங்கள்.')}</p>
   <div class="study-tabs"><button data-tab="simple" aria-pressed="${simpleMode}">Simple Mode · 5</button><button data-tab="detail" aria-pressed="${!simpleMode}">${L('Detailed','விரிவான பயிற்சி')} · 5</button><button data-study-key="coffee">▶ Coffee Pour</button></div>
   <div class="study-grid">${Object.entries(catalogue).filter(([,m])=>!!m.simple===simpleMode).map(([key,m])=>`
    <button class="study-card" data-study-key="${key}">
     <img src="/studies/${key}.png" width="768" height="640" alt="">
     <span><b>${studyTitle(m)}</b>${m.simple?`<em>▶ ${esc(L(m.animation,m.animation_ta))}</em>`:key==='mug'?'<em>▶ Coffee Pour</em>':''}<small>${L('Start with','முதல் வடிவம்')} ${m.parts[0].shape} · ${m.size} &nbsp; · &nbsp; ${m.steps.length} ${L('steps','படிகள்')}</small></span>
     <i>↗</i>
    </button>`).join('')}</div>
  </section>`;
  return;
 }
 page.innerHTML=`<section class="shelf page-enter">
  <button class="crumb" data-study-key="">← ${L('All models','எல்லா மாடல்களும்')}</button>
  <header><h1>${studyTitle(m)}</h1>${selectedStudy==='mug'?'<button class="coffee-button" data-study-key="coffee">▶ Coffee Pour</button>':''}<a href="/studies/${selectedStudy}.blend" download>${L('Download','பதிவிறக்கு')} .blend ↓</a></header>
  <div class="study-layout">
   <section class="model-view">
    <div class="views"><button data-mode="shape">${L('Starting shape','ஆரம்ப வடிவம்')}</button><button data-mode="full">${L('Full model','முழு வடிவம்')}</button><button data-mode="step">${L('Stage goal','பகுதியின் இலக்கு')}</button></div>
    <study-viewer ${m.simple?'data-motion':''} data-key="${selectedStudy}" data-stage="99"></study-viewer>
    <b class="view-caption" id="shape-caption"></b><div class="orbit-note">${L('Drag to orbit · Scroll to zoom','இழுத்துச் சுழற்றவும் · சக்கரத்தால் பெரிதாக்கவும்')}</div>
    <div class="view-tools">${[['front','Front','முன்'],['side','Side','பக்கம்'],['top','Top','மேல்'],['reset','Reset','மீட்டமை'],['out','−','−'],['in','+','+']].map(([id,en,ta])=>`<button data-orbit="${id}">${L(en,ta)}</button>`).join('')}</div>
    ${m.simple?`<div class="motion-panel">
     <button data-play disabled>${L('Play','இயக்கு')}</button><button data-rewind aria-label="First frame">↺</button>
     <input id="motion-time" aria-label="Animation frame" type="range" min="0" max="${m.frames-1}" value="0">
     <output>1 / ${m.frames}</output><select id="motion-speed" aria-label="Playback speed"><option value=".25">¼×</option><option value=".5">½×</option><option value="1" selected>1×</option></select>
    </div>`:''}
   </section>
   <section class="steps-box"><label class="step-select"><span>${L('Go to','படிக்குச் செல்')}</span><select id="study-select">${m.steps.map((r,i)=>`<option value="${i}">${i+1}. ${esc(L(r.part,r.label))} · ${esc(L(r.title,r.heading))}</option>`).join('')}</select></label>
    <div class="overline" id="step-number"></div><div id="study-bars"></div>
    <div aria-live="polite"><div class="shape-label" id="shape-label"></div><h2 id="step-title"></h2><div id="key-guide"></div><p id="step-body"></p></div>
    <div class="study-nav"><button id="study-back">← ${L('Back','பின்')}</button><button id="study-next"></button></div>
    <div id="study-controls"></div><small id="study-message" role="status"></small>
   </section>
  </div>
  ${m.simple?`<div class="motion-help"><strong>${L('Add in Blender','Blender-ல் சேர்க்கவும்')}</strong> &nbsp; ROOK → 3D Model Library → Simple Mode → ${L('Add model or Add animated','மாடல் மட்டும் அல்லது அசைவுடன் சேர்க்க')} → ${studyTitle(m)}. ${L('Press Space to play. The download includes keyframes.','Space அழுத்தி இயக்கவும். பதிவிறக்கும் கோப்பில் Keyframes உள்ளன.')}</div>`:''}
  <section class="part-map"><h2>${L('Which shape goes where?','எந்தப் பகுதிக்கு எந்த வடிவம்?')}</h2>
   <div>${m.parts.map((r,i)=>`<button data-part-index="${r.index}"><small>${String(i+1).padStart(2,'0')}</small><span><b>${esc(L(r.name,r.ta))}</b><em>${esc(r.path)}</em></span></button>`).join('')}</div>
  </section>
  <details class="study-list"><summary>${L('Model dimensions and stage notes','அளவுகளும் பகுதிகளின் குறிப்புகளும்')}</summary>${m.chapters.map((r,i)=>`<article><b>${i+1}. ${esc(L(r.title,r.heading))}</b><p>${esc(L(r.en,r.ta))}</p></article>`).join('')}</details>
  <div class="prep">${L('Start in a clean metric scene with the cursor at the origin (Shift+S → Cursor to World Origin). Hide the default cube with H if needed. Enter dimensions with the cm suffix. Use N → Item for location, Ctrl+A → Scale after resizing and Numpad . to frame the selection.','புதிய Metric scene-ல் Shift+S → Cursor to World Origin தேர்வு செய்யவும். தேவைப்பட்டால் இயல்பான Cube-ஐத் தேர்வு செய்து H மூலம் மறைக்கவும். அளவுகளுடன் cm சேர்க்கவும். இடத்துக்கு N → Item, அளவு மாற்றிய பின் Ctrl+A → Scale, அருகில் பார்க்க Numpad . பயன்படுத்தவும்.')}</div>
  <details class="study-list"><summary>${L('All steps','அனைத்துப் படிகள்')}</summary>${m.steps.map((r,i)=>`<article><b>${i+1}. ${esc(L(r.title,r.heading))}</b><p>${esc(L(r.en,r.ta))}</p></article>`).join('')}</details>
 </section>`;
 syncStudy();
}
function syncStudy(){
 if(!$('step-number'))return;
 const m=catalogue[selectedStudy],w=state.packet?.workflow,n=m.steps.length;
 const live=w?.study===selectedStudy&&state.connected;
 if(live)studyIndex=Math.min(n,w.index);
 const select=$('study-select');
 if(document.activeElement!==select)select.value=String(Math.min(n-1,studyIndex));
 select.disabled=live&&(busy||state.pending);
 const done=studyIndex>=n,row=m.steps[Math.min(n-1,studyIndex)];
 put('step-number',done?L('COMPLETE','பயிற்சி முடிந்தது'):L('STEP ','படி ')+(studyIndex+1)+' / '+n);
 put('shape-label',done?'':L(row.part,row.label)+(row.shape?'  ·  '+row.shape:''));
 put('key-guide',done?'Ctrl+Shift+S':row.keys);
 page.querySelectorAll('[data-part-index]').forEach((b,i)=>{
  b.disabled=live&&(busy||state.pending);
  b.classList.toggle('is-current',!done&&row.part===m.parts[i].name)
 });
 put('step-title',done?L('Review your model','வடிவத்தைச் சரிபார்க்கவும்'):L(row.title,row.heading));
 put('step-body',done?L('Compare all three views with the reference. Save your own copy with Ctrl+Shift+S.','மூன்று கோணங்களிலும் மாதிரியுடன் ஒப்பிடவும். Ctrl+Shift+S அழுத்தித் தனியாகச் சேமிக்கவும்.'):L(row.en,row.ta));
 const bars=`<i class="current" style="width:${100*Math.min(n,studyIndex+1)/n}%"></i>`;
 if($('study-bars').innerHTML!==bars)$('study-bars').innerHTML=bars;
 $('study-back').disabled=(!studyIndex||live&&(busy||state.pending));
 $('study-next').disabled=live&&(busy||state.pending);
 put('study-next',done?L('Start again','மீண்டும் தொடங்க'):studyIndex===n-1?L('Finish ✓','முடி ✓'):L('Next →','அடுத்து →'));
 const controls=live?`<span>● ${L('Following Blender','Blender-உடன் இணைப்பு')}</span><button data-action="cancel">${L('Stop guide','நிறுத்து')}</button>`:`<button id="send-study">${L('Guide me in Blender','Blender-ல் தொடங்கு')} ↗</button>`;
 if($('study-controls').dataset.live!==String(live)){
  $('study-controls').dataset.live=String(live);$('study-controls').innerHTML=controls
 }
 if($('send-study'))$('send-study').disabled=busy||!!state.pending;
 put('study-message',live?(done?'':w.auto_next?L('Auto Next · Complete this step in Blender to continue.','Auto Next · Blender-ல் இந்தப் படியை முடித்ததும் அடுத்த படி வரும்.'):L('Review the result, then press Next.','சரிபார்த்த பின் அடுத்து அழுத்தவும்.')):libraryStatus||(state.connected?L('Opens this step in Blender. Your scene stays unchanged.','இந்தப் படி Blender-ல் திறக்கும். காட்சி மாறாது.'):L('For live steps, launch Start_Blender_Offline.bat.','Blender இணைப்புக்கு Start_Blender_Offline.bat திறக்கவும்.')));
 const canvas=page.querySelector('study-viewer');
 const mode=done?'full':studyMode==='auto'?(m.simple&&studyIndex===0&&!live?'full':row.start?'shape':'step'):studyMode==='shape'&&!row.mesh?'step':studyMode;
 const stage=String(mode==='shape'?row.mesh:mode==='step'?row.preview:99);
 if(canvas.dataset.stage!==stage){
  if(canvas.preview&&stage!=='99')canvas.clearMotion();
  const switchView=Number(stage)>99||Number(canvas.dataset.stage)>99;
  canvas.dataset.stage=stage;
  if(switchView)canvas.reset();
  if([105,106].includes(Number(stage)))canvas.el=1.12;
  canvas.draw()
 }
 const target=m.chapters[row.preview-1];
 put('shape-caption',canvas.dataset.ready==='fallback'||mode==='full'?L(m.name,m.ta):mode==='shape'?row.shape:L(target.title,target.heading));
 page.querySelectorAll('[data-mode]').forEach(b=>{
  b.disabled=done&&b.dataset.mode!=='full'||b.dataset.mode==='shape'&&!row.mesh;
  b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
 });
}
function jumpStudy(index){
 if(!Number.isInteger(index)||index<0||index>=catalogue[selectedStudy].steps.length)return;
 studyMode='auto';
 if(state.packet?.workflow?.study===selectedStudy)sendStudy(index);
 else {studyIndex=index;syncStudy()}
 page.scrollTop=0;
}
page.addEventListener('change',e=>{if(e.target.id==='study-select')jumpStudy(Number(e.target.value))});
async function sendStudy(index=0){
 if(!state.connected){action('connect');return}
 if(busy||state.pending)return;
 busy=true;libraryStatus=L('Waiting for Blender…','Blender இணைகிறது…');syncStudy();
 try{
  const r=await post({action:'study_steps',study:selectedStudy,index,tamil});
  libraryStatus=r.ok?'':r.message;
  if(r.ok){question=catalogue[selectedStudy].name;offline=null;state=await get('/api/state')}
 }catch(err){libraryStatus=err.message}
 finally{busy=false;syncStudy()}
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button');
 if(!b||b.disabled)return;
 if(b.hasAttribute('data-tab')){simpleMode=b.dataset.tab==='simple';openStudy();return}
 if(b.hasAttribute('data-study-key')){openStudy(b.dataset.studyKey);return}
 if(view!=='library'||!selectedStudy)return;
 const v=page.querySelector('study-viewer');
 if(b.hasAttribute('data-play')||b.hasAttribute('data-rewind')){
  studyMode='full';syncStudy();
  if(b.hasAttribute('data-rewind')){v.pauseMotion();v.seek(0)}
  else if(v.playing)v.pauseMotion();else v.playMotion();
 }
 if(b.dataset.mode){if(v.preview)v.clearMotion();studyMode=b.dataset.mode;syncStudy()}
 if(b.hasAttribute('data-part-index'))jumpStudy(Number(b.dataset.partIndex));
 if(b.dataset.orbit){
  const op=b.dataset.orbit;
  if(op==='in'||op==='out')v.move(0,0,op==='in'?.2:-.2);
  else if(op==='reset')v.reset();
  else{v.az=op==='side'?Math.PI/2:0;v.el=op==='top'?Math.PI/2:0;v.draw()}
 }
 if(b.id==='send-study')sendStudy(studyIndex<catalogue[selectedStudy].steps.length?studyIndex:0);
 if(b.id==='study-back'||b.id==='study-next'){
  studyMode='auto';
  const next=b.id==='study-next',live=state.packet?.workflow?.study===selectedStudy;
  if(next&&studyIndex>=catalogue[selectedStudy].steps.length){
   if(live)sendStudy();else studyIndex=0;
  }else if(live)action(next?'next':'back');
  else studyIndex+=next?1:-1;
  syncStudy();
 }
});

page.addEventListener('input',e=>{
 if(e.target.id!=='motion-time')return;
 const viewer=page.querySelector('study-viewer');
 studyMode='full';syncStudy();viewer.pauseMotion();viewer.seek(Number(e.target.value));
});
page.addEventListener('change',e=>{
 if(e.target.id!=='motion-speed')return;
 const v=page.querySelector('study-viewer'),playing=v.playing;
 v.pauseMotion();v.speed=Number(e.target.value);if(playing)v.playMotion();
});
function showCoffee(){
 const cues=[[1,'Ready','தொடக்கம்'],[8,'Pour','காபி ஊற்றுதல்'],[62,'Crema','நுரை'],[75,'First drop','முதல் துளி'],[84,'Last drop','கடைசித் துளி'],[94,'Settle','அலை அடங்குதல்']];
 page.innerHTML=`<section class="shelf coffee-page page-enter">
  <button class="crumb" data-study-key="">← ${L('Library','மாடல்கள்')}</button>
  <div class="coffee-grid">
   <video id="coffee-preview" src="/studies/coffee.mp4" poster="/studies/coffee.png" controls playsinline preload="metadata" loop muted></video>
   <div class="coffee-info">
    <div class="overline">CERAMIC MUG &nbsp; / &nbsp; 24 FPS &nbsp; / &nbsp; 4 S</div>
    <h1>Coffee Pour</h1>
    <button id="coffee-learn" type="button">${L('Learn step by step →','படிப்படியாகக் கற்க →')}</button>
    <div class="coffee-practice" hidden>
     <div class="coffee-progress"></div><div class="coffee-lesson"></div>
     <div class="motion-help"><strong>Blender → ROOK → 3D Model Library → Coffee Pour • Guided practice</strong><br>
       ${L('Practise values here. In Blender, use the gold pointer on the practice panel to apply each step to a separate scene. It appears after 15 seconds of inactivity, or press Show me.','இங்கே மதிப்புகளைப் பழகலாம். Blender பயிற்சியில் தனி Scene திறக்கும். 15 விநாடி செயலின்றி இருந்தால் மஞ்சள் cursor எங்கே அழுத்த வேண்டும் எனக் காட்டும். உடனே பார்க்க Show me அழுத்தவும்.')}</div>
    </div>
    <div class="coffee-intro">
    <p>${L('Play the rendered shot or select a moment to inspect the coffee surface.','வீடியோவை இயக்கவும். கீழே ஒரு தருணத்தைத் தேர்வு செய்து காபியின் மேற்பரப்பை அருகில் பார்க்கலாம்.')}</p>
    <div class="coffee-cues">${cues.map(([frame,en,ta])=>`<button data-cue="${frame}"><small>${String(frame).padStart(2,'0')}</small> ${L(en,ta)}</button>`).join('')}</div>
    <div class="motion-help"><b>${L('Open the full scene','முழு காட்சியைத் திறக்கவும்')}</b><br>Blender → ROOK → 3D Model Library → Coffee Pour<br>
     ${L('Opens a separate scene. Press Space to play the movement and F12 to see the finished lighting. Select the previous scene to return.','தனி Scene திறக்கும். அசைவைப் பார்க்க Space அழுத்தவும். முழு நிறமும் ஒளியும் பார்க்க F12 அழுத்தவும். பழைய Scene-ஐத் தேர்வு செய்து திரும்பலாம்.')}</div>
    <div class="coffee-links"><a href="/studies/coffee.blend" download="ROOK_Coffee_Pour.blend">↓ Blender scene</a><a href="/studies/coffee.mp4" download="ROOK_Coffee_Pour.mp4">↓ MP4</a></div>
    <button class="crumb" data-study-key="mug">${L('Learn to make the mug','கோப்பை செய்யக் கற்கவும்')} →</button>
    </div>
    <div hidden aria-hidden="true" class="coffee-pointer"><span></span><svg width="30" height="34" viewBox="0 0 30 34"><path d="M2 2L25 18L15 19L20 29L14 32L9 21L3 28Z" fill="#ffce60" stroke="#231a0d" stroke-width="1.8" stroke-linejoin="round"/></svg></div>
   </div>
  </div>
 </section>`;
 const video=$('coffee-preview'),buttons=page.querySelectorAll('[data-cue]');
 buttons.forEach(b=>b.onclick=()=>{video.pause();video.currentTime=(Number(b.dataset.cue)-.8)/24});
 video.ontimeupdate=()=>{
  const frame=Math.round(video.currentTime*24)+1;
  buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(frame>=cues[j][0]&&(!cues[j+1]||frame<cues[j+1][0]))));
 };
 video.ontimeupdate();
 coffeeTutor(video);
}

// Coffee only. The pointer is visual. It cannot click, type, or move the OS mouse.
let coffeePosition=0,coffeeLearning=false;
async function coffeeTutor(video){
 const root=video.closest('.coffee-page');
 const toggle=root.querySelector('#coffee-learn'),intro=root.querySelector('.coffee-intro'),card=root.querySelector('.coffee-lesson');
 const events=new AbortController(),opts={signal:events.signal,passive:true};
 const hint=root.querySelector('.coffee-pointer');
 const status=root.querySelector('.coffee-progress');
 let timer,rows,done=false;
 const observer=new MutationObserver(()=>{if(!root.isConnected){
  observer.disconnect();clearTimeout(timer);events.abort();video.pause();
 }});
 observer.observe(page,{childList:true,subtree:true});
 const valueOf=r=>(r.unit==='HEX'?'#':'')+r.value+(r.unit&&r.unit!=='HEX'?' '+r.unit:'');
 function showHint(){
  if(!root.isConnected||!video.paused||document.hidden)return;
  const button=!coffeeLearning?toggle:done?card.querySelector('[data-restart]'):valid()?card.querySelector('[data-forward]'):card.querySelector('[data-use]');
  if(!button)return;
  const rect=button.getBoundingClientRect();
  if(!rect.width)return;
  const x=rect.left+rect.width*.72,y=rect.top+rect.height*.56;
  hint.hidden=false;
  const label=coffeeLearning&&!done&&!valid()?valueOf(rows[coffeePosition]):button.textContent;
  hint.querySelector('span').textContent=label;
  hint.style.left=x+'px';hint.style.top=y+'px';
  hint.classList.toggle('flip',x>innerWidth-165);
 }
 function reset(){
  clearTimeout(timer);hint.hidden=true;
  if(video.paused&&!document.hidden)timer=setTimeout(showHint,15000);
 }
 for(const e of ['pointerdown','pointermove','keydown','input','wheel'])document.addEventListener(e,reset,opts);
 document.addEventListener('visibilitychange',reset,opts);
 page.addEventListener('scroll',reset,opts);
 window.addEventListener('resize',reset,opts);
 for(const e of ['play','pause','seeking'])video.addEventListener(e,reset,opts);
 function valid(){
  const r=rows[coffeePosition],input=card.querySelector('input')?.value.trim()||'';
  return r.unit==='HEX'?input.replace(/^#/,'').toUpperCase()===r.value:
    /^(?:\d+\.?\d*|\.\d+)$/.test(input)&&Number(input)===Number(r.value);
 }
 function move(index){
  done=index===rows.length;
  if(!done)coffeePosition=index;
  const r=rows[coffeePosition];
  video.pause();
  video.currentTime=(r.frame-.75)/24;
  status.textContent=done?L('Lesson complete','பயிற்சி முடிந்தது'):L('Step ','படி ')+(index+1)+' / '+rows.length+'   ·   '+L('Frame ','ஃப்ரேம் ')+r.frame;
  if(done){
   card.innerHTML='<h2>'+L('Ready to render','ரெண்டர் செய்யத் தயார்')+'</h2><p>'+L('In Blender, press Space to preview, F12 for a still or Ctrl+F12 to render the animation after choosing the output folder and format.','Blender-ல் Space அழுத்தி அசைவையும் F12 மூலம் ஒரு படத்தையும் பார்க்கவும். Output folder, format தேர்வு செய்த பிறகு Ctrl+F12 அழுத்தவும்.')+'</p><button data-restart>'+L('Practise again','மீண்டும் பயிற்சி')+'</button>';
   reset();return;
  }
  card.innerHTML=`<div class="coffee-line"><select aria-label="Coffee Pour step">${rows.map((v,i)=>`<option value="${i}" ${i===index?'selected':''}>${i+1}. ${esc(L(v.title,v.ta))}</option>`).join('')}</select>
   <button data-demo>${L('Show me','காட்டு')}</button></div>
   <progress value="${index+1}" max="${rows.length}"></progress>
   <div class="coffee-path">${esc(r.path.split(' > ').join(' → '))}</div>
   <p class="coffee-detail">${esc(L(r.en,r.tn))}</p>
   <div class="coffee-entry"><button data-use>${r.unit==='HEX'?`<i style="background:#${r.value}"></i>`:''}${L('Use ','மதிப்பு ')}${valueOf(r)}</button>
    <input aria-label="${L('Practice value','பயிற்சி மதிப்பு')}" autocomplete="off" spellcheck="false" inputmode="${r.unit==='HEX'?'text':'decimal'}" placeholder="${L('Enter value','மதிப்பு')}" maxlength="16">
   </div>
   <div role="status" class="coffee-feedback"></div>
   <div class="coffee-line"><button data-back ${index?'':'disabled'}>← ${L('Back','பின்')}</button>
   <button data-forward>${index===rows.length-1?L('Finish','முடி'):L('Check & next →','அடுத்து →')}</button></div>`;
  card.querySelector('select').onchange=e=>move(Number(e.target.value));
  card.querySelector('input').oninput=()=>{card.querySelector('[role=status]').textContent='';reset()};
  card.querySelector('input').onkeydown=e=>{if(e.key==='Enter')card.querySelector('[data-forward]').click()};
  reset();
 }
 card.onclick=e=>{
  const b=e.target.closest('button');
  if(!b)return;
  if(b.hasAttribute('data-demo')){video.pause();reset();showHint()}
  if(b.hasAttribute('data-restart'))move(0);
  if(b.hasAttribute('data-use')){
   const inp=card.querySelector('input');
   inp.value=rows[coffeePosition].value;inp.select();
   card.querySelector('[role=status]').textContent=L('Value ready. Check to continue.','மதிப்பு சரி. அடுத்து அழுத்தவும்.');reset();
  }
  if(b.hasAttribute('data-back')&&coffeePosition)move(coffeePosition-1);
  if(b.hasAttribute('data-forward')){
   if(valid())move(coffeePosition+1);
   else{
    card.querySelector('[role=status]').textContent=L('Enter ','கொடுக்க வேண்டிய மதிப்பு ')+valueOf(rows[coffeePosition]);
    card.querySelector('input').focus();
   }
  }
 };
 function display(){
  intro.hidden=coffeeLearning;
  root.querySelector('.coffee-practice').hidden=!coffeeLearning;
  toggle.setAttribute('aria-pressed',String(coffeeLearning));
  toggle.textContent=coffeeLearning?L('← Video & downloads','← வீடியோ மற்றும் பதிவிறக்கம்'):L('Learn step by step →','படிப்படியாகக் கற்க →');
  if(coffeeLearning)move(coffeePosition);
  reset();
 }
 try{
  rows=await get('/api/coffee-guide');
  if(!root.isConnected)return;
  toggle.onclick=()=>{coffeeLearning=!coffeeLearning;display()};
  display();
 }catch(err){toggle.textContent=L('Guide unavailable. Reload this page.','பயிற்சியை மீண்டும் திறக்கவும்.')}
}
