from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs,urlsplit
import test_workspace as tw
from test_mailos import app,browser,call
class GmailSetup(TestCase):
    setUp=tw.Tools.setUp
    tearDown=tw.Tools.tearDown
    q=tw.Tools.q
    def setUp(self):
        env=patch.multiple(app,client='',secret='')
        env.start();self.addCleanup(env.stop)
        tw.Tools.setUp(self)
        self.web=dict(client_id='2345-example.apps.googleusercontent.com',client_secret='example-only-for-testing',redirect_uris=[app.redirect])
    def test_import(self):
        self.assertFalse(self.q('state')['google'])
        self.q('googleSetup',web=self.web)
        st=self.q('state')
        self.assertTrue(st['google'])
        self.assertNotIn(self.web['client_secret'],str(st))
        self.assertNotIn(self.web['client_secret'],(app.data/'mail.db').read_bytes().decode(errors='ignore'))
        path=self.q('connect')['url']
        args=parse_qs(urlsplit(path).query)
        self.assertEqual(args['redirect_uri'],[app.redirect])
        self.assertEqual(args['client_id'],[self.web['client_id']])
        with patch.object(app,'http',side_effect=[dict(access_token='example',refresh_token='refresh'),dict(emailAddress='address@example.test')]) as http:
            response=self.b.get('/oauth',params={'code':'example','state':args['state'][0]},follow_redirects=False)
            self.assertEqual(response.headers['location'],'/?gmail=connected')
            self.assertEqual(http.call_args_list[0].kwargs['data']['client_id'],self.web['client_id'])
        self.assertEqual(len(self.q('state')['accounts']),2)
    def test_validation(self):
        for web in [None,{},dict(self.web,redirect_uris=['http://localhost:8000/oauth']),dict(self.web,client_secret='')]:
            self.assertEqual(call(self.b,'googleSetup',web=web).status_code,400)
        self.assertFalse(self.q('state')['google'])
    def test_owner_only(self):
        creds=dict(name='friend',pw='private-sample-xyz',word='my-keyword')
        self.q('create',**creds)
        b=browser();call(b,'login',**creds)
        self.assertEqual(call(b,'googleSetup',web=self.web).status_code,403)
    def test_legacy(self):
        with patch.multiple(app,client='example',secret='demo'):
            self.assertTrue(self.q('state')['googleManaged'])
            self.assertEqual(call(self.b,'googleSetup',web=self.web).status_code,400)
    def test_cancelled(self):
        self.q('googleSetup',web=self.web)
        nonce=parse_qs(urlsplit(self.q('connect')['url']).query)['state'][0]
        response=self.b.get('/oauth',params={'state':nonce,'error':'access_denied'},follow_redirects=False)
        self.assertEqual(response.headers['location'],'/?gmail=cancelled')
