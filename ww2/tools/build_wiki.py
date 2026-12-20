#!/usr/bin/env python3
"""Build ww2/data/{events,ships,camps,chron,wpeople,sites}.json from the raw Wikidata and Wikipedia downloads.

Raw inputs (fetched by sparql.sh / fetch_wiki.py into RAW):
  items.json   grouped Wikidata items with coordinates linked to WWII (P361+/P607)
  ev2.json     Wikidata battles, operations, massacres... dated 1937-07..1945-09 with coordinates
  evx.json     extra properties per item (deaths P1120, participants, commanders, image...)
  camps.json   Nazi camps, ghettos, POW and internment camps
  people.json  people with P607 = WWII and >= 25 sitelinks
  extracts.json  Wikipedia lead paragraphs by article title (optional)
  wk/*.txt     wikitext of "List of shipwrecks in <Month> <Year>" and "Timeline of World War II (<Year>)"
"""
import json, re, sys, pathlib, collections, math, hashlib
RAW = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/s/970517614885/scratchpad/raw')
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data'
MON = 'January February March April May June July August September October November December'.split()
def J(n): return json.load(open(RAW / n))
def B(n): return J(n)['results']['bindings'] if isinstance(J(n), dict) else J(n)
def val(x, k): return x[k]['value'] if k in x else None
def coord(s):
    m = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', s or ''); return (round(float(m.group(2)), 3), round(float(m.group(1)), 3)) if m else (None, None)
def day(s): return s[:10] if s and re.match(r'^\d{4}-\d\d-\d\d', s) else None
EXT = J('extracts.json') if (RAW / 'extracts.json').exists() else {}
def extract(url, n=420):
    if not url: return None
    t = url.split('/wiki/')[-1]
    from urllib.parse import unquote
    x = EXT.get(unquote(t).replace('_', ' '))
    if not x: return None
    x = re.sub(r'\s+', ' ', x).strip()
    if len(x) > n: x = x[:n].rsplit('. ', 1)[0] + '.'
    return x

def theater(la, lo, d):
    if la is None: return 'H'
    y = d or '1940'
    if lo >= 98 and la >= 18 and la <= 54 and lo <= 135 and not (lo > 122 and la < 30) and not (lo > 129): return 'C'      # China, Manchuria, Korea
    if 68 <= lo < 101 and -10 <= la < 30: return 'B'                                     # Burma, India, Indian Ocean east
    if lo >= 98 or lo <= -120: return 'P'
    if 37 < lo < 98 and la < 42: return 'B' if lo > 60 else 'M'                          # Middle East -> M, Indian Ocean -> B
    if -20 <= lo <= 37 and 28 <= la <= 46.3 and not (lo < -6 and la > 36) and not (27 < lo and la > 40.5): return 'M'   # Med, N Africa, Italy, Balkans south
    if la < 28 and -20 <= lo <= 52: return 'M'                                           # East Africa, Sahara
    if -10 <= lo <= 60 and la >= 40:
        if lo >= 20 or (lo >= 14 and la >= 49 and y < '1940-04') : return 'E'               # Poland 1939, USSR, Finland, eastern Balkans
        if lo >= 13.5 and y >= '1944-07' and la < 55: return 'E' if lo >= 16 else 'W'
        return 'W'
    if lo < -10 and la > 0: return 'A'
    return 'H'

# ---------------- events ----------------
KMAP = [('massacre', 'M'), ('mass murder', 'M'), ('war crime', 'M'), ('Nazi roundup', 'M'), ('execution', 'M'), ('pogrom', 'M'), ('hostage', 'M'),
        ('naval', 'N'), ('convoy', 'N'), ('sinking', 'N'), ('siege', 'S'), ('airstrike', 'A'), ('aerial bombing', 'A'), ('bombardment', 'A'), ('air raid', 'A'), ('bomb', 'A'), ('dogfight', 'A'),
        ('uprising', 'U'), ('insurgency', 'U'), ('rebellion', 'U'), ('sabotage', 'U'), ('maquis', 'U'), ('riot', 'U'), ('resistance', 'U'),
        ('operation', 'O'), ('offensive', 'O'), ('campaign', 'O'), ('invasion', 'O'), ('landing', 'O'), ('amphibious', 'O'), ('raid', 'O'), ('expedition', 'O'), ('liberation', 'O'), ('occupation', 'O'),
        ('battle', 'B'), ('combat', 'B'), ('conflict', 'B'), ('attack', 'B')]
def kind(types, name):
    s = ' '.join(types).lower() + ' | ' + name.lower()
    for k, v in KMAP:
        if k in s: return v
    return 'X'
SKIP_T = re.compile(r'cemetery|memorial|museum|ship|submarine|U-boat|destroyer|cruiser|bunker|fort|airbase|airport|station|unit|base|building|monument|wreck|watercraft|casemate|battery|vessel|frigate|corvette|sloop|carrier|battleship|minesweeper|trawler|tanker|liner|steamship|boat|human|cemetery', re.I)
EVENT_T = re.compile(r'battle|operation|offensive|massacre|murder|siege|air|bomb|raid|campaign|invasion|landing|uprising|insurgency|rebellion|sabotage|combat|attack|conflict|convoy|crime|roundup|execution|liberation|occupation|expedition|incident|explosion|sinking|riot|hostage|pogrom|theater', re.I)
evx = collections.defaultdict(lambda: collections.defaultdict(list))
for x in B('evx.json'):
    q = x['b']['value'].rsplit('/', 1)[1]; p = x['p']['value'].rsplit('/', 1)[1]
    evx[q][p].append(val(x, 'vLabel') or val(x, 'v'))
items = {}
for r in J('items.json'):
    if not (r.get('start') or r.get('pt')): continue
    items[r['q']] = r
import os
for x in [y for f in ('ev2.json', 'ev3.json', 'ev4.json', 'ev5.json') if os.path.exists(RAW / f) for y in B(f)]:
    q = x['b']['value'].rsplit('/', 1)[1]
    r = items.setdefault(q, {'q': q, 'n': x['bLabel']['value'], 'types': [], 'partof': []})
    for k, kk in (('bDescription', 'bDescription'), ('coord', 'coord'), ('lcoord', 'lcoord'), ('start', 'start'), ('end', 'end'), ('pt', 'pt'), ('art', 'art')):
        if kk in x: r.setdefault(k, x[kk]['value'])
    if 'typeLabel' in x and x['typeLabel']['value'] not in r['types']: r['types'].append(x['typeLabel']['value'])
rows = []
for q, r in items.items():
    types = r.get('types', [])
    if types and not any(EVENT_T.search(t) for t in types) and any(SKIP_T.search(t) for t in types): continue
    if re.fullmatch(r'Q\d+', r['n']): continue
    s = day(r.get('start') or r.get('pt')); e = day(r.get('end')) or s
    if not s or s < '1937-07-01' or s > '1945-09-30': continue
    if e < s: e = s
    la, lo = coord(r.get('coord')); ap = None
    if la is None: la, lo = coord(r.get('lcoord')); ap = 1
    if la is None: continue
    # not part of WWII: Spanish Civil War, Arab revolt in Palestine
    if 36 < la < 44 and -10 < lo < 4 and s < '1939-04-02': continue
    if 29 < la < 34 and 34 < lo < 36 and s < '1939-09-01': continue
    if re.search(r'Spanish Civil War|Arab revolt|Arab Revolt', (r.get('bDescription') or '') + r['n']): continue
    dead = None
    for v in evx[q].get('P1120', []):
        try: v = float(v); dead = max(dead or 0, v)
        except: pass
    k = kind(types, r['n'])
    th = theater(la, lo, s)
    desc = extract(r.get('art')) or (r.get('bDescription') or '')
    camp = (r.get('partof') or [None])[0]
    rows.append([q, r['n'], s, e if e != s else None, la, lo, k, th, int(dead) if dead else None, r.get('art'), desc, camp, ap, (evx[q].get('P18') or [None])[0]])
rows.sort(key=lambda r: r[2])
cols = ['q', 'n', 's', 'e', 'la', 'lo', 'k', 'th', 'dead', 'wiki', 'desc', 'camp', 'ap', 'img']
json.dump({'cols': cols, 'rows': rows}, open(OUT / 'events.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('events', len(rows), collections.Counter(r[6] for r in rows), collections.Counter(r[7] for r in rows))

# ---------------- wikitext helpers ----------------
SHIPP = {'SS', 'MV', 'MS', 'HMS', 'USS', 'HMT', 'HMCS', 'HMAS', 'HMNZS', 'HMIS', 'HNLMS', 'HNoMS', 'HMSAS', 'SMS', 'RMS', 'USAT', 'USCGC', 'MT', 'SV', 'TS', 'HDMS', 'HSwMS', 'ORP', 'FS', 'NMS', 'TCG', 'ARA', 'HTMS', 'USNS', 'USC&GS', 'PS', 'HMY', 'GS', 'ST', 'MY', 'FV', 'RV', 'BRP', 'HMCS', 'RHN', 'HHMS', 'SC', 'DS', 'MFV', 'HMML', 'HMLST', 'HMMTB', 'ISS', 'IJN', 'HMNS', 'CS', 'PT', 'LCT', 'HSC', 'MSC', 'HMHS', 'USAHS', 'USAV', 'PC', 'ML'}
def tmpl(m):
    body = m.group(1); parts = [p.strip() for p in body.split('|')]; n = parts[0].strip(); nl = n.lower()
    pos = [p for p in parts[1:] if '=' not in p]
    if n in SHIPP or n.upper() in SHIPP:
        nm = pos[0] if pos else ''
        return nm if n in ('GS',) else (n + ' ' + nm).strip()
    if nl == 'ship': return ' '.join(pos[:2])
    if nl in ('grt', 'gross register tonnage'): return (pos[0] if pos else '') + ' GRT'
    if nl in ('flag', 'flagcountry', 'naval', 'navy', 'flagu', 'flagdeco', 'army', 'air force', 'flagicon'): return pos[0] if pos else ''
    if nl == 'convert': return ' '.join(pos[:2])
    if nl in ('coord',): return ''
    if nl in ('lang', 'transl', 'nihongo', 'nihongo2'): return pos[-1] if pos else ''
    if nl in ('nowrap', 'nobr', 'small', 'abbr', 'sic', 'sclass', 'sclass2', 'sclass-', 'ship prefix'): return pos[0] if pos else ''
    if re.fullmatch(r'[A-Z]{3}', n): return ''
    return ''
def clean(s):
    s = re.sub(r'<ref[^>]*/>', '', s); s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S); s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for _ in range(4): s = re.sub(r'\{\{([^{}]*)\}\}', tmpl, s)
    s = re.sub(r'\[\[(?:File|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s); s = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', s)
    s = re.sub(r"'{2,}", '', s); s = re.sub(r'<[^>]+>', '', s); s = re.sub(r'\(\s*\)', '', s); s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:])', r'\1', s)
    return s
def coords_of(s):
    for m in re.finditer(r'\{\{[Cc]oord\|([^}]*)\}\}', s):
        p = [x.strip() for x in m.group(1).split('|') if '=' not in x and x.strip()]
        try:
            if 'N' in p or 'S' in p:
                i = p.index('N') if 'N' in p else p.index('S'); la = sum(float(v) / 60 ** j for j, v in enumerate(p[:i])) * (1 if p[i] == 'N' else -1)
                rest = p[i + 1:]; k = rest.index('E') if 'E' in rest else rest.index('W'); lo = sum(float(v) / 60 ** j for j, v in enumerate(rest[:k])) * (1 if rest[k] == 'E' else -1)
            else: la, lo = float(p[0]), float(p[1])
            if -90 <= la <= 90 and -180 <= lo <= 180: return round(la, 3), round(lo, 3)
        except Exception: pass
    return None
PLACES = [l.split('|') for l in '''p|Scapa Flow|58.9|-3.1;p|Orkney|59.0|-2.9;p|Shetland|60.4|-1.2;p|Faroe|62.0|-6.8;p|Thames Estuary|51.5|1.0;p|Harwich|51.95|1.4;p|Dover|51.1|1.4;p|Dunkirk|51.08|2.35;p|Ostend|51.25|2.9;p|Calais|50.97|1.85;p|Boulogne|50.73|1.58;p|Le Havre|49.5|0.08;p|Cherbourg|49.65|-1.62;p|Brest|48.38|-4.5;p|Lorient|47.72|-3.37;p|Saint-Nazaire|47.27|-2.2;p|St. Nazaire|47.27|-2.2;p|La Pallice|46.16|-1.22;p|Bordeaux|44.85|-0.57;p|Portsmouth|50.8|-1.1;p|Plymouth|50.35|-4.15;p|Falmouth|50.15|-5.07;p|Land's End|50.07|-5.7;p|Lizard|49.96|-5.2;p|Isle of Wight|50.68|-1.3;p|Liverpool|53.45|-3.05;p|Belfast|54.62|-5.9;p|Clyde|55.9|-4.9;p|Firth of Forth|56.05|-3.0;p|Aberdeen|57.15|-2.05;p|Humber|53.6|0.1;p|Great Yarmouth|52.6|1.75;p|Cromer|52.93|1.3;p|Lowestoft|52.48|1.76;p|Hartlepool|54.69|-1.18;p|Tyne|55.0|-1.4;p|Flamborough Head|54.12|-0.08;p|Kinnaird Head|57.7|-2.0;p|Rotterdam|51.9|4.1;p|Hook of Holland|51.98|4.1;p|IJmuiden|52.46|4.6;p|Den Helder|52.96|4.76;p|Antwerp|51.25|4.3;p|Scheldt|51.4|3.7;p|Heligoland|54.18|7.88;p|Wilhelmshaven|53.52|8.15;p|Bremerhaven|53.55|8.57;p|Bremen|53.08|8.8;p|Hamburg|53.55|9.95;p|Cuxhaven|53.87|8.7;p|Kiel|54.35|10.15;p|Lübeck|53.95|10.85;p|Rostock|54.15|12.1;p|Swinemünde|53.92|14.25;p|Stettin|53.43|14.6;p|Gdynia|54.52|18.55;p|Danzig|54.4|18.67;p|Gotenhafen|54.52|18.55;p|Pillau|54.63|19.9;p|Königsberg|54.7|20.5;p|Memel|55.7|21.1;p|Libau|56.5|21.0;p|Riga|57.05|24.0;p|Tallinn|59.45|24.75;p|Reval|59.45|24.75;p|Kronstadt|60.0|29.75;p|Leningrad|59.95|30.3;p|Helsinki|60.15|24.95;p|Hanko|59.82|22.95;p|Copenhagen|55.7|12.6;p|Kattegat|57.0|11.3;p|Skagerrak|57.8|9.0;p|Oslofjord|59.4|10.6;p|Oslo|59.9|10.7;p|Kristiansand|58.13|8.0;p|Stavanger|58.97|5.7;p|Bergen|60.4|5.3;p|Trondheim|63.45|10.4;p|Narvik|68.43|17.4;p|Tromsø|69.65|18.95;p|Hammerfest|70.66|23.68;p|Kirkenes|69.72|30.05;p|Petsamo|69.55|31.1;p|Murmansk|68.97|33.05;p|Kola|69.2|33.4;p|Archangel|64.55|40.5;p|Arkhangelsk|64.55|40.5;p|White Sea|65.5|37.5;p|Novaya Zemlya|73.0|55.0;p|Spitsbergen|78.0|16.0;p|Bear Island|74.45|19.0;p|Jan Mayen|71.0|-8.3;p|Reykjavík|64.15|-21.95;p|Reykjavik|64.15|-21.95;p|Iceland|64.5|-18.0;p|Greenland|62.0|-45.0;p|Newfoundland|47.5|-52.7;p|St. John's|47.56|-52.7;p|Cape Race|46.65|-53.07;p|Halifax|44.6|-63.5;p|Nova Scotia|44.5|-63.0;p|Sable Island|43.95|-59.9;p|Gulf of Saint Lawrence|48.5|-62.0;p|Gulf of St. Lawrence|48.5|-62.0;p|Cape Cod|41.7|-69.95;p|Nantucket|41.25|-70.0;p|New York|40.5|-73.9;p|Delaware|38.8|-75.0;p|Chesapeake|37.0|-76.0;p|Cape Hatteras|35.25|-75.5;p|Cape Lookout|34.6|-76.5;p|Florida|27.0|-80.0;p|Key West|24.5|-81.8;p|Bahamas|25.0|-77.5;p|Cuba|21.5|-79.0;p|Havana|23.1|-82.4;p|Mississippi|29.0|-89.3;p|Galveston|29.2|-94.8;p|Yucatán|21.5|-87.0;p|Jamaica|18.0|-77.0;p|Haiti|19.0|-72.5;p|Puerto Rico|18.3|-66.5;p|Trinidad|10.5|-61.3;p|Curaçao|12.15|-69.0;p|Aruba|12.5|-70.0;p|Panama|9.2|-79.5;p|Venezuela|11.0|-66.0;p|Guiana|7.0|-57.0;p|Brazil|-5.0|-35.0;p|Recife|-8.05|-34.85;p|Bahia|-13.0|-38.5;p|Rio de Janeiro|-23.0|-43.2;p|Montevideo|-34.95|-56.2;p|River Plate|-35.1|-56.0;p|Río de la Plata|-35.1|-56.0;p|Falkland|-51.7|-59.0;p|Gibraltar|36.13|-5.35;p|Azores|38.5|-28.0;p|Madeira|32.7|-17.0;p|Canary Islands|28.3|-15.5;p|Cape Verde|16.0|-24.0;p|Dakar|14.7|-17.45;p|Freetown|8.48|-13.25;p|Lagos|6.4|3.4;p|Takoradi|4.9|-1.75;p|Ascension|-7.95|-14.37;p|St Helena|-15.95|-5.7;p|Saint Helena|-15.95|-5.7;p|Walvis Bay|-22.95|14.5;p|Cape Town|-33.9|18.4;p|Cape of Good Hope|-34.35|18.47;p|Port Elizabeth|-33.95|25.6;p|East London|-33.0|27.9;p|Durban|-29.87|31.05;p|Lourenço Marques|-25.97|32.57;p|Mozambique Channel|-18.0|41.0;p|Madagascar|-19.0|47.0;p|Diego Suarez|-12.27|49.3;p|Mombasa|-4.05|39.67;p|Zanzibar|-6.15|39.2;p|Aden|12.78|45.0;p|Gulf of Aden|12.5|47.0;p|Red Sea|20.0|38.5;p|Massawa|15.6|39.45;p|Suez|29.95|32.55;p|Port Said|31.27|32.3;p|Alexandria|31.2|29.9;p|Mersa Matruh|31.35|27.25;p|Sollum|31.55|25.15;p|Tobruk|32.08|23.97;p|Derna|32.77|22.64;p|Benghazi|32.12|20.07;p|Sirte|31.2|16.6;p|Tripoli|32.9|13.2;p|Lampedusa|35.5|12.6;p|Pantelleria|36.8|12.0;p|Kerkennah|34.7|11.2;p|Sfax|34.74|10.76;p|Sousse|35.83|10.64;p|Cape Bon|37.08|11.05;p|Bizerte|37.27|9.87;p|Tunis|36.8|10.18;p|Bône|36.9|7.77;p|Bougie|36.75|5.08;p|Algiers|36.77|3.06;p|Oran|35.7|-0.63;p|Mers-el-Kébir|35.73|-0.7;p|Casablanca|33.6|-7.62;p|Malta|35.9|14.45;p|Valletta|35.9|14.51;p|Sicily|37.5|14.0;p|Palermo|38.12|13.36;p|Messina|38.19|15.55;p|Strait of Messina|38.2|15.6;p|Augusta|37.22|15.22;p|Syracuse|37.07|15.29;p|Catania|37.5|15.1;p|Trapani|38.02|12.5;p|Marsala|37.8|12.43;p|Naples|40.84|14.25;p|Salerno|40.67|14.75;p|Anzio|41.45|12.62;p|Civitavecchia|42.1|11.79;p|Livorno|43.55|10.3;p|Leghorn|43.55|10.3;p|La Spezia|44.1|9.83;p|Genoa|44.4|8.93;p|Taranto|40.47|17.24;p|Brindisi|40.64|17.94;p|Bari|41.13|16.87;p|Ancona|43.62|13.5;p|Venice|45.43|12.33;p|Trieste|45.65|13.77;p|Pola|44.87|13.85;p|Fiume|45.33|14.44;p|Split|43.5|16.44;p|Dubrovnik|42.64|18.1;p|Durazzo|41.31|19.45;p|Valona|40.47|19.49;p|Corfu|39.62|19.92;p|Patras|38.25|21.73;p|Piraeus|37.94|23.64;p|Salamis|37.93|23.5;p|Crete|35.3|25.0;p|Suda Bay|35.48|24.15;p|Heraklion|35.34|25.13;p|Rhodes|36.43|28.22;p|Leros|37.15|26.85;p|Kos|36.85|27.25;p|Dodecanese|36.5|27.0;p|Salonika|40.62|22.95;p|Thessaloniki|40.62|22.95;p|Dardanelles|40.2|26.4;p|Istanbul|41.0|29.0;p|Bosphorus|41.1|29.05;p|Varna|43.2|27.95;p|Burgas|42.5|27.5;p|Constanța|44.17|28.65;p|Constanta|44.17|28.65;p|Sulina|45.15|29.65;p|Odessa|46.48|30.73;p|Sevastopol|44.6|33.52;p|Yalta|44.5|34.17;p|Feodosia|45.03|35.38;p|Kerch|45.35|36.48;p|Novorossiysk|44.72|37.77;p|Tuapse|44.1|39.07;p|Poti|42.15|41.67;p|Batumi|41.65|41.63;p|Sea of Azov|46.0|36.5;p|Mariupol|47.1|37.55;p|Beirut|33.9|35.5;p|Haifa|32.82|35.0;p|Famagusta|35.12|33.94;p|Cyprus|35.0|33.0;p|Toulon|43.1|5.93;p|Marseille|43.3|5.37;p|Marseilles|43.3|5.37;p|Corsica|42.0|9.0;p|Bastia|42.7|9.45;p|Sardinia|40.0|9.0;p|Cagliari|39.2|9.12;p|La Maddalena|41.22|9.4;p|Balearic|39.5|3.0;p|Barcelona|41.35|2.17;p|Cartagena|37.6|-0.98;p|Valencia|39.45|-0.32;p|Málaga|36.7|-4.42;p|Lisbon|38.7|-9.2;p|Cape St. Vincent|37.0|-9.0;p|Cape Finisterre|42.9|-9.3;p|Ferrol|43.48|-8.24;p|Bay of Biscay|45.5|-5.0;p|Persian Gulf|27.0|51.0;p|Abadan|30.35|48.3;p|Bandar Shahpur|30.43|49.08;p|Gulf of Oman|24.5|58.5;p|Karachi|24.8|66.97;p|Bombay|18.95|72.83;p|Goa|15.4|73.8;p|Cochin|9.95|76.25;p|Colombo|6.93|79.85;p|Trincomalee|8.57|81.23;p|Ceylon|7.5|81.0;p|Maldives|3.2|73.2;p|Madras|13.08|80.3;p|Vizagapatam|17.7|83.3;p|Calcutta|22.0|88.1;p|Chittagong|22.3|91.8;p|Akyab|20.14|92.9;p|Rangoon|16.75|96.2;p|Andaman|12.0|92.75;p|Port Blair|11.67|92.75;p|Nicobar|8.0|93.5;p|Penang|5.4|100.3;p|Malacca|2.2|102.25;p|Singapore|1.28|103.85;p|Kuantan|3.8|103.35;p|Kota Bharu|6.13|102.25;p|Songkhla|7.2|100.6;p|Bangkok|13.5|100.6;p|Gulf of Siam|10.0|102.0;p|Gulf of Thailand|10.0|102.0;p|Saigon|10.6|106.9;p|Cam Ranh|11.9|109.2;p|Haiphong|20.85|106.7;p|Tonkin|20.0|107.5;p|Hainan|19.2|110.0;p|Hong Kong|22.28|114.15;p|Canton|23.1|113.3;p|Amoy|24.45|118.1;p|Formosa|23.7|121.0;p|Taiwan|23.7|121.0;p|Takao|22.6|120.27;p|Keelung|25.13|121.74;p|Pescadores|23.57|119.57;p|Shanghai|31.23|121.5;p|Yangtze|31.5|121.0;p|Tsingtao|36.07|120.38;p|Dairen|38.92|121.62;p|Port Arthur|38.8|121.25;p|Yellow Sea|36.0|123.0;p|Bohai|38.5|120.0;p|Korea|36.0|128.0;p|Pusan|35.1|129.04;p|Fusan|35.1|129.04;p|Tsushima|34.4|129.3;p|Shimonoseki|33.95|130.95;p|Sasebo|33.15|129.7;p|Nagasaki|32.75|129.87;p|Kagoshima|31.58|130.55;p|Kyushu|32.5|131.0;p|Shikoku|33.5|133.5;p|Kure|34.24|132.55;p|Hiroshima|34.39|132.45;p|Inland Sea|34.2|133.0;p|Kobe|34.68|135.19;p|Osaka|34.65|135.4;p|Nagoya|35.05|136.85;p|Tokyo Bay|35.45|139.8;p|Yokosuka|35.28|139.67;p|Yokohama|35.44|139.64;p|Honshu|36.5|140.5;p|Hokkaido|43.0|142.5;p|Kurile|46.0|151.0;p|Paramushiro|50.3|155.8;p|Sakhalin|48.0|143.0;p|Vladivostok|43.1|131.9;p|Sea of Okhotsk|53.0|148.0;p|Kamchatka|53.0|158.7;p|Okinawa|26.5|127.9;p|Ryukyu|26.3|127.8;p|Kerama|26.2|127.3;p|Amami|28.3|129.4;p|Iwo Jima|24.78|141.32;p|Chichi Jima|27.07|142.2;p|Bonin|27.0|142.2;p|Marcus Island|24.3|154.0;p|Wake Island|19.3|166.6;p|Midway|28.2|-177.37;p|Pearl Harbor|21.35|-157.95;p|Hawaii|20.8|-157.0;p|Oahu|21.47|-158.0;p|Johnston|16.7|-169.5;p|Aleutian|52.0|-175.0;p|Kiska|51.98|177.5;p|Attu|52.9|173.2;p|Dutch Harbor|53.89|-166.54;p|Alaska|58.0|-145.0;p|Puget Sound|47.6|-122.5;p|San Francisco|37.8|-122.6;p|San Diego|32.7|-117.25;p|Los Angeles|33.7|-118.3;p|Cape Flattery|48.4|-124.75;p|Columbia River|46.25|-124.05;p|Guam|13.45|144.75;p|Saipan|15.18|145.75;p|Tinian|15.0|145.63;p|Marianas|16.0|145.7;p|Truk|7.42|151.78;p|Chuuk|7.42|151.78;p|Palau|7.5|134.5;p|Peleliu|7.0|134.25;p|Yap|9.53|138.13;p|Ponape|6.88|158.2;p|Kwajalein|9.1|167.35;p|Eniwetok|11.45|162.25;p|Enewetak|11.45|162.25;p|Majuro|7.1|171.2;p|Jaluit|5.92|169.6;p|Marshall Islands|9.0|168.0;p|Tarawa|1.42|173.0;p|Makin|3.07|172.8;p|Gilbert|1.0|173.0;p|Nauru|-0.53|166.93;p|Ocean Island|-0.86|169.53;p|Funafuti|-8.5|179.2;p|Samoa|-13.8|-172.0;p|Fiji|-17.8|178.0;p|New Caledonia|-21.5|165.5;p|Nouméa|-22.27|166.45;p|Espiritu Santo|-15.5|167.2;p|New Hebrides|-16.0|167.0;p|Guadalcanal|-9.5|160.0;p|Tulagi|-9.1|160.15;p|Savo|-9.13|159.8;p|Ironbottom Sound|-9.2|159.9;p|Florida Island|-9.0|160.2;p|New Georgia|-8.3|157.5;p|Kolombangara|-7.95|157.08;p|Vella Lavella|-7.7|156.65;p|Rendova|-8.4|157.3;p|Shortland|-7.05|155.85;p|Bougainville|-6.2|155.3;p|Buka|-5.4|154.67;p|Solomon Islands|-8.0|159.0;p|Solomon Sea|-7.0|153.0;p|Rabaul|-4.2|152.2;p|New Britain|-5.5|151.0;p|Kavieng|-2.58|150.8;p|New Ireland|-3.5|152.0;p|Admiralty Islands|-2.1|147.0;p|Manus|-2.05|147.3;p|Wewak|-3.55|143.65;p|Hollandia|-2.53|140.7;p|Aitape|-3.13|142.35;p|Madang|-5.22|145.8;p|Finschhafen|-6.6|147.85;p|Lae|-6.73|147.0;p|Salamaua|-7.05|147.05;p|Buna|-8.67|148.4;p|Gona|-8.63|148.25;p|Milne Bay|-10.35|150.5;p|Port Moresby|-9.48|147.15;p|New Guinea|-6.0|145.0;p|Bismarck Sea|-4.0|148.0;p|Coral Sea|-15.0|152.0;p|Torres Strait|-10.3|142.3;p|Darwin|-12.45|130.83;p|Broome|-17.95|122.23;p|Fremantle|-32.05|115.74;p|Sydney|-33.85|151.25;p|Newcastle, New South Wales|-32.93|151.78;p|Brisbane|-27.4|153.2;p|Townsville|-19.25|146.8;p|Tasman Sea|-38.0|158.0;p|Wellington|-41.3|174.8;p|Timor|-9.5|125.0;p|Kupang|-10.17|123.58;p|Koepang|-10.17|123.58;p|Ambon|-3.7|128.15;p|Amboina|-3.7|128.15;p|Halmahera|0.6|128.0;p|Morotai|2.3|128.4;p|Biak|-1.0|136.0;p|Noemfoor|-1.0|134.85;p|Sorong|-0.87|131.25;p|Celebes|-1.5|121.0;p|Makassar|-5.13|119.4;p|Menado|1.5|124.85;p|Kendari|-3.95|122.6;p|Balikpapan|-1.27|116.83;p|Tarakan|3.3|117.6;p|Borneo|0.5|114.0;p|Kuching|1.55|110.35;p|Miri|4.4|114.0;p|Brunei|4.9|114.9;p|Labuan|5.3|115.25;p|Sandakan|5.84|118.12;p|Banka|-2.2|106.0;p|Bangka|-2.2|106.0;p|Palembang|-2.98|104.75;p|Sumatra|0.0|101.0;p|Sunda Strait|-6.0|105.8;p|Batavia|-6.1|106.83;p|Tanjung Priok|-6.1|106.88;p|Surabaya|-7.2|112.73;p|Soerabaja|-7.2|112.73;p|Tjilatjap|-7.73|109.0;p|Bali|-8.4|115.2;p|Lombok|-8.6|116.3;p|Java|-7.5|110.0;p|Java Sea|-5.0|111.0;p|Flores|-8.6|121.0;p|Banda Sea|-6.0|127.0;p|Molucca|0.0|126.0;p|Makassar Strait|-2.0|118.0;p|Sulu|6.0|121.0;p|Mindanao|7.5|125.0;p|Davao|7.07|125.62;p|Zamboanga|6.9|122.08;p|Cebu|10.3|123.9;p|Leyte|11.0|124.9;p|Ormoc|11.0|124.6;p|Surigao|10.0|125.5;p|Samar|12.0|125.0;p|San Bernardino|12.55|124.3;p|Mindoro|13.0|121.0;p|Sibuyan Sea|12.8|122.5;p|Panay|11.0|122.5;p|Palawan|9.8|118.7;p|Manila|14.55|120.85;p|Corregidor|14.38|120.57;p|Subic Bay|14.8|120.25;p|Lingayen|16.2|120.2;p|Luzon|16.0|121.0;p|Cape Engaño|18.6|122.15;p|Philippines|12.0|123.0;p|Philippine Sea|20.0|130.0;p|South China Sea|14.0|114.0;p|East China Sea|30.0|125.0;p|Sea of Japan|39.5|134.0;p|Gulf of Mexico|25.0|-90.0;p|Caribbean|15.0|-75.0;p|Arctic Ocean|75.0|30.0;p|Barents Sea|72.5|35.0;p|Norwegian Sea|67.0|5.0;p|Denmark Strait|66.0|-27.0;p|Western Approaches|50.0|-12.0;p|North Channel|55.3|-5.8;p|Irish Sea|53.8|-5.0;p|Bristol Channel|51.3|-4.0;p|St George's Channel|52.0|-6.0;p|English Channel|50.2|-1.5;p|North Sea|55.0|3.0;p|Baltic Sea|56.0|18.0;p|Gulf of Finland|59.8|26.0;p|Gulf of Riga|57.5|23.5;p|Gulf of Bothnia|62.0|20.0;p|Black Sea|43.5|34.0;p|Aegean Sea|38.5|25.0;p|Adriatic|42.5|16.0;p|Ionian Sea|38.0|19.0;p|Tyrrhenian Sea|40.0|12.0;p|Ligurian Sea|43.5|9.0;p|Mediterranean|35.5|18.0;p|Indian Ocean|-10.0|75.0;p|Arabian Sea|15.0|63.0;p|Bay of Bengal|15.0|88.0;p|Pacific Ocean|20.0|-150.0;p|Atlantic Ocean|40.0|-35.0'''.split(';')]
PLACES = [(n, float(a), float(b)) for _, n, a, b in PLACES]
GENERIC = {'Atlantic Ocean', 'Pacific Ocean', 'Indian Ocean', 'Mediterranean', 'North Sea', 'Baltic Sea', 'Black Sea', 'Arctic Ocean', 'Caribbean', 'Gulf of Mexico', 'English Channel', 'Barents Sea', 'Norwegian Sea', 'South China Sea', 'East China Sea', 'Philippine Sea', 'Sea of Japan', 'Java Sea', 'Coral Sea', 'Solomon Sea', 'Bismarck Sea', 'Bay of Biscay', 'Aegean Sea', 'Adriatic', 'Ionian Sea', 'Tyrrhenian Sea', 'Arabian Sea', 'Bay of Bengal'}
def geoname(txt):
    best = None
    for n, la, lo in PLACES:
        i = txt.find(n)
        if i < 0: continue
        sc = (0 if n not in GENERIC else 1, i)
        if best is None or sc < best[0]: best = (sc, la, lo, n)
    return best
def jit(key, la, lo, r=.35):
    h = hashlib.md5(key.encode()).digest(); return round(la + (h[0] / 255 - .5) * r * 2, 3), round(lo + (h[1] / 255 - .5) * r * 2 / max(.3, math.cos(math.radians(la))), 3)
CNORM = {'Nazi Germany': 'Germany', 'Germany': 'Germany', 'Kingdom of Italy': 'Italy', 'Fascist Italy': 'Italy', 'Italy': 'Italy', 'Italian Social Republic': 'Italy', 'Empire of Japan': 'Japan', 'Japan': 'Japan', 'United Kingdom': 'United Kingdom', 'Soviet Union': 'Soviet Union', 'United States': 'United States', 'France': 'France', 'Vichy France': 'France (Vichy)', 'Free France': 'France (Free)', 'Netherlands': 'Netherlands', 'Norway': 'Norway', 'Greece': 'Greece', 'Kingdom of Greece': 'Greece', 'Sweden': 'Sweden', 'Denmark': 'Denmark', 'Finland': 'Finland', 'Canada': 'Canada', 'Australia': 'Australia', 'Panama': 'Panama', 'Belgium': 'Belgium', 'Poland': 'Poland', 'Second Polish Republic': 'Poland', 'Yugoslavia': 'Yugoslavia', 'Kingdom of Yugoslavia': 'Yugoslavia', 'Spain': 'Spain', 'Francoist Spain': 'Spain', 'Portugal': 'Portugal', 'Estado Novo (Portugal)': 'Portugal', 'Romania': 'Romania', 'Kingdom of Romania': 'Romania', 'Bulgaria': 'Bulgaria', 'Kingdom of Bulgaria': 'Bulgaria', 'Turkey': 'Turkey', 'Egypt': 'Egypt', 'Kingdom of Egypt': 'Egypt', 'Brazil': 'Brazil', 'Estado Novo (Brazil)': 'Brazil', 'Republic of China': 'China', 'Republic of China (1912–1949)': 'China', 'China': 'China', 'Manchukuo': 'Manchukuo', 'Thailand': 'Thailand', 'British India': 'India', 'India': 'India', 'Ireland': 'Ireland', 'Estonia': 'Estonia', 'Latvia': 'Latvia', 'Lithuania': 'Lithuania', 'Hungary': 'Hungary', 'Kingdom of Hungary': 'Hungary', 'Croatia': 'Croatia', 'Independent State of Croatia': 'Croatia', 'Iceland': 'Iceland', 'Argentina': 'Argentina', 'Mexico': 'Mexico', 'Philippines': 'Philippines', 'Commonwealth of the Philippines': 'Philippines', 'Dutch East Indies': 'Netherlands', 'Union of South Africa': 'South Africa', 'South Africa': 'South Africa', 'New Zealand': 'New Zealand', 'Honduras': 'Honduras', 'Uruguay': 'Uruguay', 'Chile': 'Chile', 'Venezuela': 'Venezuela', 'Colombia': 'Colombia', 'Cuba': 'Cuba', 'Hong Kong': 'United Kingdom', 'Straits Settlements': 'United Kingdom', 'Newfoundland': 'Newfoundland', 'Dominion of Newfoundland': 'Newfoundland', 'Burma': 'United Kingdom', 'Free City of Danzig': 'Danzig', 'Iran': 'Iran', 'Iraq': 'Iraq', 'Syria': 'Syria', 'Lebanon': 'Lebanon'}
AXISF = {'Germany', 'Italy', 'Japan', 'Romania', 'Bulgaria', 'Hungary', 'Finland', 'Croatia', 'Manchukuo', 'Thailand', 'France (Vichy)'}
def cause(d):
    d = d.lower()
    for k, c in (('kamikaze', 'K'), ('torpedo', 'T'), ('mine', 'M'), ('bombed', 'B'), ('aircraft', 'B'), ('air attack', 'B'), ('air raid', 'B'), ('dive bomb', 'B'), ('shelled', 'G'), ('gunfire', 'G'), ('scuttled', 'S'), ('captured', 'C'), ('seized', 'C'), ('ran aground', 'W'), ('aground', 'W'), ('collided', 'W'), ('collision', 'W'), ('foundered', 'W'), ('wrecked', 'W'), ('storm', 'W'), ('fire', 'F'), ('explo', 'F'), ('sunk', 'O'), ('sank', 'O')):
        if k in d: return c
    return 'O'
NUMW = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
NUMW.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'a hundred': 100, 'one hundred': 100})
def num(s):
    s = s.lower().replace(',', '').strip()
    if s.isdigit(): return int(s)
    if s in NUMW: return NUMW[s]
    m = re.fullmatch(r'(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(\w+)', s)
    if m and m.group(2) in NUMW: return NUMW[m.group(1)] + NUMW[m.group(2)]
    return None
NUMRX = r'(\d[\d,]*|[a-z]+(?:-[a-z]+)?)'
def deaths(d):
    m = re.search(r'loss of all (?:' + NUMRX + r' )?(?:of )?(?:her|his|the|its|their)?\s*' + NUMRX + r'? ?(?:crew|people|men|passengers|hands|aboard|on board|persons)', d)
    if m: return num(m.group(1) or m.group(2) or '') or None
    m = re.search(r'loss of ' + NUMRX + r' (?:of (?:her|the|its|his|their) ' + NUMRX + r'|crew|lives|people|men|passengers|persons|sailors|of)', d)
    if m: return num(m.group(1))
    m = re.search(r'(?:killing|killed) ' + NUMRX + r' ', d)
    if m: return num(m.group(1))
    return None
ATK = re.compile(r'\bby (?:the )?(?:German |Italian |Japanese |Soviet |American |British |Royal Navy |Dutch |Free French |Polish |Finnish |Vichy French )?(?:submarine |U-boat |destroyer |cruiser |aircraft of |motor torpedo boats? )?((?:U|I|RO|Ro)-\d{1,4}|(?:HMS|USS|HNLMS|ORP|HMAS|HMCS|IJN) [A-Z][\w\-]+(?: [A-Z][\w\-]+)?|[A-Z][a-z]+ (?:\d+|[IVX]+)(?=[ ,.(])|\w+ aircraft|Luftwaffe|Regia Aeronautica|Fleet Air Arm|Royal Air Force|United States Army Air Forces|Kampfgeschwader \d+)')
ATK2 = re.compile(r'\bby (?:the )?(?:German|Italian|Japanese|Soviet|Vichy French|French) (?:battleships?|battlecruisers?|heavy cruiser|light cruiser|cruiser|auxiliary cruiser|destroyers?|torpedo boats?|raider|commerce raider|pocket battleship|S-boats?|E-boats?) ([A-Z][a-zä-ü]+(?: [A-Z][a-zä-ü]+)?)')
NOTATK = re.compile(r'(rescued|picked up|towed|taken in tow|escorted|scuttled|repatriated|captured and|salvaged|refloated|accompanied|survivors were \w+)\s*(?:\w+ ){0,3}$', re.I)
def attacker(d):
    best = None
    for rx in (ATK2, ATK):
        for m in rx.finditer(d):
            if NOTATK.search(d[max(0, m.start() - 40):m.start()]): continue
            if best is None or m.start() < best[0]: best = (m.start(), m.group(1))
            break
    return best[1] if best else None
STYPE = re.compile(r'^(?:World War II: )?(?:The |A )?(?:[\d,]+ GRT )?([a-z][a-z\- ]{2,40}?)(?: \(|,| was| on | struck| ran| sank| foundered| collided| caught| had| exploded| broke| capsized| is| in | of )')
ships = []; nwar = 0
for f in sorted((RAW / 'wk').glob('List_of_shipwrecks_in_*.txt')):
    m = re.match(r'List_of_shipwrecks_in_(\w+)_(\d{4})', f.stem); mi = MON.index(m.group(1)) + 1; yr = int(m.group(2))
    txt = f.read_text(); d = None
    for part in re.split(r'\n(?===)', txt):
        h = re.match(r'==\s*(\d{1,2}) \w+\s*==', part); dd = int(h.group(1)) if h else None
        if not h and not re.match(r'==\s*Unknown date', part): continue
        for it in re.finditer(r'\{\{shipwreck list item(.*?)\n\}\}', part, flags=re.S):
            body = it.group(1)
            sm = re.search(r'\|\s*ship\s*=(.*?)\n\|', body, re.S); fm = re.search(r'\|\s*flag\s*=(.*?)\n\|', body, re.S); dm = re.search(r'\|\s*desc\s*=(.*)', body, re.S)
            if not (sm and dm): continue
            rawd = dm.group(1)
            name = clean(sm.group(1)); flag = clean(fm.group(1)) if fm else ''
            desc = clean(rawd)
            if not re.search(r'World War|Second World War', desc[:40]) and not re.search(r'U-\d|torpedo|bomb|mine|scuttled|kamikaze|shelled|aircraft', desc, re.I): continue
            desc = re.sub(r'^World War II: ', '', desc)
            nwar += 1
            cc = coords_of(rawd); ap = 0
            if not cc:
                g = geoname(desc)
                if g: cc = jit(name + str(dd), g[1], g[2], .25 if g[3] not in GENERIC else 1.2); ap = 1 if g[3] not in GENERIC else 2
            grt = re.search(r'([\d,]{2,9}) GRT', desc); grt = int(grt.group(1).replace(',', '')) if grt else None
            fl = CNORM.get(flag.split('|')[0].strip(), flag.strip())
            ty = STYPE.search(desc); ty = ty.group(1).strip() if ty else None
            dat = f'{yr}-{mi:02d}-{dd:02d}' if dd else f'{yr}-{mi:02d}-15'
            la, lo = (cc if cc else (None, None))
            ships.append([dat, name, fl, la, lo, ap, grt, cause(desc), attacker(desc), deaths(desc), desc[:420], ty, 'X' if fl in AXISF else 'N' if fl in ('Sweden', 'Spain', 'Portugal', 'Ireland', 'Turkey', 'Switzerland', 'Argentina') else 'A', theater(la, lo, dat) if la is not None else 'A', 0 if dd else 1])
ships.sort(key=lambda r: r[0])
json.dump({'cols': ['d', 'n', 'f', 'la', 'lo', 'ap', 'grt', 'c', 'by', 'dead', 'desc', 'ty', 'sd', 'th', 'dp'], 'rows': ships}, open(OUT / 'ships.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('ships', len(ships), 'located', sum(1 for s in ships if s[3] is not None), 'exact', sum(1 for s in ships if s[5] == 0 and s[3] is not None), collections.Counter(s[7] for s in ships))

# ---------------- chronology ----------------
chron = []
for f in sorted((RAW / 'wk').glob('Timeline_of_World_War_II_*.txt')):
    yr = int(re.search(r'\((\d{4})\)', f.name).group(1)); mo = None; dd = None
    for line in f.read_text().split('\n'):
        h = re.match(r'^==+\s*([A-Za-z]+)', line)
        if h:
            mo = MON.index(h.group(1)) + 1 if h.group(1) in MON else None; dd = None
            if h.group(1) in ('See', 'Notes', 'References', 'Footnotes', 'Bibliography', 'Further', 'External'): break
            continue
        if not mo: continue
        m = re.match(r'^:+\s*(?:<br\s*/?>)?\s*(\d{1,2})\s*:\s*(.*)', line) or re.match(r'^\*+\s*(\d{1,2})\s*:\s*(.*)', line)
        if m: dd = int(m.group(1)); t = m.group(2)
        else:
            m2 = re.match(r'^\*\s*(\d{1,2}) [A-Z][a-z]+\s*$', line) or re.match(r"^\*\s*'''(\d{1,2})[^']*'''\s*$", line)
            if m2: dd = int(m2.group(1)); continue
            m3 = re.match(r'^(?:::+|\*\*+|:)\s*(.*)', line)
            if not (m3 and dd): continue
            t = m3.group(1)
        t = clean(t)
        if len(t) < 12 or not dd: continue
        try: chron.append([f'{yr}-{mo:02d}-{dd:02d}', t[:400]])
        except Exception: pass
# Wikipedia's month-by-month pages ("June 1942"): every dated war-related entry
WARW = re.compile(r'war|army|armies|navy|naval|fleet|division|corps|regiment|brigade|battalion|troops|forces|offensive|attack|invad|invasion|occup|bomb|raid|air ?force|Luftwaffe|RAF|USAAF|submarine|U-boat|torpedo|sunk|sank|convoy|battle|siege|front|surrender|armistice|treaty|pact|declar|Hitler|Mussolini|Churchill|Roosevelt|Stalin|Chiang|Tojo|Hirohito|Nazi|Wehrmacht|SS |Gestapo|Jew|ghetto|camp|deport|massacre|execut|partisan|resistance|guerrilla|Allied|Axis|Soviet|Red Army|Japanese|German|Italian|landing|parachut|captur|liberat|evacuat|retreat|advance|encircl|garrison|airfield|warship|destroyer|cruiser|battleship|carrier|kamikaze|atomic|radar|Enigma|ration|conscript|mobiliz', re.I)
MSKIP = re.compile(r"^'''(Born|Died)|^(Born|Died):", re.I)
seen = {(c[0], c[1][:50].lower()) for c in chron}; nm = 0
for f in sorted((RAW / 'months').glob('*.txt')):
    mo_name, yr = f.stem.split('_'); mo = MON.index(mo_name) + 1; dd = None
    for line in f.read_text().split('\n'):
        h = re.match(r'^==\s*\[*([A-Za-z]+) (\d{1,2})\]*', line)
        if h: dd = int(h.group(2)) if h.group(1) == mo_name else None; continue
        if line.startswith('=='): dd = None; continue
        if not dd or not re.match(r'^\*[^*]', line): continue
        t = line[1:].strip()
        if MSKIP.search(t): continue
        t = clean(t)
        if len(t) < 20 or not WARW.search(t): continue
        d = f'{yr}-{mo:02d}-{dd:02d}'
        if not ('1937-07-01' <= d <= '1945-09-30'): continue
        if (d, t[:50].lower()) in seen: continue
        seen.add((d, t[:50].lower())); chron.append([d, t[:400]]); nm += 1
print('month pages added', nm)
chron = [c for c in chron if re.match(r'\d{4}-\d\d-\d\d', c[0])]
chron.sort(key=lambda c: c[0])
json.dump(chron, open(OUT / 'chron.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('chron', len(chron), collections.Counter(c[0][:4] for c in chron))

# ---------------- camps ----------------
CK = {'Q153813': 'E', 'Q328468': 'C', 'Q1719244': 'C', 'Q2583015': 'G', 'Q124126697': 'G', 'Q1070290': 'P', 'Q708586': 'P', 'Q469364': 'P', 'Q5996900': 'I', 'Q152081': 'C'}
RANK = {'E': 0, 'C': 1, 'G': 2, 'P': 3, 'I': 4}
DEFAULT = {'G': ('1941-01-01', '1943-12-31'), 'C': ('1940-01-01', '1945-05-08'), 'P': ('1940-01-01', '1945-05-08'), 'I': ('1940-01-01', '1945-08-15'), 'E': ('1942-01-01', '1944-01-01')}
WW2 = re.compile(r'Nazi|German|Germany|SS |World War|Holocaust|Japanese|Ustaše|Croatia|Vichy|Italian|Stalag|Oflag|Jewish|Jews|ghetto|occupied|Wehrmacht|Romanian|Hungarian|Bulgarian|1939|194[0-5]', re.I)
camps = []
for x in B('camps.json'):
    q = x['c']['value'].rsplit('/', 1)[1]; n = val(x, 'cLabel')
    if not n or re.fullmatch(r'Q\d+', n): continue
    ks = [CK[t] for t in val(x, 'ts').split() if t in CK]; k = min(ks, key=lambda k: RANK[k]) if ks else 'I'
    a = day(val(x, 'start')); b = day(val(x, 'end'))
    desc = val(x, 'cDescription') or ''
    if a and (a > '1945-09-30' or a < '1933-01-01'): continue
    if b and b < '1937-01-01': continue
    if not (a or b) and k in ('C', 'I', 'P') and not WW2.search(desc + ' ' + n): continue
    if k == 'C' and 'Q328468' not in val(x, 'ts') and not WW2.search(desc + ' ' + n): continue
    la, lo = coord(val(x, 'coord'))
    if la is None: continue
    dd = val(x, 'deaths')
    try: dd = int(float(dd)) if dd else None
    except Exception: dd = None
    dg = 0
    if not a: a = DEFAULT[k][0]; dg = 1
    if not b: b = DEFAULT[k][1] if dg else ('1945-05-08' if a < '1945-05-08' else a); dg = dg or 2
    camps.append({'q': q, 'n': n, 'la': la, 'lo': lo, 'k': k, 'a': a, 'b': b, 'dg': dg, 'dead': dd, 'c': val(x, 'ctryLabel'), 'wiki': val(x, 'art'), 'desc': extract(val(x, 'art'), 500) or desc})
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from camp_facts import FACTS
for c in camps:
    f = FACTS.get(c['n'])
    if f: c['k'], c['a'], c['b'], c['dg'] = f[0], f[1], f[2], 0; c['dead'] = f[3] or c['dead']; c['note'] = f[4]
json.dump(sorted(camps, key=lambda c: (RANK[c['k']], -(c['dead'] or 0), c['n'])), open(OUT / 'camps.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('camps', len(camps), collections.Counter(c['k'] for c in camps), 'dated', sum(1 for c in camps if not c['dg']))

# ---------------- people ----------------
pp = {}
import os as _os
for x in B('people.json') + (B('people2_raw.json') if _os.path.exists(RAW / 'people2_raw.json') else []):
    q = x['h']['value'].rsplit('/', 1)[1]; n = val(x, 'hLabel')
    if re.fullmatch(r'Q\d+', n or ''): continue
    r = pp.setdefault(q, {'q': q, 'n': n, 'desc': val(x, 'hDescription'), 'born': day(val(x, 'born')), 'died': day(val(x, 'died')), 'c': val(x, 'ctryLabel'), 'img': val(x, 'img'), 'sl': int(val(x, 'sl') or 0), 'wiki': val(x, 'art')})
    if not r.get('img') and val(x, 'img'): r['img'] = val(x, 'img')
    for k, f in (('rankLabel', 'rank'), ('brLabel', 'br'), ('awLabel', 'aw'), ('warLabel', 'war')):
        v = val(x, k)
        if v and not re.fullmatch(r'Q\d+', v):
            L = r.setdefault(f, [])
            if v not in L: L.append(v)
for r in pp.values():
    if 'war' in r: r['war'] = [w for w in r['war'] if w != 'World War II'][:20]
    if r['img']: r['img'] = r['img'].replace('http://commons.wikimedia.org/wiki/Special:FilePath/', '')
json.dump(sorted(pp.values(), key=lambda r: -r['sl']), open(OUT / 'wpeople.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('people', len(pp))

# ---------------- places today ----------------
ST = [('Commonwealth War Graves', 'G'), ('war cemetery', 'G'), ('cemetery', 'G'), ('memorial', 'R'), ('museum', 'U'), ('bunker', 'F'), ('casemate', 'F'), ('fort', 'F'), ('battery', 'F'), ('radar', 'F'), ('airbase', 'F'), ('air station', 'F'), ('airfield', 'F'), ('Royal Air Force station', 'F'), ('shipwreck', 'W'), ('sunken', 'W'), ('museum ship', 'U'), ('preserved', 'U')]
sites = []
for r in J('items.json'):
    if r.get('start') or r.get('pt'): continue
    t = ' | '.join(r.get('types', []))
    k = next((v for kk, v in ST if kk.lower() in t.lower()), None)
    if not k: continue
    la, lo = coord(r.get('coord'))
    if la is None or re.fullmatch(r'Q\d+', r['n']): continue
    sites.append([r['q'], r['n'], k, la, lo, r.get('art'), (r.get('bDescription') or '')[:200], (r.get('types') or [''])[0]])
json.dump(sites, open(OUT / 'sites.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('sites', len(sites), collections.Counter(s[2] for s in sites))
