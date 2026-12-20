"""Build data/units.json from raw/units_raw.json (Wikidata) + raw/unitids.json (types)."""
import json,os,sys,collections,urllib.parse
RAW=sys.argv[1] if len(sys.argv)>1 else '/private/tmp/claude-501/s/970517614885/scratchpad/raw'
types=json.load(open(os.path.join(RAW,'unitids.json')))
rows=json.load(open(os.path.join(RAW,'units_raw.json')))
P={'P17':'c','P241':'br','P571':'f','P576':'x','P749':'p','P4791':'cmd','P607':'war','P159':'hq','P18':'img'}
U={}
q=lambda s:s.rsplit('/',1)[1]
for r in rows:
    i=q(r['u']['value']); u=U.setdefault(i,{'id':i,'n':r['uLabel']['value'],'ty':types.get(i,[])})
    if 'uDescription' in r: u['d']=r['uDescription']['value']
    if 'art' in r: u['w']=urllib.parse.unquote(q(r['art']['value'])).replace('_',' ')
    if 'p' not in r: continue
    k=P[q(r['p']['value'])]; v=r['v']['value']; l=r.get('vLabel',{}).get('value',v)
    if k in('f','x'): u[k]=v[:4] if v[:1]!='-' else None; continue
    if k=='img': u[k]=urllib.parse.unquote(q(v)); continue
    if k=='p': u.setdefault('p',[]); e=[q(v),l]
    else: e=l
    s=u.setdefault(k,[])
    if e not in s: s.append(e)
out=[]
for u in U.values():
    if u['n']==u['id']: continue
    if 'war' in u: u['war']=[w for w in u['war'] if 'World War' in w or 'Front' in w or 'ampaign' in w or 'Battle' in w or 'Operation' in w][:40]
    out.append(u)
# children
kids=collections.defaultdict(list)
for u in out:
    for pid,_ in u.get('p',[]): kids[pid].append(u['id'])
for u in out:
    if u['id'] in kids: u['k']=kids[u['id']]
out.sort(key=lambda u:(-len(u.get('war',[])),u['n']))
json.dump(out,open(os.path.join(os.path.dirname(__file__),'..','data','units.json'),'w'),separators=(',',':'),ensure_ascii=False)
print(len(out),sum('w' in u for u in out),collections.Counter(c for u in out for c in u.get('c',[])[:1]).most_common(12))
