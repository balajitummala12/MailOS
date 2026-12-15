const fs=require('fs'),vm=require('vm'),assert=require('assert')
let nodes={'#app':{},'#content':{}}
let s={name:'DEVOURER',admin:true,accounts:[{id:'x',email:'campus@example.test',until:0,total:6}],providers:['Groq','OpenRouter','Gemini','Cloudflare Workers AI'],theme:'Matrix',metrics:{},rules:[],tasks:[],logs:[],slots:{0:'Groq',1:'OpenRouter'},routing:{active:'0',status:{0:'Connected'}},users:[]}
let responses={agenda:{rules:[],jobs:[],history:[]},meter:{policy:{mb:100},storage:0,usage:[]},control:{features:[],users:{},windows:[],jobs:[],queue:[],off:[],power:{}},efficiency:{stale:[],review:[],duplicates:[]},xAudit:{events:[]},xOps:{samples:[],policy:{},jobs:[],counts:[],audit:[]},xReadIdentity:{},xSessions:{sessions:[],trusted:[]},xExplore:{total:0,rows:[],saved:{}},xStats:{series:{},unanswered:[]},xRules:{rules:[],history:[],interval:60},xReport:{},xChats:{rows:[]}}
let ctx={console,window:{},document:{body:{},querySelector:k=>nodes[k]},setInterval(){},fetch:async (url,o)=>({ok:true,headers:{get:()=> 'application/json'},json:async()=>JSON.parse(o.body).op==='state'?s:responses[JSON.parse(o.body).op]||(JSON.parse(o.body).op==='stats'?{senders:[],months:[]}:[])})}
vm.createContext(ctx)
vm.runInContext(fs.readFileSync('app.js','utf8').replace(/boot\(\)\s*$/,''),ctx)
;(async()=>{
 for(let admin of [true,false]){
 s.admin=admin
 for(let p of ['Home','Inbox','Drafts','Compose','Cleanup','Tasks','Rules','Analytics','Accounts','Settings','Help','Schedule','Usage','Devices','Explorer','Attachments','Reports','Insights','Workflows',admin?'Devourer':'Assistant',...(admin?['Admin','Operations','Controls']:[])]){
 await vm.runInContext("go('"+p+"')",ctx)
 assert(nodes['#content'].innerHTML.length>30,p)
 if(p==='Settings'){
  const html=nodes['#content'].innerHTML
  assert.equal((html.match(/data-id="slot"/g)||[]).length,admin?5:1)
  assert.equal(html.includes('Make first'),admin)
  assert(html.includes('console.groq.com/docs/quickstart'))
  assert(html.includes('Connected'))
  assert(html.includes('Gemini'))
 }
 if(p==='Accounts'){
  assert.equal(nodes['#content'].innerHTML.includes('id=gfile'),admin)
  assert(!nodes['#content'].innerHTML.includes('See Help →'))
 }
 const menu=nodes['#app'].innerHTML.split('</nav>')[0]
 assert.equal((menu.match(/data-act="page"/g)||[]).length,(menu.match(/class="ico"/g)||[]).length)
 if(p==='Help')assert.equal(nodes['#content'].innerHTML.includes('Administrator · Members'),admin)
 }
 }
 nodes['#messageBody']={replaceChildren(x){this.plain=x.textContent}}
 ctx.document.createElement=()=>({})
 ctx.document.querySelectorAll=()=>[]
 vm.runInContext("renderBody({formatted:'<p>Review</p>'})",ctx)
 assert.equal(nodes['#messageBody'].innerHTML,'<p>Review</p>')
 vm.runInContext("renderBody({body:'<sample>'},'plain')",ctx)
 assert.equal(nodes['#messageBody'].plain,'<sample>')
 ctx.reply={answer:'**₹50 cashback** [1]\n- Code `CCNEW50`\n- <example>',refs:[{id:'demo'}]}
 const rendered=vm.runInContext('answerHtml(reply)',ctx)
 for(const part of ['<strong>₹50 cashback</strong>','<code>CCNEW50</code>','<ul>','&lt;example&gt;','data-act="open"'])assert(rendered.includes(part),part)
 s.admin=true;s.accounts[0].until=Date.now()/1000+600
 const one={id:'1',ts:Math.floor(Date.now()/1000)-7300,subject:'Receipt <demo>',sender:'Test',received:'02 May · IST',category:'Finance',priority:'Normal',purpose:'Report payment',files:[]}
 responses.history=[{turn:2,msg:{q:'latest',answer:'Matches',refs:[one,{...one,id:'2'}],next:'n',query:'in:anywhere'}},{turn:1,msg:{q:'summary',answer:'Hello [1]',refs:[one],liked:true}}]
 await vm.runInContext("go('Devourer')",ctx)
 const chat=nodes['#content'].innerHTML
 for(const part of ['Sources (2)','2 hours ago','Open email','aria-label="Like response"','aria-label="Copy response"','aria-pressed="true"','class=mailMenu hidden','Advanced search','Next five','Check security','Thread history','Find similar','Create task','Receipt &lt;demo&gt;'])assert(chat.includes(part),part)
 assert(!chat.includes('Regenerate'))
 assert.equal((chat.match(/data-act="mailMenu"/g)||[]).length,3)
 ctx.single36={answer:'Safe',q:'before that',refs:[one],trail:['2']}
 const html36=vm.runInContext('focusedMail=single36; bubble(single36, "7")',ctx)
 for(const label of ['Older email','Newer email','Latest email'])assert(html36.includes(label),label)
 const report=vm.runInContext("bubble({q:'search in:anywhere -in:spam',query:'in:anywhere -in:spam',answer:'Working',scan:'review',progress:{reviewed:1,found:1}},'9')",ctx)
 assert(!report.includes('in:anywhere'))
 for(const label of ['Resume','Cancel','1 reviewed'])assert(report.includes(label),label)
 assert(vm.runInContext('reviewMenu()',ctx).includes('Weekly briefing'))
 assert(vm.runInContext('profile37({profile:{course:"<test>"}})',ctx).includes('&lt;test&gt;'))
 assert(chat.includes('jumpTools'))
 assert(chat.includes('Monthly briefing'))
 assert(chat.includes('Full mailbox scan'))
 const icons=vm.runInContext("Array.from({length:30},(_,i)=>replyIcon({answer:'Result',q:'Search now'},i)).filter(Boolean).length",ctx)
 assert.equal(icons,20)
 assert.equal(vm.runInContext("replyIcon({answer:'I was created by the MailOS contributors.',q:'Who made you?'},0)",ctx),'')
 assert.equal(vm.runInContext("replyIcon({answer:'Hello',mode:'Draft reply'},1)",ctx),'')
 assert(!vm.runInContext("tally({phase:'Reading',preview:'<img src=x>',listed:12,n:4},'review')",ctx).includes('<img'))
 for(const [category,tone] of [['Security','security'],['Career','career'],['Finance','finance'],['Shopping','shopping'],['Promotions','promo']]){
  ctx.example={labels:['UNREAD'],category,sender:'Sender',ts:0}
  assert(vm.runInContext('mailrow(example)',ctx).includes('data-tone="'+tone+'"'))
 }
 for(const theme of ['Nebula','Frost','Matrix','Inferno','Abyss']){
  s.theme=theme
  await vm.runInContext("go('Home')",ctx)
  assert(ctx.document.body.className.includes(theme))
  assert(nodes['#app'].innerHTML.includes('class=logoHalo'))
  assert(nodes['#content'].innerHTML.includes('class=metric'))
 }
 console.log('Both roles rendered all pages with simulated data')
})()

