// DOM fixture for ranking logic. Run with Node 20+ in this directory.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
let fields={},html=fs.readFileSync('index.html','utf8')
for(let [,k] of html.matchAll(/id="(\w+)"/g)) fields[k]={value:'',innerHTML:'',showModal(){}}
let document={querySelectorAll(){return []},getElementById(k){return fields[k]}}
let context={document,location:{search:''},URL,URLSearchParams,Response,DecompressionStream,fetch:async file=>new Response(fs.readFileSync(file)),console}
vm.createContext(context)
vm.runInContext(fs.readFileSync('app.js','utf8'),context)
setImmediate(async()=>{
 let report=JSON.parse(fs.readFileSync('league.json'))
 let a=await context.audit()
 assert.equal(Object.keys(a.states).length,report.count)
 assert.equal(a.missing.length+report.count,report.attempted)
 assert.equal(new Set(a.rows.map(row=>row[4])).size,a.rows.length)
 for(let n of [1,7,30]){
  context.period(n)
  let d=report.periods[n]
  assert.equal(fields.boards.innerHTML.match(/<table>/g).length,3)
  let subset=a.rows.filter(x=>x[3]>=d.start)
  assert.equal(subset.reduce((t,x)=>t+x[7],0),d.score)
  for(let [j,board] of d.boards.entries()){
   assert(board.every((x,i)=>x[1]>0&&(!i||x[1]<=board[i-1][1])))
   if(!board.length)continue
   fields.evidence={}
   await context.detail(j,0)
   assert(fields.evidence.innerHTML.includes('/commit/'))
   let [who,val]=board[0]
   assert.equal(subset.filter(x=>j===2?x[1]===who:x[5]===j&&x[0].toLowerCase()===who.toLowerCase()).reduce((t,x)=>t+x[7],0),val)
  }
 }
 fields.query.value='unmatched%#';fields.query.oninput()
 assert.equal(fields.boards.innerHTML.match(/No matches/g).length,3)
 console.log('Verified all nine rankings, audit links, search and aggregate totals')
})
for(const topic of vm.runInContext('interests',context)){
 const {body,url}=context.invitation(topic)
 const u=new URL(url)
 assert.equal(u.origin+u.pathname,'https://github.com/keugenek/keugenek.github.io/issues/new')
 assert.equal(u.searchParams.get('body'),body)
 assert(u.searchParams.get('title').endsWith(topic))
}
assert.throws(()=>context.invitation('private/repository'))
for (const id of ['content','interest','preview','joinLink','joinBox','result','form','repo','feature','usage','spec','text','md','planJoin']) {
 fields[id]={value:'',focus(){},scrollIntoView(){}}
}
fields.interest.value='Review a cleanup plan'
context.joinCommunity()
assert(fields.preview.textContent.includes('review a cleanup plan'))
context.plan()
fields.repo.value='private/example'
fields.feature.value='SecretFeature'
fields.usage.value='Internal notes'
context.document.getElementById('form').onsubmit({preventDefault(){}})
context.joinCommunity(true)
fields.interest.value='Try Unrot It'
fields.interest.onchange()
assert(fields.text.value.includes('SecretFeature'))
assert(fields.preview.textContent.includes('try Unrot It'))
assert(!/private|SecretFeature|Internal/.test(decodeURIComponent(fields.joinLink.href)))
console.log('Verified invitation drafts and planner privacy')
