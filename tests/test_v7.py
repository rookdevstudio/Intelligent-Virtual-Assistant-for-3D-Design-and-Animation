import tempfile, unittest, json, importlib.util
from pathlib import Path
from rookvision.context_link import publish,read_context,remove_context,normalize
from rookvision.preferences import load_preferences,save_preferences,DEFAULTS
from rookvision.core import Element,local_step
from rookvision.guide import guide
from rookvision.blender_lessons import context_hint,LESSONS
from rookvision.diagnostics import checks
p=Path(__file__).resolve().parents[1]/'blender/rook_vision_tutor/tool_tips.py'
spec=importlib.util.spec_from_file_location('tips_v7',p); tips=importlib.util.module_from_spec(spec);spec.loader.exec_module(tips)
class ContextTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)/'context.json';self.state={'mode':'OBJECT','object_type':'MESH','camera':True,'material_count':2,'tool':'builtin.move','version':'5.x','private_name':'not shared'}
    def test_roundtrip(self):
        publish(self.state,self.path,100);self.assertEqual(read_context(self.path,102),normalize(self.state));self.assertNotIn('private_name',self.path.read_text())
    def test_expired(self):
        publish(self.state,self.path,100);self.assertIsNone(read_context(self.path,105))
    def test_future(self):
        publish(self.state,self.path,100);self.assertIsNone(read_context(self.path,99))
    def test_corrupt(self):
        self.path.write_text('{');self.assertIsNone(read_context(self.path,100))
    def test_invalid_camera(self):
        with self.assertRaises(ValueError):publish(dict(self.state,camera='yes'),self.path)
    def test_invalid_count(self):
        with self.assertRaises(ValueError):publish(dict(self.state,material_count=True),self.path)
    def test_remove(self):
        publish(self.state,self.path,100);remove_context(self.path);self.assertIsNone(read_context(self.path,100))
    def test_oversize(self):
        self.path.write_text(' '*8193);self.assertIsNone(read_context(self.path,100))
    def test_bad_age(self):
        self.path.write_text(json.dumps({'schema':1,'updated':float('nan'),'state':self.state}));self.assertIsNone(read_context(self.path,100))
    def test_settings(self):
        save_preferences({'language':'Tamil','motion':False,'secret':'discard'},self.path);x=load_preferences(self.path);self.assertEqual(x['language'],'Tamil');self.assertFalse(x['motion']);self.assertNotIn('secret',self.path.read_text())
    def test_settings_invalid(self):
        self.path.write_text('{"motion":"false","language":"invalid"}');self.assertEqual(load_preferences(self.path),DEFAULTS)
class GuidanceTests(unittest.TestCase):
    def test_camera_can_be_added(self):self.assertEqual(context_hint({'camera':False},'Camera setup'),'')
    def test_camera_missing_render(self):self.assertIn('No active',context_hint({'camera':False},'Rendering'))
    def test_unknown_camera(self):self.assertEqual(context_hint({'mode':'OBJECT'},'Rendering'),'')
    def test_material_steps(self):self.assertEqual(len(LESSONS['Materials and color']),4)
    def test_ocr_not_button(self):self.assertIsNone(local_step('File',[Element(1,'File','OCR text',(0,0,10,10),'OCR')]).target)
    def test_ocr_not_model_target(self):self.assertIsNone(guide('convert word to pdf',[Element(1,'File','OCR text',(0,0,10,10),'OCR')]).target)
    def test_shortcut(self):self.assertIn('Extrude',tips.shortcut_tip('E','EDIT_MESH'))
    def test_wrong_mode(self):self.assertIsNone(tips.shortcut_tip('E','OBJECT'))
    def test_control_shortcut(self):self.assertIn('Loop Cut',tips.shortcut_tip('R','EDIT_MESH',ctrl=True))
    def test_unknown_shortcut(self):self.assertIsNone(tips.shortcut_tip('E','EDIT_MESH',alt=True))
    def test_expanded_tips(self):self.assertEqual(len(tips.TIPS),34)
    def test_diagnostics(self):self.assertIn(('Cloud AI','Not required'),checks())
    def test_model_unchanged(self):self.assertEqual(Path('rookvision/mind_weights.json').read_bytes(),Path('blender/rook_vision_tutor/mind_weights.json').read_bytes())
