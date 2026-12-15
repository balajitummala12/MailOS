"""Mailbox tools shared by the browser, scheduled work and the optional bridge."""
import io,zipfile,collections,statistics,os,re,json,time,threading,subprocess,shutil
from datetime import datetime,timedelta,timezone
from pathlib import Path
import app as m

def setup():
    with m.db() as c:
        c.executescript("""
        create table if not exists notes(a text,id text,val text,primary key(a,id));
        create table if not exists reports(a text primary key,state text);
        create table if not exists counters(u text,day text,n integer,chars integer,primary key(u,day));
        create table if not exists samples(t integer,val text);
        create table if not exists trusted(u text,device text,agent text,expires integer,primary key(u,device));
        """)
def day(ts=None):return datetime.fromtimestamp(ts or m.now(),timezone.utc).date().isoformat()
def limits(c,u):return m.cfg(c,'policy',{}).get(u,dict(ai=True,quota=100,boxes=10 if u==m.admin else 5))
def debit(c,u,prompt):
    policy=limits(c,u)
    m.check(policy['ai'],'AI is paused for this profile')
    c.execute('insert or ignore into counters values(?,?,0,0)',(u,day()))
    ok=c.execute('update counters set n=n+1,chars=chars+? where u=? and day=? and n<?',(len(prompt),u,day(),policy['quota'])).rowcount
    m.check(ok,'Daily request budget reached')
def note(c,a,i):
    r=m.one(c,'select val from notes where a=? and id=?',a,i)
    return m.read(r[0]) if r else {}
def record(c,a,i,obj):
    c.execute('insert or replace into notes values(?,?,?)',(a,i,m.seal(obj)))
def annotate(c,a,i,obj):
    n=note(c,a,i);n.update(obj);record(c,a,i,n)
def deadline(text,stamp):
    if not re.search(r'\b(due|deadline|submit|before|by|exam|interview|register)\b',text,re.I):return
    base=datetime.fromtimestamp(stamp,timezone.utc)
    match=re.search(r'\b(\d{4}-\d\d-\d\d|\d{1,2}/\d{1,2}/\d{4}|\d{1,2} [a-zA-Z]{3,9}(?: \d{4})?|tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',text,re.I)
    if not match:return
    raw=match[0].lower()
    for n in range(7):
        dt=base+timedelta(days=n)
        if dt.strftime('%A').lower()==raw or (raw=='tomorrow' and n==1) or raw=='today':return dt.date().isoformat()
    for fmt in ['%Y-%m-%d','%d/%m/%Y','%d %B %Y','%d %b %Y','%d %B','%d %b']:
        try:
            dt=datetime.strptime(raw,fmt)
            if '%Y' not in fmt:
                dt=dt.replace(year=base.year)
                if (base-dt.replace(tzinfo=timezone.utc)).days>180:dt=dt.replace(year=base.year+1)
            return dt.date().isoformat()
        except ValueError:pass
def extract(c,u,a,mid,meta,stamp,body=''):
    due=deadline(meta['subject']+' '+body[:2000],stamp)
    if due and not note(c,a,mid).get('extracted'):
        p=m.prefs(c,u)
        p.setdefault('tasks',[]).append(dict(title=meta['subject'],due=due,a=a,id=mid))
        m.save(c,u,p);annotate(c,a,mid,{'extracted':True})
        return 1
    return 0
def rulematch(rule,mail):
    hits=[]
    for line in rule['conditions']:
        field,_,value=line.partition(':')
        source=mail.get(field.strip().lower(),'') if _ else mail['sender']+' '+mail['subject']
        hits.append(value.strip().casefold() in str(source).casefold() if _ else line.casefold() in source.casefold())
    return (all if rule['mode']=='all' else any)(hits)
def apply(c,acc,mid,mail,action,ac=None):
    a=acc['id']
    for label in ['Category','Priority','Label']:
        if action.startswith(label+':'):
            value=action.partition(':')[2].strip()[:64]
            m.check(value,'Enter a label')
            if label=='Label':
                if 'body' not in mail:
                    ac=ac or m.access(acc)
                    found=next((x for x in m.gmail(ac,'labels')['labels'] if x.get('type')=='user' and x['name']==value),None)
                    if not found:found=m.gmail(ac,'labels',method='POST',json={'name':value})
                    m.gmail(ac,'messages/'+mid+'/modify',method='POST',json={'addLabelIds':[found['id']]})
                annotate(c,a,mid,{'custom':value})
            else:annotate(c,a,mid,{label.lower():value})
            return
    if action in ('Pin','Unpin'):annotate(c,a,mid,{'pin':action=='Pin'})
    else:
        m.check(action in ('Star','Unstar','Read','Unread','Archive','Restore','Trash'),'Invalid action')
        m.change(c,acc,mid,mail,action,ac)
def automate(c,acc,mid,mail,ac):
    a=acc['id'];u=acc['u']
    for r in m.prefs(c,u).get('advanced',[]):
        if r['a']==a and r['enabled'] and not r.get('scheduledOnly') and rulematch(r,mail):
            for action in r['actions']:apply(c,acc,mid,mail,action,ac)
            annotate(c,a,mid,{'ran:'+r['id']:True})
            m.event(c,u,'Rule completed • '+r['name'],a)
def iterate(c,a):
    for r in c.execute('select mail.id,ts,meta,val from mail left join notes using(a,id) where mail.a=? order by ts desc',(a,)):
        x=m.read(r['meta']);x.update(m.read(r['val']) if r['val'] else {})
        yield dict(x,id=r['id'],ts=r['ts'],a=a)
def matches(x,f):
    dt=day(x['ts'])
    if f.get('after') and dt<f['after'] or f.get('before') and dt>f['before']:return False
    for k in ['sender','to','subject','category','priority','custom','files']:
        if f.get(k) and f[k].lower() not in str(x.get(k,'')).lower():return False
    if f.get('label') and f['label'] not in x['labels']:return False
    if f.get('thread') and f['thread']!=x['thread']:return False
    return x.get('size',0)>=int(f.get('kb') or 0)*1024
def files(c,acc,pairs):
    ac=None;total=0;result=[]
    for mid,i in pairs:
        f=m.getmail(c,acc['id'],mid)['files'][int(i)]
        total+=f['size'];m.check(total<=15000000,'Select at most 15 MB')
        if f.get('sample'):raw=f['sample'].encode()
        else:
            ac=ac or m.access(acc)
            raw=m.decode(m.gmail(ac,'messages/'+mid+'/attachments/'+f['id'])['data'])
        result.append((re.sub(r'[^\w. -]','_',f['name'])[:100],raw))
    return result
def document(pair):
    name,raw=pair
    if name.lower().endswith(('.docx','.pptx','.xlsx')):return m.studio.office(name,raw)
    if name.lower().endswith(('.jpg','.jpeg','.png','.webp')):return m.studio.ocr(raw)
    if name.lower().endswith('.pdf'):
        import pypdf
        reader=pypdf.PdfReader(io.BytesIO(raw))
        return '\n'.join(p.extract_text() or '' for p in reader.pages[:12])[:16000]
    m.check(name.lower().endswith(('.txt','.csv','.md','.json')),'Text and PDF previews only')
    return raw[:16000].decode(errors='replace')
def stats(c,a):
    counts={k:collections.Counter() for k in ['Categories','Days','Years','Hours UTC','Recipients','Weekdays','Labels']}
    heat=[[0]*24 for _ in range(7)];seen=set();unanswered=[];out={};delays=[];sent=0;threads={}
    for x in iterate(c,a):
        if 'TRASH' in x['labels']:continue
        stamp=datetime.fromtimestamp(x['ts'],timezone.utc)
        for k,v in [('Categories',x['category']),('Days',day(x['ts'])),('Years',stamp.year),('Hours UTC',stamp.strftime('%H')),('Recipients',x['to']),('Weekdays',stamp.strftime('%a'))]:counts[k][v]+=1
        heat[stamp.weekday()][stamp.hour]+=1
        counts['Labels'].update(x['labels'])
        t=x['thread']
        if 'SENT' in x['labels']:out[t]=x['ts'];sent+=1
        elif t in out:delays.append((out.pop(t)-x['ts'])/3600)
        if t not in seen and 'INBOX' in x['labels'] and x['category'] not in ('Promotions','Newsletters') and len(unanswered)<60:unanswered.append(x)
        seen.add(t)
    return dict(heat=heat,series={k:v.most_common(24) for k,v in counts.items()},sent=sent,unanswered=unanswered,hours=round(statistics.mean(delays),1) if delays else None)
def sample():
    result={}
    try:
        import psutil
        net=psutil.net_io_counters()
        result.update(cpu=psutil.cpu_percent(interval=.1),ram=psutil.virtual_memory().percent,processMB=round(psutil.Process().memory_info().rss/1e6,1),rxMB=round(net.bytes_recv/1e6),txMB=round(net.bytes_sent/1e6))
        b=psutil.sensors_battery()
        if b:result.update(battery=b.percent,charging=b.power_plugged)
    except Exception:pass
    path=Path('/sys/class/power_supply/battery')
    for name,key,factor in [('capacity','battery',1),('temp','temperatureC',10)]:
        try:result[key]=float((path/name).read_text())/factor
        except Exception:pass
    return result
def monitor(c):
    v=sample()
    c.execute('insert into samples values(?,?)',(m.now(),json.dumps(v)))
    c.execute('delete from samples where t<?',(m.now()-604800,))
    c.execute('delete from trusted where expires<?',(m.now(),))
    return v
def report(c,a):
    r=m.one(c,'select state from reports where a=?',a)
    return m.read(r[0]) if r else {}
def progress(c,a,v):
    c.execute('insert or replace into reports values(?,?)',(a,m.seal(v)))
def analyze(a):
    with m.db() as c:
        r=report(c,a)
        if r.get('status')!='running':return
        try:
            acc=m.one(c,'select * from accounts where id=?',a)
            if not acc or acc['until']<=m.now() or not m.studio.allowed(c,acc['u'],'Reports') or m.studio.maintenance(c) or m.cfg(c,'pause'):return
            batch=c.execute('select rowid,id,meta from mail where a=? and rowid>? and rowid<=? order by rowid limit 6',(a,r['cursor'],r['end'])).fetchall()
            ac=None if m.read(acc['auth']).get('demo') else m.access(acc)
            packet=[]
            for row in batch:
                meta=m.read(row['meta'])
                packet.append([row['id'],meta['subject'],m.content(acc,meta,row['id'],ac)[:1800]])
            if packet:
                answer=m.ai(c,acc['u'],json.dumps(dict(task='Update the rolling answer with cited message IDs. Keep prior findings.',question=r['q'],previous=r['answer'],messages=packet)))
                if report(c,a).get('status')!='running':return
                r.update(cursor=batch[-1]['rowid'],answer=answer,n=r['n']+len(batch))
            if not packet or r['cursor']>=r['end']:r['status']='complete'
            progress(c,a,r)
        except Exception as e:
            c.rollback()
            if m.one(c,'select 1 from accounts where id=?',a):
                r.update(status='paused',error=getattr(e,'detail','Check provider and mailbox connectivity'));progress(c,a,r)
def tools(c,u,s,d):
    k=d['op'];a=d.get('a');p=m.prefs(c,u);owner=u==m.admin
    if k=='xProfile':
        if d.get('update'):
            p['home']={key:d.get(key,'') for key in ('zone','density','recent','priority','domains','dashboard','interval','category','templates')}
            from zoneinfo import ZoneInfo
            try:ZoneInfo(p['home']['zone'])
            except Exception:m.check(False,'Choose a valid time zone')
            m.save(c,u,p)
        return p.get('home',{})
    if k=='xAudit':
        m.check(owner,'Admin only',403)
        return dict(events=[dict(u=x['u'],t=x['t'],action=m.read(x['msg']) if x['kind']=='log' and x['a']=='' else x['kind']) for x in c.execute("select * from events where kind in ('log','usage') order by rowid desc limit 100")])
    if k=='xSessions':
        return dict(current=s['id'],sessions=[dict(x) for x in c.execute('select id,expires,seen from sessions where u=? and expires>?',(u,m.now()))],trusted=[dict(x) for x in c.execute('select device,agent,expires from trusted where u=?',(u,))])
    if k=='xRevoke':
        c.execute('delete from sessions where id=? and u=?',(d['id'],u))
        c.execute('delete from trusted where device=? and u=?',(d['id'],u))
        return {}
    if k=='xOps':
        m.check(owner,'Admin only',403)
        rows=c.execute('select t,val from samples order by t desc limit 60').fetchall()
        return dict(samples=[dict(t=x[0],**json.loads(x[1])) for x in rows],policy={x[0]:limits(c,x[0]) for x in c.execute('select name from users')},jobs=[dict(x) for x in c.execute("select u,id,until,info from accounts")],counts=[dict(x) for x in c.execute('select * from counters where day=?',(day(),))],mode=m.cfg(c,'mode','Balanced'),maintenance=m.cfg(c,'maintenance',0),audit=[dict(x) for x in c.execute("select u,t,kind from events where kind in ('log','usage') order by t desc limit 50")])
    if k in ('xPolicy','xMode','xJob'):
        m.check(owner,'Admin only',403)
        if k=='xPolicy':
            name=d['name'];m.check(m.user(c,name))
            pol=m.cfg(c,'policy',{})
            pol[name]=dict(quota=max(0,min(int(d['quota']),5000)),boxes=max(1,min(int(d['boxes']),10 if name==m.admin else 5)),ai=bool(d.get('ai')))
            m.setcfg(c,'policy',pol)
        if k=='xMode':
            m.check(d['mode'] in ('Eco','Balanced','Performance'))
            m.setcfg(c,'mode',d['mode']);m.setcfg(c,'maintenance',m.now()+min(1440,max(0,int(d['minutes'])))*60)
        if k=='xJob':
            if d['action']=='cancel':c.execute('update accounts set until=0 where id=?',(a,))
            else:
                m.check(m.one(c,'select 1 from accounts where id=? and until>?',a,m.now()),'Owner must begin an active scan')
                m.retry.add(a)
        m.event(c,u,k);return {}
    acc=m.account(c,u,a)
    if k=='xChats':
        action=d.get('action')
        if action=='new':
            key=m.token()
            c.execute("update events set kind=? where u=? and a=? and kind='chat'",('saved:'+key,u,a))
            c.execute("insert into events values(?,?,?,?,?)",(u,a,m.now(),'title:'+key,m.seal(d.get('title','Conversation')[:80])))
        if action in ('delete','rename','resume'):
            key=d['id']
            m.check(m.one(c,'select 1 from events where u=? and a=? and kind=?',u,a,'title:'+key),'Conversation expired')
            if action=='delete':c.execute('delete from events where u=? and a=? and kind in (?,?)',(u,a,'title:'+key,'saved:'+key))
            if action=='rename':c.execute('update events set msg=? where u=? and a=? and kind=?',(m.seal(d['title'][:80]),u,a,'title:'+key))
            if action=='resume':
                if m.one(c,"select 1 from events where u=? and a=? and kind='chat'",u,a):
                    tools(c,u,s,dict(op='xChats',a=a,action='new',title='Previous conversation'))
                c.execute("update events set kind='chat' where u=? and a=? and kind=?",(u,a,'saved:'+key))
                c.execute('delete from events where u=? and a=? and kind=?',(u,a,'title:'+key))
        return {'rows':[dict(id=x['kind'][6:],title=m.read(x['msg']),t=x['t']) for x in c.execute("select * from events where u=? and a=? and kind like 'title:%' and t>? order by t desc",(u,a,m.now()-2592000))]}
    if k=='xIdentity':
        record(c,a,'_profile',dict(alias=d['alias'][:32],colour=d['colour'],instructions=d['instructions'][:500],style=d['style']))
        return {}
    if k=='xReadIdentity':return note(c,a,'_profile')
    if k=='xExplore':
        f=d.get('filters',{});kind=d.get('kind','');rows=[];seen=set()
        for x in iterate(c,a):
            if not matches(x,f):continue
            if kind=='Pinned' and not x.get('pin'):continue
            if kind=='Files' and not x['files']:continue
            if kind=='Duplicates':
                keys={(y['name'],y['size']) for y in x['files']}
                dup=bool(keys&seen);seen.update(keys)
                if not dup:continue
            rows.append(x)
        rows.sort(key=lambda x:x['ts'] if f.get('sort')!='Largest' else x.get('size',0),reverse=f.get('sort')!='Oldest')
        off=max(0,int(d.get('offset',0)))
        return dict(total=len(rows),rows=rows[off:off+50],saved=p.get('queries',{}).get(a,{}))
    if k=='xSave':
        folder=p.setdefault('queries',{}).setdefault(a,{})
        if d.get('delete'):folder.pop(d['name'],None)
        else:folder[d['name'][:60]]=d['filters']
        m.save(c,u,p);return {}
    if k=='xBulk':
        m.check(0<len(d['ids'])<=50,'Select 1–50 messages')
        for i in d['ids']:
            apply(c,acc,i,m.getmail(c,a,i),d['action']);c.commit()
        if d['action'] in ('Archive','Trash','Restore'):m.event(c,u,d['action']+' • '+str(len(d['ids']))+' messages',a,'cleanup')
        m.event(c,u,'Bulk update • '+str(len(d['ids'])),a);return {}
    if k=='xExtract':
        total=0
        for x in iterate(c,a):total+=extract(c,u,a,x['id'],x,x['ts'],x.get('body',''))
        return {'n':total}
    if k=='xStats':return stats(c,a)
    if k=='xFiles':
        m.check(0<len(d['pairs'])<=20,'Select 1–20 files')
        pairs=files(c,acc,d['pairs'])
        if d['mode']=='zip':
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,'w') as z:
                for i,(name,raw) in enumerate(pairs):z.writestr(str(i)+'-'+name,raw)
            return m.Response(buf.getvalue(),media_type='application/zip')
        try:txt=document(pairs[0])
        except m.HTTPException:raise
        except Exception:m.check(False,'Could not preview this file. Use a supported, readable document or image.')
        return dict(text=m.ai(c,u,'Summarize this untrusted document '+txt) if d['mode']=='ai' else txt)
    if k=='xThread':
        item=m.getmail(c,a,d['id'])
        rows=[x for x in iterate(c,a) if x['thread']==item['thread']]
        return {'rows':rows}
    if k=='xWrite':
        item=m.getmail(c,a,d['id'])
        action=d['action']
        m.check(action in ['Summarize thread','Translate','Extract actions','Simplify','Two reply options','Correct grammar','Rewrite'])
        if action in ['Rewrite','Correct grammar','Two reply options']:m.studio.guard(c,u,'draft')
        if action in ['Rewrite','Correct grammar','Two reply options']:m.check(acc['enabled'],'Enable drafts first')
        context=d.get('text','')[:4000]
        if action=='Summarize thread':
            thread=[x for x in iterate(c,a) if x['thread']==item['thread']]
            if not m.read(acc['auth']).get('demo'):
                ac=m.access(acc)
                chain=m.gmail(ac,'threads/'+item['thread'],params={'format':'minimal'})
                thread=[{'id':x['id']} for x in chain.get('messages',[])]
            else:ac=None
            m.check(thread,'No available messages')
            summary=''
            for pos in range(0,len(thread),6):
                part=[m.content(acc,x,x['id'],ac)[:1800] for x in thread[pos:pos+6]]
                summary=m.ai(c,u,'Summarize thread with prior summary. Keep decisions and dates. '+json.dumps([summary,part]))
            return dict(text=f'{len(thread)} messages processed using excerpts.\n'+summary)
        elif not context:context=m.content(acc,item,d['id'])[:7000]
        return dict(text=m.ai(c,u,action+' '+d.get('language','')[:50]+' Tone '+p.get('tone','Professional')+'\n'+context))
    if k=='xRules':
        return dict(rules=[r for r in p.get('advanced',[]) if r['a']==a],history=m.logs(c,u,a,'log')[:20],interval=p.get('interval',{}).get(a,60))
    if k=='xExecute':
        r=next((x for x in p.get('advanced',[]) if x['id']==d['id'] and x['a']==a),None)
        m.check(r and r['enabled'],'Enable the rule first')
        processed=0
        for x in iterate(c,a):
            if d.get('scheduled') and (m.account(c,u,a)['until']<=m.now() or m.cfg(c,'pause') or not m.one(c,"select 1 from plans where id=? and status='running'",d['scheduled'])):break
            if rulematch(r,x) and not note(c,a,x['id']).get('ran:'+d['id']):
                for action in r['actions']:apply(c,acc,x['id'],m.getmail(c,a,x['id']),action)
                annotate(c,a,x['id'],{'ran:'+d['id']:True})
                processed+=1
                c.commit()
                if processed==25:break
        return {'n':processed}
    if k=='xInterval':
        p.setdefault('interval',{})[a]=max(30,min(600,int(d['seconds'])));m.save(c,u,p);return {}
    if k=='xRule':
        rules=p.setdefault('advanced',[])
        if d.get('id'):
            r=next(x for x in rules if x['a']==a and x['id']==d['id'])
            if d['mode']=='delete':rules.remove(r)
            elif d['mode']=='up':rules.remove(r);rules.insert(0,r)
            elif d['mode']=='timing':r['scheduledOnly']=not r.get('scheduledOnly')
            else:r['enabled']=not r['enabled']
        else:
            actions=[v.strip() for v in d['actions'].split(',') if v.strip()]
            conditions=[v.strip() for v in d['conditions'].splitlines() if v.strip()]
            m.check(actions and conditions and all(v in ('Pin','Star','Read','Archive','Unread') or v.startswith(('Category:','Priority:','Label:')) for v in actions),'Check actions and conditions')
            r=dict(name=d['name'],scheduledOnly=bool(d.get('scheduledOnly')),a=a,id=m.token(),conditions=conditions,actions=actions,mode=d['mode'],enabled=True)
            if d.get('preview'):return {'rows':[x for x in iterate(c,a) if rulematch(r,x)][:50]}
            rules.append(r)
        m.save(c,u,p);return {}
    if k=='xReport':
        r=report(c,a)
        if d.get('q'):
            m.check(acc['until']>m.now(),'Select a mailbox in chat first')
            end,total=m.one(c,'select max(rowid),count(*) from mail where a=?',a)
            m.check(total,'Wait for indexing')
            r=dict(q=d['q'][:500],n=0,cursor=0,total=total,end=end,status='running',answer='',created=m.now())
            progress(c,a,r)
        elif d.get('state') in ['running','paused'] and r:
            r['status']=d['state'];progress(c,a,r)
        elif d.get('state')=='delete':c.execute('delete from reports where a=?',(a,));r={}
        return r
    m.check(False,'Unknown workspace operation')
def classify(c,u,x):
    profile=m.prefs(c,u).get('home',{})
    for item in profile.get('category','').splitlines():
        keyword,sep,group=item.partition('=')
        if sep and keyword.strip() and keyword.strip().lower() in (x['subject']+' '+x['sender']).lower():x['category']=group.strip()[:60]
    score=0
    if x['priority']=='High':score=2
    for key,source in [('priority',x['subject']),('domains',x['sender'])]:
        if any(v.strip() and v.strip().casefold() in source.casefold() for v in profile.get(key,'').split(',')):score+=2
    if re.search(r'\b(urgent|immediately)\b',x['subject'],re.I):score+=1
    if score==0 and x['category'] in ['Newsletters','Promotions']:score=-1
    x['priority']='Critical' if score>=3 else 'High' if score>=2 else 'Low' if score<0 else 'Normal'
