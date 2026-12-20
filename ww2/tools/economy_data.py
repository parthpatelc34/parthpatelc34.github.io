"""War economy data. v=1: checked against fetched Wikipedia text (Dec 2026); v=0: standard figures from memory."""
WP_AIR = 'Wikipedia, "World War II aircraft production" (Ellis, World War II Databook; Overy; USSBS)'
WP_MUN = 'Wikipedia, "Military production during World War II" (Goldsmith data in Harrison 1988, p. 172)'
WP_GDP = 'Wikipedia, "Military production during World War II" (Harrison 1998, at 1990 prices)'
WP_RES = 'Wikipedia, "Military production during World War II", Resources table (wartime totals)'
WP_LL = 'Wikipedia, "Lend-Lease" (Kemp; US Embassy Moscow; McNeill)'
OVERY = 'Overy, Why the Allies Won (1995); Ellis, World War II Databook (1993)'
HARR = 'Harrison, The Economics of World War II (1998); Mitchell, International Historical Statistics'
YRS = [1939, 1940, 1941, 1942, 1943, 1944, 1945]

def rows(cat, table, src, v, unit=None):
    out = []
    for c, vals in table.items():
        for y, x in zip(YRS, vals):
            if x is None: continue
            r = {'c': c, 'y': y, 'cat': cat, 'v': x, 'src': src, 'ver': v}
            if unit: r['unit'] = unit
            out.append(r)
    return out

PROD = []
PROD += rows('aircraft', {
    'USA': [2141, 6086, 26277, 47836, 85898, 96318, 49761],
    'SUN': [10382, 10565, 15735, 25436, 34245, 40246, 20052],
    'GBR': [7940, 15049, 20094, 23672, 26263, 26461, 12070],
    'DEU': [8295, 10826, 11776, 15596, 25527, 39807, 7540],
    'JPN': [4467, 4768, 5088, 8861, 16693, 28180, 8263],
    'ITA': [1692, 2142, 3503, 2818, 967, None, None],
    'FRA': [3163, 2113, None, None, None, None, None]}, WP_AIR, 1)
PROD += rows('tanks', {
    'USA': [None, 331, 4052, 24997, 29497, 17565, 11968],
    'SUN': [2950, 2794, 6590, 24446, 24089, 28963, 15400],
    'GBR': [969, 1399, 4841, 8611, 7476, 5000, 2100],
    'DEU': [1300, 2200, 5200, 9200, 17300, 22100, 4400],
    'JPN': [200, 1023, 1024, 1191, 790, 401, 142],
    'ITA': [None, 250, 595, 1252, 336, None, None]}, OVERY + ' (tanks and self-propelled guns)', 0)
PROD += rows('artillery', {
    'USA': [None, 1800, 29615, 72658, 67544, 33558, 19699],
    'SUN': [17348, 15300, 42300, 127000, 130000, 122400, 62000],
    'GBR': [1400, 1900, 5300, 6600, 12200, 12400, None],
    'DEU': [2000, 6300, 7000, 12000, 27000, 41000, 12000]}, OVERY + ' (guns of all calibres, incl. anti-tank and anti-aircraft)', 0)
PROD += rows('major warships', {
    'USA': [None, None, 544, 1854, 2654, 2247, 1513],
    'GBR': [57, 148, 236, 239, 224, 188, 64],
    'SUN': [None, 33, 62, 19, 13, 23, 11],
    'JPN': [21, 30, 49, 68, 122, 248, 51]}, OVERY + ' (major naval vessels; the US count includes destroyer escorts and other smaller combatants)', 0)
PROD += rows('submarines', {
    'DEU': [15, 40, 196, 244, 270, 189, None]}, OVERY + ' (U-boats commissioned)', 0)
PROD += rows('merchant tonnage', {
    'USA': [None, None, 1.0, 5.4, 12.5, 11.4, 7.6],
    'GBR': [None, 0.78, 1.16, 1.30, 1.20, 1.01, None],
    'JPN': [None, None, 0.21, 0.26, 0.77, 1.70, 0.56]}, 'Overy; Parillo, Japanese Merchant Marine in WWII; combinedfleet.com', 0, 'million GRT')
# munitions output, $bn at US 1944 prices (Goldsmith/Harrison); 1939 column = 1935-39 average is omitted
for c, vals in {'USA': [1.5, 4.5, 20.0, 38.0, 42.0], 'GBR': [3.5, 6.5, 9.0, 11.0, 11.0], 'SUN': [5.0, 8.5, 11.5, 14.0, 16.0],
                'DEU': [6.0, 6.0, 8.5, 13.5, 17.0], 'JPN': [1.0, 2.0, 3.0, 4.5, 6.0]}.items():
    for y, x in zip(range(1940, 1945), vals):
        PROD.append({'c': c, 'y': y, 'cat': 'munitions', 'v': x, 'unit': '$ billion (1944 prices)', 'src': WP_MUN, 'ver': 1})

GDP = []
for c, vals in {'GBR': [284, 287, 316, 344, 353, 361, 346, 331], 'FRA': [186, 199, 82, 130, 116, 110, 93, 101],
                'SUN': [359, 366, 417, 359, 274, 305, 362, 343], 'USA': [800, 869, 943, 1094, 1235, 1399, 1499, 1474],
                'DEU': [351, 384, 387, 412, 417, 426, 437, 310], 'ITA': [141, 151, 147, 144, 145, 137, 117, 92],
                'JPN': [169, 184, 192, 196, 197, 194, 189, 144], 'CHN': [320.5] + [None] * 7}.items():
    for y, x in zip(range(1938, 1946), vals):
        if x is not None: GDP.append({'c': c, 'y': y, 'v': x, 'src': WP_GDP, 'ver': 1})
# alliance-adjusted totals as on the same table (empire incl. colonies and occupied territory)
GDPX = []
for c, vals in {'British Empire': [684, 687, 716, 744, 753, 761, 746, 731], 'German Reich incl. occupied': [351, 461, 817, 1145, 1150, 856, 681, 310],
                'Japanese Empire': [232, 247, 255, 259, 260, 257, 252, 207], 'Italian Empire': [144, 154, 170, 167, 168, 160, 140, 115]}.items():
    for y, x in zip(range(1938, 1946), vals): GDPX.append({'n': c, 'y': y, 'v': x, 'src': WP_GDP, 'ver': 1})

RES = []
def res(k, unit, table, src, v):
    for c, vals in table.items():
        for y, x in zip(YRS, vals):
            if x is not None: RES.append({'c': c, 'y': y, 'k': k, 'v': x, 'unit': unit, 'src': src, 'ver': v})
res('steel', 'million tonnes', {
    'USA': [47.9, 60.8, 75.1, 77.0, 80.6, 81.3, 72.3], 'SUN': [17.6, 18.3, 17.9, 8.1, 8.5, 10.9, 12.3],
    'GBR': [13.4, 13.0, 12.3, 12.9, 13.0, 12.1, 11.8], 'DEU': [23.7, 21.5, 28.2, 28.7, 30.6, 25.8, None],
    'JPN': [6.7, 6.9, 6.8, 7.0, 7.8, 5.9, None], 'ITA': [2.3, 2.1, 2.1, 1.9, 1.7, None, None]}, HARR, 0)
res('coal', 'million tonnes', {
    'SUN': [146.2, 165.9, 151.4, 75.5, 93.1, 121.5, 149.3], 'GBR': [235, 227, 210, 208, 202, 194, 184]}, HARR, 0)
res('oil', 'million tonnes', {
    'USA': [171, 182, 190, 190, 200, 223, 227], 'SUN': [30.3, 31.1, 33.0, 22.0, 18.0, 18.3, 19.4],
    'ROU': [6.2, 5.8, 5.5, 5.7, 5.3, 3.5, None]}, HARR + ' (crude petroleum)', 0)
res('synthetic oil', 'million tonnes', {'DEU': [2.2, 3.3, 4.1, 4.9, 5.7, 3.8, None]}, 'USSBS, Oil Division Final Report (1945)', 0)
# whole-war totals (million tonnes), table in Military production during WWII
RESTOT = []
for c, coal, ore, oil, steel in [('USA', 2149.7, 396.9, 833.2, None), ('GBR', 1441.2, 119.2, 90.8, None), ('AUS', 83.1, None, None, None),
        ('IND', 196.7, 6.0, None, None), ('CAN', 101.9, 3.6, 8.4, 16.4), ('NZL', 18, 1.0, None, None), ('SUN', 590.8, 71.3, 110.6, None),
        ('DEU', 2420.3, 240.7, 33.4, None), ('JPN', 184.5, 21.0, 5.2, None), ('ITA', 16.9, 4.4, 2.3, None), ('HUN', 6.6, 14.1, 3.1, None), ('ROU', 1.6, 10.8, 25.0, None)]:
    for k, x in (('coal', coal), ('iron ore', ore), ('oil', oil), ('steel', steel)):
        if x is not None: RESTOT.append({'c': c, 'k': k, 'v': x, 'unit': 'million tonnes', 'src': WP_RES, 'ver': 1})

LABOUR = []  # women as % of civilian labour force
for c, pts in {'DEU': [(1939, 37.3), (1944, 51.0)], 'GBR': [(1939, 26.4), (1943, 36.4)], 'USA': [(1940, 25.8), (1944, 35.7)],
               'SUN': [(1940, 38), (1942, 53), (1945, 55)]}.items():
    for y, x in pts: LABOUR.append({'c': c, 'y': y, 'v': x, 'src': 'Overy, Why the Allies Won; Harrison 1998', 'ver': 0})

ROUTES = [  # tons from Wikipedia Lend-Lease (Kemp); shares of 17.5 million tons
    {'n': 'Pacific route (Vladivostok)', 'tons': 8244000, 'ver': 1, 'src': WP_LL, 'note': 'Soviet-flagged ships only after Dec 1941, so non-military cargo; about half the total.',
     'pts': [[-123.4, 46.2], [-140, 53], [-165, 53.5], [175, 51], [160, 49], [150.5, 46.5], [142, 45.7], [131.9, 43.1]]},
    {'n': 'Persian Corridor', 'tons': 4160000, 'ver': 1, 'src': WP_LL, 'note': 'Round the Cape to the Gulf ports, then by rail and truck through Iran.',
     'pts': [[-74, 40.6], [-40, 15], [-25, -10], [18.4, -34.4], [45, -20], [55, 5], [58, 22], [50.4, 29.9], [51.4, 35.7], [49.5, 37.5]]},
    {'n': 'Arctic convoys', 'tons': 3964000, 'ver': 1, 'src': WP_LL, 'note': 'Shortest and most dangerous route, past occupied Norway; 7% lost.',
     'pts': [[-74, 40.6], [-55, 47], [-22, 64.1], [-5.7, 57.8], [-14, 66], [10, 73], [33.1, 69]]},
    {'n': 'Black Sea', 'tons': 681000, 'ver': 0, 'src': 'Motter, The Persian Corridor and Aid to Russia (US Army, 1952)', 'note': 'Opened in 1945 after the Dardanelles cleared.',
     'pts': [[-74, 40.6], [-30, 37], [-5.6, 36], [14, 37], [26, 38], [29, 41], [36, 44], [37.8, 44.7]]},
    {'n': 'Soviet Arctic (Northern Sea Route)', 'tons': 452000, 'ver': 0, 'src': 'Motter 1952', 'note': 'Summer voyages along the Siberian coast.',
     'pts': [[-123.4, 46.2], [-168, 60], [-170, 66], [-175, 69.5], [170, 70], [140, 73], [128.9, 71.6]]},
]
RECIP = [{'c': 'GBR', 'n': 'British Empire', 'usd_bn': 31.4}, {'c': 'SUN', 'n': 'Soviet Union', 'usd_bn': 11.3}, {'c': 'FRA', 'n': 'France', 'usd_bn': 3.2},
         {'c': 'CHN', 'n': 'China', 'usd_bn': 1.6}, {'c': None, 'n': 'Other Allies', 'usd_bn': 2.6}]
ITEMS = [  # US deliveries to the USSR, 1 Oct 1941 - 31 May 1945 unless noted
    ('Trucks', 427284, 'vehicles'), ('Combat vehicles', 13303, 'vehicles'), ('Tanks (all Lend-Lease, approx.)', 7000, 'tanks'),
    ('M4 Sherman tanks', 4102, 'tanks'), ('Aircraft (US)', 11400, 'aircraft'), ('Aircraft (all Allied)', 18200, 'aircraft'),
    ('P-39 Airacobra', 4719, 'aircraft'), ('A-20 Havoc', 3414, 'aircraft'), ('P-63 Kingcobra', 2397, 'aircraft'),
    ('Motorcycles', 35170, 'vehicles'), ('Petroleum products', 2670371, 'tons'), ('Foodstuffs', 4478116, 'tons'),
    ('Steam locomotives', 1911, 'locomotives'), ('Diesel locomotives', 66, 'locomotives'), ('Flat cars', 9920, 'wagons')]
LL_YEARS = [(1941, 360778), (1942, 2453097), (1943, 4794545), (1944, 6217622), (1945, 3673819)]
