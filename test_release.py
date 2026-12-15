"""3.4 regression tests. No external requests or persistent user data."""
import json, unittest, sqlite3
from unittest.mock import patch
from test_mailos import app, call
from test_reader import part, group
import reader, test_workspace, migrate

class ReaderCases(unittest.TestCase):
    def test_multipart_receipt(self):
        html='<head><meta charset="windows-1252"></head><body><table><tr><td>£21</td></tr></table><a href="https://example.org" style="padding:8px">Receipt</a></body>'
        msg=group(group(part('Invoice'),part(html.encode('cp1252'),'text/html'),kind='alternative'),part('Private',filename='note.txt'))
        view=reader.render(msg,None)
        self.assertIn('£21',view['formatted'])
        self.assertIn('mailCTA',view['formatted'])
        self.assertNotIn('Private',str(view))
    def test_broken_markup(self):
        msg=part('<div>Registration<script>ignored','text/html')
        self.assertEqual(reader.render(msg,None)['formatted'],'<div>Registration</div>')
    def test_styles_and_external_images(self):
        msg=part('<p style="font-weight:700;color:red">Hi</p><img src="https://example.org/pixel">','text/html')
        view=reader.render(msg,None)
        self.assertIn('font-weight:bold',view['formatted'])
        self.assertNotIn('example.org',str(view))
        self.assertNotIn('color:red',str(view))
    def test_escaped_markup(self):
        self.assertEqual(reader.render(part('&lt;p&gt;Hello&lt;/p&gt;'),None)['body'],'Hello')
        self.assertEqual(reader.header_text('=?utf-8?b?Y2Fmw6k=?='),'café')
    def test_body_cache(self):
        acc={'id':'alpha','auth':'first'}
        with patch.object(app,'gmail',return_value={'payload':part('Welcome')}) as fetch:
            for auth in ['first','first','new']:
                app.read_message(dict(acc,auth=auth),{},'one','synthetic')
            self.assertEqual(fetch.call_count,2)

class Upgrade(unittest.TestCase):
    setUp=test_workspace.Tools.setUp
    tearDown=test_workspace.Tools.tearDown
    q=test_workspace.Tools.q
    def configure(self,name,i=0):
        with patch.object(app,'http',return_value={'choices':[{'message':{'content':'OK'}}]}):
            self.q('slot',provider=name,i=i,key='fictional-test-value',consent='yes')
    def test_order_and_status(self):
        self.configure('Groq')
        self.configure('OpenRouter',1)
        self.q('promote',i=1)
        self.q('start')
        with patch.object(app,'http',side_effect=[app.HTTPException(400,'Quota (429)'),{'choices':[{'message':{'content':'Answer [1]'}}]}]) as req:
            out=self.q('chat',q='DBMS review')
            self.assertIn('DBMS',out['refs'][0]['subject'])
            self.assertIn('openrouter.ai',req.call_args_list[0].args[0])
            self.assertEqual(req.call_args_list[0].kwargs['json']['provider']['data_collection'],'deny')
            self.assertIn('api.groq.com',req.call_args_list[1].args[0])
        state=self.q('state')
        self.assertEqual(state['routing']['active'],'1')
        self.assertIn('Quota',state['routing']['status']['0'])
        self.assertNotIn('fictional-test-value',json.dumps(state))
        with app.db() as c:self.assertNotIn('fictional-test-value',app.user(c,app.admin)['prefs'])
    def test_sample_only(self):
        self.configure('Gemini')
        self.q('start')
        with patch.object(app,'complete',return_value='sample') as ai:
            self.assertFalse(call(self.b,'summary',a=self.a,id='0').is_success)
            self.assertFalse(call(self.b,'sampleAI',i=0,text='sample').is_success)
            ai.assert_not_called()
            self.q('sampleAI',i=0,text='public demo',public='yes')
            ai.assert_called_once()
            self.assertEqual(ai.call_args.args[1],'public demo')
    def test_migrated_approval(self):
        with app.db() as c:
            p=app.prefs(c,app.admin)
            p['slots']={'0':{'provider':app.CF,'key':'old','account':'a'*32}}
            app.save(c,app.admin,p)
        with patch.object(app,'complete',return_value='OK') as request:
            self.assertFalse(call(self.b,'summary',a=self.a,id='0').is_success)
            request.assert_not_called()
            self.q('slot',i=0,provider=app.CF,consent='yes')
            self.q('summary',id='0')
            self.assertEqual(request.call_count,2)
    def test_latest_and_citation(self):
        self.configure('Groq')
        self.q('start')
        with patch.object(app,'complete',return_value='Result [8]'):
            answer=self.q('chat',q='Summarize the latest email')
            self.assertEqual(len(answer['refs']),1)
            self.assertIn('unavailable source',answer['answer'])
    def test_search_pages(self):
        self.q('start')
        with app.db() as c:c.execute('update accounts set auth=? where id=?',(app.seal(dict(refresh='synthetic')),self.a))
        with patch.object(app,'access',return_value='local'),patch.object(app,'gmail',side_effect=[dict(messages=[dict(id='0')],nextPageToken='p2'),dict(messages=[dict(id='1')])]) as gmail,patch.object(app,'ai') as ai:
            self.assertEqual(self.q('chat',q='search before:2023/01/01')['refs'][0]['id'],'0')
            self.assertEqual(self.q('chat',q='MORE')['refs'][0]['id'],'1')
            self.assertEqual(gmail.call_args.kwargs['params']['pageToken'],'p2')
            ai.assert_not_called()
    def test_no_evidence_or_drafts(self):
        self.configure('Groq')
        self.q('start')
        with patch.object(app,'ai') as ai:
            self.assertFalse(self.q('chat',q='search nonexistentxyz | details')['refs'])
            self.assertFalse(call(self.b,'chat',a=self.a,q='draft DBMS reply').is_success)
            ai.assert_not_called()
    def test_migration_preserves_connection(self):
        self.q('theme',theme='Matrix')
        with app.db() as c:
            app.add(c,app.admin,'test@example.org',dict(refresh='sample-only'))
            before=app.user(c,app.admin)['pw']
        folder=app.data/'copied'
        migrate.migrate(app.data,folder)
        db=sqlite3.connect(folder/'mail.db')
        try:
            key=app.Fernet((folder/'master.key').read_bytes())
            raw=db.execute('select auth from accounts where email=?',('test@example.org',)).fetchone()[0]
            self.assertEqual(json.loads(key.decrypt(raw.encode()))['refresh'],'sample-only')
            pw,prefs=db.execute('select pw,prefs from users').fetchone()
            self.assertEqual(pw,before)
            self.assertEqual(json.loads(key.decrypt(prefs.encode()))['theme'],'Matrix')
        finally:db.close()
    def test_reply_style(self):
        self.configure('Groq')
        self.q('start')
        self.assertIn('6 indexed messages',self.q('chat',q='count')['answer'])
        self.assertIn('left',self.q('chat',q='status')['answer'])
        with patch.object(app,'http',return_value={'choices':[{'message':{'content':'Review on Friday [1]'}}]}) as service:
            self.q('chat',q='Summarize my latest email')
            system=service.call_args.kwargs['json']['messages'][0]['content']
            self.assertIn('Skip hashtags',system)
            self.assertIn('one short sentence',system)
