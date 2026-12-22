'use strict';
names.tutor='Offline Tutor';
let threads=[],serial=0;
const pathOrder=[0,1,2,3,4,5,6,7,12,13,14,21,8,9,10,15,16,17,18,19,20,11];
const stages=[
 ['01   Foundations','ஒரு மேசை உருவாக்குங்க. Cube-ஐ தட்டையாக்கி, நான்கு கால்களை நகலெடுத்து வையுங்க. மேலிருந்தும் பக்கத்திலிருந்தும் சரிபாருங்க.','Build a table. Flatten one cube for the top, duplicate four legs and check alignment from the top and side.',0,6],
 ['02   Look development','மேசைக்கு நிறம் கொடுத்து Area Light சேருங்க. Camera view பார்த்து F12 மூலம் படம் எடுங்க.','Give the table a finish, add an area light, frame the camera and render a still with F12.',6,12],
 ['03   Motion & surfaces','பந்தில் seam குறித்துப் பிரித்து நிறம் தீட்டுங்க. மூன்று keyframes வைத்து பந்து குதிப்பதை உருவாக்குங்க.','Mark a seam on a ball, unwrap it and paint a stripe. Keyframe a bounce with three poses.',12,17],
 ['04   Production','Geometry Nodes மூலம் புள்ளிகளில் பொருட்களை வையுங்க. எண்ணிக்கையை மாற்றி இரண்டு படங்களை ஒப்பிடுங்க.','Use Distribute Points on Faces and Instance on Points to scatter props. Compare two densities, then composite the final render.',17,22]
];

const labs=['Boolean modifier','Cloth simulation','Weight paint','Inverse kinematics','Instance on Points','Drivers'];
const completed=()=>new Set(prefs.get('completed','').split('|').filter(Boolean));
const starterModels=['Robot','Snowman','Pine tree','Mushroom','Desk lamp','Lighthouse','Penguin','Spaceship','Car','Rocket','Sofa','Castle','Cat','Windmill','Bed'];
function spinCard(inReply=false){
 const intro=tamil?'பாதி வடிவத்தைச் சுற்றி முழுக் கண்ணாடி உருவாக்கவும்.':'Turn a half outline into a hollow glass.';
 const label=tamil?'படிப்படியாகக் காட்டு':'Show steps';
 return `<div class="spin-card"><img src="/wine-glass.png" alt="Wine glass half profile and center axis" width="70" height="120"><div><strong>Wine Glass · 360°</strong><p>${intro}</p><small>Blender → 360° → Wine Glass → Spin 360°</small></div>${inReply?'':`<button data-study="Wine glass">${label} →</button>`}</div>`;
}
function modelLibrary(){
 return `<button class="study-link" data-study-key=""><img src="/studies/lamp.png" alt=""><span><b>3D Model Library</b><small>10 · Blender</small></span><b>↗</b></button><details class="starter-list"><summary>${tamil?'3D பயிற்சி மாதிரிகள்':'3D practice models'} · ${starterModels.length}</summary>
 <p>${tamil?'ஒரு மாதிரியைத் தேர்வு செய்யவும். Blender-ல் சேர்க்கும் முன் எந்தப் பகுதிகள் தேவை என்று பார்க்கலாம்.':'Choose a model to preview the parts. These projects are separate from your 22 lessons.'}</p>
 <div>${starterModels.map(m=>`<button data-starter="${esc(m)}">${esc(m)}</button>`).join('')}</div></details>`;
}
function partSketch(parts,side){
 const horizontal=side?1:0,depth=side?0:1;
 const bounds=k=>[Math.min(...parts.map(p=>p.pos[k]-p.size[k]/2)),Math.max(...parts.map(p=>p.pos[k]+p.size[k]/2))];
 const [x0,x1]=bounds(horizontal),[z0,z1]=bounds(2);
 const scale=Math.min(164/(x1-x0),132/(z1-z0));
 const shapes=parts.map((p,i)=>({p,i})).sort((a,b)=>(side?1:-1)*(a.p.pos[depth]-b.p.pos[depth])).map(({p,i})=>{
  const x=100+(p.pos[horizontal]-(x0+x1)/2)*scale,y=76-(p.pos[2]-(z0+z1)/2)*scale;
  const w=p.size[horizontal]*scale,h=p.size[2]*scale;
  const mark=p.shape==='sphere'?`<ellipse cx="${x}" cy="${y}" rx="${w/2}" ry="${h/2}"/>`:p.shape==='cone'?`<polygon points="${x},${y-h/2} ${x-w/2},${y+h/2} ${x+w/2},${y+h/2}"/>`:`<rect x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" rx="${p.shape==='cube'?0:Math.min(4,h/4)}"/>`;
  return `<g fill="${['#60d6b5','#7298ea','#f8bb71','#ae91da'][i%4]}" fill-opacity=".78" stroke="#123b40" stroke-width=".85"><title>${esc(p.name)}</title>${mark}</g>`;
 }).join('');
 return `<figure><svg viewBox="0 0 200 152" role="img" aria-label="${side?'Side':'Front'}">${shapes}</svg><figcaption>${side?(tamil?'பக்கவாட்டு':'Side'):(tamil?'முன்புறம்':'Front')}</figcaption></figure>`;
}
function previewPlan(t){
 const parts=t.plan?.filter(row=>row.part).map(row=>row.part)||[];
 if(!parts.length||parts.length===1)return '';
 return `<div class="part-preview"><div class="projection">${partSketch(parts,false)}${partSketch(parts,true)}</div><div><strong>${tamil?'ஆரம்ப வடிவம்':'Shape preview'} · ${parts.length} ${tamil?'பாகங்கள்':'parts'}</strong>
 <p>${parts.map(p=>esc(p.name)).join(' · ')}</p><small>${tamil?'இது அளவுகள் அடிப்படையிலான வரைவு. நிறங்கள் பகுதிகளை வேறுபடுத்தும்.':'Approximate views. Colors identify parts only.'}</small></div></div>`;
}
function pathCards(){
 const done=completed();
 return `<section class="academy course"><h2>Blender • ${done.size} / 22</h2><p class="course-hint">${tamil?'பாடத்தின் பெயரை அழுத்தினால் குறிப்புகள் கிடைக்கும். வழிகாட்டு அழுத்தினால் படிகள் தொடங்கும். பயிற்சி முடிந்த பிறகு மட்டும் முடித்தேன் என்பதைத் தேர்வு செய்யவும்.':'Open a lesson title for notes. Guide me starts the steps. Tick Completed after you finish practising.'}</p><progress max="22" value="${done.size}"></progress>${spinCard()}${modelLibrary()}${stages.map(([title,ta,en,a,b])=>`<details ${pathOrder.slice(a,b).some(i=>!done.has(topics[i]))?'open':''}><summary>${title}</summary><p>${tamil?ta:en}</p>${pathOrder.slice(a,b).map(i=>`<div class="unit"><button data-study="${esc(topics[i])}">${esc(topics[i])}</button><button class="guide-unit" data-topic="${esc(topics[i])}" aria-label="Guide me · ${esc(topics[i])}">${tamil?'வழிகாட்டு':'Guide me'} →</button><label><input type="checkbox" data-done="${esc(topics[i])}" ${done.has(topics[i])?'checked':''}> ${tamil?'முடித்தேன்':'Completed'}</label></div>`).join('')}</details>`).join('')}<h3>Advanced labs</h3><p>Use a new scene or a copy for practice.</p>${labs.map(l=>`<button data-study="${l}">${l}</button>`).join(" ")}<h3>Start a live lesson</h3></section>`;
}
function formatReply(text){
 const [answer,tip]=text.split('\n\nAI tip · English\n');
 const main=/^1[.] /.test(answer)?'<ol>'+answer.split(/\n(?=\d+[.] )/).map(x=>'<li>'+esc(x.replace(/^\d+[.] /,''))+'</li>').join('')+'</ol>':esc(answer);
 return main+(tip?'<aside class="model-note"><strong>Qwen3 · AI tip</strong><br>'+esc(tip)+'</aside>':'');
}
function focusedPlan(t,i){
 const j=t.step||0, row=t.plan[j];
 return `<div class="plan-focus"><small>${tamil?'படி':'STEP'} ${j+1} / ${t.plan.length}</small>
 <p aria-live="polite">${esc(row.text)}</p>
 <div class="shape-controls"><button data-jump="${i}" data-to="${j-1}" ${j===0?'disabled':''}>← ${tamil?'பின்':'Back'}</button>
 <button data-jump="${i}" data-to="${j+1}" ${j===t.plan.length-1?'disabled':''}>${tamil?'அடுத்து':'Next'} →</button></div></div>`;
}
function tutorView(){
 const liveLabs=window.rookLiveLabs||[];
 page.innerHTML=`<section class="academy thread"><div class="thread-body"><div class="eyebrow">ROOK VISION / OFFLINE TUTOR</div>
 <h2>${tamil?'Blender கற்றுக்கொள்ளலாம்':'Learn Blender by doing'}</h2>
 <p>${tamil?'தமிழில் வழிகாட்டல் • ஆங்கிலத்தில் கையேடு':'Guided lessons and searchable English references'} · <button data-nav="learn">Learning path ↗</button></p>
 ${threads.map((t,i)=>`<article><div class="user-bubble">${esc(t.q)}</div><div class="answer-tag">${icon("home",16)} ${esc(t.engine)}</div><h3>${esc(t.project||t.topic||t.lab||t.refs?.[0]?.title||'Blender')}</h3>${t.spin?spinCard(true):previewPlan(t)}${t.study?`<button class="study-link" data-study-key="${esc(t.study)}"><img src="/studies/${esc(t.study)}.png" alt=""><span><b>3D Model Library</b><small>${tamil?"சுழற்றிப் பார்த்து ஒவ்வொரு படியாகச் செய்யுங்கள்":"Open the interactive model and steps"}</small></span><b>↗</b></button>`:""}${t.plan?.length?focusedPlan(t,i)+`<details class="sources"><summary>${tamil?'அளவுகள் மற்றும் படிகள்':'Dimensions and steps'} · ${t.plan.length}</summary><div class="reply">${formatReply(t.text)}</div></details>`:`<div class="reply">${formatReply(t.text)}</div>`}
 ${t.blockout?'<aside class="model-note">'+(tamil?'முதலில் Blender-ல் Object Mode தேர்வு செய்யவும். காலி இடத்தில் Shift + Right Click செய்து 3D cursor வைக்கவும். வழிகாட்டியைத் தொடங்கும்போது அந்த இடம் பதிவாகும். Add part ஒருமுறை அழுத்தினால் அடுத்த படி தானாக வரும். சரிபார்க்கும் படிகளில் Next அழுத்தவும்.':'Before starting, switch to Object Mode in Blender. Shift + right-click an empty spot to place the 3D cursor. The guide uses this starting point for the whole rough model. Click Add part once. The guide advances automatically. Use Next for review steps.')+'</aside>':''}
 ${t.plan?.length?`<button class="guide-unit" data-project="${i}">${tamil?'Blender-ல் வழிகாட்டு':'Guide me in Blender'} →</button><small class="project-status" role="status"></small>`:''}
 ${!t.study&&!t.spin&&!t.blockout&&t.project&&!t.plan?.some(s=>s.part)?'<aside class="model-note">ROOK → Add study model · Mug, Bottle, Chair, Crate<br>ROOK → Inspect active mesh · '+(tamil?'வடிவத்தைச் சரிபார்க்கவும்':'Check topology and scale')+'</aside>':''}
 ${t.topic||liveLabs.includes(t.lab)?`<button data-topic="${esc(t.topic||t.lab)}">Start guided steps →</button>`:''}
 ${t.lab&&!liveLabs.includes(t.lab)?`<p>Blender → ROOK → ${esc(t.lab)}</p>`:''}
 ${t.refs?.length?`<details class="sources"><summary>${t.refs.length} ${tamil?"ஆதாரங்கள்":"references"}</summary>${(t.refs||[]).map(r=>`<details data-doc="${r.id}"><summary>${esc(r.source)} · ${esc(r.title)}</summary><small>${esc(r.path)}</small><pre>${esc(r.text)}</pre></details>`).join('')}</details>`:''}
 ${i===threads.length-1&&t.topic?'<button data-study="more">More detail</button> <button data-study="next">Next lesson →</button>':''}</article>`).join('')}
 ${!threads.length?'<button data-study="How do I model a ceramic mug?">Ceramic mug</button> <button data-study="Why is my bevel uneven?">Fix a bevel</button> <button data-study="How do I improve edge flow?">Edge flow</button> <button data-study="Navigation">Start from basics</button> <button data-study="Cloth simulation">Cloth simulation</button> <button data-study="bpy.ops.mesh">Python API</button>':''}
 </div>${promptBox()}</section>`;
}
async function study(q,modelPlan=false,blockoutOnly=false){
 if(busy||!q)return;
 const lang=tamil,id=++serial,prev=threads.at(-1)?.context||'';
 const turns=threads.slice(-2).map(t=>({q:t.q.slice(0,250),text:t.text.slice(0,350)}));
 busy=true;history.push(q);threads.push({q,text:tamil?'உள்ளூர் குறிப்புகளைப் பார்க்கிறேன்…':'Checking Blender notes and your scene…',engine:model?.generation||'Offline'});
 route('tutor');const body=page.querySelector('.thread-body');body.scrollTop=body.scrollHeight;
 try{
  const r=await post({action:'tutor',question:q,previous:prev,tamil,turns,model_plan:modelPlan,blockout_only:blockoutOnly});
  if(!r.ok || !r.text)throw Error('This server cannot answer tutor questions. Open Start_Blender_Offline.bat and use the new tab.');
  if(id===serial)threads[threads.length-1]={q,...r,language:r.language??lang};
 }catch(e){if(id===serial)threads[threads.length-1]={q,text:e.message,engine:'Offline'};}
 finally{busy=false;if(view==='tutor'){render();page.querySelector('article:last-of-type')?.scrollIntoView({block:'start'});$('prompt').focus({preventScroll:true})}update()}
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.classList.contains('new-chat')){threads=[];serial++}
 if(b.dataset.study)study(b.dataset.study);
 if(b.dataset.starter)study(b.dataset.starter,true,true);
 if(b.hasAttribute('data-jump')&&!b.disabled){
  const i=Number(b.dataset.jump),t=threads[i];t.step=Number(b.dataset.to);
  const block=b.closest('.plan-focus');block.outerHTML=focusedPlan(t,i)
 }
 if(b.hasAttribute('data-project'))startProject(b);
 if(b.hasAttribute('data-finish')){
   const done=completed();done.add(b.dataset.finish);
   prefs.set('completed',[...done].join('|'));route('learn');
 }

});
page.addEventListener('change',e=>{
 const t=e.target.dataset.done;if(!t)return;
 const done=completed();if(e.target.checked)done.add(t);else done.delete(t);
 prefs.set('completed',[...done].join('|'));page.querySelector('progress').value=done.size;
 page.querySelector('.academy h2').textContent='Blender • '+done.size+' / 22';
});
page.addEventListener('toggle',async e=>{
 const el=e.target;if(!el.open||!el.dataset.doc||el.dataset.loaded)return;
 try{const r=await post({action:'read',id:el.dataset.doc});el.querySelector('pre').textContent=r.body;el.dataset.loaded='1'}catch(err){el.querySelector('pre').textContent=err.message}
},true);

async function startProject(button){
 const entry=threads[Number(button.dataset.project)];
 if(!entry?.plan||busy)return;
 const status=button.nextElementSibling;
 button.disabled=true;
 try{
  const r=await post(entry.study?{action:'study_steps',study:entry.study,tamil:entry.language??tamil}:{action:'guide_project',project:entry.project||entry.q,plan:entry.plan,tamil:entry.language??tamil});
  if(!r.ok){status.textContent=r.message;return}
  question=entry.q;offline=null;notice=r.message;error=false;
  state=await get('/api/state');route('workspace');
 }catch(e){status.textContent=e.message}
 finally{button.disabled=false}
}
