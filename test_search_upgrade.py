import unittest
from unittest.mock import patch
import test_chat35 as base
from test_mailos import app
import conversation as chat
from zoneinfo import ZoneInfo
class Advanced(unittest.TestCase):
    setUp=base.Chat35.setUp
    tearDown=base.Chat35.tearDown
    q=base.Chat35.q
    say=base.Chat35.say
    live=base.Chat35.live
    key=base.Chat35.key
    turn=base.Chat35.turn
    def test_exact(self):
        with patch.object(app,'ai') as ai:
            r=self.say('search my whole mail and say whether i got any mail regarding internship ?')
            self.assertEqual([x['id'] for x in r['refs']],['1'])
            self.assertIn('in:anywhere',r['query'])
            self.assertNotIn('whether',r['query'])
            ai.assert_not_called()
    def test_expand(self):
        self.live()
        with patch.object(app,'gmail',side_effect=[{},dict(messages=[dict(id='1')])]) as api:
            r=self.say('search unread intership from amazon with pdf from 2024 excluding spam')
            self.assertEqual(api.call_count,2)
            for term in ['trainee','is:unread','filename:pdf','from:"amazon"','before:','-in:spam']:self.assertIn(term,r['query'])
    def test_dates(self):
        z=ZoneInfo('Asia/Kolkata')
        for t in ['from 2023 to 2025','from June 2023','between 2024-05-01 and 2024-08-01','last month']:
            q=chat.natural(t,z)
            self.assertIn('before:',q)
            self.assertIn('after:',q)
            self.assertNotIn('to:',q)
    def test_smart(self):
        self.key()
        with patch.object(app,'ai',side_effect=['["internship", "from:evil"]','[2,1]']):
            r=self.say('smart search hackathon')
            self.assertNotIn('evil',r['query'])
            self.assertEqual(len(r['refs']),2)
    def test_currency(self):
        _,rule=chat.money_filter('stipend above ₹10k')
        self.assertTrue(chat.money_matches('INR 12,000',rule))
        self.assertFalse(chat.money_matches('$12500 or Rs 9000',rule))
    def test_actions(self):
        self.say('search internship')
        for action in ('Thread history','Check security','Full details','Find similar'):
            result=self.q('mailAction',turn=self.turn(),action=action,id='1')
            self.assertTrue(result['answer'])
    def test_raw(self):
        query='from:example.com {subject:job subject:intern} -in:trash'
        self.assertEqual(self.say('search '+query)['query'],query)
    def test_latest(self):
        r=self.say('tell me about my latest internship email')
        self.assertEqual(r['refs'][0]['id'],'1')
        self.assertIn('recipient',r['refs'][0])
    def test_more_money(self):
        self.live()
        with patch.object(app,'gmail',side_effect=[dict(messages=[dict(id='1')],nextPageToken='two'),dict(messages=[dict(id='2')])]),patch.object(app,'content',side_effect=['₹500','₹12,000']):
            first=self.say('search stipend above ₹1000')
            self.assertNotIn('matches',first)
            self.assertEqual(self.say('more')['refs'][0]['id'],'2')

    def test_time_filter(self):
        from datetime import datetime
        z=ZoneInfo('Asia/Kolkata')
        self.assertEqual(chat.natural('after 2025-12-01 14:00',z),'after:'+str(int(datetime(2025,12,1,14,tzinfo=z).timestamp())))
