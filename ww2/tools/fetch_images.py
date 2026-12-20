"""Lead images (Wikipedia pageimages) for battles and events -> data/images.json {title: commons file name}."""
import json,urllib.request,urllib.parse,time,pathlib,sys
D=pathlib.Path(__file__).resolve().parent.parent/'data'; out=D/'images.json'
got=json.load(open(out)) if out.exists() else {}
T=set()
for f in ('battles.json','battles2.json'):
    for b in json.load(open(D/f)):
        if b.get('wiki'): T.add(urllib.parse.unquote(b['wiki'].split('/wiki/')[-1]).replace('_',' '))
ev=json.load(open(D/'events.json')); wi=ev['cols'].index('wiki'); ii=ev['cols'].index('img')
for r in ev['rows']:
    if r[wi] and not r[ii]: T.add(urllib.parse.unquote(r[wi].split('/wiki/')[-1]).replace('_',' '))
T=sorted(T-set(got)); print(len(T),'to fetch',flush=True)
for k in range(0,len(T),50):
    q=urllib.parse.urlencode({'action':'query','titles':'|'.join(T[k:k+50]),'redirects':1,'prop':'pageimages','piprop':'name','format':'json','formatversion':2})
    for a in range(6):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?'+q,headers={'User-Agent':'ww2-explorer/0.1'}),timeout=60));break
        except Exception as e: time.sleep(15*(a+1))
    else: continue
    red={r['to']:r['from'] for r in d['query'].get('redirects',[])}
    norm={r['to']:r['from'] for r in d['query'].get('normalized',[])}
    for p in d['query']['pages']:
        t=red.get(p['title'],p['title']); t=norm.get(t,t)
        got[t]=p.get('pageimage')
        if t!=p['title']: got[p['title']]=p.get('pageimage')
    json.dump(got,open(out,'w'),ensure_ascii=False); time.sleep(2)
print(len(got),sum(1 for v in got.values() if v))
