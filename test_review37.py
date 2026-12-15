import json, unittest
from unittest.mock import patch
import test_chat35 as base
from test_mailos import app,call
import conversation as chat
import priority_engine as tri

class Review37(unittest.TestCase):
    setUp=base.Chat35.setUp
    tearDown=base.Chat35.tearDown
    q=base.Chat35.q
    say=base.Chat35.say
    live=base.Chat35.live
    key=base.Chat35.key
    turn=base.Chat35.turn
    def finish(self,q):
        r=self.say(q)
        self.assertEqual(r.get('scan'),'review',r)
        turn=self.turn()
        for i in range(10):
            if self.q('walk',turn=turn)['done']:break
        result=self.q('history')[0]['msg']
        self.assertTrue(result['progress']['done'])
        return result
    def test_creator(self):
        for q in ['who made you soo','who is your creator','ur designed by','who created you?']:
            self.assertEqual(self.say(q)['answer'],'I was created by the MailOS contributors.')
        for q in ['who are you','your purpose is','introduce yourself','what are you']:
            self.assertNotIn('MailOS contributors',self.say(q)['answer'])
    def test_select(self):
        self.key()
        self.say('latest')
        with patch.object(app,'ai',return_value='Confirm your slot 【1†excerpt】\nCreated by the MailOS contributors') as ai:
            r=self.say('summarize email 2')
            self.assertEqual(r['refs'][0]['id'],'1')
            self.assertEqual(len(json.loads(ai.call_args.args[2])['sample']),1)
            self.assertNotIn('DBMS',ai.call_args.args[2])
            self.assertEqual(r['answer'],'Confirm your slot [1]')
    def test_named(self):
        self.say('latest')
        r=self.say('summarize the Cloud Club mail')
        self.assertEqual([x['id'] for x in r['refs']],['1'])
        self.assertIn('interview',r['answer'])
    def test_disambiguation(self):
        self.say('latest')
        with patch.object(app,'ai') as ai:
            self.assertIn('Which email',self.say('summarize it')['answer'])
            ai.assert_not_called()
    def test_body(self):
        out=chat.excerpt('Hello\n'+'abc '*10000+'\nSubmit by Monday.\n'+'end '*20000)
        self.assertIn('Monday',out)
        self.assertLessEqual(len(out),9000)
    def test_order(self):
        r=self.finish('historical search')
        self.assertEqual([x['id'] for x in r['refs']],list('54321'))
        self.assertEqual(self.say('more')['refs'][0]['id'],'0')
    def test_paused(self):
        self.say('exhaustive search')
        t=self.turn()
        self.assertFalse(self.q('walk',turn=t)['done'])
        self.assertEqual(self.q('history')[0]['msg']['progress']['reviewed'],4)
        self.assertTrue(self.q('walk',turn=t)['done'])
        self.assertEqual(self.q('walk',turn=t)['reviewed'],6)
    def test_cancel(self):
        self.say('exhaustive search')
        t=self.turn()
        self.q('walk',turn=t)
        self.assertTrue(self.q('cancelReview',turn=t)['cancelled'])
        self.assertTrue(self.q('walk',turn=t)['cancelled'])
    def test_profile_limit(self):
        self.q('reviewSettings',profile=dict(skills='DevOps',limit='2'))
        self.assertTrue(self.finish('exhaustive search')['progress']['limited'])
        self.assertEqual(self.q('reviewSettings')['profile']['skills'],'DevOps')
    def test_saved(self):
        self.say('search internship')
        self.say('save search')
        self.assertIn('internship',self.say('saved searches')['answer'])
        self.assertEqual(self.finish('run saved search 1')['refs'][0]['id'],'1')
    def test_week(self):
        r=self.finish('tell me about all the emails in this week i received ?')
        self.assertGreaterEqual(r['progress']['reviewed'],1)
        self.assertEqual(r['progress']['reviewed'],r['progress']['bodies'])
    def test_trackers(self):
        for q in ('daily briefing','opportunity tracker','application tracker','deadline tracker','reply tracker','financial overview','security overview'):
            self.finish(q)
    def test_priority_live(self):
        self.live()
        with patch.object(app,'gmail',side_effect=[dict(messages=[dict(id='5')],nextPageToken='p2'),dict(messages=[dict(id='1')]),dict(messages=[dict(id='1',internalDate='1000',labelIds=['INBOX'])])]) as gmail:
            r=self.finish('tell me like priority wise whats the most important mail i need to see')
            self.assertEqual(r['refs'][0]['id'],'1')
            self.assertEqual(gmail.call_args_list[1].kwargs['params']['pageToken'],'p2')
            self.assertEqual(r['progress']['reviewed'],2)
    def test_security(self):
        with app.db() as c:
            x=chat.local(c,self.a,'5')
        x.update(subject='New device login detected',labels=['UNREAD'])
        r=tri.assess(x,'',chat.ZoneInfo('Asia/Kolkata'),app.now())
        self.assertIn(r['level'],['High','Critical'])
    def test_stipend(self):
        self.assertEqual(tri.stipend('Monthly stipend ₹20k to ₹45k\nPrize ₹50000'),45000)
    def test_scope(self):
        self.say('daily briefing')
        self.assertFalse(call(self.b,'walk',a='other-account',turn=self.turn()).is_success)

    def test_group(self):
        with app.db() as c:
            c.execute("insert into mail select a,'dup',ts-20,meta from mail where a=? and id='0'",(self.a,))
        r=self.finish('rank search dbms')
        self.assertEqual(len(r['refs']),1)
        self.assertEqual(len(self.say('show duplicates #1')['refs']),2)
    def test_personal(self):
        self.q('reviewSettings',profile={'skills':'DevOps'})
        self.say('search internship')
        self.assertIn('Matches skills',self.say('am i eligible for it?')['answer'])
    def test_page(self):
        self.say('historical search')
        self.q('walk',turn=self.turn())
        self.assertEqual(self.say('next result')['refs'][0]['id'],'4')
        self.assertEqual(self.say('previous result')['refs'][0]['id'],'5')
