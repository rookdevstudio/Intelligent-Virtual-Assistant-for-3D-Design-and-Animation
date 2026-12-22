import unittest
from unittest.mock import patch
from rookvision import local_ai

class SpinHelpTests(unittest.TestCase):
    @patch.object(local_ai,'generate',side_effect=AssertionError('No LLM needed'))
    def test_offline_guide(self,generate):
        for q in ('wine class','Wineglass','wine glass 360','வைன் கிளாஸ்','Wine goblet'):
            r=local_ai.answer({'question':q,'model_plan':True},{})
            self.assertTrue(r.get('spin'))
            self.assertIn('Spin 360°',r['text'])
            self.assertIn('Backspace',r['text'])
            self.assertIn('Use my image',r['text'])
        generate.assert_not_called()

    def test_tamil(self):
        r=local_ai.answer({'question':'wine glass','tamil':True},{})
        self.assertIn('புள்ளிகள்',r['text'])
        self.assertNotIn('plan',r)

