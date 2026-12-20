"""battles2: Mediterranean 1942-45, Italy, Yugoslavia/Greece partisans, NW Europe 1942-45, Atlantic/Arctic, air war."""
from bcommon import B, L
WD = 'Western Desert campaign'
TU = 'Tunisian campaign'
IT = 'Italian campaign'
YU = 'Yugoslav Front'
BA = 'Battle of the Atlantic'
AC = 'Arctic convoys'
CBO = 'Strategic bombing of Germany'
NWE = 'Western Allied invasion of Germany'
OV = 'Operation Overlord'
# ---- North Africa 1942-43 ----
B('Battle of Mersa Matruh', '1942-06-26', '1942-06-29', (31.35, 27.23), 'M', WD, 'X', 'battle', 'GBR IND NZL', 'DEU ITA',
  'Claude Auchinleck;William Gott', 'Erwin Rommel', None, (L(c=[6000, 8000]), None),
  'Eighth Army retreats to El Alamein, losing thousands captured',
  'Confused British command allowed Rommel\'s depleted forces to break through. The New Zealand Division fought its way out of encirclement at Minqar Qaim.')
B('Battle of Ruweisat Ridge', '1942-07-14', '1942-07-22', (30.88, 28.88), 'M', WD, 'X', 'battle', 'NZL IND GBR', 'DEU ITA',
  'Claude Auchinleck', 'Erwin Rommel', None, None,
  'Allied attacks on the ridge fail with heavy New Zealand losses',
  'Part of the First Battle of El Alamein. Lack of armoured support left New Zealand infantry exposed to German counter-attacks.', wt='First Battle of El Alamein')
B('Battle of Medenine', '1943-03-06', '1943-03-06', (33.35, 10.5), 'M', TU, 'A', 'battle', 'GBR NZL', 'DEU ITA',
  'Bernard Montgomery', 'Erwin Rommel;Giovanni Messe', None, (L(t=130), L(k=[50, 61], t=635)),
  'Rommel\'s last offensive in Africa repulsed by anti-tank guns',
  'Forewarned by Ultra, the Eighth Army set an anti-tank trap; 52 German tanks were knocked out. Rommel left Africa three days later.', tanksX=160)
B('Battle of Wadi Akarit', '1943-04-06', '1943-04-07', (34.12, 10.05), 'M', TU, 'A', 'battle', 'GBR IND NZL', 'ITA DEU',
  'Bernard Montgomery', 'Giovanni Messe', None, None,
  'Axis Gabes Gap position broken',
  'An Indian division\'s silent night attack through the hills broke the line. Eighth Army linked up with American forces from the west.')
B('Battle of Longstop Hill (1943)', '1943-04-22', '1943-04-26', (36.68, 9.55), 'M', TU, 'A', 'battle', 'GBR', 'DEU',
  'Charles Allfrey', 'Hans-Jürgen von Arnim', None, None,
  'Longstop Hill finally taken, opening the Medjerda valley to Tunis',
  'The hill had been lost at Christmas 1942. Its capture let First Army launch the final drive on Tunis.')
B('Battle of Hill 609', '1943-04-27', '1943-05-01', (36.85, 9.33), 'M', TU, 'A', 'battle', 'USA', 'DEU',
  'Charles Ryder;Omar Bradley', 'Hans-Jürgen von Arnim', None, None,
  'US 34th Division takes the key hill toward Mateur',
  'Taking Hill 609 showed the US Army\'s recovery after Kasserine. It opened the road to Bizerte.')
B('Run for Tunis', '1942-11-10', '1942-12-25', (36.8, 9.8), 'M', TU, 'X', 'operation', 'GBR USA', 'DEU ITA',
  'Kenneth Anderson', 'Walther Nehring', None, None,
  'Allied dash for Tunis halted within 20 km of the city',
  'After Torch, First Army raced east but was stopped by rapidly flown-in German forces. The failure lengthened the Tunisian campaign by six months.')
B('Operation Ochsenkopf', '1943-02-26', '1943-03-04', (36.75, 9.4), 'M', TU, 'A', 'operation', 'GBR', 'DEU',
  'Charles Allfrey', 'Hans-Jürgen von Arnim', None, None,
  'German offensive in northern Tunisia repulsed with heavy tank losses',
  'Von Arnim\'s attack cost him many of his scarce tanks, including Tigers at Sidi Nsir and Hunt\'s Gap. It weakened Axis forces before the final Allied offensive.')
B('Operation Strike', '1943-05-06', '1943-05-13', (36.8, 10.18), 'M', TU, 'A', 'operation', 'GBR USA FRA', 'DEU ITA',
  'Harold Alexander;Kenneth Anderson', 'Hans-Jürgen von Arnim;Giovanni Messe', None, (None, L(c=[230000, 275000])),
  'Tunis and Bizerte taken; Axis forces in Africa surrender',
  'The final offensive broke through to Tunis. About a quarter of a million Axis troops surrendered, a defeat comparable to Stalingrad.',
  n='Operation Vulcan and Strike')
B('Operation Retribution (1943)', '1943-05-08', '1943-05-13', (37.2, 10.8), 'M', TU, 'A', 'naval', 'GBR', 'DEU ITA',
  'Andrew Cunningham', '', None, None,
  'Naval blockade prevents Axis evacuation from Tunisia',
  'Cunningham ordered "Sink, burn and destroy. Let nothing pass." Fewer than 700 Axis soldiers escaped by sea.')
B('Battle of Sidi Bou Zid', '1943-02-14', '1943-02-17', (34.87, 9.5), 'M', TU, 'X', 'battle', 'USA', 'DEU',
  'Lloyd Fredendall;Orlando Ward', 'Hans-Jürgen von Arnim;Heinz Ziegler', None, None,
  'US 1st Armored Division badly beaten',
  'German panzers overran American positions on isolated hills. It opened the way for the Kasserine Pass battle.')
B('Operation Ladbroke', '1943-07-09', '1943-07-10', (36.98, 15.2), 'M', 'Allied invasion of Sicily', 'A', 'operation', 'GBR', 'ITA',
  'Philip Hicks;George F. Hopkinson', '', (2075, None), (L(k=[313, 326]), None),
  'Glider landing at Ponte Grande bridge; many gliders land in the sea',
  'The first major Allied glider operation saw most of 144 gliders released too early, drowning hundreds. A small party still seized the bridge south of Syracuse.')
B('Battle of Primosole Bridge', '1943-07-13', '1943-07-16', (37.4, 15.07), 'M', 'Allied invasion of Sicily', 'A', 'battle', 'GBR', 'DEU ITA',
  'Gerald Lathbury', 'Richard Heidrich', None, None,
  'British paratroopers and 50th Division take the bridge',
  'British and German paratroopers fought over the bridge to the Catania plain. It was taken after three days, but the Catania advance then stalled.', wt='Operation Fustian')
B('Battle of Troina', '1943-07-31', '1943-08-06', (37.78, 14.6), 'M', 'Allied invasion of Sicily', 'A', 'battle', 'USA', 'DEU ITA',
  'Terry Allen;Omar Bradley', 'Eberhard Rodt', None, None,
  'US 1st Infantry Division takes Troina after a six-day fight',
  'The hardest American battle in Sicily. Its fall broke the German Etna line and led to the evacuation of the island.')
B('Operation Lehrgang', '1943-08-11', '1943-08-17', (38.2, 15.6), 'M', 'Allied invasion of Sicily', 'X', 'naval', 'GBR USA', 'DEU ITA',
  'Harold Alexander', 'Hans-Valentin Hube;Gustav von Liebenstein', None, None,
  'Over 100,000 Axis troops evacuated across the Strait of Messina',
  'German and Italian forces escaped Sicily with much of their equipment. Allied failure to block the strait let them fight again in Italy.')
B('Operation Baytown', '1943-09-03', '1943-09-03', (38.1, 15.65), 'M', IT, 'A', 'amphibious', 'GBR CAN', 'DEU ITA',
  'Bernard Montgomery', 'Traugott Herr', None, None,
  'Eighth Army lands in Calabria virtually unopposed',
  'The first Allied landing on the Italian mainland, on the day Italy secretly signed the armistice. The Germans fell back northward.')
B('Operation Slapstick', '1943-09-09', '1943-09-09', (40.47, 17.23), 'M', IT, 'A', 'amphibious', 'GBR', 'DEU',
  'George F. Hopkinson', 'Richard Heidrich', None, None,
  'British 1st Airborne Division lands at Taranto by sea',
  'Paratroopers landed from warships at Taranto. HMS Abdiel was sunk by a mine with heavy loss.')
B('Battle of Termoli', '1943-10-03', '1943-10-06', (42.0, 14.99), 'M', IT, 'A', 'amphibious', 'GBR', 'DEU',
  'Bernard Montgomery;John Durnford-Slater', 'Rudolf Sieckenius', None, None,
  'Commandos land at Termoli and hold against 16th Panzer Division',
  'Operation Devon outflanked the German Biferno river line. The bridgehead survived a strong German counter-attack.')
B('Moro River Campaign', '1943-12-04', '1944-01-04', (42.3, 14.4), 'M', IT, 'A', 'operation', 'CAN GBR IND NZL', 'DEU',
  'Bernard Montgomery;Chris Vokes', 'Traugott Herr', None, None,
  'Canadians cross the Moro and take Ortona',
  'Eighth Army\'s winter offensive on the Adriatic broke the Bernhardt Line\'s eastern end. Bad weather and casualties ended the drive short of Pescara.')
B('Battle of San Pietro Infine', '1943-12-08', '1943-12-17', (41.45, 13.96), 'M', IT, 'A', 'battle', 'USA ITA', 'DEU',
  'Fred L. Walker', 'Fridolin von Senger und Etterlin', None, None,
  'US 36th Division takes San Pietro after costly assaults',
  'A mountain battle on the Winter Line, filmed by John Huston for his documentary. The village was destroyed and never rebuilt on its old site.')
B('Battle of Rapido River', '1944-01-20', '1944-01-22', (41.47, 13.83), 'M', IT, 'X', 'battle', 'USA', 'DEU',
  'Fred L. Walker;Mark Clark', 'Eberhard Rodt', None, (L(t=[1681, 2100]), L(t=[64, 250])),
  'US 36th Division attempt to cross the Rapido fails',
  'Ordered to support the Anzio landing, the division crossed into prepared defences. The disaster prompted a congressional inquiry after the war.')
B('Battle of Cisterna', '1944-01-30', '1944-02-02', (41.59, 12.83), 'M', 'Operation Shingle', 'X', 'battle', 'USA', 'DEU',
  'Lucian Truscott;William O. Darby', 'Eberhard von Mackensen', (767, None), (L(k=12, c=[743, 761]), None),
  'Two Ranger battalions destroyed attempting to infiltrate Cisterna',
  'Rangers advanced into a trap and only six of 767 returned. It marked the end of Allied hopes of a quick breakout from Anzio.')
B('Operation Diadem', '1944-05-11', '1944-06-05', (41.48, 13.8), 'M', IT, 'A', 'operation', 'GBR USA FRA POL CAN', 'DEU',
  'Harold Alexander;Mark Clark;Oliver Leese', 'Albert Kesselring', None, None,
  'Gustav Line broken; Rome taken on 4 June',
  'A coordinated offensive with French mountain troops breaking through the Aurunci Mountains. Clark\'s turn toward Rome let German Tenth Army escape.')
B('Battle of Ancona', '1944-06-16', '1944-07-18', (43.6, 13.5), 'M', IT, 'A', 'battle', 'POL', 'DEU',
  'Władysław Anders', 'Joachim Lemelsen', None, None,
  'Polish II Corps takes Ancona port',
  'The Poles captured Ancona, giving the Allies a supply port on the Adriatic. It shortened the line of supply for the advance to the Gothic Line.')
B('Battle of Rimini (1944)', '1944-09-13', '1944-09-21', (44.06, 12.57), 'M', 'Gothic Line', 'A', 'battle', 'GBR CAN NZL GRC', 'DEU',
  'Oliver Leese', 'Traugott Herr', None, None,
  'Rimini taken; Allies enter the Po valley edge',
  'The heaviest fighting of Operation Olive. Losses and autumn rain stalled the Allies just short of the plains.')
B('Battle of Garfagnana', '1944-12-26', '1944-12-28', (44.1, 10.4), 'M', IT, 'X', 'battle', 'USA', 'DEU ITA',
  'Willis D. Crittenberger', 'Otto Fretter-Pico', None, None,
  'Axis offensive pushes back US 92nd Division',
  'Operation Wintergewitter was a small German–Italian offensive in the Serchio valley. It was the last Axis offensive in Italy.')
B('Battle of the Argenta Gap', '1945-04-12', '1945-04-19', (44.6, 11.83), 'M', 'Spring 1945 offensive in Italy', 'A', 'battle', 'GBR', 'DEU',
  'Richard McCreery', 'Traugott Herr', None, None,
  'Eighth Army breaks through to the Po plain',
  'British troops forced the narrow gap between Lake Comacchio and the flooded marshes. The breakthrough doomed German forces south of the Po.')
B('Battle of Monte Castello', '1944-11-24', '1945-02-21', (44.2, 10.9), 'M', IT, 'A', 'battle', 'BRA USA', 'DEU',
  'João Batista Mascarenhas de Morais', 'Otto Fretter-Pico', None, None,
  'Brazilian Expeditionary Force takes Monte Castello',
  'After four failed attacks the Brazilians took the peak in February 1945. It is the best remembered Brazilian battle of the war.')
B('Operation Achse', '1943-09-08', '1943-09-19', (42.0, 12.5), 'M', IT, 'X', 'operation', 'ITA', 'DEU',
  'Vittorio Ambrosio', 'Albert Kesselring;Erwin Rommel', None, (L(c=1006370), None),
  'Germany disarms the Italian army after the armistice',
  'German forces seized Italy and its Balkan territories, capturing over a million Italian soldiers. Hundreds of thousands were sent to Germany as forced labour.')
B('Massacre of the Acqui Division', '1943-09-13', '1943-09-22', (38.2, 20.5), 'M', IT, 'X', 'battle', 'ITA', 'DEU',
  'Antonio Gandin', 'Hubert Lanz', None, (L(k=[1300, 5000]), None),
  'Italian garrison of Cephalonia defeated; thousands executed',
  'The Italian division resisted German demands to disarm. After surrender thousands of soldiers were shot, one of the worst war crimes against prisoners in the war.')
B('Dodecanese campaign', '1943-09-08', '1943-11-22', (36.4, 27.5), 'M', 'Dodecanese campaign', 'X', 'operation', 'GBR ITA GRC', 'DEU',
  'Henry Maitland Wilson', 'Friedrich-Wilhelm Müller', None, None,
  'German forces retake the Aegean islands',
  'Britain tried to seize the Italian-held Dodecanese after the armistice. Without air cover the garrisons on Kos, Leros and Samos were defeated.')
B('Battle of Kos', '1943-10-03', '1943-10-04', (36.85, 27.15), 'M', 'Dodecanese campaign', 'X', 'amphibious', 'GBR ITA', 'DEU',
  'L. R. F. Kenyon', 'Friedrich-Wilhelm Müller', None, None,
  'Germans capture Kos and its airfield',
  'The loss of Kos\'s airfield left the other British-held islands without fighter cover. The Germans executed over 100 Italian officers after the battle.')
# ---- Yugoslavia, Greece, Albania ----
B('Battle of the Neretva', '1943-01-20', '1943-03-31', (43.6, 17.8), 'M', YU, 'A', 'battle', 'YUG', 'DEU ITA HRV',
  'Josip Broz Tito', 'Alexander Löhr;Mario Robotti', (20000, 150000), None,
  'Partisans break out across the Neretva with their wounded',
  'Case White was a major Axis offensive against Tito\'s partisans. The partisans escaped by blowing and rebuilding a bridge, then defeated the Chetniks.',
  n='Case White (Battle of the Neretva)')
B('Battle of the Sutjeska', '1943-05-15', '1943-06-16', (43.33, 18.68), 'M', YU, 'A', 'battle', 'YUG', 'DEU ITA BGR HRV',
  'Josip Broz Tito;Sava Kovačević', 'Alexander Löhr', (22148, 127000), (L(k=[6391, 7543]), L(k=[583, 1500])),
  'Partisan main force breaks out of encirclement at heavy cost',
  'Case Black was the largest Axis attempt to destroy Tito\'s army. A third of the partisans died, but the breakout became central to Yugoslav postwar identity.',
  n='Case Black (Battle of the Sutjeska)')
B('Raid on Drvar', '1944-05-25', '1944-05-26', (44.37, 16.38), 'M', YU, 'A', 'operation', 'YUG GBR', 'DEU',
  'Josip Broz Tito', 'Lothar Rendulic', None, (L(k=399), L(k=213, w=881)),
  'SS parachute assault fails to capture Tito',
  'Operation Rösselsprung dropped paratroopers on Tito\'s headquarters. Tito escaped through a cave, and was soon evacuated to Vis.')
B('Battle of Kozara', '1942-06-10', '1942-07-30', (45.0, 16.9), 'M', YU, 'X', 'battle', 'YUG', 'DEU HRV',
  'Josip Mažar Šoša', 'Friedrich Stahl', (3500, 38000), None,
  'Partisans in western Bosnia destroyed; tens of thousands of civilians deported',
  'An Axis offensive cleared the Kozara mountain. Many civilians were sent to Jasenovac and other camps.')
B('Uprising in Serbia (1941)', '1941-07-07', '1941-12-05', (43.9, 20.4), 'M', YU, 'X', 'uprising', 'YUG', 'DEU',
  'Josip Broz Tito;Draža Mihailović', 'Franz Böhme', None, None,
  'Republic of Užice suppressed; mass reprisals',
  'Partisans and Chetniks briefly freed much of western Serbia. German reprisals, such as the Kragujevac massacre, killed thousands of civilians.')
B('Gorgopotamos', '1942-11-25', '1942-11-26', (38.83, 22.32), 'M', 'Greek Resistance', 'A', 'operation', 'GRC GBR', 'ITA',
  'Eddie Myers;Napoleon Zervas;Aris Velouchiotis', '', (150, 100), None,
  'Railway viaduct demolished by SOE and Greek partisans',
  'Rival Greek resistance groups ELAS and EDES cooperated with British SOE to cut the main supply railway to Piraeus. It was one of the first major sabotage operations in occupied Europe.',
  n='Operation Harling (Gorgopotamos viaduct)')
# ---- NW Europe 1942-45 ----
B('Operation Frankton', '1942-12-07', '1942-12-12', (45.0, -0.6), 'W', 'Combined Operations raids', 'A', 'operation', 'GBR', 'DEU',
  'Herbert Hasler', '', (10, None), (L(k=8), None),
  'Royal Marine canoeists damage ships in Bordeaux harbour',
  'Of ten "Cockleshell Heroes" only two survived; six were executed under Hitler\'s Commando Order. Limpet mines damaged several blockade runners.')
B('Operation Gunnerside', '1943-02-27', '1943-02-28', (59.87, 8.48), 'W', 'Norwegian heavy water sabotage', 'A', 'operation', 'NOR GBR', 'DEU',
  'Joachim Rønneberg', '', (9, None), None,
  'Norwegian commandos destroy heavy water production at Vemork',
  'Following the failed glider raid Freshman, Norwegian SOE agents blew up the electrolysis cells. It set back the German nuclear programme without a shot fired.')
B('Merville Gun Battery', '1944-06-06', '1944-06-06', (49.27, -0.2), 'W', OV, 'A', 'battle', 'GBR', 'DEU',
  'Terence Otway', 'Raimund Steiner', (150, 130), (L(k=[65, 75]), L(k=[22, 50], c=22)),
  'British paratroopers silence the coastal battery',
  'Only about 150 of 600 paratroopers reached the rendezvous after a scattered drop. They stormed the battery overlooking Sword Beach.',
  n='Battle of Merville Gun Battery')
B('Operation Deadstick', '1944-06-06', '1944-06-06', (49.24, -0.27), 'W', OV, 'A', 'operation', 'GBR', 'DEU',
  'John Howard', 'Hans Schmidt', (181, 50), (L(k=2, w=14), None),
  'Glider troops capture Pegasus and Horsa bridges intact',
  'Gliders landed within metres of the bridges over the Caen Canal and Orne. It was one of the opening actions of D-Day.')
B('Pointe du Hoc', '1944-06-06', '1944-06-08', (49.4, -0.99), 'W', OV, 'A', 'battle', 'USA', 'DEU',
  'James Earl Rudder', 'Dietrich Kraiss', (225, 200), (L(t=135), None),
  'US Rangers scale the cliffs and destroy relocated guns',
  'Rangers climbed 30 m cliffs under fire to reach the battery. The guns had been moved inland, where a patrol found and destroyed them.')
B('Battle of Carentan', '1944-06-10', '1944-06-15', (49.3, -1.25), 'W', OV, 'A', 'battle', 'USA', 'DEU',
  'Maxwell Taylor', 'Friedrich von der Heydte', None, None,
  '101st Airborne takes Carentan, linking Utah and Omaha',
  'Paratroopers fought along the causeway and repulsed a counter-attack by 17th SS Panzergrenadier Division at "Bloody Gulch". The link-up secured the American beachhead.')
B('Battle of Villers-Bocage', '1944-06-13', '1944-06-13', (49.08, -0.65), 'W', 'Battle of Caen', 'X', 'battle', 'GBR', 'DEU',
  'Robert Hinde', 'Michael Wittmann', None, None,
  'British armoured thrust halted by Tiger tanks',
  'Wittmann\'s Tigers ambushed the British 7th Armoured Division\'s spearhead. The failure stalled British plans to outflank Caen.')
B('Operation Epsom', '1944-06-26', '1944-06-30', (49.13, -0.53), 'W', 'Battle of Caen', 'I', 'operation', 'GBR', 'DEU',
  'Richard O\'Connor', 'Paul Hausser', None, (L(t=[4020, 4078]), L(t=3000)),
  'British bridgehead over the Odon; German panzer reserves drawn in',
  'Fresh British divisions attacked west of Caen. It failed to take the city but committed German panzer reserves meant for counter-attack.')
B('Operation Charnwood', '1944-07-08', '1944-07-09', (49.18, -0.37), 'W', 'Battle of Caen', 'A', 'operation', 'GBR CAN', 'DEU',
  'John Crocker', 'Heinrich Eberbach', None, None,
  'Northern Caen captured after heavy bombing',
  'Bombers flattened parts of the city before the assault. British and Canadian troops took Caen north of the Orne.')
B('Operation Goodwood', '1944-07-18', '1944-07-20', (49.13, -0.25), 'W', 'Battle of Caen', 'I', 'operation', 'GBR CAN', 'DEU',
  'Bernard Montgomery;Richard O\'Connor', 'Heinrich Eberbach', None, (L(t=5537), None),
  'Massive armoured attack east of Caen stalls with heavy tank losses',
  'Three armoured divisions lost around 400 tanks on Bourguébus Ridge. It kept German armour pinned at Caen just before Operation Cobra.', tanksA=1100)
B('Operation Totalize', '1944-08-08', '1944-08-09', (49.07, -0.3), 'W', 'Falaise Pocket', 'A', 'operation', 'CAN POL GBR', 'DEU',
  'Guy Simonds', 'Kurt Meyer', None, None,
  'Canadians advance toward Falaise using armoured personnel carriers',
  'A night attack in improvised "Kangaroo" carriers broke the German line. Momentum faded on the second day, short of Falaise.')
B('Battle of Mont Ormel', '1944-08-19', '1944-08-21', (48.86, 0.1), 'W', 'Falaise Pocket', 'A', 'battle', 'POL CAN', 'DEU',
  'Stanisław Maczek', 'Paul Hausser', (1560, None), (L(k=351, w=1002), L(k=2000, c=5000)),
  'Polish 1st Armoured Division holds "Maczuga" to close the Falaise gap',
  'Poles on Hill 262 blocked German escape routes for two days. Montgomery said the Germans were "in a bottle and the Poles were the cork".')
B('Operation Lüttich', '1944-08-07', '1944-08-13', (48.68, -0.95), 'W', OV, 'A', 'operation', 'USA GBR', 'DEU',
  'Omar Bradley', 'Hans von Funck', None, None,
  'German counter-attack at Mortain defeated',
  'Hitler ordered panzer divisions to cut off the American breakout at Avranches. Hill 317\'s defenders and Allied aircraft stopped it, setting up the Falaise encirclement.',
  n='Operation Lüttich (Battle of Mortain)')
B('Battle for Brest', '1944-08-07', '1944-09-19', (48.39, -4.49), 'W', 'Brittany campaign', 'A', 'siege', 'USA', 'DEU',
  'Troy H. Middleton', 'Hermann-Bernhard Ramcke', None, (L(t=9831), L(c=38000)),
  'Brest captured after siege; port destroyed',
  'Three US divisions took the U-boat port, which the Germans demolished. The heavy cost questioned the value of capturing ports in ruins.',
  n='Battle for Brest (1944)')
B('Battle of Arracourt', '1944-09-18', '1944-09-29', (48.73, 6.53), 'W', 'Lorraine campaign', 'A', 'battle', 'USA', 'DEU',
  'John S. Wood', 'Hasso von Manteuffel', None, None,
  'US 4th Armored Division defeats Fifth Panzer Army counter-attack',
  'The largest tank battle on the US front before the Bulge. Shermans in fog beat Panthers using local knowledge and air support.')
B('Battle of Metz', '1944-09-27', '1944-12-13', (49.12, 6.18), 'W', 'Lorraine campaign', 'A', 'siege', 'USA', 'DEU',
  'George S. Patton', 'Otto von Knobelsdorff', None, None,
  'Fortress city taken after months of fighting',
  'Patton\'s Third Army struggled against Metz\'s ring of forts. The last fort surrendered in December.')
B('Battle of Arnhem', '1944-09-17', '1944-09-26', (51.98, 5.91), 'W', 'Operation Market Garden', 'X', 'battle', 'GBR POL', 'DEU',
  'Roy Urquhart;John Frost;Stanisław Sosabowski', 'Wilhelm Bittrich;Walter Model', (10600, None), (L(k=1984, c=6854), L(k=[1300, 1725], w=2000)),
  '1st Airborne Division destroyed; Rhine bridge not held',
  'British paratroopers held the north end of Arnhem bridge for four days. Fewer than a quarter of the division escaped across the Rhine.')
B('Battle of Nijmegen', '1944-09-17', '1944-09-20', (51.85, 5.87), 'W', 'Operation Market Garden', 'A', 'battle', 'USA GBR', 'DEU',
  'James M. Gavin', 'Heinz Harmel', None, None,
  'Waal bridges seized after a daylight boat assault',
  'US paratroopers crossed the Waal river in canvas boats under fire. The bridge was taken, but the advance to Arnhem was too late.')
B('Battle of Overloon', '1944-09-30', '1944-10-18', (51.57, 5.95), 'W', 'Operation Market Garden', 'A', 'battle', 'GBR USA', 'DEU',
  'Miles Dempsey', 'Erich Straube', None, None,
  'Venlo salient attacked; Overloon taken',
  'One of the largest tank battles in the Netherlands. British troops took Overloon and Venray after heavy fighting.')
B('Operation Infatuate', '1944-11-01', '1944-11-08', (51.52, 3.45), 'W', 'Battle of the Scheldt', 'A', 'amphibious', 'GBR CAN NOR FRA', 'DEU',
  'Guy Simonds', 'Wilhelm Daser', None, None,
  'Commandos and Canadians capture Walcheren Island',
  'After the RAF breached the dykes, commandos landed at Flushing and Westkapelle. The capture opened Antwerp to Allied shipping.')
B('Operation Queen', '1944-11-16', '1944-12-16', (50.85, 6.3), 'W', 'Siegfried Line campaign', 'I', 'operation', 'USA', 'DEU',
  'Omar Bradley', 'Gustav-Adolf von Zangen', None, None,
  'Slow costly US advance to the Roer',
  'Preceded by the largest tactical bombing of the war, the offensive gained little. The Roer dams remained a threat.')
B('Battle of Elsenborn Ridge', '1944-12-16', '1944-12-26', (50.47, 6.22), 'W', 'Battle of the Bulge', 'A', 'battle', 'USA', 'DEU',
  'Leonard T. Gerow', 'Sepp Dietrich', None, None,
  'US defence blocks Sixth Panzer Army\'s northern route',
  'Infantry divisions held the twin villages of Rocherath-Krinkelt and the ridge. The Germans were denied the best roads to Antwerp.')
B('Battle of St. Vith', '1944-12-16', '1944-12-21', (50.28, 6.13), 'W', 'Battle of the Bulge', 'X', 'battle', 'USA', 'DEU',
  'Bruce C. Clarke;Robert W. Hasbrouck', 'Hasso von Manteuffel', None, None,
  'Road junction held for six days before withdrawal',
  'American armour delayed the German timetable at a key junction. Montgomery allowed the defenders to withdraw on 21 December.')
B('Operation Bodenplatte', '1945-01-01', '1945-01-01', (51.0, 5.0), 'W', 'Battle of the Bulge', 'A', 'air', 'GBR USA CAN', 'DEU',
  'Arthur Coningham', 'Dietrich Peltz', None, (L(k=[300, 465]), L(k=213, c=70)),
  'Luftwaffe raid destroys Allied aircraft on the ground but loses irreplaceable pilots',
  'Around 900 German aircraft attacked airfields in the Low Countries. Allied losses were quickly replaced; German fighter losses were not.')
B('Operation Grenade', '1945-02-23', '1945-03-10', (51.0, 6.3), 'W', NWE, 'A', 'operation', 'USA', 'DEU',
  'William Hood Simpson', 'Gustav-Adolf von Zangen', None, None,
  'US Ninth Army crosses the Roer and reaches the Rhine',
  'Delayed by flooding from the Roer dams, Ninth Army attacked once waters fell. It linked up with Veritable to clear the west bank of the Rhine.')
B('Operation Lumberjack', '1945-03-01', '1945-03-07', (50.5, 7.0), 'W', NWE, 'A', 'operation', 'USA', 'DEU', 'Omar Bradley', 'Gerd von Rundstedt', None, None,
  'US First and Third Armies reach the Rhine; Cologne taken',
  'The offensive cleared the Rhine\'s west bank between Cologne and Koblenz. It led directly to the capture of the Remagen bridge.')
B('Operation Undertone', '1945-03-15', '1945-03-24', (49.4, 7.5), 'W', NWE, 'A', 'operation', 'USA FRA', 'DEU',
  'Alexander Patch;George S. Patton', 'Paul Hausser', None, None,
  'Saar–Palatinate triangle cleared',
  'US Seventh and Third Armies trapped many German units west of the Rhine. It set up crossings at Oppenheim and Worms.')
B('Battle of Nuremberg', '1945-04-16', '1945-04-20', (49.45, 11.08), 'W', NWE, 'A', 'battle', 'USA', 'DEU',
  'Alexander Patch', 'Karl Holz', None, None,
  'Nazi party rally city taken on Hitler\'s birthday',
  'US Seventh Army fought five days to take the city. The swastika atop the rally grounds tribune was blown up for the newsreels.')
B('Battle of Bremen (1945)', '1945-04-04', '1945-04-27', (53.08, 8.8), 'W', NWE, 'A', 'battle', 'GBR', 'DEU',
  'Brian Horrocks', 'Fritz Becker', None, None,
  'XXX Corps captures Bremen',
  'British forces took the major port after a week of fighting. It was among the last big city battles in the west.')
B('Georgian uprising on Texel', '1945-04-05', '1945-05-20', (53.07, 4.8), 'W', NWE, 'X', 'uprising', 'SUN', 'DEU',
  'Shalva Loladze', 'Klaus Breitner', (800, None), (L(k=565), L(k=800)),
  'Georgian prisoner-soldiers rise against German garrison',
  'Georgian soldiers in German service revolted on the Dutch island. Fighting continued past VE-Day, making it among Europe\'s last battles of the war.')
B('Battle of Castle Itter', '1945-05-05', '1945-05-05', (47.47, 12.14), 'W', NWE, 'A', 'battle', 'USA', 'DEU',
  'John C. Lee', '', (14, None), None,
  'Americans and Wehrmacht soldiers defend French VIP prisoners against the SS',
  'US soldiers, anti-Nazi Germans and prisoners including two former French premiers fought off Waffen-SS troops. It was the only time Americans and Germans fought side by side in the war.')
# ---- Atlantic, Arctic, Bay of Biscay ----
B('Convoy PQ 18', '1942-09-02', '1942-09-21', (73.0, 20.0), 'A', AC, 'A', 'naval', 'GBR SUN USA', 'DEU',
  'Robert Burnett', 'Hermann Göring;Hubert Schmundt', None, None,
  '27 of 40 merchant ships reach Archangel; heavy Luftwaffe losses',
  'The first Arctic convoy with an escort carrier. German air units lost about 40 aircraft, ending massed air attacks on later convoys.')
B('Convoy PQ 13', '1942-03-20', '1942-03-31', (72.0, 32.0), 'A', AC, 'I', 'naval', 'GBR SUN', 'DEU',
  'Stuart Bonham Carter', '', None, None,
  'Convoy scattered by storm; HMS Trinidad torpedoes itself',
  'Five merchant ships were lost to German destroyers, aircraft and U-boats. The cruiser Trinidad was damaged when its own torpedo circled back.')
B('Convoy PQ 16', '1942-05-21', '1942-05-30', (73.0, 25.0), 'A', AC, 'A', 'naval', 'GBR SUN USA', 'DEU',
  'Richard Onslow', '', None, None,
  '28 of 35 ships reach Murmansk despite heavy air attacks',
  'In near-constant daylight the convoy endured days of air attack. Its success led to optimism that PQ 17 would shatter.')
B('Operation Source', '1943-09-20', '1943-09-22', (70.0, 23.0), 'A', AC, 'A', 'naval', 'GBR', 'DEU',
  'Godfrey Place;Donald Cameron', '', (6, None), None,
  'Midget submarines cripple the battleship Tirpitz',
  'X-craft penetrated Kaafjord and laid charges under Tirpitz. The battleship was out of action for six months, and two commanders won the Victoria Cross.')
B('Operation Tungsten', '1944-04-03', '1944-04-03', (70.0, 23.0), 'A', AC, 'A', 'air', 'GBR', 'DEU',
  'Bruce Fraser;Henry Moore', '', None, (L(k=9), L(k=122, w=316)),
  'Fleet Air Arm dive bombers damage Tirpitz',
  'Barracuda bombers achieved 14 hits on the battleship. Tirpitz was out of action for another three months.')
B('Operation Stonewall', '1943-12-27', '1943-12-29', (45.5, -13.0), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'Charles Clarke', 'Hans Erdmenger', None, (L(k=2), L(k=400)),
  'British cruisers sink three German destroyers in the Bay of Biscay',
  'Two cruisers beat off a stronger German destroyer force sent to escort a blockade runner. It was the largest surface action in the Bay of Biscay.',
  n='Battle of the Bay of Biscay')
B('Battle of Ushant (1944)', '1944-06-09', '1944-06-09', (48.5, -5.0), 'A', OV, 'A', 'naval', 'GBR CAN POL', 'DEU',
  'Basil Jones', 'Theodor von Bechtolsheim', None, None,
  'Allied destroyers defeat German flotilla trying to reach Normandy',
  'German destroyers attempting to attack the invasion fleet were intercepted off Brittany. Two were destroyed and the rest withdrew.')
B('Convoy SC 42', '1941-09-09', '1941-09-16', (62.0, -40.0), 'A', BA, 'X', 'naval', 'CAN GBR', 'DEU',
  'James Douglas Prentice', 'Karl Dönitz', None, None,
  'Wolf pack sinks 16 ships of a slow convoy off Greenland',
  'A weakly escorted Canadian group lost a large part of its convoy. The disaster prompted reforms in Royal Canadian Navy training and escort groups.')
B('Convoy HG 76', '1941-12-14', '1941-12-23', (36.0, -15.0), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'Frederic John Walker', 'Karl Dönitz', None, None,
  'Five U-boats sunk for the loss of two merchant ships and the escort carrier Audacity',
  'Walker\'s escort group pioneered aggressive anti-submarine tactics and showed the value of escort carriers. Dönitz called it a serious setback.')
B('Convoy ONS 154', '1942-12-26', '1942-12-30', (45.0, -25.0), 'A', BA, 'X', 'naval', 'CAN GBR', 'DEU',
  'Guy Windeyer', 'Karl Dönitz', None, None,
  '14 merchant ships sunk; worst convoy loss of the Canadian escort force',
  'A Canadian escort group lacking radar and air cover was overwhelmed. Afterwards Canadian groups were withdrawn for retraining.')
B('Convoy TM 1', '1943-01-03', '1943-01-11', (25.0, -30.0), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'Richard Boyle', 'Karl Dönitz', None, None,
  'Seven of nine tankers sunk',
  'The convoy of tankers to North Africa was intercepted near the Azores. It was proportionally the most costly convoy battle of the war.')
B('Convoy SL 125', '1942-10-26', '1942-11-01', (30.0, -18.0), 'A', BA, 'I', 'naval', 'GBR', 'DEU', '', 'Karl Dönitz', None, None,
  '12 merchant ships sunk; U-boats drawn away from Torch convoys',
  'Wolf packs savaged this convoy off West Africa. By chance it diverted U-boats while the Torch invasion convoys passed undetected.')
# ---- Air war over Europe ----
B('Bombing of Lübeck in World War II', '1942-03-28', '1942-03-29', (53.87, 10.69), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, None,
  'Medieval centre burned by incendiary attack',
  'The first big success for Harris\'s area-bombing policy. In reply Hitler ordered the "Baedeker raids" on historic British cities.',
  civ=320)
B('Baedeker Blitz', '1942-04-23', '1942-06-06', (51.4, -1.5), 'G', 'The Blitz', 'X', 'bombing', 'GBR', 'DEU',
  '', 'Hugo Sperrle', None, None,
  'Reprisal raids on Exeter, Bath, Norwich, York and Canterbury',
  'German raids struck historic cities chosen, allegedly, from the Baedeker guidebook. About 1,600 civilians were killed.', civ=1637)
B('Bombing of Essen in World War II', '1943-03-05', '1943-03-06', (51.46, 7.01), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, None,
  'Krupp works hit; opening of the Battle of the Ruhr',
  'The 5 March raid with Oboe target-marking began a five-month campaign against the Ruhr. Essen and the Krupp armaments works were raided repeatedly.')
B('Battle of the Ruhr', '1943-03-05', '1943-07-31', (51.45, 7.2), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', 'Josef Kammhuber', None, (L(k=5000), None),
  'Bomber Command devastates the Ruhr industrial cities',
  'Using Oboe radar, Bomber Command hit the Ruhr in 43 major raids. Bomber losses were heavy, but production was disrupted, causing what Speer called a crisis.')
B('Bombing of Kassel in World War II', '1943-10-22', '1943-10-23', (51.32, 9.5), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, None,
  'Firestorm kills about 10,000 in Kassel',
  'A concentrated raid caused a firestorm second only to Hamburg in 1943. Production of tanks and locomotives was disrupted.',
  civ=10000)
B('Bombing of Darmstadt in World War II', '1944-09-11', '1944-09-12', (49.87, 8.65), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU', 'Arthur Harris', '', None, None,
  'Firestorm destroys most of the old town',
  'A single raid by No. 5 Group created a firestorm. Over 11,000 people died.', civ=[11000, 12500])
B('Bombing of Würzburg in World War II', '1945-03-16', '1945-03-16', (49.79, 9.94), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU', 'Arthur Harris', '', None, None,
  'About 90 per cent of the historic city destroyed',
  'A 17-minute raid by No. 5 Group burned the baroque city. About 5,000 people died.', civ=5000)
B('Bombing of Heilbronn in World War II', '1944-12-04', '1944-12-04', (49.14, 9.22), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU', 'Arthur Harris', '', None, None,
  'City centre destroyed by firestorm',
  'A raid aimed at the rail junction burned the old town. About 6,500 people died.', civ=6500)
B('Bombing of Nuremberg in World War II', '1944-03-30', '1944-03-31', (49.45, 11.08), 'G', CBO, 'X', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', 'Josef Schmid', None, (L(k=545), None),
  '95 bombers lost; Bomber Command\'s worst night',
  'German night fighters intercepted the bomber stream in bright moonlight. The loss rate ended the Battle of Berlin and pause in deep raids followed.', aircraftA=795)
B('Bombing of Peenemünde in World War II', '1943-08-17', '1943-08-18', (54.14, 13.77), 'G', CBO, 'A', 'bombing', 'GBR', 'DEU',
  'Arthur Harris', '', None, (L(k=215), None),
  'V-2 rocket research centre damaged; programme delayed',
  'Operation Hydra hit the rocket research site on the Baltic coast. It killed scientist Walter Thiel and pushed V-2 production underground.', aircraftA=596)
B('Operation Jericho', '1944-02-18', '1944-02-18', (49.92, 2.3), 'W', 'Western Front air war', 'A', 'air', 'GBR AUS NZL', 'DEU',
  'Percy Pickard;Basil Embry', '', None, None,
  'Mosquitoes breach Amiens prison walls; hundreds escape',
  'Low-level Mosquito bombers attacked the prison holding French Resistance members. Around 250 escaped, though over 100 were killed; Pickard died.')
B('Bombing of Sofia in World War II', '1943-11-14', '1944-04-17', (42.7, 23.32), 'M', 'Air war over the Balkans', 'A', 'bombing', 'USA GBR', 'BGR',
  'Nathan Twining', '', None, None,
  'Repeated raids devastate Sofia',
  'Allied air forces bombed Bulgaria\'s capital to push it out of the Axis. The raids killed over 1,000 and drove much of the population out.', civ=1374)
B('Bombing of Rome in World War II', '1943-07-19', '1944-06-04', (41.9, 12.5), 'M', IT, 'A', 'bombing', 'USA GBR', 'ITA DEU', 'James Doolittle', '', None, None,
  'Rail yards bombed; Pope visits damaged San Lorenzo',
  'The first raid on 19 July 1943 killed around 3,000 people. Within a week Mussolini was removed from power.', civ=3000)
