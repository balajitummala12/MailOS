"""MailOS controls and durable scheduled work. All time boundaries are UTC epochs."""
import json,time,math,re,sqlite3,io,zipfile,subprocess,shutil,threading
from collections import Counter
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from xml.etree import ElementTree
import app as m
import workspace as w

features={
 'Automation':'rule ruleDelete xRule xExecute xInterval plan',
 'Drafts':'draft suggest compose composeAI enable',
 'Reports':'xReport',
 'Files':'xFiles download',
 'Chat':'chat history xChats',
 'Bulk':'xBulk',
 'Analytics':'stats xStats efficiency',
 'Tasks':'task taskDelete xExtract editTask',
 'AI':'summary suggest composeAI system xWrite'
}
meter=threading.local()
def setup():
    with m.db() as c:
        c.executescript("""
        create table if not exists plans(id text primary key,u text,a text,r text,due integer,repeat text,status text,tries integer);
        create table if not exists journal(u text,a text,t integer,job text,state text,n integer);
        create table if not exists spend(u text,t integer,provider text,p integer,q integer,cost real);
        create index if not exists spendtime on spend(u,t);
        create index if not exists planqueue on plans(a,due);
        """)
        c.execute("update plans set status='queued' where status='running'")
def policy(c,u):
    return m.cfg(c,'gates',{}).get(u,dict(disabled=[],mb=512,month=3000,tokens=0))
def allowed(c,u,feature):
    return feature not in policy(c,u)['disabled'] and feature not in m.cfg(c,'globalOff',[])
def guard(c,u,k):
    for key,ops in features.items():
        if k in ops.split():m.check(allowed(c,u,key),key+' disabled by administrator',403)
def storage(c,u):
    # Logically allocated encrypted metadata payload, excluding SQLite overhead.
    return m.one(c,'select coalesce(sum(length(meta)),0) from mail join accounts on a=accounts.id where u=?',u)[0]
def maintenance(c):
    return m.cfg(c,'maintenance',0)>m.now() or any(x[0]<=m.now()<x[1] for x in m.cfg(c,'windows',[]))
def when(c,u,date):
    try:
        zone=ZoneInfo(m.prefs(c,u).get('home',{}).get('zone','Asia/Kolkata'))
        dt=datetime.fromisoformat(date).replace(tzinfo=zone)
        return int(dt.timestamp())
    except Exception:m.check(False,'Choose a valid local date and time')
def jobs(c,a):
    return [dict(r) for r in c.execute('select * from plans where a=? order by due',(a,))]
def run(a):
    with m.db() as c:
        acc=m.one(c,'select * from accounts where id=?',a)
        if not acc or acc['until']<=m.now() or maintenance(c) or m.cfg(c,'pause'):return
        u=acc['u']
        if not allowed(c,u,'Automation') or not m.user(c,u)['active']:return
        job=m.one(c,"select * from plans where a=? and status='queued' and due<=? order by due limit 1",a,m.now())
        if not job:return
        if not c.execute("update plans set status='running' where id=? and status='queued'",(job['id'],)).rowcount:return
        c.commit()
        state='done';n=0;tries=0;due=job['due']
        try:
            rules=m.prefs(c,u).get('advanced',[])
            rule=next((x for x in rules if x['a']==a and x['id']==job['r'] and x['enabled']),None)
            if not rule:state='disabled'
            else:
                n=w.tools(c,u,{},dict(op='xExecute',a=a,id=job['r'],scheduled=job['id']))['n']
                if job['repeat']!='Once':
                    zone=ZoneInfo(m.prefs(c,u).get('home',{}).get('zone','Asia/Kolkata'))
                    dt=datetime.fromtimestamp(due,zone)
                    while dt.timestamp()<=m.now():dt+=timedelta(days=1 if job['repeat']=='Daily' else 7)
                    due=int(dt.timestamp());state='queued'
        except Exception:
            c.rollback();tries=job['tries']+1
            state='failed' if tries>=3 else 'queued';due=m.now()+60*2**tries
        if c.execute("update plans set status=?,due=?,tries=? where id=? and status='running'",(state,due,tries,job['id'])).rowcount:
            c.execute('insert into journal values(?,?,?,?,?,?)',(u,a,m.now(),job['id'],'retry' if tries and state=='queued' else 'success' if not tries and state=='queued' else state,n))
def budget(c,u):
    m.check(allowed(c,u,'AI'),'AI disabled for this profile')
    pol=policy(c,u);start=w.day()[:7]+'-01'
    requests=m.one(c,'select coalesce(sum(n),0) from counters where u=? and day>=?',u,start)[0]
    m.check(requests<pol['month'],'Monthly AI request limit reached')
    t=int(datetime.fromisoformat(start).replace(tzinfo=timezone.utc).timestamp())
    used=m.one(c,'select coalesce(sum(p+q),0) from spend where u=? and t>=?',u,t)[0]
    m.check(not pol['tokens'] or used<pol['tokens'],'Monthly reported token threshold reached')
def charge(c,u,provider):
    usage=getattr(meter,'usage',{}) or {}
    ip=usage.get('prompt_tokens');op=usage.get('completion_tokens')
    spec=m.providers.get(provider,{})
    cost=None
    if isinstance(ip,int) and isinstance(op,int) and all(k in spec for k in ('input_per_million','output_per_million')):
        cost=(ip*float(spec['input_per_million'])+op*float(spec['output_per_million']))/1e6
    c.execute('insert into spend values(?,?,?,?,?,?)',(u,m.now(),provider,ip,op,cost))
    meter.usage={}
def efficiency(c,u,a):
    senders={};review=[];duplicates=[];seen=set();large=0
    for x in w.iterate(c,a):
        if 'TRASH' in x['labels']:continue
        if x['category'] in ('Newsletters','Promotions') or re.search('digest|newsletter',x['subject'],re.I):
            d=senders.setdefault(x['sender'],dict(total=0,unread=0,last=x['ts'],example=x))
            d['total']+=1;d['unread']+=int('UNREAD' in x['labels'])
        if x['category']=='Promotions' and x['ts']<m.now()-30*86400 and len(review)<50:review.append(x)
        key=(x['sender'],x['subject'],x['size'])
        if key in seen and len(duplicates)<50:duplicates.append(x)
        seen.add(key);large+=int(x['size']>=5000000)
    stale=[dict(v,sender=k) for k,v in senders.items() if v['total']>=3 and v['unread']/v['total']>=.8]
    actions=Counter()
    for row in c.execute("select kind,msg from events where a=? and t>? and kind in ('draft','log')",(a,m.now()-604800)):
        if row['kind']=='draft':actions['drafts']+=1
        elif str(m.read(row['msg'])).startswith('Rule '):actions['rules']+=1
    actions['rules']+=m.one(c,'select coalesce(sum(n),0) from journal where a=? and t>?',a,m.now()-604800)[0]
    return dict(stale=stale[:25],review=review,duplicates=duplicates,large=large,actions=actions,seconds=actions['drafts']*90+actions['rules']*10)
def office(name,raw):
    prefix={'docx':'word/document.xml','pptx':'ppt/slides/slide','xlsx':'xl/sharedStrings.xml'}[name.rsplit('.',1)[1].lower()]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        items=[x for x in z.infolist() if x.filename.startswith(prefix) and x.filename.endswith('.xml')]
        m.check(len(items)<=120 and sum(x.file_size for x in items)<=8000000,'Document too large for preview')
        out=[]
        for item in items:
            buf=z.read(item)
            m.check(b'<!' not in buf and b'\0' not in buf,'Unsupported document markup')
            out.extend(t.strip() for t in ElementTree.fromstring(buf).itertext() if t.strip())
        return '\n'.join(out)[:16000] or 'No supported document text. XLSX preview reads shared strings only.'
def ocr(raw):
    m.check(shutil.which('tesseract'),'Install Tesseract on the host for image OCR')
    from PIL import Image
    image=Image.open(io.BytesIO(raw))
    m.check(image.width*image.height<12000000,'Image too large for OCR')
    image.thumbnail((2000,2000));b=io.BytesIO();image.convert('RGB').save(b,'PNG')
    r=subprocess.run(['tesseract','stdin','stdout'],input=b.getvalue(),capture_output=True,timeout=25)
    m.check(r.returncode==0,'OCR failed')
    return r.stdout.decode(errors='replace')[:16000] or 'No text recognized'
def rank(c,a,q):
    tokens=set(re.findall(r'[a-z0-9]+',q.lower()))-set('which what where show when from about this find that have does been were received email emails message messages mail please tell latest recent with send sent last year today the and for can you how summarize summarise summary analyze analyse give brief explain review reply draft write respond compose main points most newest show list first five inbox'.split())
    tokens={x for x in tokens if len(x)>2}
    if not tokens:
        import itertools
        return list(itertools.islice(w.iterate(c,a),1 if re.search(r'\b(latest|newest|last) (email|message)\b',q,re.I) else 5))
    import heapq
    def score(x):
        text=' '.join([x['subject'],x['sender'],x['category'],x.get('body',''),str(x['files'])]).lower()
        return (sum(3 if t in x['subject'].lower() else int(t in text) for t in tokens),x['ts'])
    ranked=heapq.nlargest(5,w.iterate(c,a),key=score)
    return [x for x in ranked if score(x)[0]]
def commands(c,u,acc,q):
    a=acc['id'];lower=q.lower().strip()
    if lower=='deadlines':
        return ('\n'.join(t['due']+' • '+t['title'] for t in m.prefs(c,u).get('tasks',[]) if t.get('a')==a) or 'No linked deadlines.',[])
    if lower in ('unread','starred','attachments','oldest','latest') or lower.startswith('find '):
        import itertools
        items=w.iterate(c,a)
        if lower in ('unread','starred'):items=(x for x in items if lower.upper() in x['labels'])
        if lower=='attachments':items=(x for x in items if x['files'])
        if lower.startswith('find '):
            words=lower[5:].split()
            items=(x for x in items if all(t in (x['subject']+' '+x['sender']).lower() for t in words))
        if lower=='oldest':
            import heapq
            items=heapq.nsmallest(10,items,key=lambda x:x['ts'])
        refs=list(itertools.islice(items,10))
        return ('\n'.join(str(i+1)+'. '+w.day(x['ts'])+' · '+x['subject'] for i,x in enumerate(refs)) or 'No indexed matches.',refs)
    return None
def api(c,u,d):
    k=d['op'];a=d.get('a','');owner=u==m.admin
    if k=='meter':
        return {'usage':[dict(x) for x in c.execute('select provider,count(*) requests,sum(p) inputs,sum(q) outputs,sum(cost) usd,count(cost) priced from spend where u=? and t>=? group by provider',(u,m.now()-30*86400))],'policy':policy(c,u),'storage':storage(c,u)}
    if k in ('control','window','limits3','global3','power3'):
        m.check(owner,'Admin only',403)
        if k=='control':
            return dict(features=list(features),off=m.cfg(c,'globalOff',[]),power=m.cfg(c,'power',{'battery':15,'temperature':44}),users={r[0]:dict(policy(c,r[0]),used=storage(c,r[0])) for r in c.execute('select name from users')},windows=m.cfg(c,'windows',[]),jobs=[dict(x) for x in c.execute('select * from journal order by t desc limit 100')],queue=[dict(x) for x in c.execute('select id,u,status,due,tries from plans order by due limit 100')])
        if k=='power3':
            m.setcfg(c,'power',dict(battery=max(10,min(90,int(d['battery']))),temperature=max(30,min(44,int(d['temperature'])))))
        if k=='window':
            windows=[x for x in m.cfg(c,'windows',[]) if x[1]>m.now()]
            if d.get('cancel'):windows=[x for x in windows if x[0]!=int(d['cancel'])]
            else:
                t=when(c,u,d['date']);m.check(t>m.now(),'Pick a future date')
                windows.append([t,t+60*max(1,min(1440,int(d['minutes'])))])
            m.setcfg(c,'windows',windows)
        if k=='global3':m.setcfg(c,'globalOff',[x for x in features if d.get(x)])
        if k=='limits3':
            name=d['name'];m.check(m.user(c,name),'Unknown profile')
            policies=m.cfg(c,'gates',{})
            policies[name]=dict(disabled=[x for x in features if d.get(x)],mb=max(1,min(int(d['mb']),5000)),month=max(0,int(d['month'])),tokens=max(0,int(d['tokens'])))
            m.setcfg(c,'gates',policies)
        m.event(c,u,k);return {}
    if k=='editTask':
        p=m.prefs(c,u);task=p['tasks'][int(d['i'])]
        task.update(title=d['title'][:200],due=datetime.fromisoformat(d['due']).date().isoformat())
        m.save(c,u,p);return {}
    acc=m.account(c,u,a)
    if k=='efficiency':return efficiency(c,u,a)
    if k=='agenda':
        return dict(jobs=jobs(c,a),rules=[x for x in m.prefs(c,u).get('advanced',[]) if x['a']==a],history=[dict(x) for x in c.execute('select * from journal where a=? order by t desc limit 40',(a,))])
    if k=='plan':
        guard(c,u,k)
        if d.get('cancel'):c.execute('delete from plans where a=? and id=?',(a,d['cancel']))
        elif d.get('retry'):c.execute("update plans set status='queued',tries=0,due=? where a=? and id=? and status in ('failed','disabled')",(m.now(),a,d['retry']))
        else:
            r=next((x for x in m.prefs(c,u).get('advanced',[]) if x['a']==a and x['id']==d['rule'] and x['enabled']),None)
            m.check(r and d['repeat'] in ('Once','Daily','Weekly'),'Choose an enabled rule')
            c.execute("insert into plans values(?,?,?,?,?,?,'queued',0)",(m.token(),u,a,r['id'],when(c,u,d['date']),d['repeat']))
        return {}
    if k=='deadlineScan':
        guard(c,u,'xExtract');m.check(acc['until']>m.now(),'Start scanning this account first')
        ac=None if m.read(acc['auth']).get('demo') else m.access(acc)
        n=0;count=0
        for x in w.iterate(c,a):
            if count>=10 or m.account(c,u,a)['until']<=m.now():break
            if 'INBOX' not in x['labels'] or x.get('datesRead'):continue
            body=m.content(acc,x,x['id'],ac)
            n+=w.extract(c,u,a,x['id'],x,x['ts'],body)
            w.annotate(c,a,x['id'],{'datesRead':True});count+=1;c.commit()
        return dict(n=n,count=count)
    m.check(False,'Unknown operation')
