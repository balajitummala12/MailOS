import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo
import test_chat35 as base
from test_mailos import app
import conversation as chat
class Summary39(unittest.TestCase):
    setUp=base.Chat35.setUp
    tearDown=base.Chat35.tearDown
    q=base.Chat35.q
    say=base.Chat35.say
    turn=base.Chat35.turn
    def test_direct(self):
        self.say('latest')
        a=self.say('standard summary #2')
        self.assertEqual(a['refs'][0]['id'],'1')
        self.assertEqual(len(a['answer'].splitlines()),20)
        self.assertIn('Not stated',a['answer'])
        self.assertIn('IST',a['answer'])
        self.assertNotIn('Amounts mentioned',a['answer'])
        r=self.say('quick summary')
        self.assertEqual(r['mode'],'Quick brief')
        self.assertEqual(r['refs'][0]['id'],'1')
    def test_choices(self):
        for style in chat.STYLES:
            r=self.q('chat',q='summarize my latest email',style=style,fields='AG')
            self.assertEqual(r['refs'][0]['id'],'0')
            if style=='Custom':self.assertEqual(len(r['answer'].splitlines()),2)
    def test_menu(self):
        self.say('latest')
        r=self.q('mailAction',turn=self.turn(),id='1',action='Summarize',style='Custom',fields='AH')
        self.assertEqual(len(r['answer'].splitlines()),2)
        self.assertEqual(r['refs'][0]['id'],'1')
    def test_education(self):
        with patch.object(app,'read_message',return_value={'body':'Enroll in the Cloud accelerator cohort. Enrollment closes 25 December 2026. Get a certification voucher.','formatted':'','notice':''}):
            a=self.say('Standard Summary latest')['answer']
            self.assertIn('Education and career',a)
            self.assertIn('2026-12-25',a)
            self.assertNotIn('final price',a)
    def test_phrases(self):
        z=ZoneInfo('Asia/Kolkata')
        q=chat.natural('Show emails received between January 2024 and December 2025',z)
        self.assertEqual(q.count('after:'),1)
        self.assertEqual(q.count('before:'),1)
        self.assertIn('before:1767205800',q)
        self.assertEqual(chat.natural('Find emails mentioning scholarships or financial assistance',z),chat.AID)
        self.assertEqual(chat.natural('Find emails regarding job applications, recruitment and placements',z),chat.JOBS)
        q=chat.natural("Find emails related to internships even if the word internship isn't mentioned",z)
        self.assertIn('apprenticeship',q)
        self.assertNotIn('mentioned',q)
        self.assertEqual(chat.universal('from:test@example.org',z),'from:test@example.org')
    def test_body_ranking(self):
        rows=[dict(id='1',subject='Insurance sale',body='Discount'),dict(id='2',subject='Opportunity',body='student trainee'),dict(id='3',subject='Paid internship')]
        rank=chat.evidence_rank({},None,rows,chat.GROUPS['internships'])
        self.assertEqual([r['id'] for r in rows],['3','2','1'])
        self.assertIn('Unverified',rank['1'][1])
