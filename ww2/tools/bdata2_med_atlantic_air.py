from bcommon import B, L
WD = 'Western Desert campaign'
TU = 'Tunisian campaign'
IT = 'Italian campaign'
BA = 'Battle of the Atlantic'
CBO = 'Strategic bombing of Germany'
PB = 'Air raids on Japan'

# ---------------- Mediterranean / Balkans / Middle East ----------------
B('Battle of Calabria', '1940-07-09', '1940-07-09', (37.9, 17.4), 'M', 'Battle of the Mediterranean', 'I', 'naval', 'GBR AUS', 'ITA',
  'Andrew Cunningham', 'Inigo Campioni', None, None, 'Inconclusive', 'The first fleet action in the Mediterranean. It established a British psychological edge over the Italian navy.')
B('Battle of Taranto', '1940-11-11', '1940-11-12', (40.47, 17.23), 'M', 'Battle of the Mediterranean', 'A', 'air', 'GBR', 'ITA',
  'Andrew Cunningham;Lumley Lyster', 'Inigo Campioni', (21, None), (L(k=2, c=2), L(k=59, w=600)),
  'Three Italian battleships disabled by carrier aircraft',
  'Twenty-one Swordfish biplanes from HMS Illustrious crippled half the Italian battle fleet at anchor. Japanese planners studied it before Pearl Harbor.')
B('Greco-Italian War', '1940-10-28', '1941-04-23', (40.1, 20.5), 'M', 'Balkans campaign', 'A', 'operation', 'GRC GBR', 'ITA ALB',
  'Alexandros Papagos', 'Sebastiano Visconti Prasca;Ugo Cavallero', None,
  (L(k=13325, w=42485), L(k=13755, w=50874, m=25067)),
  'Italian invasion repulsed into Albania until German intervention',
  'Italy\'s attack from Albania was thrown back by the Greek army in the mountains. The fiasco drew Germany into the Balkans in spring 1941.')
B('Operation Compass', '1940-12-09', '1941-02-09', (31.6, 24.0), 'M', WD, 'A', 'operation', 'GBR IND AUS', 'ITA',
  'Richard O\'Connor;Archibald Wavell', 'Rodolfo Graziani', (36000, 150000),
  (L(k=494, w=1225, m=55), L(k=5500, w=10000, c=[115000, 133298])),
  'Italian Tenth Army destroyed; Cyrenaica occupied',
  'A small British and Commonwealth force destroyed an Italian army many times its size, advancing 800 km. Hitler responded by sending Rommel and the Afrika Korps.',
  tanksX=400)
B('Battle of Bardia', '1941-01-03', '1941-01-05', (31.76, 25.08), 'M', WD, 'A', 'battle', 'AUS GBR', 'ITA',
  'Iven Mackay', 'Annibale Bergonzoli', (16000, 45000), (L(k=130, w=326), L(k=1703, w=3740, c=36000)),
  'Australian 6th Division captures Bardia', 'The first battle of the war fought by an Australian Army formation. Some 36,000 Italians surrendered.')
B('Battle of Beda Fomm', '1941-02-06', '1941-02-07', (31.4, 20.2), 'M', WD, 'A', 'battle', 'GBR', 'ITA',
  'Richard O\'Connor;Michael O\'Moore Creagh', 'Giuseppe Tellera', (3000, 20000), (L(k=9, w=15), L(c=25000)),
  'Italian Tenth Army cut off and surrenders', 'British armour raced across the desert to block the Italian retreat. It completed the destruction of the Tenth Army.')
B('Battle of Keren', '1941-02-05', '1941-04-01', (15.78, 38.45), 'M', 'East African campaign (World War II)', 'A', 'battle', 'GBR IND', 'ITA',
  'William Platt;Noel Beresford-Peirse', 'Nicolangelo Carnimeo', (13000, 23000), (L(k=536, w=3229), L(k=3000, w=4500)),
  'Decisive British victory in Eritrea', 'A hard mountain battle that broke the Italian defence of Eritrea, opening the way to the end of Italian East Africa.')
B('Battle of Cape Matapan', '1941-03-27', '1941-03-29', (35.3, 21.1), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR AUS', 'ITA',
  'Andrew Cunningham', 'Angelo Iachino', None, (L(k=3), L(k=2303, c=1015)),
  'Three Italian heavy cruisers and two destroyers sunk', 'Aided by Ultra intelligence and radar, the Royal Navy sank three cruisers at night. The Italian fleet rarely ventured out against British battleships again.')
B('Invasion of Yugoslavia', '1941-04-06', '1941-04-18', (44.0, 20.0), 'M', 'Balkans campaign', 'X', 'operation', 'YUG', 'DEU ITA HUN',
  'Dušan Simović', 'Maximilian von Weichs;Wilhelm List', (1200000, 1000000),
  (L(c=[254000, 345000]), L(k=151, w=392, m=15)), 'Yugoslavia overrun and partitioned',
  'Launched after a coup in Belgrade rejected the Axis alliance. The Yugoslav army collapsed in 11 days, but resistance and civil war followed.', civ=[1500, 17000])
B('Battle of Greece', '1941-04-06', '1941-04-30', (39.5, 22.0), 'M', 'Balkans campaign', 'X', 'operation', 'GRC GBR AUS NZL', 'DEU ITA BGR',
  'Alexandros Papagos;Henry Maitland Wilson;Thomas Blamey', 'Wilhelm List', (None, 680000),
  (L(k=903, w=1250, c=13958), L(k=1099, w=3752, m=385)), 'Greece occupied; British Commonwealth forces evacuated',
  'Germany overran Greece in three weeks and the Commonwealth expeditionary force was evacuated, largely to Crete. Some argue it delayed Barbarossa; most historians now doubt that.',
  note='Allied losses listed are British Commonwealth only.')
B('Battle of Crete', '1941-05-20', '1941-06-01', (35.3, 24.8), 'M', 'Balkans campaign', 'X', 'airborne' if False else 'battle', 'GBR AUS NZL GRC', 'DEU ITA',
  'Bernard Freyberg', 'Kurt Student;Alexander Löhr', (42460, 31700),
  (L(k=3579, w=1918, c=12254), L(k=[1990, 3352], w=2131, m=1995)),
  'German airborne conquest of Crete',
  'The first mainly airborne invasion in history. Paratroop losses were so heavy that Hitler never again mounted a major airborne operation.',
  figs=[('German official', None, 6116), ('British estimate', None, [6698, 16800])])
B('Anglo-Iraqi War', '1941-05-02', '1941-05-31', (33.3, 44.4), 'M', 'Middle East theatre of World War II', 'A', 'operation', 'GBR IND', 'IRQ DEU ITA',
  'Edward Quinan;John George Walters Clark', 'Rashid Ali al-Gaylani', None, None,
  'Pro-Axis Iraqi government overthrown', 'Britain secured Iraq\'s oil and air bases after Rashid Ali\'s coup sought German help.')
B('Syria–Lebanon campaign', '1941-06-08', '1941-07-14', (33.5, 36.0), 'M', 'Middle East theatre of World War II', 'A', 'operation', 'GBR AUS IND FRA', 'VFR',
  'Henry Maitland Wilson;John Lavarack', 'Henri Dentz', (34000, 35000), (L(t=4652), L(t=[6352, 8912])),
  'Allies occupy Vichy-held Syria and Lebanon', 'A bitter campaign between Free French and Commonwealth forces and Vichy French troops, ending German access to the Levant.')
B('Siege of Tobruk', '1941-04-10', '1941-11-27', (32.08, 23.96), 'M', WD, 'A', 'siege', 'AUS GBR POL IND CSK', 'DEU ITA',
  'Leslie Morshead;Ronald Scobie', 'Erwin Rommel', (27000, 35000), (L(t=[3836, 5000]), L(t=8000)),
  'Siege relieved by Operation Crusader', 'The garrison, chiefly Australian at first, held for 241 days. Its survival tied down Rommel and denied him the port.')
B('Operation Crusader', '1941-11-18', '1941-12-30', (31.9, 23.9), 'M', WD, 'A', 'operation', 'GBR IND NZL ZAF AUS POL', 'DEU ITA',
  'Claude Auchinleck;Alan Cunningham;Neil Ritchie', 'Erwin Rommel;Ettore Bastico', (118000, 119000),
  (L(t=17700), L(t=[24500, 38300])), 'Tobruk relieved; Rommel withdraws to El Agheila',
  'The first British victory over German ground forces in the desert. Tank losses were heavy on both sides.', tanksA=738, tanksX=395)
B('Battle of Gazala', '1942-05-26', '1942-06-21', (32.15, 23.4), 'M', WD, 'X', 'battle', 'GBR IND ZAF FRA', 'DEU ITA',
  'Neil Ritchie;Claude Auchinleck', 'Erwin Rommel', (175000, 90000), (L(t=50000, c=35000), L(t=32000)),
  'Rommel\'s greatest victory; Tobruk falls', 'Rommel outmanoeuvred a larger British army and captured Tobruk with 33,000 men. It made him a field marshal and drove the British back to El Alamein.',
  tanksA=843, tanksX=560)
B('Battle of Bir Hakeim', '1942-05-26', '1942-06-11', (31.6, 23.48), 'M', WD, 'X', 'battle', 'FRA', 'DEU ITA',
  'Marie-Pierre Kœnig', 'Erwin Rommel', (3700, 37000), None,
  'Free French withdraw after a 16-day stand', 'Koenig\'s Free French brigade held the southern end of the Gazala line far longer than expected. It restored the prestige of French arms.')
B('First Battle of El Alamein', '1942-07-01', '1942-07-27', (30.83, 28.95), 'M', WD, 'I', 'battle', 'GBR AUS IND NZL ZAF', 'DEU ITA',
  'Claude Auchinleck', 'Erwin Rommel', (150000, 96000), (L(t=13250), L(t=[10000, 17000], c=7000)),
  'Axis advance halted short of Alexandria', 'Auchinleck stopped the Axis drive on Egypt, a stalemate that was strategically decisive.')
B('Battle of Alam el Halfa', '1942-08-30', '1942-09-05', (30.75, 29.13), 'M', WD, 'A', 'battle', 'GBR NZL', 'DEU ITA',
  'Bernard Montgomery', 'Erwin Rommel', None, (L(t=1750), L(t=2900)),
  'Rommel\'s last offensive in Egypt repulsed', 'Montgomery\'s first battle, a defensive one on prepared ground. It ended Axis hopes of reaching the Nile.')
B('Second Battle of El Alamein', '1942-10-23', '1942-11-11', (30.83, 28.95), 'M', WD, 'A', 'battle', 'GBR AUS NZL IND ZAF FRA GRC', 'DEU ITA',
  'Bernard Montgomery', 'Erwin Rommel;Georg Stumme', (195000, 116000),
  (L(k=4810, t=13560), L(c=30000, t=[37000, 59000])), 'Decisive Allied victory; Axis retreat from Egypt',
  'A deliberate set-piece battle of attrition that broke the Axis army in North Africa. Churchill called it "the end of the beginning".',
  turn=True, tanksA=1029, tanksX=547,
  figs=[('Playfair, British official history', 13560, None), ('Wikipedia infobox', 13560, [30542, 59000]), ('Barr, Pendulum of War (2004)', None, 37000)],
  src=['Playfair et al., The Mediterranean and Middle East vol. IV (1966)', 'Barr, Pendulum of War (2004)'])
B('Siege of Malta (World War II)', '1940-06-11', '1942-11-20', (35.9, 14.5), 'M', 'Battle of the Mediterranean', 'A', 'siege', 'GBR', 'ITA DEU',
  'William Dobbie;Keith Park', 'Albert Kesselring', None, None, 'Malta survives the most intense bombing campaign of the war',
  'Malta was a base for attacks on Axis supply lines to Africa. It was bombed thousands of times and nearly starved before relief convoys got through.', civ=1300)
B('Operation Pedestal', '1942-08-03', '1942-08-15', (37.5, 10.0), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR', 'ITA DEU',
  'Neville Syfret;Harold Burrough', 'Alberto Da Zara', None, (L(k=[350, 550]), L(k=[50, 60])),
  'Five of 14 merchant ships, including tanker Ohio, reach Malta',
  'A costly convoy operation that lost a carrier, two cruisers and nine merchant ships. The fuel it delivered kept Malta in the fight.')
B('Operation Torch', '1942-11-08', '1942-11-16', (34.0, -3.0), 'M', 'North African campaign', 'A', 'amphibious', 'USA GBR', 'VFR',
  'Dwight D. Eisenhower;George S. Patton;Kenneth Anderson', 'François Darlan;Charles Noguès', (107000, 125000),
  (L(k=[479, 1100]), L(k=1346, w=1997)), 'Allies land in Morocco and Algeria; Vichy forces cease fire',
  'The first large US ground operation in the European war. It brought French North Africa over to the Allies and trapped Axis forces between two Allied armies.')
B('Battle of Kasserine Pass', '1943-02-19', '1943-02-24', (35.27, 8.74), 'M', TU, 'X', 'battle', 'USA GBR FRA', 'DEU ITA',
  'Lloyd Fredendall;Kenneth Anderson', 'Erwin Rommel', (30000, 22000), (L(t=10000), L(t=2000)),
  'German tactical victory', 'The US Army\'s first major battle against Germany ended in a sharp defeat. Its lessons led to sweeping changes in command and doctrine.')
B('Battle of the Mareth Line', '1943-03-16', '1943-03-31', (33.62, 10.3), 'M', TU, 'A', 'battle', 'GBR NZL IND FRA', 'DEU ITA',
  'Bernard Montgomery', 'Giovanni Messe', None, (L(t=4000), L(c=7000)),
  'Axis forced from the Mareth Line', 'Eighth Army\'s frontal attack stalled but a New Zealand left hook through the Tebaga Gap outflanked the line.')
B('Battle of El Guettar', '1943-03-23', '1943-04-07', (34.33, 8.92), 'M', TU, 'A', 'battle', 'USA', 'DEU ITA',
  'George S. Patton', 'Hans-Jürgen von Arnim', None, None,
  'US II Corps repels a German armoured attack', 'The first clear US victory over German armour, under Patton\'s new leadership.')
B('Tunisian campaign', '1942-11-17', '1943-05-13', (36.5, 10.0), 'M', TU, 'A', 'operation', 'GBR USA FRA NZL IND', 'DEU ITA',
  'Dwight D. Eisenhower;Harold Alexander;Bernard Montgomery', 'Hans-Jürgen von Arnim;Erwin Rommel;Giovanni Messe', (500000, 320000),
  (L(t=76020), L(c=[230000, 275000], t=[290000, 362000])),
  'Axis forces in Africa surrender', 'The surrender of around a quarter of a million Axis troops in Tunisia rivalled Stalingrad. It cleared North Africa and opened the way to Sicily.',
  turn=True, figs=[('Playfair, British official history', 76020, 238243, 'Axis captured'), ('Rolf, The Bloody Road to Tunis', None, [275000, 290000])])
B('Allied invasion of Sicily', '1943-07-09', '1943-08-17', (37.5, 14.2), 'M', IT, 'A', 'amphibious', 'USA GBR CAN', 'ITA DEU',
  'Harold Alexander;Bernard Montgomery;George S. Patton', 'Alfredo Guzzoni;Albert Kesselring', (467000, [300000, 365000]),
  (L(k=5532, w=14410, c=2869, t=22811), L(t=[164000, 199000], c=[116681, 147000])),
  'Sicily taken; Mussolini overthrown', 'Operation Husky, then the largest amphibious landing yet. It toppled Mussolini, although some 100,000 Axis troops escaped across the Strait of Messina.',
  figs=[('Wikipedia infobox', 22811, [164000, 199000])])
B('Allied invasion of Italy', '1943-09-03', '1943-09-16', (40.6, 14.9), 'M', IT, 'A', 'amphibious', 'USA GBR', 'DEU',
  'Harold Alexander;Mark W. Clark;Bernard Montgomery', 'Albert Kesselring;Heinrich von Vietinghoff', (189000, 100000),
  (L(k=2009, w=7050, m=3501), L(k=840, w=2002, m=630)), 'Allies secure Salerno beachhead and Naples',
  'Landings at Salerno (Avalanche) and Calabria. A German counter-attack nearly threw the Allies back into the sea; Italy\'s armistice was announced on 8 September.')
B('Battle of Ortona', '1943-12-20', '1943-12-28', (42.35, 14.4), 'M', IT, 'A', 'battle', 'CAN', 'DEU',
  'Chris Vokes', 'Richard Heidrich', None, (L(t=2339), None),
  'Canadians capture Ortona', 'Brutal house-to-house fighting nicknamed "Little Stalingrad". The Canadians developed the "mouse-holing" technique here.')
B('Battle of Monte Cassino', '1944-01-17', '1944-05-18', (41.49, 13.81), 'M', IT, 'A', 'battle', 'USA GBR NZL IND POL FRA CAN', 'DEU',
  'Harold Alexander;Mark W. Clark;Oliver Leese;Władysław Anders', 'Albert Kesselring;Fridolin von Senger und Etterlin', (240000, 140000),
  (L(t=55000), L(t=20000)), 'Gustav Line broken after four assaults',
  'Four costly battles for the mountain anchor of the Gustav Line, including the bombing of the abbey. Polish troops finally raised their flag over the ruins.',
  figs=[('Wikipedia infobox', 55000, 20000), ('Parker, Monte Cassino (2003)', 55000, 20000)])
B('Operation Shingle', '1944-01-22', '1944-06-05', (41.45, 12.62), 'M', IT, 'A', 'amphibious', 'USA GBR', 'DEU',
  'John P. Lucas;Lucian Truscott', 'Albert Kesselring;Eberhard von Mackensen', (150000, 135000),
  (L(t=43000, k=7000), L(t=40000, k=5000)), 'Beachhead held; breakout in May leads to fall of Rome',
  'The Anzio landing was meant to outflank the Gustav Line but was contained for four months. Churchill said he hoped to hurl a wildcat ashore but got "a stranded whale".')
B('Gothic Line', '1944-08-25', '1944-12-17', (44.0, 11.5), 'M', IT, 'I', 'battle', 'USA GBR CAN IND NZL POL BRA', 'DEU ITA',
  'Harold Alexander;Oliver Leese;Mark W. Clark', 'Albert Kesselring', None, (L(t=[40000, 60000]), L(t=[75000, 80000])),
  'Line breached but Allies halted short of the Po valley for winter',
  'The last major German defensive line in Italy. Allied armies, weakened by transfers to France, broke into it but could not reach the plain before winter.')
B('Spring 1945 offensive in Italy', '1945-04-06', '1945-05-02', (44.5, 11.3), 'M', IT, 'A', 'operation', 'USA GBR POL BRA NZL IND', 'DEU ITA',
  'Mark W. Clark;Richard McCreery;Lucian Truscott', 'Heinrich von Vietinghoff', None, (L(t=16747), L(t=67000, c=145000)),
  'German forces in Italy surrender on 2 May', 'Operation Grapeshot broke through to the Po valley. Army Group C surrendered at Caserta, a week before the general German capitulation.')
B('Battle of Leros', '1943-11-12', '1943-11-16', (37.15, 26.85), 'M', 'Dodecanese campaign', 'X', 'battle', 'GBR ITA', 'DEU',
  'Robert Tilney', 'Friedrich-Wilhelm Müller', None, None, 'German victory; British garrison captured',
  'The centrepiece of the failed Dodecanese campaign, one of the last major German victories.')

# ---------------- Atlantic and Arctic ----------------
B('Battle of the Atlantic', '1939-09-03', '1945-05-08', (50.0, -30.0), 'A', BA, 'A', 'naval', 'GBR USA CAN NOR POL NLD FRA', 'DEU ITA',
  'Percy Noble;Max Horton;Ernest King;Leonard Murray', 'Erich Raeder;Karl Dönitz', None,
  (L(k=[72200, 100000]), L(k=30000)), 'Allied victory; U-boat threat defeated by mid-1943',
  'The longest continuous campaign of the war, fought over the sea lanes that fed Britain and supplied the invasion of Europe. About 3,500 merchant ships and 783 U-boats were lost; roughly 28,000 of 41,000 U-boat men died.',
  turn=True, figs=[('Wikipedia infobox', [72200, 100000], 30000), ('Blair, Hitler\'s U-Boat War', None, 28000, 'U-boat crew deaths')],
  src=['Blair, Hitler\'s U-Boat War (1996–98)', 'Roskill, The War at Sea (1954–61)'])
B('Convoy SC 7', '1940-10-16', '1940-10-20', (57.0, -15.0), 'A', BA, 'X', 'naval', 'GBR CAN', 'DEU',
  '', 'Otto Kretschmer;Joachim Schepke;Heinrich Bleichrodt', None, None, '20 of 35 merchant ships sunk',
  'A slow convoy savaged by a U-boat wolfpack during the "Happy Time". It exposed the weakness of escort forces in 1940.')
B('Battle of the Denmark Strait', '1941-05-24', '1941-05-24', (63.33, -31.83), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'Lancelot Holland', 'Günther Lütjens', None, (L(k=1428, w=9), None),
  'HMS Hood sunk with all but three crew', 'Bismarck and Prinz Eugen sank the pride of the Royal Navy in minutes. Britain mobilised its fleet to hunt Bismarck down.')
B('Last battle of the battleship Bismarck', '1941-05-26', '1941-05-27', (48.17, -16.2), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'John Tovey', 'Günther Lütjens;Ernst Lindemann', None, (None, L(k=[2100, 2200], c=114)),
  'Bismarck sunk', 'Crippled by a Swordfish torpedo hit to her rudder, Bismarck was pounded by British battleships. It ended the threat of German battleship raids in the Atlantic.')
B('Second Happy Time', '1942-01-13', '1942-08-01', (35.0, -75.0), 'A', BA, 'X', 'naval', 'USA', 'DEU',
  'Ernest King;Adolphus Andrews', 'Karl Dönitz', None, None, 'U-boats sink over 600 ships off the US coast',
  'Operation Drumbeat caught the US coast without convoys or blackout. Losses fell after a coastal convoy system was introduced.')
B('Channel Dash', '1942-02-11', '1942-02-13', (50.95, 1.4), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'Bertram Ramsay', 'Otto Ciliax', None, (L(k=[40, 230]), L(k=[13, 23])),
  'German battleships escape from Brest to Germany through the English Channel',
  'A humiliation for Britain at the time, though it removed the Brest squadron from the Atlantic.')
B('St Nazaire Raid', '1942-03-28', '1942-03-28', (47.28, -2.2), 'A', BA, 'A', 'amphibious', 'GBR', 'DEU',
  'Robert Ryder;Augustus Charles Newman', 'Karl Dönitz', (612, 5000), (L(k=169, c=215), L(t=360)),
  'Normandie dry dock destroyed', 'HMS Campbeltown rammed the only Atlantic dock that could hold Tirpitz and blew up. Five Victoria Crosses were awarded.')
B('Convoy PQ 17', '1942-06-27', '1942-07-10', (75.0, 40.0), 'A', 'Arctic convoys of World War II', 'X', 'naval', 'GBR USA SUN', 'DEU',
  'Dudley Pound;John Tovey', 'Hubert Schmundt', None, (L(k=153), L(k=0)),
  '24 of 35 merchant ships sunk after the convoy scattered', 'The Admiralty ordered the convoy to scatter, fearing Tirpitz, and U-boats and aircraft picked off the ships. It was the worst Arctic convoy disaster.')
B('Dieppe Raid', '1942-08-19', '1942-08-19', (49.93, 1.08), 'W', 'Western Front (World War II)', 'X', 'amphibious', 'CAN GBR USA FRA POL', 'DEU',
  'John Hughes-Hallett;John Hamilton Roberts', 'Gerd von Rundstedt;Conrad Haase', (6086, 1500),
  (L(t=3623), L(t=591)), 'Raid repulsed; most Canadians killed or captured',
  'A large raid on the French coast that went badly wrong. Its lessons shaped planning for Torch and Normandy.',
  figs=[('Wikipedia infobox', 3623, 591), ('Canadian official', 3367, None, 'Canadian casualties')])
B('Battle of the Barents Sea', '1942-12-31', '1942-12-31', (73.0, 30.0), 'A', 'Arctic convoys of World War II', 'A', 'naval', 'GBR', 'DEU',
  'Robert Sherbrooke', 'Oskar Kummetz', None, None, 'German attack on convoy JW 51B driven off',
  'Destroyers fended off a heavy cruiser and pocket battleship. Hitler\'s fury led to Raeder\'s resignation and Dönitz taking over the navy.')
B('Convoys HX 229/SC 122', '1943-03-16', '1943-03-20', (52.0, -35.0), 'A', BA, 'X', 'naval', 'GBR USA CAN', 'DEU',
  '', 'Karl Dönitz', None, (L(k=372), L(k=47)), '22 merchant ships sunk for one U-boat',
  'The largest convoy battle of the war, and the peak of the U-boat threat. Within two months the balance swung decisively.')
B('Convoy ONS 5', '1943-04-29', '1943-05-06', (55.0, -42.0), 'A', BA, 'A', 'naval', 'GBR CAN', 'DEU',
  'Peter Gretton', 'Karl Dönitz', None, None, '13 merchant ships lost but 6 U-boats sunk',
  'Escort groups with radar and air support turned the tables on a large wolfpack. In "Black May" 1943 the U-boats lost so heavily that Dönitz withdrew them from the North Atlantic.', turn=True)
B('Battle of the North Cape', '1943-12-26', '1943-12-26', (72.27, 28.68), 'A', 'Arctic convoys of World War II', 'A', 'naval', 'GBR NOR', 'DEU',
  'Bruce Fraser', 'Erich Bey', None, (L(k=21), L(k=1932, c=36)), 'Scharnhorst sunk',
  'The last battleship-versus-battleship action between British and German ships. Radar gave the Royal Navy a decisive edge in the Arctic night.')
B('Operation Catechism', '1944-11-12', '1944-11-12', (69.65, 18.8), 'A', 'Arctic convoys of World War II', 'A', 'air', 'GBR', 'DEU',
  'James Bazin;Willie Tait', 'Robert Weber', None, (None, L(k=[940, 1204])), 'Tirpitz capsized by Tallboy bombs',
  'Lancasters of Nos. 9 and 617 Squadrons sank the last German battleship at Tromsø, ending a three-year hunt.')

# ---------------- Strategic bombing ----------------
B('Bombing of Cologne in World War II', '1942-05-30', '1942-05-31', (50.94, 6.96), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, None, 'First RAF "thousand-bomber raid"',
  'Operation Millennium put 1,047 bombers over Cologne in one night. It proved the RAF could mount massive raids and saved Bomber Command from being broken up.', civ=[469, 486],
  n='Thousand-bomber raid on Cologne')
B('Operation Chastise', '1943-05-16', '1943-05-17', (51.49, 8.06), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Guy Gibson', '', (133, None), (L(k=53, c=3), None), 'Möhne and Edersee dams breached',
  'The "Dambusters" raid flooded the Ruhr and Eder valleys. Industrial effects were short-lived, but the propaganda value was large; many of the drowned were forced labourers.', civ=[1600, 1650])
B('Bombing of Hamburg in World War II', '1943-07-24', '1943-08-03', (53.55, 9.99), 'G', CBO, 'A', 'bombing', 'GBR USA', 'DEU',
  'Arthur Harris;Ira Eaker', '', None, None, 'Firestorm devastates Hamburg',
  'Operation Gomorrah created the first large firestorm of the war, killing about 37,000 people in a week. It shocked the Nazi leadership.',
  civ=[34000, 43000], n='Bombing of Hamburg (Operation Gomorrah)',
  figs=[('Wikipedia', None, None, 'c. 37,000 dead'), ('Lowe, Inferno (2007)', None, None, 'c. 37,000 dead'), ('Hamburg police president', None, None, '41,800 dead')])
B('Operation Tidal Wave', '1943-08-01', '1943-08-01', (44.94, 26.03), 'G', 'Oil campaign of World War II', 'X', 'bombing', 'USA', 'DEU ROU',
  'Uzal Ent', 'Alfred Gerstenberg', (177, None), (L(k=310, c=108), None),
  'Ploiești refineries damaged but output soon restored', 'A low-level B-24 raid on Romania\'s oil refineries that lost 53 aircraft. "Black Sunday" was one of the costliest USAAF missions.')
B('Schweinfurt–Regensburg mission', '1943-08-17', '1943-08-17', (50.05, 10.23), 'G', CBO, 'X', 'bombing', 'USA', 'DEU',
  'Ira Eaker;Curtis LeMay', '', (376, None), (L(k=[552, 565]), None),
  '60 B-17s lost; ball-bearing output briefly cut', 'A deep daylight raid that showed unescorted bombers could not survive over Germany.')
B('Second Schweinfurt raid', '1943-10-14', '1943-10-14', (50.05, 10.23), 'G', CBO, 'X', 'bombing', 'USA', 'DEU',
  'Ira Eaker', '', (291, None), None, '60 bombers lost on "Black Thursday"',
  'Losses forced the Eighth Air Force to halt deep raids until long-range escort fighters arrived.')
B('Bombing of Berlin in World War II', '1943-11-18', '1944-03-31', (52.52, 13.4), 'G', CBO, 'X', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', 'Josef Kammhuber', None, (L(k=2690), None), 'RAF fails to knock out Berlin; heavy bomber losses',
  'Harris predicted the "Battle of Berlin" would end the war; instead Bomber Command lost over 1,000 aircraft. The campaign ended after the Nuremberg raid disaster.',
  n='Battle of Berlin (RAF campaign)')
B('Big Week', '1944-02-20', '1944-02-25', (51.0, 10.0), 'G', CBO, 'A', 'air', 'USA GBR', 'DEU',
  'Carl Spaatz;Jimmy Doolittle', 'Hermann Göring', None, (L(k=2600), None), 'Luftwaffe fighter force badly worn down',
  'Operation Argument targeted German aircraft industry and drew the Luftwaffe into battle with escorted bombers. It began the loss of German air superiority before D-Day.', turn=True)
B('Bombing of Dresden', '1945-02-13', '1945-02-15', (51.05, 13.74), 'G', CBO, 'A', 'bombing', 'GBR USA', 'DEU',
  'Arthur Harris;Carl Spaatz', '', None, None, 'City centre destroyed by firestorm',
  'Four raids created a firestorm in the baroque city centre. A historians\' commission in 2010 put the death toll at 22,700–25,000, far below Nazi propaganda claims of 200,000.',
  civ=[22700, 25000], figs=[('Dresden Historians\' Commission (2010)', None, None, '22,700–25,000 dead'), ('Goebbels propaganda', None, None, '200,000 (false)')],
  src=['Taylor, Dresden (2004)', 'Dresden Historians\' Commission report (2010)'])
B('Bombing of Pforzheim in World War II', '1945-02-23', '1945-02-23', (48.89, 8.7), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, None, 'One of the deadliest raids relative to population',
  'An RAF area raid killed about a quarter of the town\'s population, around 17,600 people.', civ=17600, n='Bombing of Pforzheim')
B('Operation Meetinghouse', '1945-03-09', '1945-03-10', (35.69, 139.79), 'G', PB, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', (334, None), (L(k=96), None), 'A quarter of Tokyo burned',
  'The single most destructive air raid in history. Low-level B-29 incendiary bombing burned 41 km² of Tokyo and killed roughly 100,000 people in one night.',
  civ=[80000, 100000], n='Bombing of Tokyo (Operation Meetinghouse)', figs=[('Tokyo police/fire', None, None, '83,793 dead'), ('Frank, Downfall (1999)', None, None, '90,000–100,000 dead')],
  src=['Frank, Downfall (1999)'])
B('Atomic bombings of Hiroshima and Nagasaki', '1945-08-06', '1945-08-09', (34.39, 132.45), 'G', PB, 'A', 'bombing', 'USA GBR', 'JPN',
  'Paul Tibbets;Charles Sweeney;Curtis LeMay', '', None, None, 'Japan announces surrender on 15 August',
  'The only use of nuclear weapons in war. Estimates of deaths in the two cities range from about 150,000 to 246,000, most by the end of 1945; with the Soviet invasion of Manchuria the bombs led Japan to surrender.',
  turn=True, civ=[150000, 246000],
  figs=[('Hiroshima/Nagasaki city estimates (end 1945)', None, None, 'Hiroshima 90,000–166,000; Nagasaki 39,000–80,000'), ('US Strategic Bombing Survey (1946)', None, None, 'Hiroshima 70,000–80,000; Nagasaki 35,000–40,000')],
  src=['Frank, Downfall (1999)', 'Radiation Effects Research Foundation'])
