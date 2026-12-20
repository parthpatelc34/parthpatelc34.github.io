import csv, json, math, collections, sys
import sys; D=sys.argv[1].rstrip('/')+'/'
R=D+'raw/mullen/data/'
f=lambda x: float(x) if x not in ('',None) else None
def ssum(r,cols):
    v=[f(r[c]) for c in cols]
    return None if all(x is None for x in v) else int(sum(x or 0 for x in v))
spec={1790:('nhgis0013_ds1_1790_county.csv',['AAQ002'],['AAQ001'],['AAQ001','AAQ002','AAQ003']),
1800:('nhgis0013_ds2_1800_county.csv',['AAY002'],['AAY001'],None),
1810:('nhgis0013_ds3_1810_county.csv',['AA7002'],['AA7001'],None),
1820:('nhgis0013_ds4_1820_county.csv',['ABB003','ABB004'],['ABB005','ABB006'],['ABB00%d'%i for i in range(1,7)]),
1830:('nhgis0013_ds5_1830_county.csv',['ABO003','ABO004'],['ABO005','ABO006'],['ABO00%d'%i for i in range(1,7)]),
1840:('nhgis0013_ds7_1840_county.csv',['ACS003'],['ACS002'],['ACS001','ACS002','ACS003']),
1850:('nhgis0013_ds10_1850_county.csv',['AE6003'],['AE6002'],['AE6001','AE6002','AE6003']),
1860:('nhgis0016_ds14_1860_county.csv',['AH2005','AH2006'],['AH2003','AH2004'],None)}
ts={r['GISJOIN']:r for r in csv.DictReader(open(R+'nhgis0014_ts_county.csv',encoding='latin-1'))}
hold={r['GISJOIN']:r for r in csv.DictReader(open(R+'nhgis0013_ds13_1860_county.csv',encoding='latin-1'))}
counties={}
for y,(fn,sl,fb,tot) in spec.items():
    out={}
    for r in csv.DictReader(open(R+fn,encoding='latin-1')):
        g=r['GISJOIN']; t=None
        if tot: t=ssum(r,tot)
        if t is None and g in ts: t=f(ts[g]['A00AA%d'%y]); t=int(t) if t is not None else None
        if y==1860:
            t2=f(ts.get(g,{}).get('A00AA1860')); t=int(t2) if t2 is not None else None
        rec={'gisjoin':g,'name':r['COUNTY'],'state':r['STATE'],'total':t,'enslaved':ssum(r,sl),'free_black':ssum(r,fb),'agg':'multi-county' in r['COUNTY'] or 'multi-county' in r.get('AREANAME','')}
        if y==1860 and g in hold:
            h=hold[g]; rec['slaveholders']=f(h['AGT001']) and int(f(h['AGT001']))
        out[g]=rec
    counties[y]=out
json.dump({str(k):v for k,v in counties.items()},open(D+'raw_counties_tmp.json','w'))
# national check
for y,c in counties.items():
    a=[0,0,0]
    for r in c.values():
        if r['agg']: continue
        a[0]+=r['total'] or 0;a[1]+=r['enslaved'] or 0;a[2]+=r['free_black'] or 0
    print(y,a,sum(1 for r in c.values() if r['agg']))
