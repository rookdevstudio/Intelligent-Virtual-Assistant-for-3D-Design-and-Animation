import unittest,tempfile,json
from pathlib import Path
from rookvision.core import *
class Tests(unittest.TestCase):
    def setUp(self): self.e=[Element(1,'File','Button',(0,0,10,10)),Element(2,'Save as PDF','Button',(20,0,40,10))]
    def test_valid(self): self.assertTrue(valid_box((0,0,10,10),10,10))
    def test_invalid(self): self.assertFalse(valid_box((-1,0,10,10),10,10))
    def test_empty(self): self.assertFalse(valid_box((0,0,0,1),10,10))
    def test_ground(self): self.assertEqual(parse_step('{"instruction":"Click File","target":1}',self.e).target,1)
    def test_unknown(self): self.assertIsNone(parse_step('{"instruction":"Click","target":88}',self.e).target)
    def test_bool(self): self.assertIsNone(find_target(self.e,True))
    def test_done(self): self.assertIsNone(parse_step('{"instruction":"Done","target":1,"done":true}',self.e).target)
    def test_invalid_model(self):
        with self.assertRaises(ValueError):parse_step('{"instruction":7}',self.e)
    def test_rule(self):self.assertEqual(local_step('Save as PDF',self.e).target,2)
    def test_no_match(self):self.assertIsNone(local_step('unknown',self.e).target)
    def test_ambiguous(self):self.assertIsNone(local_step('File and Save as PDF',self.e).target)
    def test_metric(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'m.db';record_metric(p,'rules',.1,'success');self.assertEqual(metrics(p),[('rules',1,100.0,1)])
if __name__=='__main__':unittest.main()
