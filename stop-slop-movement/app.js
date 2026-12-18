const $=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-US'),esc=v=>String(v).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
function popup(html){$('content').innerHTML=html;if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0}
function save(s,file,type){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type}));a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
function plan(){
 popup('<h2>Plan a cleanup</h2><p>The proposed GitHub App would open reviewable PRs. This local planner drafts a checklist only. It never reads a repository or changes code.</p><form id="form"><label>Repository<input required id="repo" placeholder="owner/repo" pattern="[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"></label><label>File, symbol or feature<input required id="feature" placeholder="LegacyCheckout.calculateTax"></label><label>Evidence of usage, if known<input id="usage" placeholder="Call sites, logs, scheduled tasks"></label><label>Behaviour to preserve, if known<input id="spec" placeholder="Refund totals must include tax"></label><button class="btn">Generate review plan</button></form><div id="result"></div>')
 $('form').onsubmit=e=>{e.preventDefault();let val=k=>$(k).value.trim(),u=val('usage'),s=val('spec'),f=val('feature'),r=val('repo')
 let msg=['# Cleanup review • '+r+' / '+f,'','Usage: '+(u||'Unknown. Block removal until callers and owners are checked.'),'Expected behaviour: '+(s||'Unspecified. Ask the owner for examples before editing.'),'','- [ ] Trace imports, exports, reflection, feature flags, downstream clients and scheduled jobs.','- [ ] Confirm runtime coverage includes rare and seasonal paths. Silence alone is inconclusive.','- [ ] Specify inputs, outputs, failures, side effects and compatibility. Mark unknowns.','- [ ] Protect agreed behaviour with regression tests on the unchanged base.','- [ ] Remove only '+f+' in an isolated branch. Retain tests.','- [ ] Compare identical checks before and after. Document untested paths and rollback.','- [ ] Require maintainer approval before merging. Monitor for regressions.'].join('\n')
 $('result').innerHTML='<h3>'+(!s||!u?'Missing evidence · hold deletion':'Ready for human review')+'</h3><textarea aria-label="Review checklist" id="text"></textarea><button class="btn" id="md">Download Markdown ↓</button>';$('text').value=msg;$('md').onclick=()=>save($('text').value,'cleanup-review.md','text/markdown');$('result').scrollIntoView()}
}
let data,days=7,pages=[0,0,0],auditPromise
const labels=['Developers','Bots','Repositories'],current=()=>data.periods[days],key=x=>x.toLowerCase()
function period(n){
 if(!data)return
 days=n;pages=[0,0,0]
 document.querySelectorAll('[data-days]').forEach(b=>{let on=+b.dataset.days===n;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)})
 const d=current()
 impact(d.score)
 $('when').textContent=(n===1?data.end:d.start+' – '+data.end)+' UTC · '+n+(n===1?' day':' days')
 $('stats').innerHTML=[[d.score,'Retained LOC'],[d.changes,'Scoring changes'],[d.boards[2].length,'Scoring repos']].map(([x,l])=>'<div><b>'+fmt(x)+'</b><small>'+l+'</small></div>').join('')
 $('coverage').innerHTML='<b>Provisional · '+fmt(data.count)+' of '+fmt(data.attempted)+' repositories scanned.</b> '+fmt(d.removed-d.score)+' candidate LOC discounted for later additions. '+fmt(d.unassigned)+' LOC credited only to repositories where authorship was unclear. Review tests ↓ flags accompanying test-line reductions of at least 100 lines and 25% of the score. Git identities and bot labels are estimates. Select a row for commit evidence. <button onclick="rules()">How scoring works ↗</button> · <button onclick="coverage()">Coverage CSV ↓</button>'
 $('goal').textContent=fmt((d.boards[1][0]?.[1]||0)+1)+' Retained LOC would lead this period.'
 render()
}
function render(){
 if(!data)return
 $('boards').innerHTML=current().boards.map((board,j)=>{
 const matches=board.map((x,i)=>[...x,i]).filter(x=>key(x[0]).includes(key($('query').value.trim()))),p=pages[j],top=board[0]?.[1]||1
 return '<section class="board"><div class="row"><h2>'+labels[j]+'</h2><span class="mini">'+fmt(matches.length)+'</span></div><table><thead><tr><th>#</th><th>'+['Developer','Bot','Repository'][j]+'</th><th>Edits</th><th>Retained LOC</th></tr></thead><tbody>'+
 (matches.slice(p*10,p*10+10).map(([name,score,count,tests,i])=>'<tr onclick="detail('+j+','+i+')"><td><span class="badge">'+(i+1)+'</span></td><td><button>'+esc(name)+'</button>'+(tests>=Math.max(100,score/4)?'<br><small style="color:#964311;font-size:11px">Review tests ↓</small>':'')+'</td><td>'+fmt(count)+'</td><td><strong>'+fmt(score)+'</strong><div class="track"><i style="width:'+100*score/top+'%"></i></div></td></tr>').join('')||'<tr><td colspan="4">No matches</td></tr>')+'</tbody></table><div class="pages"><button '+(!p?'disabled':'')+' onclick="pages['+j+']--;render()">← Prev</button><span>'+ (p+1)+' / '+Math.max(1,Math.ceil(matches.length/10))+'</span><button '+((p+1)*10>=matches.length?'disabled':'')+' onclick="pages['+j+']++;render()">Next →</button></div></section>'
 }).join('')
}
function audit(){
 return auditPromise??=fetch('audit.bin').then(async r=>{
 const a=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).json()
 if(a.end!==data.end)throw Error('Reload to see the latest data')
 return a
 })
}
async function detail(j,i){
 const [name,score,count]=current().boards[j][i]
 popup('<h2>'+esc(name)+'</h2><b>'+fmt(score)+' Retained LOC · '+fmt(count)+' scoring changes</b><p><button class="btn" id="shareRank">Copy this score ↗</button></p><div id="evidence">Reading commits…</div>')
 let el=$('evidence')
 if($('shareRank'))$('shareRank').onclick=async e=>{
  const b=e.currentTarget,u=new URL(location.href)
  u.searchParams.set('days',days);u.searchParams.set('q',name)
  const msg=name+' shipped −'+fmt(score)+' lines that stayed gone. #'+(i+1)+' among '+labels[j].toLowerCase()+' in the Stop Slop sample · '+days+'d ending '+data.end+' UTC. '+u.href
  try{await navigator.clipboard.writeText(msg);b.textContent='Score copied'}catch{popup('<textarea readonly>'+esc(msg)+'</textarea>')}
 }
 try{
 let rows=(await audit()).rows.filter(x=>x[3]>=current().start&&(j===2?x[1]===name:x[5]===j&&key(x[0])===key(name)))
 let sum=k=>rows.reduce((a,x)=>a+x[k],0)
 el.innerHTML='<p>'+fmt(sum(6))+' candidate lines · '+fmt(sum(6)-sum(7))+' discounted. '+fmt(rows.filter(x=>x[8]).length)+' changes also reduced tests and merit review.</p>'+rows.map(([a,r,p,d,h,b,v,s,t,m])=>'<p><a target="_blank" rel="noopener" href="https://github.com/'+encodeURI(r)+'/commit/'+h+'">'+esc(r)+' / '+h.slice(0,8)+' ↗</a><br>'+d+' · '+esc(a||'Unassigned')+' · '+esc(m)+'<br>'+fmt(v)+' → <b>'+fmt(s)+' LOC</b>'+(t?' · review −'+fmt(t)+' test lines':'')+'</p>').join('')
 }catch{el.textContent='Unable to read the compressed audit. Refresh in a current browser.'}
}
function rules(){popup('<h2>What stayed gone?</h2><p>We scan first-parent changes on public default branches. Every title qualifies. Squashes, merges and direct pushes enter once, using commit time in UTC. A month means 30 completed days.</p><p>Count the net drop in production source lines with meaningful tokens. Ignore common generated files, vendor paths, test suites, blank lines and comments. Match code across recognised files with exact and identifier-masked fingerprints. Later matching additions reduce credit, even if another developer brings the code back.</p><p>We use the smallest surviving estimate. Recent removals have had less time to return. A later scan can lower their scores. Rewrites, generated code and bulk feature deletions can still mislead. This measures volume, never safety or individual productivity.</p><p>Where known, we use the PR author. Otherwise we use GitHub noreply handles or a Git author name with a short disambiguator. Bot names are inferred. Unresolved merges count only for repositories. The same commit SHA counts once across mirrors. Ties sort alphabetically.</p><p>The sample begins with repositories found through dead-code PRs and expands via an unfiltered public merge search. Size, history and time limits leave gaps. Rankings cover this sample only.</p>')}
function target(){
 if(!data)return
 popup('<h2>Race the leading bot</h2><p>Choose a bot to see the gap this period. A new bot starts at zero.</p><select id="bot"><option value="-1">New bot</option>'+current().boards[1].map(([a],i)=>'<option value="'+i+'">'+esc(a)+'</option>').join('')+'</select><p id="gap"></p><small>Retain behaviour, verify usage and preserve tests. There is no bonus for deleting a working feature.</small>')
 $('bot').onchange=()=>{$('gap').textContent=$('bot').value==='0'?'Already leading.':fmt((current().boards[1][0]?.[1]||0)+1-(current().boards[1][+$('bot').value]?.[1]||0))+' more Retained LOC to lead.'};$('bot').onchange()
}
function csv(rows,file){save(rows.map(r=>r.map(x=>'"'+String(x).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n'),file,'text/csv')}
function download(){if(data)csv([['Group','Rank','Name','Retained LOC','Scoring changes','Test line reductions','From UTC','Through UTC'],...current().boards.flatMap((b,j)=>b.map((r,i)=>[labels[j],i+1,...r,current().start,data.end]))],'stop-slop-'+days+'d-'+data.end+'.csv')}
async function coverage(){try{let a=await audit();csv([['Repository','Tip','30d changes','30d source changes'],...Object.entries(a.states).map(([r,v])=>[r,...v]),...a.missing.map(r=>[r,'Missing','',''])],'coverage-'+data.end+'.csv')}catch{popup('Could not load coverage. Please reload.')}}
async function share(b){let u=new URL(location.href);u.searchParams.set('days',days);u.searchParams.set('q',$('query').value);try{await navigator.clipboard.writeText(u.href);b.textContent='Link copied';setTimeout(()=>b.textContent='Copy results link',1800)}catch{popup('<input readonly value="'+esc(u.href)+'">')}}
$('query').oninput=()=>{pages=[0,0,0];render()}
document.querySelectorAll('[data-days]').forEach(b=>b.onclick=()=>period(+b.dataset.days))
fetch('league.json').then(r=>r.json()).then(x=>{data=x;let p=new URLSearchParams(location.search);$('query').value=p.get('q')||'';period([1,7,30].includes(+p.get('days'))?+p.get('days'):7)}).catch(()=>$('stats').textContent='Rankings unavailable. Please refresh.')
function estimate(){let [t,r,n,c]=[0,1,2,3].map(i=>Math.max(0,+$('c'+i).value)),a=t*r*n;$('estimate').textContent=fmt(Math.round(a))+' repeated input tokens per day · '+fmt(Math.round(a*(1-Math.min(c,100)/100)))+' uncached. Estimated exposure before replacement context.'}
for(let i=0;i<4;i++)$('c'+i).oninput=estimate
estimate()
const scenario=[['Tokens per LOC',10],['Equivalent reads / day',1],['Prefill tokens / s',5000],['Incremental IT watts',500],['Facility PUE',1.2],['Grid g CO₂e / kWh',400],['Water L / IT kWh',0.15],['Tokens saved / request',1024],['Concurrent requests',4],['KV KiB / token',128]]
$('assume').innerHTML=scenario.map(([label,v],i)=>'<label>'+label+'<input type="number" min="'+([2,4].includes(i)?1:0)+'" step="any" value="'+v+'" id="a'+i+'"></label>').join('')
function footprint(score,[t,r,s,w,p,g,l,h,b,k]){
 const tokens=score*t*r,it=tokens/Math.max(1,s)*w/3600000,e=it*Math.max(1,p)
 return [tokens,e,e*1000/24,it*l,e*g/1000,Math.min(tokens,h*Math.floor(b))*k/1024]
}
function impact(score){
 const params=scenario.map(([l,v],i)=>Math.max(0,+($('a'+i)?.value??v)))
 const [tokens,...values]=footprint(score,params)
 const f=x=>x.toLocaleString('en-US',{maximumSignificantDigits:3})
 $('impactcopy').textContent='If the '+fmt(score)+' lines removed in this period avoided '+f(params[1])+' equivalent uncached reads a day, agents would process '+f(tokens)+' fewer input tokens daily. '+(tokens?'Here’s what that could mean under the settings below.':'No avoided input means zero savings in this model.')
 $('metrics').innerHTML=['Electricity / day','Average power','Cooling water / day','Grid CO₂e / day','Peak KV cache'].map((l,i)=>'<div><b>'+f(values[i])+' '+['kWh','W','L','kg','MiB'][i]+'</b>'+l+'</div>').join('')
}
$('assume').oninput=()=>{if(data)impact(current().score)}
$('zero').onclick=()=>{$('a1').value=0;$('assume').oninput()}
$('reset').onclick=()=>{scenario.forEach(([,v],i)=>$('a'+i).value=v);$('assume').oninput()}
