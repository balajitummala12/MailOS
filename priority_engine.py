"""Local, explainable triage. Never calls an AI service or changes a mailbox."""
import re
from datetime import datetime, timedelta

def deadline(text,ts,zone):
    base=datetime.fromtimestamp(ts,zone).date()
    for a in re.finditer(r'\b(?:apply by|deadline|due(?: date)?|submit by|respond by|before|register by|last date|expires?)\b[^\n]{0,48}?\b(today|tomorrow|\d{4}-\d\d-\d\d|\d{1,2} [a-z]{3,9}(?: \d{4})?|\d{1,2}/\d{1,2}/\d{4})\b',text,re.I):
        v=a[1].lower()
        if v in ('today','tomorrow'):return base+timedelta(days=int(v=='tomorrow'))
        for fmt in ('%Y-%m-%d','%d/%m/%Y','%d %B %Y','%d %b %Y','%d %b','%d %B'):
            try:
                d=datetime.strptime(v,fmt).date()
                if '%Y' not in fmt:
                    d=d.replace(year=base.year)
                    if (base-d).days>180:d=d.replace(year=d.year+1)
                return d
            except ValueError:pass

def stipend(text):
    vals=[]
    for line in text.splitlines():
        if not re.search(r'stipend|per month|/month|/mo\b|monthly pay',line,re.I):continue
        if re.search(r'prize|cashback|unpaid|no stipend',line,re.I):continue
        for val,k in re.findall(r'(?:₹|INR|Rs\.?)\s*(\d[\d,]{0,10}(?:\.\d{1,2})?)\s*(k?)',line,re.I):
            vals.append(int(float(val.replace(',',''))*(1000 if k else 1)))
    return max(vals,default=0)

def level(score):
    return 'Critical' if score>=95 else 'High' if score>=60 else 'Medium' if score>=30 else 'Low' if score>=8 else 'Minimal'

def assess(x,body,zone,now,profile=None):
    labels=x.get('labels',[])
    title=x.get('subject','')
    text=title+'\n'+body+'\n'+' '.join(f.get('name','') for f in x.get('files',[]))
    has=lambda rx:bool(re.search(rx,text,re.I))
    age=max(0,(now-x['ts'])//86400)
    score=max(0,22-age)+8*('IMPORTANT' in labels)+6*('UNREAD' in labels)+10*('STARRED' in labels)
    category=x.get('category') or 'Other'
    stage=''
    why=[]
    for cat,rx in [
        ('Security',r'new device|login detected|sign.in attempt|unauthori[sz]ed|suspicious activity|security alert|\botp\b'),
        ('Career',r'\bintern(?:ships?|s)?\b|job alert|placement|interview|shortlist|stipend|recruitment|offer letter'),
        ('Academic',r'\bexam|assignment|techfest|college|university|semester|project review|admit card'),
        ('Finance',r'bank statement|payment|account statement|transaction|refund|receipt|invoice'),
        ('Shopping',r'your order|shipped|tracking number|delivery'),
        ('Opportunities',r'hackathon|scholarship|competition'),
        ('Promotions',r'discount|cashback|voucher|% off|limited time')]:
        if has(rx):category=cat;break
    if category=='Career':
        for name,rx in [('Rejected','not selected|regret to|unsuccessful|rejected'),('Interview','interview|shortlist'),('Selected','offer letter|you have been selected'),('Applied','application received|thank you for applying'),('Listing','intern|job|stipend')]:
            if has(rx):stage=name;break
    due=deadline(text,x['ts'],zone)
    days=(due-datetime.fromtimestamp(now,zone).date()).days if due else None
    request=has(r'please (?:confirm|reply|respond)|reply (?:by|required)|respond by|awaiting your (?:reply|response)|can you (?:attend|confirm)')
    if category=='Security' and not has(r'\botp\b|one.time password'):
        score+=75 if age<=7 else 15
        why.append('Check account activity')
    if has(r'mandatory|action required|admit card|payment due|payment failed|exam schedule|shortlisted|invited to interview'):
        score+=46 if age<=30 else 10
        why.append('Potential action required')
    if request:
        score+=28 if age<=14 else 5
        why.append('Reply requested')
    if days is not None:
        score+=55 if 0<=days<=2 else 25 if 3<=days<=7 else -40 if days<0 else 5
        why.append(('Past date ' if days<0 else 'Possible deadline ')+due.isoformat())
    if 'CATEGORY_PROMOTIONS' in labels or category=='Promotions' or has(r'win ₹|last chance|webinar|sponsored'):
        score-=28
    if has(r'\botp\b|one.time password') and age>=1:score-=75;why=['Older one-time code']
    if 'SENT' in labels:score-=35
    if 'SPAM' in labels or 'TRASH' in labels:score-=45
    pay=stipend(text)
    if profile:
        for key in ('skills','interests','locations','university','course','year','mode','contacts'):
            tokens=[s.strip().casefold() for s in profile.get(key,'').split(',') if len(s.strip())>=2]
            if any(v in (text+' '+x.get('sender','')).casefold() for v in tokens):
                score+=22 if key=='contacts' else 7
                why.append('Matches '+key)
        minimum=int(profile.get('minimum') or 0)
        if minimum and pay:
            score+=10 if pay>=minimum else -20
            why.append('Stipend range may qualify' if pay>=minimum else 'Below preferred stipend')
    if not why:why=['Gmail important' if 'IMPORTANT' in labels else category+' · '+('unread' if 'UNREAD' in labels else 'read')]
    return dict(score=score,level=level(score),why=' · '.join(why[:3]),category=category,stage=stage,
                due=due.isoformat() if due else '',request=request,pay=pay)

