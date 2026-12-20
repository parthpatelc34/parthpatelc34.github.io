from bcommon import B, L
WF = 'Western Front (World War II)'
NC = 'Operation Overlord'
PW = 'Pacific War'
GC = 'Guadalcanal campaign'
NG = 'New Guinea campaign'
BU = 'Burma campaign'
PB = 'Air raids on Japan'
PH = 'Philippines campaign (1944–1945)'

# ---------------- North-West Europe 1944-45 ----------------
B('Operation Overlord', '1944-06-06', '1944-08-30', (49.2, -0.6), 'W', NC, 'A', 'operation', 'USA GBR CAN FRA POL AUS NZL', 'DEU',
  'Dwight D. Eisenhower;Bernard Montgomery;Omar Bradley;Arthur Tedder', 'Gerd von Rundstedt;Erwin Rommel;Günther von Kluge;Walter Model', ([1452000, 2052299], [380000, 640000]),
  (L(k=72911, w=153475, t=226386), L(t=[400000, 530000])), 'Allied liberation of north-west France',
  'The Battle of Normandy, from D-Day to the Seine. The Allies established a second front in Europe, destroyed two German armies and liberated Paris.',
  turn=True, civ=[13632, 20000],
  note='Allied k includes missing.',
  figs=[('Wikipedia infobox', 226386, [400000, 450000]), ('Zetterling, Normandy 1944 (2000)', None, [290000, 290000], 'German casualties to 31 Aug'), ('Hastings, Overlord', None, 450000)],
  src=['Zetterling, Normandy 1944 (2000)', 'Hastings, Overlord (1984)'])
B('Normandy landings', '1944-06-06', '1944-06-06', (49.34, -0.6), 'W', NC, 'A', 'amphibious', 'USA GBR CAN FRA POL NOR', 'DEU',
  'Dwight D. Eisenhower;Bernard Montgomery;Bertram Ramsay', 'Erwin Rommel;Friedrich Dollmann', (156000, 50350),
  (L(k=4414, t=[10000, 12000]), L(t=[4000, 9000])), 'Beachheads established on all five beaches',
  'D-Day, the largest seaborne invasion in history, landed some 156,000 troops by sea and air. Omaha Beach saw the heaviest losses.',
  turn=True, ships=6939, figs=[('D-Day Memorial Foundation', 4414, None, 'Allied dead confirmed'), ('Wikipedia infobox', [10000, 12000], [4000, 9000])])
B('Battle of Caen', '1944-06-06', '1944-08-06', (49.18, -0.37), 'W', NC, 'A', 'battle', 'GBR CAN', 'DEU',
  'Bernard Montgomery;Miles Dempsey;Harry Crerar', 'Leo Geyr von Schweppenburg;Sepp Dietrich', None, None,
  'Caen taken after two months; German armour pinned', 'A D-Day objective that took two months to capture. The fighting drew most German panzer divisions onto the British and Canadian front, helping the US breakout.', civ=[2000, 3000])
B('Battle of Cherbourg', '1944-06-06', '1944-06-30', (49.63, -1.62), 'W', NC, 'A', 'battle', 'USA', 'DEU',
  'J. Lawton Collins', 'Karl-Wilhelm von Schlieben', None, (L(t=22119), L(c=39000)),
  'Port captured but demolished', 'The Allies needed a deep-water port; the Germans wrecked Cherbourg so thoroughly it took weeks to reopen.')
B('Operation Cobra', '1944-07-25', '1944-07-31', (49.1, -1.1), 'W', NC, 'A', 'operation', 'USA', 'DEU',
  'Omar Bradley;J. Lawton Collins', 'Günther von Kluge;Paul Hausser', None, None, 'US breakout from Normandy',
  'A carpet bombing followed by an armoured thrust tore open the German line at Saint-Lô. Patton\'s Third Army then swept into Brittany and east.')
B('Falaise pocket', '1944-08-12', '1944-08-21', (48.89, -0.19), 'W', NC, 'A', 'battle', 'USA GBR CAN POL FRA', 'DEU',
  'Bernard Montgomery;Omar Bradley;Harry Crerar;Stanisław Maczek', 'Walter Model;Günther von Kluge;Paul Hausser', None,
  (None, L(k=[10000, 15000], c=[40000, 50000])), 'German Seventh Army and Fifth Panzer Army largely destroyed',
  'The Allies encircled the German forces in Normandy; perhaps 20,000–50,000 escaped without most of their equipment. Eisenhower described the killing ground as one of the greatest "fields of slaughter" of the war.')
B('Operation Dragoon', '1944-08-15', '1944-09-14', (43.3, 6.6), 'W', 'Southern France campaign', 'A', 'amphibious', 'USA FRA', 'DEU',
  'Jacob Devers;Alexander Patch;Jean de Lattre de Tassigny', 'Johannes Blaskowitz;Friedrich Wiese', None, (L(t=17000), L(c=[131250, 131250], t=[143250, 158000])),
  'Southern France liberated; Marseille and Toulon taken', 'The second Allied invasion of France, largely by Free French forces. It opened Mediterranean ports that supplied a large share of Allied needs.')
B('Liberation of Paris', '1944-08-19', '1944-08-25', (48.86, 2.35), 'W', NC, 'A', 'uprising', 'FRA USA', 'DEU',
  'Philippe Leclerc;Henri Rol-Tanguy;Raymond O. Barton', 'Dietrich von Choltitz', None, (L(k=[800, 1000]), L(k=[3200, 3200], c=12800)),
  'Paris liberated; Choltitz surrenders', 'A Resistance uprising followed by the arrival of Leclerc\'s 2nd Armoured Division. Choltitz did not carry out Hitler\'s order to destroy the city.')
B('Operation Market Garden', '1944-09-17', '1944-09-25', (51.98, 5.9), 'W', WF, 'X', 'operation', 'GBR USA POL CAN NLD', 'DEU',
  'Bernard Montgomery;Brian Horrocks;Frederick Browning;Roy Urquhart', 'Walter Model;Kurt Student;Wilhelm Bittrich', None,
  (L(t=[15326, 17200]), L(t=[3300, 13300])), 'Allies fail to secure a Rhine crossing at Arnhem',
  'The largest airborne operation to that date sought to seize bridges up to the Rhine. The British 1st Airborne Division was destroyed at Arnhem, "a bridge too far".',
  figs=[('Wikipedia infobox', [15326, 17200], [3300, 13300]), ('Middlebrook, Arnhem 1944 (1994)', None, 3300), ('Kershaw, It Never Snows in September', None, [6400, 8000])],
  src=['Middlebrook, Arnhem 1944 (1994)'])
B('Battle of the Scheldt', '1944-10-02', '1944-11-08', (51.4, 3.8), 'W', WF, 'A', 'battle', 'CAN GBR POL', 'DEU',
  'Guy Simonds;Harry Crerar', 'Gustav-Adolf von Zangen', None, (L(t=12873), L(c=41043)),
  'Approaches to Antwerp cleared', 'First Canadian Army cleared the flooded estuary so the port of Antwerp could open, easing the Allies\' supply crisis.')
B('Battle of Aachen', '1944-10-02', '1944-10-21', (50.78, 6.08), 'W', WF, 'A', 'battle', 'USA', 'DEU',
  'Courtney Hodges;Clarence R. Huebner', 'Gerhard Wilck', (100000, 13000), (L(t=5000), L(t=5000, c=5600)),
  'First German city captured by the Allies', 'Hard urban fighting for Charlemagne\'s capital, a symbolic first breach of the Reich\'s frontier.')
B('Battle of Hürtgen Forest', '1944-09-19', '1945-02-10', (50.71, 6.38), 'W', WF, 'X', 'battle', 'USA', 'DEU',
  'Courtney Hodges;Omar Bradley', 'Walter Model;Erich Straube', (120000, 80000),
  (L(t=[33000, 55000]), L(t=28000)), 'Costly American advance; German defensive success',
  'The longest battle on German soil fought by the US Army. Dense forest negated American advantages in armour and air power.',
  figs=[('Wikipedia infobox', [33000, 55000], 28000), ('MacDonald, The Siegfried Line Campaign', 24000, None, 'battle casualties; plus c. 9,000 non-battle')],
  src=['MacDonald, The Siegfried Line Campaign (1963)'])
B('Battle of the Bulge', '1944-12-16', '1945-01-25', (50.2, 5.9), 'W', WF, 'A', 'battle', 'USA GBR FRA BEL', 'DEU',
  'Dwight D. Eisenhower;Omar Bradley;George S. Patton;Bernard Montgomery', 'Walter Model;Gerd von Rundstedt;Hasso von Manteuffel;Sepp Dietrich',
  ([610000, 610000], [450000, 450000]), (L(k=19000, w=47500, m=23000, t=[75482, 89500]), L(t=[63222, 98024])),
  'German Ardennes offensive defeated', 'Hitler\'s last major gamble in the West broke through thin US lines in the Ardennes. Stubborn defence at St. Vith and Bastogne, and Allied air power once the weather cleared, stopped it short of the Meuse.',
  turn=True, civ=3000, tanksA=[2400, 2400], tanksX=[1214, 1214],
  note='Strengths are peak; US lost about 89,500 casualties in the official tally.',
  figs=[('US Army (MacDonald)', 89500, None), ('US Dept of Defense', 75482, None), ('Wikipedia infobox', None, [63222, 98024]), ('German OKW', None, 67200)],
  src=['MacDonald, A Time for Trumpets (1985)', 'Cole, The Ardennes (1965)'])
B('Siege of Bastogne', '1944-12-20', '1944-12-27', (50.0, 5.72), 'W', WF, 'A', 'siege', 'USA', 'DEU',
  'Anthony McAuliffe;George S. Patton', 'Heinrich von Lüttwitz', (22800, 54000), (L(t=[3000, 3000]), None),
  'Siege relieved by Patton\'s Third Army', 'The 101st Airborne and armoured units held the road hub; McAuliffe answered a surrender demand with "Nuts!".')
B('Operation Nordwind', '1944-12-31', '1945-01-25', (48.9, 7.7), 'W', WF, 'A', 'operation', 'USA FRA', 'DEU',
  'Jacob Devers;Alexander Patch', 'Johannes Blaskowitz;Heinrich Himmler', None, (L(t=[11609, 15600]), L(t=23000)),
  'Last German offensive in the West contained', 'A German attack in Alsace and Lorraine that won ground but failed to destroy US Seventh Army.')
B('Colmar Pocket', '1945-01-20', '1945-02-09', (48.08, 7.36), 'W', WF, 'A', 'battle', 'FRA USA', 'DEU',
  'Jean de Lattre de Tassigny;Frank W. Milburn', 'Siegfried Rasp', None, (L(t=[18000, 21000]), L(t=[22000, 38500])),
  'Last German bridgehead west of the Rhine in Alsace eliminated', 'French First Army with US support cleared the pocket in winter conditions.')
B('Operation Veritable', '1945-02-08', '1945-03-11', (51.75, 6.1), 'W', WF, 'A', 'operation', 'CAN GBR', 'DEU',
  'Harry Crerar;Brian Horrocks', 'Alfred Schlemm', None, (L(t=15634), L(t=[44000, 44000])),
  'Reichswald cleared; Allies reach the Rhine', 'A grinding offensive through flooded ground and forest between the Maas and Rhine, completed with the US Operation Grenade.')
B('Battle of Remagen', '1945-03-07', '1945-03-25', (50.58, 7.24), 'W', WF, 'A', 'battle', 'USA', 'DEU',
  'Courtney Hodges;William M. Hoge', 'Walter Model', None, None, 'Ludendorff Bridge captured intact',
  'US troops seized the last standing bridge over the Rhine, gaining an unexpected foothold on the east bank. The bridge collapsed ten days later.')
B('Operation Plunder', '1945-03-23', '1945-03-27', (51.66, 6.62), 'W', WF, 'A', 'operation', 'GBR CAN USA', 'DEU',
  'Bernard Montgomery;Miles Dempsey;William Hood Simpson', 'Johannes Blaskowitz', None, (L(t=[3968, 3968]), None),
  'Rhine crossed at Rees and Wesel', 'A massive set-piece assault crossing of the Rhine, supported by the airborne Operation Varsity.')
B('Operation Varsity', '1945-03-24', '1945-03-24', (51.7, 6.65), 'W', WF, 'A', 'airborne' if False else 'operation', 'USA GBR CAN', 'DEU',
  'Matthew Ridgway;Eric Bols;William Miley', 'Alfred Schlemm', (16870, None), (L(t=[2378, 3000]), None),
  'Airborne divisions secure the east bank', 'The largest single-day airborne operation in history, landing two divisions directly onto German positions beyond the Rhine.')
B('Ruhr pocket', '1945-04-01', '1945-04-18', (51.45, 7.5), 'W', 'Western Allied invasion of Germany', 'A', 'battle', 'USA', 'DEU',
  'Omar Bradley;Courtney Hodges;William Hood Simpson', 'Walter Model', None, (L(t=10000), L(c=317000)),
  'Army Group B surrenders; Model commits suicide', 'US armies encircled Germany\'s industrial heartland, taking more than 300,000 prisoners — more than at Stalingrad or Tunis.')
B('Western Allied invasion of Germany', '1945-03-22', '1945-05-08', (51.0, 10.0), 'W', 'Western Allied invasion of Germany', 'A', 'operation', 'USA GBR CAN FRA', 'DEU',
  'Dwight D. Eisenhower;Bernard Montgomery;Omar Bradley;Jacob Devers', 'Albert Kesselring;Walter Model', ([4000000, 4500000], None),
  None, 'German armies in the West collapse; link-up with Soviets at Torgau 25 April',
  'Allied armies crossed the Rhine and overran western and southern Germany, liberating concentration camps including Buchenwald, Bergen-Belsen and Dachau.')

# ---------------- Pacific ----------------
B('Attack on Pearl Harbor', '1941-12-07', '1941-12-07', (21.36, -157.95), 'P', PW, 'X', 'air', 'USA', 'JPN',
  'Husband E. Kimmel;Walter Short', 'Isoroku Yamamoto;Chūichi Nagumo;Mitsuo Fuchida', None,
  (L(k=2335, w=1143), L(k=64, c=1)), 'US Pacific Fleet battleships crippled; US enters the war',
  'Japanese carrier aircraft sank or damaged eight battleships and destroyed 188 aircraft. The surprise attack brought the United States into the war, while the US carriers, at sea, escaped.',
  turn=True, civ=68, aircraftX=353,
  note='US losses: 2,403 dead including 68 civilians; 18 ships sunk or damaged. Japan lost 29 aircraft and 5 midget submarines.',
  src=['Prange, At Dawn We Slept (1981)'])
B('Battle of Wake Island', '1941-12-08', '1941-12-23', (19.29, 166.62), 'P', PW, 'X', 'battle', 'USA', 'JPN',
  'Winfield S. Cunningham;James Devereux', 'Sadamichi Kajioka', (527, 2500), (L(k=52, c=433), L(k=[820, 820])),
  'Wake captured after an initial Japanese repulse', 'The garrison repelled the first landing, sinking two destroyers — a rare early setback for Japan.')
B('Battle of Hong Kong', '1941-12-08', '1941-12-25', (22.28, 114.16), 'P', PW, 'X', 'battle', 'GBR CAN IND', 'JPN',
  'Mark Aitchison Young;Christopher Maltby', 'Takashi Sakai', (14000, 52000), (L(k=[2113, 2113], w=2300, c=10000), L(k=[675, 1996], w=[2079, 6000])),
  'Hong Kong surrenders on Christmas Day', 'The colony fell after 18 days. Massacres of prisoners and nurses followed, as did a harsh 44-month occupation.')
B('Sinking of Prince of Wales and Repulse', '1941-12-10', '1941-12-10', (3.57, 104.47), 'P', 'Malayan campaign', 'X', 'naval', 'GBR', 'JPN',
  'Tom Phillips', 'Sadaichi Matsunaga', None, (L(k=840), L(k=18)), 'Two British capital ships sunk by aircraft',
  'The first capital ships sunk at sea solely by air power. Churchill wrote he never received a more direct shock.')
B('Malayan campaign', '1941-12-08', '1942-01-31', (4.0, 101.5), 'B', 'Malayan campaign', 'X', 'operation', 'GBR IND AUS', 'JPN',
  'Arthur Percival', 'Tomoyuki Yamashita', (140000, 70000), (L(t=[50000, 50000]), L(k=1793, w=2772)),
  'Japan conquers Malaya in 55 days', 'Yamashita\'s outnumbered troops used speed, bicycles and outflanking landings to drive the British down the peninsula to Singapore.')
B('Battle of Singapore', '1942-02-08', '1942-02-15', (1.35, 103.82), 'B', 'Malayan campaign', 'X', 'battle', 'GBR IND AUS', 'JPN',
  'Arthur Percival', 'Tomoyuki Yamashita', (85000, 36000), (L(k=5000, w=5000, c=80000), L(k=1714, w=3378)),
  'Largest British surrender in history', 'About 80,000 British, Indian and Australian troops surrendered to a smaller Japanese force. Churchill called it the "worst disaster" in British military history; thousands of Chinese civilians were killed in the Sook Ching massacre.',
  turn=True, civ=[25000, 50000])
B('Philippines campaign (1941–1942)', '1941-12-08', '1942-05-08', (15.0, 121.0), 'P', PW, 'X', 'operation', 'USA PHL', 'JPN',
  'Douglas MacArthur;Jonathan Wainwright', 'Masaharu Homma', (151000, 129435), (L(k=25000, w=21000, c=100000), L(k=[4130, 4130], w=[6808, 6808])),
  'Japan conquers the Philippines', 'The longest resistance to Japan\'s 1941–42 offensive. MacArthur left for Australia, vowing "I shall return".')
B('Battle of Bataan', '1942-01-07', '1942-04-09', (14.6, 120.5), 'P', PW, 'X', 'battle', 'USA PHL', 'JPN',
  'Douglas MacArthur;Jonathan Wainwright;Edward P. King', 'Masaharu Homma', (79500, 75000), (L(c=[75000, 80000]), L(t=[7000, 7000])),
  'Bataan surrenders; Death March follows', 'Starved and sick, the defenders surrendered on 9 April. Thousands died on the Bataan Death March to prison camps.')
B('Battle of Corregidor', '1942-05-05', '1942-05-06', (14.38, 120.58), 'P', PW, 'X', 'battle', 'USA PHL', 'JPN',
  'Jonathan Wainwright', 'Masaharu Homma', (13000, 75000), (L(k=800, c=11000), L(k=[900, 900])),
  'Corregidor surrenders; organised US resistance in the Philippines ends', 'The island fortress at the mouth of Manila Bay fell after heavy bombardment.')
B('Dutch East Indies campaign', '1941-12-08', '1942-03-09', (-3.0, 110.0), 'P', PW, 'X', 'operation', 'NLD USA GBR AUS', 'JPN',
  'Archibald Wavell;Hein ter Poorten;Conrad Helfrich', 'Hitoshi Imamura;Ibō Takahashi', None, None,
  'Japan seizes the oil-rich Indies', 'The oil of Borneo, Sumatra and Java was Japan\'s main war aim in the south. ABDA command collapsed in three months.')
B('Battle of the Java Sea', '1942-02-27', '1942-02-27', (-6.0, 112.0), 'P', PW, 'X', 'naval', 'NLD USA GBR AUS', 'JPN',
  'Karel Doorman', 'Takeo Takagi', None, (L(k=2300), L(k=[36, 36])),
  'Allied ABDA fleet destroyed', 'Doorman\'s mixed squadron was destroyed by Japanese cruisers using long-range torpedoes. Java was invaded days later.')
B('Bombing of Darwin', '1942-02-19', '1942-02-19', (-12.46, 130.84), 'P', PW, 'X', 'air', 'AUS USA', 'JPN',
  'David Blake', 'Mitsuo Fuchida;Chūichi Nagumo', None, (L(k=[235, 251]), L(k=[2, 2])),
  'Port and airfield wrecked', 'The largest attack ever on Australia, by the same carrier force that struck Pearl Harbor.')
B('Indian Ocean raid', '1942-03-31', '1942-04-10', (7.0, 81.0), 'P', PW, 'X', 'naval', 'GBR AUS NLD', 'JPN',
  'James Somerville', 'Chūichi Nagumo', None, None, 'British Eastern Fleet withdraws to East Africa',
  'Japanese carriers raided Ceylon, sinking the carrier Hermes and two cruisers. It marked the furthest west reach of Japanese naval power.')
B('Doolittle Raid', '1942-04-18', '1942-04-18', (35.69, 139.69), 'G', PB, 'A', 'bombing', 'USA', 'JPN',
  'Jimmy Doolittle;William Halsey', '', (80, None), (L(k=3, c=8), None), 'Symbolic strike on Tokyo',
  'Sixteen B-25s flew from USS Hornet to bomb Tokyo and other cities. The raid did little damage but boosted US morale and pushed Japan into the Midway operation.', civ=50)
B('Battle of the Coral Sea', '1942-05-04', '1942-05-08', (-15.0, 155.0), 'P', 'New Guinea campaign', 'A', 'naval', 'USA AUS', 'JPN',
  'Frank Jack Fletcher;John Crace', 'Shigeyoshi Inoue;Takeo Takagi', None, (L(k=656), L(k=966)),
  'Tactical Japanese edge, strategic Allied victory; Port Moresby invasion called off',
  'The first naval battle in which the opposing ships never sighted each other. Japan sank USS Lexington but lost the light carrier Shōhō and two fleet carriers were knocked out of Midway.',
  aircraftA=69, aircraftX=92, note='aircraft fields = aircraft lost.')
B('Battle of Midway', '1942-06-04', '1942-06-07', (28.2, -177.35), 'P', PW, 'A', 'naval', 'USA', 'JPN',
  'Chester W. Nimitz;Frank Jack Fletcher;Raymond Spruance', 'Isoroku Yamamoto;Chūichi Nagumo', None,
  (L(k=307), L(k=3057, c=37)), 'Four Japanese fleet carriers sunk',
  'Forewarned by codebreakers, US carrier aircraft sank Akagi, Kaga, Sōryū and Hiryū, at the cost of Yorktown. Japan lost its offensive striking power and the initiative in the Pacific.',
  turn=True, aircraftA=150, aircraftX=248, note='aircraft fields = aircraft lost.', src=['Parshall & Tully, Shattered Sword (2005)'])
B('Battle of Attu', '1943-05-11', '1943-05-30', (52.85, 173.2), 'P', 'Aleutian Islands campaign', 'A', 'battle', 'USA CAN', 'JPN',
  'Albert E. Brown;Eugene Landrum', 'Yasuyo Yamasaki', (15000, 2900), (L(k=549, w=1148), L(k=2351, c=28)),
  'Attu recaptured; garrison dies in a final banzai charge', 'The only land battle fought on US-incorporated territory in the war, in freezing fog and mud.')
B('Kokoda Track campaign', '1942-07-21', '1942-11-16', (-8.9, 147.73), 'P', NG, 'A', 'battle', 'AUS USA', 'JPN',
  'Sydney Rowell;Arnold Potts;Edmund Herring', 'Tomitarō Horii', (30000, 13500), (L(k=625, w=1055), L(t=[2050, 2050])),
  'Japanese overland advance on Port Moresby reversed', 'Australian troops fought along a jungle track over the Owen Stanley Range, pushing the Japanese back to the north coast. It holds a central place in Australian memory.')
B('Battle of Milne Bay', '1942-08-25', '1942-09-07', (-10.37, 150.47), 'P', NG, 'A', 'battle', 'AUS USA', 'JPN',
  'Cyril Clowes', 'Shōjirō Hayashi', (8824, 2800), (L(k=167, w=206), L(k=[625, 625], w=311)),
  'First outright defeat of a Japanese land force', 'Australian troops defeated a Japanese amphibious landing at the tip of New Guinea.')
B('Battle of Buna–Gona', '1942-11-16', '1943-01-22', (-8.66, 148.39), 'P', NG, 'A', 'battle', 'AUS USA', 'JPN',
  'Douglas MacArthur;Robert Eichelberger;Edmund Herring', 'Yosuke Yokoyama', (20000, 6500), (L(k=2700, w=[5000, 5000]), L(k=[7000, 7000], c=200)),
  'Japanese beachheads on New Guinea destroyed', 'Costly attacks on fortified positions amid tropical disease; casualty rates exceeded those of Guadalcanal.')
B('Guadalcanal campaign', '1942-08-07', '1943-02-09', (-9.43, 160.0), 'P', GC, 'A', 'battle', 'USA AUS NZL GBR', 'JPN',
  'Robert L. Ghormley;William Halsey;Alexander Vandegrift;Alexander Patch', 'Isoroku Yamamoto;Harukichi Hyakutake;Gunichi Mikawa', (60000, 36200),
  (L(k=[7100, 7100], c=4), L(k=[19200, 31000], c=1000)), 'Japan evacuates Guadalcanal',
  'Six months of land, sea and air battles for an airfield in the Solomons. Japanese losses of ships, aircraft and experienced pilots could not be replaced; it was the first major Allied land offensive in the Pacific.',
  turn=True, figs=[('Wikipedia infobox', 7100, [19200, 19200], 'dead'), ('Frank, Guadalcanal (1990)', 7100, [25000, 31000], 'dead incl. disease')],
  src=['Frank, Guadalcanal (1990)'])
B('Battle of Savo Island', '1942-08-08', '1942-08-09', (-9.13, 159.81), 'P', GC, 'X', 'naval', 'USA AUS', 'JPN',
  'Richmond K. Turner;Victor Crutchley', 'Gunichi Mikawa', None, (L(k=1077), L(k=[58, 129])),
  'Four Allied heavy cruisers sunk in a night action', 'The worst defeat at sea in US Navy history. Mikawa, however, withdrew without attacking the transports.')
B('Battle of the Eastern Solomons', '1942-08-24', '1942-08-25', (-6.25, 161.5), 'P', GC, 'A', 'naval', 'USA', 'JPN',
  'Frank Jack Fletcher', 'Chūichi Nagumo;Nobutake Kondō', None, (L(k=90), L(k=290)),
  'Japanese reinforcement convoy turned back', 'The third carrier battle of the war; the light carrier Ryūjō was sunk and Enterprise damaged.')
B('Battle of Edson\'s Ridge', '1942-09-12', '1942-09-14', (-9.47, 160.04), 'P', GC, 'A', 'battle', 'USA', 'JPN',
  'Merritt A. Edson', 'Kiyotake Kawaguchi', (840, 3000), (L(k=80, w=[100, 200]), L(k=[830, 830])),
  'Japanese attack on Henderson Field repulsed', 'Marine raiders and paratroopers held a ridge south of the airfield against night attacks.')
B('Battle of the Santa Cruz Islands', '1942-10-25', '1942-10-27', (-8.6, 166.3), 'P', GC, 'X', 'naval', 'USA', 'JPN',
  'Thomas C. Kinkaid;William Halsey', 'Nobutake Kondō;Chūichi Nagumo', None, (L(k=266), L(k=[400, 500])),
  'Japanese tactical victory; USS Hornet sunk', 'Japan won the exchange of ships but lost so many experienced aircrew that its carriers withdrew for months.')
B('Naval Battle of Guadalcanal', '1942-11-12', '1942-11-15', (-9.2, 159.9), 'P', GC, 'A', 'naval', 'USA', 'JPN',
  'William Halsey;Daniel J. Callaghan;Willis A. Lee', 'Isoroku Yamamoto;Hiroaki Abe;Nobutake Kondō', None, (L(k=1732), L(k=1900)),
  'Decisive US victory; Japanese reinforcement convoy destroyed', 'Two night battles in "Ironbottom Sound" cost both sides heavily; Japan lost two battleships and gave up major efforts to retake Guadalcanal.')
B('Battle of the Bismarck Sea', '1943-03-02', '1943-03-04', (-7.25, 148.25), 'P', NG, 'A', 'air', 'USA AUS', 'JPN',
  'George Kenney', 'Masatomi Kimura;Gunichi Mikawa', None, (L(k=13), L(k=[2890, 2890])),
  'Japanese convoy to Lae destroyed', 'Skip-bombing Allied aircraft sank all eight transports and four destroyers. Japan stopped running large convoys within range of Allied air power.')
B('Operation Vengeance', '1943-04-18', '1943-04-18', (-6.73, 155.4), 'P', 'Solomon Islands campaign', 'A', 'air', 'USA', 'JPN',
  'John W. Mitchell', 'Isoroku Yamamoto', (18, 12), (L(k=1), L(k=19)), 'Admiral Yamamoto killed',
  'Codebreakers learned Yamamoto\'s itinerary and P-38s shot down his aircraft over Bougainville.')
B('New Georgia campaign', '1943-06-20', '1943-10-07', (-8.25, 157.25), 'P', 'Solomon Islands campaign', 'A', 'battle', 'USA NZL', 'JPN',
  'Richmond K. Turner;Oscar Griswold', 'Minoru Sasaki', None, (L(k=1195, w=4100), L(k=[1671, 1671])),
  'Munda airfield captured', 'A slow and costly jungle campaign in the central Solomons, part of Operation Cartwheel.')
B('Bougainville campaign', '1943-11-01', '1945-08-21', (-6.22, 155.55), 'P', 'Solomon Islands campaign', 'A', 'battle', 'USA AUS NZL', 'JPN',
  'Alexander Vandegrift;Oscar Griswold;Stanley Savige', 'Harukichi Hyakutake;Masatane Kanda', None,
  (L(k=[1243, 1243]), L(k=[18500, 21500])), 'Allied enclave secured; Japanese isolated', 'The landing at Empress Augusta Bay gave the Allies airfields to neutralise Rabaul. Japanese losses to combat, disease and starvation were very heavy.')
B('Operation Cartwheel', '1943-06-30', '1944-03-25', (-4.2, 152.2), 'P', 'Solomon Islands campaign', 'A', 'operation', 'USA AUS NZL', 'JPN',
  'Douglas MacArthur;William Halsey', 'Hitoshi Imamura;Jinichi Kusaka', None, None, 'Rabaul isolated and bypassed',
  'A two-pronged advance through New Guinea and the Solomons that encircled the great Japanese base at Rabaul rather than assault it.')
B('Battle of Tarawa', '1943-11-20', '1943-11-23', (1.35, 172.93), 'P', 'Gilbert and Marshall Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Julian C. Smith;Holland Smith', 'Keiji Shibazaki', (35000, 4836), (L(k=[1009, 1696], w=2101), L(k=4690, c=146)),
  'Betio captured after 76 hours', 'The first US offensive against a heavily defended atoll. Heavy losses on the reef led to major improvements in amphibious technique.',
  note='Japanese total includes about 1,200 Korean labourers; 17 Japanese and 129 Koreans captured.')
B('Battle of Kwajalein', '1944-01-31', '1944-02-03', (9.18, 167.42), 'P', 'Gilbert and Marshall Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Richmond K. Turner;Holland Smith', 'Monzo Akiyama', (41446, 8100), (L(k=372, w=1582), L(k=7870, c=105)),
  'Kwajalein atoll secured', 'Lessons from Tarawa paid off: heavy bombardment brought the atoll at a fraction of the cost.')
B('Operation Hailstone', '1944-02-17', '1944-02-18', (7.42, 151.78), 'P', 'Gilbert and Marshall Islands campaign', 'A', 'air', 'USA', 'JPN',
  'Raymond Spruance;Marc Mitscher', 'Masami Kobayashi', None, (L(k=40), L(k=[4500, 4500])), 'Truk neutralised as a fleet base',
  'Carrier raids sank some 250,000 tons of shipping and destroyed about 250 aircraft at Japan\'s "Gibraltar of the Pacific".')
B('Battle of Saipan', '1944-06-15', '1944-07-09', (15.18, 145.75), 'P', 'Mariana and Palau Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Holland Smith;Richmond K. Turner;Raymond Spruance', 'Yoshitsugu Saitō;Chūichi Nagumo', (71000, 31000), (L(k=3426, w=10364), L(k=[24000, 24000], c=921)),
  'Saipan captured; Tojo government falls', 'Its capture put Tokyo within B-29 range. Thousands of Japanese civilians died, many by suicide at Marpi Point.',
  turn=True, civ=[20000, 22000])
B('Battle of the Philippine Sea', '1944-06-19', '1944-06-20', (15.0, 137.0), 'P', 'Mariana and Palau Islands campaign', 'A', 'naval', 'USA', 'JPN',
  'Raymond Spruance;Marc Mitscher', 'Jisaburō Ozawa', None, (L(k=109), L(k=[2987, 3000])),
  'Japanese carrier aviation destroyed', 'The "Great Marianas Turkey Shoot": US fighters and submarines destroyed some 550–645 aircraft and three carriers. Japan\'s naval air arm never recovered.',
  turn=True, aircraftA=123, aircraftX=[550, 645], note='aircraft fields = aircraft lost.')
B('Battle of Guam (1944)', '1944-07-21', '1944-08-10', (13.44, 144.79), 'P', 'Mariana and Palau Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Roy Geiger', 'Takeshi Takashina;Hideyoshi Obata', (59401, 22554), (L(k=1783, w=6010), L(k=18337, c=485)),
  'Guam recaptured', 'The first US territory retaken from Japan; it became a major B-29 base and Pacific Fleet headquarters.')
B('Battle of Tinian', '1944-07-24', '1944-08-01', (15.0, 145.63), 'P', 'Mariana and Palau Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Harry Schmidt', 'Kiyochi Ogata', (41364, 8039), (L(k=328, w=1571), L(k=8010, c=313)),
  'Tinian captured', 'Its airfields launched the B-29s that dropped the atomic bombs.')
B('Battle of Peleliu', '1944-09-15', '1944-11-27', (7.0, 134.24), 'P', 'Mariana and Palau Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'William Rupertus;Roy Geiger', 'Kunio Nakagawa', (47561, 11000), (L(k=[1794, 2336], w=8450), L(k=10695, c=202)),
  'Peleliu captured at very high cost', 'Japan\'s new defence-in-depth in caves foreshadowed Iwo Jima and Okinawa. The 1st Marine Division suffered among the highest casualty rates of the war.')
B('Battle of Leyte Gulf', '1944-10-23', '1944-10-26', (11.0, 125.0), 'P', PH, 'A', 'naval', 'USA AUS', 'JPN',
  'William Halsey;Thomas C. Kinkaid', 'Takeo Kurita;Jisaburō Ozawa;Shōji Nishimura;Kiyohide Shima', None,
  (L(k=[2800, 3000]), L(k=[12500, 12500])), 'Japanese fleet decisively defeated',
  'Arguably the largest naval battle in history. Japan lost four carriers, three battleships and many cruisers and destroyers, and the first organised kamikaze attacks appeared.',
  turn=True, ships=[300, 370], note='Japan lost 28 warships; the US lost 6.', src=['Morison, Leyte (1958)'])
B('Battle of Leyte', '1944-10-17', '1944-12-31', (11.0, 124.85), 'P', PH, 'A', 'battle', 'USA PHL', 'JPN',
  'Douglas MacArthur;Walter Krueger', 'Tomoyuki Yamashita;Sōsaku Suzuki', (200000, 55000), (L(k=3504, w=11991), L(k=[49000, 49000])),
  'Leyte recaptured; "I have returned"', 'MacArthur\'s return to the Philippines. Japan poured reinforcements onto the island and lost most of them.')
B('Battle of Luzon', '1945-01-09', '1945-08-15', (16.0, 120.9), 'P', PH, 'A', 'battle', 'USA PHL MEX', 'JPN',
  'Douglas MacArthur;Walter Krueger', 'Tomoyuki Yamashita', (283000, 262000), (L(k=10380, w=36550), L(k=[205535, 217000])),
  'Most of Luzon retaken', 'The largest US land campaign of the Pacific War. Yamashita held out in the northern mountains until Japan\'s surrender.')
B('Battle of Manila (1945)', '1945-02-03', '1945-03-03', (14.6, 120.98), 'P', PH, 'A', 'battle', 'USA PHL', 'JPN',
  'Oscar Griswold;Robert S. Beightler', 'Sanji Iwabuchi', (35000, 17000), (L(k=1010, w=5565), L(k=16665)),
  'Manila liberated; city destroyed', 'A month of urban fighting and Japanese atrocities killed about 100,000 Filipino civilians and left Manila one of the most devastated cities of the war.',
  civ=[100000, 240000])
B('Battle of Iwo Jima', '1945-02-19', '1945-03-26', (24.78, 141.32), 'P', 'Volcano and Ryukyu Islands campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Holland Smith;Harry Schmidt;Raymond Spruance', 'Tadamichi Kuribayashi', (110000, [20530, 21060]),
  (L(k=6821, w=19217, c=2, t=26040), L(k=[17845, 18375], c=216)),
  'Iwo Jima captured', 'The only Pacific battle in which US casualties exceeded Japanese ones. The flag-raising on Mount Suribachi became an iconic image.',
  figs=[('Wikipedia infobox', 26040, [18061, 18591]), ('Burrell, The Ghosts of Iwo Jima (2006)', 26038, None)])
B('Battle of Okinawa', '1945-04-01', '1945-06-22', (26.33, 127.8), 'P', 'Volcano and Ryukyu Islands campaign', 'A', 'amphibious', 'USA GBR AUS NZL CAN', 'JPN',
  'Simon Bolivar Buckner Jr.;Roy Geiger;Raymond Spruance', 'Mitsuru Ushijima;Isamu Chō', ([541000, 541000], [76000, 120000]),
  (L(k=[12456, 14009], w=[36631, 38916]), L(k=[77166, 110000], c=[7401, 10755])),
  'Okinawa captured after 82 days', 'The largest amphibious assault of the Pacific War and one of its bloodiest battles. Kamikaze attacks sank or damaged hundreds of ships, and a large share of the island\'s civilian population died.',
  turn=True, civ=[40000, 150000],
  figs=[('Wikipedia infobox', [49151, 50000], [84166, 117000]), ('US Army (Appleman)', 49151, 117000), ('Okinawa Prefecture', None, None, '94,000+ civilian dead')],
  src=['Appleman et al., Okinawa: The Last Battle (1948)', 'Feifer, Tennozan (1992)'])
B('Operation Ten-Go', '1945-04-07', '1945-04-07', (30.72, 128.07), 'P', 'Volcano and Ryukyu Islands campaign', 'A', 'naval', 'USA', 'JPN',
  'Marc Mitscher', 'Seiichi Itō', None, (L(k=12), L(k=[3700, 4250])), 'Battleship Yamato sunk',
  'A one-way sortie by the world\'s largest battleship to Okinawa ended under massed US carrier air attack.')
B('Borneo campaign (1945)', '1945-05-01', '1945-08-15', (1.0, 115.0), 'P', PW, 'A', 'amphibious', 'AUS USA NLD', 'JPN',
  'Leslie Morshead;Douglas MacArthur', 'Michiaki Kamada', (75000, 32000), (L(k=[569, 569]), L(k=[4700, 4700])),
  'Tarakan, Labuan and Balikpapan retaken', 'The last major Allied amphibious campaign, conducted chiefly by the Australian I Corps.')

# ---------------- Burma / India ----------------
B('Burma campaign (1942)', '1942-01-15', '1942-05-31', (21.0, 96.0), 'B', BU, 'X', 'operation', 'GBR IND CHN', 'JPN THA',
  'Harold Alexander;William Slim;Joseph Stilwell', 'Shōjirō Iida', None, (L(t=[13463, 13463]), L(t=[4597, 4597])),
  'Japan conquers Burma, cutting the Burma Road', 'The longest retreat in British military history ended in India. The loss of the Burma Road forced supplies for China over "the Hump".',
  n='Japanese conquest of Burma', note='Allied total is British Empire only.')
B('Battle of Sittang Bridge', '1942-02-19', '1942-02-23', (17.43, 96.88), 'B', BU, 'X', 'battle', 'GBR IND', 'JPN',
  'John Smyth', 'Shōzō Sakurai', None, None, 'Bridge blown with much of 17th Indian Division on the far bank',
  'A disaster that left Rangoon open and decided the fate of lower Burma.')
B('Battle of Yenangyaung', '1942-04-11', '1942-04-19', (20.46, 94.88), 'B', BU, 'X', 'battle', 'GBR IND CHN', 'JPN',
  'William Slim;Sun Li-jen', 'Shōzō Sakurai', None, None, 'Oil fields destroyed; British retreat continues',
  'Chinese troops under Sun Li-jen helped extricate trapped British troops at the Burmese oil fields.')
B('Arakan campaign 1942–1943', '1942-12-17', '1943-05-14', (20.5, 92.8), 'B', BU, 'X', 'operation', 'GBR IND', 'JPN',
  'Noel Irwin;Wilfrid Lloyd', 'Takeshi Koga', None, (L(t=[5057, 5057]), L(t=[1775, 1775])),
  'British offensive fails', 'A limited advance along the Burmese coast that ended in defeat and damaged morale in India Command.', n='First Arakan campaign')
B('Operation Longcloth', '1943-02-08', '1943-04-30', (23.5, 96.0), 'B', BU, 'I', 'operation', 'GBR IND', 'JPN',
  'Orde Wingate', 'Renya Mutaguchi', (3000, None), (L(t=[818, 818]), None),
  'Long-range penetration raid; a third of the force lost', 'The first Chindit expedition achieved little materially but proved British troops could operate in the jungle, and influenced Japan\'s decision to invade India.')
B('Battle of the Admin Box', '1944-02-05', '1944-02-23', (21.1, 92.3), 'B', BU, 'A', 'battle', 'GBR IND', 'JPN',
  'Philip Christison;Frank Messervy;Geoffrey Evans', 'Tokutarō Sakurai', None, (L(t=[3506, 3506]), L(t=[5000, 5000])),
  'Japanese encirclement defeated using air supply', 'Surrounded troops held out with supplies dropped by air, defeating Japanese infiltration tactics for the first time.')
B('Battle of Imphal', '1944-03-08', '1944-07-03', (24.82, 93.94), 'B', BU, 'A', 'battle', 'GBR IND', 'JPN AZH',
  'William Slim;Geoffry Scoones', 'Renya Mutaguchi', (150000, 90000), (L(t=12603), L(t=[54879, 60643])),
  'Japanese invasion of India decisively defeated',
  'Japan\'s U-Go offensive aimed to destroy British forces at Imphal and Kohima. Starved of supplies, the Japanese Fifteenth Army suffered the worst defeat in its history, opening the way for the reconquest of Burma.',
  turn=True, note='Japanese losses include Kohima; deaths ~30,000 largely from disease and starvation. AZH = Azad Hind (Indian National Army).',
  figs=[('Allen, Burma: The Longest War (1984)', 12603, 54879), ('Wikipedia infobox', 12603, 60643, 'incl. Kohima'), ('Kirby, War Against Japan vol. III', 16987, None, 'Imphal+Kohima')],
  src=['Allen, Burma: The Longest War (1984)', 'Kirby, The War Against Japan vol. III (1961)'])
B('Battle of Kohima', '1944-04-04', '1944-06-22', (25.67, 94.11), 'B', BU, 'A', 'battle', 'GBR IND', 'JPN',
  'Montagu Stopford;John Grover', 'Kōtoku Satō', (2500, 15000), (L(t=4064), L(t=[5764, 7000])),
  'Siege lifted; Japanese 31st Division retreats', 'Fought across the tennis court of the District Commissioner\'s bungalow, the battle was called the "Stalingrad of the East".',
  figs=[('Wikipedia infobox', 4064, [5764, 7000])])
B('Siege of Myitkyina', '1944-05-17', '1944-08-03', (25.38, 97.4), 'B', BU, 'A', 'siege', 'USA CHN GBR', 'JPN',
  'Joseph Stilwell;Frank Merrill', 'Genzu Mizukami', None, (L(t=[5383, 5383]), L(k=[3000, 3000])),
  'Myitkyina airfield and town captured', 'Merrill\'s Marauders and Chinese troops took the key town in northern Burma, helping reopen a land route to China via the Ledo Road.',
  n='Battle of Myitkyina')
B('Battle of Meiktila and Mandalay', '1945-02-01', '1945-03-28', (21.5, 96.0), 'B', BU, 'A', 'battle', 'GBR IND', 'JPN',
  'William Slim', 'Hyotaro Kimura', None, (L(t=[18000, 18000]), L(t=[13000, 13000])),
  'Japanese Burma Area Army broken', 'Slim\'s deception and armoured thrust to Meiktila trapped the main Japanese forces; Mandalay fell on 20 March.')
B('Operation Dracula', '1945-05-01', '1945-05-03', (16.84, 96.17), 'B', BU, 'A', 'amphibious', 'GBR IND', 'JPN',
  'Philip Christison', 'Hyotaro Kimura', None, None, 'Rangoon reoccupied without resistance',
  'An amphibious and airborne assault found that the Japanese had already abandoned Rangoon.')
