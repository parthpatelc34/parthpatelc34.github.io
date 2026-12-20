"""Fetch WW2 gallantry-award recipients from Wikidata into the scratchpad raw dir.
usage: python3 tools/fetch_awards.py RAWDIR
Award QIDs were looked up by English Wikipedia sitelink and their labels checked by query."""
import json, sys, time, urllib.parse, urllib.request, os

# id, award QID(s) (grades share an id only when Wikidata splits classes), name, country, grade
AWARDS = [
    ('moh', ['Q203535'], 'Medal of Honor', 'USA', None),
    ('dsc', ['Q833376'], 'Distinguished Service Cross', 'USA', None),
    ('nc', ['Q833465'], 'Navy Cross', 'USA', None),
    ('vc', ['Q219578'], 'Victoria Cross', 'GBR', None),
    ('gc', ['Q1143510'], 'George Cross', 'GBR', None),
    ('hsu', ['Q178473'], 'Hero of the Soviet Union', 'SUN', None),
    ('rk', ['Q165558'], "Knight's Cross of the Iron Cross", 'DEU', 1),
    ('rke', ['Q3003469'], "Knight's Cross with Oak Leaves", 'DEU', 2),
    ('rks', ['Q3003477'], "Knight's Cross with Oak Leaves and Swords", 'DEU', 3),
    ('rkd', ['Q3003470'], "Knight's Cross with Oak Leaves, Swords and Diamonds", 'DEU', 4),
    ('mov', ['Q15042072'], 'Gold Medal of Military Valour', 'ITA', None),
    ('vm', ['Q944955', 'Q21877402', 'Q21877407', 'Q21877428', 'Q21877477', 'Q21877483'], 'Virtuti Militari', 'POL', None),
    ('gk', ['Q697797', 'Q64748830', 'Q64748831', 'Q64748845', 'Q64748851', 'Q64748854', 'Q64748855', 'Q64748857'], 'Order of the Golden Kite', 'JPN', None),
]

Q = '''SELECT ?p ?pLabel ?art ?aw ?d ?born ?ctry ?brLabel ?ww2 ?lat ?lon WHERE {
 VALUES ?aw { %s }
 ?p p:P166 ?st. ?st ps:P166 ?aw. ?p wdt:P31 wd:Q5.
 OPTIONAL { ?st pq:P585 ?d }
 OPTIONAL { ?st pq:P276/wdt:P625 ?co. BIND(geof:latitude(?co) AS ?lat) BIND(geof:longitude(?co) AS ?lon) }
 OPTIONAL { ?p wdt:P569 ?born }
 OPTIONAL { ?p wdt:P27 ?ctry }
 OPTIONAL { ?p wdt:P241 ?br }
 OPTIONAL { ?p wdt:P607 wd:Q362. BIND(1 AS ?ww2) }
 OPTIONAL { ?art schema:about ?p; schema:isPartOf <https://en.wikipedia.org/> }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''


def run(q):
    r = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q}).encode(),
                               headers={'Accept': 'application/sparql-results+json', 'User-Agent': 'ww2-explorer/0.1 (history site)'})
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(r, timeout=280))['results']['bindings']
        except Exception as e:
            print('retry', e, file=sys.stderr); time.sleep(10 + 10 * k)
    raise SystemExit('failed')


if __name__ == '__main__':
    raw = sys.argv[1]; os.makedirs(raw, exist_ok=True)
    for aid, qs, *_ in AWARDS:
        f = os.path.join(raw, aid + '.json')
        if os.path.exists(f): continue
        b = run(Q % ' '.join('wd:' + q for q in qs))
        json.dump(b, open(f, 'w')); print(aid, len(b)); time.sleep(3)
