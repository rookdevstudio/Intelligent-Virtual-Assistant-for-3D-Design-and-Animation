"""Offline CPU inference. No generated code execution or model server."""
from pathlib import Path
import re, subprocess, tempfile, threading
from . import tutor
from .modeling import card

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT/'runtime'/'llama'/'llama-completion.exe'
WEIGHTS = ROOT/'models'/'Qwen3-0.6B-Q8_0.gguf'
NAME = 'Qwen3 0.6B Q8 · offline CPU'
LOCK = threading.Lock()


def installed():
    return EXE.is_file() and WEIGHTS.is_file()


def clean(value, size):
    return str(value).replace('<|','').replace('|>','').replace('\x00','').strip()[:size]


def generate(prompt, grammar=None):
    with tempfile.TemporaryDirectory(dir=ROOT/'runtime') as tmp:
        path = Path(tmp)/'prompt.txt'
        path.write_text(prompt, encoding='utf-8')
        args = [str(EXE),'--offline','-m',str(WEIGHTS),'-f',str(path),
                '--no-escape','--no-conversation','--no-display-prompt',
                '--no-warmup','--simple-io','--no-perf','--no-context-shift',
                '-c','2048','-n','210','-t','3','-tb','4','-ngl','0',
                '-b','128','-ub','128','--temp','0.18','--repeat-penalty','1.1','--seed','42']
        if grammar:
            rules=Path(tmp)/'parts.gbnf'
            rules.write_text(grammar,encoding='utf-8')
            args.extend(['--grammar-file',str(rules)])
        run = subprocess.run(args, cwd=EXE.parent, capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=85, check=True,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    raw = run.stdout.decode('utf-8',errors='ignore').replace('\r','')
    text = raw.split('</think>')[-1].split('<|im_end|>')[0].replace('[end of text]','').strip()
    text = re.sub(r'\x1b\[[0-9;]*m','', text).replace('**','').strip()
    if len(text)<12 or '<think>' in text or chr(96)*3 in text or 'bpy.' in text:
        raise ValueError('No usable guidance')
    return text


def model_request(d,scene):
    """Prefer the actual study for a model request. Keep tool questions and legacy blockouts separate."""
    from . import studies
    q=clean(d.get('question',''),320)
    key=studies.match(q)
    ta=bool(d.get('tamil') or re.search('[\u0b80-\u0bff]',q))
    tools=r'\b(?:material\w*|texture\w*|lighting|render\w*|animation|bevel|fix|why|broken|uv|unwrap|modifier|shader|extrude|help|error|camera|topology|handle|normals|shortcut|isolate|color|scale|rotate|move)\b|நிறம்|பிழை|ஏன்'
    if key and not d.get('blockout_only') and (d.get('model_plan') or not re.search(tools,q,re.I)):
        steps=studies.plan(key,ta)
        return dict(ok=True,study=key,project=studies.STUDIES[key]['name'],context=q,engine='3D Model Library',
                    plan=steps,language=ta,text='\n'.join(f"{i}. {row['text']}" for i,row in enumerate(steps,1)))
    if d.get('model_plan') or not re.search(tools,q,re.I):
        from . import project_plan as plans
        simple=plans.primitive(q,ta)
        if simple:return simple
    result=answer(d,scene)
    if result.get('spin'):
        plans_for_spin=re.split(r'\n(?=\d+\.)',result['text'])
        result['plan']=[dict(text=re.sub(r'^\d+\.\s*','',line)) for line in plans_for_spin]
    return result


def answer(d,scene):
    from . import project_plan as plans
    q=clean(d.get('question',''),320)
    ta=bool(d.get('tamil') or re.search('[\u0b80-\u0bff]',q))
    forced=d.get('model_plan') is True
    spec=plans.template(q)
    is_tool=re.search(r'\b(materials?|animation|render|lighting|keyframes?|modifier|shader|texture|unwrap|uv|rigging|bpy|python|nodes|bevel|shortcut|extrude|camera|particles|simulation)\b',q,re.I)
    glass=re.search(r'\bwine\s*(?:glass(?:es)?|class|goblet)\b|வைன்\s*(?:கிளாஸ்|கண்ணாடி|கோப்பை)',q,re.I)
    tracing=re.search(r'\b(trace|revolve|lathe|360|outline|reference image)\b',q,re.I)
    if glass and (forced or tracing or not is_tool):
        instructions=(
            '1. Blender Object Mode → 360° → Wine Glass. பின்னால் படம், முன்னால் பாதி வடிவம் வரும்.\n'
            '2. Spin 360° அழுத்தவும். நடு mouse button பிடித்து சுற்றிப் பார்க்கவும்.\n'
            '3. மாற்ற Outline → Tab → ஒரு புள்ளியைத் தேர்வு செய்து G → Tab → Spin 360°.\n'
            '4. சொந்தப் படம் என்றால் 360° → Use my image → Trace. முதலில் அடியின் நடுவில் கிளிக் செய்யவும்.\n'
            '5. வலது விளிம்பில் கீழிருந்து மேல் வரை புள்ளிகள் வைக்கவும். Backspace கடைசி புள்ளியை நீக்கும். Enter → Spin 360°.'
            if ta else
            '1. Blender Object Mode → 360° → Wine Glass. A front reference appears behind the half outline.\n'
            '2. Choose Spin 360°. Drag the middle mouse button to orbit.\n'
            '3. To change the silhouette, use Outline → Tab → select one point → G → Tab → Spin 360°.\n'
            '4. For your own front image use 360° → Use my image → Trace. Click the bottom center first.\n'
            '5. Click up the right edge to the rim. Backspace removes the last point. Enter → Spin 360°.')
        return dict(ok=True,engine='ROOK • 360°',context=q,spin=True,text=instructions,
                    project='Wine glass',topic=None,lab=None,refs=[])
    build=forced or (not is_tool and (spec or plans.wants(q)))
    guide=card(q,ta)[0]
    if q and build and spec:
        return plans.package(q,spec,ta,'ROOK · Editable parts')
    if q and build and (not guide or (forced and guide not in ('Ceramic mug','Bottle profile','Furniture blockout','Slatted crate'))):
        if installed() and LOCK.acquire(blocking=False):
            try:
                parts=generate(plans.prompt(q),plans.GRAMMAR)
                result=plans.package(q,parts,ta,NAME)
                if result:return result
            except (OSError,subprocess.SubprocessError,ValueError):
                pass
            finally:LOCK.release()
        if forced:
            return dict(ok=True,engine='ROOK · Manual guide',project=q[:80],context=q,topic=None,lab=None,refs=[],
                        text='No usable parts plan. Try a short English object name when the local model is ready.')
    result=_answer(d,scene)
    if guide or (build and result.get('generated')):
        plan=plans.guide(q,result['text'])
        if len(plan)>1:result['plan']=plan
    return result

def _answer(d, scene):
    q = str(d.get('question','')).strip()[:600]
    key = q.casefold().strip(' .?!')
    result = tutor.answer(d,scene)
    if not q or (not d.get('force_ai') and key in {s.casefold() for s in [*tutor.topics,*tutor.LABS,'next','next lesson','next step','nxt','more','more details','details','அடுத்து']}):
        return result
    ta = bool(d.get('tamil') or re.search('[\u0b80-\u0bff]',q))
    project, steps = card(q,ta)
    if project:
        result.update(text=steps, context=q, topic=None,lab=None,project=project,engine='ROOK · Modeling guide',refs=[])
    if not installed():
        result['engine'] += ' · Qwen unavailable'
        return result
    if not LOCK.acquire(blocking=False):
        result['engine'] += ' · AI busy'
        return result
    try:
        notes = card(q)[1] if project else '\n'.join(r['text'][:270] for r in result.get('refs',[])[:2])
        if not project and result.get('topic'):
            notes = tutor.answer({'question':result['topic']}, {})['text'][:360]+'\n'+notes[:220]
        if not project and not result.get('topic') and re.search(r'\b(model|make|create|build|design)\b',key):
            notes = ('Block out the main form using Shift+A > Mesh > Cube, Cylinder, UV Sphere or Torus. '
                     'G moves, R rotates, S scales, Shift+D duplicates. Ctrl+A > Scale in Object Mode. '
                     'Tab to Edit Mode, 3 face selection, E extrude, I inset. Use a Bevel modifier for edge highlights. '
                     'Describe which real primitives fit each part and where each goes. No premade shapes.')
            result['refs']=[]
        mode = ', '.join(f'{k}={clean(scene[k],40)}' for k in ('mode','object_type','tool','shading','subsurf','selected','object_count','component','selected_vertices','selected_edges','selected_faces','uneven','modifiers','focus','recent') if k in scene)
        past = [t for t in (d.get('turns') or [])[-2:] if isinstance(t,dict)]
        history = '\n'.join(clean(t.get('q',''),100)+' '+clean(t.get('text',''),130) for t in past)
        task = 'Give one practical troubleshooting tip about the guide, in two short sentences. Do not repeat the steps.' if project else 'Give 3 short numbered steps with exact Blender tools, then one visual check.'
        prompt = ('<|im_start|>system\nYou are ROOK, a Blender 3D modeling tutor. Answer only about Blender in simple English. '
                  'Use relevant notes. No code or URLs. Do not invent menu names or claim to make edits. '+task+
                  '<|im_end|>\n<|im_start|>user\nPrevious discussion: '+history+
                  '\nActive scene: '+mode+' '+clean(d.get('mesh',''),220)+
                  '\nCurrent lesson: '+clean(d.get('step',''),115)+
                  '\nBlender notes: '+clean(notes,700)+'\nQuestion: '+clean(q,320)+
                  ' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
        reply = generate(prompt)
        if project or (ta and (result.get('topic') or result.get('lab'))):
            result['text'] += '\n\nAI tip · English\n'+reply
        else:
            result['text'] = reply
        result.update(engine=NAME,generated=True)
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        result['engine'] += ' · Qwen unavailable ('+type(exc).__name__+')'
    finally:
        LOCK.release()
    return result

