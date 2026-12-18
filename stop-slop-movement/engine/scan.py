import csv,sys,pathlib,os,re,subprocess,datetime,json,hashlib,ctypes,concurrent.futures,resource,time,shutil
from pathlib import Path
from fetch import path,repos,base,end
from durable import classify
results=base.parent/('snap-'+end)
results.mkdir(exist_ok=True)
stop=int(datetime.datetime.fromisoformat(end+'T00:00:00+00:00').timestamp())+86400
start=stop-30*86400
lib=ctypes.CDLL(str(base.parent/'lines.so'))
lib.addblob.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int]
lib.addblob.restype=lib.endcommit.restype=lib.reset.restype=None
prior={(x['Repo'].lower(),x['PR URL'].split('/')[-1]):(x['Author'],x['Account class']=='Bot') for x in csv.DictReader(open('dist/coverage.csv'))}
if Path("public.json").exists():
 for k,v in json.load(open("public.json")).items():prior[tuple(k.lower().split("#"))]=v[1:]
def author(r,subject,email,person,merge):
 m=re.search(r'^(?:Merge pull request |Merge PR )#(\d+)\b|\(#(\d+)\)\s*$',subject)
 pr=next(filter(None,m.groups())) if m else ''
 if (r.lower(),pr) in prior:
  login,bot=prior[r.lower(),pr];return login,int(bot),'PR',pr
 if merge:return '',2,'merge',pr
 hit=re.fullmatch(r'(?:[0-9]+\+)?([\w.-]+(?:\[bot\])?)@users.noreply.github.com',email,re.I)
 handle=hit[1] if hit else person
 if not handle or '@' in handle or not email:return '',2,'unknown',pr
 bot=bool(re.search(r'(?:\[bot\]|[-_]bot)$',handle,re.I) or handle.lower() in ('dependabot','github-actions','renovate','copilot-swe-agent','app/dependabot'))
 if hit:return handle,int(bot),'noreply',pr
 return re.sub(r'[^\w.\- \[\]]','',handle)[:42].strip()+' · '+hashlib.sha256(email.lower().encode()).hexdigest()[:8],int(bot),'git',pr
def scan(r):
 d=path(r); lib.reset()
 def git(*args):return subprocess.check_output(['git','-C',d,'--no-replace-objects',*args],stderr=subprocess.DEVNULL)
 tip=git('rev-parse','HEAD').decode().strip()
 raw=git('log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-abbrev','--raw','-z','--since-as-filter=@'+str(start),'--format=%x00!%H%x00%ct%x00%ae%x00%an%x00%s%x00%P','HEAD')
 batch=subprocess.Popen(['git','-C',d,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 def blob(oid,p,kind,sign):
  batch.stdin.write(oid+b'\n');batch.stdin.flush()
  line=batch.stdout.readline().split()
  if len(line)!=3 or line[1]!=b'blob':raise ValueError('Missing blob')
  n=int(line[2])
  if n>24000000:raise ValueError('Large source')
  block=batch.stdout.read(n)
  if batch.stdout.read(1)!=b'\n':raise ValueError('Short blob')
  if b'\0' in block[:4000]:return
  if re.search(br'(?i)@generated|code generated .*do not edit|automatically generated file',block[:600]):kind='generated'
  lang=p.lower().rsplit('.',1)[-1]
  lib.addblob(block,n,1 if kind=='active' else 2 if kind=='test' else 3,1 if lang in ('py','pyw','pyx') else 2 if lang=='sql' else 3 if lang in ('sh','bash','rb','r','pl') else 0,sign)
 out=[];total=0;computed=0
 try:
  for item in re.split(br'\x00!(?=[0-9a-f]{40,64}\x00[0-9]+\x00)',raw)[1:]:
   sha,tm,email,name,sub,parents,changes=item.split(b'\0',6)
   if not parents:continue
   fields=changes.lstrip(b'\n').split(b'\0')
   total+=int(int(tm)<stop)
   files=0
   for hdr,file in zip(fields[::2],fields[1::2]):
    if not hdr:continue
    p=os.fsdecode(file);kind=classify(p)
    if not kind:continue
    old,new,minus,plus,status=hdr.strip().split()
    if old[1:].startswith(b'100'):blob(minus,p,kind,-1)
    if new.startswith(b'100'):blob(plus,p,kind,1)
    files+=1
   if not files:continue
   v=(ctypes.c_longlong*7)();lib.endcommit(v)
   if int(tm)>=stop:continue
   computed+=1
   initial=min(v[0],v[3],v[5]) if v[2]>0 else 0
   if initial<=0:continue
   score=min(initial,v[4],v[6])
   title=sub.decode(errors='replace')
   who,b,how,pr=author(r,title,email.decode(errors='replace'),name.decode(errors='replace'),len(parents.split())>1)
   date=datetime.datetime.fromtimestamp(int(tm),datetime.timezone.utc).date().isoformat()
   out.append([who,r,pr,date,sha.decode(),b,initial,score,max(v[1],0),how, bool(re.search('dead[-_ ]+code',title,re.I))])
 finally:
  batch.stdin.close();batch.stdout.close();batch.wait()
 return [tip,total,computed,out]
def run(r):
 import signal
 def timeout(*args):raise TimeoutError()
 signal.signal(signal.SIGALRM,timeout);signal.alarm(210)
 try:
  resource.setrlimit(resource.RLIMIT_AS,(1550000000,1550000000))
  result=scan(r)
  target=results/path(r).name;tmp=target.with_suffix(target.suffix+'.new')
  tmp.write_text(json.dumps(result));tmp.rename(target)
  print('done',r,result[1],len(result[3]),flush=True)
 except Exception as e:print('fail',r,str(e)[:120],flush=True)
 finally:signal.alarm(0)
if __name__=='__main__':
 seen=set();idle=0
 with concurrent.futures.ProcessPoolExecutor(4) as pool:
  while idle<20:
   q=[r for r in repos if path(r).exists() and r not in seen and not (results/path(r).name).exists()]
   if not q:time.sleep(3);idle+=1;continue
   idle=0;seen.update(q);list(pool.map(run,q))
