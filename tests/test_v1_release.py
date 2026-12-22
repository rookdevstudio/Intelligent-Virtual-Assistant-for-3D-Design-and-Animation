import json, subprocess, sys, threading, unittest, urllib.request, zipfile
from pathlib import Path
from unittest.mock import patch
import web_studio

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.server=web_studio.make_server(0);self.worker=threading.Thread(target=self.server.serve_forever,daemon=True);self.worker.start();self.base='http://'+self.server.host_header
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.worker.join()
    def fetch(self,path):
        with urllib.request.urlopen(self.base+path,timeout=3) as r:return r.headers['Content-Type'],r.read()
    def test_shipped_ui_assets(self):
        for name,kind in [('/','text/html'),('/studio.js','text/javascript'),('/studio.css','text/css'),('/design.css','text/css'),('/favicon.png','image/png')]:
            mime,body=self.fetch(name);self.assertTrue(mime.startswith(kind));self.assertGreater(len(body),100)
        self.assertIn(b'V1.0',self.fetch('/')[1]);self.assertIn(b'/api/action',self.fetch('/studio.js')[1])
    def test_health_endpoint(self):
        result=json.loads(self.fetch('/api/health')[1])['checks'];self.assertTrue(result['Ready-to-run UI']['available']);self.assertTrue(result['ROOK-MIND weights']['available'])
    def test_startup_without_site_packages(self):
        # Check the same entry point in both a fresh checkout and a full AI setup.
        for flag in ('--check-core', '--check'):
            with self.subTest(flag=flag):
                r = subprocess.run([sys.executable, '-S', 'web_studio.py', flag],
                                   cwd=web_studio.ROOT, capture_output=True, timeout=20)
                full = web_studio.local_ai.installed()
                expected = 0 if flag == '--check-core' or full else 1
                self.assertEqual(r.returncode, expected, r.stderr + r.stdout)
                self.assertIn(b'Loaded', r.stdout)
                if flag == '--check-core':
                    self.assertIn(b'Core setup PASS', r.stdout)
                elif full:
                    self.assertIn(b'Qwen3 SHA-256 PASS', r.stdout)
                else:
                    self.assertIn(b'Local setup NEEDS ATTENTION', r.stdout)
    def test_offline_voice_validation(self):
        s=self.server.service
        with patch.object(s,'state',return_value=None),patch.object(s,'speak',return_value={'ok':True}) as speak:
            self.assertFalse(s.action({'action':'speak_offline','text':''})['ok']);self.assertFalse(s.action({'action':'speak_offline','text':'x'*2001})['ok']);self.assertTrue(s.action({'action':'speak_offline','text':'Test instruction','tamil':True})['ok']);speak.assert_called_once_with('Test instruction',True)
    def test_ack_notice(self):
        s=self.server.service;p={'session':'a'*32,'state':{},'workflow':{},'ack':''}
        with patch.object(s,'state',return_value=p),patch('web_studio.bridge.command',return_value='id'):
            s.send(p,'test');self.assertTrue(s.status()['pending']);p['ack']='id';r=s.status();self.assertFalse(r['pending']);self.assertIn('acknowledged',r['commandNote'])
    def test_extension_archive(self):
        with zipfile.ZipFile(web_studio.ROOT/'blender/ROOK_Vision_Blender_Extension.zip') as z:
            self.assertIsNone(z.testzip());self.assertIn('blender_manifest.toml',z.namelist());self.assertIn('studio_native.py',z.namelist())
if __name__=='__main__':unittest.main()
