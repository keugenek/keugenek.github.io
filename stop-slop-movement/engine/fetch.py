import csv,os,re,subprocess,concurrent.futures,sys,datetime,time,shutil,pathlib,json
from pathlib import Path
base=Path(os.environ.get('CLUB_CACHE','/tmp/club-git'));base.mkdir(exist_ok=True)
end=sys.argv[1] if len(sys.argv)>1 else str(datetime.date.today()-datetime.timedelta(1))
cut=str(datetime.date.fromisoformat(end)-datetime.timedelta(33))
repos={}
for x in csv.DictReader(open('dist/coverage.csv')):
 r=x['Repo'];repos[r]=max(repos.get(r,0),int(x['Net reduction scored'] or 0)+(50000 if x['Account class']=='Bot' else 0)+(10000 if x['Status']=='Scored' else 0))
def path(r):return base/r.replace('/','~')
if Path('extra.txt').exists():
 for r in open('extra.txt').read().split():repos.setdefault(r,1)
def fetch(r):
 if not re.fullmatch('[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+',r):return
 dest=path(r)
 if dest.exists():return
 tmp=Path(str(dest)+'.part')
 if shutil.disk_usage(base).free<650000000:return
 try:
  cmd=['git','-c','http.lowSpeedLimit=3000','-c','http.lowSpeedTime=15','clone','-q','--bare','--single-branch','--shallow-since='+cut,'--no-tags','https://github.com/'+r+'.git',str(tmp)]
  p=subprocess.Popen(cmd,env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_SSL_CAINFO=os.getenv('SSL_CERT_FILE','/etc/ssl/certs/ca-certificates.crt')),stderr=subprocess.PIPE,start_new_session=True)
  for _ in range(140):
   if p.poll()!=None:break
   if sum(f.stat().st_size for f in (tmp/'objects/pack').glob('*') if f.exists())>130000000:break
   time.sleep(.45)
  if p.poll()==None:os.killpg(p.pid,9);p.wait()
  if p.returncode==0:tmp.rename(dest);print('ok',r,flush=True)
  else:
   err=p.stderr.read().decode(errors='replace')[:150];print('skip',r,err,flush=True)
   if '429' in err:time.sleep(90)
 except Exception as e:print('error',r,str(e),flush=True)
 finally:
  if tmp.exists():shutil.rmtree(tmp,ignore_errors=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(fetch,sorted(repos,key=repos.get,reverse=True)))
