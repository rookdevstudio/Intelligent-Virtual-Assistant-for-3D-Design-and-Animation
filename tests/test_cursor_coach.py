import unittest, importlib.util
from pathlib import Path
from rookvision.live import popup_position, ClickEdge
p=Path(__file__).resolve().parents[1]/'blender/rook_vision_tutor/tool_tips.py'
spec=importlib.util.spec_from_file_location('tool_tips',p); tips=importlib.util.module_from_spec(spec);spec.loader.exec_module(tips)
class CursorTests(unittest.TestCase):
    def test_normal(self):self.assertEqual(popup_position(100,100,200,100,(0,0,1000,800)),(122,122))
    def test_bottom_right(self):self.assertEqual(popup_position(990,790,200,100,(0,0,1000,800)),(768,668))
    def test_negative_screen(self):self.assertEqual(popup_position(-500,100,200,100,(-1000,0,1000,800)),(-478,122))
    def test_click_edge(self):
        e=ClickEdge();self.assertEqual([e.update(v) for v in [0,1,1,0,1]],[False,True,False,False,True])
    def test_known_tool(self):self.assertIn('G',tips.tool_tip('builtin.move'))
    def test_operator_alias(self):self.assertIn('Ctrl+R',tips.tool_tip('MESH_OT_loopcut_slide'.split('_OT_')[-1]))
    def test_unknown(self):self.assertIsNone(tips.tool_tip('unknown'))
    def test_tamil(self):self.assertNotEqual(tips.tool_tip('builtin.move',True),tips.tool_tip('builtin.move'))
    def test_viewport_position(self):self.assertEqual(tips.position(990,10,200,100,1000,800),(770,30))
    def test_all_bilingual(self):self.assertTrue(all(len(v)==2 and all(v) for v in tips.TIPS.values()))
