"""Hand-entered records for casualties.json and aces.json.
v=1: checked against a fetched Wikipedia page (infobox or table, December 2026); v=0: from memory of the standard sources."""

W = 'https://en.wikipedia.org/wiki/'

# Civilian deaths in single cities: bombing, sieges, massacres and urban battles.
# n, c, la, lo, dead (int or [lo, hi]), cause, d (start date), src, v, wiki
CITIES = [
    ('Leningrad', 'SUN', 59.94, 30.31, [641803, 1042000], 'siege', '1941-09-08', 'Official famine toll (641,803) and Siege of Leningrad infobox (1,042,000 civilians)', 1, 'Siege_of_Leningrad'),
    ('Warsaw (Uprising)', 'POL', 52.23, 21.01, [150000, 200000], 'battle', '1944-08-01', 'Warsaw Uprising infobox', 1, 'Warsaw_Uprising'),
    ('Warsaw (Wola massacre)', 'POL', 52.236, 20.98, [40000, 50000], 'massacre', '1944-08-05', 'Wola massacre infobox', 1, 'Wola_massacre'),
    ('Warsaw (siege of 1939)', 'POL', 52.24, 21.02, [20000, 25800], 'siege', '1939-09-08', 'Standard estimates for the 1939 siege and bombing', 0, 'Siege_of_Warsaw_(1939)'),
    ('Nanjing', 'CHN', 32.06, 118.80, [100000, 200000], 'massacre', '1937-12-13', 'Nanjing Massacre infobox (newer estimates; others range 40,000 to over 340,000)', 1, 'Nanjing_Massacre'),
    ('Manila', 'PHL', 14.59, 120.98, 100000, 'battle', '1945-02-03', 'Battle of Manila infobox', 1, 'Battle_of_Manila_(1945)'),
    ('Tokyo (10 March 1945)', 'JPN', 35.69, 139.78, [90000, 100000], 'bombing', '1945-03-10', 'Bombing of Tokyo (10 March 1945) infobox', 1, 'Bombing_of_Tokyo_(10_March_1945)'),
    ('Hiroshima', 'JPN', 34.39, 132.46, [90000, 146000], 'atomic', '1945-08-06', 'Deaths by the end of 1945, standard estimates', 0, 'Atomic_bombings_of_Hiroshima_and_Nagasaki'),
    ('Nagasaki', 'JPN', 32.75, 129.88, [39000, 80000], 'atomic', '1945-08-09', 'Deaths by the end of 1945, standard estimates', 0, 'Atomic_bombings_of_Hiroshima_and_Nagasaki'),
    ('Hamburg', 'DEU', 53.55, 9.99, [34000, 41000], 'bombing', '1943-07-24', 'Bombing of Hamburg infobox (up to 41,000)', 1, 'Bombing_of_Hamburg_in_World_War_II'),
    ('Dresden', 'DEU', 51.05, 13.74, [22700, 25000], 'bombing', '1945-02-13', 'Bombing of Dresden infobox (up to 25,000; 2010 historians\' commission)', 1, 'Bombing_of_Dresden'),
    ('Berlin (battle)', 'DEU', 52.52, 13.40, 125000, 'battle', '1945-04-16', 'Battle of Berlin infobox', 1, 'Battle_of_Berlin'),
    ('Pforzheim', 'DEU', 48.89, 8.70, 17600, 'bombing', '1945-02-23', 'Standard figure for the raid of 23 February 1945', 0, 'Bombing_of_Pforzheim_in_World_War_II'),
    ('Darmstadt', 'DEU', 49.87, 8.65, [11000, 12300], 'bombing', '1944-09-11', 'Standard figures for the raid of 11/12 September 1944', 0, 'Bombing_of_Darmstadt_in_World_War_II'),
    ('Kassel', 'DEU', 51.31, 9.48, [6000, 10000], 'bombing', '1943-10-22', 'Bombing of Kassel article (at least 6,000); about 10,000 in all raids', 1, 'Bombing_of_Kassel_in_World_War_II'),
    ('Heilbronn', 'DEU', 49.14, 9.22, 6500, 'bombing', '1944-12-04', 'Standard figure for the raid of 4 December 1944', 0, 'Bombing_of_Heilbronn_in_World_War_II'),
    ('Cologne', 'DEU', 50.94, 6.96, 20000, 'bombing', '1942-05-30', 'Approximate civilian deaths in all raids', 0, 'Bombing_of_Cologne_in_World_War_II'),
    ('Stalingrad', 'SUN', 48.71, 44.51, 40000, 'bombing', '1942-08-23', 'Bombing deaths per Wikipedia: World War II casualties (Evdokimov)', 1, 'Bombing_of_Stalingrad'),
    ('London', 'GBR', 51.51, -0.13, 29890, 'bombing', '1940-09-07', 'London civilian deaths from air attack, whole war (official)', 0, 'The_Blitz'),
    ('Coventry', 'GBR', 52.41, -1.51, 1236, 'bombing', '1940-11-14', 'Coventry civilian deaths in all raids', 0, 'Coventry_Blitz'),
    ('Rotterdam', 'NLD', 51.92, 4.48, [850, 1150], 'bombing', '1940-05-14', 'Rotterdam Blitz infobox (1,150 including 210 soldiers)', 1, 'Rotterdam_Blitz'),
    ('Belgrade', 'YUG', 44.82, 20.46, [2271, 17000], 'bombing', '1941-04-06', 'Range of estimates for Operation Punishment', 0, 'Bombing_of_Belgrade_in_World_War_II'),
    ('Chongqing', 'CHN', 29.56, 106.55, [10000, 23600], 'bombing', '1938-02-18', 'Bombing of Chongqing infobox (10,000+); higher Chinese estimates', 1, 'Bombing_of_Chongqing'),
    ('Osaka', 'JPN', 34.69, 135.50, 10000, 'bombing', '1945-03-13', 'Bombing of Osaka infobox (over 10,000)', 1, 'Bombing_of_Osaka'),
    ('Kobe', 'JPN', 34.69, 135.19, 8841, 'bombing', '1945-03-17', 'USSBS-based figure for all raids', 0, 'Bombing_of_Kobe_in_World_War_II'),
    ('Nagoya', 'JPN', 35.18, 136.91, 8152, 'bombing', '1944-12-13', 'Figure for all raids, Japanese records', 0, 'Bombing_of_Nagoya'),
    ('Okinawa', 'JPN', 26.21, 127.68, [40000, 150000], 'battle', '1945-04-01', 'Battle of Okinawa infobox', 1, 'Battle_of_Okinawa'),
    ('Budapest', 'HUN', 47.50, 19.04, 38000, 'siege', '1944-12-26', 'Siege of Budapest infobox (38,000 in the siege; 76,000 with camps)', 1, 'Siege_of_Budapest'),
    ('Naples', 'ITA', 40.85, 14.27, [20000, 25000], 'bombing', '1940-11-01', 'Bombing of Naples infobox', 1, 'Bombing_of_Naples_in_World_War_II'),
    ('Rome', 'ITA', 41.90, 12.50, [3000, 5000], 'bombing', '1943-07-19', 'Bombing of Rome infobox', 1, 'Bombing_of_Rome_in_World_War_II'),
    ('Kiev (Babi Yar)', 'SUN', 50.47, 30.45, [100000, 150000], 'massacre', '1941-09-29', 'Babi Yar article (killed there during the occupation)', 1, 'Babi_Yar'),
    ('Hong Kong', 'GBR', 22.28, 114.16, 4000, 'battle', '1941-12-08', 'Battle of Hong Kong infobox', 1, 'Battle_of_Hong_Kong'),
    ('Malta', 'GBR', 35.90, 14.51, 1300, 'siege', '1940-06-11', 'Siege of Malta infobox', 1, 'Siege_of_Malta_(World_War_II)'),
    ('Darwin', 'AUS', -12.46, 130.84, 236, 'bombing', '1942-02-19', 'Bombing of Darwin infobox (all killed, military and civilian)', 1, 'Bombing_of_Darwin'),
]

# Top German aces (the fetched Wikipedia lists give totals only for heavy-bomber killers), French aces (the list gives no
# totals), and night fighters. Totals as in Obermaier and the usual references.
EXTRA_ACES = [
    ('Erich Hartmann', 'DEU', 352, 'JG 52', 'Bf 109', 'Survived'), ('Gerhard Barkhorn', 'DEU', 301, 'JG 52', 'Bf 109', 'Survived'),
    ('Günther Rall', 'DEU', 275, 'JG 52', 'Bf 109', 'Survived'), ('Otto Kittel', 'DEU', 267, 'JG 54', 'Fw 190', 'KIA'),
    ('Walter Nowotny', 'DEU', 258, 'JG 54', 'Fw 190, Me 262', 'KIA'), ('Wilhelm Batz', 'DEU', 237, 'JG 52', 'Bf 109', 'Survived'),
    ('Theodor Weissenberger', 'DEU', 208, 'JG 5, JG 7', 'Bf 109, Me 262', 'Survived'), ('Hans Philipp', 'DEU', 206, 'JG 54, JG 1', 'Bf 109, Fw 190', 'KIA'),
    ('Walter Schuck', 'DEU', 206, 'JG 5, JG 7', 'Bf 109, Me 262', 'Survived'), ('Anton Hafner', 'DEU', 204, 'JG 51', 'Bf 109', 'KIA'),
    ('Helmut Lipfert', 'DEU', 203, 'JG 52', 'Bf 109', 'Survived'), ('Walter Krupinski', 'DEU', 197, 'JG 52, JG 11, JV 44', 'Bf 109, Me 262', 'Survived'),
    ('Joachim Brendel', 'DEU', 189, 'JG 51', 'Fw 190', 'Survived'), ('Max Stotz', 'DEU', 189, 'JG 54', 'Bf 109', 'MIA'),
    ('Joachim Kirschner', 'DEU', 188, 'JG 3, JG 27', 'Bf 109', 'KIA'), ('Kurt Brändle', 'DEU', 180, 'JG 53, JG 3', 'Bf 109', 'KIA'),
    ('Günther Josten', 'DEU', 178, 'JG 51', 'Fw 190', 'Survived'), ('Johannes Steinhoff', 'DEU', 176, 'JG 52, JG 77, JG 7, JV 44', 'Bf 109, Me 262', 'Survived'),
    ('Günther Schack', 'DEU', 174, 'JG 51', 'Bf 109, Fw 190', 'Survived'), ('Heinz Schmidt', 'DEU', 173, 'JG 52', 'Bf 109', 'MIA'),
    ('Hans-Joachim Marseille', 'DEU', 158, 'JG 27', 'Bf 109', 'KIFA'), ('Heinz-Wolfgang Schnaufer', 'DEU', 121, 'NJG 1, NJG 4', 'Bf 110', 'Survived'),
    ('Helmut Lent', 'DEU', 110, 'NJG 1, NJG 3', 'Bf 110', 'KIFA'), ('Werner Mölders', 'DEU', 101, 'JG 53, JG 51', 'Bf 109', 'KIFA'),
    ('Adolf Galland', 'DEU', 104, 'JG 26, JV 44', 'Bf 109, Me 262', 'Survived'),
    ('Pierre Clostermann', 'FRA', 33, 'No. 602 Sqn RAF, No. 3 Sqn RAF', 'Spitfire, Tempest', 'Survived'),
    ('Marcel Albert', 'FRA', 23, 'Normandie-Niemen', 'Yak-9', 'Survived'), ('Jean Demozay', 'FRA', 21, 'No. 91 Sqn RAF', 'Spitfire', 'KIFA'),
    ('Pierre Le Gloan', 'FRA', 18, 'GC III/6', 'D.520', 'KIFA'), ('Edmond Marin la Meslée', 'FRA', 16, 'GC I/5', 'Hawk 75', 'KIA'),
    ('Roland de la Poype', 'FRA', 16, 'Normandie-Niemen', 'Yak-9', 'Survived'), ('Jean Accart', 'FRA', 12, 'GC I/5', 'Hawk 75', 'Survived'),
    ('Saburō Sakai', 'JPN', 64, 'Tainan Air Group', 'A6M Zero', 'Survived'),
]
EXTRA_SRC = 'Obermaier, Die Ritterkreuzträger der Luftwaffe; Toliver & Constable; Shores; usual references (from memory)'

# Main aircraft for well-known aces (memory).
AC = {'Erich Hartmann': 'Bf 109', 'Heinrich Bär': 'Bf 109, Fw 190, Me 262', 'Erich Rudorffer': 'Bf 109, Fw 190, Me 262', 'Hermann Graf': 'Bf 109',
      'Heinrich Ehrler': 'Bf 109, Me 262', 'Ivan Kozhedub': 'La-5, La-7', 'Alexander Pokryshkin': 'P-39 Airacobra', 'Grigory Rechkalov': 'P-39 Airacobra',
      'Nikolai Gulaev': 'P-39 Airacobra', 'Richard I. Bong': 'P-38 Lightning', 'Thomas B. McGuire Jr.': 'P-38 Lightning', 'David McCampbell': 'F6F Hellcat',
      'Gregory Boyington': 'F4U Corsair', 'Francis S. Gabreski': 'P-47 Thunderbolt', 'Robert S. Johnson': 'P-47 Thunderbolt', 'James Edgar Johnson': 'Spitfire',
      'Marmaduke Pattle': 'Gladiator, Hurricane', 'Adolph Malan': 'Spitfire', 'Brendan Eamon Fergus Finucane': 'Spitfire', 'George Beurling': 'Spitfire',
      'Clive Caldwell': 'Tomahawk, Kittyhawk, Spitfire', 'Ilmari Juutilainen': 'Brewster Buffalo, Bf 109', 'Hans Wind': 'Brewster Buffalo, Bf 109',
      'Hiroyoshi Nishizawa': 'A6M Zero', 'Teresio Martinoli': 'MC.202', 'Constantin Cantacuzino': 'IAR 80, Bf 109', 'Stanisław Skalski': 'Hurricane, Spitfire',
      'William Vale': 'Gladiator, Hurricane', 'Dezső Szentgyörgyi': 'Bf 109', 'Satoru Anabuki': 'Ki-43 Hayabusa'}

# Air force strength by year. kind: 'inventory' (all aircraft on hand), 'combat' (combat aircraft), 'operational' (first-line operational).
STRENGTH = [
    ('USA', 1939, 800, 'first-line', 'Wikipedia: United States Army Air Forces (first-line combat aircraft, Sept 1939)', 1),
    ('USA', 1941, 12297, 'inventory', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1942, 33304, 'inventory', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1943, 64232, 'inventory', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1944, 72726, 'inventory', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1945, 63715, 'inventory', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Aug)', 1),
    ('USA', 1941, 4477, 'combat', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1942, 11607, 'combat', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1943, 27448, 'combat', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1944, 41961, 'combat', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Dec)', 1),
    ('USA', 1945, 41163, 'combat', 'AAF Statistical Digest via Wikipedia: United States Army Air Forces (31 Aug)', 1),
    ('DEU', 1939, 4201, 'operational', 'Wikipedia: Luftwaffe (operational aircraft, September 1939)', 1),
    ('DEU', 1940, 4782, 'operational', 'Luftwaffe front-line strength, 10 May 1940 (approximate; Murray, Strategy for Defeat)', 0),
    ('DEU', 1941, 4300, 'operational', 'Luftwaffe front-line strength, June 1941, all fronts (approximate; Murray)', 0),
    ('GBR', 1939, 1911, 'first-line', 'RAF metropolitan first-line strength, September 1939 (approximate; Richards, Royal Air Force 1939–1945)', 0),
    ('SUN', 1941, 7133, 'first-line', 'Combat aircraft in the western military districts, 22 June 1941 (approximate; Glantz)', 0),
]

# Aircraft lost by year, all causes.
LOSSES = [
    ('SUN', 1941, 17900, 'Krivosheev, Soviet Casualties and Combat Losses (from memory; combat and non-combat)', 0),
    ('SUN', 1942, 12100, 'Krivosheev (from memory)', 0), ('SUN', 1943, 22500, 'Krivosheev (from memory)', 0),
    ('SUN', 1944, 24800, 'Krivosheev (from memory)', 0), ('SUN', 1945, 11000, 'Krivosheev (from memory)', 0),
]
