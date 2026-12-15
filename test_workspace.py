from test_mailos import app,browser,call
import unittest,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
import vault,workspace
class Tools(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory()
    self.original=app.data
    self.original_box=app.box
    with app.db() as c:
        sql=';'.join(x[0] for x in c.execute("select sql from sqlite_master where type='table' and sql is not null"))
    app.data=Path(self.tmp.name)
    key=app.Fernet.generate_key();app.box=app.Fernet(key);(app.data/'master.key').write_bytes(key)
    with app.db() as c:c.executescript(sql)
    self.b=browser()
    self.q('setup',name='DEVOURER',pw='sample-password-123',word='private-keyword')
    self.a=self.q('state')['accounts'][0]['id']
 def tearDown(self):
    app.data=self.original;app.box=self.original_box;self.tmp.cleanup()
 def q(self,op,**kw):
    x=call(self.b,op,**dict({'a':getattr(self,'a','')},**kw));self.assertTrue(x.is_success,x.text);return x.json()
 def test_search(self):
    self.assertEqual(self.q('xExplore')['total'],6)
    self.q('xBulk',ids=['0','1'],action='Pin')
    self.assertEqual(self.q('xExplore',kind='Pinned')['total'],2)
    self.assertIn('schema',self.q('xFiles',mode='text',pairs=[['0',0]])['text'])
    self.assertEqual(self.q('xStats')['sent'],0)
    self.assertGreater(self.q('xExtract')['n'],0)
    self.assertEqual(self.q('xExtract')['n'],0)
    rule=dict(mode='all',conditions='subject:DBMS\nsender:Rao',actions='Star, Category:School',name='school')
    self.assertEqual(len(self.q('xRule',preview=True,**rule)['rows']),1)
    self.q('xRule',**rule)
    self.assertEqual(len(self.q('xRules')['rules']),1)
 def test_report(self):
    self.q('start');self.q('xReport',q='Summarize')
    with patch.object(app,'ai',return_value='summary'):workspace.analyze(self.a)
    self.assertEqual(self.q('xReport')['n'],6)
    self.q('xPolicy',name=app.admin,quota=3,ai=True,boxes=8)
    self.assertEqual(self.q('xOps')['policy'][app.admin]['quota'],3)
    self.assertEqual(len(self.q('xSessions')['sessions']),1)
 def test_recovery(self):
    target=app.data/'recover.mos2';folder=app.data/'restored'
    vault.export(app.data,target,'fake passphrase 654321')
    vault.restore(target,folder,'fake passphrase 654321')
    c=sqlite3.connect(folder/'mail.db')
    self.assertEqual(c.execute('select count(*) from mail').fetchone()[0],6)
    self.assertEqual(c.execute('select count(*) from sessions').fetchone()[0],0);c.close()
 def test_capacity(self):
    from concurrent.futures import ThreadPoolExecutor
    clients=[self.b]
    self.q('expand')
    for n in range(10):
        creds=dict(name='member'+str(n),pw='random-sample-28491',word='sample-code-912')
        self.q('create',**creds)
        b=browser();clients.append(b);call(b,'login',**creds)
        self.assertEqual(call(b,'xOps').status_code,403)
        self.assertEqual(call(b,'xExplore',a=self.a).status_code,403)
    with app.db() as c:
        for x in c.execute('select name from users').fetchall():
            for i in range(9 if x[0]==app.admin else 5):app.add(c,x[0],str(i)+'@example.test',{'demo':True})
        self.assertEqual(c.execute('select count(*) from accounts').fetchone()[0],60)
        with self.assertRaises(app.HTTPException):app.add(c,app.admin,'extra@example.test',{})
    with ThreadPoolExecutor(11) as pool:
        sizes=list(pool.map(lambda b:len(call(b,'state').json()['accounts']),clients))
    self.assertEqual(sizes,[10]+[5]*10)
