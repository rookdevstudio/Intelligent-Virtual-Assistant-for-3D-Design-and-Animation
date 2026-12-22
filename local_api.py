"""Optional local REST interface. Run explicitly; no remote service or external API."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, secrets, hmac, os
from dataclasses import asdict
from rookvision.mind import predict
from rookvision.guide import guide
TOKEN=os.environ.get('ROOK_API_TOKEN') or secrets.token_urlsafe(24)
class Handler(BaseHTTPRequestHandler):
    def send_json(self,status,data):
        raw=json.dumps(data,ensure_ascii=False).encode('utf-8'); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if self.path=='/health':self.send_json(200,{'model':'ROOK-MIND 1.0','offline':True})
        else:self.send_json(404,{'error':'not found'})
    def do_POST(self):
        if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+TOKEN):return self.send_json(401,{'error':'authorization required'})
        if self.path not in ('/ai/chat','/ai/guide','/ai/blender'):return self.send_json(404,{'error':'not found'})
        try:
            if not self.headers.get('Content-Type','').lower().startswith('application/json'):raise ValueError('JSON required')
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=8192:raise ValueError('invalid body size')
            self.connection.settimeout(5); obj=json.loads(self.rfile.read(n)); q=obj['question']; idx=obj.get('step',0); tamil=obj.get('language','en')=='ta'; state=obj.get('context') if self.path=='/ai/blender' else None
            if not isinstance(q,str) or not 1<=len(q.strip())<=600 or type(idx) is not int or not 0<=idx<=100 or (state is not None and not isinstance(state,dict)):raise ValueError('invalid input')
            self.send_json(200,{'intent':predict(q),'guide':asdict(guide(q,[],idx,tamil,state))})
        except (ValueError,KeyError,TypeError,UnicodeError):self.send_json(400,{'error':'invalid request'})
        except Exception:self.send_json(500,{'error':'model or request failure'})
    def log_message(self,*args):pass
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler); print('Local API: http://127.0.0.1:8765 • Ctrl+C to stop');print('Bearer token:',TOKEN,flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
