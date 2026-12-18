from scan import *
import urllib.request,urllib.error
# Only bind a repo-local Git label to the account GitHub associates with an actual commit.
known=json.loads(Path('confirmed.json').read_text())
groups={}
for f in results.iterdir():
 if f.name.endswith('.new'):continue
 for x in json.loads(f.read_text())[3]:
  if x[9]!='git' or not x[7]:continue
  groups.setdefault((x[1],x[0]),[]).append(x)
p=Path('aliases.json')
old=json.loads(p.read_text()) if p.exists() else {}
aliases={r+'|'+a:old[r+'|'+a] for r,a in groups if r+'|'+a in old}
queue=sorted(groups.items(),key=lambda g:-sum(x[7] for x in g[1]))
budget=int(os.getenv('ALIAS_BUDGET',9))
for (r,a),xs in queue:
 if not budget:break
 k=r+'|'+a
 if k in aliases:continue
 x=max(xs,key=lambda x:x[7])
 try:
  budget-=1
  obj=json.load(urllib.request.urlopen('https://api.github.com/repos/'+r+'/commits/'+x[4],timeout=15))
  user=obj.get('author')
  if obj.get('sha')!=x[4] or not user:continue
  login=user['login']
  if any(known[y[4]][1].lower()!=login.lower() for y in xs if y[4] in known):continue
  aliases[k]=[login,int(user['type']=='Bot' or bool(re.search(r'(?:\[bot\]|[-_]bot)$',login,re.I))),x[4]]
  print(r,login,len(xs),flush=True)
 except urllib.error.HTTPError as e:
  if e.code in (403,429):break
 except Exception:pass
 time.sleep(1)
p.write_text(json.dumps(aliases))
