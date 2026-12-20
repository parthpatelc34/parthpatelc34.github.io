import json,collections
import sys; D=sys.argv[1].rstrip('/')+'/'
data=json.load(open(D+'raw_counties_tmp.json'))
AB={'Alabama':'AL','Arkansas':'AR','California':'CA','Connecticut':'CT','Delaware':'DE','District Of Columbia':'DC','Florida':'FL','Georgia':'GA','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS','Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','New Hampshire':'NH','New Jersey':'NJ','New York':'NY','North Carolina':'NC','Ohio':'OH','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC','Tennessee':'TN','Texas':'TX','Vermont':'VT','Virginia':'VA','Wisconsin':'WI','Nebraska':'NE','Nevada':'NV','Utah':'UT','Washington':'WA','New Mexico':'NM','Dakota':'DK','Colorado':'CO','Orleans':'LA','Northwest':'NWT','Mississippi Territory':'MS','Indiana Territory':'IN','Illinois Territory':'IL','Michigan Territory':'MI','Louisiana Territory':'MO','Missouri Territory':'MO','Arkansas Territory':'AR','Florida Territory':'FL','Iowa Territory':'IA','Wisconsin Territory':'WI','Minnesota Territory':'MN','Oregon Territory':'OR','Utah Territory':'UT','New Mexico Territory':'NM','Washington Territory':'WA','Kansas Territory':'KS','Nebraska Territory':'NE','Dakota Territory':'DK','Orleans Territory':'LA','Northwest Territory':'NWT','Colorado Territory':'CO','Nevada Territory':'NV'}
states={};unk=set()
for y in data:
    acc=collections.defaultdict(lambda:{'total':0,'enslaved':0,'free_black':0,'agg':{'total':0,'enslaved':0,'free_black':0},'names':set()})
    for r in data[y].values():
        a=acc[r['state']];a['names'].add(r['state'])
        tgt=a['agg'] if r['agg'] else a
        for k in('total','enslaved','free_black'): tgt[k]+=r[k] or 0
    for st,a in acc.items():
        ab=AB.get(st) or AB.get(st.replace(' Territory',''))
        if not ab: unk.add(st);ab=st
        rec={k:max(a[k],a['agg'][k]) for k in('total','enslaved','free_black')}
        rec['census_name']=st
        if 'Territory' in st: rec['territory']=True
        states.setdefault(ab,{'name':st.replace(' Territory','').replace('Of','of')})[y]=rec
# 1790 Virginia/Kentucky split from NHGIS KY-part reporting area
ky=data['1790']['G5109993'];va=states['VA']['1790']
states['KY']['1790'] if 'KY' in states and '1790' in states['KY'] else None
states.setdefault('KY',{'name':'Kentucky'})['1790']={'total':ky['total'],'enslaved':ky['enslaved'],'free_black':ky['free_black'],'census_name':'Virginia (Kentucky district)','note':'enumerated as part of Virginia'}
for k in('total','enslaved','free_black'): va[k]-=ky[k]
states.setdefault('TN',{'name':'Tennessee'})['1790']={'total':35691,'enslaved':3417,'free_black':361,'census_name':'Southwest Territory','territory':True,'note':'not in NHGIS county file; from 1790 census returns via Wikipedia'}
states['VT'].get('1790',{})['note']='enumerated in 1791'
for s in states.values():
    s['name']={'NWT':'Northwest Territory','DK':'Dakota'}.get(s['name'],s['name'])
years=[1790,1800,1810,1820,1830,1840,1850,1860]
for s in states.values():
    for y in years: s.setdefault(str(y),None)
nat={y:[sum((s[str(y)] or {}).get(k,0) for s in states.values()) for k in('total','enslaved','free_black')] for y in years}
src=[
 {'what':'County and state counts 1790-1860 (aggregated to state here)','cite':'Minnesota Population Center, National Historical Geographic Information System (NHGIS); extracts nhgis0013/0014/0016 as redistributed in Lincoln Mullen, "The Spread of U.S. Slavery, 1790-1860" (doi:10.5281/zenodo.9825)','url':'https://github.com/lmullen/slavery-map/tree/master/data'},
 {'what':'1790 Southwest Territory and Virginia/Kentucky check','cite':'Wikipedia, "1790 United States census" (citing U.S. Census Office, Return of the Whole Number of Persons...)','url':'https://en.wikipedia.org/wiki/1790_United_States_census'},
 {'what':'Official national totals used for cross-check','cite':'Wikipedia, "Slavery in the United States", Distribution of slaves table (U.S. census)','url':'https://en.wikipedia.org/wiki/Slavery_in_the_United_States#Distribution_of_slaves'}]
official={1790:(3929214,697681,59527),1800:(5308483,893602,108435),1810:(7239881,1191362,186446),1820:(9638453,1538022,233634),1830:(12860702,2009043,319599),1840:(17063353,2487355,386293),1850:(23191876,3204313,434495),1860:(31443321,3953760,488070)}
out={'src':src,'years':years,'fields':{'total':'total population','enslaved':'enslaved persons ("slave")','free_black':'free persons of color ("free colored"/"all other free persons"; in 1790-1810 may include some Native Americans)'},
 'national_check':{str(y):{'this_file':nat[y],'official':official[y]} for y in years},'states':states}
json.dump(out,open(D+'states_census.json','w'),indent=1)
print(unk)
for y in years: print(y,nat[y],official[y],[a-b for a,b in zip(nat[y],official[y])])
print(sorted(states))
for ab in('VA','KY','MA','SC','MS'): print(ab,{y:(states[ab][str(y)] or {}).get('enslaved') for y in years})
