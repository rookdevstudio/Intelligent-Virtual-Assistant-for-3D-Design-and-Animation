import unittest
from rookvision import tutor
from unittest.mock import patch

class TutorTests(unittest.TestCase):
    def setUp(self):
        no_model=patch.object(tutor,'MODEL',tutor.DB.with_suffix('.absent'))
        no_model.start()
        self.addCleanup(no_model.stop)

    def test_course(self):
        for i,n in enumerate(tutor.order):
            topic=tutor.topics[n]
            self.assertEqual(tutor.answer({'question':topic},{})['topic'],topic)
            if i:
                self.assertEqual(tutor.answer({'question':'next','previous':tutor.topics[tutor.order[i-1]]},{})['topic'],topic)

    def test_labs(self):
        for lab in tutor.LABS:
            r=tutor.answer({'question':lab,'tamil':True},{})
            self.assertEqual(r['lab'],lab)
            self.assertRegex(r['text'],'[அ-ஹ]')
            self.assertTrue(r['refs'])
        self.assertIn('physics/cloth',tutor.search('cloth simulation')[0]['path'])
        self.assertIn('animation/drivers',tutor.search('Drivers')[0]['path'])

    def test_sources(self):
        for q in ('bpy.ops.mesh','Boolean Modifier','Subsurface Scattering'):
            r=tutor.answer({'question':q},{})
            self.assertIsNone(r['topic'])
            self.assertEqual(r['refs'][0]['title'],q)
            self.assertTrue(tutor.read_page(r['refs'][0]['id'])['body'])
        self.assertFalse(tutor.search('"; -- ***'))

    def test_tamil(self):
        r=tutor.answer({'question':'கலர் மாற்றுவது எப்படி?'},{})
        self.assertEqual(r['topic'],'Materials and color')
        self.assertRegex(r['text'],'[அ-ஹ]')

