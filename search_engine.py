"""Opt-in, bounded mailbox reports. Scan checkpoints live in encrypted chat events."""
import re,secrets,hashlib
from datetime import datetime,timedelta
from collections import Counter
import app as m
import priority_engine as tri

TRACKS={
 'opportunities':'{intern internship internships hackathon scholarship "job alert" placement trainee hiring stipend}',
 'applications':'{"application received" "thank you for applying" shortlisted interview rejected "not selected" "offer letter" "been selected"}',
 'deadlines':'{deadline "due date" "submit by" "apply by" "last date" "register by" "respond by" "expires on"}',
 'replies':'{"please reply" "please confirm" "respond by" "reply required" "awaiting your response" "can you attend" "can you confirm"}',
 'finance':'{payment invoice transaction "account statement" refund receipt bank}',
 'security':'{"new device" "security alert" "sign-in" suspicious "login detected" "login attempt" unauthorized OTP}',
}
NAMES={'priority':'Priority review','weekly':'Weekly briefing','daily':'Daily briefing','timeline':'Email timeline','history':'Historical search',
       'applications':'Application tracker','opportunities':'Opportunity tracker','deadlines':'Deadline tracker','replies':'Reply tracker','finance':'Financial overview','security':'Security overview','rank':'Ranked results'}
NAMES.update(audit='Full mailbox scan',monthly='Monthly briefing')



def expression(text):
    """Bounded AND / OR / NOT grammar. Adjacent words are an exact phrase."""
    tokens=re.findall(r'(?:[a-z]+:)?"[^"]*"|[()]|[^\s()"]+',text,re.I)
    m.check(text.count('"')%2==0 and 0<len(tokens)<=96,'Use balanced quotes and at most 96 search tokens.')
    pos=0
    def eat(word):
        nonlocal pos
        if pos<len(tokens) and tokens[pos].lower()==word:
            pos+=1;return True
        return False
    def atom():
        nonlocal pos
        if eat('not'):return ('not',atom())
        if eat('('):
            node=union()
            m.check(eat(')'),'Close the parentheses in your search.')
            return node
        start=pos
        while pos<len(tokens) and tokens[pos].lower() not in ('and','or','not','(',')'):pos+=1
        m.check(pos>start,'Supply a search term on both sides of each operator.')
        value=' '.join(tokens[start:pos])
        key,sep,term=value.partition(':')
        if not sep or key.lower() not in ('from','to','subject','file','body','is','after','before','has','amount','in','label'):
            key,term='any',value
        term=term.strip().strip('"').casefold()
        m.check(bool(term),'Supply a value for each search filter.')
        if key in ('after','before'):
            try:datetime.strptime(term,'%Y-%m-%d')
            except ValueError:m.check(False,'Use YYYY-MM-DD for dates.')
        if key=='amount':m.check(re.fullmatch(r'[<>]=?\s*\d{1,10}',term),'Use amount:>=15000 for INR values.')
        if key=='is':m.check(term in ('read','unread','important','starred','sent','draft'),'Unknown message status.')
        if key=='has':m.check(term=='attachment','Use has:attachment.')
        return ('term',key.lower(),term)
    def intersection():
        node=atom()
        while eat('and'):node=('and',node,atom())
        return node
    def union():
        node=intersection()
        while eat('or'):node=('or',node,intersection())
        return node
    result=union()
    m.check(pos==len(tokens),'Join terms with AND or OR and check parentheses.')
    return result

def satisfies(tree,x,body,z):
    norm=lambda s:' '.join(s.casefold().split())
    fields={'subject':norm(x.get('subject','')),'from':norm(x.get('sender','')),'to':norm(x.get('to','')+' '+x.get('cc','')),
            'body':norm(body),'file':norm(' '.join(f.get('name','') for f in x.get('files',[])))}
    labels={str(v).casefold() for v in x['labels']}
    def run(n):
        if n[0]=='and':return run(n[1]) and run(n[2])
        if n[0]=='or':return run(n[1]) or run(n[2])
        if n[0]=='not':return not run(n[1])
        _,k,v=n
        if k=='any':return any(v in value for value in fields.values())
        if k=='has':return bool(x.get('files'))
        if k in ('in','is','label'):return ('unread' not in labels) if k=='is' and v=='read' else v in labels
        if k in ('after','before'):
            d=datetime.fromtimestamp(x['ts'],z).date().isoformat()
            return d>=v if k=='after' else d<v
        if k=='amount':
            import operator
            from decimal import Decimal
            compare={'<':operator.lt,'>':operator.gt,'<=':operator.le,'>=':operator.ge}[v[:2] if '=' in v else v[0]]
            target=Decimal(v.lstrip('<>= '))
            for val,unit in re.findall(r'(?:₹|\binr|\brs\.?)\s*(\d[\d,]{0,15}(?:\.\d{1,2})?)\s*(k\b|lakh\b)?',fields['subject']+' '+fields['body']):
                if compare(Decimal(val.replace(',',''))*{'k':1000,'lakh':100000}.get(unit,1),target):return True
            return False
        return v in fields[k]
    return run(tree)

def load_batch(ac,ids):
    """Overlap at most three Gmail GETs per batch. Database work stays on the caller."""
    from concurrent.futures import ThreadPoolExecutor
    def load(mid):
        try:return m.gmail(ac,'messages/'+mid,params={'format':'full'})
        except m.HTTPException as exc:return exc
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(zip(ids,pool.map(load,ids)))


def snapshot(ac,c,acc):
    if not ac:
        return dict(messagesTotal=m.one(c,'select count(*) from mail where a=?',acc['id'])[0],historyId='sample')
    info=m.gmail(ac,'profile',params=dict(fields='messagesTotal,historyId'))
    m.check('messagesTotal' in info and info.get('historyId') is not None,'Gmail did not provide a mailbox count. Resume to retry.')
    return dict(messagesTotal=int(info['messagesTotal']),historyId=str(info['historyId']))

def inventory(c,acc,ac,p,s,chat):
    """One ID page per request. Persist only encrypted, account-scoped batches."""
    if 'startProfile' not in s:
        s['startProfile']=snapshot(ac,c,acc)
        s.update(done=False,expected=s['startProfile']['messagesTotal'],listed=0,duplicates=0,phase='Listing',pages=0,partial=0,unreadable=0)
    cursor=s.get('cursor','')
    if ac:
        args=dict(maxResults=500,includeSpamTrash='true',fields='messages/id,nextPageToken')
        if cursor:args['pageToken']=cursor
        result=m.gmail(ac,'messages',params=args)
        ids=[x['id'] for x in result.get('messages',[])]
        nxt=result.get('nextPageToken','')
    else:
        rows,nxt=chat.page(c,acc,None,'in:anywhere',cursor,500)
        ids=[x['id'] for x in rows]
    m.check(not nxt or nxt!=cursor,'Repeated Gmail page. Start a fresh scan.')
    known=set()
    for row in c.execute('select msg from events where u=? and a=? and kind=?',(acc['u'],acc['id'],batchkey(p)+':ids')):
        page=m.read(row[0])
        m.check(not nxt or nxt!=page['next'],'Gmail repeated an earlier page. Start a fresh scan.')
        known.update(page['ids'])
    unique=list(dict.fromkeys(i for i in ids if i not in known))
    s['duplicates']+=len(ids)-len(unique)
    s['listed']+=len(unique)
    m.event(c,acc['u'],dict(ids=unique,next=nxt),acc['id'],batchkey(p)+':ids')
    s.update(pages=s['pages']+1,cursor=nxt)
    if not nxt:s.update(phase='Reading',part=0,offset=0)

def take_ids(c,acc,p,s,size):
    ids=[]
    while len(ids)<size and s['part']<s['pages']:
        row=m.one(c,'select msg from events where u=? and a=? and kind=? order by rowid limit 1 offset ?',acc['u'],acc['id'],batchkey(p)+':ids',s['part'])
        m.check(row,'Saved scan expired. Start a fresh scan.')
        group=m.read(row[0])['ids']
        take=group[s['offset']:s['offset']+size-len(ids)]
        ids.extend(take)
        s['offset']+=len(take)
        if s['offset']>=len(group):s.update(part=s['part']+1,offset=0)
    return ids,'inventory' if s['part']<s['pages'] else ''

def audit_finish(c,acc,ac,p,s):
    if s.get('limited'):
        s.update(verified=False,phase='Limited')
        return
    end=snapshot(ac,c,acc)
    s['changed']=end!=s['startProfile']
    s['verified']=bool(not s['changed'] and s['listed']==s['expected']==s['n']==s['bodies'] and not s['failed'] and not s['partial'] and not s['unreadable'])
    s['phase']='Verified' if s['verified'] else 'Partial'

def audit_text(p,s):
    detail=[f"{s['listed']} unique IDs listed · {s['expected']} reported by Gmail at start",
            f"{s['bodies']} readable · {s['partial']} partial · {s['unreadable']} unreadable · {s['failed']} unavailable"]
    if p.get('needle'):detail.append('Local filter applied to accessible headers, filenames and decoded text. Attachment contents excluded.')
    if s.get('duplicates'):detail.append(f"{s['duplicates']} repeated IDs skipped.")
    if s.get('changed'):detail.append('Mailbox changed during this scan. Run again for a fresh count.')
    if s['expected']!=s['listed']:detail.append('The unique ID count differs from the starting mailbox total.')
    if s.get('verified'):detail.append('Message coverage verified against a stable mailbox count. Attachment contents excluded.')
    return detail


def options(c,acc):
    return m.workspace.note(c,acc['id'],'_search37')

def settings(c,acc,d):
    opts=options(c,acc)
    if d.get('profile') is not None:
        profile=d['profile']
        m.check(isinstance(profile,dict),'Invalid profile.')
        fields=('skills','interests','locations','university','course','year','mode','contacts','minimum')
        clean={k:str(profile.get(k,'')).strip()[:180] for k in fields}
        m.check(re.fullmatch(r'[0-9]{0,9}',clean['minimum']),'Use a whole rupee amount.')
        opts['profile']=clean
        opts['limit']=max(0,min(50000,int(str(profile.get('limit',0))) if re.fullmatch('[0-9]{1,5}',str(profile.get('limit',0))) else 0))
        m.workspace.record(c,acc['id'],'_search37',opts)
    return opts

def plan(t,z,last,chat):
    now=datetime.now(z).date()
    scope=chat.INCOMING
    kind=''
    count=5
    order='priority'
    money=None
    terms=''
    detailed=True
    audit=re.fullmatch(r'(?:(?:full|complete|entire) mailbox scan|scan (?:my |the )?(?:whole|entire|full) (?:gmail|mailbox|mail|inbox)|scan all (?:my )?(?:emails|mails)|exhaustive search)(?: (?:for|about|regarding) (.+))?',t)
    if audit:
        if audit[1]:expression(audit[1])
        return dict(kind='audit',query='in:anywhere',order='oldest',needle=(audit[1] or '').strip(),money=None,detail=True,count=5,due='')
    if t in ('monthly briefing','monthly digest','monthly overview','this month','this month briefing'):
        kind='monthly'
    elif re.search(r'\b(priority wise|priority-wise|most important|highest priority|top priority|rank by priority|urgent mails?|important (?:mails?|emails?)|needs my attention|what did i miss|anything urgent|what should i do today)\b',t) and not re.search(r'\b(?:from|subject|regarding|about|with|unread|starred|after|before)\b',t) and not t.startswith(('search ','raw ','smart ','deep ')):
        kind='priority'
        count=1 if re.search('most important|highest priority|top priority',t) else 5
        terms=chat.natural('important',z)
        terms=terms.replace('is:important','is:important "new device" "login detected" "mandatory" "payment overdue" "security alert"')
        scope=''
        detailed=False
    elif t in ('daily briefing','daily digest','today’s briefing',"today's briefing",'today briefing') or re.search(r'\b(?:all|summari[sz]e|tell me|overview|digest)\b.*\btoday\b',t) and 'mail' in t:
        kind='daily'
    elif t in ('weekly briefing','weekly digest','this week','weekly overview') or re.search(r'\b(?:all|summari[sz]e|tell me|overview|digest)\b.*\bthis week\b',t) and 'mail' in t:
        kind='weekly'
    elif t in ('timeline','email timeline','sort oldest first','oldest first','sort by oldest','sort by newest','newest first','sort by highest stipend','sort by priority','rank these results'):
        kind='timeline' if 'stipend' not in t and 'priority' not in t and 'rank' not in t else 'rank'
        scope=last.get('query','in:anywhere')
        money=last.get('money')
        order='stipend' if 'stipend' in t else 'priority' if kind=='rank' else 'newest' if 'newest' in t else 'oldest'
        detailed=kind=='rank'
    elif re.match(r'^(?:historical search|exhaustive search|search oldest first|oldest to newest|newest to oldest|search from the beginning|search all history|scan entire mailbox|timeline for|rank search)\b',t):
        match=re.match(r'^(historical search|exhaustive search|search oldest first|oldest to newest|newest to oldest|search from the beginning|search all history|scan entire mailbox|timeline for|rank search)\b',t)
        phrase=t[match.end():].strip()
        kind='rank' if match[1]=='rank search' else 'history'
        scope='in:anywhere'
        order='priority' if kind=='rank' else 'newest' if t.startswith('newest') else 'oldest'
        detailed=kind=='rank' or t.startswith('exhaustive')
        if phrase:
            phrase,money=chat.money_filter(phrase)
            terms=chat.natural(phrase,z)
            if 'in:anywhere' in terms:scope=''
    else:
        for key,rx in [('opportunities',r'opportunity tracker|find (?:internships|opportunities) suitable for me|any good opportunities|show my opportunities'),('applications',r'application tracker|track my applications|application status'),('deadlines',r'deadline tracker|upcoming deadlines|expired deadlines'),('replies',r'reply tracker|unanswered emails|did i forget to reply|what needs a reply|pending replies'),('finance',r'financial overview|finance overview'),('security',r'security overview|security alerts')]:
            if re.fullmatch(rx,t):
                kind=key;terms=TRACKS[key];break
    if not kind:return
    if kind in ('weekly','daily','monthly') or (kind=='priority' and re.search(r'\b(?:today|this week)\b',t)):
        first=now-timedelta(days=now.weekday()) if kind=='weekly' or 'this week' in t else now
        if kind=='monthly':first=now.replace(day=1)
        terms+=f' after:{chat.epoch(first,z)-1} before:{chat.epoch(now+timedelta(days=1),z)}'
    return dict(kind=kind,order=order,query=' '.join((scope+' '+terms).split()),money=money,
                detail=detailed,count=count,due=t.split()[0] if t in ('upcoming deadlines','expired deadlines') else '')

def begin(c,acc,q,p,chat):
    m.studio.guard(c,acc['u'],'stats')
    chat.active(c,acc)
    opts=options(c,acc)
    p.pop('group',None)
    p=dict(p,token=secrets.token_hex(16),limit=opts.get('limit',0),started=m.now())
    if p['kind']=='priority':
        p['limit']=min(p['limit'] or 25,25)
    label=NAMES[p['kind']]+' · reviewing your selected mailbox.'
    if p['kind']=='audit':label='Checking every accessible message ID, including Spam and Trash. Attachments are excluded.'+(' Reading limit · '+str(p['limit']) if p['limit'] else '')
    if p['kind']=='priority':label='Quick priority check · up to '+str(p['limit'])+' recent candidates using metadata.'
    return chat.response(c,acc,q,label,scan='review',query=p['query'],money=p.get('money'),plan=p,progress={'n':0,'reviewed':0,'failed':0,'found':0,'bodies':0})

def batchkey(p):return 'review37:'+p['token']

def all_hits(c,acc,p):
    for row in c.execute('select msg from events where u=? and a=? and kind=? order by rowid',(acc['u'],acc['id'],batchkey(p))):
        yield from m.read(row[0])

def ranked(c,acc,p):
    items={}
    for r in all_hits(c,acc,p):
        items[r['id']]=r
    order=p['order']
    key=lambda r:(r['ts'] if order=='newest' else -r['ts'] if order=='oldest' else r['pay'] if order=='stipend' else r['score'],r['ts'],r['id'])
    ranked_items=sorted(items.values(),key=key,reverse=True)
    if p.get('group'):
        return [r for r in ranked_items if r['group']==p['group']]
    return ranked_items

def unique_groups(hits):
    seen=set()
    result=[]
    for r in hits:
        if r['group'] not in seen:
            seen.add(r['group'])
            result.append(r)
    return result

def display(c,acc,p,stats,chat,offset=0):
    hits=ranked(c,acc,p)
    z=chat.zone(c,acc['u'])
    rows=[];lines=[];size=p['count'] if offset==0 else 5
    if not offset:
        title=NAMES[p['kind']]
        if stats.get('limited') or stats['failed'] or stats.get('verified') is False or stats.get('partial') or stats.get('unreadable'):title+=' · partial'
        lines.append('**'+title+'**')
        if p['kind']=='audit':
            lines.extend(audit_text(p,stats))
            lines.append(f"{len(hits)} matching records · {stats['n']} attempted")
        elif p['kind']=='priority' and not p.get('detail'):
            lines.append(f"Ranked {stats['reviewed']} candidates by subject, age and labels. Open the original to confirm.")
        else:
            lines.append(f"{stats['reviewed']} reviewed · {len(hits)} matches · {stats['bodies']} readable bodies")
            if stats.get('partial') or stats.get('unreadable'):lines.append(f"{stats.get('partial',0)} partial · {stats.get('unreadable',0)} unreadable")
        if stats['failed']:lines.append(f"{stats['failed']} unavailable or incomplete.")
        if stats.get('limited'):
            lines.append('Quick review only. Use rank search important for a broader review.' if p['kind']=='priority' else 'Stopped at your scan limit. Set the limit to 0 in Search tools and rerun for all candidates.')
        if hits:
            groups=Counter((r['stage'] or 'Other') if p['kind']=='applications' else r['category'] for r in hits)
            lines.append(' · '.join(f'{k} {v}' for k,v in groups.most_common(8)))
            if p['kind'] in ('weekly','daily','monthly','priority'):
                urgent=sum(r['score']>=60 for r in hits)
                lines.append(f'{urgent} flagged for closer review.' if urgent else 'No high-priority signals detected.')
            if p['order']=='stipend':lines.append('Ordered by highest INR figure near stipend wording. Verify the amount and period.')
            if p['kind']=='replies':lines.append('No later sent message found in the checked threads. Confirm before replying.')
    seen=Counter(r['group'] for r in hits)
    if p['order']=='priority' and not p.get('group'):
        hits=unique_groups(hits)
    index=offset
    while index<len(hits) and len(rows)<size:
        r=hits[index];index+=1
        try:x=chat.local(c,acc['id'],r['id'])
        except m.HTTPException:continue
        x.update(category=r['category'],priority=r['level'],review=r)
        rows.append(x)
        details=r['why']
        if r.get('highlight'):details+=' · '+r['highlight']
        if r['stage']:details=r['stage']+' · '+details
        if p['order']=='stipend' and r['pay']:details+=' · ₹'+format(r['pay'],',')
        if seen[r['group']]>1 and not p.get('group'):details+=f" · {seen[r['group']]} with same sender and subject. Say show duplicates #{len(rows)}" 
        lines.append(f"[{len(rows)}] {x['subject']} · {chat.stamp(x['ts'],z)}\n{r['level']} · {details}")
    if not rows:lines.append('No matches in the material reviewed.' if stats['reviewed'] else 'No accessible material reviewed.')
    return dict(answer='\n'.join(lines),refs=[chat.describe(x,z) for x in rows],next=str(index) if index<len(hits) else '',offset=offset)

def report_page(c,acc,q,last,chat):
    m.check(last.get('next'),'No further results in this report.')
    data=display(c,acc,last['plan'],last['progress'],chat,int(last['next']))
    obj=dict(q=q,plan=last['plan'],progress=last['progress'],query=last['query'],money=last.get('money'),**data)
    m.event(c,acc['u'],obj,acc['id'],'chat')
    return obj

def check_reply(c,acc,x,ac):
    tid=x.get('thread')
    if not tid:return None
    if not ac:return any(y.get('thread')==tid and y['ts']>x['ts'] and 'SENT' in y['labels'] for y in m.workspace.iterate(c,acc['id']))
    from urllib.parse import quote
    rows=m.gmail(ac,'threads/'+quote(tid,safe=''),params=dict(format='metadata',fields='messages(id,labelIds,internalDate)')).get('messages',[])
    if not rows or any('internalDate' not in y for y in rows):return None
    return any('SENT' in y.get('labelIds',[]) and int(y['internalDate'])//1000>x['ts'] for y in rows)

def step(c,acc,row,obj,chat,cancel=False):
    p=obj['plan'];s=obj['progress']
    if s.get('done'):return s
    if cancel:
        s.update(cancelled=True,done=True)
        obj.update(answer='Review cancelled.',next='',refs=[])
        c.execute('delete from events where a=? and u=? and kind=?',(acc['id'],acc['u'],batchkey(p)))
        c.execute('delete from events where a=? and u=? and kind=?',(acc['id'],acc['u'],batchkey(p)+':ids'))
        chat.update(c,row,obj)
        return s
    m.studio.guard(c,acc['u'],'stats')
    chat.active(c,acc)
    ac=None if m.read(acc['auth']).get('demo') else m.access(acc)
    z=chat.zone(c,acc['u'])
    profile=options(c,acc).get('profile',{})
    audit=p['kind']=='audit'
    if audit and s.get('phase','Listing')=='Listing':
        inventory(c,acc,ac,p,s,chat)
        if ac or s['phase']=='Listing':
            chat.update(c,row,obj)
            return s
    size=4 if p['detail'] or p.get('money') else 10
    if p['limit']:size=min(size,p['limit']-s['n'])
    cursor=s.get('cursor','')
    if audit:
        ids,nxt=take_ids(c,acc,p,s,size)
    elif ac:
        args=dict(q=p['query'],maxResults=size,includeSpamTrash='true',fields='messages/id,nextPageToken')
        if cursor:args['pageToken']=cursor
        page=m.gmail(ac,'messages',params=args)
        ids=[i['id'] for i in page.get('messages',[])]
        nxt=page.get('nextPageToken','')
    else:
        rows,nxt=chat.page(c,acc,None,p['query'],cursor,size)
        ids=[i['id'] for i in rows]
    m.check(audit or not nxt or nxt!=cursor,'Gmail repeated a page. Pause this scan and try again.')
    batch=[]
    tree=expression(p['needle']) if audit and p.get('needle') else None
    loaded=load_batch(ac,ids) if audit and ac else {}
    for mid in ids:
        chat.active(c,acc)
        s['n']+=1
        try:
            source=None
            if ac and (audit or ((p['detail'] or p.get('money')) and not m.one(c,'select 1 from mail where a=? and id=?',acc['id'],mid))):
                source=loaded.get(mid) if audit else m.gmail(ac,'messages/'+mid,params={'format':'full'})
                if isinstance(source,m.HTTPException):raise source
                m.index_message(c,acc,ac,mid,False,item=source,review=True)
                x=chat.local(c,acc['id'],mid)
            else:x=chat.fetch(c,acc,ac,mid)
            s['period']=datetime.fromtimestamp(x['ts'],z).strftime('%b %Y')
            body=''
            if p['detail'] or p.get('money'):
                message=m.read_message(acc,x,mid,ac,source=source)
                body=message['body']
                if not body.strip() or body.strip()=='No readable text.':
                    s['unreadable']=s.get('unreadable',0)+1
                    body=''
                elif message.get('notice'):
                    s['partial']=s.get('partial',0)+1
                else:s['bodies']+=1
            if tree and not satisfies(tree,x,body,z):
                s['reviewed']+=1
                continue
            r=tri.assess(x,body,z,p['started'],profile)
            if body and p['kind'] in ('weekly','daily','monthly','opportunities','applications','finance','security','priority'):
                clean=chat.excerpt(body,1800)
                candidates=[v.strip() for v in re.split(r'[\n]|(?<=[.!?])\s+',clean) if len(v.strip())>15 and not re.search(r'https?://|sensitive line|number hidden|unsubscribe|^\s*(?:hi|dear)\b',v,re.I)]
                if candidates:
                    line=max(candidates,key=lambda v:bool(re.search(r'apply|due|confirm|reply|submit|deadline|interview|payment|login|stipend',v,re.I)))
                    r['highlight']=line[:140]+('…' if len(line)>140 else '')
            if p['kind']=='replies':
                if not r['request']:s['reviewed']+=1;continue
                sent=check_reply(c,acc,x,ac)
                if sent is None:s['failed']+=1;continue
                if sent:s['reviewed']+=1;continue
                r['why']='Request found · no later sent message seen'
            elif r['request'] and p['kind'] in ('priority','weekly','daily','monthly') and p['detail']:
                sent=check_reply(c,acc,x,ac)
                if sent:
                    r['score']-=28
                    r['level']=tri.level(r['score'])
                    r['why']=r['why'].replace('Reply requested','Later sent message seen')
            s['reviewed']+=1
            if p['money'] and not chat.money_matches(x['subject']+'\n'+body,p['money']):continue
            if p['due']:
                today=datetime.fromtimestamp(p['started'],z).date().isoformat()
                if not r['due'] or (r['due']<today)!=(p['due']=='expired'):continue
            r.update(id=mid,ts=x['ts'],group=hashlib.sha256((x.get('sender','')+'\n'+chat.normalize(x['subject'])).encode()).hexdigest()[:16])
            batch.append(r)
        except m.HTTPException as exc:
            if '(404)' not in str(exc.detail):raise
            s['failed']+=1
    chat.active(c,acc)
    if batch:m.event(c,acc['u'],batch,acc['id'],batchkey(p))
    s['found']+=len(batch)
    s.update(cursor=nxt,limited=bool(nxt and p['limit'] and s['n']>=p['limit']))
    s['done']=not nxt or s['limited']
    if audit and batch:
        s['preview']=chat.local(c,acc['id'],batch[-1]['id'])['subject'][:100]
    if p['kind']=='priority' and batch:
        top=max(batch,key=lambda r:(r['score'],r['ts']))
        if s.get('bestScore',-1000)<top['score']:
            s.update(bestScore=top['score'],preview=chat.local(c,acc['id'],top['id'])['subject'][:140])
    if s['done']:
        if audit:
            audit_finish(c,acc,ac,p,s)
            c.execute('delete from events where a=? and u=? and kind=?',(acc['id'],acc['u'],batchkey(p)+':ids'))
        obj.update(display(c,acc,p,s,chat))
    chat.update(c,row,obj)
    return s

