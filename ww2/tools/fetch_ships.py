import json,sys,urllib.parse,urllib.request,time
ids=sorted(json.load(open('raw/shipids.json')))
out=[]
for i in range(0,len(ids),250):
    q='''SELECT ?u ?uLabel ?uDescription ?p ?v ?vLabel ?art WHERE { VALUES ?u {%s}
 OPTIONAL { VALUES ?p {wdt:P137 wdt:P8047 wdt:P289 wdt:P729 wdt:P730 wdt:P625 wdt:P1449 wdt:P793 wdt:P18 wdt:P2067 wdt:P607} ?u ?p ?v . }
 OPTIONAL { ?art schema:about ?u; schema:isPartOf <https://en.wikipedia.org/> . }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''%' '.join('wd:'+x for x in ids[i:i+250])
    r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':q}).encode(),headers={'Accept':'application/sparql-results+json','User-Agent':'ww2-explorer/0.1'})
    for k in range(4):
        try: out+=json.load(urllib.request.urlopen(r,timeout=200))['results']['bindings'];break
        except Exception as e: print(e,file=sys.stderr);time.sleep(10)
    print(i,len(out),file=sys.stderr)
json.dump(out,open('raw/ships_wd_raw.json','w'))
