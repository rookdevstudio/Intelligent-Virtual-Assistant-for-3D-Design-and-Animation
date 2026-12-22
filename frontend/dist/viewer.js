'use strict';
const restMatrix=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
// Upload the evaluated Blender draw ranges once. Redraw only when a view changes.
class StudyViewer extends HTMLElement {
 async connectedCallback(){
  this.innerHTML='<canvas tabindex="0" aria-label="Orbit with arrow keys or drag. Zoom with plus and minus."></canvas>';
  const canvas=this.firstChild;
  this.cancel=new AbortController();
  this.frame=0;
  this.speed=1;
  this.reset();
  try{
   const gl=canvas.getContext('webgl',{alpha:true,antialias:true});
   if(!gl) throw Error('WebGL unavailable');
   this.gl=gl;
   const [model,shapes]=await Promise.all([this.dataset.key,'shapes'].map(async key=>{
    const response=await fetch('/studies/'+key+'.bin',{signal:this.cancel.signal});
    if(!response.ok)throw Error('Missing mesh');
    return response.arrayBuffer();
   }));
   const bytes=new ArrayBuffer(model.byteLength+shapes.byteLength);
   if(this.hasAttribute('data-motion')){
    const r=await fetch('/studies/'+this.dataset.key+'.motion.json',{signal:this.cancel.signal});
    if(!r.ok)throw Error('Missing motion');
    this.motion=await r.json();
   }
   new Uint8Array(bytes).set(new Uint8Array(model));
   new Uint8Array(bytes).set(new Uint8Array(shapes),model.byteLength);
   if(!this.isConnected)return;
   const program=gl.createProgram();
   const shader=(type,src)=>{
    const sh=gl.createShader(type);
    gl.shaderSource(sh,src);
    gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    gl.attachShader(program,sh);
    gl.deleteShader(sh);
   };
   shader(gl.VERTEX_SHADER,`
    attribute vec3 point, normal;
    uniform vec3 center, scale;
    uniform mat3 basis;
    uniform mat4 pose;
    varying vec3 N;
    void main(){
      mat3 m=mat3(pose);
      N=basis*mat3(cross(m[1],m[2]),cross(m[2],m[0]),cross(m[0],m[1]))*normal;
      gl_Position=vec4((basis*((pose*vec4(point,1.)).xyz-center))*scale,1.);
    }`);
   shader(gl.FRAGMENT_SHADER,`
    precision highp float;
    varying vec3 N;
    uniform vec3 color;
    uniform vec2 finish;
    void main(){
      vec3 n=normalize(N);
      vec3 light=normalize(vec3(-.6,.82,-.78));
      vec3 eye=vec3(0.,0.,-1.);
      float diff=max(dot(n,light),0.);
      float gloss=pow(max(dot(n,normalize(light+eye)),0.),mix(85.,10.,finish.y));
      float edge=pow(1.-abs(n.z),3.)*max(n.y+.45,0.);
      float strip=pow(max(0.,dot(n,normalize(vec3(.74,.28,-.61)))),12.);
      vec3 base=color*(.35+.22*n.y+diff*.94);
      vec3 reflection=mix(vec3(.55),color*1.45,finish.x);
      vec3 result=base+reflection*(gloss*.84+strip*.42+edge*.51)*(1.-finish.y);
      gl_FragColor=vec4(pow(max(result,vec3(0.)),vec3(.4545)),1.);
    }`);
   gl.linkProgram(program);
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
   gl.useProgram(program);
   this.uniform=name=>gl.getUniformLocation(program,name);
   gl.enable(gl.DEPTH_TEST);
   this.ranges=[];
   const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x);
   const raw=new DataView(bytes);
   for(let offset=0;offset<bytes.byteLength;){
    const stage=raw.getUint16(offset,true),last=raw.getUint16(offset+2,true),count=raw.getUint32(offset+4,true);
    const mat=new Float32Array(bytes,offset+8,5);
    offset+=28;
    const data=new Float32Array(bytes,offset,count*6);
    const min=[Infinity,Infinity,Infinity],max=min.map(x=>-x);
    if(stage<100)for(let j=0;j<data.length;j+=6)for(let k=0;k<3;k++){
     min[k]=Math.min(min[k],data[j+k]);max[k]=Math.max(max[k],data[j+k]);
     lo[k]=Math.min(lo[k],data[j+k]);hi[k]=Math.max(hi[k],data[j+k]);
    }
    this.ranges.push({offset,stage,last,count,mat,min,max});
    offset+=count*24;
   }
   this.size=Math.max(...hi.map((x,k)=>x-lo[k]));
   this.center=hi.map((x,i)=>(x+lo[i])/2);
   gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
   gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW);
   this.point=gl.getAttribLocation(program,'point');
   this.normal=gl.getAttribLocation(program,'normal');
   gl.enableVertexAttribArray(this.point);gl.enableVertexAttribArray(this.normal);
   this.resize=new ResizeObserver(()=>this.draw());this.resize.observe(canvas);
   let last;
   canvas.onpointerdown=e=>{last=e;canvas.setPointerCapture(e.pointerId)};
   canvas.onpointermove=e=>{
    if(!last||!canvas.hasPointerCapture(e.pointerId))return;
    this.move((last.clientX-e.clientX)*.011,(e.clientY-last.clientY)*.011);last=e;
   };
   canvas.onwheel=e=>{e.preventDefault();this.move(0,0,Math.sign(-e.deltaY)*.12)};
   canvas.onkeydown=e=>{
    const key={ArrowLeft:[-.2,0],ArrowRight:[.2,0],ArrowUp:[0,.2],ArrowDown:[0,-.2],'+':[0,0,.15],'-':[0,0,-.15]}[e.key];
    if(key){e.preventDefault();this.move(...key)}
   };
   canvas.addEventListener('webglcontextlost',()=>{if(this.isConnected)this.fallback()});
   this.draw();
   this.dataset.ready='true';
   this.motionUI();
  }catch(error){if(this.isConnected)this.fallback()}
 }
 fallback(){
  this.pauseMotion();
  this.resize?.disconnect();
  this.innerHTML='<img src="/studies/'+this.dataset.key+'.png" alt="Rendered reference">';
  this.dataset.ready='fallback';
  this.parentElement.querySelector('.orbit-note').textContent=tamil?'3D காட்சி கிடைக்கவில்லை • முழு வடிவம்':'3D unavailable · showing full render';
  this.parentElement.querySelector('.views').hidden=true;
 }
 disconnectedCallback(){
  this.pauseMotion();
  this.cancel?.abort();this.resize?.disconnect();
  this.gl?.getExtension('WEBGL_lose_context')?.loseContext();
 }
 motionUI(){
  const panel=this.parentElement?.querySelector('.motion-panel');
  if(!panel||!this.motion)return;
  const play=panel.querySelector('[data-play]');
  play.disabled=this.dataset.ready!=='true';
  play.textContent=this.playing?(tamil?'இடைநிறுத்து':'Pause'):(tamil?'இயக்கு':'Play');
  panel.querySelector('input').value=this.frame;
  panel.querySelector('output').textContent=(this.frame+1)+' / '+this.motion.frames;
 }
 pauseMotion(){
  this.playing=false;
  cancelAnimationFrame(this.animation);
  this.motionUI();
 }
 clearMotion(){
  this.pauseMotion();
  this.preview=false;
  this.frame=0;
  this.motionUI();
  this.draw();
 }
 seek(frame){
  if(!this.motion)return;
  this.preview=true;
  this.frame=frame;
  this.draw();this.motionUI();
 }
 playMotion(){
  if(!this.motion||this.playing)return;
  this.playing=true;
  const first=this.frame, start=performance.now();
  this.seek(first);
  const tick=now=>{
   if(!this.playing||!this.isConnected)return;
   const next=(first+Math.floor(Math.max(0,now-start)*this.motion.fps*this.speed/1000))%this.motion.frames;
   if(next!==this.frame)this.seek(next);
   this.animation=requestAnimationFrame(tick);
  };
  this.animation=requestAnimationFrame(tick);
 }
 reset(){
  this.az=.43;this.el=this.dataset.key==='lamp'?.18:.33;this.zoom=1;this.draw()
 }
 move(x,y,z=0){
  this.az+=x;this.el=Math.max(-1.57,Math.min(1.57,this.el+y));
  this.zoom=Math.min(3.6,Math.max(.6,this.zoom+z));this.draw();
 }
 draw(){
  if(!this.size||!this.isConnected||this.dataset.ready==='fallback')return;
  const gl=this.gl,c=gl.canvas,d=Math.min(devicePixelRatio,2);
  const w=Math.round(c.clientWidth*d),h=Math.round(c.clientHeight*d);
  if(!w||!h)return;
  if(c.width!==w||c.height!==h){c.width=w;c.height=h}
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const sa=Math.sin(this.az),ca=Math.cos(this.az),se=Math.sin(this.el),ce=Math.cos(this.el);
  gl.uniformMatrix3fv(this.uniform('basis'),false,[ca,-sa*se,-sa*ce,sa,ca*se,ca*ce,0,ce,-se]);
  const step=Number(this.dataset.stage);
  let size=step>=100?(step===102?3.25:2.78):this.size;
  let center=step>=100?[0,0,0]:this.center;
  if(step<99){
   const active=this.ranges.filter(r=>r.stage<=step&&r.last>=step);
   const lo=[0,1,2].map(k=>Math.min(...active.map(r=>r.min[k])));
   const hi=[0,1,2].map(k=>Math.max(...active.map(r=>r.max[k])));
   center=hi.map((v,k)=>(v+lo[k])/2);
   size=Math.max(...hi.map((v,k)=>v-lo[k]));
  }
  const moving=this.preview&&this.motion&&step===99;
  if(moving){size=this.motion.size;center=this.motion.center}
  const mag=1.53*Math.min(w,h)*this.zoom/size;
  gl.uniform3fv(this.uniform('center'),center);
  gl.uniform3f(this.uniform('scale'),mag/w,mag/h,.85/size);
  const clay=step<({mug:6,bottle:7}[this.dataset.key]||0);
  let index=-1;
  for(const {offset,stage,last,count,mat} of this.ranges){
   index++;
   if(step<stage||step>last)continue;
   const pose=moving?this.motion.tracks[index]?.[this.frame]:null;
   gl.uniformMatrix4fv(this.uniform('pose'),false,pose||restMatrix);
   gl.uniform3fv(this.uniform('color'),this.motion?[.55,.55,.55]:clay?[.47,.52,.56]:mat.subarray(0,3));
   gl.uniform2fv(this.uniform('finish'),clay?[0,.48]:mat.subarray(3));
   gl.vertexAttribPointer(this.point,3,gl.FLOAT,false,24,offset);
   gl.vertexAttribPointer(this.normal,3,gl.FLOAT,false,24,offset+12);
   gl.drawArrays(gl.TRIANGLES,0,count);
  }
 }
}
customElements.define('study-viewer',StudyViewer);
