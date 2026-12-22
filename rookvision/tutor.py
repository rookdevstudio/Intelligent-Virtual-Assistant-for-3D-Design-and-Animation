"""Local lesson selection, full text retrieval and optional in-process GGUF."""
import re, sqlite3, threading
from contextlib import closing
from pathlib import Path
from .mind import predict
from .labs import LABS
from .workflow import LESSONS, steps_for

DB=Path(__file__).with_name('knowledge.sqlite')
MODEL=DB.with_name('tutor.gguf')
lock=threading.Lock()
llm=None
topics=list(LESSONS)
order=[0,1,2,3,4,5,6,7,12,13,14,21,8,9,10,15,16,17,18,19,20,11]
aliases=['orbit|pan|zoom|navigation|basic|ஆரம்ப','move|rotate|scale|transform|cube|நகர்த்','extrude|extrusion|எக்ஸ்ட்ரூட்','loop cut','bevel','subdivision|subsurf','mirror','material|colour|color|கலர்|நிறம்|வண்ணம்','unwrap|uv mapping','texture paint','sculpt','geometry node|ஜியோமெட்ரி','camera|கேமரா','lighting|light|வெளிச்சம்|ஒளி','render|ரெண்டர்','keyframe|animate|animation|அனிமே','armature|rigging|எலும்பு','rigid body|physics','composit','video edit','export|fbx|glb','missing object|object missing|காணவில்லை']
stop=set('how do i a the is are to can should would could you please explain show tell make create use using what why in on for of with and my blender me add set up it this that tamil english la ku ah ahh oru enna epti epdi eppadi pannurathu panna pannu panrathu sollu kudunga venum veanum detail detailed steps step by help teach learn basics advanced'.split())

def search(query):
    preferred={'drivers':'animation/drivers','cloth simulation':'physics/cloth','geometry nodes':'modeling/geometry_nodes','weight paint':'sculpt_paint/weight_paint'}.get(query.lower())
    words=list(dict.fromkeys(w for w in re.findall('[a-z0-9]+',query.lower()) if w not in stop))[:10]
    if not words or not DB.exists():return []
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as db:
        for join in (' AND ',' OR '):
            match=join.join('"'+w+'"' for w in words)
            rows=db.execute("""select rowid,title,path,origin,snippet(docs,2,'','',' … ',55)
                from docs where docs match ? order by path=? desc, lower(title)=? desc, bm25(docs,15,5,1) *
                case when origin=? then 3 else 1 end limit 4""",
                (match,'manual/modeling/geometry_nodes/instances/instance_on_points.rst' if query.lower()=='instance on points' else f'manual/{preferred}/introduction.rst',query.lower().strip(),'Python API' if {'bpy','api','python'}&set(words) else 'Manual')).fetchall()
            if rows:return [dict(id=i,title=t,path=p,source=s,text=b) for i,t,p,s,b in rows]
    return []

def read_page(idx):
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as db:
        row=db.execute('select body from docs where rowid=?',(int(idx),)).fetchone()
        return {'ok':bool(row),'body':row[0] if row else ''}

def answer(d,scene):
    q=str(d.get('question','')).strip()[:600]
    prev=str(d.get('previous',''))[:300]
    ta=bool(d.get('tamil') or re.search('[\u0b80-\u0bff]',q))
    key=q.casefold().strip(' .?!')
    more=key in ('more','explain more','details','detail','example','why','இன்னும்','innum','more details','shortcut')
    nxt=key in ('next','next step','next lesson','nxt','அடுத்து')
    query=prev if (more or nxt) and prev else q
    topic=next((x for x in topics if x.casefold()==query.casefold()),None)
    if not topic:
        topic=next((topics[i] for i in [21,11,9,8,17,16,15,20,18,19,5,6,4,3,2,10,12,13,7,14,0,1] if re.search(r'(?<![a-z])(?:'+aliases[i]+')',query.lower())),None)
    if not topic:topic=predict(query)['topic']
    if nxt and topic in topics:
        index=order.index(topics.index(topic))
        if index+1<len(order):topic=topics[order[index+1]]
        query=topic
    if re.search(r'\b(bpy|python|api|cloth|fluid|tracking|hair|particles|smoke|driver|drivers|grease pencil|inverse kinematics|retopology|baking|simulation nodes)\b',query.lower()):topic=None
    lab=next((name for name in LABS if name.lower() in query.lower()),None)
    if lab or re.search(r'\b(subsurface|boolean|shader|weight paint|bsdf|constraint|bevel modifier|array modifier|solidify)\b',query.lower()):topic=None
    refs=search(lab or query) or (search(topic) if topic else [])
    steps=[s.ta if ta else s.en for s in steps_for(topic)] if topic else []
    if more and refs:steps=[]
    text='\n'.join(f'{i}. {s}' for i,s in enumerate(steps,1))
    if lab and not more:
        text='\n'.join(f'{i}. {s}' for i,s in enumerate(LABS[lab][int(ta)].splitlines(),1))
    if not text and refs:text=refs[0]['text']
    if not text:text=('Blender கருவியின் பெயரைச் சொல்லுங்க. உதாரணம்: UV unwrap அல்லது Bevel.' if ta else 'Which Blender tool are you using? Try “UV unwrap” or “Bevel modifier”.')
    if scene and topic:
        step=steps_for(topic)[0]
        from .workflow import verified
        if step.check and not verified(step.check,scene):
            text=('இப்போது முதலில் செய்ய வேண்டியது\n' if ta else 'Start here in your current scene\n')+steps[0]+'\n\n'+text if steps else text
    result=dict(ok=True,text=text,topic=topic,lab=lab,refs=refs,context=lab or topic or query,engine='Local guide')
    if MODEL.is_file():
        global llm
        try:
            with lock:
                if llm is None:
                    from llama_cpp import Llama
                    llm=Llama(model_path=str(MODEL),n_ctx=4096,verbose=False)
                messages=[dict(role='system',content='Teach Blender in '+('Tamil' if ta else 'English')+'. Use the local notes. Never claim to perform edits. Say when uncertain.')]
                for turn in d.get('turns',[])[-2:]:
                    messages.extend([dict(role='user',content=str(turn['q'])[:250]),dict(role='assistant',content=str(turn['text'])[:350])])
                messages.append(dict(role='user',content='Notes:\n'+text[:650]+'\n'+'\n'.join(r['text'][:350] for r in refs[:2])+'\nQuestion: '+q))
                reply=llm.create_chat_completion(messages=messages,max_tokens=480,temperature=.2)['choices'][0]['message']['content']
                if reply:result.update(text=reply,engine='Local GGUF')
        except Exception as exc:result['engine']='Guide · GGUF unavailable ('+type(exc).__name__+')'
    return result

