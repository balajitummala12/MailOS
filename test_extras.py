import test_workspace as tw
from test_mailos import app,call,browser
from unittest.mock import patch
import unittest
class More(unittest.TestCase):
    setUp=tw.Tools.setUp
    tearDown=tw.Tools.tearDown
    q=tw.Tools.q
    def test_saved_chat(self):
        self.q('start');self.q('chat',q='count')
        k=self.q('xChats',action='new',title='First')['rows'][0]['id']
        self.assertFalse(self.q('history'))
        self.q('xChats',action='resume',id=k)
        self.assertEqual(self.q('history')[0]['msg']['q'],'count')
        self.q('xIdentity',alias='Home',colour='#bacdef',instructions='Short',style='Friendly')
        self.assertEqual(self.q('state')['accounts'][0]['profile']['alias'],'Home')
    def test_bridge(self):
        self.q('start')
        key=self.q('bridge',value=True,chat=True)['token']
        b=browser();b.headers['Authorization']='Bearer '+key
        self.assertEqual(b.get('/integration/v1/status').json()['indexed'],6)
        self.assertIn('6 indexed',b.post('/integration/v1/ask',json={'q':'count'}).json()['answer'])
        self.q('bridge',value=False)
        self.assertEqual(b.get('/integration/v1/status').status_code,403)
    def test_realistic_new_mail_rule(self):
        k=self.q('xRule',name='School',mode='any',conditions='subject:project',actions='Pin, Category:University')
        rule=self.q('xRules')['rules'][0]
        self.assertEqual(self.q('xExecute',id=rule['id'])['n'],1)
        self.assertEqual(self.q('xExecute',id=rule['id'])['n'],0)
        self.assertEqual(self.q('xExplore',filters={'category':'University'})['total'],1)
    def test_clock(self):
        self.q('start')
        with patch.object(app,'now',return_value=app.now()+1201):
            self.assertEqual(call(self.b,'chat',a=self.a,q='count').status_code,400)
    def test_five_slots(self):
        with patch.object(app,'complete',return_value='OK'):
            for i in range(5):self.q('slot',i=i,key='synthetic',provider='Groq',consent='yes')
        self.q('start')
        with patch.object(app,'complete',side_effect=[app.HTTPException(400,'offline')]*4+['answer']) as fn:
            self.assertEqual(self.q('chat',q='What is DBMS?')['answer'],'answer')
            self.assertEqual(fn.call_count,5)
