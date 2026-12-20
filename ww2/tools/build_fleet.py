"""Build data/fleet.json: warships and other vessels Wikidata ties to WWII."""
import json,os,sys,collections,urllib.parse,re
RAW=sys.argv[1] if len(sys.argv)>1 else '/private/tmp/claude-501/s/970517614885/scratchpad/raw'
types=json.load(open(os.path.join(RAW,'shipids.json'))); rows=json.load(open(os.path.join(RAW,'ships_wd_raw.json')))
P={'P137':'op','P8047':'fl','P289':'cl','P729':'a','P730':'b','P625':'xy','P1449':'nick','P793':'ev','P18':'img','P2067':'t','P607':'war'}
q=lambda s:s.rsplit('/',1)[1]; S={}
for r in rows:
    i=q(r['u']['value']); s=S.setdefault(i,{'id':i,'n':r['uLabel']['value'],'ty':types.get(i,[])})
    if 'uDescription' in r: s['d']=r['uDescription']['value']
    if 'art' in r: s['w']=urllib.parse.unquote(q(r['art']['value'])).replace('_',' ')
    if 'p' not in r: continue
    k=P[q(r['p']['value'])]; v=r['v']['value']; l=r.get('vLabel',{}).get('value',v)
    if k in('a','b'): s[k]=v[:10]; continue
    if k=='img': s[k]=urllib.parse.unquote(q(v)); continue
    if k=='t':
        try: s['t']=round(float(v))
        except: pass
        continue
    if k=='xy':
        m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',v)
        if m: s['lo'],s['la']=round(float(m.group(1)),3),round(float(m.group(2)),3)
        continue
    if k=='cl': s['cl']=l; s['cq']=q(v); continue
    L=s.setdefault(k,[])
    if l not in L: L.append(l)
ROLE=[('U-boat|submarine','Submarine'),('battleship|dreadnought|battlecruiser','Battleship'),('carrier','Aircraft carrier'),('cruiser','Cruiser'),('destroyer escort|frigate|corvette|sloop|kaibokan|escort|chaser|patrol','Escort'),('destroyer|torpedo boat','Destroyer'),('landing|attack transport|amphibious','Amphibious'),('minesweeper|minelayer|net','Mine warfare'),('cargo|liberty|tanker|steamship|liner|passenger|troopship|motor ship|merchant','Merchant'),]
out=[]
for s in S.values():
    if re.fullmatch(r'Q\d+',s['n']): continue
    t=' '.join(s['ty'])+' '+s['n']+' '+s.get('d','')
    s['r']=next((r for p,r in ROLE if re.search(p,t,re.I)),'Other')
    s.pop('ty',None)
    if 'war' in s: s['war']=[w for w in s['war'] if re.search('World War|Battle|Operation|Campaign|Raid|Attack|convoy',w,re.I)][:30]
    out.append(s)
out.sort(key=lambda s:s['n'])
json.dump(out,open(os.path.join(os.path.dirname(__file__),'..','data','fleet.json'),'w'),separators=(',',':'),ensure_ascii=False)
print(len(out),collections.Counter(s['r'] for s in out),sum('la' in s for s in out),collections.Counter((s.get('op') or s.get('fl') or ['?'])[0] for s in out).most_common(10))
