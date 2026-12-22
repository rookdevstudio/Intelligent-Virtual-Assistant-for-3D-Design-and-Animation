'use strict';
// Keep the timer tied to a lesson step. Server polls may replace the entire card.
(()=>{
 const idle=15000, boxes=new Map();
 let since=performance.now(), identity='', preferred=null, target=null, ghost=null;
 const xyz=(arr,k=1)=>arr.map((v,i)=>'XYZ'[i]+' '+Number((v*k).toFixed(4))).join('  ');
 function info(row){
  if(!row)return '';
  if(row.guide_tip)return row.guide_tip;
  if(row.dimensions_cm)return xyz(row.dimensions_cm)+' cm';
  if(row.location_cm)return xyz(row.location_cm)+' cm';
  if(row.bevel_cm)return 'Bevel '+row.bevel_cm+' cm · 4 segments';
  if(row.radii_cm)return row.radii_cm.join(' / ')+' cm';
  return row.keys||'';
 }
 function hide(){
  target?.classList.remove('guided-target');
  target=null;ghost?.remove();ghost=null;
 }
 function reset(){since=performance.now();hide()}
 function cue(el,label){
  const r=el.getBoundingClientRect(),x=r.left+r.width*.68,y=r.top+r.height*.54;
  if(!el.contains(document.elementFromPoint(x,y))){hide();return}
  if(target!==el){
   hide();target=el;target.classList.add('guided-target');
   ghost=document.createElement('div');
   ghost.className='coffee-pointer guide-ghost';
   ghost.setAttribute('aria-hidden','true');
   ghost.innerHTML='<span></span><svg width="30" height="34" viewBox="0 0 30 34"><path d="M2 2L25 18L15 19L20 29L14 32L9 21L3 28Z" fill="#ffce60" stroke="#231a0d" stroke-width="1.8" stroke-linejoin="round"/></svg>';
   document.body.append(ghost)
  }
  ghost.firstElementChild.textContent=label;
  ghost.style.left=x+'px';ghost.style.top=y+'px';
  ghost.classList.toggle('flip',x>innerWidth/2);
  ghost.classList.toggle('below',y<85)
 }
 function register(card,key,tip,instruction,anchor){
  if(!card||!instruction)return;
  let bar=card.querySelector('.guide-aid');
  const live=state.connected&&(view==='workspace'||view==='home'||
    view==='library'&&state.packet?.workflow?.study===selectedStudy);
  const id=JSON.stringify([view,key,tamil,tip,instruction,live]);
  if(bar&&bar.dataset.id!==id){bar.remove();bar=null}
  if(!bar){
   bar=document.createElement('div');bar.className='guide-aid';
   bar.dataset.id=id;
   const help=document.createElement('button'),demo=document.createElement('button'),extra=document.createElement('div');
   help.type=demo.type='button';
   help.textContent=L('Step details','படி விவரம்');
   demo.textContent=L('Show me','காட்டவும்');
   help.setAttribute('aria-expanded','false');
   extra.hidden=true;
   const strong=document.createElement('strong');
   strong.textContent=tip;
   extra.append(strong);
   for(const s of instruction.split(/(?<=[.!?])\s+/)){
    const line=document.createElement('div');line.textContent=s;extra.append(line)
   }
   help.onclick=()=>{extra.hidden=!extra.hidden;help.setAttribute('aria-expanded',String(!extra.hidden))};
   demo.onclick=()=>{
    tick();
    preferred=card.querySelector('.guide-aid');
    since=performance.now()-idle;
    tick()
   };
   bar.append(help,demo);
   if(live){
    const show=document.createElement('button');
    show.type='button';show.dataset.action='hint';
    show.textContent=L('Show in Blender','Blender-ல் காட்டு');
    bar.append(show)
   }
   bar.append(extra);
   if(anchor)anchor.before(bar);else card.append(bar)
   bar.addEventListener('focusin',()=>preferred=bar)
  }
  boxes.set(bar,{id,tip:tip&&tip.length<=55?tip:L('Open step details','படி விவரத்தைப் பாருங்கள்')})
 }
 function cards(){
  boxes.clear();
  const q=sel=>page.querySelector(sel);
  if(view==='library'&&selectedStudy!=='coffee'&&q('.steps-box')){
   const row=catalogue[selectedStudy].steps[studyIndex];
   register(q('.steps-box'),[selectedStudy,studyIndex],info(row)||q('#key-guide').textContent,q('#step-body').textContent,q('.study-nav'))
  }else if(view==='tutor'){
   page.querySelectorAll('.thread article').forEach((a,i)=>{
    const t=threads[i],j=t?.step||0,row=t?.plan?.[j],part=row?.part;
    if(!t||busy&&i===threads.length-1)return;
    const plan=a.querySelector('.plan-focus');
    const tip=part?part.shape+' · '+xyz(part.size,.1)+' m':info(catalogue?.[t.study]?.steps?.[j])||t.topic||t.lab||t.project;
    const text=part?row.text+' '+L('Offset','இடமாற்றம்')+'  '+xyz(part.pos,.1)+' m':row?.text||t.text;
    register(plan||a,[i,j],tip||'',text,plan?.querySelector('.shape-controls')||a.querySelector(':scope > .reply'))
   })
  }else if(view==='workspace'||view==='home'){
   const v=state.packet?.workflow,card=q('.step-card'),list=q('.offline-steps');
   if(card&&v)register(card,v.index,v.blocker||v.guide_tip||v.shortcut||v.assist||v.where,v.text,card.querySelector('.verify'));
   else if(list)list.querySelectorAll('li').forEach((li,i)=>{
    const step=offline.steps[i];register(li,i,step.where,step.text)
   });
   else {
    const panel=q('.coach-copy');
    if(panel)register(panel,v?.index,v?.guide_tip||q('.coach-keys')?.textContent,panel.querySelector('p')?.textContent)
   }
  }
 }
 function visible(b){
  if(!b||b.disabled)return false;
  const r=b.getBoundingClientRect();
  return r.width>0&&b.contains(document.elementFromPoint(r.left+r.width*.68,r.top+r.height*.54))
 }
 function tick(){
  if(document.hidden||document.querySelector('dialog[open]')||busy){reset();return}
  cards();
  const list=Array.from(boxes.keys());
  const id=JSON.stringify([view,tamil,list.at(-1)?.dataset.id]);
  if(identity!==id){identity=id;preferred=null;reset()}
  if(performance.now()-since<idle)return;
  if(view==='learn'){
   const b=Array.from(page.querySelectorAll('[data-topic]')).find(visible);
   if(b)cue(b,b.dataset.topic);else hide();
   return
  }
  if(view==='tutor')list.reverse();
  const bar=boxes.has(preferred)&&visible(preferred.firstChild)?preferred:list.find(b=>visible(b.firstChild));
  if(!bar){hide();return}
  const card=bar.closest('article,.steps-box,.step-card');
  const action=card?.querySelector('[data-study-key], [data-project], [data-topic], #send-study, [data-finish]');
  const link=bar.querySelector('[data-action="hint"]');
  if(visible(link))cue(link,boxes.get(bar).tip);
  else if(!bar.lastChild.hidden&&visible(action))cue(action,action.textContent.trim().slice(0,42));
  else cue(bar.firstChild,boxes.get(bar).tip)
 }
 for(const name of ['pointerdown','pointermove','keydown','input','wheel','scroll','resize','visibilitychange','click','blur'])
  window.addEventListener(name,reset,{capture:true,passive:true});
 page.addEventListener('pointerover',e=>{
  const host=e.target.closest('article,li');
  if(host)preferred=host.querySelector('.guide-aid')
 });
 setInterval(tick,220);
})();
