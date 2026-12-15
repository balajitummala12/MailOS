"""Render MIME parts as inert text and a small set of formatting tags."""
from html import escape,unescape
from urllib.parse import unquote
from email.header import decode_header,make_header
from html.parser import HTMLParser
from email.message import Message
from urllib.parse import urlsplit
import re,base64,io
BLOCK={'address','section','article','header','footer','center','caption','dl','dt','dd','p','div','ul','ol','li','blockquote','pre','h1','h2','h3','h4','h5','h6','table','tr','hr','br'}
TAGS=BLOCK|{'small','mark','del','tfoot','abbr','strong','em','b','i','u','s','code','span','td','th','tbody','thead','a','sub','sup'}
SKIP={'script','style','head','title','svg','iframe','object','template','noscript','form','canvas','audio','video'}
def link(value):
    try:
        parts=urlsplit(value)
        return parts.scheme in ('https','http') and bool(parts.hostname) and not any(ord(x)<33 for x in value)
    except ValueError:return False
def header_text(value):
    try:return str(make_header(decode_header(value))) if '=?' in value else value
    except (LookupError,UnicodeError,ValueError):return value

def presentation(tag,attrs):
    # Rebuild a tiny set of attributes from typed values, never copy CSS.
    raw=attrs.get('style') or ''
    styles={k.strip().lower():v.strip().lower() for k,_,v in
            (item.partition(':') for item in raw.split(';'))}
    align=styles.get('text-align',attrs.get('align') or '')
    safe=[]
    if align in ('center','left','right','justify'):safe.append('text-align:'+align)
    if styles.get('font-weight') in ('bold','600','700','800','900'):safe.append('font-weight:bold')
    if styles.get('font-style')=='italic':safe.append('font-style:italic')
    if styles.get('white-space') in ('pre-line','pre-wrap'):safe.append('white-space:pre-wrap')
    if attrs.get('dir') in ('rtl','ltr'):safe.append('direction:'+attrs['dir'])
    extra=' style="'+';'.join(safe)+'"' if safe else ''
    if tag=='a' and (attrs.get('role')=='button' or any(x in styles for x in ('background','background-color','border-radius','padding'))):
        extra+=' class="mailCTA"'
    if tag=='table' and attrs.get('role')=='presentation':extra+=' class="layoutTable"'
    return extra

class View(HTMLParser):
    def __init__(self,images):
        self.images=images
        super().__init__()
        self.stack=[];self.ignore=[];self.rich=[];self.plain=[]
    def handle_starttag(self,tag,attrs):
        if tag=='body' and self.ignore==['head']:self.ignore.clear()
        if tag in SKIP:self.ignore.append(tag);return
        if self.ignore:return
        attrs=dict(attrs)
        if tag=='img':
            src=attrs.get('src') or ''
            key=unquote(src[4:]).strip('<> ')
            if src.lower().startswith('cid:') and key in self.images:
                image=self.images[key]()
                if image:
                    self.rich.append('<img alt="Embedded image" src="data:image/png;base64,'+image+'">')
                    self.plain.append('[Embedded image]')
                    return
            alt=attrs.get('alt')
            if alt:self.handle_data(' ['+alt+'] ')
            return
        if tag not in TAGS:return
        extra=presentation(tag,attrs)
        if len(self.stack)>100:raise ValueError('Layout depth')
        if tag in BLOCK:self.plain.append('\n')
        if tag=='li':self.plain.append('• ')
        if tag in ('th','td'):self.plain.append('  ')
        url=attrs.get('href') or ''
        if tag in ('td','th'):
            spans=''.join(' '+k+'="'+attrs[k]+'"' for k in ('colspan','rowspan') if re.fullmatch('[1-9][0-9]?',attrs.get(k) or ''))
            self.rich.append('<'+tag+spans+extra+'>')
        elif tag=='a' and link(url):
            self.rich.append('<a'+extra+' target="_blank" rel="noopener noreferrer" href="'+escape(url,quote=True)+'">')
        else:self.rich.append('<'+tag+extra+'>')
        if tag not in ('hr','br'):self.stack.append(tag)
    def handle_endtag(self,tag):
        if self.ignore:
            if self.ignore[-1]==tag:self.ignore.pop()
            return
        if tag not in TAGS or tag not in self.stack:return
        while self.stack:
            item=self.stack.pop()
            self.rich.append('</'+item+'>')
            if item==tag:break
        if tag in BLOCK:self.plain.append('\n')
    def handle_data(self,value):
        if not self.ignore:
            self.plain.append(value);self.rich.append(escape(value))
def markup(raw,images):
    view=View(images);view.feed(raw);view.close()
    view.ignore.clear()
    while view.stack:view.handle_endtag(view.stack[-1])
    text=''.join(view.plain).replace('\xa0',' ')
    return re.sub(r'\n[ \t]*\n(?:[ \t]*\n)*','\n\n',text).strip(),''.join(view.rich)
def charset(blob,header):
    h=Message();h['Content-Type']=header
    meta=re.search(br'<meta[^>]*charset\s*=\s*["\x27 ]*([a-zA-Z0-9._-]+)',blob[:4096],re.I)
    if blob.startswith((b'\xff\xfe',b'\xfe\xff')):return blob.decode('utf-16','replace')
    for encoding in ['utf-8-sig' if blob.startswith(b'\xef\xbb\xbf') else h.get_content_charset(),meta[1].decode() if meta else None, 'utf-8','windows-1252']:
        if not encoding:continue
        try:return blob.decode(encoding)
        except (LookupError,UnicodeError,ValueError):pass
    return blob.decode('utf-8',errors='replace')
def render(payload,load,*,search=False):
    problems=[];left=[4_000_000]
    images={};cache={};budget=[2500000];output=[3500000]
    def inline(p,key):
        if key in cache:
            output[0]-=len(cache[key])
            return cache[key] if output[0]>=0 else ''
        cache[key]=''
        try:
            from PIL import Image
            body=p.get('body',{})
            if body.get('size',0)>budget[0] or budget[0]<=0:return ''
            src=body.get('data') or load(body['attachmentId'])
            raw=base64.urlsafe_b64decode(src+'===')
            budget[0]-=len(raw)
            image=Image.open(io.BytesIO(raw))
            if image.width*image.height>8000000 or min(image.size)<3:return ''
            image.thumbnail((1050,1300))
            b=io.BytesIO();image.convert('RGBA').save(b,'PNG')
            result=base64.b64encode(b.getvalue()).decode()
            if len(result)>2500000:return ''
            output[0]-=len(result)
            if output[0]<0:return ''
            cache[key]=result
            return result
        except Exception:return ''
    def collect(p):
        if p.get('mimeType','').startswith('image/') and len(images)<10:
            for h in p.get('headers',[]):
                if h['name'].lower()=='content-id':
                    cid=h['value'].strip('<> ')
                    images[cid]=lambda:inline(p,cid)
        for part in p.get('parts',[]):collect(part)
    if not search:collect(payload)
    def visit(p):
        headers={x['name'].lower():x['value'] for x in p.get('headers',[])}
        kind=p.get('mimeType','').lower().split(';')[0]
        if (p.get('filename') and not headers.get('content-disposition','').lower().startswith('inline')) or headers.get('content-disposition','').lower().startswith('attachment'):return '',''
        if p.get('parts'):
            group=[visit(x) for x in p['parts'] if x.get('mimeType')!='message/rfc822']
            group=[x for x in group if x[0].strip()]
            if not group:return '',''
            if search:return '\n\n'.join(dict.fromkeys(t for t,_ in group)),''
            if kind=='multipart/alternative':
                best=next((x for x in reversed(group) if x[1]),group[-1])
                plain=next((x[0] for x in group if not x[1]),best[0])
                if len(plain)<60 and len(best[0])>len(plain)*2:plain=best[0]
                return plain,best[1]
            return '\n\n'.join(x[0] for x in group),('<hr>'.join(r or '<pre>'+escape(t)+'</pre>' for t,r in group) if any(r for t,r in group) else '')
        if kind not in ('text/plain','text/html',''):return '',''
        b=p.get('body',{})
        if b.get('size',0)>left[0]:problems.append('Large message part omitted.');return '',''
        try:
            data=b.get('data') or (load(b['attachmentId']) if b.get('attachmentId') else '')
            raw=base64.urlsafe_b64decode(data+'===')
            left[0]-=len(raw)
            if left[0]<0:problems.append('Message exceeds reader limit.');return '',''
            text=charset(raw,headers.get('content-type','')).replace('\x00','').strip()
            probe=unescape(text) if text.lower().startswith(('&lt;html','&lt;!doctype','&lt;body','&lt;div','&lt;p&gt;')) else text
            if kind=='text/html' or re.match(r'(?is)^\s*(?:<!doctype html|<html\b|<body\b|<(?:div|p|table)\b.*</(?:div|p|table)>)',probe):
                result=markup(probe,images)
                return (result[0],'') if search else result
            return text,''
        except Exception:
            problems.append('A message section could not be loaded.')
            return '',''
    plain,rich=visit(payload)
    if not plain:
        problems.append('No readable message body. Check attachments or open the original in Gmail.')
    return dict(body=plain or 'No readable text.',formatted=rich,notice=' '.join(dict.fromkeys(problems)))
