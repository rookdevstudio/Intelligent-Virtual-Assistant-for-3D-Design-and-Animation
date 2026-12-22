import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import * as THREE from "three";
import { ArrowRight, BookOpen, Box, BrainCircuit, Check, ChevronDown, ChevronLeft, ChevronRight, CircleHelp, Clock3, Command, Eye, Film, History, Image, Lightbulb, Keyboard, Menu, MessageSquarePlus, Mic, MonitorUp, Moon, Palette, Play, RotateCcw, Search, Send, Settings, SlidersHorizontal, Sparkles, Square, Sun, Volume2, Wifi, X, Zap } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { act, read, type State, type Result } from "./lib/api";

type View = "home" | "workspace" | "brain" | "learn" | "history" | "models" | "settings";
type Theme = "dark" | "light";

const navItems: { id: View; label: string; icon: LucideIcon }[] = [
  { id: "home", label: "AI Assistant", icon: Sparkles },
  { id: "workspace", label: "Live Workspace", icon: MonitorUp },
  { id: "brain", label: "Blender Brain", icon: BrainCircuit },
  { id: "learn", label: "Learning Library", icon: BookOpen },
  { id: "history", label: "Task History", icon: History },
  { id: "models", label: "Model Information", icon: Box },
  { id: "settings", label: "Settings", icon: Settings },
];

const quickActions = [
  { label: "3D Modeling", hint: "Shape anything", icon: Box, color: "blue" },
  { label: "Materials", hint: "Build surfaces", icon: Palette, color: "violet" },
  { label: "Animation", hint: "Bring it to life", icon: Film, color: "pink" },
  { label: "Lighting", hint: "Set the mood", icon: Lightbulb, color: "amber" },
  { label: "Rendering", hint: "Final polish", icon: Image, color: "cyan" },
  { label: "Troubleshoot", hint: "Find a fix", icon: CircleHelp, color: "green" },
];

const blenderShortcuts = [
  ["Navigation", "Orbit view", "Middle Mouse"], ["Navigation", "Pan view", "Shift + Middle Mouse"],
  ["Navigation", "Zoom view", "Mouse Wheel"], ["Navigation", "Frame selected", "Numpad ."],
  ["Navigation", "Front view", "Numpad 1"], ["Navigation", "Side view", "Numpad 3"],
  ["Navigation", "Top view", "Numpad 7"], ["General", "Search commands", "F3"],
  ["General", "Undo", "Ctrl + Z"], ["General", "Redo", "Ctrl + Shift + Z"],
  ["General", "Save file", "Ctrl + Shift + S"], ["General", "Toggle sidebar", "N"],
  ["Selection", "Select all", "A"], ["Selection", "Deselect all", "Alt + A"],
  ["Selection", "Box select", "B"], ["Selection", "Circle select", "C"],
  ["Transform", "Move", "G"], ["Transform", "Rotate", "R"], ["Transform", "Scale", "S"],
  ["Transform", "Constrain X axis", "X"], ["Transform", "Constrain Y axis", "Y"],
  ["Transform", "Constrain Z axis", "Z"], ["Transform", "Apply transforms", "Ctrl + A"],
  ["Modeling", "Edit / Object mode", "Tab"], ["Modeling", "Extrude", "E"],
  ["Modeling", "Inset faces", "I"], ["Modeling", "Bevel", "Ctrl + B"],
  ["Modeling", "Loop cut", "Ctrl + R"], ["Modeling", "Knife", "K"],
  ["Modeling", "Merge", "M"], ["Modeling", "Duplicate", "Shift + D"],
  ["Modeling", "Add object", "Shift + A"], ["Modeling", "Delete", "X"],
  ["Animation", "Insert keyframe", "I"], ["Animation", "Play timeline", "Space"],
  ["Animation", "Jump first frame", "Shift + Left"], ["Animation", "Jump last frame", "Shift + Right"],
  ["Rendering", "Render image", "F12"], ["Rendering", "Render animation", "Ctrl + F12"],
  ["Sculpting", "Brush size", "F"], ["Sculpting", "Brush strength", "Shift + F"],
];

function Logo({ compact = false }: { compact?: boolean }) {
  return (
    <div className="brand-lockup">
      <div className="logo-mark" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>
      {!compact && (
        <div>
          <strong>ROOK</strong>
          <small>VISION AI</small>
        </div>
      )}
    </div>
  );
}

function Orb({ size = 170, low = false }: { size?: number; low?: boolean }) {
  const mountRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const host = mountRef.current;
    if (!host || low || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
    camera.position.z = 3.6;
    let renderer: THREE.WebGLRenderer;
    try { renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true }); } catch { return; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    renderer.setSize(size, size);
    host.appendChild(renderer.domElement);

    const geometry = new THREE.IcosahedronGeometry(1.1, 3);
    const material = new THREE.MeshPhysicalMaterial({
      color: 0x6b5cff,
      emissive: 0x1829a8,
      emissiveIntensity: 0.75,
      roughness: 0.18,
      metalness: 0.15,
      clearcoat: 1,
      transparent: true,
      opacity: 0.94,
      wireframe: false,
    });
    const orb = new THREE.Mesh(geometry, material);
    scene.add(orb);

    const wire = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.14, 2),
      new THREE.MeshBasicMaterial({
        color: 0x8fc8ff,
        wireframe: true,
        transparent: true,
        opacity: 0.14,
      }),
    );
    scene.add(wire);
    const light = new THREE.PointLight(0x8bc5ff, 6, 10);
    light.position.set(-2, 2, 3);
    scene.add(light);
    const rim = new THREE.PointLight(0xa855f7, 5, 8);
    rim.position.set(2, -1, 2);
    scene.add(rim);

    let frame = 0;
    let targetX = 0;
    let targetY = 0;
    const move = (event: PointerEvent) => {
      const rect = host.getBoundingClientRect();
      targetY = ((event.clientX - rect.left) / rect.width - 0.5) * 0.7;
      targetX = ((event.clientY - rect.top) / rect.height - 0.5) * 0.7;
    };
    host.addEventListener("pointermove", move);
    const tick = () => {
      frame = requestAnimationFrame(tick);
      orb.rotation.x += (targetX - orb.rotation.x) * 0.025;
      orb.rotation.y += 0.004 + (targetY - orb.rotation.y) * 0.025;
      wire.rotation.x -= 0.0018;
      wire.rotation.y += 0.003;
      const pulse = 1 + Math.sin(performance.now() * 0.0017) * 0.018;
      orb.scale.setScalar(pulse);
      renderer.render(scene, camera);
    };
    tick();
    return () => {
      cancelAnimationFrame(frame);
      host.removeEventListener("pointermove", move);
      geometry.dispose();
      material.dispose();
      wire.geometry.dispose(); wire.material.dispose();
      renderer.dispose(); renderer.domElement.remove();
    };
  }, [size, low]);

  return (
    <div className="orb-wrap static-orb" style={{ width: size, height: size }}>
      <div className="orb-glow" />
      <div ref={mountRef} className="orb-canvas" />
    </div>
  );
}

function Sidebar({
  view,
  onChange,
  collapsed,
  setCollapsed,
}: {
  view: View;
  onChange: (view: View) => void;
  collapsed: boolean;
  setCollapsed: (value: boolean) => void;
}) {
  return (
    <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
      <div className="sidebar-top">
        <Logo compact={collapsed} />
        <button className="icon-btn faint collapse-btn" onClick={() => setCollapsed(!collapsed)}>
          <Menu size={18} />
        </button>
      </div>
      <button className="new-chat" onClick={() => onChange("home")}>
        <MessageSquarePlus size={17} />
        {!collapsed && <span>New chat</span>}
        {!collapsed && <kbd>AI</kbd>}
      </button>
      <nav>
        <p className="nav-label">{!collapsed && "WORKSPACE"}</p>
        {navItems.slice(0, 5).map((item) => (
          <button
            key={item.id}
            className={view === item.id ? "active" : ""}
            onClick={() => onChange(item.id)}
            title={item.label}
          >
            <item.icon size={18} strokeWidth={1.8} />
            {!collapsed && <span>{item.label}</span>}
            {item.id === "workspace" && !collapsed && <i />}
          </button>
        ))}
        <p className="nav-label second">{!collapsed && "SYSTEM"}</p>
        {navItems.slice(5).map((item) => (
          <button
            key={item.id}
            className={view === item.id ? "active" : ""}
            onClick={() => onChange(item.id)}
            title={item.label}
          >
            <item.icon size={18} strokeWidth={1.8} />
            {!collapsed && <span>{item.label}</span>}
          </button>
        ))}
      </nav>
      <div className="sidebar-footer">
        <div className="engine-card">
          <div className="engine-icon"><BrainCircuit size={17} /></div>
          {!collapsed && (
            <div>
              <strong>ROOK-MIND</strong>
              <span><i /> Local AI · ROOK-MIND</span>
            </div>
          )}
        </div>
        {!collapsed && <small className="credit">Created by rookdevstudio.</small>}
      </div>
    </aside>
  );
}

function ShortcutDrawer({ onClose }: { onClose: () => void }) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All");
  const categories = ["All", ...Array.from(new Set(blenderShortcuts.map(([itemCategory]) => itemCategory)))];
  const filtered = blenderShortcuts.filter(([itemCategory, action, keys]) =>
    (category === "All" || itemCategory === category) &&
    `${action} ${keys}`.toLowerCase().includes(query.toLowerCase()),
  );
  return (
    <motion.div className="shortcut-drawer" initial={{ x: "100%" }} animate={{ x: 0 }} exit={{ x: "100%" }} transition={{ type: "spring", damping: 28, stiffness: 300 }}>
      <div className="drawer-head"><div><Keyboard size={18} /><span><strong>Blender shortcuts</strong><small>{blenderShortcuts.length} essential commands · offline reference</small></span></div><button onClick={onClose}><X size={18} /></button></div>
      <div className="drawer-search"><Search size={16} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search shortcuts..." /></div>
      <div className="shortcut-categories">{categories.map((item) => <button key={item} onClick={() => setCategory(item)} className={category === item ? "active" : ""}>{item}</button>)}</div>
      <div className="shortcut-list">
        {filtered.map(([itemCategory, action, keys]) => (
          <div className="shortcut-item" key={`${action}-${keys}`}><span><small>{itemCategory}</small><strong>{action}</strong></span><div>{keys.split(" + ").map((key, index) => <span key={key}>{index > 0 && <i>+</i>}<kbd>{key}</kbd></span>)}</div></div>
        ))}
      </div>
      <div className="drawer-foot"><Command size={14} /><span>Default Blender keymap reference. Custom keymaps may differ.</span></div>
    </motion.div>
  );
}



type Ask=(question:string,topic?:string)=>Promise<void>;
const quickTopics=['Add and transform mesh','Materials and color','Keyframe animation','Lighting','Rendering','Troubleshoot missing object'];
const defaultState:State={connected:false,packet:null,preview:false,frameTime:null,frameNote:'Preview off',voiceNote:'Ready',voiceBusy:false,pending:false,engine:'ROOK-MIND 1.0'};
function PromptBox({ask,busy,small=false}:{ask:Ask;busy:boolean;small?:boolean}){
 const [prompt,setPrompt]=useState('');
 const submit=()=>{if(prompt.trim()&&!busy){void ask(prompt.trim());setPrompt('')}};
 return <div className="prompt-box"><textarea rows={small?2:3} value={prompt} onChange={e=>setPrompt(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();submit()}}} placeholder="Ask how to model, render or use a Blender tool..."/><div className="prompt-tools"><div><button disabled className="tool-btn" title="Microphone recognition not implemented"><Mic size={17}/></button><span className="unavailable">Text guidance</span></div><div className="prompt-meta"><span>ROOK-MIND · Offline</span><button className="send-btn" disabled={busy||!prompt.trim()} onClick={submit} aria-label="Send"><ArrowRight size={19}/></button></div></div></div>
}
function Home({ask,busy,low,history,onHistory}:{ask:Ask;busy:boolean;low:boolean;history:string[];onHistory:()=>void}){
 return <motion.div className="home-view" initial={{opacity:0,y:8}} animate={{opacity:1,y:0}}><div className="hero"><div className="orb-stage"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><Orb size={156} low={low}/></div><div className="eyebrow"><Sparkles size={13}/> INTELLIGENCE, RUNNING LOCALLY</div><h1>What would you like to <span>create today?</span></h1><p>See. Understand. Guide. Your private AI copilot for Blender.</p></div><PromptBox ask={ask} busy={busy}/><div className="quick-grid">{quickActions.map((item,index)=><motion.button key={item.label} className={`quick-card ${item.color}`} whileHover={{y:-3}} disabled={busy} onClick={()=>void ask(item.label,quickTopics[index])}><span className="quick-icon"><item.icon size={19}/></span><span><strong>{item.label}</strong><small>{item.hint}</small></span><ArrowRight className="quick-arrow" size={15}/></motion.button>)}</div><div className="recent-section"><div className="section-heading"><div><h2>Recent requests</h2><p>Requests made in this session</p></div><button onClick={onHistory}>View all <ArrowRight size={14}/></button></div>{history.length?history.slice(-3).reverse().map((q,i)=><button key={i} className="live-lesson" onClick={()=>void ask(q)}>{q}</button>):<p className="live-notice">No requests yet. Ask a Blender question to begin.</p>}</div></motion.div>
}
function Workspace({state,ask,busy,action,lastQuestion,offline,notice,showConnect}:{state:State;ask:Ask;busy:boolean;action:(a:string,fields?:Record<string,unknown>)=>Promise<void>;lastQuestion:string;offline:Result|null;notice:string;showConnect:()=>void}){
 const [shortcuts,setShortcuts]=useState(false);const [showGuide,setShowGuide]=useState(true);const p=state.packet;const v=p?.workflow;const scene=p?.state;const n=v?.total||0;const i=v?.index||0;const locked=busy||state.pending;const hasTask=!!v?.topic;const text=v?.text||'';
 return <motion.div className="workspace-view real-workspace" initial={{opacity:0}} animate={{opacity:1}}><div className="workspace-head"><div><h1>Live Workspace <span>{state.connected?'CONNECTED':'OFFLINE'}</span></h1><p>{state.connected?`Blender ${scene?.version} · live scene telemetry`:'Connect Blender for verified guidance; offline lessons still work.'}</p></div><div><button className="secondary-btn" onClick={()=>setShortcuts(true)}><Keyboard size={15}/> Shortcuts</button><button className="secondary-btn" disabled={!state.connected} onClick={()=>void action('popup')}>Cursor controls</button><button className="secondary-btn" disabled={!state.connected||locked} onClick={()=>void action('test')}><RotateCcw size={15}/> Test</button><button className="primary-btn" onClick={showConnect}><Wifi size={15}/> {state.connected?'Connection':'Connect Blender'}</button></div></div><div className="workspace-grid"><section className="viewport-panel"><div className="panel-head"><div><span className={`live-dot ${state.connected?'connected':''}`}/> BLENDER PREVIEW <small>{state.preview?'Capture enabled':'Capture off'}</small></div><button className="secondary-btn" onClick={()=>{if(state.preview||window.confirm('Capture only the visible foreground Blender window? Close sensitive overlays first. Frames remain local and in memory.'))void action('preview',{enabled:!state.preview})}}>{state.preview?'Turn off':'Enable preview'}</button></div><div className="viewport-wrap"><div className="real-frame">{state.connected&&state.preview&&state.frameTime?<><img src={`/api/frame?t=${state.frameTime}`} alt="Captured Blender window"/><span className="frame-label">{state.frameNote} · {new Date(state.frameTime*1000).toLocaleTimeString()}</span></>:<div className="empty-frame"><MonitorUp size={32}/><h3>{state.connected?'No current capture':'Awaiting Blender'}</h3><p>{state.preview?state.frameNote:'Preview is opt-in. Enable it and switch to Blender to capture a real frame.'}</p></div>}</div>{showGuide&&state.connected&&hasTask&&<motion.div className="floating-assistant" drag dragMomentum={false}><div className="float-head"><div><div className="mini-orb"/><span><strong>ROOK GUIDE</strong><small>Live instruction mirror</small></span></div><button onClick={()=>setShowGuide(false)} title="Close preview"><X size={14}/></button></div><div className="float-content"><div className="float-tool"><SlidersHorizontal size={16}/><span>{scene?.tool||'Blender'}</span></div><p>{text}</p><small>{v?.where}</small></div><div className="float-actions"><button disabled={!text} onClick={()=>{navigator.clipboard?.writeText(text).catch(()=>{});}}> <MessageSquarePlus size={14}/> Text</button><button disabled={!text||state.voiceBusy} onClick={()=>void action('speak')}><Volume2 size={14}/> Speak</button><button disabled={locked} onClick={()=>void action('test')}><Zap size={14}/> Test</button></div><div className="float-footer"><span>{Math.min(i+1,n)} / {n}</span><div><button disabled={locked||i===0} onClick={()=>void action('back')}><ChevronLeft size={15}/></button><button className="next" disabled={locked||v?.kind==='done'} onClick={()=>void action('next')}>Next</button></div></div></motion.div>}</div><div className="scene-info"><div><small>OBJECT TYPE</small><strong><Box size={14}/> {scene?.object_type||'—'}</strong></div><div><small>MODE</small><strong>{scene?.mode||'—'}</strong></div><div><small>ACTIVE TOOL</small><strong>{scene?.tool||'—'}</strong></div><div><small>MATERIALS</small><strong>{scene?.material_count??'—'}</strong></div></div><div className="live-notice">Cursor guidance and real editor outlines appear inside Blender through the native extension. <button onClick={()=>setShowGuide(x=>!x)}>{showGuide?'Hide':'Show'} instruction mirror</button></div></section><aside className="agent-panel"><div className="agent-head"><div><div className={`mini-orb ${state.pending?'thinking':''}`}/><span><strong>ROOK Agent</strong><small>Local · {state.pending?'Awaiting acknowledgement':state.connected?'Connected':'Offline reference'}</small></span></div></div><div className="activity-card"><div><span className="activity-icon"><Eye size={16}/></span><div><strong>{state.pending?'Command sent':state.connected?'Receiving scene state':'Offline'}</strong><small>{p?.notice||notice||'Ready for your request'}</small></div></div></div><div className="conversation">{lastQuestion&&<div className="user-bubble">{lastQuestion}</div>}{hasTask&&v?<div className="agent-message"><div className="agent-avatar"><Sparkles size={13}/></div><div><strong>ROOK Agent</strong><div className="step-card"><div className="step-title"><span>{v.kind==='done'?'COMPLETE':`STEP ${i+1} OF ${n}`}</span></div><h3>{v.topic}</h3><p>{text}</p><p>{v.where}</p><div className="verify"><Clock3 size={14}/><span>{v.kind==='verified'?'Waiting for observable state change':v.kind==='manual'?'Inspect result then confirm Next':v.kind==='done'?'Review result':'Ready'}</span></div></div></div></div>:offline?.steps?<div className="offline-steps"><h3>{offline.topic}</h3><small>Offline reference · no scene verification</small><ol>{offline.steps.map((s,j)=><li key={j}>{s.text}<small> — {s.where}</small></li>)}</ol></div>:<p className="live-notice">{notice||'Ask a supported Blender task to get guidance.'}</p>}</div><PromptBox ask={ask} busy={locked} small/><div className="task-controls"><div className="progress-label"><span>Completed steps</span><strong>{i} / {n}</strong></div><div className="progress-track"><i style={{width:`${n?i/n*100:0}%`}}/></div><div className="live-actions"><button disabled={!hasTask||locked} onClick={()=>void action('cancel')}><Square size={14}/> Stop</button><button disabled={!hasTask||locked||i===0} onClick={()=>void action('back')}><ChevronLeft size={14}/> Back</button><button disabled={!hasTask||locked||v?.kind==='done'} onClick={()=>void action('next')}>Next <ChevronRight size={14}/></button><button disabled={!text||state.voiceBusy} onClick={()=>void action('speak')}><Volume2 size={14}/> Speak</button></div><div className="live-notice">{state.voiceNote} · {notice}</div></div></aside></div><AnimatePresence>{shortcuts&&<><div className="drawer-scrim" onClick={()=>setShortcuts(false)}/><ShortcutDrawer onClose={()=>setShortcuts(false)}/></>}</AnimatePresence></motion.div>
}
function Library({topics,ask,busy}:{topics:string[];ask:Ask;busy:boolean}){const [q,setQ]=useState('');return <div className="library-view"><div className="library-hero"><div className="eyebrow"><BookOpen size={13}/> BLENDER KNOWLEDGE CENTER</div><h1>Master the craft, <span>one skill at a time.</span></h1><p>{topics.length} locally supported lessons</p><div className="search-bar"><Search size={18}/><input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search actual lessons"/></div></div><div className="lesson-grid">{topics.filter(x=>x.toLowerCase().includes(q.toLowerCase())).map(x=><button className="live-lesson" disabled={busy} key={x} onClick={()=>void ask(x,x)}><Box size={19}/><br/>{x}<small>Start guidance →</small></button>)}</div></div>}
export default function App(){
 const [view,setView]=useState<View>('home');const [theme,setTheme]=useState<Theme>(()=>localStorage.getItem('rook-theme')==='light'?'light':'dark');const [low,setLow]=useState(()=>localStorage.getItem('rook-low')==='true');const [tamil,setTamil]=useState(()=>localStorage.getItem('rook-tamil')==='true');const [collapsed,setCollapsed]=useState(false);const [state,setState]=useState<State>(defaultState);const [service,setService]=useState(false);const [busy,setBusy]=useState(false);const [notice,setNotice]=useState('');const [lastQuestion,setLastQuestion]=useState('');const [offline,setOffline]=useState<Result|null>(null);const [history,setHistory]=useState<string[]>([]);const [topics,setTopics]=useState<string[]>([]);const [model,setModel]=useState<{name:string;classes:number;type:string}|null>(null);const [connection,setConnection]=useState(false);
 useEffect(()=>{let stop=false;let timer:number;const poll=async()=>{try{const s=await read<State>('/api/state');if(!stop){setState(s);setService(true)}}catch{if(!stop){setService(false);setState(defaultState)}}finally{if(!stop)timer=window.setTimeout(poll,650)}};void poll();read<{topics:string[];model:{name:string;classes:number;type:string}}>('/api/lessons').then(r=>{if(!stop){setTopics(r.topics);setModel(r.model)}}).catch(()=>{});return()=>{stop=true;clearTimeout(timer)}},[]);
 useEffect(()=>{localStorage.setItem('rook-theme',theme);localStorage.setItem('rook-low',String(low));localStorage.setItem('rook-tamil',String(tamil))},[theme,low,tamil]);
 const ask:Ask=async(question,topic)=>{if(busy)return;setBusy(true);setLastQuestion(question);setOffline(null);setView('workspace');setHistory(h=>[...h,question]);try{const r=await act({action:'ask',question,topic,tamil});setNotice(r.message||'');if(r.offline)setOffline(r)}catch(e){setNotice(String(e))}finally{setBusy(false)}};
 const action=async(a:string,fields:Record<string,unknown>={})=>{if(busy)return;setBusy(true);try{const r=await act({action:a,...fields});setNotice(r.message||(r.ok?'Request accepted':'Request failed'));if(a==='cancel'&&r.ok)setOffline(null)}catch(e){setNotice(String(e))}finally{setBusy(false)}};
 return <div className={`app ${theme} ${low?'low-motion':''}`}><Sidebar view={view} onChange={setView} collapsed={collapsed} setCollapsed={setCollapsed}/><main className="main-shell"><header className="topbar"><div className="breadcrumbs"><span>ROOK VISION / 09</span><ChevronRight size={13}/><strong>{navItems.find(n=>n.id===view)?.label}</strong></div><div className="top-actions"><span className="unavailable">{service?'LOCAL ENGINE READY':'LOCAL SERVICE OFFLINE'}</span><button className={`status-pill ${state.connected?'connected':''}`} onClick={()=>setConnection(true)}><span className="status-dot"/>{state.connected?`Blender ${state.packet?.state.version}`:'Blender disconnected'}<ChevronDown size={13}/></button><button className="icon-btn" onClick={()=>setTheme(theme==='dark'?'light':'dark')}>{theme==='dark'?<Sun size={17}/>:<Moon size={17}/>}</button></div></header><div className="page-scroll"><div key={view}>{view==='home'&&<Home ask={ask} busy={busy} low={low} history={history} onHistory={()=>setView('history')}/ >}{view==='workspace'&&<Workspace state={state} ask={ask} busy={busy} action={action} lastQuestion={lastQuestion} offline={offline} notice={notice} showConnect={()=>setConnection(true)}/ >}{view==='learn'&&<Library topics={topics} ask={ask} busy={busy}/ >}{view==='settings'&&<div className="settings-view"><div className="page-title"><h1>Settings</h1></div><div className="setting-group"><div className="setting-row"><strong>Theme</strong><select className="plain-select" value={theme} onChange={e=>setTheme(e.target.value as Theme)}><option value="dark">Dark</option><option value="light">Light</option></select></div><div className="setting-row"><strong>Reduce motion / low power</strong><input type="checkbox" checked={low} onChange={e=>setLow(e.target.checked)}/></div><div className="setting-row"><strong>Instruction language</strong><select className="plain-select" value={tamil?'ta':'en'} onChange={e=>setTamil(e.target.value==='ta')}><option value="en">English</option><option value="ta">Tamil</option></select></div><div className="setting-row"><strong>Screen capture</strong><span>{state.preview?'Enabled':'Off'}</span></div><div className="setting-row"><strong>Microphone recognition</strong><span>Not implemented</span></div><div className="setting-row"><strong>Speech</strong><span>{state.voiceNote} · OS voices</span></div></div></div>}{view==='brain'&&<div className="library-view"><h1>Blender Brain</h1><p>Current context from the local extension, not a generated scene description.</p><div className="setting-group">{state.packet?Object.entries(state.packet.state).map(([k,v])=><div className="setting-row" key={k}><strong>{k}</strong><span>{String(v??'—')}</span></div>):<p>Connect Blender to see context.</p>}</div></div>}{view==='models'&&<div className="placeholder-view"><div className="placeholder-icon"><BrainCircuit size={32}/></div><h1>{model?.name||'ROOK-MIND'}</h1><p>{model?`${model.type} · ${model.classes} intent classes`:'Waiting for local model information'}</p><p>Specialized trained intent classifier and verified workflows. Not a generative LLM. No cloud AI or Ollama.</p></div>}{view==='history'&&<div className="library-view"><h1>Session requests</h1><p>These are requests, not verified completed tasks. History clears on refresh.</p>{history.map((q,i)=><button className="live-lesson" key={i} disabled={busy} onClick={()=>void ask(q)}>{q}</button>)}</div>}</div></div></main><AnimatePresence>{connection&&<motion.div className="modal-backdrop" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}}><div className="connection-modal"><div className="modal-head"><div><div className="connection-orb"><Wifi size={20}/></div><span><small>LOCAL CONNECTION</small><strong>Connect Blender</strong></span></div><button onClick={()=>setConnection(false)}><X size={18}/></button></div><div className={`connection-state ${state.connected?'connected':'disconnected'}`}><strong>{state.connected?`Blender ${state.packet?.state.version} connected`:'No fresh Blender heartbeat'}</strong></div><div className="install-steps"><h3>One-time setup</h3><ol><li><span>1</span><div><strong>Install extension ZIP</strong><small>Blender → Edit → Preferences → Get Extensions → Install from Disk. Select blender/ROOK_Vision_Blender_Extension.zip.</small></div></li><li><span>2</span><div><strong>Connect Live Studio</strong><small>In the 3D Viewport press N → Rook Vision → Connect Live Studio.</small></div></li><li><span>3</span><div><strong>Wait for real heartbeat</strong><small>The connection uses the existing local file bridge; no WebSocket or cloud.</small></div></li></ol></div><div className="security-note"><Check size={14}/> Local-only state and guidance. No automatic Blender scene edits.</div><div className="modal-actions"><button className="secondary-btn" disabled={!state.connected||busy||state.pending} onClick={()=>void action('test')}>Test connection</button><button className="primary-btn" onClick={()=>{setConnection(false);setView('workspace')}}>Open workspace</button></div><p className="live-notice">{notice} {state.packet?.notice}</p></div></motion.div>}</AnimatePresence></div>
}
