import unittest
from unittest.mock import patch
import test_chat35 as base
from test_mailos import app
class Details(unittest.TestCase):
    setUp=base.Chat35.setUp
    tearDown=base.Chat35.tearDown
    q=base.Chat35.q
    say=base.Chat35.say
    live=base.Chat35.live
    key=base.Chat35.key
    turn=base.Chat35.turn
    def test_latest(self):
        r=self.say('DETAILS latest')
        self.assertEqual([v['id'] for v in r['refs']],['0'])
        for name in ['Summary','Key details','Thread history','Estimated priority','Deadline or expiry','Recommendation']:
            self.assertIn('**'+name+'**',r['answer'])
    def test_follow(self):
        self.say('latest')
        for q in ['details #2','DETAILS']:
            self.assertEqual(self.say(q)['refs'][0]['id'],'1')
    def test_action(self):
        self.say('latest')
        r=self.q('mailAction',turn=self.turn(),id='1',action='Full details')
        self.assertIn('**Recommendation**',r['answer'])
    def test_provider(self):
        self.key()
        with patch.object(app,'ai',return_value='Key excerpts\n...'),patch.object(app,'read_message',return_value=dict(body='Save up to 50% off computers. Use code YEARENDSALE\n₹323,891\n₹159,990',formatted='<a href="https://shop.example/path">shop</a>',notice='')):
            a=self.say('DETAILS latest')['answer']
            for x in ['50%', 'YEARENDSALE','shop.example','159,990','**Summary**']:self.assertIn(x,a)
            self.assertNotIn('Key excerpts',a)
    def test_from(self):
        self.live()
        with patch.object(app,'gmail',side_effect=[dict(messages=[dict(id='1')]),dict(messages=[])]) as g:
            r=self.say('DETAILS latest from Lenovo')
            self.assertIn('lenovo',g.call_args_list[0].kwargs['params']['q'].lower())
            self.assertEqual(r['refs'][0]['id'],'1')
