import unittest,tempfile,time
from unittest.mock import patch
from pathlib import Path
from rookvision.workflow import Workflow,steps_for,LESSONS,verified
from rookvision import studio_link as link
class WorkflowTests(unittest.TestCase):
    def setUp(self):self.f=Workflow();self.s={'mode':'OBJECT','object_type':'MESH','properties':'OBJECT','has_material':False,'shading':'SOLID','camera':False,'selected_faces':0}
    def test_materials_wait_for_tab(self):
        self.f.start('Materials and color');self.f.tick(self.s);self.assertEqual(self.f.index,1);self.assertFalse(self.f.advance(self.s,True))
    def test_materials_complete(self):
        self.f.start('Materials and color');self.s.update(properties='MATERIAL',has_material=True);self.f.tick(self.s);self.assertEqual(self.f.index,3);self.f.tick(self.s);self.assertEqual(self.f.index,3);self.assertTrue(self.f.advance(self.s,True));self.s['shading']='MATERIAL';self.f.tick(self.s);self.assertEqual(self.f.view(self.s)['kind'],'done');self.assertFalse(self.f.advance(self.s,True))
    def test_back_holds(self):
        self.f.start('Materials and color');self.f.tick(self.s);self.f.back();self.f.tick(self.s);self.assertEqual(self.f.index,0);self.assertTrue(self.f.advance(self.s,True))
    def test_camera(self):
        self.f.start('Camera setup');self.f.tick(self.s);self.assertEqual(self.f.index,1);self.s['camera']=True;self.f.tick(self.s);self.assertEqual(self.f.index,2)
    def test_no_false_face(self):
        self.f.start('Edit mesh / extrusion');self.s.update(mode='EDIT_MESH',face_mode=False,selected_faces=5);self.f.tick(self.s);self.assertEqual(self.f.index,2);self.s['face_mode']=True;self.f.tick(self.s);self.assertEqual(self.f.index,3)
    def test_all_lessons(self):
        for topic in LESSONS:self.assertTrue(steps_for(topic))
    def test_cancel(self):
        self.f.start('Rendering');self.f.cancel();self.assertEqual(self.f.view(self.s)['kind'],'idle')
    def test_tamil(self):
        self.f.start('Materials and color',True);self.assertIn('தேர்வு',self.f.view(self.s)['text'])
    def test_unknown(self):
        with self.assertRaises(ValueError):self.f.start('Make everything')
class LinkTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);p=patch.object(link,'data_dir',return_value=Path(self.tmp.name));p.start();self.addCleanup(p.stop);self.session='a'*32
    def test_roundtrip(self):
        link.send('state',self.session,workflow={});self.assertEqual(link.fresh('state')['session'],self.session)
    def test_expiry(self):
        link.send('state',self.session);self.assertIsNone(link.fresh('state',now=time.time()+10))
    def test_command(self):
        ident=link.command(self.session,'start',topic='Materials and color');self.assertEqual(link.fresh('command')['id'],ident)
    def test_reject_action(self):
        with self.assertRaises(ValueError):link.command(self.session,'exec')
    def test_corrupt(self):
        link.path('state').write_text('{');self.assertIsNone(link.fresh('state'))
    def test_remove(self):
        link.send('state',self.session);link.remove('state');self.assertIsNone(link.fresh('state'))
