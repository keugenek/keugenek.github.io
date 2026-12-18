"""Resolve high-impact unknown merges and Git identities within public API limits."""
from scan import *
import urllib.request, urllib.error
cap=int(os.getenv('IDENTITY_BUDGET',40))
p=Path('confirmed.json')
known=json.loads(p.read_text()) if p.exists() else {}
known={k:v for k,v in known.items() if v[0]>=str(datetime.date.fromisoformat(end)-datetime.timedelta(29))}
batch=[x for f in results.iterdir() if f.is_file() and not f.name.endswith('.new') for x in json.loads(f.read_text())[3] if x[7] and x[9] in ('merge','git') and x[4] not in known and (x[2] or x[9]=='git')]
queue=[]
for days in (1,7,30):
 floor=str(datetime.date.fromisoformat(end)-datetime.timedelta(days-1))
 group=sorted([x for x in batch if x[3]>=floor],key=lambda x:-x[7])
 for x in group[:cap//3] if days!=30 else group:
  if x not in queue:queue.append(x)
  if len(queue)>=cap:break
for x in queue[:cap]:
 a,r,num,d,h,b,initial,v,t,how,title=x
 try:
  url='https://api.github.com/repos/'+r+('/pulls/'+num if num else '/commits/'+h)
  obj=json.load(urllib.request.urlopen(url,timeout=12))
  if num and obj.get('merge_commit_sha')!=h:continue
  user=obj.get('user' if num else 'author')
  if user and user.get('login'):
   name=user['login']
   known[h]=[d,name,int(user['type']=='Bot' or bool(re.search(r'(?:\[bot\]|[-_]bot)$',name,re.I))),'PR' if num else 'GitHub']
   p.write_text(json.dumps(known))
   print(r,num,name,v,flush=True)
 except urllib.error.HTTPError as e:
  if e.code in (403,429):break
 except Exception:pass
 time.sleep(1)
p.write_text(json.dumps(known))
