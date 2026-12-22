const vm = require("vm"), fs = require("fs"), assert = require("node:assert");
const controls = {}, listeners = {}, values = new Map();
const page = {
  addEventListener(key,handler){listeners[key]=handler},
  querySelector(selector){return controls[selector] ||= {}}, innerHTML:''
};
const c = {
  tamil:false, names:{}, window:{}, document:page, page,
  topics:Array.from({length:22},(_,i)=>'Topic '+i),
  prefs:{get:k=>values.get(k)||'',set:(k,v)=>values.set(k,v)},
  icon:()=>'', promptBox:()=>'', esc:v=>String(v).replaceAll('<','&lt;')
};
vm.createContext(c);
vm.runInContext(fs.readFileSync('frontend/dist/tutor.js','utf8'),c);
for(const ta of [true,false]){
  c.tamil=ta;
  const library=c.pathCards();
  assert(library.includes('data-study="Wine glass"'));
  assert(library.includes('/wine-glass.png'));
  vm.runInContext('threads=[{q:"wine glass",project:"Wine glass",engine:"ROOK",text:"Trace",spin:true}];tutorView()',c);
  assert(page.innerHTML.includes('Spin 360°'));
  assert(!page.innerHTML.includes('Add study model'));
  assert.equal((library.match(/data-starter=/g)||[]).length,15);
  assert.equal((library.match(/data-done=/g)||[]).length,22);
  assert.equal((library.match(/data-topic=/g)||[]).length,22);
  for (const checked of [true,true,false]) {
    listeners.change({target:{dataset:{done:c.topics[0]},checked}});
    assert.equal(values.get('completed'),checked ? c.topics[0] : '');
    assert.equal(controls.progress.value,Number(checked));
    assert(controls['.academy h2'].textContent.endsWith(Number(checked)+' / 22'));
  }
  vm.runInContext('threads=[{q:"demo",project:"demo",engine:"template",text:"1. test",blockout:true,plan:[{part:{name:"<unsafe>",pos:[0,0,0],size:[5,8,5],shape:"cone"}}]}];tutorView()',c);
  assert.equal((page.innerHTML.match(/<svg /g)||[]).length,2);
  const hint=page.innerHTML.indexOf('3D cursor');
  assert(hint>=0 && hint<page.innerHTML.indexOf('data-project="0"'));
  assert(!page.innerHTML.includes('<unsafe>'));
  assert(!page.innerHTML.includes('NaN'));
  assert(page.innerHTML.includes('data-project="0"'));
}
console.log('PASS UI English and Tamil / 15 starters / 22 separate lesson and completion controls / front and side SVG / escaped names');
