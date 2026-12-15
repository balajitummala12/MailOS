const $=s=>document.querySelector(s), esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),date=t=>new Date(t*1000).toLocaleString(undefined,{timeZone:S?.home?.zone||'Asia/Kolkata'}),now=()=>Date.now()/1000
let S,A='',page='Home',rows=[],offset=0,query='',label='',timer,selected,epoch=0
const account=()=>S.accounts.find(x=>x.id===A), bot=()=>S.admin?'Devourer':'Assistant'
function toast(t){$('#toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('#toast').textContent='',5500)}
let pending=0
async function api(op,d={}){
 const busy=$('#working')
 if(busy){
  pending++
  busy.textContent=({open:'Opening email',chat:'Checking mailbox',gmailPage:'Searching Gmail',slot:'Verifying connection',test:'Testing key',sampleAI:'Asking provider',summary:'Summarizing',xFiles:'Reading file'})[op]||'Loading'
  busy.hidden=false
 }
 try{return await requestData(op,d)}
 finally{if(busy&&!--pending)busy.hidden=true}
}
async function requestData(op,d={}){
 const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-MailOS':'1'},body:JSON.stringify({op,a:A,...d})})
 if(!r.ok){let e=await r.json().catch(()=>({}));throw Error(e.detail||'Request failed. Try again.')}
 return r.headers.get('content-type')?.includes('json')?r.json():r.blob()
}
const symbols={
 Home:'M3 10 12 3l9 7v10H15v-7H9v7H3z',
 Inbox:'M3 14 6 4h12l3 10v6H3z M3 14h5l2 3h4l2-3h5',
 Devourer:'M3 5l6 3 3-5 3 5 6-3-2 11-7 5-7-5z M7 11l3 2m7-2-3 2m-4 4h4',
 Assistant:'M12 3l2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4z M4 3v4M2 5h4',
 Compose:'M13 5H4v15h15v-9 M9 15l1-4L18 3l3 3-8 8z M16 5l3 3',
 Drafts:'M5 3h10l4 4v14H5z M14 3v6h5M8 12h8m-8 4h5',
 Tasks:'M8 5H4v16h16V5h-4 M8 3h8v5H8z M8 14l3 3 5-6',
 Explorer:'M19 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0 M17 16l5 5 M8 10h6m-3-3v6',
 Attachments:'M8 12l7-7a4 4 0 0 1 6 6L12 20a6 6 0 0 1-9-9l8-8m5 6-7 7a2 2 0 0 1-3-3l7-7',
 Cleanup:'M3 20l5-9 6 4-2 6z M11 12l6-9 3 2-6 9 M6 20l2-4 M4 4v5M2 6.5h4',
 Analytics:'M3 3v18h18 M7 16v-4m5 4V5m5 11V9',
 Insights:'M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9z M10 21h4M12 17v-6l-2-2m2 2 2-2',
 Rules:'M3 6h9m5 0h4M3 12h3m5 0h10M3 18h11m5 0h2 M12 4h5v4h-5z M6 10h5v4H6z M14 16h5v4h-5z',
 Workflows:'M3 3h6v6H3z M15 15h6v6h-6z M6 9v6a3 3 0 0 0 3 3h6 M9 6h6a3 3 0 0 1 3 3v2 M15 9l3 3 3-3',
 Schedule:'M3 5h18v16H3z M7 3v4m10-4v4M3 10h18 M12 13v3l3 1',
 Reports:'M4 3h16v18H4z M8 17v-4m4 4V9m4 8v-6M8 6h8',
 Accounts:'M3 5h18v14H3z M3 6l9 7 9-7M16 18h6m-3-3v6',
 Usage:'M4 18a10 10 0 1 1 16 0z M12 15l5-6M6 12H5m7-6V5m6 9h1',
 Devices:'M12 17H2V4h16v3M6 21h6m-3-4v4 M15 9h7v12h-7z M18 18h1',
 Settings:'M9 3h6l1 3 3 1 2 4-2 2 1 4-4 3-3-1-3 2-5-3v-3l-3-3 2-5 4-1z M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
 Help:'M12 6C9 3 5 3 2 4v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-3-1-7-1-10 2v15 M6 9l3 1m6 0 3-1',
 Admin:'M12 2l9 4v5q-1 7-9 11-8-4-9-11V6z M8 11l3 3 5-5',
 Operations:'M2 13h5l3-9 5 16 3-9h4',
 Controls:'M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M17 14v6m-3-3h6',
 plus:'M12 4v16M4 12h16',logout:'M11 4H4v16h7M9 12h12m-5-5 5 5-5 5',copy:'M8 8h13v13H8z M15 5V3H3v12h2',start:'M5 3l15 9-15 9z',stop:'M5 5h14v14H5z',remove:'M5 5l14 14M19 5 5 19',ok:'M3 12l6 6L21 6',star:'M12 2l3 7 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1z',save:'M4 3h13l4 4v14H4z M8 3v6h8V3M8 21v-7h9v7',download:'M12 2v14m-5-5 5 5 5-5M4 17v4h16v-4',swap:'M3 8h17l-4-4M21 16H4l4 4'
}
function icon(key){
 let path=symbols[key]
 return typeof path==='string'?'<svg aria-hidden="true" class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+path+'"/></svg>':''
}
const emblem='<svg class="emblem" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="15" fill="var(--accent)"/><path d="M7 13L24 23 41 13 35 34H29L32 24 24 29 16 24 19 34H13Z" fill="var(--ink)"/><path d="M18 12H30L24 17Z" fill="var(--ink)"/></svg>'
function buttonIcon(t,k,x){
 if(k==='page')return icon(x)
 const key={previewFile:'Explorer',promote:'star',formatMail:'Reports',expandReader:'plus',connect:'Accounts',demo:'plus',logout:'logout',revoke:'logout',copyUri:'copy',xCopy:'copy',start:'start',stop:'stop',disconnect:'remove',enable:'Drafts',download:'download',backup:'download',export:'download',switch:'swap',clear:'Cleanup',xZip:'download',xSave:'save',xQuickStar:'star',xQuickDraft:'Drafts',summary:'Assistant',suggest:'Compose',xEdit:'Compose',taskDelete:'ok',test:'Operations',xPin:'star',xThread:'Workflows',xPreview:'Explorer',xDocument:'Reports',xExtract:'Tasks',xBodyDates:'Schedule',xSim:'start',xRuleDelete:'remove',xRevoke:'remove',live:'Explorer',xAll:'ok',xReset:'swap',bridge:'Workflows',pause:'Controls',expand:'plus',delete:'remove'}[k]
 return icon(key||({Star:'star',Archive:'Inbox',Trash:'Cleanup',Read:'ok',Restore:'swap'}[t]))
}

const B=(t,act,x='',cl='')=>`<button type=button class="${cl}" data-act="${act}" data-x="${esc(x)}">${buttonIcon(t,act,x)}${esc(t)}</button>`
const I=(name,ph,type='text')=>`<input required aria-label="${ph}" name="${name}" placeholder="${ph}" type="${type}">`
function submitIcon(id){
 return icon(({googleSetup:'Accounts',search:'Explorer',chat:'Assistant',slot:'Operations',compose:'Drafts',draft:'Drafts',login:'Admin',setup:'Admin',task:'plus',xRule:'Workflows',plan:'Schedule',xReport:'Reports',xWrite:'Assistant',xFilter:'Explorer',system:'Devourer',member:'Accounts'})[id]||'save')
}
const form=(id,html,t,cl='stack')=>`<form data-id="${id}" class="${cl}">${html}<button class=primary>${submitIcon(id)}${t}</button></form>`
const logo='<div class=brand><i class=logoHalo aria-hidden=true>'+emblem+'</i>Mail<span>OS</span></div>'
const card=(title,body)=>`<section class=card><h2>${esc(title)}</h2>${body}</section>`
const empty='<p class=dim>Nothing here yet.</p>'
const opts=(arr,v)=>arr.map(x=>`<option ${v===x?'selected':''}>${esc(x)}</option>`).join('')
const pick=()=>S.accounts.map(x=>B(x.email,'start',x.id)).join(' ')||B('Add a mailbox','page','Accounts')
const saveFile=(blob,name)=>{let l=document.createElement('a');l.href=URL.createObjectURL(blob);l.download=name;l.click();setTimeout(()=>URL.revokeObjectURL(l.href),5000)}
window.onunhandledrejection=e=>toast(e.reason.message)
let taskRange='All',filter={},kind='',startAt=0,matches=[],filesShown=[],saved={},focusMail
const pagesPlus=['Explorer','Attachments','Reports','Insights','Workflows','Devices','Operations']
const field=(key,title,type='text')=>`<label>${esc(title)}<input name="${key}" type="${type}" value="${esc(filter[key])}"></label>`
function choice(name,values,v){return '<select name="'+name+'">'+opts(values,v)+'</select>'}
function bars(items){
 let max=Math.max(...items.map(pair=>pair[1]),1)
 return items.map(([k,n])=>'<div class=between><small>'+esc(k)+'</small><b>'+esc(n)+'</b></div><progress max="'+max+'" value="'+n+'"></progress>').join('')||empty
}
const tick=(name,value,on=false)=>`<input type=checkbox style="width:19px;height:19px" name="${name}" value="${esc(value)}" ${on?'checked':''}>`
const picked=name=>Array.from(document.querySelectorAll('input[name='+name+']:checked')).map(el=>el.value)
let calendarOffset=0
const numberBox=(key,title,value,min=0)=>`<label>${esc(title)}<input name="${key}" required type=number min="${min}" value="${esc(value)}"></label>`
function calendar(){
 let today=new Date(),dt=new Date(today.getFullYear(),today.getMonth()+calendarOffset,1)
 let y=dt.getFullYear(),month=dt.getMonth(),days=new Date(y,month+1,0).getDate()
 let cells=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].map(t=>'<small>'+t+'</small>').join('')+'<span></span>'.repeat(dt.getDay())
 for(let i=1;i<=days;i++){
 let id=[y,String(month+1).padStart(2,'0'),String(i).padStart(2,'0')].join('-'),items=S.tasks.filter(x=>x.due===id)
 cells+='<button type=button data-act="xDay" data-x="'+id+'" class="'+(items.length?'active':'')+'">'+i+(items.length?' •':'')+'</button>'
 }
 return card(dt.toLocaleString('en',{month:'long',year:'numeric'}),B('‹ Previous','xMonth','-1')+B('Next ›','xMonth','1')+'<div class=calendar>'+cells+'</div><div id=day></div><div id=edit></div>')
}
async function studioView(p){
 if(p==='Controls'){
 let r=await api('control')
 const checks=arr=>'<div class=checks>'+r.features.map(x=>'<label>'+tick(x,'yes',arr.includes(x))+' '+esc(x)+'</label>').join('')+'</div>'
 return card('Disable features across MailOS',form('global3',checks(r.off),'Update global controls'))+
 card('Individual policies','<p class=dim>Checked features are disabled. Global restrictions take precedence. Token threshold 0 means no token cap. Request counts reset monthly in UTC.</p>'+Object.entries(r.users).map(([name,pol])=>'<details><summary>'+esc(name)+' · '+(pol.used/1e6).toFixed(2)+' MB indexed</summary>'+form('limits3','<input type=hidden name=name value="'+esc(name)+'">'+checks(pol.disabled)+'<div class=grid>'+numberBox('mb','Indexed metadata MB',pol.mb,1)+numberBox('month','AI requests / month',pol.month)+numberBox('tokens','Reported token threshold',pol.tokens)+'</div>','Save limits')+'</details>').join(''))+
 card('Device protection',form('power3',numberBox('battery','Minimum battery % · 10–90',r.power.battery,10)+numberBox('temperature','Pause above °C · 30–44',r.power.temperature,30),'Save thresholds')+'<small>Only active when the operating system reports these readings.</small>')+
 card('Scheduled maintenance · '+(S.home?.zone||'Asia/Kolkata'),form('window',I('date','Start','datetime-local')+numberBox('minutes','Duration in minutes',30,1),'Pause scans later')+r.windows.map(x=>'<p>'+date(x[0])+' – '+date(x[1])+' '+B('Cancel','xWindow',x[0])+'</p>').join(''))+
 card('Scheduled work',r.queue.map(x=>'<p>'+esc(x.u)+' · '+esc(x.status)+' · '+date(x.due)+' · '+x.tries+' retries</p>').join('')||empty)+card('Job history',r.jobs.map(x=>'<p>'+date(x.t)+' · '+esc(x.u)+' · '+esc(x.state)+' · '+x.n+' changes</p>').join('')||empty)
 }
 if(p==='Usage'){
 const r=await api('meter')
 return card('Storage and AI limits','<p>Indexed mail · '+(r.storage/1e6).toFixed(3)+' / '+r.policy.mb+' MB</p><progress value="'+r.storage+'" max="'+r.policy.mb*1e6+'"></progress><p>Monthly AI requests allowed · '+r.policy.month+'</p>')+
 card('AI activity · last 30 days',r.usage.map(x=>'<h3>'+esc(x.provider)+'</h3><p>'+x.requests+' successful calls · '+(x.inputs??'Unknown')+' input tokens · '+(x.outputs??'Unknown')+' output tokens</p><p>'+(x.priced===x.requests?'Estimated USD '+Number(x.usd).toFixed(6):'Cost unavailable for some requests')+'</p>').join('')||empty)+'<small>Counts depend on provider reports. Missing usage is not equivalent to zero cost.</small>'
 }
 if(!A)return B('Add mailbox','page','Accounts')
 let r=await api('agenda'),rules=r.rules.filter(y=>y.enabled)
 return card('Schedule a workflow · '+(S.home?.zone||'Asia/Kolkata'),'<p>Due work waits for your next active mailbox scan. Each run handles up to 25 previously unprocessed matches.</p>'+(rules.length?form('plan','<select name=rule>'+rules.map(y=>'<option value="'+esc(y.id)+'">'+esc(y.name)+'</option>').join('')+'</select>'+I('date','Run from','datetime-local')+choice('repeat',['Once','Daily','Weekly']),'Schedule'):B('Create a workflow','page','Workflows')))+card('Upcoming and completed',r.jobs.map(x=>'<p>'+esc(r.rules.find(y=>y.id===x.r)?.name||'Removed rule')+' · '+date(x.due)+' · '+esc(x.repeat)+' · '+esc(x.status)+' '+B('Remove','xUnplan',x.id)+(['failed','disabled'].includes(x.status)?B('Retry','xRequeue',x.id):'')+'</p>').join('')||empty)+card('Run history',r.history.map(x=>'<p>'+date(x.t)+' · '+esc(x.state)+' · '+x.n+' changes</p>').join('')||empty)
}
async function efficiencyView(){
 const r=await api('efficiency')
 return card('Estimated time saved · 7 days','<div class=big>'+Math.round(r.seconds/60)+' min</div><small>Assumes 90 seconds per draft and 10 seconds per rule match. These fixed assumptions give an estimate.</small>')+
 card('Low-engagement subscriptions',r.stale.map(x=>'<p>'+esc(x.sender)+' · '+x.unread+' of '+x.total+' unread</p>'+mailrow(x.example)).join('')||empty)+card('Promotions older than 30 days',r.review.map(mailrow).join('')||empty)+card('Possible duplicates · sender, subject and size',r.duplicates.map(mailrow).join('')||empty)
}

async function plus(p){
 if(p==='Devices'){
 let x=await api('xSessions')
 return card('Signed-in sessions',x.sessions.map(v=>'<p>'+date(v.seen)+' · expires '+date(v.expires)+' '+(v.id===x.current?'This session':B('Revoke','xRevoke',v.id))+'</p>').join(''))+card('Remembered browsers',x.trusted.map(v=>'<p>'+esc(v.agent)+' '+B('Forget','xRevoke',v.device)+'</p>').join('')||empty)+B('Sign out everywhere','revoke')
 }
 if(p==='Operations'){
 const audit=await api('xAudit'),x=await api('xOps'),v=x.samples[0]||{}
 return card('Host controls',form('xMode',choice('mode',['Eco','Balanced','Performance'],x.mode)+I('minutes','Pause scans for minutes · 0 to resume','number'),'Apply','row')+'<small>Maintenance ends '+(x.maintenance>now()?date(x.maintenance):'—')+'</small>')+
 '<div class=grid>'+Object.entries(v).filter(([k])=>k!=='t').map(([k,n])=>card(k,'<strong class=big>'+esc(n)+'</strong>')).join('')+'</div>'+
 card('Recent memory usage',bars(x.samples.filter(y=>y.ram!=null).slice(0,10).map(y=>[date(y.t),y.ram])))+
 card('User limits',Object.entries(x.policy).map(([u,l])=>form('xPolicy','<input type=hidden name=name value="'+esc(u)+'"><b>'+esc(u)+'</b><label>AI '+tick('ai','yes',l.ai)+'</label><label>Daily requests<input type=number name=quota value="'+l.quota+'"></label><label>Mailbox limit<input type=number name=boxes value="'+l.boxes+'"></label>','Save','row')).join(''))+
 card('Today · AI requests',bars(x.counts.map(y=>[y.u+' · '+y.chars+' input characters',y.n])))+
 card('Scan queue',x.jobs.map(y=>'<p>'+esc(y.u)+' · '+esc(y.info)+' '+(y.until>now()?B('Retry','xRetry',y.id)+B('Cancel','xCancel',y.id):'Idle')+'</p>').join('')||empty)+card('Activity by profile',audit.events.map(y=>'<p>'+esc(y.u)+' · '+date(y.t)+' · '+esc(y.action)+'</p>').join(''))
 }
 if(!A)return B('Add mailbox','page','Accounts')
 if(p==='Explorer'||p==='Attachments'){
 let file=p==='Attachments',r=await api('xExplore',{kind:file?(kind==='Duplicates'?kind:'Files'):kind,filters:filter,offset:startAt})
 matches=r.rows;saved=r.saved;filesShown=[]
 let fields=[['sender','From'],['to','To'],['subject','Subject'],['after','From date','date'],['before','Through date','date'],['category','Category'],['custom','Custom label'],['priority','Priority'],['files','Filename or file type'],['kb','Minimum message KB','number']]
 let controls='<details><summary>Search, sort and save filters</summary>'+form('xFilter','<div class=grid>'+fields.map(v=>field(...v)).join('')+'<label>Gmail label'+choice('label',['','INBOX','UNREAD','SENT','STARRED','TRASH'],filter.label)+'</label><label>Order'+choice('sort',['Newest','Oldest','Largest'],filter.sort)+'</label></div>','Apply filters')+'</details><div class=row>'+B('Reset','xReset')+B('Save search','xSave')+B(file?'Possible duplicates':'Pinned','xKind',file?'Duplicates':'Pinned')+Object.keys(saved).map(k=>B(k,'xLoad',k)+B('×','xRemove',k)).join('')+'</div>'
 let body=matches.map((v,i)=>file?v.files.map((f,j)=>{
 let n=filesShown.push([v.id,j])-1
 return card(f.name,tick('file',n)+' '+esc(v.sender)+' · '+Math.ceil(f.size/1024)+' KB<div class=row>'+B('Preview','xPreview',n)+B('AI summary','xDocument',n)+B('Source','open',v.a+':'+v.id)+'</div>')
 }).join(''):'<div class=card>'+tick('pick',v.id)+' <span class=tag>'+esc([v.category,v.priority,v.custom,v.pin?'Pinned':''].filter(Boolean).join(' · '))+'</span>'+mailrow(v)+'</div>').join('')
 let actions=file?B('Download selected ZIP','xZip'):form('xBulk',choice('action',['Star','Unstar','Read','Unread','Archive','Restore','Pin','Unpin','Category','Priority','Label','Trash'])+'<input name=value placeholder="New category, priority or label">','Apply selected','row')
 return controls+'<p>'+r.total+' messages · '+esc(kind||'Results')+'</p>'+B('Select page','xAll')+actions+'<pre id=preview></pre>'+body+B('Previous','xPrev')+B('Next','xNext')
 }
 if(p==='Insights'){
 let r=await api('xStats')
 let high=Math.max(1,...(r.heat||[]).flat())
 let chart=(r.heat||[]).map((hours,i)=>'<div style="display:grid;grid-template-columns:36px repeat(24,1fr);gap:2px;margin:2px"><small>'+['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]+'</small>'+hours.map((n,h)=>'<span title="'+h+':00 UTC · '+n+'" style="background:var(--accent);opacity:'+(.09+.91*n/high)+';border-radius:3px"></span>').join('')+'</div>').join('')
 return card('Mailbox activity · 00–23 UTC',chart)+card('Sent · '+r.sent,'Mean observed reply time · '+(r.hours==null?'No pairs':r.hours+' hours'))+'<div class=grid>'+Object.entries(r.series).map(([k,v])=>card(k,bars(v))).join('')+'</div>'+card('Latest in thread is incoming · review for replies',r.unanswered.map(mailrow).join('')||empty)
 }
 if(p==='Reports'){
 const r=await api('xReport')
 return card('Analyze the entire local index','<p>'+account().total+' indexed messages. This sends excerpts from each indexed message in batches of six to your AI provider. It can consume substantial quota. Start a scan in Accounts to run or resume. Check coverage before trusting the result.</p>'+form('xReport',I('q','What should the report answer?'),'Start analysis'))+(r.q?card(r.q,'<progress value="'+r.n+'" max="'+r.total+'"></progress><p>'+r.n+' / '+r.total+' · '+esc(r.status)+' · '+esc(r.error)+'</p><pre>'+esc(r.answer)+'</pre>'+B('Refresh','page','Reports')+B('Pause','xReportState','paused')+B('Resume','xReportState','running')+B('Delete','xReportState','delete')):'')
 }
 if(p==='Workflows'){
 const r=await api('xRules')
 return card('Check interval · '+r.interval+' seconds',form('xInterval',I('seconds','30–600 seconds','number'),'Update','row'))+
 card('New mail workflow','<div class=row>'+['University','Internships','Newsletters','Urgent'].map(t=>B(t,'xTemplate',t)).join('')+'</div><p>One condition per line. Try sender:university and subject:exam. Combine actions with commas. Available actions include Star, Read, Unread, Archive, Pin, Label:Name, Category:Name and Priority:High.</p>'+form('xRule',I('name','Rule name')+'<label>'+tick('scheduledOnly','yes')+' Scheduled or manual only</label>'+choice('mode',['all','any'])+'<textarea required name=conditions placeholder="subject:assignment"></textarea>'+I('actions','Star, Category:Academics')+B('Simulate','xSim'),'Enable rule')+'<div id=sim></div>')+
 r.rules.map(y=>card(y.name,esc(y.conditions.join(' '+y.mode+' '))+' → '+esc(y.actions.join(', '))+'<div class=row>'+B(y.enabled?'Pause':'Enable','xToggle',y.id)+B(y.scheduledOnly?'Allow incoming mail':'Make scheduled only','xTiming',y.id)+B('Move to top','xUp',y.id)+B('Apply to history','xExecute',y.id)+B('Delete','xRuleDelete',y.id)+'</div>')).join('')+card('Mailbox history',r.history.map(y=>'<p>'+date(y.t)+' · '+esc(y.msg)+'</p>').join('')||empty)
 }
}
async function moreClick(k,x,b){
 if(k==='xArchive'||k==='xRename'||k==='xResume'||k==='xDiscard'){
 let action={xArchive:'new',xRename:'rename',xResume:'resume',xDiscard:'delete'}[k]
 let title=['new','rename'].includes(action)?prompt('Conversation name'):''
 if(['new','rename'].includes(action)&&!title)return
 await api('xChats',{action,title,id:x})
 }
 if(k==='xCopy'){await navigator.clipboard.writeText(x);b.innerHTML=icon('ok');setTimeout(()=>{b.innerHTML=icon('copy')},1200);toast('Copied');return}
 
 if(k.startsWith('xQuick')){
 const a=A
 if(!confirm('Confirm '+k.slice(6)+' on '+account().email+'?'))return
 if(k==='xQuickDraft'){
 const result=await api('suggest',{a,id:x})
 if(a!==A||page!==bot())return
 let text=prompt('Review before saving this draft',result.text)
 if(text)await api('draft',{a,id:x,text});else return
 }else await api('change',{a,id:x,action:k.slice(6)})
 toast('Mailbox updated');return
 }
 if(k==='xSearchAgain'){query=x;offset=0;label='';return go()}
 if(k==='xClearSearch'){await api('activity3',{kind:'search',clear:true});return go()}
 if(k==='xWindow'){await api('window',{cancel:x});return go()}
 if(k==='xUnplan'||k==='xRequeue'){await api('plan',k==='xUnplan'?{cancel:x}:{retry:x});return go()}
 if(k==='xBodyDates'){let r=await api('deadlineScan');toast(r.n+' deadlines from '+r.count+' messages');return go()}
 if(k==='xMonth'){calendarOffset+=Number(x);return go()}
 if(k==='xDay'){$('#day').textContent=x+' · '+(S.tasks.filter(y=>y.due===x).map(y=>y.title).join(', ')||'No tasks');$('form[data-id=task] input[name=due]').value=x;return}
 if(k==='xEdit'){let t=S.tasks[x];$('#edit').innerHTML=form('editTask','<input type=hidden name=i value="'+x+'"><input required name=title value="'+esc(t.title)+'"><input required type=date name=due value="'+esc(t.due)+'">','Save changes');$('#edit').scrollIntoView();return}
 if(k==='xRange'){taskRange=x;return go()}
 if(k==='xExecute'){if(!confirm('Run this rule on up to 25 previously unprocessed matching messages?'))return;toast((await api(k,{id:x})).n+' updated')}
 if(k==='xRevoke')await api(k,{id:x})
 if(k==='xRetry'||k==='xCancel')await api('xJob',{a:x,action:k==='xRetry'?'retry':'cancel'})
 if(k==='xAll'){document.querySelectorAll('input[name=pick],input[name=file]').forEach(el=>el.checked=true);return}
 if(k==='xSave'){let name=prompt('Search name');if(name)await api(k,{name,filters:filter})}
 if(k==='xRemove')await api('xSave',{name:x,delete:true})
 if(k==='xReset'){filter={};kind='';startAt=0}
 if(k==='xKind'){kind=x;startAt=0}
 if(k==='xLoad'){filter=saved[x];startAt=0}
 if(k==='xPrev')startAt=Math.max(0,startAt-50)
 if(k==='xNext'&&matches.length===50)startAt+=50
 if(k==='xZip')return saveFile(await api('xFiles',{mode:'zip',pairs:picked('file').map(i=>filesShown[i])}),'attachments.zip')
 if(k==='xDocument'||k==='xPreview'){
 const el=$('#preview');el.textContent=(await api('xFiles',{mode:k==='xPreview'?'text':'ai',pairs:[filesShown[x]]})).text;el.scrollIntoView();return
 }
 if(k==='xExtract'){let r=await api(k);toast(r.n+' candidate deadlines added')}
 if(k==='xReportState')await api('xReport',{state:x})
 if(k==='xTemplate'){
 let fields=$('form[data-id=xRule]').elements
 let values={University:['sender:university','Pin, Category:Academics'],Internships:['subject:intern','Star, Category:Internships'],Newsletters:['subject:newsletter','Category:Newsletters'],Urgent:['subject:urgent','Star, Priority:Critical']}[x]
 fields.namedItem("name").value=x;fields.conditions.value=values[0];fields.actions.value=values[1];return
 }
 if(k==='xSim'){let el=$('#sim');el.innerHTML=(await api('xRule',{...Object.fromEntries(new FormData(b.form)),preview:true})).rows.map(mailrow).join('')||empty;return}
 if(['xToggle','xUp','xRuleDelete','xTiming'].includes(k))await api('xRule',{id:x,mode:k==='xTiming'?'timing':k==='xUp'?'up':k==='xRuleDelete'?'delete':'toggle'})
 if(k==='xThread'){let el=$('#summary');el.innerHTML=(await api(k,{id:selected.id})).rows.map(mailrow).join('');return}
 if(k==='xPin'){await api('xBulk',{ids:[selected.id],action:'Pin'});toast('Pinned · see Explorer');return}
 return go()
}
async function moreSubmit(k,d){
 if(k==='xFilter'){filter=d;startAt=0;kind=''}
 else if(k==='xWrite'){
 let el=$('#summary')
 el.textContent=(await api(k,{...d,id:selected.id,text:['Rewrite','Correct grammar'].includes(d.action)?$('textarea')?.value:''})).text
 return
 }else{
 if(k==='xBulk'){
 d.ids=picked('pick')
 if(['Label','Priority','Category'].includes(d.action))d.action+=':'+d.value
 if(!confirm('Apply '+d.action+' to '+d.ids.length+' messages?'))return
 }
 if(k==='xReport'&&!confirm('Replace any existing report and share indexed excerpts with your configured provider?'))return
 await api(k,d)
 }
 return go()
}

let gmailResult=''
const googleMessages={
 connected:'Gmail connected. Choose Start scan next to your Gmail address below.',
 expired:'The sign-in window expired. Select Connect Gmail and finish within ten minutes in this browser.',
 offline:'Google did not return offline access. Connect again and approve the Gmail permission.',
 cancelled:'Google sign-in did not finish. Check that this Gmail address is a test user, then try again.',
 permission:'Check that Gmail API is enabled in the same Cloud project and grant Gmail access when prompted.',
 client:'Google could not complete the connection. Check your web client secret and exact redirect URI, then try again.',
 network:'Google could not be reached. Check your internet connection and try again.',
 limit:'Mailbox limit reached. Disconnect a mailbox first. Sample mailboxes also count.'
}
function setupGoogle(){
 const links=(path,title)=>'<a class=jump target=_blank rel="noopener noreferrer" href="https://console.cloud.google.com/'+path+'">'+title+' ↗</a>'
 const status=gmailResult?'<div class="result '+(gmailResult==='connected'?'ok':'')+'" role=status>'+esc(googleMessages[gmailResult])+'</div>':''
 const banner='<section class="card linkbox"><div class=between><div class=row><span class=mailbadge>'+icon('Accounts')+'</span><div><h2>Gmail</h2><small>'+(S.google?'Google client configured · sign in to link another mailbox':'One-time Google setup required')+'</small></div></div>'+B(S.google?'Connect Gmail':S.admin?'Set up Gmail':'Setup instructions','connect','','primary')+'</div></section>'
 if(!S.admin)return status+banner+(S.google?'':card('Waiting for the administrator','Your admin needs to set up Google once for this workspace. You will then sign in with your own Google account.'))
 if(S.googleManaged)return status+banner+card('Host configuration','Your Google settings are managed by the host. Redirect URI <code>'+esc(S.redirect)+'</code>')
 return status+banner+`<details id=oauthBox ${S.google?'':'open'}><summary>Google setup · ${S.google?'Review or replace client':'3 steps'}</summary>
 <div class=step><span>1</span><div><h3>Enable Gmail in Google Cloud</h3><p>Select or create a project, then enable the Gmail API. Keep the same project selected for all three steps.</p>${links('apis/library/gmail.googleapis.com','Enable Gmail API')}</div></div>
 <div class=step><span>2</span><div><h3>Set up Google Auth Platform</h3><p>Choose Get started if prompted. Use MailOS as the app name. For personal Gmail choose External, enter your contact emails, then add your Gmail address under Audience → Test users while testing.</p>${links('auth/overview','Google Auth Platform')} ${links('auth/audience','Test users')}<p>Under Data Access add the Gmail scope <code>https://www.googleapis.com/auth/gmail.modify</code>. This broad permission allows changes to your mailbox. Use a test mailbox first. MailOS creates drafts only.</p>${links('auth/scopes','Data Access')}</div></div>
 <div class=step><span>3</span><div><h3>Create a web client</h3><p>Open Clients → Create client → Web application. Add this exact address under Authorized redirect URIs, then create the client and download its JSON file.</p>
 <div class=copyline><code>${esc(S.redirect)}</code>${B('Copy URI','copyUri')}</div>
 ${links('auth/clients','Google clients')}
 <form data-id=googleSetup class="stack import"><label>Choose Google’s web client JSON<input type=file id=gfile accept=".json,application/json"></label>
 <details><summary>Or enter the client details manually</summary><p>Use your web client credentials from Google Cloud, never your Gmail password.</p><input autocomplete=off placeholder="Client ID" name=cid><input type=password autocomplete=new-password name=cs placeholder="Client secret"></details>
 <small>The server saves the client details encrypted in this installation. Do not share this file or paste it into chat.</small>
 <div id=gerror role=alert></div><button class=primary>${icon('Accounts')}Save and continue to Google →</button></form></div></div></details>`
}
function illustration(){
 return '<svg class=orbit aria-hidden=true viewBox="0 0 300 200" fill="none"><g stroke="currentColor" opacity=".42" stroke-width="1"><ellipse cx="150" cy="100" rx="137" ry="54" transform="rotate(-24 150 100)"/><ellipse cx="150" cy="100" rx="120" ry="73" transform="rotate(30 150 100)"/><circle cx="150" cy="100" r="91" stroke-dasharray="3 6"/></g><g transform="rotate(-13 150 100)"><rect x="85" y="57" width="130" height="88" rx="18" fill="currentColor"/><path d="M88 68L143 107Q150 112 157 107L212 68M91 138L133 102M209 138L167 102" stroke="var(--bg)" stroke-width="5"/></g><circle cx="44" cy="94" r="6" fill="currentColor"/><circle cx="240" cy="155" r="8" fill="#69dcc3"/><path d="M228 18l5 13 13 5-13 5-5 13-5-13-13-5 13-5z" fill="currentColor"/></svg>'
}

async function boot(){
 const result=new URLSearchParams(location.search).get('gmail')
 if(Object.hasOwn(googleMessages,result)){gmailResult=result;history.replaceState(null,'','/')}

 const {setup,public:remote}=await api('init')
 if(!setup){try{S=await api('state');if(gmailResult==='connected')A=S.accounts.filter(x=>!x.email.endsWith('.test')).at(-1)?.id||'';return go(gmailResult?'Accounts':'Home')}catch{}}
 $('#app').innerHTML=`<section class="auth card">${logo}<h1>${setup?'Create your workspace':'Welcome back'}</h1><p class=dim>${setup?'Set private credentials for DEVOURER. A sample mailbox is included.':'Sign in to your workspace.'}</p>${setup&&remote?'Finish setup locally first.':form(setup?'setup':'login',(setup?'<input name=name value=DEVOURER readonly>':I('name','Username'))+I('pw',setup?'Password · 12+ characters':'Password','password')+'<label><input type=checkbox style="width:auto" id=show> Show password</label><div id=challenge>'+(setup?I('word','Separate keyword · 8+ characters','password'):'')+'</div><label><input style="width:auto" type=checkbox name=remember> Remember me for 7 days</label>',setup?'Create workspace':'Sign in')}<details style="margin-top:20px"><summary>Need help signing in?</summary><p>Use the exact username and password. On a new device enter your personal keyword. Regular users can ask the administrator to reset access. Administrators can use the local recovery script.</p></details></section>`
}
function menu(){
 const pages=['Home','Inbox',bot(),'Accounts','Compose','Drafts','Cleanup','Rules','Tasks','Analytics','Settings','Help','Schedule','Usage',...pagesPlus.slice(0,-1),...(S.admin?['Admin','Operations','Controls']:[])]
 return '<nav>'+logo+[['Workspace',['Home','Inbox',bot(),'Compose','Drafts','Tasks']],['Organize',['Explorer','Attachments','Cleanup','Analytics','Insights']],['Automation',['Rules','Workflows','Schedule','Reports']],['Profile',['Accounts','Usage','Devices','Settings','Help']],['Administrator',['Admin','Operations','Controls']]].map(([title,items])=>items.some(x=>pages.includes(x))?'<div class=sectionLabel>'+title+'</div>'+items.filter(x=>pages.includes(x)).map(x=>B(x,'page',x,x===page?'active':'')).join(''):'').join('')+'</nav>'
}
async function go(p=page){
 let ticket=++epoch
 S=await api('state');if(ticket!==epoch)return
 page=p;document.body.className=S.theme+(S.home?.density==='Compact'?' compact':'')
 if(!account())A=S.accounts[0]?.id||''
 let acc=account()
 if(acc?.profile?.colour&&/^#[0-9a-f]{6}$/i.test(acc.profile.colour))$('#app').style.setProperty('--mail-accent',acc.profile.colour)
 $('#app').innerHTML=menu()+`<main><div class=mobile>${logo}</div><header><div><b>${esc(S.name)}</b> <span class=dim> / ${S.admin?'Admin':'Member'}</span></div><div class=row><select aria-label="Mailbox" id=mailbox>${S.accounts.map(x=>`<option value="${x.id}" ${A===x.id?'selected':''}>${esc(x.profile?.alias||x.email)}</option>`).join('')||'<option>No mailbox</option>'}</select>${B('Sign out','logout')}</div></header><div id=content></div></main>`
 let main=$('#content'),html='<h1 class=pageTitle>'+icon(p)+esc(p)+'</h1>'
 if(acc?.email.endsWith('.test'))html+='<p class=tag>DEMO MAILBOX · Sample messages only</p>'
 if(['Controls','Schedule','Usage'].includes(p))html+=await studioView(p)
 else if(pagesPlus.includes(p))html+=await plus(p)
 else if(p==='Home'){
 html=`<section class="card hero">${illustration()}<div class=tag>MAILOS　/　OVERVIEW</div><h1>Welcome, ${S.admin?'Admin':esc(S.name)}.</h1><p>${acc?(acc.email.endsWith('.test')?'Sample workspace · Connect Gmail to see your own messages.':esc(acc.email)+' · '+esc(acc.info)):'Connect Gmail or try sample mail.'}</p><div class=row>${B('Open '+bot(),'page',bot(),'primary')} ${B(S.google?'Manage accounts':'Set up Gmail','page','Accounts')}</div></section><div class=grid>${[['Mailboxes',S.accounts.length],['Indexed messages',S.accounts.reduce((n,x)=>n+x.total,0)],['Open tasks',S.tasks.length],['AI calls · 7 days',S.usage]].map(([k,v])=>card(k,'<div class=metric>'+icon(({Mailboxes:'Accounts','Indexed messages':'Inbox','Open tasks':'Tasks','AI calls · 7 days':'Usage'})[k])+'<div class=big>'+v+'</div></div>')).join('')}</div>`
 let recent=await api('list',{a:''})
 if(S.home?.dashboard==='Tasks first')html+=card('Deadlines',S.tasks.slice(0,4).map(t=>'<p>'+esc(t.due)+' · '+esc(t.title)+'</p>').join('')||empty)
 html+=card('Recent across all accounts',recent.slice(0,Number(S.home?.recent)||5).map(m=>mailrow(m)).join('')||empty)+B('How MailOS works','page','Help')
 }else if(p==='Accounts'){
 html+=setupGoogle()+'<div class=between><h2>Your mailboxes</h2>'+B('Add sample mailbox','demo')+'</div><p class=dim>Each scan lasts 20 minutes. Automatic drafts are off until you explicitly enable them.</p>'+S.accounts.map(x=>card((x.profile?.alias?x.profile.alias+' · ':'')+x.email,`<p class=dim>${x.total} indexed · ${esc(x.info)} · ${x.until>now()?'Scanning until '+date(x.until):'Idle'}</p><div class=row>${B('Start scan','start',x.id)}${B('Stop','stop',x.id)}${B(x.enabled?'Disable drafts':'Enable automatic drafts','enable',x.id)}${B('Disconnect','disconnect',x.id,'danger')}</div>`)).join('')
 }else if(p==='Inbox'){
 let recentQueries=await api('activity3',{kind:'search'})
 html+='<details><summary>Recent searches</summary>'+recentQueries.map(v=>B(v.msg,'xSearchAgain',v.msg)).join('')+B('Clear history','xClearSearch')+'</details>'
 rows=await api('list',{q:query,label,offset})
 html+=form('search',`<input name=q placeholder="Search mail or enter Gmail filters" value="${esc(query)}"><select name=label>${opts(['All','INBOX','STARRED','UNREAD','SENT','TRASH'],label||'All')}</select>`+B('Search Gmail','live'),'Search index','row')+'<p class=dim>Search Gmail accepts everyday phrases, month ranges and Gmail filters. The index shows synced mail. During a scan, leave the search blank and choose Search Gmail to browse older messages directly. Use Older for the next page.</p><div class=split><div class="card list">'+(rows.map(mailrow).join('')||empty)+B('Previous','prev')+B('Next','next')+'</div><div id=reader class=card>Choose a message to read it here.</div></div>'
 }else if(p===bot()){
 let active=acc?.until>now()
 let hist=active?await api('history'):[]
 let archived=active?(await api('xChats')).rows:[]
 html+=chatSurface(active,acc,hist,archived)
 }else if(p==='Cleanup'){
 let ms=A?await api('list'):[]
 if(A)html+=await efficiencyView()
 let cleanup=await api('activity3',{kind:'cleanup'})
 html+=card('Recent cleanup',cleanup.map(x=>'<p>'+date(x.t)+' · '+esc(x.msg)+'</p>').join('')||empty)
 let seen=new Set()
 html+='<p class=dim>Review the latest 80 messages. Repeated subjects are suggestions only. No messages are automatically removed.</p>'
 let groups={'Promotions':ms.filter(m=>m.category==='Promotions'),'Large · 5 MB or more':ms.filter(m=>m.size>=5000000),'Repeated sender and subject':ms.filter(m=>{let key=m.sender+m.subject;if(seen.has(key))return true;seen.add(key);return false})}
 for(let [k,list] of Object.entries(groups))html+=card(k,list.map(mailrow).join('')||empty)
 }else if(p==='Compose'){
 html+=account()?.enabled?card('Create an unsent draft',form('compose',I('to','Recipient','email')+I('subject','Subject')+B('Write from instructions','composeAI')+'<textarea rows=9 name=text required placeholder="Message"></textarea>','Save to drafts')):'<p>Enable drafts for this mailbox under Accounts.</p>'
 }else if(p==='Drafts'){
 const drafts=A?await api('systemDrafts'):[]
 html+='<p>Drafts created by MailOS. Review and send from Gmail yourself.</p>'+ (drafts.map(x=>card(x.msg.subject,'<small>'+date(x.t)+'</small><pre>'+esc(x.msg.text)+'</pre>')).join('')||empty)
 }else if(p==='Rules'){
 html+=card('On new inbox mail',form('rule',I('match','Sender or subject contains')+'<select name=action>'+opts(['Star','Read','Archive'])+'</select>','Add rule'))+S.rules.map((r,i)=>r.a===A?card(r.match,esc(r.action)+' '+B('Remove','ruleDelete',i)):'').join('')
 }else if(p==='Tasks'){
 let today=new Date().toISOString().slice(0,10)
 html+='<div class=row>'+['All','Today','7 days','30 days','Overdue'].map(v=>B(v,'xRange',v,v===taskRange?'active':'')).join('')+'</div><br>'
 html+=calendar()+B('Check next 10 inbox messages','xBodyDates')+B('Extract dates from index','xExtract')+card('Add a deadline',form('task',I('title','Task')+I('due','Due','date'),'Add task','row'))+S.tasks.map((t,i)=>({...t,i})).filter(t=>taskRange==='All'||(taskRange==='Today'?t.due===today:taskRange==='Overdue'?t.due<today:t.due>=today&&Date.parse(t.due)<Date.parse(today)+parseInt(taskRange)*86400000)).sort((x,y)=>x.due.localeCompare(y.due)).map(t=>card(t.title,esc(t.due)+(t.due<new Date().toISOString().slice(0,10)?' · overdue ':' ')+(t.id?B('Source','open',t.a+':'+t.id):'')+B('Edit','xEdit',t.i)+B('Done','taskDelete',t.i))).join('')
 let completed=await api('activity3',{kind:'completed'})
 html+=card('Recently completed',completed.map(x=>'<p>'+date(x.t)+' · '+esc(x.msg.title)+'</p>').join('')||empty)
 }else if(p==='Analytics'){
 let ms=await api('list'),counts={}
 if(A){let stat=await api('stats');html+=card('Entire index',stat.total+' messages · '+stat.unread+' unread · '+(stat.size/1e6).toFixed(1)+' MB in Gmail')+'<div class=grid>'+card('Top senders',stat.senders.map(([k,n])=>'<p>'+esc(k)+' · '+n+'</p>').join(''))+card('Monthly activity',stat.months.map(([k,n])=>'<p>'+k+' · '+n+'</p>').join(''))+'</div>'}
 for(let m of ms)counts[m.category]=(counts[m.category]||0)+1
 html+=card('Recent indexed mail · '+ms.length,Object.entries(counts).map(([k,n])=>`<div class=between>${esc(k)}<b>${n}</b></div><progress max="${ms.length}" value="${n}"></progress>`).join('')||empty)+card('Attachments',ms.filter(m=>m.files.length).map(mailrow).join('')||empty)
 }else if(p==='Settings'){
 let home=S.home||{}
 html+=card('Workspace preferences',form('xProfile','<input type=hidden name=update value=yes>'+choice('zone',['Asia/Kolkata','UTC','America/New_York','Europe/London','Asia/Singapore','Australia/Sydney'],home.zone)+choice('density',['Comfortable','Compact'],home.density)+choice('dashboard',['Inbox first','Tasks first'],home.dashboard)+'<label>Recent messages'+choice('recent',['5','10','20'],home.recent)+'</label><input name=domains placeholder="Priority senders or domains, comma separated" value="'+esc(home.domains)+'"><input name=priority placeholder="Priority subject keywords, comma separated" value="'+esc(home.priority)+'"><textarea name=category placeholder="Custom categories, one per line: professor=Academics">'+esc(home.category)+'</textarea>','Save workspace preferences'))
 if(A){
 let profile=await api('xReadIdentity')
 html+=card('Selected mailbox · '+account().email,form('xIdentity','<input name=alias placeholder="Mailbox nickname" value="'+esc(profile.alias)+'"><label>Accent<input type=color name=colour value="'+esc(profile.colour||'#ad97fe')+'"></label>'+choice('style',['Futuristic','Professional','Friendly','Concise','Detailed'],profile.style||(S.admin?'Futuristic':'Professional'))+'<textarea name=instructions placeholder="Optional response preferences">'+esc(profile.instructions)+'</textarea>','Save mailbox preferences'))
 }
 if(S.admin)html+=voicePanel()
 let pref=await api('settings');html+=card('Draft preferences',form('preferences','<select name=tone>'+opts(['Professional','Friendly','Concise'],pref.tone)+'</select><textarea name=signature placeholder="Signature added when saving drafts">'+esc(pref.signature)+'</textarea>','Save preferences'))+card('Appearance','<div class=row>'+['Nebula','Frost','Matrix','Inferno','Abyss'].map(t=>B(t,'theme',t,t===S.theme?'active':'')).join('')+'</div>')+card('AI connections',aiPanel())+card('Change credentials',form('credentials',I('old','Current password','password')+I('pw','New password','password')+I('word','New keyword','password'),'Update'))+B('Log out everywhere','revoke')+card('Recent activity',S.logs.slice(0,20).map(x=>'<p>'+date(x.t)+' · '+esc(x.msg)+'</p>').join(''))
 }else if(p==='Admin'&&S.admin){
 let m=S.metrics
 html+='<div class=grid>'+[['Disk free',m.free+' GB'],['Data',m.size+' MB'],['Signed in',m.sessions],['Scanning',m.scans]].map(x=>card(...x)).join('')+'</div>'+card('Platform',B(m.pause?'Resume scanning':'Pause all scans','pause')+' '+B('Download settings backup','backup')+'<p>Restore encrypted settings from this installation</p><input type=file id=restore accept=".mos">')+card('Members · '+(S.users.length-1)+' / '+m.limit,(m.limit<10?B('Expand to 10 users','expand'):'')+S.users.filter(x=>x.name!==S.name).map(x=>`<div class=row><b>${esc(x.name)} · ${x.n} mailboxes</b>${B(x.active?'Suspend':'Activate',x.active?'suspend':'activate',x.name)}${B('Delete','delete',x.name,'danger')}</div>`).join(''))+card('Create or reset a member',form('member','<select name=mode>'+opts(['create','reset'])+'</select>'+I('name','Username')+I('pw','Password · 12+ characters','password')+I('word','Private keyword · 8+ characters','password'),'Apply'))+card('Devourer · System',form('system',I('q','Ask about system metrics'),'Ask','row')+'<pre id=system></pre>')+card('Future bot · access controls',B(S.bridge?'Revoke access':'Enable for selected mailbox','bridge')+'<pre id=bridge></pre>')
 }else if(p==='Help')html+=help()
 main.innerHTML=html
 document.querySelector('nav .active')?.scrollIntoView({block:'nearest',inline:'center'})
 if(p===bot())$('#messages .exchange:last-child')?.scrollIntoView({block:'end'})
}
function mailTone(m){
 const c=String(m.category||'').toLowerCase()
 if(/intern|career|placement|opportunit/.test(c))return 'career'
 if(/finance|bank/.test(c))return 'finance'
 if(/shopping|order|delivery/.test(c))return 'shopping'
 if(/security|suspicious/.test(c))return 'security'
 if(/promotion|newsletter/.test(c))return 'promo'
 return 'general'
}
function mailrow(m){return `<button data-tone="${mailTone(m)}" class="mail ${m.labels.includes('UNREAD')?'unread':''}" data-act=open data-x="${esc(m.a+':'+m.id)}"><i class=avatar>${esc((m.sender||'M')[0].toUpperCase())}</i><small>${esc(m.email)} · ${date(m.ts)}</small><b>${m.labels.includes('STARRED')?'★ ':''}${esc(m.subject)}</b><span class=dim>${esc(m.sender)} · ${esc(m.category)}</span></button>`}
function answerHtml(x){
 if(['Standard brief','Action items brief','Custom brief','Dates & money brief'].includes(x.mode)){
  const parts=String(x.answer).split('\n').map(line=>{
   const pair=line.match(/^\*\*(.+?)\*\* · (.*)$/)
   if(!pair)return '<small>'+esc(line)+'</small>'
   const wide=/Subject|Highlights|Summary|verdict|Recommendation/.test(pair[1])
   const value=pair[1].includes('Highlights')?'<ul>'+pair[2].split(' / ').map(v=>'<li>'+esc(v)+'</li>').join('')+'</ul>':esc(pair[2])
   return '<section class="'+(wide?'wide ':'')+(pair[1].includes('verdict')?'verdict':'')+'"><strong>'+esc(pair[1])+'</strong>'+value+'</section>'
  })
  return '<div class=briefReport>'+parts.join('')+'</div>'
 }
 const lines=String(x.answer).replace(/【\s*(\d+)(?:†[^】]*)?】/g,'[$1]').trim().split(/\r?\n/)
 const inline=line=>esc(line).replace(/\*\*([^*\n]+)\*\*|`([^`\n]+)`|\[(\d{1,3})\]/g,
  (match,bold,code,n)=>{
   if(bold)return '<strong>'+bold+'</strong>'
   if(code)return '<code>'+code+'</code>'
   const ref=x.refs[+n-1]
   return ref?B(match,'open',A+':'+ref.id,'sourceLink'):match
  })
 let html='',list=false
 for(const line of lines){
  const item=line.match(/^\s*[-*•]\s+(.+)/)
  if(item){
   if(!list)html+='<ul>'
   list=true
   html+='<li>'+inline(item[1])+'</li>'
  }else{
   if(list)html+='</ul>'
   list=false
   if(line.trim())html+='<p>'+inline(line.replace(/^#{1,4}\s+/,''))+'</p>'
  }
 }
 return html+(list?'</ul>':'')
}
Object.assign(symbols,{
 like:'M7 10H3v11h4zm0 0 5-7q3-2 3 2l-1 4h5q3 0 2 3l-2 7q-.5 2-3 2H7',
 down:'M6 9l6 6 6-6',up:'M12 20V4M5 11l7-7 7 7',filter:'M3 6h18M6 12h12M9 18h6',
 sparkle:'M11 3l2.5 7L21 12l-7.5 2L11 21l-2.5-7L2 12l6.5-2zM19 2v5m-2.5-2.5h5'
})
function glyph(label,act,key,x,extra=''){
 return '<button type=button class=tool aria-label="'+esc(label)+'" title="'+esc(label)+'" data-act="'+act+'" data-x="'+esc(x)+'" '+extra+'>'+icon(key)+'</button>'
}
function menuFor(r,n,turn,single){
 const actions=['Summarize','Full details','Explain purpose','Extract deadlines','What should I do?','Check priority','Check security','Thread history','Find similar',...(account()?.enabled?['Draft reply']:[]),'Create task',r.starred?'Unstar':'Star',r.unread?'Read':'Unread','Archive']
 const original=r.thread&&!account()?.email.endsWith('.test')?'<a target="_blank" rel="noopener noreferrer" href="https://mail.google.com/mail/u/?authuser='+encodeURIComponent(account().email)+'#all/'+encodeURIComponent(r.thread)+'">View original in Gmail ↗</a>':''
 return '<div class=sourceItem data-subject="'+esc(r.subject)+'" data-mid="'+esc(r.id)+'" data-turn="'+esc(turn)+'"><div class=sourceHead>'+B(single?'Open email':'['+(n+1)+'] '+r.subject,'open',A+':'+r.id,'openSource')+glyph('Email actions','mailMenu','down',n,'aria-expanded="false"')+'</div>'+
 (single?'':'<small>'+esc([r.received,r.category,r.sender].filter(Boolean).join(' · '))+'</small>')+
 '<div class=mailMenu hidden>'+actions.map(t=>B(t,'mailAction',t)).join('')+original+'</div></div>'
}
function mailAge(ts){
 const delta=Math.floor(Date.now()/1000-ts)
 if(!Number.isFinite(delta)||delta<0)return ''
 for(const [unit,seconds] of [['day',86400],['hour',3600],['minute',60]]){
  const n=Math.floor(delta/seconds)
  if(n)return ' · '+n+' '+unit+(n===1?'':'s')+' ago'
 }
 return ' · Just now'
}
function infoCard(r,full){
 if(!r.received)return ''
 return '<div class=mailFacts><b>'+esc(r.subject)+'</b><span>'+esc(r.sender)+'</span><time>'+esc(r.received)+mailAge(r.ts)+'</time><div class=miniTags><span>'+esc(r.category)+(r.subtype&&r.subtype!==r.category?' · '+esc(r.subtype):'')+'</span><span>'+esc(r.priority)+' priority</span><span>'+(r.unread?'Unread':'Read')+'</span></div><small>Likely purpose · '+esc(r.purpose)+'</small>'+
 (full?'<small>To · '+esc(r.recipient||'Not specified')+'</small><small>Attachments · '+esc(r.files?.join(', ')||'None indexed')+'</small>':'')+'</div>'
}
function tally(stats,kind){
 if(kind==='review'&&stats.phase){
  const listing=stats.phase==='Listing', total=listing?stats.expected:stats.listed
  const label=listing?'Listing Gmail IDs':'Checking message text'
  return esc(label+' · '+(listing?stats.listed:stats.n)+' / '+total+' · '+(stats.found||0)+' matches · '+((stats.failed||0)+(stats.partial||0)+(stats.unreadable||0))+' incomplete')+(stats.preview?'<p>Latest match · '+esc(stats.preview)+'</p>':'')
 }
 if(kind==='review')return (stats.preview?'<p>Top candidate so far · '+esc(stats.preview)+'</p>':'')+esc((stats.reviewed||0)+' reviewed · '+(stats.found||0)+' matches · '+(stats.failed||0)+' unavailable'+(stats.period?' · '+stats.period:''))
 let label=stats.done?'Counted':'So far'
 let text=label+' · '+(stats.n||0).toLocaleString()+(kind==='count'?' matching messages':' messages reviewed')
 if(kind==='overview'&&stats.n){
  text+=' · '+stats.unread+' unread · '+stats.priority+' high priority · '+stats.files+' with files'
  text+='<div class=miniTags>'+Object.entries(stats.types||{}).sort((a,b)=>b[1]-a[1]).map(([k,v])=>'<span>'+esc(k)+' '+v+'</span>').join('')+'</div>'
 }
 return text
}
function replyIcon(x,index){
 if(index%3===2||x.mode==='Draft reply'||x.answer==='I was created by the MailOS contributors.'||/\p{Extended_Pictographic}/u.test(x.answer))return ''
 const text=(x.q+' '+(x.mode||'')).toLowerCase()
 if(/security|suspicious|phish|otp/.test(text))return '🛡️'
 if(/deadline|monthly|weekly|daily|calendar/.test(text))return '📅'
 if(/intern|career|job|placement/.test(text))return '💼'
 if(/purchase|order|invoice|receipt/.test(text))return '🧾'
 if(/important|priority|action/.test(text))return '📌'
 if(/summar|explain|details/.test(text))return '📝'
 if(/search|find|scan/.test(text))return '🔎'
 return x.refs?.length?'📬':'✨'
}
function bubble(x,turn='',index=0){
 if(x.answer!=='I was created by the MailOS contributors.'&&x.mode!=='Draft reply'){
  const cleaned=String(x.answer).replace(/^[^\n]{0,55}(?:credits? to|built by|designed by|created by)\s+the mailos contributors[^\n]{0,30}$/gim,'').trim()
  if(cleaned&&cleaned!==x.answer)x={...x,answer:cleaned,wasLatest:x===latestResult,wasFocused:x===focusedMail}
 }
 const refs=x.refs||[],single=refs.length===1
 const prompt=/^search\s+.*(?:\b(?:in|is|from|filename|subject|before|after|category|label|has|to):)/i.test(x.q)?'Advanced Gmail search':x.q
 const sources=refs.map((r,n)=>menuFor(r,n,turn,single)).join('')
 const tools=glyph('Copy response','xCopy','copy',x.answer)+glyph('Like response','like','like',turn,'aria-pressed="'+!!x.liked+'"')
 const comparison=x.mode==='Compare'?'<div class=compareWrap><table><thead><tr><th>Email</th><th>Received</th><th>Type / priority</th><th>Likely purpose</th></tr></thead><tbody>'+refs.map((r,i)=>'<tr><td>'+B('['+(i+1)+'] '+r.subject,'open',A+':'+r.id)+'<small>'+esc(r.sender)+'</small></td><td>'+esc(r.received)+'</td><td>'+esc(r.category)+' · '+esc(r.priority)+'</td><td>'+esc(r.purpose)+'</td></tr>').join('')+'</tbody></table></div>':''
 const facts=x.mode?.endsWith(' brief')?'':single&&['Summarize','Summary','Full details'].includes(x.mode)?infoCard(refs[0],true):single?'<details class=sources><summary>'+esc(refs[0].subject)+' · '+esc(refs[0].received)+'</summary>'+infoCard(refs[0],true)+'</details>':comparison
 const progress=x.scan&&!(x.scan==='review'&&x.progress?.done)?'<div class=progressBox data-turn="'+esc(turn)+'" data-kind="'+esc(x.scan)+'"><div role=status>'+tally(x.progress||{},x.scan)+'</div>'+(!x.progress?.done?B('Resume','walk',turn)+(x.scan==='review'?B('Cancel','cancelReview',turn):''):'')+'</div>':''
 const saved=x.mode==='Draft reply'&&single&&account()?.enabled?B('Review & save draft','saveProposed',refs[0].id):''
 return '<section class=exchange><div class=userLine>'+esc(prompt)+'</div><div class=aiLine><div class=botMark>'+icon(S.admin?'Devourer':'Assistant')+'</div><div class=answerCol><div class=agentLabel>'+esc(S.admin?'DEVOURER':'Assistant')+'</div>'+
 facts+'<div class=replyText>'+answerHtml({...x,answer:[x.mode?.endsWith(' brief')?'':replyIcon(x,index),x.answer].filter(Boolean).join(' ')})+'</div>'+progress+(x.matches!=null?'<small>'+x.matches+' matching messages</small>':'')+
 '<div class=turnTools>'+tools+'</div>'+saved+
 (single?sources:refs.length?'<details class=sources><summary>'+icon('Inbox')+' Sources ('+refs.length+') '+icon('down')+'</summary>'+sources+'</details>':'')+
 (single&&(x===focusedMail||x.wasFocused)?'<div class=chips>'+B('Older email','starter','before that')+(x.trail?.length?B('Newer email','starter','next email'):'')+B('Latest email','starter','what is my latest email')+'</div>':'')+
 (x.next&&(x===latestResult||x.wasLatest)?B('Next five','starter','more'):'')+'</div></div></section>'
}
function voicePanel(){
 const v=S.toneOptions||{}
 const sliders={humour:65,sarcasm:40,friendly:85,professional:75,proactive:80,emoji:35}
 return card('DEVOURER · Personality','<p>'+ (S.voiceReady?'Private profile installed':'Optional private profile')+'</p>'+
 form('voiceImport','<input aria-label="Private profile" type=file accept=".json" required name=profile>','Import profile')+
 (S.voiceReady?B('Remove profile','dropVoice'):'')+
 '<details><summary>Personalize responses</summary>'+form('voiceOptions',choice('mode',['Balanced','Sovereign','Companion','Analyst','Executive','Phantom','Custom'],v.mode||'Balanced')+
 '<label>How to address you<input name=name maxlength=50 placeholder="Preferred name…" value="'+esc(v.name)+'"></label>'+choice('detail',['Adaptive','Brief','Detailed'],v.detail||'Adaptive')+
 Object.entries(sliders).map(([k,n])=>'<label class=dial>'+k+'<input type=range min=0 max=100 name="'+k+'" value="'+esc(v[k]??n)+'"><output>'+esc(v[k]??n)+'</output></label>').join('')+
 '<textarea maxlength=300 name=custom placeholder="Optional style preferences">'+esc(v.custom)+'</textarea><small>Style preferences may go to approved providers. Keep secrets out of them.</small>','Save personality')+'</details>')
}
function searchFilters(){
 const fields=[['from','Sender or domain'],['to','Recipient'],['subject','Subject phrase'],['words','Contains words'],['filename','Filename or extension'],['label','Gmail label'],['min','Message larger than (MB)','number'],['start','From date','date'],['end','Through date','date']]
 return '<details class=filters><summary>'+icon('filter')+' Advanced search</summary>'+form('deepSearch','<div class=filterGrid>'+fields.map(([k,title,type])=>'<label>'+title+'<input type="'+(type||'text')+'" name="'+k+'" maxlength=160 min="1"></label>').join('')+
 choice('category',['Any type','Academics','Career','Finance','Shopping','Security','Promotions','Opportunities','Events','Development','Learning','Personal','Newsletters','Suspicious','Deadlines','Internships','Paid'])+
 '</div><div class=row>'+['Unread','Starred','Important','Attachments'].map(t=>'<label>'+tick(t,'yes')+' '+t+'</label>').join('')+'</div><input name=ask placeholder="Optional question about the first five results">','Search all Gmail')+'</details>'
}
let latestResult=null, focusedMail=null
function reviewMenu(){
 const queries=['Full mailbox scan','Monthly briefing','Last 10 purchase emails','Daily briefing','Weekly briefing','Most important email','Opportunity tracker','Application tracker','Deadline tracker','Reply tracker','Financial overview','Security overview','Email timeline','Sort by highest stipend','Save search','Saved searches','Search history']
 return '<details id=tools38 class=archiveBox><summary>'+icon('filter')+' Search tools</summary><div class=chips>'+queries.map(q=>B(q,'starter',q)).join('')+B('Personalize','profile37')+'</div><div id=profile37></div></details>'
}
function profile37(opts){
 const fields={university:'University',course:'Course',year:'Academic year',skills:'Skills',interests:'Interests',locations:'Preferred locations',mode:'Work mode',minimum:'Minimum stipend in INR',contacts:'Important senders'}
 return form('reviewSettings','<small>Optional · stored locally per mailbox. Separate choices with commas. Blank fields clear saved values.</small>'+Object.entries(fields).map(([k,label])=>'<label>'+label+'<input name="'+k+'" maxlength="180" value="'+esc(opts.profile?.[k]||'')+'"></label>').join('')+'<label>Review limit · 0 for all candidates<input name="limit" type="number" min="0" max="50000" value="'+esc(opts.limit||0)+'"></label>','Save preferences')
}
function chatSurface(active,acc,hist,archived){
 focusedMail=active?hist.find(h=>h.msg.refs?.length)?.msg:null
 latestResult=hist.find(h=>h.msg.query)?.msg
 const intro='<div class=chatHero>'+icon('sparkle')+'<h2>'+(active?'What should we look into?':'Choose a mailbox')+'</h2>'+
 (active?'<div class=chips>'+['Summarize my latest email','Find unread emails','Analyze my entire mailbox','Show internship emails'].map(q=>B(q,'starter',q)).join('')+'</div>':'<p>'+esc(S.greeting||'Which Gmail account should I use?')+'</p>'+pick())+'</div>'
 const bar=active?'<div class=chatBar><div><b>'+esc(acc.email)+'</b><small id=clock data-end="'+acc.until+'"></small></div><div class=row>'+glyph('Export','export','download','')+glyph('Switch','switch','swap','')+glyph('Clear','clear','Cleanup','')+'</div></div>':''
 const archive=active?'<details class=archiveBox><summary>Conversations · '+archived.length+'</summary>'+B('Save and start fresh','xArchive')+archived.map(t=>'<p>'+esc(t.title)+' · '+date(t.t)+' '+B('Resume','xResume',t.id)+B('Rename','xRename',t.id)+B('Delete','xDiscard',t.id)+'</p>').join('')+'</details>':''
 return '<div class=chatShell>'+bar+'<div class=chatNav>'+archive+(active?reviewMenu()+searchFilters():'')+'</div><div id=messages aria-live=polite>'+(hist.length?hist.reverse().map((x,i)=>bubble(x.msg,x.turn,i)).join(''):intro)+'</div><div id=typing hidden role=status>Working…</div><form class=chatBox data-id=chat>'+(active?B('🔎 Tools','jumpTools'):'')+'<textarea maxlength=2000 rows=1 name=q aria-label="Message" required placeholder="Message '+esc(S.admin?'DEVOURER':'Assistant')+'"></textarea><button aria-label="Ask" title="Ask" class=primary>'+icon('up')+'</button></form><small class=footnote>Check important details in the original email.</small></div>'
}
async function walk(box){
 if(!box)return
 const b=box.querySelector('button'),out=box.querySelector('[role=status]'),a=A
 if(!b)return
 if(box.dataset.running){box.dataset.running='';b.textContent='Continue';return}
 if(box.dataset.busy)return
 box.dataset.busy='yes'
 box.dataset.running='yes';b.textContent='Pause'
 try{
  while(box.isConnected&&box.dataset.running&&A===a&&page===bot()){
   const stats=await requestData('walk',{a,turn:box.dataset.turn})
   out.innerHTML=tally(stats,box.dataset.kind)
   if(stats.done){
    if(box.dataset.kind==='review'&&A===a&&page===bot()&&box.isConnected)await go(bot())
    else if(box.isConnected)b.remove()
    return
   }
   if(box.dataset.cancel)return
   await new Promise(resolve=>setTimeout(resolve,600))
  }
 }catch(e){out.textContent='Paused · '+e.message+' Resume after resolving the issue.';toast(e.message)}
 finally{box.dataset.running='';box.dataset.busy='';b.textContent='Continue'}
}
function chooseSummary(){
 return new Promise(resolve=>{
  const dlg=document.createElement('dialog')
  dlg.className='briefChoice'
  dlg.setAttribute('aria-labelledby','briefTitle')
  const styles=[['⚡','Quick','Two or three sentences'],['📝','Standard','19 fields and a verdict'],['🔎','Full DETAILS','Full report and thread'],['✅','Action items','Decisions and next steps'],['📅','Dates & money','Deadlines and amounts'],['🎛️','Custom','Choose your own fields']]
  const labels=['Subject','Sender','Recipients','Received','Type','Purpose','Summary','Highlights','Priority','Deadline','Amounts','Action','Reply needed','Attachments','Links','Security','Tone','Status','Consequences','Recommendation']
  dlg.innerHTML='<div class=between><small>MAILOS　/　SUMMARY</small><button type=button aria-label="Close summary choices">✕</button></div><h2 id=briefTitle>How much detail?</h2><div class=briefGrid>'+styles.map(([icon,name,hint])=>'<button type=button data-choice="'+name+'">'+icon+' '+name+'<small>'+hint+'</small></button>').join('')+'</div><div hidden class=briefCustom><div class=briefGrid>'+labels.map((label,i)=>'<label><input type=checkbox value="'+String.fromCharCode(65+i)+'" '+([0,6,11].includes(i)?'checked':'')+'>'+label+'</label>').join('')+'</div><button type=button class=primary>Generate summary</button></div>'
  let result=null
  dlg.onclose=()=>{dlg.remove();resolve(result)}
  dlg.querySelector('button').onclick=()=>dlg.close()
  const custom=dlg.querySelector('.briefCustom'),submit=custom.querySelector('button')
  for(const b of dlg.querySelectorAll('[data-choice]'))b.onclick=()=>{
   const style=b.dataset.choice
   if(style==='Custom'){custom.hidden=!custom.hidden;if(!custom.hidden)custom.querySelector('input').focus();return}
   result={style};dlg.close()
  }
  custom.onchange=()=>submit.disabled=!custom.querySelector(':checked')
  submit.onclick=()=>{result={style:'Custom',fields:Array.from(custom.querySelectorAll(':checked'),x=>x.value).join('')};dlg.close()}
  document.body.append(dlg);dlg.showModal()
 })
}

async function talk(payload,op='chat'){
 const a=A,screen=epoch,t=$('#typing')
 if(!t||!t.hidden)return
 if(payload.action==='Summarize'||(op==='chat'&&/^(?:(?:can you |could you |please |give me (?:a )?)\s*)*(?:summari[sz]e|summary|sum up|tldr)\b/i.test(payload.q.trim())&&!/\b(?:these|them|all|this week|this month|last week|\d+ (?:emails|mails|messages))\b/i.test(payload.q))){
  const selection=await chooseSummary()
  if(!selection||a!==A||screen!==epoch||!t.isConnected)return
  payload={...payload,...selection}
 }
 t.hidden=false;t.innerHTML='<div class=userLine>'+esc(payload.action||payload.q)+'</div><div class=thinking>'+icon('sparkle')+' Looking into it…</div>'
 t.scrollIntoView({block:'center'})
 try{
  let r=await api(op,{a,...payload})
  if(a!==A||screen!==epoch)return
  await go(bot())
  if(r.scan&&a===A)walk($('#messages .exchange:last-child .progressBox'))
 }finally{t.hidden=true}
}


let opening=0,liveRequest=0,liveState=null
function renderBody(m,mode='formatted'){
 const box=$('#messageBody')
 if(!box)return
 box.dir='auto'
 if(mode==='formatted'&&m.formatted)box.innerHTML=m.formatted
 else {let pre=document.createElement('pre');pre.textContent=m.body;box.replaceChildren(pre)}
 for(let el of document.querySelectorAll('[data-act="formatMail"]'))el.classList.toggle('active',el.dataset.x===mode)
}
function mailHeader(m){
 const gmail=account().email.endsWith('.test')?'':'<a class=gOrigin target=_blank rel="noopener noreferrer" href="https://mail.google.com/mail/u/?authuser='+encodeURIComponent(account().email)+'#all/'+encodeURIComponent(m.thread)+'">Original in Gmail ↗</a>'
 return '<div class=between>'+B('Inbox','page','Inbox')+gmail+'</div><h2 class=subject>'+esc(m.subject||'(no subject)')+'</h2><div class=byline><span class=avatar>'+esc((m.sender||'?')[0].toUpperCase())+'</span><div><b>'+esc(m.sender)+'</b><div class=dim>To '+esc(m.to||account().email)+(m.cc?' · Cc '+esc(m.cc):'')+'</div></div><time>'+date(m.ts)+'</time></div>'
}
function mailBody(m){
 return '<div class="row readTools">'+(m.formatted?B('Formatted','formatMail','formatted')+B('Plain text','formatMail','plain'):'')+B('A−','fontStep','-1')+B('A+','fontStep','1')+B('Expand','expandReader')+'</div>'+(m.notice?'<p class=notice>'+esc(m.notice)+'</p>':'')+'<article id=messageBody class=paper></article>'+(m.files.length?'<h3>Attachments</h3>':'')
}
async function livePage(direction='first'){
 let el=$('.list'),form=$('form[data-id=search]'),a=A,request=++liveRequest
 if(!el||!form)return
 let f=new FormData(form),q=f.get('q').trim(),label=f.get('label')
 if(label==='All')label=''
 let st=liveState&&liveState.a===a&&liveState.q===q&&liveState.label===label&&direction!=='first'?liveState:{a,q,label,stack:[''],index:0}
 let index=direction==='next'?st.index+1:direction==='prev'?Math.max(0,st.index-1):0
 if(index>=st.stack.length)return
 el.innerHTML='<p class=dim>Loading messages from Gmail…</p>'
 try{
 const res=await api('gmailPage',{a,q,label,natural:true,cursor:st.stack[index]})
 if(request!==liveRequest||A!==a||!el.isConnected)return
 st.index=index;st.stack=st.stack.slice(0,index+1);if(res.next)st.stack.push(res.next);liveState=st
 el.innerHTML='<p class=tag>GMAIL · PAGE '+(index+1)+'</p>'+ (res.items.map((m,i)=>mailrow(m,i)+(res.evidence?.[m.id]?'<small>'+esc(res.evidence[m.id][1])+'</small>':'')).join('')||empty)+'<div class=row>'+(index?B('Newer','gmailPage','prev'):'')+(res.next?B('Older','gmailPage','next'):'')+'</div>'
 }catch(e){if(request===liveRequest)el.innerHTML='<p>'+esc(e.message)+'</p>'+B('Return to index','page','Inbox')}
}
const aiInfo={
 'Groq':['GPT-OSS 120B · use an unbilled Free organization','https://console.groq.com/docs/quickstart'],
 'OpenRouter':['Free router · downstream models vary. MailOS requests endpoints that disallow data collection. Requests can fail if no eligible endpoint is available.','https://openrouter.ai/docs/quickstart'],
 'Gemini':['Flash-Lite · public samples only. Unpaid inputs can be reviewed. Never enter personal, private or confidential material.','https://ai.google.dev/gemini-api/docs/openai'],
 'Cloudflare Workers AI':['Llama 3.3 70B · Workers Free account, account ID and token','https://developers.cloudflare.com/workers-ai/get-started/rest-api/'],
 'Puter':['Monthly free allowance · use a Puter token','https://developer.puter.com/tutorials/use-openai-sdk-with-puter/'],
 'Mistral':['Free experiment plan · prototype with sample messages only. Review training terms.','https://console.mistral.ai/'],
 'Hack Club AI':['Eligible Hack Club members only · use synthetic mail only. Requests may be inspected.','https://ai.hackclub.com/'],
 'Pollinations':['Automatically uses the first text model with verified zero rates. Skips if none qualify.','https://enter.pollinations.ai/']
}
function providerNote(name){
 const item=aiInfo[name]
 return item?esc(item[0])+' · <a class=jump target=_blank rel=noreferrer href="'+item[1]+'">Provider setup ↗</a>':''
}
function aiPanel(){
 const cf='Cloudflare Workers AI'
 const route=S.routing||{},active=route.active
 const slots=Array.from({length:S.admin?5:1},(_,i)=>{
  const saved=S.slots[i],chosen=saved||S.providers[i]||S.providers[0]
  const names=saved&&!S.providers.includes(saved)?[saved,...S.providers]:S.providers
  const restricted=chosen==='Gemini'||!S.providers.includes(chosen)
  const status=saved?route.status?.[i]||'Untested':'Empty'
  const consent=restricted?'I approve public samples only.':'I approve sharing relevant mail, files, questions and chat context with this service, including fallback and enabled automatic drafts.'
  return '<details class=provider '+(i===0?'open':'')+'><summary>0'+(i+1)+'　'+esc(saved||'Add connection')+' <small>'+esc(status)+'</small></summary>'+
  form('slot',`<input type=hidden name=i value="${i}"><label>AI provider<select name=provider>${opts(names,chosen)}</select></label><p class=providerNote>${providerNote(chosen)}</p>
  <label class=cfid ${chosen===cf?'':'hidden'}>Cloudflare account ID<input name=account autocomplete=off placeholder="32 characters"></label>
  <label>API token<input name=key type=password autocomplete=new-password placeholder="${saved?'Saved · leave blank to reuse':'Private token'}"></label>
  <label>${tick('consent','yes')} <span class=shareTerms>${consent}</span></label><div class=row>${B('Test','test',i)}${saved?B('Remove','removeSlot',i):''}${S.admin&&saved&&i&&!restricted?B('Make first','promote',i):''}</div><div class=aiResult role=status></div>`,'Test & save')+
  (saved&&restricted?form('sampleAI',`<input type=hidden name=i value="${i}"><textarea name=text maxlength=2000 required placeholder="Public sample text only"></textarea><label>${tick('public','yes')} This contains no personal or confidential information.</label><output></output>`,'Run public sample'):'')+'</details>'
 }).join('')
 return '<div class=routeBanner>'+icon('Workflows')+' Last active · '+(active!=null?'Slot '+(+active+1)+' · '+esc(S.slots[active]):'No successful request since restart')+'</div><p>Use an eligible free account with billing and automatic top-ups off. MailOS cannot verify your plan. Test sends only “Reply OK”.</p><p class=dim>Mailbox requests try approved slots in order. Each fallback may receive the same data. Review provider terms first. Gemini and older sample providers are excluded.</p>'+slots
}

async function openMail(key){
 let [a,id]=key.split(':');A=a
 if(page!=='Inbox'||$('#mailbox').value!==A){query='';offset=0;label='';await go('Inbox')}
 const el=$('#reader'),ticket=++opening
 if(!el||A!==a)return
 selected=null
 el.innerHTML=B('Inbox','page','Inbox')+'<h2>Loading message…</h2>'
 let m
 try{m=await api('open',{a,id})}
 catch(e){if(ticket===opening&&el.isConnected)el.innerHTML=B('Inbox','page','Inbox')+'<h2>Could not open message</h2><p>'+esc(e.message)+'</p>'+B('Retry','open',key);return}
 if(ticket!==opening||!el.isConnected||A!==a)return
 selected={a,id,m}
 for(const row of document.querySelectorAll('.mail'))row.classList.toggle('currentMail',row.dataset.x===key)
 el.innerHTML=mailHeader(m)+'<div class=row>'+[m.labels.includes('STARRED')?'Unstar':'Star',m.labels.includes('UNREAD')?'Read':'Unread',m.labels.includes('INBOX')?'Archive':'Restore','Trash'].map(x=>B(x,'change',x)).join('')+'</div>'+mailBody(m)+m.files.map((f,i)=>'<div class=fileRow>'+B(f.name,'download',i)+(/\.(txt|csv|md|json|pdf|docx|pptx|xlsx|png|jpe?g|webp)$/i.test(f.name)?B('Preview text','previewFile',i):'')+'</div>').join('')+'<pre id=filePreview hidden></pre>'+'<div class=row>'+B('Summarize','summary')+(account().enabled?B('Suggest reply','suggest'):'') +B('Thread','xThread')+B('Pin','xPin')+'</div>'+form('xWrite',choice('action',['Summarize thread','Translate','Extract actions','Simplify','Two reply options','Correct grammar','Rewrite'])+'<input name=language placeholder="Target language">','Ask AI','row')+'<div id=summary style="white-space:pre-wrap"></div>'+(account().enabled?form('draft',choice('mode',['Reply','Reply all','Forward'])+'<input name=recipient placeholder="Address for forwarding only"><textarea name=text rows=6 required placeholder="Write a reply"></textarea>','Save draft'):'<p class=dim>Drafts disabled in Accounts.</p>')
 renderBody(m,m.formatted?'formatted':'plain')
 el.scrollTop=0
 el.scrollIntoView({block:'start'})
}
function help(){
 let articles=[
 ['Chat actions','Copy and Like apply to one answer. Expand Sources, then use the down arrow beside an email to ask about that exact message, create a task, or confirm a mailbox change. A proposed reply stays in chat until you review and save a draft. Nothing sends automatically.'],
 ['Search and refine','Use Advanced search to combine filters, or type Show internship emails from 2024, Only paid ones, Explain the second one, Compare these emails, or Before that. Dates entered in the form use your time zone. Search types use keywords and labels. Check the displayed Gmail query. More retrieves five more results.'],
 ['Mailbox overview','Ask Analyze my entire mailbox to process metadata in batches. Pause and Continue work while the scan is active. Open this chat after selecting your account again to continue. Counts include matching Spam and Trash where applicable. Full reports can use many API calls.'],
 ['Personality','Administrators can import an optional private JSON profile in Settings. Choose a mode, nickname, detail level and style sliders. These are preferences, not guarantees. General questions use no email context. Press Shift+Enter to add a line.'],
 ['Reading answers','Select a numbered citation to open its email. The summary highlights important amounts and codes. Ask for more detail when needed. Count includes indexed mail only. Status shows the remaining monitoring time when you asked.'],
 ['Provider priority','Settings → AI connections. Test & save each slot after reviewing terms. Migrated slots require renewed approval. Make first moves a saved connection ahead of the others. Slots are renumbered. Remove revokes future routing. Last active shows the most recent successful request in this server session. Status is based on actual requests, without polling.'],
 ['Public samples','Gemini and retained legacy services only process explicitly submitted public sample text. Save with consent, enter non-personal text, confirm and run. Never paste private mail. These slots cannot answer mailbox chat.'],
 ['Reader and performance','Select the attachment name to download or Preview text for supported documents. Image text requires Tesseract. Safe buttons, alignment and embedded images are preserved. Sender CSS and remote images are restricted. Recently read messages may stay in an encrypted memory cache for five minutes. Eco mode limits simultaneous scans.'],
 ['Historical chat','Start a scan. Type search before:2024/01/01 to list Gmail results without AI. Append a space, | and a question to analyze five excerpts at a time. Type more to continue. Numbered source buttons open the messages. Check important claims in the original.'],
 ['Message display','Open a message and choose Formatted or Plain text. Expand hides the message list. A− and A+ adjust text size. Embedded images may appear, while remote images, tracking requests, scripts and styling from senders are blocked. Use Original in Gmail for the exact original design.'],
 ['First AI connection','Settings → AI connections → Slot 1. Choose a free service and enter its token privately. Cloudflare also needs an account ID. Admin slots run in numerical order on failure. Members have one slot. Test uses synthetic text. Only approve external processing after reviewing privacy terms. Test & save enables AI. Leave automatic drafts off while testing.'],

 ['Recent activity','In Inbox select Recent searches to reuse or clear an indexed search. Cleanup lists recent archive, trash and restore actions. Tasks includes completed work. Histories expire after 30 days.'],
 ['Schedule','Build an enabled workflow. Check Scheduled or manual only to prevent it from running immediately on incoming messages. Select Schedule, pick a date in your profile time zone, then choose Once, Daily or Weekly. Due jobs wait until your mailbox is actively scanning. A job processes up to 25 older matches that this rule has not already handled. Remove cancels future work.'],
 ['Calendar','In Tasks choose any day to display its deadlines and prefill the task date. Edit changes the title or date. Check next 10 reads up to ten inbox bodies during your active scan. Verify all extracted dates.'],
 ['Usage and cleanup','Usage shows reported AI tokens and any operator-configured estimated costs. Cleanup estimates time from drafts and rule matches. A sender is flagged if at least 80% of three or more newsletters or promotions remain unread. Nothing is deleted automatically.'],
 ['MailOS 3.8 · Full mailbox scan','Use 🔎 Tools next to the message box. A full mailbox scan lists every available ID including Spam, Trash, Sent and Drafts. Set Personalize → Review limit to 0 for all messages. The reading stage uses your connection and local text analysis. A changing mailbox, inaccessible messages or a limit prevents verified status. Attachments, remote images and OCR are excluded.'],
 ['Combined local filters','Try full mailbox scan for (internship OR trainee) AND NOT unpaid AND after:2024-01-01. Use explicit AND between filters. Fields include from, to, subject, body, file, label, in, is, has, after, before and amount. Example: full mailbox scan for from:amazon AND amount:>=1000. Amounts are INR mentions, not proof of payment. Dates use mailbox time.'],
 ['Fast priority and purchases','Priority checks up to 25 recent candidates and shows a provisional result. Rank search important runs a wider review. Ask for last 10 purchases, monthly briefing, or summarize email 2. Search results can include mentions.'],
 ['MailOS 3.7 · Search tools','Use the Search tools menu for briefings and trackers. Reviews run in small batches while chat is open. Pause after a batch, reopen the same conversation and Resume, or Cancel. Reselect the mailbox if monitoring expires. Personalize sets optional local preferences and a review limit. A limit of zero allows all candidates.'],
 ['Search history and sorting','Try historical search internship, exhaustive search invoice, rank search paid internships, oldest first, newest first or sort by highest stipend. Results sort after collection. Historical reviews use metadata. Exhaustive reviews also read body text locally for Gmail candidates. Search history lists recent queries. Say save search, saved searches, run saved search 1 or remove saved search 1. Saved searches preserve original date bounds.'],
 ['Summaries','Type quick summary or standard summary for the selected email. Summarize #2 opens six choices, including custom fields. A direct DETAILS request still opens the full report. For a named email include its sender or subject. Only the selected excerpt goes to the approved provider with relevant metadata. Long emails can be abridged. Open the message to check details.'],
 ['Review limits','Priority review uses labels and metadata. Briefings and trackers read text locally and estimate categories, potential deadlines and relevance. Reply tracker checks selected requests for later sent mail in the same thread. No automatic replies. Priority results group repeated senders with identical subjects. Say show duplicates #1 to expand a group. Rankings, dates and INR stipend figures need verification.'],
 ['MailOS 3.6 · Navigate','Ask for your latest email, then say before that for older incoming mail. Next email retraces saved steps. These controls navigate incoming mail across the selected account. For a filtered list use more or ask about the second result. Recently means 30 days. Important mail combines Gmail flags with possible deadlines, academic, payment and security signals. Check the originals.'],
 ['Advanced chat search','Try search my whole mail for internship, then Only paid ones or more. Deep search internship includes related terms. Raw search from:example.com uses Gmail syntax. Search stipend above ₹10000 checks currency values in five candidates at a time. Search deadline before 2026-05-01 filters by received date. Use Extract deadlines for dates inside an email.'],
 ['Smart search and privacy','Smart search may send your search wording, topic and up to five subjects per page to your approved provider for keyword extraction, synonyms and ranking. Regular search and deep search use local rules and Gmail. Add a space, | and a question to request analysis of the results.'],
 ['Email actions','Use the arrow beside a source for Full details, Check security, Thread history or Find similar. Create task sets a dated reminder in the Tasks calendar. Open email to inspect attachments. Sender and subject matches may be unrelated. Always verify payment requests independently.'],
 ['Chat shortcuts','Ask for unread, latest, oldest, attachments, deadlines, starred or find followed by keywords. Ordinary search lists do not use AI. Gmail accounts use live search. Open a source, or confirm Star or Archive beside it. Reply draft is available on enabled accounts and requires review before saving.'],

 ['Conversations','Open a mailbox in chat. Use Conversations to save the current chat and start fresh. Resume automatically saves the current chat before switching. Rename, delete or export your own history. Entries expire after 30 days.'],
 ['Custom categories','In Settings enter one keyword=Category pair per line. Priority sender and subject lists accept comma-separated phrases. These preferences apply when indexing future messages. Set the dashboard layout and display time zone here too.'],
 ['Mailbox preferences','Choose the account first. Settings lets you change its display name, accent, reply style and optional AI instructions. A personal signature is appended when saving a draft.'],
 ['Explorer and bulk actions','Choose a mailbox. Expand filters for dates, sender, recipient, category, priority, size and type. Save reusable filters. Select messages or the current page and apply an action. Label creates a Gmail label on live mail. Category and Pin apply inside MailOS. Changes can affect real mail.'],
 ['Attachments','Filter by filename, select up to 20 files totalling 15 MB, then download a ZIP. Preview text, DOCX, PPTX, XLSX shared strings, images via Tesseract OCR or the first 12 PDF pages. AI summary shares text with your provider. Possible duplicates compare filenames and sizes only.'],
 ['Workflows','Set the scan interval per mailbox. Choose a template to prefill a workflow, then review its matches before enabling it. Use all or any conditions with one sender:, subject: or category: condition per line. Simulate on indexed history first. New rules run on incoming mail. Move to top changes order. Apply to history runs on up to 25 previously unprocessed matches at once.'],
 ['Reports','Begin a scan then enter a question. Each batch reads six indexed emails and passes excerpts and a rolling summary to AI. Refresh to see progress. Resume by selecting the same account after a timer expires. Results cover a snapshot of your index and can omit details.'],
 ['Insights and deadlines','Insights uses indexed mail only. Review incoming threads manually. Tasks → Extract dates finds likely deadlines in subjects and sample text. Verify dates, especially relative days. Done moves the task to recent completions for up to 30 days.'],
 ['Devices','Remember me stores a browser grant for seven days. Forget removes trust. Revoke ends a session. Log out everywhere removes both.'],

 ['Start here','Use Accounts → Add sample mailbox for a safe demo. Home combines recent messages. The mailbox selector filters Inbox, Rules, Drafts and Analytics. On phones swipe the bottom menu sideways for more pages.'],
 ['Connect Gmail','As administrator open Accounts → Set up Gmail. Follow the three steps and import your Google Web application JSON. After setup, each user chooses Connect Gmail and grants permission. If Google reports redirect_uri_mismatch, copy the exact URI from the setup panel into the same web client. For access_denied check Audience → Test users. Use Connect again if access expires. Disconnect removes local mail, drafts history, rules and chat for that mailbox. Revoke Google access separately in your Google account.'],
 ['Scan and switch','In '+bot()+', type hi or select an account. Only one account per user scans at a time. The 20-minute clock starts on selection. Switch stops the previous scan. After expiry, the next message brings back the picker. Scanning requires the host to stay awake.'],
 ['Search historical mail','A first scan indexes mail in pages. Large accounts need repeated sessions. Inbox searches indexed sender, recipient, subject, category and attachment names. All words must match. Use Next for older results. AI answers use up to five candidate messages and can miss results. Check the sources.'],
 ['Chat commands','Use switch, current, accounts, count, usage, status, clear, stop, help or new. Capitalization does not matter. Clear deletes selected chat history. Other chat messages expire after 30 days.'],
 ['AI keys and privacy','Settings → AI connections → choose an approved provider, enter your own key and test. Test & save uses a small synthetic request. A working test does not guarantee future quota. No provider listed means the host has not configured one. Questions, excerpts and recent context may go to the provider. Never include secrets.'],
 ['Automatic reply drafts','Accounts → Enable automatic drafts for each permitted account. During an active scan, a new inbox message with a question or reply request may generate a draft using your key. Rules are approximate. Newsletters and obvious automated senders are skipped. Earlier mail is not backfilled. Check Gmail Drafts before sending yourself. Disable drafts in Accounts to stop.'],
 ['Reply all or forward','Choose a message on an enabled account. Select Reply all to include indexed recipients or Forward to quote the message body to a typed address. Forwarding omits attachments. Review recipients in Gmail before sending.'],
 ['Read and organize','Open Inbox and choose a message. Read, star, archive or restore it. Trash changes the real Gmail mailbox after confirmation. Demo actions affect samples only. Attachments can be downloaded from the message.'],
 ['Compose and cleanup','Use Settings to choose a tone and signature. In Compose choose Write from instructions to get an AI suggestion. Compose saves a new unsent draft on an enabled account. Cleanup flags repeated subjects, promotions and large messages. Review each message manually before moving it to Trash.'],
 ['Search Gmail directly','Begin a scan. In Inbox enter a Gmail query like after:2025/01/01 has:attachment then choose Search Gmail. Results are paginated in groups of 20. Chat can also list five results per page without AI.'],
 ['Rules','Select a mailbox. In Rules add a phrase and an action. Matching ignores case and checks sender or subject for new inbox mail during scanning. Multiple matching rules run in order. Removing a rule does not undo past changes.'],
 ['Tasks and analytics','Under Tasks enter a title and date. Done moves the task to recent completions for up to 30 days. Analytics summarizes the latest 80 indexed messages in the selected mailbox. No push notifications are sent.'],
 ['Account and theme','Choose any theme under Settings. It follows your login. Change both password and keyword using your current password. The keyword ignores case. It is a secondary secret, not two-factor authentication. Log out everywhere revokes all your sessions.'],
 ['Troubleshooting','If the index stops growing, check the scan timer, free space, host connectivity and Google authorization. A failed API test may mean an invalid key, unavailable model or exhausted quota. AI features require a configured key.']
 ]
 if(S.admin)articles.push(['Administrator · Controls','Checked features are disabled. Limit each user’s indexed metadata size, monthly AI requests and reported token count. Future maintenance pauses scan workers. Battery and temperature controls require available sensor data. View usage and job history in Controls and Operations.'],['Administrator · Operations','Choose Eco for one worker or Balanced and Performance for two. Maintenance pauses background processing. Use 0 minutes to resume. Set daily logical AI request limits per profile. Retry applies during active scans only. Host measurements vary by device.'],['Administrator · Members','Admin → Create or reset a member. Share initial credentials privately. Ask the member to replace them immediately. Expand from 5 to 10 members if needed. Suspend blocks access. Delete permanently removes local member records, never their Gmail account.'],['Administrator · Operations','Pause all scans stops monitoring. Resume permits new sessions. The system assistant receives operational metrics only. AI slots are tried from first to last on failure. Approve each service before sending mail data.'],['Administrator · Backup','The host keeps three weekly encrypted settings snapshots. Download one under Admin. Restore using the original installation key. Snapshots include capacity, pause, themes, rules and tasks. Member preferences restore only if their password has not changed. They do not restore accounts, messages or credentials.'],['Administrator · Future bot','Select an admin mailbox and enable the status bridge. Store the displayed token privately. It is shown once. Choose status only unless you explicitly authorize chat and drafts. Revoke it to disable access. No WhatsApp messages are sent.'])
 return '<p class=dim>Help book · '+(S.admin?'Administrator edition':'Member edition')+'</p><input type=search id=filter placeholder="Find a feature, command or rule…"><br><br>'+articles.map(([title,text])=>'<details><summary>'+esc(title)+'</summary><p>'+esc(text)+'</p></details>').join('')
}
document.onkeydown=e=>{
 if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing&&e.target.matches('.chatBox textarea')){e.preventDefault();e.target.form.requestSubmit()}
 if(e.key==='Escape')document.querySelectorAll('.mailMenu:not([hidden])').forEach(menu=>{menu.hidden=true;menu.parentNode.querySelector('[data-act=mailMenu]').setAttribute('aria-expanded','false')})
}
document.oninput=e=>{
 if(e.target.type==='range')e.target.nextElementSibling.textContent=e.target.value
 if(e.target.matches('.chatBox textarea')){e.target.style.height='auto';e.target.style.height=e.target.scrollHeight+'px'}
 if(e.target.id==='filter')document.querySelectorAll('details').forEach(x=>{x.hidden=!x.textContent.toLowerCase().includes(e.target.value.toLowerCase());x.open=!!e.target.value&&!x.hidden})}
document.onchange=async e=>{
 let t=e.target
 if(t.name==='provider'){
 const f=t.form
 f.querySelector('.cfid').hidden=t.value!=='Cloudflare Workers AI'
 f.querySelector('.providerNote').innerHTML=providerNote(t.value)
 f.querySelector('.shareTerms').textContent=t.value==='Gemini'||!S.providers.includes(t.value)?'I approve public samples only.':'I approve sharing relevant mail, files, questions and chat context with this service, including fallback and enabled automatic drafts.'
 f.elements.key.value='';f.elements.account.value='';f.elements.consent.checked=false
 f.querySelector('.aiResult').textContent=''
 }
 if(t.id==='show')$('[name=pw]').type=t.checked?'text':'password'
 if(t.id==='mailbox'){filter={};kind='';startAt=0;A=t.value;offset=0;query='';label='';await go()}
 if(t.id==='restore'&&t.files[0]&&confirm('Restore platform settings?')){await api('restore',{text:await t.files[0].text()});await go()}
}
document.onclick=async e=>{
 let b=e.target.closest('[data-act]');if(!b)return
 let {act:k,x}=b.dataset
 b.disabled=true
 try{
 if(k==='sessionLike'){b.setAttribute('aria-pressed',String(b.getAttribute('aria-pressed')!=='true'));return}
 if(k==='like'){
  const r=await api('like',{turn:x})
  b.setAttribute('aria-pressed',String(r.liked));return
 }
 if(k==='jumpTools'){
  const menu=$('#tools38')
  if(menu){menu.open=true;menu.scrollIntoView({block:'start',behavior:'smooth'})}
  return
 }
 if(k==='profile37'){
  const box=$('#profile37'),a=A,opts=await api('reviewSettings')
  if(box&&box.isConnected&&a===A)box.innerHTML=profile37(opts)
  return
 }
 if(k==='cancelReview'){
  const box=b.closest('.progressBox'),a=A
  box.dataset.cancel='yes';box.dataset.running=''
  while(box.dataset.busy)await new Promise(r=>setTimeout(r,100))
  if(a!==A||!box.isConnected)return
  await api('cancelReview',{a,turn:x});await go(bot());return
 }
 if(k==='walk'){b.disabled=false;return walk(b.closest('.progressBox'))}
 if(k==='dropVoice'){if(confirm('Remove the local private profile?')){await api('voiceImport',{profile:null});await go()}return}
 if(k==='starter'&&x==='Full mailbox scan'&&!confirm('List the selected Gmail account including Spam and Trash and review text up to your saved limit? This may use substantial time and data. No AI provider is used.'))return
 if(k==='starter')return await talk({q:x})
 if(k==='mailMenu'){
  const menu=b.closest('.sourceItem').querySelector('.mailMenu'),show=menu.hidden
  document.querySelectorAll('.mailMenu').forEach(el=>el.hidden=true)
  document.querySelectorAll('[data-act=mailMenu]').forEach(el=>el.setAttribute('aria-expanded','false'))
  menu.hidden=!show;b.setAttribute('aria-expanded',String(show));return
 }
 if(k==='mailAction'){
  const item=b.closest('.sourceItem'),{turn,mid}=item.dataset
  const data={turn,id:mid,action:x}
  if(['Star','Unstar','Archive','Read','Unread','Create task'].includes(x)){
   if(x==='Create task'){data.due=prompt('Due date (YYYY-MM-DD)');if(!data.due)return}
   if(!confirm(x+' · '+account().email+' · '+item.dataset.subject+'?'))return
   data.confirmed=true
  }
  return await talk(data,'mailAction')
 }
 if(k==='saveProposed'){
  const text=prompt('Review your reply before saving an unsent draft',b.closest('.exchange').querySelector('[data-act=xCopy]').dataset.x)
  if(text?.trim()){await api('draft',{id:x,text});toast('Draft saved. Nothing was sent.')}
  return
 }


 if(k.startsWith('x'))return await moreClick(k,x,b)
 if(k==='page'){if(x!==page){filter={};startAt=0;kind=''}return await go(x)}
 if(k==='live'||k==='gmailPage')return await livePage(x||'first')
 if(k==='formatMail')return renderBody(selected.m,x)
 if(k==='fontStep'){const el=$('#messageBody');el.style.fontSize=Math.max(14,Math.min(26,parseFloat(getComputedStyle(el).fontSize)+Number(x)))+'px';return}
 if(k==='expandReader'){b.textContent=$('.split').classList.toggle('expanded')?'Show list':'Expand';return}
 if(k==='composeAI'){let promptText=prompt('Describe the email you want to draft');if(promptText){let target=b.form.elements.text;target.value=(await api(k,{prompt:promptText})).text}return}
 if(k==='export'){let items=await api('history');return saveFile(new Blob([JSON.stringify(items,null,2)]),'mailos-chat.json')}
 if(k==='open')return await openMail(x)
 if(k==='logout'||k==='revoke'){await api(k);location.reload();return}
 if(k==='copyUri'){try{await navigator.clipboard.writeText(S.redirect);toast('Redirect URI copied')}catch{prompt('Copy this address',S.redirect)}return}
 if(k==='connect'){
 if(!S.google){
 if(page!=='Accounts')await go('Accounts')
 let box=$('#oauthBox');if(box){box.open=true;box.scrollIntoView({block:'start'})}else toast('Your admin needs to finish Google setup.')
 return}
 location.href=(await api(k)).url;return}
 if(k==='demo'){A=(await api(k)).id;return await go()}
 if(k==='start'){await api(k,{a:x});A=x;return await go(bot())}
 if(k==='switch'){await api('stop');return await go()}
 if(k==='test'){let el=b.form.querySelector('.aiResult');el.textContent='Testing with a short sample…';try{await api(k,Object.fromEntries(new FormData(b.form)));el.textContent='Connection successful. No email was sent.';if(!b.form.elements.key.value)b.closest('details').querySelector('summary small').textContent='Connected'}catch(e){el.textContent=e.message}return}
 if(k==='backup')return saveFile(await api(k),'MailOS.mos')
 if(k==='previewFile'){
  const out=$('#filePreview'),item=selected
  out.hidden=false;out.textContent='Extracting text…'
  try{out.textContent=(await api('xFiles',{a:item.a,mode:'text',pairs:[[item.id,+x]]})).text||'No readable text found.'}catch(err){out.textContent=err.message}
  return
 }
 if(k==='download')return saveFile(await api(k,{id:selected.id,i:x}),selected.m.files[x].name)
 if(k==='bridge'){
 if(!confirm('Change access to the status bridge?'))return
 let result=await api(k,{value:!S.bridge,chat:!S.bridge&&confirm('Also allow access to mailbox chat and draft creation? Cancel for status only.')});await go();$('#bridge').textContent=result.token||'Disabled';return
 }
 if(k==='next'||k==='prev'){offset=Math.max(0,offset+(k==='next'?80:-80));return await go()}
 if(['delete','disconnect','clear','enable','pause','suspend','removeSlot'].includes(k)||x==='Trash'){
 if(!confirm(k==='enable'?'Change automatic draft permission? When enabled, eligible email text is sent to your AI provider.':'Confirm '+(x==='Trash'?'move to Gmail trash':k)+'? This may affect stored data.'))return
 }
 if(k==='summary'||k==='suggest'){
 let target=$(k==='summary'?'#summary':'textarea')
 let {text}=await api(k,{id:selected.id})
 if(k==='summary')target.textContent=text;else target.value=text
 return
 }
 if(k==='change'){await api(k,{id:selected.id,action:x});await go();return}
 await api(k,{a:['enable','disconnect','stop'].includes(k)?x:A,name:x,i:x,theme:x,value:k==='pause'?!S.metrics.pause:!S.accounts.find(y=>y.id===x)?.enabled})
 await go()
 }finally{b.disabled=false}
}
document.onsubmit=async e=>{
 e.preventDefault()
 let f=e.target,k=f.dataset.id,d=Object.fromEntries(new FormData(f)),btn=f.querySelector('.primary')
 btn.disabled=true
 try{
 if(k==='reviewSettings'){await api(k,{profile:d});toast('Search preferences saved');await go(bot());return}
 if(k==='voiceImport'){
   const file=f.elements.profile.files[0]
   if(!file||file.size>1048576)throw Error('Choose a private JSON profile up to 1 MiB.')
   let profile
   try{profile=JSON.parse(await file.text())}catch{throw Error('Invalid profile JSON.')}
   await api(k,{profile});await go();toast('Private profile installed');return
 }
 if(k==='voiceOptions'){await api(k,{options:d});await go();toast('Personality saved');return}
 if(k==='deepSearch'){
   const query=(await api('buildQuery',{filters:d})).query
   return talk({q:'search '+query+(d.ask?.trim()?' | '+d.ask.trim():'')})
 }


 if(k==='sampleAI'){let out=f.querySelector('output');out.textContent='Working…';try{out.textContent=(await api(k,d)).text}catch(err){out.textContent=err.message}return}
 if(k==='slot'){const el=f.querySelector('.aiResult');el.textContent='Testing provider…';try{await api(k,d);await go();toast('AI connection tested and saved')}catch(e){el.textContent=e.message}return}
 if(k==='googleSetup'){
 const err=$('#gerror')
 err.textContent=''
 try{
 let file=$('#gfile').files[0],web
 if(file){
 if(file.size>65536)throw Error('Select the small JSON file downloaded from Google Clients.')
 let obj
 try{obj=JSON.parse(await file.text())}catch{throw Error('Invalid JSON. Download a new web client file from Google.')}
 if(!obj?.web)throw Error('Choose a Web application client. Desktop app and service account files cannot be used.')
 web={client_id:obj.web.client_id,client_secret:obj.web.client_secret,redirect_uris:obj.web.redirect_uris||[]}
 }else{
 if(!d.cid.trim()||!d.cs.trim())throw Error('Choose a JSON file or enter both client fields.')
 web={client_id:d.cid.trim(),client_secret:d.cs.trim()}
 }
 await api('googleSetup',{web});f.reset();S.google=true
 location.href=(await api('connect')).url
 }catch(e){err.textContent=e.message}
 return
 }
 if(k.startsWith('x'))return await moreSubmit(k,d)
 if(['plan','global3','limits3','window','power3','editTask'].includes(k)){
 if(k==='plan'&&!confirm('Run this rule on matching history during active scans?'))return
 await api(k,d);toast('Saved');return await go()
 }
 if(k==='setup'||k==='login'){
 let r=await api(k,d)
 if(r.challenge){$('#challenge').innerHTML='<p>Additional verification required</p>'+I('word','Security keyword','password');return}
 $('#app').innerHTML='<div class=center><div>'+logo+'<h1>Welcome, '+esc(r.name==='DEVOURER'?'Admin':r.name)+'.</h1><p>Opening your workspace…</p></div></div>'
 await new Promise(resolve=>setTimeout(resolve,900));return await go('Home')
 }
 if(k==='chat'){
 let cmd=d.q.trim().toLowerCase()
 if(!(account()?.until>now())&&cmd!=='hi'){
  const r=await api('intro',{q:d.q})
  if(r.answer&&f.isConnected){$('#messages').insertAdjacentHTML('beforeend',bubble({q:d.q,answer:r.answer,refs:[]}).replace('data-act="like"','data-act="sessionLike"'));f.reset();$('#messages').lastElementChild.scrollIntoView({block:'end'});return}
 }
 if(cmd==='new'&&account()?.until>now())await api('xChats',{action:'new',title:new Date().toLocaleString()})
 if(['hi','switch','accounts','stop','new'].includes(cmd)||!(account()?.until>now())){
 if(account()?.until>now())await api('stop')
 return await go()
 }
 if(cmd==='clear'){if(confirm('Delete this mailbox chat history?'))await api('clear')}
 else return await talk(d)
 }else if(k==='system'){$('#system').textContent=(await api(k,d)).text;return}
 else if(k==='search'){await api('activity3',{kind:'search',q:d.q});offset=0;query=d.q;label=d.label==='All'?'':d.label}
 else if(k==='compose'){await api(k,d);return await go('Drafts')}
 else if(k==='draft'){await api(k,{id:selected.id,...d});return await go('Drafts')}
 else{await api(k==='member'?d.mode:k,d);toast(k==='slot'?'Connection successful · saved':'Saved')}
 await go()
 }finally{btn.disabled=false}
}
setInterval(()=>{let t=$('#clock');if(t){let n=Math.max(0,Math.ceil(t.dataset.end-now()));t.textContent=n?'Monitoring · '+Math.floor(n/60)+':'+String(n%60).padStart(2,'0'):'Monitoring ended · send a message to select again'}},500)
boot()
