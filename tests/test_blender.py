import unittest, pathlib, importlib.util, json
from rookvision.blender_lessons import LESSONS, lesson_step, context_hint
from rookvision.core import Element, local_step, valid_box
class BlenderTests(unittest.TestCase):
    def test_topics(self): self.assertGreaterEqual(len(LESSONS),22)
    def test_bilingual(self):
        for topic,steps in LESSONS.items():
            for i,(en,ta) in enumerate(steps):
                self.assertEqual(lesson_step(topic,i),en); self.assertEqual(lesson_step(topic,i,True),ta); self.assertTrue(en and ta)
                self.assertTrue(any('\u0b80'<=c<='\u0bff' for c in ta))
    def test_bounds(self):
        with self.assertRaises(IndexError): lesson_step('Navigation',-1)
        with self.assertRaises(IndexError): lesson_step('Navigation',99)
    def test_camera(self): self.assertIn('No active',context_hint({'camera':False},'Rendering'))
    def test_camera_ready(self): self.assertEqual(context_hint({'camera':True},'Rendering'),'')
    def test_mesh(self): self.assertIn('mesh',context_hint({'object_type':'LIGHT'},'UV unwrapping'))
    def test_mode(self): self.assertIn('Object Mode',context_hint({'object_type':'MESH','mode':'EDIT_MESH'},'Modifiers / subdivision'))
    def test_empty_context(self): self.assertEqual(context_hint({},'Rendering'),'')
    def test_shared(self): self.assertEqual(pathlib.Path('rookvision/blender_lessons.py').read_bytes(),pathlib.Path('blender/rook_vision_tutor/lessons.py').read_bytes())
    def test_exact(self): self.assertEqual(local_step('Save as PDF',[Element(1,'Save','Button',(0,0,1,1)),Element(2,'Save as PDF','Button',(0,0,1,1))]).target,2)
    def test_bad_box(self): self.assertFalse(valid_box(None,10,10)); self.assertFalse(valid_box((False,0,1,1),10,10))
