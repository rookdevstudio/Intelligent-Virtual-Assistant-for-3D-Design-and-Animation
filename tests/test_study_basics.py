import struct
import unittest
from pathlib import Path
from rookvision import studies
from rookvision.beginner import SHAPES

def preview_ids(path):
    data=path.read_bytes()
    offset=0
    while offset<len(data):
        start,end,count=struct.unpack_from('<HHI',data,offset)
        assert start<=end and count>0 and count%3==0
        yield start
        offset+=28+count*24
    assert offset==len(data)

class BeginnerStudies(unittest.TestCase):
    def test_shapes(self):
        assets=Path(__file__).resolve().parents[1]/'frontend/dist/studies'
        self.assertEqual(set(preview_ids(assets/'shapes.bin')),set(SHAPES.values()))
        for key,m in studies.STUDIES.items():
            stages=set(preview_ids(assets/(key+'.bin')))
            # The mug and flask finish by shading the completed mesh.
            final=len(m['chapters'])
            material_only={final} if key in ('mug','bottle') else set()
            self.assertEqual(stages,set(range(1,final+1))-material_only)
            self.assertEqual(stages|material_only,{r['preview'] for r in m['steps']})
            self.assertEqual(m['steps'][0]['keys'],'Shift+A → Mesh → '+m['parts'][0]['shape'])
            for p in m['parts']:
                row=m['steps'][p['index']]
                self.assertTrue(row['start'])
                self.assertEqual(row['mesh'],SHAPES[p['shape']])
                self.assertIn(p['shape'],row['keys'])
                self.assertIn('Shift+A',row['ta'])
                self.assertIn('Shift+A',row['en'])

    def test_bilingual(self):
        for key,m in studies.STUDIES.items():
            for ta in (False,True):
                plan=studies.plan(key,ta)
                self.assertEqual(len(plan),len(m['steps']))
                for row,item in zip(m['steps'],plan):
                    self.assertTrue(item['text'] and len(item['text'])<=460)
                    self.assertEqual(item['text'],row['ta' if ta else 'en'])
                    self.assertRegex(row['ta'],'[\u0b80-\u0bff]')
