import unittest,base64,io
from unittest.mock import patch
from test_mailos import app,call
import test_workspace as tw
import reader
def part(body,kind='text/plain',**extra):
    if type(body)==str:body=body.encode()
    return dict(mimeType=kind,body={'data':base64.urlsafe_b64encode(body).decode().rstrip('=')},**extra)
def group(*parts,kind='mixed'):
    return dict(mimeType='multipart/'+kind,parts=parts)
class Read(unittest.TestCase):
    def test_fragments(self):
        x=reader.render(group(part('Hello'),part('not body',filename='note.txt'),part('Thanks!')),None)
        self.assertEqual(x['body'],'Hello\n\nThanks!')
    def test_latin1(self):
        x=reader.render(part(b'caf\xe9',headers=[{'name':'Content-Type','value':'text/plain; charset=iso-8859-1'}]),None)
        self.assertEqual(x['body'],'café')
    def test_formatted_and_plain(self):
        x=reader.render(group(part('Plain text'),part('<h2>Heading</h2><p>A &amp; B</p><table><tr><td>12</td></tr></table>','text/html'),kind='alternative'),None)
        self.assertIn('Plain text',x['body'])
        self.assertIn('<h2>Heading</h2>',x['formatted']);self.assertIn('<td>12</td>',x['formatted'])
    def test_neat(self):
        x=reader.render(part('<style>.banner { width:98% }</style><p>Hello&nbsp;world</p><img src="https://example.test/image"><p>Next</p>','text/html'),None)
        self.assertNotIn('.banner',x['body']);self.assertNotIn('example.test',x['formatted']);self.assertIn('Hello world',x['body'])
    def test_external_part(self):
        x=reader.render({'mimeType':'text/html','body':{'attachmentId':'a'}},lambda k:part('<p>External</p>')['body']['data'])
        self.assertEqual(x['body'],'External')
    def test_attachment_image(self):
        from PIL import Image
        buf=io.BytesIO();Image.new('RGB',(64,32),'blue').save(buf,format='PNG')
        x=reader.render(group(part('<img src="cid:logo">','text/html'),part(buf.getvalue(),'image/png',headers=[dict(name='Content-ID',value='<logo>')]),kind='related'),None)
        self.assertIn('data:image/png;base64',x['formatted'])
    def test_long(self):
        self.assertTrue(reader.render(part('a'*90000+'Last line'),None)['body'].endswith('Last line'))
class Integration(unittest.TestCase):
    setUp=tw.Tools.setUp
    tearDown=tw.Tools.tearDown
    q=tw.Tools.q
    def test_provider(self):
        with patch.object(app,'http',return_value={'result':{'response':'OK'}}) as req:
            slot=dict(i=0,key='fake-test-token',provider=app.CF,account='b'*32)
            self.q('test',**slot)
            self.assertEqual(req.call_args.kwargs['json']['messages'][-1]['content'],'Reply OK')
            self.assertFalse(call(self.b,'slot',**slot).is_success)
            self.q('slot',**slot,consent='yes')
            self.assertEqual(self.q('state')['slots']['0'],app.CF)
    def test_gmail_page(self):
        with app.db() as c:
            c.execute('update accounts set auth=? where id=?',(app.seal({'refresh':'demo'}),self.a))
        self.q('start')
        with patch.object(app,'access',return_value='fake'),patch.object(app,'gmail',side_effect=[{'messages':[{'id':'0'}],'nextPageToken':'next'},{'messages':[{'id':'1'}]}]):
            self.assertEqual(self.q('gmailPage')['next'],'next')
            self.assertEqual(self.q('gmailPage',cursor='next')['items'][0]['id'],'1')
    def test_migration(self):
        import migrate,sqlite3
        dest=app.data/'upgraded'
        migrate.migrate(app.data,dest)
        conn=sqlite3.connect(dest/'mail.db')
        self.assertEqual(conn.execute('select count(*) from accounts').fetchone()[0],1)
        self.assertEqual(conn.execute('select count(*) from sessions').fetchone()[0],0)
        conn.close()
        self.assertEqual((app.data/'master.key').read_bytes(),(dest/'master.key').read_bytes())
        with self.assertRaises(ValueError):migrate.migrate(app.data,dest)
