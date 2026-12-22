import json,threading,time,unittest,urllib.request,urllib.error
from unittest.mock import patch
from web_studio import make_server,Service
from rookvision import studio_link

class WebServiceTests(unittest.TestCase):
    def setUp(self):
        self.server=make_server(0);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.url='http://'+self.server.host_header
        self.patcher=patch('web_studio.bridge.fresh',return_value=None);self.fresh=self.patcher.start()
    def tearDown(self):
        self.patcher.stop();self.server.shutdown();self.server.server_close();self.thread.join()
    def get(self,path):
        with urllib.request.urlopen(self.url+path,timeout=3) as f:return json.load(f)
    def post(self,data,token=None,origin=None):
        headers={'Content-Type':'application/json'}
        if token:headers['X-Rook-Token']=token
        if origin:headers['Origin']=origin
        r=urllib.request.Request(self.url+'/api/action',data=json.dumps(data).encode(),headers=headers)
        with urllib.request.urlopen(r,timeout=3) as f:return json.load(f)
    def token(self):return self.get('/api/session')['token']
    def packet(self):return {'session':'a'*32,'state':{'pid':1,'version':'test-only'},'workflow':{'text':'Test','topic':'Rendering'},'ack':'','notice':'','speak':0}
    def test_disconnected_real_state(self):
        self.assertFalse(self.get('/api/state')['connected']);self.assertIsNone(self.get('/api/state')['packet'])
    def test_model_and_lessons(self):
        data=self.get('/api/lessons');self.assertEqual(len(data['topics']),22);self.assertEqual(data['model']['classes'],27)
    def test_offline_tamil(self):
        r=self.post({'action':'ask','topic':'Materials and color','tamil':True},self.token());self.assertTrue(r['offline']);self.assertEqual(len(r['steps']),5);self.assertTrue(any('\u0b80'<=c<='\u0bff' for c in r['steps'][0]['text']))
    def test_offline_inference(self):
        r=self.post({'action':'ask','question':'How to add materials in Blender?'},self.token());self.assertTrue(r['ok']);self.assertEqual(r['topic'],'Materials and color')
    def test_reject_unknown(self):
        self.assertFalse(self.post({'action':'ask','question':'zzzzzzzzz'},self.token())['ok'])
    def test_require_token(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.post({'action':'preview','enabled':True})
        self.assertEqual(e.exception.code,403)
    def test_cross_origin_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.post({'action':'preview','enabled':True},self.token(),'https://example.com')
        self.assertEqual(e.exception.code,403)
    def test_preview_opt_in_and_clear(self):
        self.assertFalse(self.get('/api/state')['preview']);self.assertTrue(self.post({'action':'preview','enabled':True},self.token())['ok']);self.assertTrue(self.get('/api/state')['preview']);self.post({'action':'preview','enabled':False},self.token());self.assertIsNone(self.get('/api/state')['frameTime'])
    def test_connect_and_commands(self):
        self.fresh.return_value=self.packet()
        with patch('web_studio.bridge.command',return_value='x') as command:
            self.assertTrue(self.get('/api/state')['connected']);r=self.post({'action':'ask','topic':'Rendering'},self.token());self.assertTrue(r['ok']);command.assert_called_once();self.assertTrue(self.get('/api/state')['pending']);self.assertFalse(self.post({'action':'next'},self.token())['ok']);self.fresh.return_value['ack']='x';self.assertFalse(self.get('/api/state')['pending'])
    def test_no_commands_disconnected(self):
        with patch('web_studio.bridge.command') as command:
            self.assertFalse(self.post({'action':'next'},self.token())['ok']);command.assert_not_called()
    def test_expired_state_hides_frame(self):
        svc=self.server.service;svc.preview=True;svc.frame=b'example';svc.frame_time=time.time();svc.frame_session='a'*32
        self.assertIsNone(self.get('/api/state')['frameTime'])
        with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(self.url+'/api/frame',timeout=3)
        self.assertEqual(e.exception.code,404)

if __name__=='__main__':unittest.main()
