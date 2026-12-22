import unittest
from unittest.mock import patch
from rookvision import local_ai as ai
from rookvision.modeling import card


class LocalAssistant(unittest.TestCase):
    def test_projects(self):
        for q in ('coffee mug','பாட்டில்','நாற்காலி','bevel','retopology'):
            self.assertTrue(card(q)[0])
            self.assertNotEqual(card(q)[1],card(q,True)[1])

    @patch.object(ai,'installed',return_value=False)
    def test_no_weights(self,_):
        answer=ai.answer(dict(question='mug eppadi panrathu',tamil=True),{})
        self.assertIn('கோப்பை',answer['text'])
        self.assertIn('unavailable',answer['engine'])

    @patch.object(ai,'installed',return_value=True)
    @patch.object(ai,'generate',return_value='Inspect the shoulder under side light.')
    def test_advice(self,gen,_):
        result=ai.answer(dict(question='How to make a bottle?',turns=[dict(q='previous',text='old')]),dict(mode='OBJECT'))
        self.assertIn('AI tip',result['text'])
        self.assertTrue(result['generated'])
        self.assertIn('mode=OBJECT',gen.call_args.args[0])
        self.assertIn('previous',gen.call_args.args[0])
        self.assertNotIn('action',result)

    @patch.object(ai,'installed',return_value=True)
    @patch.object(ai,'generate',side_effect=OSError)
    def test_failure(self,gen,_):
        result=ai.answer(dict(question='How to make a bottle?'),{})
        self.assertIn('Solidify',result['text'])
        self.assertFalse(ai.LOCK.locked())
        self.assertIn('unavailable',result['engine'])

    @patch.object(ai,'generate',side_effect=AssertionError)
    def test_lesson_fast_path(self,gen):
        self.assertEqual(ai.answer(dict(question='Navigation'),{})['topic'],'Navigation')
        gen.assert_not_called()

