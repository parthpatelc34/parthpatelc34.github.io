#!/usr/bin/env python3
"""Build ww2/data/series.json from standard published wartime statistics. null = no figure."""
import json, os
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'series.json')
N = None
YEARS = list(range(1939, 1946))
prod = dict(years=YEARS,
 aircraft=dict(USA=[5856,12804,26277,47826,85998,96318,49761], GBR=[7940,15049,20094,23672,26263,26461,12070],
   SUN=[10382,10565,15735,25436,34845,40246,20052], DEU=[8295,10247,11776,15409,28807,39807,7540],
   JPN=[4467,4768,5088,8861,16693,28180,11066], ITA=[1750,3257,3503,2821,2024,N,N]),
 tanks=dict(USA=[N,331,4052,24997,29497,17565,11968], GBR=[969,1399,4841,8611,7476,5000,2100],
   SUN=[2950,2794,6590,24446,24089,28963,15400], DEU=[N,2200,5200,9300,19800,27300,N],
   JPN=[N,315,595,557,558,353,137], ITA=[40,250,595,1252,336,N,N]),
 steel=dict(USA=[47.9,60.8,75.1,76.8,80.6,81.3,72.3], GBR=[13.4,13.0,12.3,12.9,13.0,12.1,11.8],
   SUN=[N,18.3,17.9,8.1,8.5,10.9,12.3], DEU=[23.7,21.5,28.2,28.7,30.6,25.8,N],
   JPN=[N,N,6.8,7.0,7.8,5.9,N], ITA=[N,2.1,1.9,1.9,1.7,N,N]),
 coal=dict(GBR=[N,224.3,206.3,204.9,198.9,192.7,182.8], SUN=[N,166.0,151.4,75.5,93.1,121.5,149.3],
   DEU=[N,N,315.5,317.9,340.4,347.6,N]),
 oil=dict(USA=[N,182.9,189.4,183.9,199.6,222.5,227.2], SUN=[N,31.1,33.0,22.0,18.0,18.2,19.4]),
 gdp=dict(USA=[869,943,1094,1235,1399,1499,1474], GBR=[287,316,344,353,361,346,331],
   SUN=[366,417,359,274,305,362,343], DEU=[384,387,412,417,426,437,310],
   JPN=[184,192,196,197,194,189,144], ITA=[151,147,144,145,137,117,92]),
 units=dict(steel='million t', coal='million t (DEU incl. occupied territory)', oil='million t crude', gdp='1990 international $bn'),
 src=['Harrison (ed.), The Economics of World War II (1998), tables 1.3, 1.6', 'Overy, Why the Allies Won (1995), app.',
      'Ellis, World War II: A Statistical Survey (1993)', 'Wikipedia: Military production during World War II'])

atl_m = [f'{y}-{m:02d}' for y in range(1939, 1946) for m in range(1, 13) if (y, m) >= (1939, 9) and (y, m) <= (1945, 5)]
sunk = [194845,196355,174269,189933, 214506,226920,107009,158218,288461,585496,386913,397229,448621,442985,385715,349568,
 320240,403393,529706,687901,511042,432025,120975,130699,285942,218289,104640,583706,
 419907,679632,834164,674457,705050,834196,618113,661133,567327,637833,807754,348902,
 261359,403062,693389,344680,299428,123825,365398,119801,156419,139861,144391,168524,
 130635,116855,157960,82372,27297,104694,78756,118304,44805,11668,37980,134913,
 82897,95316,111204,104512,17198]
ub = [2,5,1,1, 2,5,2,5,1,1,2,3,0,1,2,0, 0,0,5,2,1,4,1,3,2,2,5,10, 3,2,6,3,4,3,11,10,11,16,13,5,
 6,19,15,15,41,17,37,25,10,26,19,8, 15,20,25,21,22,25,23,34,23,13,8,13, 12,22,32,57,30]
assert len(atl_m) == len(sunk) == len(ub) == 69
atlantic = dict(months=atl_m, sunk_grt=sunk, uboats_lost=ub,
 note='sunk_grt: Allied and neutral merchant tonnage lost to all causes in all theatres (Roskill). uboats_lost: monthly, approximate; yearly totals 9/24/35/87/238/242/153.',
 src=['Roskill, The War at Sea, vol. III pt 2, app. ZZ', 'Blair, Hitler\'s U-Boat War (1996-98)', 'uboat.net'])

bombing = dict(years=YEARS, total_t=[31,14631,35509,53755,226513,1188577,477051],
 raf_t=[31,14631,35509,52042,157457,525518,191540], usaaf_t=[0,0,0,1713,69056,663059,285511],
 japan_total_t=160800,
 note='Short tons dropped by RAF and USAAF in the European war (USSBS). RAF/USAAF split for 1942-45 is approximate; japan_total_t is the B-29 total on the Japanese home islands, mostly 1945.',
 src=['USSBS, Over-all Report (European War), 1945', 'USSBS, Summary Report (Pacific War), 1946'])

sov = dict(periods=['1941 (22 Jun-31 Dec)','1942','1943','1944','1945 (to 9 May)'],
 irrecoverable=[3137673,3258216,2312400,1763891,800817],
 note='Killed, died of wounds and disease, missing and captured (Red Army and Navy). Demographic military deaths total 8,668,400.',
 src=['Krivosheev, Soviet Casualties and Combat Losses in the Twentieth Century (1997), table 75'])

holocaust = dict(
 by_year={'1933-40':100000,'1941':1100000,'1942':2700000,'1943':500000,'1944':600000,'1945':100000},
 by_method=[dict(k='Killing centres and camps',n=[2700000,3000000]), dict(k='Shootings (Einsatzgruppen and others)',n=[1300000,2000000]),
   dict(k='Ghettos: starvation and disease',n=[800000,800000])],
 by_camp=[dict(k='Auschwitz-Birkenau',n=[1000000,1000000]), dict(k='Treblinka',n=[870000,925000]), dict(k='Belzec',n=[434000,600000]),
   dict(k='Sobibor',n=[167000,250000]), dict(k='Chelmno',n=[152000,320000]), dict(k='Majdanek',n=[59000,59000]),
   dict(k='Maly Trostenets',n=[40000,65000])],
 total=[5100000,6000000],
 note='Jewish victims. Hilberg\'s total is 5.1 million; most estimates are about 6 million. Camp figures are Jewish deaths only.',
 src=['Hilberg, The Destruction of the European Jews (2003), app. B', 'USHMM Holocaust Encyclopedia', 'Arad, Belzec, Sobibor, Treblinka (1987)', 'Piper, Auschwitz (1993)'])

armies = dict(dates=YEARS, unit='millions in uniform (approx. mid-year)',
 USA=[0.33,0.46,1.8,3.9,9.0,11.4,12.0], GBR=[0.48,2.27,3.38,3.78,4.3,4.5,4.68],
 SUN=[N,N,7.1,11.3,11.9,12.4,12.1], DEU=[4.52,5.76,7.31,8.41,9.48,9.42,7.83],
 JPN=[1.62,1.72,2.41,2.83,3.81,5.37,7.2], ITA=[1.74,2.34,3.23,3.6,3.82,N,N],
 src=['Ellis, World War II: A Statistical Survey (1993)', 'Wikipedia: Military history of World War II strength table'])

def check(series, years):
    for k, v in series.items():
        if isinstance(v, dict) and k != 'units':
            for c, arr in v.items():
                assert len(arr) == len(years), (k, c)
                assert all(x is None or x >= 0 for x in arr), (k, c)
check(prod, YEARS)
assert len(bombing['raf_t']) == 7 and all(bombing['raf_t'][i] + bombing['usaaf_t'][i] == bombing['total_t'][i] for i in range(7))
for c in ('USA','GBR','SUN','DEU','JPN','ITA'): assert len(armies[c]) == 7
out = dict(prod=prod, atlantic=atlantic, bombing=bombing, sov_losses=sov, holocaust=holocaust, armies=armies)
with open(OUT, 'w') as f: json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('series ->', os.path.normpath(OUT), 'atlantic months', len(atl_m))
