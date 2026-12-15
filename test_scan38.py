import unittest,base64
from unittest.mock import patch
import test_review37 as base
from test_mailos import app,call
import search_engine as se
from zoneinfo import ZoneInfo

def message(mid,plain='A receipt',rich='<p>Remote internship ₹20,000</p>'):
    def part(kind,v):
        return dict(mimeType=kind,body={'data':base64.urlsafe_b64encode(v.encode()).decode()})
    return dict(id=mid,internalDate='1760000000000',threadId=mid,labelIds=['TRASH'],payload=dict(mimeType='multipart/alternative',headers=[dict(name='Subject',value='Confirmation')],parts=[part('text/plain',plain),part('text/html',rich)]))

class Accuracy(unittest.TestCase):
    setUp=base.Review37.setUp
    tearDown=base.Review37.tearDown
    q=base.Review37.q
    say=base.Review37.say
    live=base.Review37.live
    key=base.Review37.key
    turn=base.Review37.turn
    finish=base.Review37.finish
    def fake(self,count=3,changed=False,missing=False,empty=False):
        self.live()
        seen=[]
        def google(ac,path,params):
            if path=='profile':return dict(messagesTotal=count,historyId=str(int(changed and bool(seen))))
            if path=='messages':
                self.assertNotIn('q',params)
                self.assertEqual(params['includeSpamTrash'],'true')
                if 'pageToken' not in params:return dict(messages=[dict(id='a'),dict(id='b')],nextPageToken='two')
                return dict(messages=[dict(id='b'),dict(id='c')])
            mid=path.split('/')[-1]
            seen.append(mid)
            if mid=='b' and missing:raise app.HTTPException(400,'Gone (404)')
            if mid=='b' and empty:return message(mid,'','')
            return message(mid,'X'*51000+' this is the very end' if mid=='a' else 'Just a receipt')
        mock=patch.object(app,'gmail',side_effect=google)
        mock.start();self.addCleanup(mock.stop)
        return seen
    def test_full(self):
        seen=self.fake()
        r=self.finish('Full mailbox scan for body:"very end" AND (internship OR trainee) AND amount:>=15000 AND in:trash')
        self.assertEqual(sorted(seen),list('abc'))
        self.assertTrue(r['progress']['verified'])
        self.assertEqual(r['progress']['duplicates'],1)
        self.assertEqual([i['id'] for i in r['refs']],['a'])
    def test_changed(self):
        self.fake(changed=True)
        self.assertFalse(self.finish('full mailbox scan')['progress']['verified'])
    def test_wrong_count(self):
        self.fake(count=9)
        self.assertFalse(self.finish('scan my entire mailbox')['progress']['verified'])
    def test_missing(self):
        self.fake(missing=True)
        s=self.finish('full mailbox scan')['progress']
        self.assertFalse(s['verified'])
        self.assertEqual(s['failed'],1)
    def test_empty(self):
        self.fake(empty=True)
        s=self.finish('full mailbox scan')['progress']
        self.assertEqual(s['unreadable'],1)
        self.assertFalse(s['verified'])
    def test_limit(self):
        self.q('reviewSettings',profile={'limit':'2'})
        self.fake()
        s=self.finish('full mailbox scan')['progress']
        self.assertEqual((s['listed'],s['reviewed'],s['verified']),(3,2,False))
    def test_month(self):
        self.assertIn('Monthly briefing',self.finish('monthly briefing')['answer'])
    def test_purchase(self):
        with patch.object(app,'ai') as ai:
            self.say('purchases')
            self.assertIn('order receipt',self.say('tell me last 10')['query'])
            self.assertIn('order receipt',self.say('i mean last 10 purchase mails')['query'])
            ai.assert_not_called()
    def test_malformed(self):
        with self.assertRaises(app.HTTPException):se.expression('from:a AND (x OR y')
    def test_quick(self):
        with patch.object(app,'read_message') as reader:
            r=self.finish('whats the most important mail i need to see ?')
            self.assertLessEqual(r['plan']['limit'],25)
            reader.assert_not_called()
    def test_filters(self):
        x=dict(labels=['UNREAD'],subject='Safety',sender='Shop',to='Me',ts=1760000000,files=[dict(name='test.pdf')])
        t=se.expression('(subject:safety OR from:b) AND NOT body:expired AND has:attachment AND file:pdf AND is:unread AND after:2020-01-01')
        self.assertTrue(se.satisfies(t,x,'Hello',ZoneInfo('Asia/Kolkata')))
        self.assertFalse(se.satisfies(t,x,'Expired',ZoneInfo('Asia/Kolkata')))

    def test_sort_no_retrieval(self):
        self.finish('full mailbox scan for internship OR dbms')
        with patch.object(app,'gmail') as api:
            self.assertEqual([x['id'] for x in self.say('last 10')['refs']],['0','1'])
            api.assert_not_called()
    def test_summary_false_number(self):
        self.key()
        self.say('latest')
        with patch.object(app,'ai',return_value='Order shipped with ₹75000 reward.'):
            self.assertNotIn('75000',self.say('summarize email 2')['answer'])
