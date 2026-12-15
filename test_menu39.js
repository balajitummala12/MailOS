const fs=require('fs'),vm=require('vm'),assert=require('assert')
let dialog,closed,custom,generate,choices
const document={body:{append(el){dialog=el}},createElement(){
 closed={}
 custom={hidden:true,querySelector:k=>k==='button'?generate:{focus(){}},querySelectorAll:()=>[{value:'A'},{value:'H'}]}
 generate={}
 return {setAttribute(){},showModal(){},remove(){},close(){this.onclose()},
 querySelector:k=>k==='button'?closed:custom,
 querySelectorAll(){choices=Array.from(this.innerHTML.matchAll(/data-choice="([^"]+)"/g),m=>({dataset:{choice:m[1]}}));return choices}}
}}
const ctx={document,console,window:{},setInterval(){}}
vm.createContext(ctx)
vm.runInContext(fs.readFileSync('app.js','utf8').replace(/boot\(\)\s*$/,''),ctx)
;(async()=>{
 for(let i=0;i<6;i++){
  const promise=ctx.chooseSummary()
  assert.equal(choices.length,6)
  choices[i].onclick()
  if(i===5){assert.equal(custom.hidden,false);generate.onclick()}
  const r=await promise
  assert.equal(r.style,choices[i].dataset.choice)
  if(i===5)assert.equal(r.fields,'AH')
 }
 let p=ctx.chooseSummary();closed.onclick();assert.equal(await p,null)
 let html=ctx.answerHtml({mode:'Standard brief',answer:'**📌 Subject** · <img src=x>\n**👑 DEVOURER’s verdict** · Verify first.'})
 assert(!html.includes('<img'));assert(html.includes('verdict'));assert(html.includes('briefReport'))
 console.log('Six simulated dialog choices, custom fields, cancellation and escaped card output passed.')
})().catch(e=>{console.error(e);process.exitCode=1})
