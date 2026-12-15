import unittest,io,zipfile,shutil
from unittest.mock import patch
from datetime import datetime,timedelta
from test_mailos import app,call,browser
from test_workspace import Tools as Base
import studio,workspace
del Base
import test_workspace
class Studio(unittest.TestCase):
    setUp=test_workspace.Tools.setUp
    tearDown=test_workspace.Tools.tearDown
    q=test_workspace.Tools.q
    def plan(self):
        self.q('xRule',mode='all',conditions='subject:DBMS',actions='Pin',name='demo')
        rule=self.q('agenda')['rules'][0]
        self.q('plan',rule=rule['id'],date='2026-01-01T00:00',repeat='Daily')
    def test_schedule(self):
        self.plan()
        studio.run(self.a)
        self.assertFalse(self.q('agenda')['history'])
        self.q('start')
        studio.run(self.a);studio.run(self.a)
        self.assertEqual(self.q('agenda')['history'][0]['n'],1)
        self.assertEqual(self.q('xExplore',kind='Pinned')['total'],1)
        self.assertGreater(self.q('agenda')['jobs'][0]['due'],app.now())
    def test_maintenance(self):
        self.plan();self.q('start')
        with app.db() as c:app.setcfg(c,'windows',[[app.now()-10,app.now()+90]])
        studio.run(self.a)
        self.assertFalse(self.q('agenda')['history'])
    def test_gate(self):
        self.q('global3',Drafts=True,Automation=True)
        self.assertEqual(call(self.b,'enable',a=self.a,value=True).status_code,403)
        self.assertEqual(call(self.b,'xRule',a=self.a).status_code,403)
        self.q('limits3',name=app.admin,mb=64,month=10,tokens=123,Chat=True)
        self.assertEqual(call(self.b,'chat',a=self.a,q='count').status_code,403)
        self.assertEqual(self.q('meter')['policy']['tokens'],123)
    def test_meter(self):
        self.q('start')
        with patch.dict(app.providers,{'demo':dict(url='https://example.invalid',model='demo',input_per_million=1,output_per_million=2)}),patch.object(app,'http',return_value={'usage':{'prompt_tokens':5,'completion_tokens':2},'choices':[{'message':{'content':'OK'}}]}):
            self.q('slot',i=0,key='synthetic',provider='demo',consent='yes')
            self.q('chat',q='summarize DBMS')
            v=self.q('meter')['usage'][0]
            self.assertEqual(v['inputs'],5);self.assertAlmostEqual(v['usd'],.000009)
            self.q('limits3',name=app.admin,mb=5,month=10,tokens=7)
            self.assertFalse(call(self.b,'chat',a=self.a,q='another DBMS question').is_success)
    def test_local(self):
        self.q('start')
        self.assertEqual(len(self.q('chat',q='find dbms')['refs']),1)
        self.assertTrue(self.q('deadlineScan')['n'])
        self.assertIn('DBMS',self.q('chat',q='deadlines')['answer'])
        self.q('editTask',i=0,title='Review',due='2028-03-10')
        self.assertEqual(self.q('state')['tasks'][0]['title'],'Review')
        self.assertIn('seconds',self.q('efficiency'))
    def test_docx(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:z.writestr('word/document.xml','<document><p>Homework</p></document>')
        self.assertEqual(workspace.document(('example.docx',buf.getvalue())),'Homework')
    @unittest.skipUnless(shutil.which('tesseract'),'Optional OCR engine')
    def test_image(self):
        from PIL import Image,ImageDraw,ImageFont
        im=Image.new('RGB',(720,130),'white')
        try:font=ImageFont.truetype('DejaVuSans.ttf',52)
        except OSError:self.skipTest('Optional test font missing')
        ImageDraw.Draw(im).text((20,20),'Sample document',fill='black',font=font)
        buf=io.BytesIO();im.save(buf,format='PNG')
        self.assertIn('Sample',studio.ocr(buf.getvalue()))
    def test_disconnect(self):
        self.plan()
        self.q('disconnect')
        with app.db() as c:self.assertFalse(studio.jobs(c,self.a))
    def test_history(self):
        self.q('task',title='Submit assignment',due='2027-01-01')
        self.q('taskDelete',i=0)
        self.assertEqual(self.q('activity3',kind='completed')[0]['msg']['title'],'Submit assignment')
        self.q('change',id='1',action='Archive')
        self.assertIn('Archive',self.q('activity3',kind='cleanup')[0]['msg'])
        self.q('activity3',kind='search',q='university')
        self.assertFalse(self.q('activity3',kind='search',clear=True))
