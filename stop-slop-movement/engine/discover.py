from fetch import *
import urllib.request
try:
 data=json.load(open(os.environ['SEARCH'])) if 'SEARCH' in os.environ else json.load(urllib.request.urlopen('https://api.github.com/search/issues?q=is%3Apr+is%3Amerged+is%3Apublic+merged%3A'+end+'&per_page=100',timeout=40))
 f=Path('public.json')
 known=json.loads(f.read_text()) if f.exists() else {}
 for x in data['items']:
  r=x['repository_url'].split('/repos/')[-1]
  if x.get('user') and re.fullmatch(r'[\w.-]+/[\w.-]+',r):known[r+'#'+str(x['number'])]=[end,x['user']['login'],x['user']['type']=='Bot']
 known={k:v for k,v in known.items() if v[0]>=cut}
 f.write_text(json.dumps(known))
 Path('extra.txt').write_text(''.join(r+'\n' for r in sorted({k.split('#')[0] for k in known})))
except Exception as e:print('Discovery unavailable',e)
