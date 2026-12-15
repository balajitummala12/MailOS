import tempfile,os,unittest
tmp=tempfile.TemporaryDirectory()
os.environ['MAILOS_DATA']=tmp.name
os.environ.pop('MAILOS_ORIGIN',None)
from fastapi.testclient import TestClient
import app
def browser():
    return TestClient(app.app,base_url=app.origin,headers={'Origin':app.origin,'X-MailOS':'1'})
def call(c,op,**kw):
    return c.post('/api',json=dict(op=op,**kw))
class Workflow(unittest.TestCase):
 def test_flow(self):
    admin=browser();regular=browser()
    p={'pw':'TemporaryExample456','word':'example-KW89'}
    self.assertEqual(call(admin,'setup',name='DEVOURER',**p).status_code,200)
    a=call(admin,'state').json()['accounts'][0]['id']
    self.assertEqual(call(admin,'list',a=a).json()[0]['id'],'0')
    self.assertEqual(call(admin,'draft',a=a,id='0',text='demo').status_code,400)
    call(admin,'enable',a=a,value=True)
    self.assertTrue(call(admin,'draft',a=a,id='0',text='demo').is_success)
    self.assertTrue(call(admin,'start',a=a).is_success)
    self.assertIn('6 indexed',call(admin,'chat',a=a,q='count').json()['answer'])
    call(admin,'stop',a=a)
    self.assertFalse(call(admin,'chat',a=a,q='count').is_success)
    self.assertTrue(call(admin,'create',name='member',**p).is_success)
    self.assertTrue(call(regular,'login',name='member',**p).is_success)
    self.assertEqual(call(regular,'open',a=a,id='0').status_code,403)
    self.assertEqual(call(regular,'expand').status_code,403)
    self.assertFalse(call(regular,'slot',i=1).is_success)
    call(regular,'theme',theme='Frost')
    self.assertEqual(call(regular,'state').json()['theme'],'Frost')
    self.assertTrue(call(admin,'restore',text=call(admin,'backup').text).is_success)
    call(admin,'delete',name='member')
    self.assertEqual(call(regular,'state').status_code,401)
    self.assertEqual(browser().get('/integration/v1/status').status_code,403)
