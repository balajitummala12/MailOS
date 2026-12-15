from test_mailos import app,browser,call
import unittest
from unittest.mock import patch
class Sync(unittest.TestCase):
 def test_sync(self):
    with app.db() as c:
        if not app.user(c,app.admin):app.newuser(c,app.admin,'Temporary-xyz123','privateword')
        a=app.add(c,app.admin,'a@example.test',{'refresh':'fake'})
        c.execute('update accounts set until=?,enabled=1 where id=?',(app.now()+1200,a))
        app.save(c,app.admin,{'slots':{str(i):dict(provider='Groq',approved=True) for i in range(2)}})
    drafts=[]
    def google(ac,path,**kw):
        if path=='profile':return {'historyId':'1'}
        if path=='messages':return {'messages':[{'id':'old'}]}
        if path=='history':return {'historyId':'2','history':[{'id':'2','messagesAdded':[{'message':{'id':'fresh'}}]}]}
        if path=='drafts':drafts.append(kw);return {}
        return {'threadId':'thread','internalDate':'10000','labelIds':['INBOX'],'payload':{'mimeType':'text/plain','headers':[{'name':'From','value':'person@example.test'}],'body':{'data':'Q2FuIHlvdSByZXBseT8='}}}
    with patch.object(app,'access',return_value='fake'),patch.object(app,'gmail',side_effect=google),patch.object(app,'complete',side_effect=[app.HTTPException(400,'offline'),'test draft']):
        app.sync(a);self.assertFalse(drafts)
        app.sync(a);app.sync(a);self.assertEqual(len(drafts),1)
    with app.db() as c:
        self.assertEqual(len(app.search(c,app.admin,a)),2)
        app.erase(c,a)
        c.execute('delete from users where name=?',(app.admin,))
