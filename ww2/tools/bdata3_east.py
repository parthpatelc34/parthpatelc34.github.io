from bcommon import B, L
KR = 'Krivosheev, Soviet Casualties and Combat Losses (1997)'
GH = 'Glantz & House, When Titans Clashed (1995/2015)'
BB = 'Operation Barbarossa'
EF = 'Eastern Front (World War II)'
CB = 'Case Blue'

B('Operation Barbarossa', '1941-06-22', '1941-12-05', (54.0, 30.0), 'E', BB, 'I', 'operation', 'SUN', 'DEU ROU FIN ITA HUN SVK HRV',
  'Joseph Stalin;Georgy Zhukov;Semyon Timoshenko;Kliment Voroshilov;Semyon Budyonny', 'Adolf Hitler;Wilhelm Ritter von Leeb;Fedor von Bock;Gerd von Rundstedt',
  ([2680000, 2900000], [3767000, 3800000]),
  (L(t=[4000000, 5000000], c=[2500000, 3300000]), L(k=186452, w=655179, m=40054, t=881685)),
  'Axis conquers vast territory but fails to defeat the USSR',
  'The largest invasion in history. The Wehrmacht destroyed most of the pre-war Red Army and reached the gates of Moscow and Leningrad, but the Soviet state survived and the plan for a quick victory failed.',
  turn=True, tanksA=[11000, 23000], tanksX=[3350, 3795],
  note='The Allied strength is Soviet forces in the western military districts at the start.',
  figs=[('Krivosheev (1997), 22 Jun–31 Dec 1941', 4473820, None), ('German army records', None, 881685, 'to early Dec 1941'), ('Glantz & House', [4000000, 4500000], None)],
  src=[KR, GH])
B('Battle of Białystok–Minsk', '1941-06-22', '1941-07-03', (53.5, 25.5), 'E', BB, 'X', 'battle', 'SUN', 'DEU',
  'Dmitry Pavlov', 'Fedor von Bock;Heinz Guderian;Hermann Hoth', (625000, None),
  (L(t=417729, c=[290000, 324000]), None), 'Western Front encircled and destroyed',
  'Panzer groups closed pincers near Minsk, trapping most of the Soviet Western Front. Its commander Pavlov was shot on Stalin\'s orders.', src=[KR])
B('Battle of Raseiniai', '1941-06-23', '1941-06-27', (55.38, 23.12), 'E', BB, 'X', 'battle', 'SUN', 'DEU',
  'Aleksei Kurkin', 'Erich Hoepner;Georg-Hans Reinhardt', None, None, 'Soviet mechanised corps destroyed in Lithuania',
  'A major early tank battle in the Baltic; the KV-1 heavy tank shocked German troops but Soviet counter-attacks were uncoordinated.')
B('Battle of Brody (1941)', '1941-06-23', '1941-06-30', (50.08, 25.15), 'E', BB, 'X', 'battle', 'SUN', 'DEU',
  'Mikhail Kirponos;Georgy Zhukov', 'Gerd von Rundstedt;Paul Ludwig Ewald von Kleist', None, None, 'Soviet counter-attack fails with heavy tank losses',
  'One of the largest tank battles of the war, with several thousand Soviet tanks committed. It delayed Army Group South by about a week.', tanksA=3500, tanksX=750)
B('Defense of Brest Fortress', '1941-06-22', '1941-06-29', (52.08, 23.66), 'E', BB, 'X', 'siege', 'SUN', 'DEU',
  'Pyotr Gavrilov;Yefim Fomin', 'Fritz Schlieper', (9000, 17000), (L(k=2000, c=6800), L(k=482, w=1000)),
  'Fortress taken after a week of resistance', 'The border fortress held out long after the front moved east. It became a Soviet symbol of resistance.')
B('Battle of Smolensk (1941)', '1941-07-10', '1941-09-10', (54.78, 32.05), 'E', BB, 'X', 'battle', 'SUN', 'DEU',
  'Semyon Timoshenko;Andrey Yeryomenko;Georgy Zhukov', 'Fedor von Bock;Heinz Guderian;Hermann Hoth', (581600, 430000),
  (L(t=759974, k=486171), L(t=[100000, 250000])), 'Germans take Smolensk but advance on Moscow is delayed',
  'A pocket battle that captured hundreds of thousands of Soviet troops, but the Yelnya counter-offensive and stubborn fighting slowed Army Group Centre for two months.',
  note='Soviet k = irrecoverable losses (killed, missing, captured).', src=[KR])
B('Battle of Uman', '1941-07-15', '1941-08-08', (48.75, 30.22), 'E', BB, 'X', 'battle', 'SUN', 'DEU HUN ROU',
  'Ivan Tyulenev;Pavel Ponedelin', 'Gerd von Rundstedt;Paul Ludwig Ewald von Kleist', None, (L(c=[103000, 103000]), None),
  'Two Soviet armies encircled', 'The 6th and 12th Armies were trapped south of Kiev. German records claimed 103,000 prisoners.')
B('Siege of Odessa (1941)', '1941-08-08', '1941-10-16', (46.48, 30.73), 'E', BB, 'X', 'siege', 'SUN', 'ROU DEU',
  'Gavriil Zhukov;Ivan Petrov', 'Nicolae Ciupercă;Iosif Iacobici', (34500, 340000), (L(t=41268, k=16578), L(k=17729, w=63345, m=11471, t=92545)),
  'Soviets evacuate Odessa by sea', 'The Romanian army besieged the port for 73 days at enormous cost. The garrison was evacuated to Sevastopol.', src=[KR])
B('Battle of Kiev (1941)', '1941-08-23', '1941-09-26', (50.45, 30.52), 'E', BB, 'X', 'battle', 'SUN', 'DEU HUN ROU',
  'Semyon Budyonny;Mikhail Kirponos;Semyon Timoshenko', 'Gerd von Rundstedt;Heinz Guderian;Paul Ludwig Ewald von Kleist', (627000, 540000),
  (L(k=616304, w=84240, t=700544), L(t=[61239, 100000])),
  'Largest encirclement in military history; South-Western Front destroyed',
  'Hitler diverted Guderian south to close a vast pocket east of Kiev. The Germans claimed 665,000 prisoners; the diversion may have cost them time before Moscow.',
  note='Soviet k = killed, missing and captured (Krivosheev).',
  figs=[('Krivosheev (1997)', 700544, None), ('German claim', None, None, '665,000 prisoners'), ('German records', None, 61239, 'German casualties')], src=[KR, GH])
B('Siege of Leningrad', '1941-09-08', '1944-01-27', (59.94, 30.31), 'E', EF, 'A', 'siege', 'SUN', 'DEU FIN ESP ITA',
  'Georgy Zhukov;Kliment Voroshilov;Leonid Govorov;Kirill Meretskov', 'Wilhelm Ritter von Leeb;Georg von Küchler;Carl Gustaf Emil Mannerheim', None,
  (L(k=1017881, w=2418185), None), 'Siege lifted after 872 days',
  'German and Finnish forces cut off Leningrad for nearly 900 days. Starvation, cold and shelling killed hundreds of thousands to over a million civilians — the deadliest siege in history.',
  civ=[632253, 1500000],
  note='Soviet k = killed, captured or missing in the Leningrad operations; w = wounded and sick.',
  figs=[('Soviet official (Nuremberg)', None, None, '632,253 civilian dead'), ('Later Russian estimates', None, None, '800,000–1,500,000 civilian dead'), ('Glantz, The Siege of Leningrad', None, None, 'c. 1,000,000 civilian dead')],
  src=[KR, 'Glantz, The Battle for Leningrad 1941–1944 (2002)'])
B('Battle of Moscow', '1941-10-02', '1942-01-07', (55.75, 37.62), 'E', EF, 'A', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Ivan Konev;Aleksandr Vasilevsky', 'Fedor von Bock;Heinz Guderian;Günther von Kluge', ([1250000, 1250000], [1000000, 1929000]),
  (L(t=[1029234, 1800000]), L(t=[174000, 400000])), 'Germans halted and driven back from Moscow',
  'Operation Typhoon encircled huge Soviet forces at Vyazma and Bryansk but stalled in mud and frost before Moscow. Zhukov\'s December counter-offensive, with fresh Siberian divisions, inflicted the Wehrmacht\'s first major defeat.',
  turn=True, tanksX=[1000, 2470],
  figs=[('Krivosheev (1997)', 1029234, None, 'defensive + offensive phases'), ('Other estimates', 1800000, None), ('German records', None, 174000), ('Other estimates', None, 400000)],
  src=[KR, GH])
B('Battle of Rostov (1941)', '1941-11-21', '1941-12-02', (47.23, 39.72), 'E', BB, 'A', 'battle', 'SUN', 'DEU',
  'Yakov Cherevichenko', 'Gerd von Rundstedt;Paul Ludwig Ewald von Kleist', None, None, 'Germans evicted from Rostov',
  'The first significant Soviet recapture of a city. Rundstedt was dismissed after ordering a retreat.')
B('Siege of Sevastopol (1941–1942)', '1941-10-30', '1942-07-04', (44.6, 33.52), 'E', EF, 'X', 'siege', 'SUN', 'DEU ROU',
  'Filipp Oktyabrsky;Ivan Petrov', 'Erich von Manstein', (106000, 350000), (L(t=200481, c=95000), None),
  'Fortress falls after 250 days', 'Manstein\'s Eleventh Army took the naval fortress with the heaviest artillery of the war, including the 800 mm Dora gun.')
B('Kerch–Feodosia landing operation', '1941-12-26', '1942-01-02', (45.35, 35.4), 'E', EF, 'A', 'amphibious', 'SUN', 'DEU ROU',
  'Dmitry Kozlov', 'Erich von Manstein', None, (L(t=41935), None), 'Soviets regain Kerch peninsula',
  'The largest Soviet amphibious operation of the war, opening a second front in Crimea.', src=[KR])
B('Battle of the Kerch Peninsula', '1942-05-08', '1942-05-19', (45.35, 36.47), 'E', CB, 'X', 'battle', 'SUN', 'DEU ROU',
  'Dmitry Kozlov;Lev Mekhlis', 'Erich von Manstein', (250000, 150000), (L(t=176566, c=170000), L(t=[7588, 7588])),
  'Crimean Front destroyed', 'Operation Trappenjagd routed three Soviet armies in eleven days and freed Manstein to attack Sevastopol.')
B('Battle of Rzhev', '1942-01-08', '1943-03-31', (56.26, 34.33), 'E', EF, 'I', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Ivan Konev', 'Walter Model;Günther von Kluge', None,
  (L(t=[1089370, 2300000]), L(t=[300000, 450000])), 'Germans hold the salient, then withdraw in Operation Büffel',
  'Fourteen months of repeated Soviet offensives against the salient west of Moscow, among the bloodiest of the war. Soviet historiography long played them down; the "Rzhev meat grinder" became a byword for losses.',
  n='Battles of Rzhev', figs=[('Krivosheev-based (Rzhev operations)', 1089370, None), ('Gerasimova (2007)', 2300000, None), ('German estimates', None, [300000, 450000])],
  src=[KR, 'Gerasimova, Rzhev Slaughterhouse (2013)'])
B('Lyuban offensive operation', '1942-01-07', '1942-04-30', (59.35, 31.25), 'E', EF, 'X', 'operation', 'SUN', 'DEU',
  'Kirill Meretskov;Andrey Vlasov', 'Georg von Küchler', None, (L(t=308367, k=95064), None),
  '2nd Shock Army encircled and destroyed', 'An attempt to relieve Leningrad that ended with the destruction of 2nd Shock Army; its commander Vlasov later defected.', src=[KR])
B('Demyansk pocket', '1942-02-08', '1942-04-21', (57.64, 32.47), 'E', EF, 'X', 'siege', 'SUN', 'DEU',
  'Pavel Kurochkin', 'Walter von Brockdorff-Ahlefeldt', (None, 95000), None, 'Pocket relieved; garrison supplied by air',
  'Some 100,000 German troops were supplied by air for months. The success encouraged Göring\'s fatal promise to supply Stalingrad.')
B('Second Battle of Kharkov', '1942-05-12', '1942-05-28', (49.99, 36.23), 'E', EF, 'X', 'battle', 'SUN', 'DEU ROU HUN ITA',
  'Semyon Timoshenko;Nikita Khrushchev', 'Fedor von Bock;Friedrich Paulus;Ewald von Kleist', (765300, 350000),
  (L(t=277190, k=170958), L(t=20000)), 'Soviet offensive encircled at Izium',
  'A premature Soviet offensive ran into a German counter-stroke. The disaster opened the way for Case Blue.', src=[KR])
B('Case Blue', '1942-06-28', '1942-11-24', (49.0, 40.0), 'E', CB, 'X', 'operation', 'SUN', 'DEU ROU ITA HUN',
  'Semyon Timoshenko;Aleksandr Vasilevsky', 'Fedor von Bock;Wilhelm List;Maximilian von Weichs', (1715000, 1570287), None,
  'Germans reach the Volga and the Caucasus', 'Germany\'s 1942 summer offensive aimed at the Caucasus oil fields. Splitting it between Stalingrad and the Caucasus overstretched the Axis armies.')
B('Battle of the Caucasus', '1942-07-25', '1943-10-09', (44.0, 42.0), 'E', CB, 'A', 'battle', 'SUN', 'DEU ROU SVK',
  'Ivan Tyulenev;Semyon Budyonny', 'Wilhelm List;Ewald von Kleist', None, None,
  'Germans fail to seize the main oil fields', 'German mountain troops raised the swastika on Mount Elbrus but the advance stopped short of Grozny and Baku.')
B('Battle of Stalingrad', '1942-08-23', '1943-02-02', (48.71, 44.51), 'E', CB, 'A', 'battle', 'SUN', 'DEU ROU ITA HUN HRV',
  'Georgy Zhukov;Aleksandr Vasilevsky;Andrey Yeryomenko;Vasily Chuikov;Konstantin Rokossovsky', 'Friedrich Paulus;Erich von Manstein;Hermann Hoth;Maximilian von Weichs',
  ([1143000, 1143000], [1040000, 1040000]),
  (L(k=478741, w=650878, t=1129619), L(t=[747300, 868374], c=91000)),
  'Sixth Army destroyed; first surrender of a German field army',
  'Months of street fighting in the ruins of Stalin\'s namesake city, followed by Operation Uranus\'s encirclement of 300,000 Axis troops. The surrender of Paulus\'s Sixth Army marked the turn of the war in the East.',
  turn=True,
  note='The strengths are those at the start of the Soviet counter-offensive (Nov 1942).',
  figs=[('Krivosheev (1997)', 1129619, None), ('Wikipedia infobox', 1129619, [747300, 868374]), ('Glantz & House', 1129619, [800000, 800000])],
  src=[KR, GH, 'Beevor, Stalingrad (1998)'])
B('Operation Uranus', '1942-11-19', '1942-11-23', (49.4, 43.5), 'E', CB, 'A', 'operation', 'SUN', 'DEU ROU',
  'Georgy Zhukov;Aleksandr Vasilevsky;Nikolai Vatutin', 'Maximilian von Weichs;Friedrich Paulus;Petre Dumitrescu', ([1143500, 1143500], [1040000, 1040000]),
  None, 'Axis forces in Stalingrad encircled', 'Pincers smashed through the Romanian armies on the flanks and met at Kalach in four days, trapping Sixth Army.', turn=True, tanksA=894, tanksX=675)
B('Operation Winter Storm', '1942-12-12', '1942-12-23', (48.0, 43.0), 'E', CB, 'A', 'operation', 'SUN', 'DEU ROU',
  'Rodion Malinovsky;Andrey Yeryomenko', 'Erich von Manstein;Hermann Hoth', None, None, 'German relief attempt halted 48 km from the pocket',
  'Manstein\'s attempt to break through to Stalingrad was stopped on the Myshkova river; Paulus did not break out.')
B('Operation Little Saturn', '1942-12-16', '1942-12-30', (49.5, 40.5), 'E', CB, 'A', 'operation', 'SUN', 'ITA DEU ROU',
  'Nikolai Vatutin;Filipp Golikov', 'Italo Gariboldi;Maximilian von Weichs', None, None, 'Italian Eighth Army destroyed',
  'The offensive shattered the Italian army on the Don and forced the Germans to abandon the relief of Stalingrad.')
B('Ostrogozhsk–Rossosh offensive', '1943-01-13', '1943-01-27', (50.86, 39.07), 'E', CB, 'A', 'operation', 'SUN', 'HUN ITA DEU',
  'Filipp Golikov', 'Gusztáv Jány', None, None, 'Hungarian Second Army destroyed',
  'The worst defeat in Hungarian military history. The Hungarian army lost over 100,000 men in the Don catastrophe.')
B('Operation Iskra', '1943-01-12', '1943-01-30', (59.9, 31.1), 'E', EF, 'A', 'operation', 'SUN', 'DEU',
  'Leonid Govorov;Kirill Meretskov', 'Georg Lindemann', (302800, None), (L(t=115082, k=33940), None),
  'Land corridor opened to Leningrad', 'A narrow corridor south of Lake Ladoga partially broke the siege, letting a railway supply the city.', src=[KR])
B('Battle of Velikiye Luki', '1942-11-24', '1943-01-20', (56.34, 30.54), 'E', EF, 'A', 'battle', 'SUN', 'DEU',
  'Maksim Purkayev', 'Kurt von der Chevallerie', None, (L(t=104022, k=31674), None),
  'Soviets capture Velikiye Luki', 'A smaller "Stalingrad" on the northern front: the garrison was destroyed after relief attempts failed.', src=[KR])
B('Operation Mars', '1942-11-25', '1942-12-20', (56.0, 34.0), 'E', EF, 'X', 'operation', 'SUN', 'DEU',
  'Georgy Zhukov;Ivan Konev;Maxim Purkayev', 'Walter Model', (667000, None),
  (L(t=[215674, 335000]), L(t=[40000, 40000])), 'Soviet offensive against the Rzhev salient fails',
  'Zhukov\'s companion offensive to Uranus was a costly failure, largely written out of Soviet histories. Glantz brought it to light in 1999.',
  figs=[('Krivosheev (1997)', 215674, None), ('Glantz, Zhukov\'s Greatest Defeat (1999)', 335000, 40000)], src=[KR, 'Glantz, Zhukov\'s Greatest Defeat (1999)'])
B('Third Battle of Kharkov', '1943-02-19', '1943-03-15', (49.99, 36.23), 'E', EF, 'X', 'battle', 'SUN', 'DEU',
  'Filipp Golikov;Nikolai Vatutin', 'Erich von Manstein;Paul Hausser', (346000, 160000), (L(t=86469, k=45219), L(t=[4500, 11500])),
  'Germans retake Kharkov and Belgorod', 'Manstein\'s "backhand blow" caught overextended Soviet forces and stabilised the front, creating the Kursk salient.', src=[KR])
B('Battle of Kursk', '1943-07-05', '1943-08-23', (51.73, 36.19), 'E', 'Battle of Kursk', 'A', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Konstantin Rokossovsky;Nikolai Vatutin;Ivan Konev', 'Erich von Manstein;Günther von Kluge;Walter Model;Hermann Hoth',
  (1910361, 780900), (L(t=863303, k=254470), L(t=[165000, 203000])),
  'Decisive Soviet victory; last major German offensive in the East',
  'Germany\'s Operation Citadel ran into deep Soviet defences and was stopped within a week. Soviet counter-offensives at Orel and Belgorod–Kharkov followed, and the strategic initiative passed permanently to the Red Army.',
  turn=True, tanksA=5128, tanksX=2928, aircraftA=2792, aircraftX=2110,
  note='Strengths are for the defensive phase (Citadel); losses cover 5 Jul–23 Aug including counter-offensives.',
  figs=[('Krivosheev (1997)', 863303, None, 'incl. Kutuzov and Rumyantsev'), ('Frieser (2007)', None, 203000, 'incl. Kutuzov and Rumyantsev'), ('Glantz & House (Citadel only)', 177847, 54182)],
  src=[KR, GH, 'Frieser et al., Germany and the Second World War vol. VIII (2007)', 'Zamulin, Demolishing the Myth (2011)'])
B('Battle of Prokhorovka', '1943-07-12', '1943-07-12', (51.03, 36.73), 'E', 'Battle of Kursk', 'I', 'battle', 'SUN', 'DEU',
  'Pavel Rotmistrov;Nikolai Vatutin', 'Paul Hausser', None, None,
  'German tactical success; Soviets halt the southern pincer',
  'Often called the largest tank battle in history, though modern research shows it was smaller and more one-sided than Soviet accounts claimed. The 5th Guards Tank Army lost several hundred tanks, the Germans only a handful written off.',
  tanksA=[300, 400], tanksX=[3, 5], note='tanksA/tanksX = tanks destroyed per Zamulin and Frieser.',
  src=['Zamulin, Demolishing the Myth (2011)'])
B('Operation Kutuzov', '1943-07-12', '1943-08-18', (52.97, 36.07), 'E', 'Battle of Kursk', 'A', 'operation', 'SUN', 'DEU',
  'Vasily Sokolovsky;Markian Popov;Konstantin Rokossovsky', 'Walter Model;Günther von Kluge', (1287600, 600000),
  (L(t=429890, k=112529), L(t=[86064, 86064])), 'Orel salient eliminated', 'The northern counter-offensive at Kursk that drove the Germans from Orel.', src=[KR])
B('Belgorod–Kharkov offensive operation', '1943-08-03', '1943-08-23', (50.6, 36.6), 'E', 'Battle of Kursk', 'A', 'operation', 'SUN', 'DEU',
  'Nikolai Vatutin;Ivan Konev', 'Erich von Manstein', (1144000, 300000), (L(t=255566, k=71611), None),
  'Kharkov liberated for the final time', 'Operation Polkovodets Rumyantsev ended the Kursk battles and opened the road to the Dnieper.', src=[KR])
B('Battle of Smolensk (1943)', '1943-08-07', '1943-10-02', (54.78, 32.05), 'E', EF, 'A', 'operation', 'SUN', 'DEU',
  'Vasily Sokolovsky;Andrey Yeryomenko', 'Günther von Kluge', (1253000, 850000), (L(t=451466, k=107645), None),
  'Smolensk liberated', 'A slow, costly advance that pinned Army Group Centre while the main offensive went south.', src=[KR])
B('Battle of the Dnieper', '1943-08-26', '1943-12-23', (49.0, 32.0), 'E', EF, 'A', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Nikolai Vatutin;Ivan Konev;Rodion Malinovsky;Konstantin Rokossovsky', 'Erich von Manstein;Ewald von Kleist', (2650000, 1250000),
  (L(k=417323, w=1285977, t=1703300), L(t=[372000, 1000000])), 'Soviets cross the Dnieper and liberate Kiev',
  'A huge offensive along a 1,400 km front to cross one of Europe\'s widest rivers. It recovered most of left-bank Ukraine and Kiev.',
  figs=[('Krivosheev (1997)', 1703300, None), ('German estimates', None, 372000), ('Soviet claims', None, 1000000)], src=[KR])
B('Battle of Kiev (1943)', '1943-11-03', '1943-12-22', (50.45, 30.52), 'E', EF, 'A', 'battle', 'SUN CSK', 'DEU',
  'Nikolai Vatutin', 'Erich von Manstein;Hermann Hoth', None, (L(t=118136, k=30569), None),
  'Kiev liberated on 6 November', 'Soviet forces broke out of the Lyutezh bridgehead and took the Ukrainian capital; a German counterstroke at Zhitomir failed to retake it.', src=[KR])
B('Leningrad–Novgorod offensive', '1944-01-14', '1944-03-01', (59.0, 30.5), 'E', EF, 'A', 'operation', 'SUN', 'DEU',
  'Leonid Govorov;Kirill Meretskov;Markian Popov', 'Georg von Küchler;Walter Model', (822000, 500000), (L(t=313953, k=76686), None),
  'Siege of Leningrad fully lifted', 'Army Group North was driven back to the Panther Line, ending the blockade on 27 January 1944.', src=[KR])
B('Dnieper–Carpathian offensive', '1943-12-24', '1944-04-17', (49.0, 28.0), 'E', EF, 'A', 'operation', 'SUN', 'DEU ROU HUN',
  'Georgy Zhukov;Ivan Konev;Rodion Malinovsky;Fyodor Tolbukhin', 'Erich von Manstein;Ewald von Kleist;Walter Model', (2406100, 1800000),
  (L(t=1192900, k=270198), None), 'Right-bank Ukraine liberated; Soviets reach the Carpathians',
  'The largest Soviet offensive of the winter of 1943–44, which reached Romania and the pre-war Polish border. Manstein was dismissed.', src=[KR])
B('Battle of the Korsun–Cherkassy Pocket', '1944-01-24', '1944-02-16', (49.42, 31.27), 'E', EF, 'A', 'battle', 'SUN', 'DEU',
  'Nikolai Vatutin;Ivan Konev', 'Erich von Manstein;Wilhelm Stemmermann', (336700, None),
  (L(t=80188, k=24286), L(t=[30000, 55000])), 'German pocket destroyed; about two-thirds break out',
  'Some 60,000 Germans were encircled; perhaps 40,000 escaped through a costly breakout, losing all heavy equipment.', src=[KR])
B('Crimean offensive', '1944-04-08', '1944-05-12', (45.0, 34.0), 'E', EF, 'A', 'operation', 'SUN', 'DEU ROU',
  'Fyodor Tolbukhin;Andrey Yeryomenko', 'Erwin Jaenecke;Karl Allmendinger', (462400, 230000), (L(t=84819, k=17754), L(t=[57500, 97000])),
  'Crimea and Sevastopol liberated', 'Seventeenth Army was destroyed attempting a sea evacuation from Sevastopol.', src=[KR])
B('Battle of Narva (1944)', '1944-02-02', '1944-08-10', (59.38, 28.19), 'E', EF, 'X', 'battle', 'SUN', 'DEU',
  'Leonid Govorov', 'Johannes Frießner;Felix Steiner', (200000, 123541), None,
  'German defensive success; front stabilised', 'German and Estonian units held the Narva isthmus for six months, delaying the Soviet advance into Estonia.')
B('Battle of Tali-Ihantala', '1944-06-25', '1944-07-09', (60.8, 28.83), 'E', 'Continuation War', 'X', 'battle', 'SUN', 'FIN DEU',
  'Leonid Govorov;Dmitri Gusev', 'Karl Lennart Oesch', (150000, 50000), (L(t=[18000, 22000]), L(t=8561)),
  'Finnish defensive victory', 'The largest battle in Nordic history. It halted the Soviet summer offensive and helped Finland negotiate an armistice rather than surrender.')
B('Operation Bagration', '1944-06-22', '1944-08-19', (54.0, 28.0), 'E', 'Operation Bagration', 'A', 'operation', 'SUN POL', 'DEU',
  'Aleksandr Vasilevsky;Georgy Zhukov;Konstantin Rokossovsky;Ivan Bagramyan;Ivan Chernyakhovsky', 'Ernst Busch;Walter Model', ([1670000, 2500000], [849000, 849000]),
  (L(k=180040, w=590848, t=770888), L(t=[399102, 670000])), 'Army Group Centre destroyed; Belarus liberated',
  'The Red Army\'s greatest victory: in two months it destroyed 28 of 34 divisions of Army Group Centre and advanced 600 km to the Vistula. German losses exceeded those at Stalingrad.',
  turn=True, tanksA=[2715, 5818], tanksX=[118, 553],
  figs=[('Krivosheev (1997)', 770888, None), ('Frieser (2007)', None, 399102), ('Zaloga', None, [300000, 350000]), ('Glantz & House', None, 450000)],
  src=[KR, GH, 'Zaloga, Bagration 1944 (1996)', 'Frieser et al., Germany and the Second World War vol. VIII (2007)'])
B('Lvov–Sandomierz offensive', '1944-07-13', '1944-08-29', (50.0, 23.0), 'E', EF, 'A', 'operation', 'SUN CSK', 'DEU HUN',
  'Ivan Konev', 'Josef Harpe', (1002200, 900000), (L(t=289296, k=65001), L(t=[198000, 350000])),
  'Western Ukraine liberated; Sandomierz bridgehead across the Vistula', 'Konev\'s front encircled eight German divisions at Brody and seized a bridgehead that launched the 1945 drive into Germany.', src=[KR])
B('Lublin–Brest offensive', '1944-07-18', '1944-08-02', (51.5, 23.0), 'E', 'Operation Bagration', 'A', 'operation', 'SUN POL', 'DEU',
  'Konstantin Rokossovsky', 'Walter Model', (416000, None), (L(t=123142, k=27598), None),
  'Soviets reach the Vistula opposite Warsaw', 'The southern extension of Bagration liberated Lublin and the Majdanek camp and reached the outskirts of Warsaw.', src=[KR])
B('Second Jassy–Kishinev offensive', '1944-08-20', '1944-08-29', (47.16, 27.59), 'E', EF, 'A', 'operation', 'SUN', 'DEU ROU',
  'Rodion Malinovsky;Fyodor Tolbukhin', 'Johannes Frießner;Petre Dumitrescu', (1314200, 900000),
  (L(t=67130, k=13197), L(c=208600, t=[150000, 280000])), 'German Sixth Army destroyed again; Romania changes sides',
  'A lightning encirclement that, combined with King Michael\'s coup in Bucharest, knocked Romania out of the Axis and opened the Balkans.',
  turn=True, n='Iași–Chișinău offensive', figs=[('Krivosheev (1997)', 67130, None), ('Soviet claims', None, 208600, 'prisoners')], src=[KR])
B('Slovak National Uprising', '1944-08-29', '1944-10-28', (48.73, 19.15), 'E', EF, 'X', 'uprising', 'SVK SUN', 'DEU',
  'Ján Golian;Rudolf Viest', 'Gottlob Berger;Hermann Höfle', (60000, 40000), None, 'Uprising crushed',
  'Slovak army units and partisans rose against the Tiso regime and German occupation. German forces suppressed it within two months.',
  note='SVK in allies column denotes the insurgent Slovak army.')
B('Battle of the Dukla Pass', '1944-09-08', '1944-10-28', (49.43, 21.69), 'E', EF, 'A', 'battle', 'SUN CSK', 'DEU',
  'Ivan Konev;Ludvík Svoboda', 'Gotthard Heinrici', None, (L(t=[85000, 131000]), L(t=[52000, 70000])),
  'Pass taken too late to help the Slovak uprising', 'Costly mountain fighting to reach Slovakia; Czechoslovak troops of the 1st Corps crossed onto home soil.')
B('Baltic offensive (1944)', '1944-09-14', '1944-11-24', (57.0, 24.0), 'E', EF, 'A', 'operation', 'SUN', 'DEU',
  'Leonid Govorov;Ivan Bagramyan;Andrey Yeryomenko;Ivan Maslennikov', 'Ferdinand Schörner', (1546400, 730000),
  (L(t=280090, k=61468), None), 'Most of the Baltic states retaken; Army Group North cut off in Courland',
  'Riga fell in October; Army Group North remained trapped in Courland until the end of the war.', src=[KR], n='Baltic offensive')
B('Belgrade offensive', '1944-09-14', '1944-11-24', (44.82, 20.46), 'E', EF, 'A', 'operation', 'SUN YUG BGR', 'DEU',
  'Fyodor Tolbukhin;Josip Broz Tito', 'Maximilian von Weichs', None, None,
  'Belgrade liberated on 20 October', 'Soviet and Yugoslav Partisan forces drove the Germans out of Serbia.')
B('Battle of Debrecen', '1944-10-06', '1944-10-29', (47.53, 21.63), 'E', EF, 'X', 'battle', 'SUN ROU', 'DEU HUN',
  'Rodion Malinovsky', 'Johannes Frießner', None, None,
  'German tactical success; Soviet tank forces checked', 'A large tank battle on the Hungarian plain where German counter-attacks mauled Soviet mobile groups, delaying the advance on Budapest.')
B('Siege of Budapest', '1944-12-29', '1945-02-13', (47.5, 19.04), 'E', EF, 'A', 'siege', 'SUN ROU', 'DEU HUN',
  'Rodion Malinovsky;Fyodor Tolbukhin', 'Karl Pfeffer-Wildenbruch', (500000, 180000),
  (L(t=320082, k=80026), L(t=[137000, 137000], c=[138000, 138000])), 'Budapest captured after 50 days',
  'One of the longest and bloodiest city sieges of the war. About 38,000 civilians died, and the German breakout of 11 February was almost entirely destroyed.',
  civ=38000, src=[KR, 'Ungváry, The Siege of Budapest (2005)'])
B('Vistula–Oder offensive', '1945-01-12', '1945-02-02', (52.0, 18.0), 'E', 'Eastern Front (World War II)', 'A', 'operation', 'SUN POL', 'DEU',
  'Georgy Zhukov;Ivan Konev', 'Josef Harpe;Ferdinand Schörner;Heinrich Himmler', (2203000, 450000),
  (L(t=194191, k=43476), L(c=147400)), 'Soviets advance from the Vistula to the Oder, 70 km from Berlin',
  'The fastest large-scale advance of the war: some 500 km in three weeks. It liberated most of Poland and Auschwitz, and brought the Red Army within striking range of Berlin.',
  turn=True, tanksA=[4529, 7042], tanksX=[1136, 4100], figs=[('Krivosheev (1997)', 194191, None), ('Soviet claims', None, 147400, 'prisoners')], src=[KR, GH])
B('East Prussian offensive', '1945-01-13', '1945-04-25', (54.5, 21.0), 'E', EF, 'A', 'operation', 'SUN', 'DEU',
  'Ivan Chernyakhovsky;Aleksandr Vasilevsky;Konstantin Rokossovsky', 'Georg-Hans Reinhardt;Lothar Rendulic', (1670000, 580000),
  (L(t=584778, k=126464), None), 'East Prussia overrun', 'A costly offensive into the heart of Prussia. Millions of German civilians fled or were evacuated by sea, with many thousands killed.', src=[KR])
B('Battle of Königsberg', '1945-04-06', '1945-04-09', (54.71, 20.51), 'E', EF, 'A', 'siege', 'SUN', 'DEU',
  'Aleksandr Vasilevsky', 'Otto Lasch', (137000, 130000), (L(k=3700), L(k=42000, c=92000)),
  'Fortress city captured', 'The East Prussian capital fell after a short, intense assault; Hitler sentenced its commander to death in absentia.')
B('East Pomeranian offensive', '1945-02-24', '1945-04-04', (54.0, 16.0), 'E', EF, 'A', 'operation', 'SUN POL', 'DEU',
  'Georgy Zhukov;Konstantin Rokossovsky', 'Heinrich Himmler;Gotthard Heinrici', (920000, None),
  (L(t=225692, k=52740), None), 'Pomerania cleared; Danzig and Gdynia taken', 'Secured the northern flank for the drive on Berlin.', src=[KR])
B('Operation Spring Awakening', '1945-03-06', '1945-03-15', (46.9, 18.0), 'E', EF, 'A', 'operation', 'SUN BGR YUG', 'DEU HUN',
  'Fyodor Tolbukhin', 'Sepp Dietrich;Otto Wöhler', (465000, 430000), (L(t=32899, k=8492), L(t=[12000, 40000])),
  'Last German offensive of the war fails', 'Hitler sent the Sixth SS Panzer Army to protect Hungary\'s oil fields at Lake Balaton. It bogged down in mud within days.', src=[KR])
B('Vienna offensive', '1945-03-16', '1945-04-15', (48.21, 16.37), 'E', EF, 'A', 'operation', 'SUN BGR', 'DEU HUN',
  'Fyodor Tolbukhin;Rodion Malinovsky', 'Otto Wöhler;Sepp Dietrich', (644700, 410000), (L(t=167940, k=38661), L(c=130000)),
  'Vienna captured on 13 April', 'Soviet fronts drove into Austria and took Vienna after a week of street fighting.', src=[KR])
B('Battle of the Seelow Heights', '1945-04-16', '1945-04-19', (52.53, 14.38), 'E', 'Battle of Berlin', 'A', 'battle', 'SUN POL', 'DEU',
  'Georgy Zhukov;Vasily Chuikov', 'Gotthard Heinrici;Theodor Busse', (1000000, 112143), (L(k=[20000, 33000]), L(k=12000)),
  'Soviets break through the last line before Berlin', 'Zhukov\'s frontal assault on the Oder heights was costly and slower than planned, but broke the final German defences east of Berlin.')
B('Battle of Berlin', '1945-04-16', '1945-05-02', (52.52, 13.4), 'E', 'Battle of Berlin', 'A', 'battle', 'SUN POL', 'DEU',
  'Georgy Zhukov;Ivan Konev;Konstantin Rokossovsky;Vasily Chuikov', 'Adolf Hitler;Gotthard Heinrici;Helmuth Weidling', ([2300000, 2500000], [766750, 1000000]),
  (L(t=361367, k=81116), L(k=[92000, 100000], w=220000, c=480000)), 'Berlin captured; Hitler commits suicide',
  'The final great offensive of the European war. Three Soviet fronts encircled and stormed the capital; Hitler killed himself on 30 April and the garrison surrendered on 2 May.',
  turn=True, civ=22000, tanksA=6250, tanksX=1519,
  figs=[('Krivosheev (1997)', 361367, None), ('Wikipedia infobox', 361367, [792000, 800000]), ('Beevor, Berlin (2002)', None, None, 'c. 100,000 German soldiers and 22,000 civilians killed in the city battle')],
  src=[KR, 'Beevor, Berlin: The Downfall 1945 (2002)'])
B('Battle of Halbe', '1945-04-24', '1945-05-01', (52.11, 13.7), 'E', 'Battle of Berlin', 'A', 'battle', 'SUN', 'DEU',
  'Ivan Konev;Georgy Zhukov', 'Theodor Busse', (280000, 80000), (L(k=20000), L(k=30000, c=120000)),
  'German Ninth Army destroyed in the Spree forest', 'The Ninth Army\'s attempt to break west to the Elbe ended in a massacre in the woods south-east of Berlin.')
B('Prague offensive', '1945-05-06', '1945-05-11', (50.08, 14.42), 'E', EF, 'A', 'operation', 'SUN POL ROU CSK', 'DEU',
  'Ivan Konev;Rodion Malinovsky;Andrey Yeryomenko', 'Ferdinand Schörner', (2028100, 900000), (L(t=49348, k=11997), L(c=860000)),
  'Army Group Centre surrenders; Prague liberated', 'The last major Soviet operation in Europe, mopping up the final large German army in Bohemia.', src=[KR])
B('Prague uprising', '1945-05-05', '1945-05-08', (50.08, 14.42), 'E', EF, 'A', 'uprising', 'CSK', 'DEU',
  'Karel Kutlvašr;František Bürger', 'Rudolf Toussaint', (30000, 40000), (L(k=1694), L(k=1000)),
  'Germans negotiate withdrawal; Soviets enter 9 May', 'Czech resistance, briefly aided by the anti-Soviet Russian Liberation Army, rose against the occupiers in the last days of the war.')
B('Warsaw Ghetto Uprising', '1943-04-19', '1943-05-16', (52.25, 20.99), 'E', 'The Holocaust', 'X', 'uprising', 'POL', 'DEU',
  'Mordechai Anielewicz;Paweł Frenkel', 'Jürgen Stroop;Ferdinand von Sammern-Frankenegg', ([600, 1000], 2054),
  (L(k=[7000, 13000], c=56065), L(k=[17, 300], w=93)), 'Uprising crushed; ghetto razed',
  'The largest Jewish revolt of the Holocaust. Poorly armed fighters held off SS troops for nearly a month; survivors were sent to Treblinka and other camps.',
  figs=[('Stroop Report', None, 110, 'German killed+wounded'), ('Jewish sources', None, 300, 'German killed and wounded')], src=['Stroop Report (1943)', 'USHMM'])
B('Warsaw Uprising', '1944-08-01', '1944-10-02', (52.23, 21.01), 'E', EF, 'X', 'uprising', 'POL', 'DEU',
  'Tadeusz Bór-Komorowski;Antoni Chruściel', 'Erich von dem Bach-Zelewski;Heinrich Himmler', ([20000, 49000], [13000, 25000]),
  (L(k=15200, w=5000, c=15000), L(k=[2000, 17000], w=9000)), 'Home Army capitulates; Warsaw systematically destroyed',
  'The Polish Home Army rose to liberate the capital as the Red Army approached, but Soviet forces halted across the Vistula. After 63 days the city was razed and 150,000–200,000 civilians had been killed, many in massacres such as Wola.',
  civ=[150000, 200000], figs=[('Polish sources', None, [2000, 17000], 'German killed'), ('German records', None, 9000, 'wounded')],
  src=['Davies, Rising \'44 (2003)', 'Warsaw Rising Museum'])
