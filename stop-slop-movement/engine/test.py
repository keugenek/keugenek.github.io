from scan import *
def series(*changes):
 lib.reset()
 report=[]
 for change in reversed(changes):
  for s,k,n in change:
   lib.addblob(s,len(s),k,1,n)
  v=(ctypes.c_longlong*7)();lib.endcommit(v)
  report.append(max(0,min(v[0],v[3],v[4],v[5],v[6])) if v[2]>0 else 0)
 return report[::-1]
code=b'call(a)\nreturn result\n'
rm=(code,1,-1);add=(code,1,1)
assert series([rm])==[2]
assert series([rm,add])==[0]
assert series([rm,(code,3,1)])==[0]
assert series([rm],[add])==[0,0]
assert series([rm],[add],[rm])==[0,0,2]
assert series([rm,rm],[add])==[2,0]
assert series([rm],[(b'other(b)\nreturn z\n',1,1)])==[0,0]
assert series([(b'# Comment\n\n',1,-1)])==[0]
assert series([(code,2,-1)])==[0]
assert series([rm],[(b'call(a)\n',1,1)])==[1,0]
assert classify('src/foo.test.ts')=='test'
assert classify('src/app.py')=='active'
print('12 checks passed')
