import json, math, csv
import sys; D=sys.argv[1].rstrip('/')+'/'
t=json.load(open(D+'raw/mullen/us.json'))
sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate']
arcs=[]
for a in t['arcs']:
    x=y=0;pts=[]
    for dx,dy in a:
        x+=dx;y+=dy;pts.append((x*sx+tx,y*sy+ty))
    arcs.append(pts)
r=math.radians
p0,p1=r(29.5),r(45.5);s0=math.sin(p0);n=(s0+math.sin(p1))/2;C=1+s0*(2*n-s0);rho0=math.sqrt(C)/n
def fwd(l,p):
    rho=math.sqrt(C-2*n*math.sin(p))/n;return rho*math.sin(l*n),rho0-rho*math.cos(l*n)
k=1000;cx,cy=fwd(r(-0.6),r(38.7));dX=423-k*cx;dY=240+k*cy
def inv(X,Y):
    px=(X-dX)/k;py=(dY-Y)/k;q=rho0-py
    l=math.atan2(px,q)/n;p=math.asin(max(-1,min(1,(C-(px*px+q*q)*n*n)/(2*n))))
    return [round(math.degrees(l)-96,3),round(math.degrees(p),3)]
def ring(ix):
    out=[]
    for i in ix:
        a=arcs[i] if i>=0 else arcs[~i][::-1]
        out.extend(a if not out else a[1:])
    o=[];
    for X,Y in out:
        c=inv(X,Y)
        if not o or o[-1]!=c:o.append(c)
    return o
def geom(g):
    if g['type']=='Polygon':return {'type':'Polygon','coordinates':[ring(rr) for rr in g['arcs']]}
    if g['type']=='MultiPolygon':return {'type':'MultiPolygon','coordinates':[[ring(rr) for rr in p] for p in g['arcs']]}
    return None
data=json.load(open(D+'raw_counties_tmp.json'))
for y in range(1790,1861,10):
    recs=data[str(y)];feats=[];miss=0
    for g in t['objects']['county_%d'%y]['geometries']:
        gm=geom(g)
        if not gm: continue
        rec=recs.get(g['id'])
        if rec is None: miss+=1
        p={'gisjoin':g['id'],'name':g['properties'].get('c'),'state':g['properties'].get('s'),
           'total':rec and rec['total'],'enslaved':rec and rec['enslaved'],'free_black':rec and rec['free_black']}
        if y==1860 and rec and 'slaveholders' in rec: p['slaveholders']=rec['slaveholders']
        feats.append({'type':'Feature','properties':p,'geometry':gm})
    json.dump({'type':'FeatureCollection','features':feats},open(D+'counties_%d.geojson'%y,'w'),separators=(',',':'))
    unmatched=[k for k in recs if k not in {g['id'] for g in t['objects']['county_%d'%y]['geometries']} and (recs[k]['enslaved'] or 0)>0]
    print(y,len(feats),'nodata',miss,'data-without-shape w/ enslaved',len(unmatched),sum(recs[k]['enslaved'] for k in unmatched),[recs[k]['name'] for k in unmatched][:6])
# sanity: Henrico VA 1860
for ft in json.load(open(D+'counties_1860.geojson'))['features']:
    if ft['properties']['name'] in('Henrico','Suffolk') : c=ft['geometry']['coordinates'];print(ft['properties'],c[0][0][:2] if ft['geometry']['type']=='Polygon' else c[0][0][0][:2])
