import json,sys,urllib.parse,urllib.request,time
ids=sorted(json.load(open('raw/unitids.json')))
out=[]
for i in range(0,len(ids),250):
    q='''SELECT ?u ?uLabel ?uDescription ?p ?v ?vLabel ?art WHERE { VALUES ?u {%s}
 OPTIONAL { VALUES ?p {wdt:P17 wdt:P241 wdt:P571 wdt:P576 wdt:P749 wdt:P4791 wdt:P607 wdt:P159 wdt:P18} ?u ?p ?v . }
 OPTIONAL { ?art schema:about ?u; schema:isPartOf <https://en.wikipedia.org/> . }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''%' '.join('wd:'+x for x in ids[i:i+250])
    r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':q}).encode(),headers={'Accept':'application/sparql-results+json','User-Agent':'ww2-explorer/0.1'})
    for k in range(4):
        try: out+=json.load(urllib.request.urlopen(r,timeout=200))['results']['bindings'];break
        except Exception as e: print(e,file=sys.stderr);time.sleep(10)
    print(i,len(out),file=sys.stderr)
json.dump(out,open('raw/units_raw.json','w'))
