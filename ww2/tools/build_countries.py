#!/usr/bin/env python3
"""Build ww2/data/countries.json. Figures: Wikipedia 'World War II casualties' table
and its sources (Ellis, Krivosheev, Overmans, USHMM/Dawidowicz for Holocaust), Harrison 1998 for GDP."""
import json, os, re
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'countries.json')
WIKI = 'https://en.wikipedia.org/wiki/World_War_II_casualties'
SOV = ['643','804','112','398','860','268','031','051','498','440','428','233','417','762','795']
YUG = ['688','191','070','705','499','807']
R = lambda a, b=None: [a, a if b is None else b]

# c, n, num, side, join, pop39, mil, civ, extra dict, note
C = [
 ('DEU','Germany',['276'],'X','1939-09-01',69300000,R(4440000,5318000),R(1500000,3000000),
  dict(mob=17900000,jew=R(160000,165000),pow=R(11000000,11100000),gdp38=351,end='1945-05-08'),
  'Initiated the European war by invading Poland. Military-death range spans the official 1940s count and Overmans (1999); civilian figure includes bombing and postwar expulsions.'),
 ('AUT','Austria',['040'],'X','1939-09-01',6653000,R(261000),R(120000),
  dict(jew=R(65000),gdp38=24),'Annexed by Germany in March 1938 and fought as part of the Reich. Austrians are counted separately here, as in the Wikipedia table.'),
 ('ITA','Italy',['380'],'X','1940-06-10',44394000,R(319200,341000),R(153200),
  dict(sw=dict(d='1943-09-08',to='A',note='Armistice of Cassibile; co-belligerent from 1943-10-13, while the German puppet Italian Social Republic fought on in the north'),mob=9100000,jew=R(7680,8000),gdp38=141),
  'Joined Germany in June 1940 and suffered defeats in Greece and North Africa. Changed sides in 1943, then became a battlefield until 1945.'),
 ('JPN','Japan',['392'],'X','1937-07-07',71380000,R(2100000,2300000),R(550000,800000),
  dict(mob=9100000,gdp38=169,end='1945-09-02'),
  'At war with China from 1937 and with the US and British Empire from December 1941. Civilian deaths are mostly from US strategic bombing, including Hiroshima and Nagasaki.'),
 ('HUN','Hungary',['348'],'X','1941-06-27',9129000,R(300000,340000),R(280000,600000),
  dict(jew=R(450000,568000)),'Joined the invasion of the USSR in 1941; occupied by Germany in March 1944, after which about 437,000 Jews were deported, mostly to Auschwitz. Jewish total includes territories annexed 1938-41.'),
 ('ROU','Romania',['642'],'X','1941-06-22',15970000,R(300000,500000),R(200000,400000),
  dict(sw=dict(d='1944-08-23',to='A',note="King Michael's coup; Romania joined the Allies"),jew=R(280000,380000)),
  'Fought alongside Germany in the East, losing heavily at Stalingrad. Switched sides in August 1944; military deaths cover both phases, and the Jewish figure covers Romanian and Ukrainian Jews killed by Romanian authorities.'),
 ('BGR','Bulgaria',['100'],'X','1941-03-01',6458000,R(18500,22000),R(3000),
  dict(sw=dict(d='1944-09-09',to='A',note='Fatherland Front coup after the Soviet declaration of war')),
  'Joined the Axis in 1941 but never declared war on the USSR. Most Jews of Bulgaria proper survived, but about 11,000 from Bulgarian-occupied Thrace and Macedonia were deported to Treblinka.'),
 ('FIN','Finland',['246'],'X','1941-06-25',3700000,R(95000),R(2000),
  dict(sw=dict(d='1944-09-19',to='A',note='Moscow Armistice; Lapland War against Germany followed'),mob=530000),
  'Fought the Winter War against the USSR in 1939-40, then the Continuation War as a German co-belligerent. Made peace in 1944 and expelled German forces in the Lapland War.'),
 ('SVK','Slovakia',['703'],'X','1939-09-01',2655000,R(6000,10000),None,
  dict(jew=R(68000,71000)),'German client state formed in March 1939; took part in the invasions of Poland and the USSR. Its forces rose against Germany in the Slovak National Uprising of 1944.'),
 ('HRV','Independent State of Croatia',['191','070'],'X','1941-04-10',6300000,None,None,
  dict(),'Ustase puppet state created from occupied Yugoslavia, covering most of modern Croatia and Bosnia. Its deaths, including the Jasenovac victims, are counted under Yugoslavia.'),
 ('THA','Thailand',['764'],'X','1942-01-25',15023000,R(5600),R(2000),dict(),
  'Allied itself with Japan after the Japanese invasion of December 1941 and declared war on Britain and the US. The Free Thai movement worked with the Allies.'),
 ('POL','Poland',['616'],'A','1939-09-01',34849000,R(240000),R(5620000,5820000),
  dict(jew=R(2700000,3000000),gdp38=76,mob=1000000),
  'Invaded by Germany and the USSR in 1939 and occupied for the rest of the war. About 16-17% of its prewar population died, the highest share of any country, including about 3 million Polish Jews.'),
 ('GBR','United Kingdom',['826'],'A','1939-09-03',47760000,R(383700,383800),R(67100,67200),
  dict(mob=5900000,wia=R(376200),pow=R(180000,192000),gdp38=284),
  'At war from September 1939 to the Japanese surrender. Civilian deaths are mostly from German bombing, V-weapons and merchant-navy losses.'),
 ('FRA','France',['250'],'A','1939-09-03',41680000,R(210000,217600),R(267000,390000),
  dict(sw=dict(d='1940-06-22',to='N',note='Armistice; Vichy regime collaborated while Free French fought on with the Allies'),mob=5000000,jew=R(72500,77320),pow=R(1800000,1900000),gdp38=186),
  'Defeated in six weeks in 1940 and partly then fully occupied. Free French and liberated French forces fought on through 1945.'),
 ('SUN','Soviet Union',SOV,'A','1941-06-22',188793000,R(8668000,11400000),R(13700000,18000000),
  dict(mob=34476700,jew=R(1000000,1100000),pow=R(4559000,5700000),gdp38=359),
  'Invaded Poland and Finland in 1939-40, then was attacked by Germany in June 1941 and bore the brunt of the land war. Military dead per Krivosheev (8.7M) to higher Russian estimates; Jewish figure covers 1939 borders (more within the 1941 borders).'),
 ('USA','United States',['840'],'A','1941-12-08',131028000,R(407300,416800),R(12100),
  dict(mob=16100000,wia=R(671800),gdp38=800),
  'Entered the war after Pearl Harbor and became the main Allied arsenal. Civilian deaths are mostly merchant mariners.'),
 ('CHN','China (Republic of)',['156','158'],'A','1937-07-07',517568000,R(3000000,3750000),R(7000000,16000000),
  dict(mob=14000000),'Fought Japan from 1937, with the Nationalists and Communists both resisting. Civilian estimates vary hugely and include famine and disease.'),
 ('IND','British India',['356','586','050'],'A','1939-09-03',377800000,R(87000),R(1500000,3000000),
  dict(mob=2500000),'Raised the largest volunteer army in history, about 2.5 million men. Civilian figure is dominated by the Bengal famine of 1943.'),
 ('CAN','Canada',['124'],'A','1939-09-10',11267000,R(42000,45400),R(1600),dict(mob=1100000),
  'Declared war a week after Britain and fought in Italy and Northwest Europe. Its navy was central to the Battle of the Atlantic.'),
 ('AUS','Australia',['036'],'A','1939-09-03',6998000,R(39700,40500),R(700),dict(mob=1000000),
  'Fought in North Africa, Greece and then the Pacific, notably New Guinea. Darwin was bombed in 1942.'),
 ('NZL','New Zealand',['554'],'A','1939-09-03',1629000,R(11700,11900),None,dict(mob=215000),
  'Fought in Greece, Crete, North Africa, Italy and the Pacific. It had one of the highest per-capita military death rates in the Commonwealth.'),
 ('ZAF','South Africa',['710'],'A','1939-09-06',10160000,R(11900),None,dict(mob=334000),
  'Volunteer forces fought in East Africa, North Africa and Italy. The decision to enter the war passed parliament narrowly.'),
 ('NLD','Netherlands',['528'],'A','1940-05-10',8729000,R(6700,17000),R(187300,200000),
  dict(jew=R(102000,104000)),'Overrun in five days in May 1940 and occupied until 1945. About 75% of Dutch Jews were murdered, and the 1944-45 Hunger Winter killed some 20,000.'),
 ('BEL','Belgium',['056'],'A','1940-05-10',8387000,R(12000,12100),R(74000,91000),
  dict(jew=R(24387,28900)),'Invaded and occupied in May 1940. Liberated in 1944 but hit hard by V-weapons and the Ardennes offensive.'),
 ('LUX','Luxembourg',['442'],'A','1940-05-10',295000,None,R(2000,5000),dict(jew=R(700,1950)),
  'Occupied and annexed by Germany. Luxembourgers conscripted into the Wehrmacht account for many of its dead.'),
 ('NOR','Norway',['578'],'A','1940-04-09',2945000,R(2000,3000),R(6500,7500),dict(jew=R(758,765)),
  'Invaded in April 1940 and occupied until 1945. Its large merchant fleet served the Allies throughout.'),
 ('DNK','Denmark',['208'],'A','1940-04-09',3795000,R(2100,3200),R(1100,3000),dict(jew=R(60,116)),
  'Occupied almost without resistance in April 1940. In October 1943 most Danish Jews were rescued to Sweden.'),
 ('GRC','Greece',['300'],'A','1940-10-28',7222000,R(20000,35000),R(300000,771000),
  dict(jew=R(59000,67000)),'Repelled Italy in 1940-41 before German invasion. Occupation brought the Great Famine of 1941-42 and the destruction of Salonika’s Jewish community.'),
 ('YUG','Yugoslavia',YUG,'A','1941-04-06',15490000,R(300000,446000),R(581000,1400000),
  dict(jew=R(60000,67000)),'Invaded and partitioned in April 1941, then torn by occupation, partisan war and civil war. Range reflects the gap between demographic studies (about 1 million total) and the official 1.7 million.'),
 ('CSK','Czechoslovakia',['203','703'],'A','1939-03-15',14613000,R(35000,46000),R(294000,320000),
  dict(jew=R(263000,277000),gdp38=30),'Dismembered in 1938-39 without fighting. Czechoslovak units fought with the Allies in the West and East.'),
 ('ALB','Albania',['008'],'A','1939-04-07',1073000,R(30000),None,dict(jew=R(200)),
  'Invaded by Italy in April 1939 and later occupied by Germany. Partisans liberated it in late 1944.'),
 ('ETH','Ethiopia',['231'],'A','1935-10-03',17700000,R(5000),R(95000),dict(end='1941-11-27'),
  'Conquered by Italy in 1935-36 and liberated by British and Ethiopian forces in 1941. Deaths shown are for 1939-41 only.'),
 ('PHL','Philippines',['608'],'A','1941-12-08',16000000,R(57000),R(500000,1000000),dict(),
  'US Commonwealth invaded by Japan in December 1941. Recaptured in 1944-45; the battle of Manila alone killed about 100,000 civilians.'),
 ('BRA','Brazil',['076'],'A','1942-08-22',40289000,R(950,1100),R(1000),dict(mob=25700),
  'Declared war after U-boat attacks on its shipping. The Brazilian Expeditionary Force fought in Italy in 1944-45.'),
 ('MEX','Mexico',['484'],'A','1942-05-22',19320000,None,R(100),dict(),
  'Declared war after U-boats sank Mexican tankers. Squadron 201 flew combat missions in the Philippines in 1945.'),
 ('MNG','Mongolia',['496'],'A','1945-08-10',819000,R(300),None,dict(),
  'Soviet satellite that fought Japan at Khalkhin Gol in 1939 and in the Manchurian offensive in 1945.'),
 ('EST','Estonia',['233'],'A','1940-06-17',1134000,R(34000),R(49000,51000),dict(jew=R(1000)),
  'Annexed by the USSR in 1940 and occupied by Germany 1941-44; Estonians served on both sides. Counted within Soviet totals elsewhere.'),
 ('LVA','Latvia',['428'],'A','1940-06-17',1995000,None,R(220000,250000),dict(jew=R(70000)),
  'Annexed by the USSR in 1940 and occupied by Germany 1941-44. Nearly all Latvian Jews were murdered. Counted within Soviet totals elsewhere.'),
 ('LTU','Lithuania',['440'],'A','1940-06-15',2575000,None,R(350000,370000),dict(jew=R(190000,196000)),
  'Annexed by the USSR in 1940 and occupied by Germany 1941-44. About 95% of Lithuanian Jews were murdered. Counted within Soviet totals elsewhere.'),
 ('KOR','Korea (Japanese colony)',['410','408'],'X','1937-07-07',24326000,None,R(378000,483000),dict(),
  'Japanese colony whose people were conscripted as soldiers and forced labourers. Deaths are civilian and labour losses.'),
 ('IDN','Dutch East Indies',['360'],'A','1941-12-08',69435000,None,R(3000000,4000000),dict(),
  'Conquered by Japan in early 1942. Most deaths came from famine and forced labour (romusha) under occupation.'),
 ('VNM','French Indochina',['704','418','116'],'N','1940-09-22',24664000,None,R(1000000,2200000),dict(),
  'Vichy-administered under Japanese occupation from 1940-41. The 1945 Vietnamese famine caused most deaths.'),
 ('MMR','Burma',['104'],'A','1941-12-08',16119000,R(22000),R(250000,1000000),dict(),
  'British colony invaded by Japan in 1942 and retaken in 1944-45. Civilian deaths include those on the 1942 refugee exodus.'),
 ('MYS','Malaya and Singapore',['458','702'],'A','1941-12-08',4391000,None,R(50000,100000),dict(),
  'British colonies conquered by Japan in 1941-42, culminating in the fall of Singapore. The Sook Ching massacres killed many ethnic Chinese.'),
 ('TLS','Portuguese Timor',['626'],'N','1941-12-17',500000,None,R(40000,70000),dict(),
  'Neutral Portuguese territory occupied first by the Allies and then by Japan. Australian commandos fought there in 1942-43.'),
 ('PNG','New Guinea and Papua',['598'],'A','1942-01-23',1300000,None,R(15000),dict(),
  'Australian territories that became a main battleground of 1942-44, including the Kokoda Track. Population figure approximate.'),
 ('EGY','Egypt',['818'],'N','1945-02-24',16492000,None,R(1100),dict(),
  'Nominally neutral but the main British base in the Middle East, invaded at El Alamein. Declared war on the Axis in February 1945.'),
 ('IRN','Iran',['364'],'A','1943-09-09',14340000,R(200),None,dict(),
  'Invaded by Britain and the USSR in August 1941 to secure the Persian Corridor supply route. Declared war on Germany in 1943.'),
 ('IRQ','Iraq',['368'],'A','1943-01-16',3698000,R(500,700),None,dict(),
  'A pro-Axis coup led to the Anglo-Iraqi War of May 1941. Iraq declared war on the Axis in 1943.'),
 ('TUR','Turkey',['792'],'N','1945-02-23',17370000,None,None,dict(),
  'Neutral for nearly the whole war. Declared war on Germany in February 1945 to qualify for the United Nations.'),
 ('ESP','Spain',['724'],'N',None,25637000,R(4500,5000),None,dict(),
  'Neutral, though Franco sent the volunteer Blue Division to fight the USSR. Military deaths are Blue Division losses.'),
 ('PRT','Portugal',['620'],'N',None,7600000,None,None,dict(),
  'Neutral, leasing Azores bases to the Allies from 1943. Its colony of Timor was occupied by Japan.'),
 ('SWE','Sweden',['752'],'N',None,6341000,None,R(100,2000),dict(),
  'Neutral, but exported iron ore to Germany and later sheltered refugees. Civilian figure is mostly seamen lost at sea.'),
 ('CHE','Switzerland',['756'],'N',None,4210000,None,R(100),dict(),
  'Neutral and armed, surrounded by Axis territory from 1940. Several Swiss towns were bombed by mistake.'),
 ('IRL','Ireland',['372'],'N',None,2960000,None,R(200),dict(),
  'Neutral throughout. Tens of thousands of Irish citizens nevertheless served in British forces.'),
 ('ISL','Iceland',['352'],'N',None,119000,None,R(200),dict(),
  'Neutral but occupied by Britain in 1940 and then garrisoned by the US. Losses were mostly fishermen and sailors.'),
 ('ARG','Argentina',['032'],'N','1945-03-27',14000000,None,None,dict(),
  'Neutral and sympathetic to the Axis for most of the war. Declared war on Germany and Japan in March 1945.'),
 ('CUB','Cuba',['192'],'A','1941-12-09',4235000,None,R(80,100),dict(),
  'Declared war immediately after Pearl Harbor. Losses were merchant seamen to U-boats.'),
 ('CHL','Chile',['152'],'N','1945-04-11',5000000,None,None,dict(),'Broke relations with the Axis in 1943 and declared war on Japan in 1945.'),
 ('COL','Colombia',['170'],'A','1943-11-26',9000000,None,None,dict(),'Declared belligerency against Germany in 1943 after U-boat attacks on its ships.'),
 ('PER','Peru',['604'],'N','1945-02-12',7000000,None,None,dict(),'Broke relations with the Axis in 1942 and declared war in February 1945.'),
 ('VEN','Venezuela',['862'],'N','1945-02-15',3600000,None,None,dict(),'Major oil supplier to the Allies; declared war in February 1945.'),
 ('URY','Uruguay',['858'],'N','1945-02-22',2100000,None,None,dict(),'Declared war in February 1945; the Graf Spee was scuttled off Montevideo in 1939.'),
 ('BOL','Bolivia',['068'],'A','1943-04-07',3000000,None,None,dict(),'Declared war in 1943; a key tin supplier to the Allies.'),
 ('ECU','Ecuador',['218'],'N','1945-02-02',2500000,None,None,dict(),'Declared war in February 1945; hosted a US base in the Galapagos.'),
 ('PRY','Paraguay',['600'],'N','1945-02-07',1100000,None,None,dict(),'Declared war in February 1945.'),
 ('GTM','Guatemala',['320'],'A','1941-12-09',2200000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('HND','Honduras',['340'],'A','1941-12-08',1100000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('NIC','Nicaragua',['558'],'A','1941-12-08',830000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('SLV','El Salvador',['222'],'A','1941-12-08',1700000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('CRI','Costa Rica',['188'],'A','1941-12-08',620000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('PAN','Panama',['591'],'A','1941-12-07',620000,None,None,dict(),'Declared war after Pearl Harbor; host of the vital canal.'),
 ('HTI','Haiti',['332'],'A','1941-12-08',3000000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('DOM','Dominican Republic',['214'],'A','1941-12-08',1700000,None,None,dict(),'Declared war after Pearl Harbor.'),
 ('SAU','Saudi Arabia',['682'],'N','1945-03-01',3500000,None,None,dict(),'Declared war in March 1945 to join the United Nations.'),
 ('LBR','Liberia',['430'],'A','1944-01-27',1500000,None,None,dict(),'Hosted US airfields and rubber plantations; declared war in 1944.'),
 ('AFG','Afghanistan',['004'],'N',None,10000000,None,None,dict(),'Neutral throughout.'),
]

def valid_range(r):
    return isinstance(r, list) and len(r) == 2 and all(isinstance(x, int) and x >= 0 for x in r) and r[0] <= r[1]

out, seen = [], set()
for c, n, num, side, join, pop, mil, civ, ex, note in C:
    assert c not in seen, c; seen.add(c)
    assert side in 'AXN' and all(re.fullmatch(r'\d{3}', x) for x in num), c
    assert join is None or re.fullmatch(r'\d{4}-\d\d-\d\d', join), c
    rec = dict(c=c, n=n, num=num, side=side)
    if join: rec['join'] = join
    rec['pop39'] = pop
    for k in ('sw', 'end', 'mob'):
        if k in ex: rec[k] = ex[k]
    if mil: assert valid_range(mil), c; rec['mil'] = mil
    if civ: assert valid_range(civ), c; rec['civ'] = civ
    for k in ('jew', 'wia', 'pow', 'gdp38'):
        if k in ex:
            if isinstance(ex[k], list): assert valid_range(ex[k]), (c, k)
            rec[k] = ex[k]
    if mil or civ:
        lo = (mil or [0, 0])[0] + (civ or [0, 0])[0]; hi = (mil or [0, 0])[1] + (civ or [0, 0])[1]
        rec['pctPop'] = [round(100 * lo / pop, 2), round(100 * hi / pop, 2)]
        assert rec['pctPop'][1] < 25, c
    rec['note'] = note
    src = ['Wikipedia: World War II casualties (' + WIKI + ')', 'Ellis, World War II: A Statistical Survey (1993)']
    if c == 'SUN': src.append('Krivosheev, Soviet Casualties and Combat Losses (1997)')
    if c == 'DEU': src.append('Overmans, Deutsche militärische Verluste (1999)')
    if 'jew' in ex: src.append('USHMM Holocaust Encyclopedia; Dawidowicz, The War Against the Jews (1975)')
    if 'gdp38' in ex: src.append('Harrison, The Economics of World War II (1998)')
    rec['src'] = src
    out.append(rec)

assert len(out) >= 60, len(out)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as f: json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print(len(out), 'countries ->', os.path.normpath(OUT))
