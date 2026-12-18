from fetch import *
import gzip,collections
from scan import results,prior
out=Path('..')
known=json.loads(Path("confirmed.json").read_text()) if Path("confirmed.json").exists() else {}
aliases=json.loads(Path("aliases.json").read_text()) if Path("aliases.json").exists() else {}
seen=set();states={};rows=[];missing=[]
for r in sorted(repos):
 f=results/path(r).name
 if not f.is_file():missing.append(r);continue
 tip,total,source,changes=json.loads(f.read_text())
 states[r]=[tip,total,source]
 for x in changes:
  assert x[1]==r and 0<=x[7]<=x[6] and re.fullmatch('[a-f0-9]{40,64}',x[4])
  if x[4] in seen:continue
  seen.add(x[4])
  claude=x[0]=='Claude · cd29c5ac'
  if (r.lower(),x[2]) in prior:
   login,b=prior[r.lower(),x[2]]
   x[0],x[5],x[9]=login,int(b),'PR'
  if x[9]=="git" and r+"|"+x[0] in aliases:x[0],x[5],x[9]=*aliases[r+"|"+x[0]][:2],"Git alias"
  if x[4] in known:x[0],x[5],x[9]=known[x[4]][1:]
  if claude and x[9] not in ('PR',):x[0],x[5],x[9]='Claude (Git)',1,'agent signature'
  if x[0].split(' · ')[0].lower() in ('gemini agent','github-actions','openai codex','claude code','cursor agent','copilot-swe-agent'):x[5]=1
  rows.append(x)
rows.sort(key=lambda x:(-x[7],x[4]))
if len(states)<len(repos)*.6 and not os.getenv('PREVIEW'):raise SystemExit('Coverage below 60%')
audit=dict(end=end,states=states,missing=missing,rows=rows)
def encode(x):return json.dumps(x,ensure_ascii=True,separators=(',',':')).encode()
(out/'audit.bin').write_bytes(gzip.compress(encode(audit),mtime=0))
report=dict(end=end,count=len(states),attempted=len(repos),commits=sum(v[1] for v in states.values()),periods={})
for n in [1,7,30]:
 start=str(datetime.date.fromisoformat(end)-datetime.timedelta(n-1))
 batch=[x for x in rows if start<=x[3]<=end]
 boards=[]
 for j in range(3):
  accounts={}
  for a,r,pr,d,h,b,k,v,t,how,title in batch:
   if v==0 or (j!=2 and j!=b):continue
   name=r if j==2 else a
   node=accounts.setdefault(name.lower(),[name,0,0,0])
   node[1]+=v;node[2]+=1;node[3]+=t
  boards.append(sorted(accounts.values(),key=lambda x:(-x[1],x[0].lower())))
 score=sum(x[7] for x in batch)
 assert sum(x[1] for x in boards[2])==score==sum(x[1] for board in boards[:2] for x in board)+sum(x[7] for x in batch if x[5]==2)
 print(n,score,[(b[:1],len(b)) for b in boards],flush=True)
 report['periods'][n]=dict(start=start,score=score,removed=sum(x[6] for x in batch),unassigned=sum(x[7] for x in batch if x[5]==2),changes=sum(x[7]>0 for x in batch),boards=boards)
(out/'league.json').write_bytes(encode(report))
