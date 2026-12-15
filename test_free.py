from test_mailos import app,call
import unittest,test_workspace
from unittest.mock import patch
class Free(unittest.TestCase):
    setUp=test_workspace.Tools.setUp
    tearDown=test_workspace.Tools.tearDown
    q=test_workspace.Tools.q
    def test_routes(self):
        hosts=[]
        def send(url,**kw):
            if url.endswith('/text/models'):
                self.assertFalse(kw)
                return [dict(name='sample',pricing=dict(promptTextTokens=0,completionTextTokens=0))]
            hosts.append(url.split('/')[2])
            if kw['json']['messages'][-1]['content']!='Reply OK' and 'cloudflare' not in url:raise app.HTTPException(400,'quota')
            return dict(result=dict(response='OK'),choices=[dict(message=dict(content='OK'))])
        with patch.object(app,'http',side_effect=send):
            for i,name in enumerate(app.presets):
                d=dict(i=i,key='synthetic-token',account='a'*32,provider=name)
                self.assertFalse(call(self.b,'slot',**d).is_success)
                self.q('slot',consent='yes',**d)
            self.assertNotIn('synthetic-token',str(self.q('state')))
            self.q('start')
            self.assertEqual(self.q('chat',q='What is DBMS?')['answer'],'OK')
            self.assertEqual(hosts,['api.groq.com','openrouter.ai','generativelanguage.googleapis.com','api.cloudflare.com','api.groq.com','openrouter.ai','api.cloudflare.com'])
    def test_skip(self):
        for rate in [{},{'prompt':0,'completion':1},{'prompt':0,'completion':0,'request':0.1}]:
            with patch.object(app,'http',return_value=[dict(name='x',pricing=rate)]) as h:
                with self.assertRaises(app.HTTPException):app.complete(dict(provider='Pollinations',key='fake'),'Reply OK')
                self.assertEqual(h.call_count,1)
