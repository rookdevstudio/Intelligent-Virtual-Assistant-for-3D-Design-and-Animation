import unittest, json, threading, urllib.request, urllib.error
from pathlib import Path
from rookvision.mind import predict,load_model
from rookvision.guide import guide
from rookvision.core import Element
from local_api import Handler,TOKEN,ThreadingHTTPServer
class MindTests(unittest.TestCase):
    def test_weights(self): self.assertEqual(len(load_model()['labels']),27)
    def test_english(self): self.assertEqual(predict('add a camera')['topic'],'Camera setup')
    def test_tamil(self): self.assertEqual(predict('material color மாற்று')['topic'],'Materials and color')
    def test_unknown(self): self.assertIsNone(predict('tell me a joke')['topic'])
    def test_empty(self): self.assertIsNone(predict('')['topic'])
    def test_progress(self):
        self.assertNotEqual(guide('render the scene',[],0).instruction,guide('render the scene',[],1).instruction)
        self.assertTrue(guide('render the scene',[],100).done)
    def test_context(self): self.assertIn('No active',guide('render the scene',[],0,state={'camera':False}).instruction)
    def test_ground(self):
        e=Element(1,'File','MenuItem',(1,1,10,10)); self.assertEqual(guide('convert word to pdf',[e]).target,1)
    def test_ambiguous(self):
        e=[Element(i,'File','Button',(1,1,10,10)) for i in (1,2)]; self.assertIsNone(guide('convert word to pdf',e).target)
    def test_tamil_guide(self):self.assertTrue(any('\u0b80'<=c<='\u0bff' for c in guide('render the scene',[],0,True).instruction))
    def test_extension_model(self):self.assertEqual(Path('rookvision/mind_weights.json').read_bytes(),Path('blender/rook_vision_tutor/mind_weights.json').read_bytes())
    def test_report(self):
        r=json.loads(Path('training/evaluation.json').read_text(encoding='utf8')); self.assertEqual(r['correct'],sum(predict(x['text'])['topic']==x['expected'] for x in r['results']))
class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);cls.url='http://127.0.0.1:'+str(cls.server.server_port); cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,body,auth=True):
        headers={'Content-Type':'application/json'}
        if auth:headers['Authorization']='Bearer '+TOKEN
        with urllib.request.urlopen(urllib.request.Request(self.url+'/ai/guide',data=json.dumps(body).encode(),headers=headers),timeout=5) as r:return json.load(r)
    def test_health(self):
        with urllib.request.urlopen(self.url+'/health',timeout=5) as r:self.assertTrue(json.load(r)['offline'])
    def test_guide(self):self.assertEqual(self.request({'question':'render the scene'})['intent']['topic'],'Rendering')
    def test_unauthorized(self):
        with self.assertRaises(urllib.error.HTTPError) as c:self.request({'question':'render'},False)
        self.assertEqual(c.exception.code,401)
    def test_invalid(self):
        with self.assertRaises(urllib.error.HTTPError) as c:self.request({'question':'render','step':True})
        self.assertEqual(c.exception.code,400)
