'use strict';
const glyphs={
library:'M12 2l9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5M12 12v10M7 5l9 5',
home:'M12 2l2.6 7.4L22 12l-7.4 2.6L12 22l-2.6-7.4L2 12l7.4-2.6Z',
tutor:'M5 4h14a2 2 0 012 2v10a2 2 0 01-2 2H9l-6 4V6a2 2 0 012-2Z M7 9h10M7 13h6',
workspace:'M2 4h20v14H2zM7 22h10M12 18v4M8 4v14',
brain:'M12 3l8 4v10l-8 4-8-4V7zM4 7l8 5 8-5M12 12v9M8 5l8 5',
learn:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
history:'M3 11a9 9 0 119 10 9 9 0 01-8-4M3 5v6h6M12 7v5l3 2',
models:'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
settings:'M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11M8 4h4v4H8zM14 10h4v4h-4zM6 16h4v4H6z',
cube:'M12 2l9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5M12 12v10',
surface:'M21 12a9 9 0 11-18 0 9 9 0 0118 0ZM7 10q1-3 4-3M6 18q11-1 12-12',
motion:'M8 12l6-8 6 8-6 8zM2 8h4M1 12h4M2 16h4',
sun:'M17 12a5 5 0 11-10 0 5 5 0 0110 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
camera:'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 11-8 0 4 4 0 018 0',
fix:'M14 4a6 6 0 00-5 8L3 18l3 3 6-6a6 6 0 008-7l-4 4-4-4 4-4Z',
send:'M12 20V4M5 11l7-7 7 7',menu:'M3 4h18v16H3zM9 4v16',
logo:'M3 20V4h4v3h3V4h4v3h3V4h4v6l-4 3v4H7v-4l-4-3zM5 21h14',
plus:'M12 4v16M4 12h16'
};
function icon(name,size=19){
 return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${glyphs[name]}"/></svg>`
}
function setupChrome(){
 document.querySelectorAll('.sidebar nav button').forEach(b=>{
  b.title=b.querySelector('span').textContent;b.setAttribute('aria-label',b.title);
  b.querySelector('i').outerHTML=icon(b.dataset.nav);
 });
 const brand=document.querySelector('.logo-mark');
 brand.outerHTML=`<div class="rook-mark"><img src="/neon-rook.png" alt="ROOK"></div>`;
 document.querySelector('.new-chat').innerHTML=icon('plus',18)+'<span>New chat</span>';
 document.querySelector('.new-chat').setAttribute('aria-label','New chat');
 document.querySelector('.engine-icon').innerHTML=icon('models');
 $('collapse').innerHTML=icon('menu');$('collapse').title='Toggle sidebar';
}
// A continuous torus knot with an orthogonal tube frame. No external assets.
class RookKnot extends HTMLElement {
 connectedCallback(){
  const canvas=document.createElement('canvas');
  this.replaceChildren(canvas);
  canvas.width=600;canvas.height=400;
  canvas.style.cssText='width:100%;height:100%;display:block;cursor:pointer';
  const ctx=canvas.getContext('2d');
  if(!ctx)return;
  ctx.scale(2,2);
  const {sin,cos,PI}=Math, N=96,M=14;
  const center=a=>[(59+23*cos(3*a))*cos(2*a),(59+23*cos(3*a))*sin(2*a),27*sin(3*a)];
  const unit=v=>v.map(x=>x/Math.hypot(...v));
  const points=[];
  for(let i=0;i<N;i++){
   const a=2*PI*i/N,c=center(a),q=center(a+.0001);
   const [x,y,z]=unit(q.map((v,k)=>v-c[k])),[u,v]=unit([-y,x]);
   for(let j=0;j<M;j++){
    const b=j*2*PI/M,r=13*cos(b),h=13*sin(b);
    points.push([c[0]+u*r-z*v*h,c[1]+v*r+z*u*h,c[2]+(x*v-y*u)*h]);
   }
  }
  const quads=[];
  for(let i=0;i<N;i++)for(let j=0;j<M;j++){
   let k=i*M,l=(i+1)%N*M,t=(j+1)%M;
   quads.push([k+j,k+t,l+t,l+j]);
  }
  let last=-100,angle=.1,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const paint=()=>{
   const a=angle,b=.66+.32*sin(a*.71);
   const proj=points.map(([x,y,z])=>{
    const X=x*cos(a)-y*sin(a),Y=x*sin(a)+y*cos(a);
    const Z=Y*sin(b)+z*cos(b),k=365/(400-Z);
    return [150+X*k,99+(Y*cos(b)-z*sin(b))*k,Z];
   });
   ctx.clearRect(0,0,300,200);
   ctx.fillStyle='rgba(95,166,158,.24)';
   for(let i=6;i<300;i+=13)for(let j=6;j<200;j+=13)ctx.fillRect(i,j,1.15,1.15);
   const faces=[];
   for(const ids of quads){
    const [p,q,r,s]=ids.map(i=>proj[i]);
    const x=q[0]-p[0],y=q[1]-p[1],z=q[2]-p[2],u=s[0]-p[0],v=s[1]-p[1],w=s[2]-p[2];
    const nz=x*v-y*u;if(nz<=0)continue;
    const nx=y*w-z*v,ny=z*u-x*w;
    const light=Math.max(0,(-.42*nx-.64*ny+.64*nz)/Math.hypot(nx,ny,nz));
    faces.push([(p[2]+q[2]+r[2]+s[2])/4,light,p,q,r,s]);
   }
   faces.sort((a,b)=>a[0]-b[0]);
   ctx.lineJoin='round';ctx.lineWidth=.55;
   for(const [depth,l,p,q,r,s] of faces){
    ctx.beginPath();ctx.moveTo(p[0],p[1]);for(const t of [q,r,s])ctx.lineTo(t[0],t[1]);ctx.closePath();
    ctx.fillStyle='hsl('+(178-24*l)+' 74% '+(18+43*l+depth*.09)+'%)';
    ctx.fill();ctx.strokeStyle='rgba(6,59,59,.68)';ctx.stroke();
   }
  };
  const loop=now=>{
   if(!this.isConnected)return;
   if(!document.hidden&&canvas.offsetWidth&&now-last>40){
    angle+=Math.min(65,now-last)*.00052;last=now;paint();
   }
   if(!paused)this.frame=requestAnimationFrame(loop);
  };
  const toggle=()=>{paused=!paused;this.setAttribute('aria-pressed',String(paused));if(paused)cancelAnimationFrame(this.frame);else this.frame=requestAnimationFrame(loop)};
  this.onclick=toggle;this.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();toggle()}};
  this.setAttribute('aria-pressed',String(paused));paint();if(!paused)this.frame=requestAnimationFrame(loop);
 }
 disconnectedCallback(){cancelAnimationFrame(this.frame)}
}
customElements.define('rook-knot',RookKnot);
const mesh='<rook-knot class="mesh-art" role="button" tabindex="0" aria-label="Pause 3D rotation" title="Pause or resume 3D rotation"></rook-knot>';
function scenePanel(packet,live){
 const g=packet?.guidance?.[tamil?'ta':'en'], w=packet?.workflow;
 const lesson=w?.topic&&w.kind!=='done';
 if(!live||!g)return '<div class="empty-coach">'+icon('cube',20)+'<span>'+(live?'Restart Blender with Start_Blender_Offline.bat to enable live tips.':tamil?'நேரடி உதவிக்கு Start_Blender_Offline.bat திறக்கவும்.':'Launch Start_Blender_Offline.bat for guidance on your selection.')+'</span><button data-action="connect">'+(tamil?'இணைப்பு':'Setup')+'</button></div>';
 const key=lesson?w.blocker||w.shortcut||w.where:g.key;
 const tool=(packet.state.tool||'').split('.').pop().replaceAll('_',' ');
 const keys=key.split(/\s+→\s+/).map(k=>'<kbd>'+esc(k)+'</kbd>').join('<span>→</span>');
 return `<div class="coach-line"><span class="coach-live"><i></i> ${tamil?'இப்போது':'LIVE SCENE'}</span><b>${esc(g.now)}</b><span class="coach-tool">${esc(tool)}</span>${packet.state.recent?`<span class="coach-tool">${tamil?"கடைசி செயல்":"Last action"} · ${esc(packet.state.recent)}</span>`:""}<button data-nav="workspace">${tamil?'விவரம்':'Workspace'} ↗</button></div>
 <div class="coach-detail ${(g.warn&&!lesson)||w?.blocker?'caution':''}"><div class="coach-copy"><div class="coach-caption">${lesson?esc(w.topic)+' · '+(w.index+1)+' / '+w.total:(tamil?'பரிந்துரை':'Suggested action')+' · '+esc(g.goal)}</div><p>${esc(lesson?w.text:g.step)}</p>
 <small>${esc(lesson?w.blocker||(w.assist?(w.assist.startsWith('Add part')?'Blender → ':'Blender → Do this step · ')+w.assist:w.where):g.check)}</small></div><div class="coach-keys">${keys}</div></div>`;
}
function welcome(){
 const n=new Set(prefs.get('completed','').split('|').filter(Boolean)).size;
 const symbols=['cube','surface','motion','sun','camera','fix'];
 const prompts=['Move, scale & edit','Color & texture','Set keyframes','Set up lights','Export a still','Find missing objects'];
 return `<div class="desk page-enter">
 <section class="intro"><div><div class="overline">BLENDER STUDIO</div><h1>${tamil?'இன்று என்ன உருவாக்கலாம்?':'What will you <em>create?</em>'}</h1><p>${tamil?'Blender பற்றி கேளுங்க அல்லது ஒரு பாடத்தைத் தேர்வு செய்யுங்க.':'Ask a Blender question or follow a lesson in your scene.'}</p></div>${mesh}</section>
 <section class="scene-coach" id="scene-coach" aria-label="Blender live guide"></section>
 ${promptBox()}
 <button class="study-link" data-study-key=""><img src="/studies/mug.png" alt=""><span><b>3D Model Library</b><small>${tamil?"10 பொருட்கள் · சுழற்றிப் பார்த்துப் பழகுங்கள்":"10 editable models · Rotate and learn step by step"}</small></span><b>→</b></button>
 <div class="desk-label"><h2>${tamil?'பயிற்சிகள்':'Quick lessons'}</h2><button data-nav="learn">${tamil?'அனைத்தும்':'View all 22'} ↗</button></div>
 <div class="tiles">${quick.map((a,i)=>`<button data-topic="${esc(a[2])}"><span class="tile-icon">${icon(symbols[i],21)}</span><span><b>${a[0]}</b><small>${prompts[i]}</small></span></button>`).join('')}</div>
 <button class="course-link" data-nav="learn">${icon('learn',23)}<span><b>${tamil?'பாட வரிசை':'Learning path'}</b><small>${tamil?'அடிப்படை முதல் மேம்பட்ட பயிற்சி வரை':'Foundations to advanced labs'}</small></span><progress value="${n}" max="22"></progress><span>${n} / 22</span>→</button>
 ${history.length?`<div class="desk-label"><h2>Recent questions</h2><button data-nav="history">History ↗</button></div>${history.slice(-3).reverse().map(q=>`<button class="recent-q" data-question="${esc(q)}">${icon('history',16)}${esc(q)}</button>`).join('')}`:''}
 </div>`
}
