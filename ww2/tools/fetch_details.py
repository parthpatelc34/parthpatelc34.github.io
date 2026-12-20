import json,subprocess,sys,urllib.parse,urllib.request,time
ids=sorted({x['b']['value'].rsplit('/',1)[1] for x in json.load(open('raw/ev.json'))['results']['bindings']})
props='P710 P1120 P1339 P1446 P4791 P1346 P17 P2348 P1132 P18 P729 P730 P746 P8047 P137 P31 P276 P131 P1082 P2096'.split()
out=[]
for i in range(0,len(ids),300):
    q='SELECT ?b ?p ?v ?vLabel WHERE { VALUES ?b {%s} VALUES ?p {%s} ?b ?p ?v . SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'%(' '.join('wd:'+x for x in ids[i:i+300]),' '.join('wdt:'+p for p in props))
    r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':q}).encode(),headers={'Accept':'application/sparql-results+json','User-Agent':'ww2-explorer/0.1'})
    for k in range(3):
        try: out+=json.load(urllib.request.urlopen(r,timeout=200))['results']['bindings'];break
        except Exception as e: print(e);time.sleep(5)
    print(i,len(out),file=sys.stderr)
json.dump(out,open('evx.json','w'))
