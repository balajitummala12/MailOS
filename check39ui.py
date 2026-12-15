"""Run only when the regular server is stopped. Uses a disposable installation."""
import tempfile,subprocess,sys,os,time,urllib.request
from playwright.sync_api import sync_playwright
tmp=tempfile.TemporaryDirectory()
server=subprocess.Popen([sys.executable,'start.py'],env=dict(os.environ,MAILOS_DATA=tmp.name,MAILOS_ORIGIN='http://127.0.0.1:8000'))
try:
 for i in range(50):
    if server.poll()!=None:raise RuntimeError('Stop any running MailOS first')
    try:
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:8000/health')
        break
    except OSError:time.sleep(.2)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('MAILOS_CHROMIUM') or None)
  errors=[];t=b.new_page();t.on('pageerror',lambda x:errors.append(str(x)));t.set_default_timeout(10000)
  t.goto('http://127.0.0.1:8000')
  def btn(v):t.get_by_role('button',name=v,exact=True).first.click();t.wait_for_timeout(240)
  t.fill('[name=pw]','local-demo-only-12345')
  if t.locator('[name=word]').count():t.fill('[name=word]','test-demo-word')
  t.locator('form button').click();t.wait_for_timeout(450)
  t.wait_for_selector('nav',timeout=15000)
  t.wait_for_timeout(1450)
  for w in [1366,390]:
   t.set_viewport_size({'width':w,'height':844})
   for page in ['Home','Inbox','Accounts','Settings','Compose','Cleanup','Rules','Help','Admin','Analytics','Tasks','Drafts','Schedule','Usage','Controls','Devices','Explorer','Attachments','Reports','Insights','Workflows','Operations','Devourer']:
    btn(page)
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),(page,w)
    if page=='Help':
     t.fill('#filter','backup');assert t.locator('details[open]').count()
    if page=='Inbox':
     t.locator('.mail').first.click();t.wait_for_selector('#messageBody')
     btn('Preview text')
     assert 'schema' in t.inner_text('#filePreview')
    if page=='Settings':
     assert t.locator('.provider').count()==5
     t.locator('select[name=provider]').first.select_option(label='Gemini')
     assert 'public samples' in t.locator('.providerNote').first.inner_text()
     t.locator('select[name=provider]').first.select_option(label='Cloudflare Workers AI')
     assert t.locator('.cfid').first.is_visible()
    if page=='Devourer':
     if t.locator('[data-act=start]').count():btn('campus@example.test')
     t.fill('[name=q]','count');btn('Ask');assert 'indexed messages' in t.inner_text('#messages')
     t.fill('.chatBox textarea','latest');btn('Ask')
     t.locator('.sources summary').last.click()
     t.locator('.sources [data-act=mailMenu]').first.click()
     t.locator('.sources .mailMenu:visible').get_by_role('button',name='Full details').click()
     t.get_by_text('Full details · DBMS project review',exact=True).wait_for()
     t.fill('.chatBox textarea','summarize it');btn('Ask')
     t.locator('dialog [data-choice=Standard]').click()
     t.locator('.exchange:last-child .verdict').wait_for()
     assert t.locator('.exchange:last-child .briefReport section').count()==20
     assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
     t.fill('.chatBox textarea','summarize');btn('Ask')
     t.locator('dialog [data-choice=Custom]').click()
     btn('Generate summary')
     assert t.locator('.exchange:last-child .briefReport section').count()==3
     t.fill('.chatBox textarea','quick summary');btn('Ask')
     assert not t.locator('dialog').count()
     like=t.locator('[data-act=like]').last
     like.click();t.wait_for_selector('[data-act=like][aria-pressed=true]')
     assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
     t.fill('[name=q]','sWItCh');btn('Ask');t.wait_for_selector('[data-act=start]')
   assert not errors,errors
   print(w,'OK')
finally:
 server.terminate();server.wait();tmp.cleanup()
