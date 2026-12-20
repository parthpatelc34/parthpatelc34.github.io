import json,sys,urllib.parse,urllib.request,time
d=json.load(open('raw/u1.json'))['results']['bindings']
ids=sorted({x['u']['value'].rsplit('/',1)[1] for x in d if x['t']['value'].endswith('/Q5')})
AW='wd:Q155775 wd:Q131013 wd:Q155779 wd:Q170002 wd:Q215346 wd:Q160005 wd:Q659432 wd:Q1323209 wd:Q156478 wd:Q1323264 wd:Q1323211'
out=[]
for i in range(0,len(ids),300):
    q='''SELECT ?h ?hLabel ?hDescription ?sl ?born ?died ?ctryLabel ?img ?art ?rankLabel ?brLabel ?awLabel ?warLabel WHERE { VALUES ?h {%s}
 ?h wikibase:sitelinks ?sl . FILTER(?sl >= 6)
 OPTIONAL{?h wdt:P569 ?born} OPTIONAL{?h wdt:P570 ?died} OPTIONAL{?h wdt:P27 ?ctry} OPTIONAL{?h wdt:P18 ?img}
 OPTIONAL{?h wdt:P410 ?rank} OPTIONAL{?h wdt:P241 ?br} OPTIONAL{?h wdt:P166 ?aw . VALUES ?aw {%s}} OPTIONAL{?h wdt:P607 ?war}
 OPTIONAL{?art schema:about ?h; schema:isPartOf <https://en.wikipedia.org/>}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''%(' '.join('wd:'+x for x in ids[i:i+300]),AW)
    r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':q}).encode(),headers={'Accept':'application/sparql-results+json','User-Agent':'ww2-explorer/0.1'})
    for k in range(4):
        try: out+=json.load(urllib.request.urlopen(r,timeout=200))['results']['bindings'];break
        except Exception as e: print(e,file=sys.stderr);time.sleep(15)
    if i%6000==0: print(i,len(out),file=sys.stderr)
json.dump(out,open('raw/people2_raw.json','w'))
print('done',len(out))
