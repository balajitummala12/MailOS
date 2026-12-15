"""Local verification of mailbox-scoped 3.5 conversations and controls."""
import unittest,json
from unittest.mock import patch
from datetime import date
from zoneinfo import ZoneInfo
from test_mailos import app,call,browser
import conversation as chat
import test_workspace

class Chat35(unittest.TestCase):
    q=test_workspace.Tools.q
    tearDown=test_workspace.Tools.tearDown
    def setUp(self):
        test_workspace.Tools.setUp(self)
        self.q('start')
    def say(self,q):return self.q('chat',q=q)
    def turn(self):return self.q('history')[0]['turn']
    def live(self):
        with app.db() as c:
            c.execute('update accounts set auth=? where id=?',(app.seal(dict(refresh='sample')),self.a))
        mock=patch.object(app,'access',return_value='local')
        mock.start();self.addCleanup(mock.stop)
    def key(self):
        with patch.object(app,'complete',return_value='OK'):
            self.q('slot',i=0,provider='Groq',key='example',consent='yes')
    def test_profile(self):
        p=dict(aliases=['test name'],replies=['Sample identity'],style='fictional tone',brief='fictional format',lines=2,width=90,redirect='local',greeting='sample')
        self.q('voiceImport',profile=p)
        self.assertTrue(self.q('state')['voiceReady'])
        self.assertNotIn(p['style'],str(self.q('state')))
        self.assertEqual(self.say('Test Name?')['answer'],'Sample identity')
        self.q('create',name='member2',pw='example-only-987',word='fictional')
        other=browser()
        self.assertTrue(call(other,'login',name='member2',pw='example-only-987',word='fictional').is_success)
        self.assertEqual(call(other,'voiceImport',profile=p).status_code,403)
        self.assertEqual(call(other,'intro',q='test name').json()['answer'],'Sample identity')
        self.assertEqual(call(other,'like',a=self.a,turn=self.turn()).status_code,403)
    def test_general(self):
        self.key()
        with patch.object(app,'ai',return_value='Line one\nLine two\nLine three') as ai,patch.object(app,'gmail') as gmail:
            r=self.say('What is a binary tree?')
            self.assertEqual(len(r['answer'].splitlines()),2)
            self.assertFalse(r['refs'])
            self.assertNotIn('sample',json.loads(ai.call_args.args[2]))
            gmail.assert_not_called()
    def test_back(self):
        self.key()
        with patch.object(app,'ai',return_value='Summary [1]') as ai:
            self.assertEqual(self.say('Summarize my latest email')['refs'][0]['id'],'0')
            r=self.say('before that whats my recent email ?')
            self.assertEqual([x['id'] for x in r['refs']],['1'])
            self.assertIn('IST',r['refs'][0]['received'])
            self.assertNotIn('DBMS',ai.call_args.args[2])
            self.assertIn('internship',ai.call_args.args[2])
            self.assertEqual(self.say('When did this mail come?')['refs'][0]['id'],'1')
            self.assertEqual(ai.call_count,2)
    def test_previous_live(self):
        self.live()
        with patch.object(app,'gmail',side_effect=[dict(messages=[dict(id='0')]),dict(messages=[dict(id='1')])]) as api:
            r=self.say('what is my latest email')
            previous=self.say('before that whats my recent email ?')
            self.assertIn('before:'+str(r['refs'][0]['ts']),api.call_args.kwargs['params']['q'])
            self.assertEqual(previous['refs'][0]['id'],'1')
    def test_filters(self):
        z=ZoneInfo('Asia/Kolkata')
        q=chat.natural('Find internship emails with PDFs from 2024',z)
        self.assertIn('internship',q);self.assertIn('filename:pdf',q)
        self.assertIn('before:'+str(chat.epoch(date(2025,1,1),z)),q)
        self.assertEqual(chat.natural('Show all emails from Amazon',z),'from:"amazon"')
        self.assertEqual(chat.natural('Show unread emails from last year',z).split()[-1],'is:unread')
        self.assertIn('larger:10M',chat.natural('Find attachments larger than 10 MB',z))
        q=self.q('buildQuery',filters=dict(start='2024-01-01',end='2024-12-31',filename='pdf',Unread='yes',subject='results'))['query']
        self.assertIn('filename:"pdf"',q);self.assertIn('is:unread',q)
    def test_refine_live(self):
        self.live()
        with patch.object(app,'gmail',return_value=dict(messages=[dict(id='1')])) as gmail:
            self.say('Find all internship emails from 2024')
            self.say('Only show paid ones')
            self.say('Which ones are related to cybersecurity?')
            query=gmail.call_args.kwargs['params']['q']
            for term in ('cybersecurity','internship','stipend','before:'):self.assertIn(term,query)
    def test_earliest(self):
        self.live()
        with patch.object(app,'gmail',side_effect=lambda ac,path,params:dict(messages=[dict(id='5')] if int(params['q'].split('before:')[-1])>1499000000 else [])) as gmail:
            self.assertEqual(self.say('What was the first email I ever received?')['refs'][0]['id'],'5')
            self.assertLess(gmail.call_count,35)
    def test_comparison(self):
        self.say('latest')
        self.assertEqual(len(self.say('compare these emails')['refs']),5)
        self.assertEqual(self.say('Explain the second one')['refs'][0]['id'],'1')
    def test_actions(self):
        r=self.say('latest')
        turn=self.turn()
        self.assertTrue(self.q('like',turn=turn)['liked'])
        self.assertTrue(self.q('history')[0]['msg']['liked'])
        self.assertFalse(self.q('like',turn=turn)['liked'])
        req=dict(a=self.a,turn=turn,action='Archive',id='1')
        self.assertFalse(call(self.b,'mailAction',**req).is_success)
        self.assertTrue(call(self.b,'mailAction',confirmed=True,**req).is_success)
        self.assertNotIn('INBOX',self.q('open',id='1')['labels'])
        self.assertIn('Archive',self.q('history')[0]['msg']['q'])
        self.assertFalse(call(self.b,'mailAction',a=self.a,turn=turn,action='Summarize',id='5').is_success)
        self.q('mailAction',turn=turn,id='2',action='Create task',due='2027-03-01',confirmed=True)
        self.assertEqual(self.q('state')['tasks'][-1]['id'],'2')
        self.assertFalse(call(self.b,'mailAction',a=self.a,turn=turn,id='1',action='Draft reply').is_success)
    def test_full_count(self):
        self.live()
        pages=[dict(messages=[dict(id='0')],nextPageToken='few'),dict(messages=[dict(id='0'),dict(id='1')],nextPageToken='many'),dict(messages=[dict(id='2')])]
        with patch.object(app,'gmail',side_effect=pages) as gmail:
            self.say('search in:anywhere')
            turn=self.turn()
            self.assertEqual(self.q('walk',turn=turn)['n'],2)
            self.assertTrue(self.q('walk',turn=turn)['done'])
            self.assertEqual(self.q('walk',turn=turn)['n'],3)
            self.assertEqual(gmail.call_args.kwargs['params']['pageToken'],'many')
    def test_inventory(self):
        self.say('Analyze my entire mailbox')
        r=self.q('walk',turn=self.turn())
        self.assertEqual(r['n'],6)
        self.assertTrue(r['done'])
        self.assertEqual(sum(r['types'].values()),6)

