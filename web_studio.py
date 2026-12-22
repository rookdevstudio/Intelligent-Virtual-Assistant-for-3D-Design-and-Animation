"""V9 loopback-only UI service. Blender extension uses the existing V8 file bridge."""
import argparse, io, json, mimetypes, secrets, sys, threading, time, webbrowser, subprocess, importlib.util, socket, traceback, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from rookvision import studio_link as bridge, live_preview
from rookvision import tutor, local_ai, studies
from rookvision.blender_lessons import LESSONS
from rookvision.mind import predict, load_model
from rookvision.workflow import steps_for
from rookvision.screen import dpi_awareness
def capture_blender(pid):
    from studio import capture_blender as capture
    return capture(pid)

ROOT=Path(__file__).resolve().parent
DIST=ROOT/'frontend'/'dist'
BLENDER=Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Blender Foundation/Blender 5.2/blender.exe'
UI_FILES=('studies/shapes.bin','library.js','guide_pointer.js','library.css','viewer.js','index.html','studio.js','interface.js','tutor.js','studio.css','design.css','finish.css','tutor.css','neon-rook.png','wine-glass.png')
MODEL_HASH='9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031'


class Service:
    def __init__(self):
        self.ai_seen=None
        self.ai_history=[]
        self.ai_session=None
        self.lock=threading.RLock();self.preview=False;self.frame=None;self.frame_session=None;self.frame_time=None;self.frame_note='Preview off';self.voice_note='Ready';self.voice_busy=False;self.speak_key=None;self.pending=None;self.command_note='';self.closed=threading.Event();self.popup=None;self.port=8766;self.preview_generation=0
    def state(self):
        p=bridge.fresh('state')
        if p and (not isinstance(p.get('state'),dict) or not isinstance(p.get('workflow'),dict)):p=None
        return p
    def status(self):
        p=self.state()
        with self.lock:
            pending=self.pending
            if pending and (not p or p['session']!=pending['session'] or p.get('ack')==pending['id'] or time.monotonic()-pending['at']>4):
                self.command_note=('Blender acknowledged the command.' if p and p['session']==pending['session'] and p.get('ack')==pending['id'] else 'Command expired or Blender disconnected; retry if needed.')
                self.pending=None
                pending=None
            return {'connected':bool(p),'packet':p,'preview':self.preview,'frameTime':self.frame_time if p and p['session']==self.frame_session and self.preview and self.frame_time and 0<=time.time()-self.frame_time<3.8 else None,'frameNote':self.frame_note,'voiceNote':self.voice_note,'voiceBusy':self.voice_busy,'pending':bool(pending),'engine':'ROOK-MIND 1.0','commandNote':self.command_note}
    def action(self,d):
        a=d.get('action');p=self.state()
        if a=='tutor':return local_ai.model_request(d,p['state'] if p else {})
        if a=='study_steps':
            key=d.get('study')
            if not isinstance(key,str) or key not in studies.STUDIES:
                return dict(ok=False,message='Unknown model.')
            if not p or not p.get('projects'):return dict(ok=False,message='Start Blender with Start_Blender_Offline.bat first.')
            index=d.get('index',0)
            if type(index) is not int or not 0<=index<len(studies.STUDIES[key]['steps']):
                return dict(ok=False,message='Unknown model step.')
            return self.send(p,'start',plan=[dict(study=key)],project=studies.STUDIES[key]['name'],
                             study_index=index,tamil=d.get('tamil') is True)
        if a=='guide_project':
            if not p or not p.get('projects'):return dict(ok=False,message='Open the updated Blender with Start_Blender_Offline.bat first.')
            plan=d.get('plan')
            if not isinstance(plan,list) or not 1<=len(plan)<=10 or len(json.dumps(plan,ensure_ascii=False).encode())>18000:
                return dict(ok=False,message='Invalid project plan.')
            return self.send(p,'start',plan=plan,project=str(d.get('project',''))[:70],tamil=d.get('tamil') is True)
        if a=='read':return tutor.read_page(d.get('id'))
        if a=='popup':
            if not p:return {'ok':False,'message':'Connect Blender first.'}
            with self.lock:
                if self.popup and self.popup.poll() is None:return {'ok':True,'message':'Cursor controls are already open.'}
                self.popup=subprocess.Popen([sys.executable,str(ROOT/'native_controls.py'),str(self.port)])
            return {'ok':True,'message':'Opened topmost cursor control window.'}
        if a=='preview':
            with self.lock:
                live_preview.clear()
                self.preview_generation+=1;self.preview=d.get('enabled') is True;self.frame=None;self.frame_session=None;self.frame_time=None;self.frame_note='Waiting for 3D Viewport' if self.preview else 'Preview off'
            return {'ok':True}
        if a=='ask':
            q=str(d.get('question','')).strip()[:600];topic=d.get('topic');tamil=d.get('tamil') is True
            lab=next((name for name in tutor.LABS if name==topic or name.lower() in q.lower()),None)
            if lab:
                if p and 'assist' in p['workflow']:
                    return self.send(p,'start',topic=lab,question=q,tamil=tamil)
                return {'ok':True,'offline':True,'topic':lab,'steps':[{'text':line,'where':'Blender'} for line in tutor.LABS[lab][int(tamil)].splitlines()],'message':'Offline practice'}
            if topic not in LESSONS:topic=predict(q)['topic']
            if topic not in LESSONS:return {'ok':False,'message':'Unsupported Blender question. Choose a lesson or rephrase.'}
            if p:return self.send(p,'start',topic=topic,question=q,tamil=tamil)
            return {'ok':True,'offline':True,'topic':topic,'steps':[{'text':s.ta if tamil else s.en,'where':s.where} for s in steps_for(topic)],'message':'Offline reference only. Connect Blender for live guidance.'}
        if a=='speak_offline':
            text=d.get('text')
            if not isinstance(text,str) or not text.strip() or len(text)>2000:return {'ok':False,'message':'No valid offline instruction.'}
            return self.speak(text,d.get('tamil') is True)
        if a=='speak':
            if not p or not p['workflow'].get('text'):return {'ok':False,'message':'No live instruction to speak.'}
            return self.speak(p['workflow']['text'],p.get('tamil') is True)
        if a not in ('next','back','cancel','test','hint'):return {'ok':False,'message':'Unsupported action.'}
        if not p:return {'ok':False,'message':'Connect from Blender: N → Rook Vision → Connect Live Studio.'}
        return self.send(p,a)
    def send(self,p,a,**fields):
        with self.lock:
            self.status()
            if self.pending:return {'ok':False,'message':'Waiting for Blender acknowledgement.'}
            ident=bridge.command(p['session'],a,**fields);self.command_note='Waiting for Blender acknowledgement.';self.pending={'id':ident,'session':p['session'],'at':time.monotonic()}
        return {'ok':True,'message':'Command sent; waiting for Blender acknowledgement.'}
    def speak(self,text,tamil):
        with self.lock:
            if self.voice_busy:return {'ok':False,'message':'Voice is already speaking.'}
            self.voice_busy=True;self.voice_note='Speaking'
        def worker():
            note='Speech finished'
            try:
                import pyttsx3
                e=pyttsx3.init()
                if tamil:
                    v=next((v for v in e.getProperty('voices') if any(x in (str(v.name)+' '+str(v.id)+' '+str(v.languages)).lower() for x in ('tamil','ta-in'))),None)
                    if not v:raise RuntimeError('Tamil OS voice not installed; text is available.')
                    e.setProperty('voice',v.id)
                e.say(text);e.runAndWait();e.stop()
            except Exception as ex:note='Voice: '+str(ex)[:150]
            finally:
                with self.lock:self.voice_busy=False;self.voice_note=note
        threading.Thread(target=worker,daemon=True).start();return {'ok':True}
    def model_request(self,p):
        req=bridge.fresh('ai_request')
        if not req or req['session']!=p['session'] or not isinstance(req.get('id'),str) or req['id']==self.ai_seen:
            return
        self.ai_seen=req['id']
        if self.ai_session!=req['session']:
            self.ai_session=req['session']
            self.ai_history=[]
        history=self.ai_history
        def worker():
            try:
                r=local_ai.model_request(dict(req,force_ai=True,turns=history[:]),p['state'])
                history.append(dict(q=req['question'],text=r['text']))
                del history[:-2]
            except Exception:
                traceback.print_exc()
                r={'text':'Try ROOK > Ask offline to read local references.','engine':'AI unavailable'}
            bridge.send('ai_reply',req['session'],id=req['id'],text=r['text'][:1800],engine=r['engine'],
                        plan=[dict(study=r['study'])] if r.get('study') else r.get('plan'),project=r.get('project',''),blockout=r.get('blockout',False))
        threading.Thread(target=worker,daemon=True).start()
    def loop(self):
        while not self.closed.wait(.5):
            try:
                p=self.state();key=(p['session'],p.get('speak',0)) if p else None
                if p:self.model_request(p)
                if key and self.speak_key and key[0]==self.speak_key[0] and key!=self.speak_key and p['workflow'].get('text'):self.speak(p['workflow']['text'],p.get('tamil') is True)
                self.speak_key=key
                with self.lock: enabled=self.preview;generation=self.preview_generation
                if not enabled or not p:
                    with self.lock:self.frame=None;self.frame_session=None;self.frame_time=None;self.frame_note='Preview off' if not enabled else 'Disconnected'
                    continue
                live_preview.refresh(self,p,generation)
            except Exception as ex:
                with self.lock:self.frame_note='Preview unavailable — '+str(ex)[:100]
            self.closed.wait(.8)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def allowed(self):return self.headers.get('Host')==self.server.host_header
    def reply(self,data,kind='application/json',code=200,content_range=None):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        if kind=='video/mp4':self.send_header('Accept-Ranges','bytes')
        if content_range:self.send_header('Content-Range',content_range)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; connect-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if not self.allowed():return self.reply({'error':'Invalid host'},code=403)
        p=urlsplit(self.path).path;s=self.server.service
        if p=='/api/session':return self.reply({'token':self.server.token})
        if p=='/api/state':return self.reply(s.status())
        if p=='/api/health':return self.reply(health())
        if p=='/api/lessons':return self.reply({'topics':list(LESSONS),'labs':list(tutor.LABS),'model':{'name':'ROOK-MIND 1.0','classes':len(load_model()['labels']),'type':'Local intent classifier','generation':local_ai.NAME if local_ai.installed() else None}})
        if p=='/api/coffee-guide':return self.reply((ROOT/'blender'/'rook_vision_tutor'/'coffee_steps.json').read_bytes())
        if p=='/api/studies':return self.reply(studies.STUDIES)
        if p.startswith('/studies/') and p.endswith('.blend'):
            key=p[len('/studies/'):-6]
            if key in studies.STUDIES or key=='coffee':
                asset=ROOT/'blender'/'rook_vision_tutor'/(key+'.blend')
                if asset.is_file():return self.reply(asset.read_bytes(),'application/octet-stream')
            return self.reply({'error':'Unknown model'},code=404)
        if p=='/api/frame':
            state=s.state()
            with s.lock: data=s.frame if s.preview and state and state['session']==s.frame_session and s.frame_time and 0<=time.time()-s.frame_time<3.8 else None
            return self.reply(data,'image/jpeg') if data else self.reply({'error':'No frame'},code=404)
        target=(DIST/(p.lstrip('/') or 'index.html')).resolve()
        if not target.is_relative_to(DIST.resolve()) or not target.is_file():return self.reply({'error':'Not found'},code=404)
        if p=='/studies/coffee.mp4' and 'Range' in self.headers:
            import re
            size=target.stat().st_size
            match=re.fullmatch(r'bytes=([0-9]{0,14})-([0-9]{0,14})',self.headers['Range'].strip())
            if match and any(match.groups()):
                left,right=match.groups()
                start=int(left) if left else max(0,size-int(right))
                end=min(size-1,int(right)) if left and right else size-1
                if 0<=start<=end:
                    with target.open('rb') as f:
                        f.seek(start)
                        return self.reply(f.read(end-start+1),'video/mp4',206,f'bytes {start}-{end}/{size}')
            return self.reply(b'','video/mp4',416,f'bytes */{size}')
        return self.reply(target.read_bytes(),{'mp4':'video/mp4','html':'text/html; charset=utf-8','js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8'}.get(target.suffix.lstrip('.'),mimetypes.guess_type(str(target))[0] or 'application/octet-stream'))
    def do_POST(self):
        if not self.allowed() or self.headers.get('X-Rook-Token')!=self.server.token or self.headers.get('Origin') not in (None,'http://'+self.server.host_header):return self.reply({'error':'Forbidden'},code=403)
        if self.path!='/api/action':return self.reply({'error':'Not found'},code=404)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=32768:raise ValueError('Invalid size')
            d=json.loads(self.rfile.read(n));
            if not isinstance(d,dict):raise ValueError('Expected object')
            return self.reply(self.server.service.action(d))
        except (ValueError,TypeError):return self.reply({'ok':False,'message':'Invalid request'},code=400)
        except Exception as e:return self.reply({'ok':False,'message':str(e)[:180]},code=500)

def make_server(port=8766):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler);server.host_header='127.0.0.1:'+str(server.server_port);server.token=secrets.token_urlsafe(32);server.service=Service();server.service.port=server.server_port;return server

def health():
    def module(name):
        try:return importlib.util.find_spec(name) is not None
        except (ImportError,ValueError):return False
    try:load_model();model=True
    except Exception:model=False
    ready=all((DIST/n).is_file() for n in UI_FILES)
    addon=ROOT/'blender'/'rook_vision_tutor'
    ready=ready and all((DIST/'studies'/(key+ext)).is_file() for key in studies.STUDIES for ext in ('.bin','.png'))
    ready=ready and all((DIST/'studies'/(key+'.motion.json')).is_file() for key in studies.SIMPLE) and (DIST/'studies/coffee.mp4').is_file()
    loaded_files=all((addon/(key+'.blend')).is_file() for key in studies.STUDIES) and (ROOT/'blender'/'start_tutor.py').is_file() and all((addon/f).is_file() for f in
        ('coffee.blend','coffee_guide.py','guide_pointer.py','coffee_steps.json','library.py','simple_studies.py','beginner.py','studies.py','__init__.py','studio_native.py','context_coach.py','live_guide.py','model_help.py','project_steps.py','progress.py','live_view.py','examples.py','spin.py','wine-glass.png','glass_profile.py','assist.py','cursor_coach.py','coach.py','workflow.py','knowledge.sqlite'))
    try:notes=bool(tutor.search('bevel'))
    except Exception:notes=False
    pillow=module('PIL');tk=module('tkinter');voice=module('pyttsx3')
    def row(ok,yes,no):return {'available':ok,'detail':yes if ok else no}
    return {'checks':{'Ready-to-run UI':row(ready,'Available','Missing UI files'),'ROOK-MIND weights':row(model,'Loaded','Model missing or invalid'),'Python':row(sys.version_info>=(3,10),sys.version.split()[0],'Python 3.10+ required'),'Screen capture':row(pillow and sys.platform=='win32','Pillow installed; Windows capture available','Requires Windows + Pillow'),'Voice playback':row(voice,'Library installed; OS voices required','Install pyttsx3 with Setup.bat'),'Floating controls':row(tk,'Tkinter installed','Install Python with Tcl/Tk'),'Blender 5.2':row(BLENDER.is_file(),'Found','Missing '+str(BLENDER)),
        'Blender coach':row(loaded_files,'Session scripts found','Missing Blender tutor files'),
        'Offline manual':row(notes,'Search working','Check rookvision/knowledge.sqlite'),
        'Local AI':row(local_ai.installed(),'Qwen3 and llama.cpp found','Check models and runtime/llama')}}

def open_dashboard(url):
    if sys.platform=='win32':
        for root in ('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA'):
            if not os.environ.get(root):continue
            edge=Path(os.environ[root])/'Microsoft/Edge/Application/msedge.exe'
            if edge.is_file():
                try:
                    subprocess.Popen([str(edge),'--disable-background-networking','--disable-sync',
                                      '--no-first-run',
                                      '--user-data-dir='+str(ROOT/'runtime'/'dashboard-profile'),
                                      '--app='+url])
                    return
                except OSError:pass
        try:
            os.startfile(url)
            return
        except OSError:pass
    if not webbrowser.open_new(url):print('Open the dashboard manually at '+url,flush=True)

def launch_session(url,browser,blender):
    if blender:
        exe=BLENDER
        try:
            subprocess.Popen([str(exe),'--offline-mode','--python',str(ROOT/'blender/start_tutor.py')],
                             env=dict(os.environ,ROOK_DASHBOARD=url))
        except OSError as exc:print('Blender startup failed:',exc,flush=True)
    if browser:
        try:open_dashboard(url)
        except Exception as exc:print('Open '+url,exc,flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8766);parser.add_argument('--no-browser',action='store_true');parser.add_argument('--check',action='store_true');parser.add_argument('--check-core',action='store_true');args=parser.parse_args()
    checks=health()['checks']
    if args.check or args.check_core:
        import hashlib
        for name,value in checks.items():
            print(('OK    ' if value['available'] else 'CHECK ')+name+' - '+value['detail'])
        verified=False
        if checks['Local AI']['available']:
            digest=hashlib.sha256()
            with local_ai.WEIGHTS.open('rb') as f:
                for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
            verified=digest.hexdigest()==MODEL_HASH
            print('Qwen3 SHA-256 '+('PASS' if verified else 'MISMATCH'))
        required=('Ready-to-run UI','ROOK-MIND weights','Python','Blender 5.2','Blender coach','Offline manual','Local AI')
        if args.check_core:
            ok=all(checks[k]['available'] for k in required if k!='Local AI')
            print('Core setup '+('PASS' if ok else 'NEEDS ATTENTION'))
            return 0 if ok else 1
        ready=verified and all(checks[k]['available'] for k in required)
        print('Local setup '+('PASS' if ready else 'NEEDS ATTENTION'))
        return 0 if ready else 1
    if not all(checks[k]['available'] for k in ('Ready-to-run UI','ROOK-MIND weights','Python')):sys.exit('Core files missing or incompatible. Run Check.bat in the installed project folder.')
    dpi_awareness()
    if args.port==8766 and os.environ.get('ROOK_OFFLINE_PORT') in ('8767','8768','8769'):args.port=int(os.environ['ROOK_OFFLINE_PORT'])
    try:server=make_server(args.port)
    except OSError:
        if args.port==0:raise
        print('Default port is busy. Selecting a free local port. Close other ROOK versions before controlling Blender.',flush=True);server=make_server(0)
    if os.environ.get('ROOK_START_BLENDER')=='1' and server.server_port!=args.port:
        os.environ['ROOK_DATA_DIR']=str(ROOT/'runtime'/('model-'+str(server.server_port)))
    threading.Thread(target=server.service.loop,daemon=True).start();url='http://'+server.host_header;print('ROOK VISION AI V1.0 - '+url+' (keep this window open)',flush=True)
    threading.Thread(target=launch_session,args=(url+'/',not args.no_browser,os.environ.get('ROOK_START_BLENDER')=='1'),daemon=True).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        server.service.closed.set()
        live_preview.clear()
        if server.service.popup and server.service.popup.poll() is None:server.service.popup.terminate()
        server.server_close()
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except Exception:
        traceback.print_exc();sys.exit(1)
