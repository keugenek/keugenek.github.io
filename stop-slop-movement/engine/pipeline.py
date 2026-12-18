from fetch import *
from scan import results
import threading
def process(r):
 if not os.environ.get("CLUB_CACHE"):raise ValueError("Run refresh.sh in an isolated workspace")
 dest=path(r)
 if (results/dest.name).exists():return
 fetch(r)
 if not dest.exists():return
 try:
  with limit:subprocess.run([sys.executable,'-c','import scan,sys;scan.run(sys.argv[2])',end,r],timeout=225)
 except Exception as e:print('failed',r,e,flush=True)
 finally:shutil.rmtree(dest,ignore_errors=True)
limit=threading.Semaphore(4)
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('WORKERS',20))) as pool:
 list(pool.map(process,sorted(repos,key=lambda r:repos[r],reverse=True)))
