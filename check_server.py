"""Live loopback test in an isolated directory. No external requests."""
import subprocess,sys,os,time,tempfile,secrets
import httpx
base='http://127.0.0.1:8000'
def run():
    with tempfile.TemporaryDirectory() as state:
        with httpx.Client(base_url=base,trust_env=False,headers={'Origin':base,'X-MailOS':'1'}) as c:
            try:c.get('/health',timeout=.5)
            except httpx.ConnectError:pass
            else:raise SystemExit('Stop the normal server before testing')
            proc=subprocess.Popen([sys.executable,'start.py'],env=dict(os.environ,MAILOS_DATA=state,MAILOS_ORIGIN=base,MAILOS_PROVIDERS='{}'))
            try:
                for _ in range(90):
                    if proc.poll()!=None:raise RuntimeError('Server stopped')
                    try:
                        if c.get('/health').json()['ok']:break
                    except httpx.ConnectError:time.sleep(.15)
                def api(op,**d):
                    r=c.post('/api',json=dict(op=op,**d));r.raise_for_status();return r.json()
                assert 'app.js' in c.get('/').text and 'Help' in c.get('/app.js').text
                assert api('init')['setup']
                api('setup',name='DEVOURER',pw=secrets.token_urlsafe(22),word=secrets.token_urlsafe(12))
                a=api('state')['accounts'][0]['id']
                api('start',a=a)
                assert api('chat',a=a,q='find DBMS')['refs']
                for op in ['agenda','control','efficiency','xStats','xExplore','xOps','xSessions','meter','xRules','xAudit','xReadIdentity']:api(op,a=a)
                api('theme',theme='Abyss')
                assert api('state')['theme']=='Abyss'
                api('stop',a=a);api('logout')
                print('Loopback passed')
            finally:
                proc.terminate();proc.wait(timeout=15)
if __name__=='__main__':run()
