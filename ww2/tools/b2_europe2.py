"""battles2: Eastern Front, Finland and Soviet operations 1939-1945."""
from bcommon import B, L
BAR = 'Operation Barbarossa'
CW = 'Continuation War'
WW = 'Winter War'
CB = 'Case Blue'
GPW = 'Eastern Front (World War II)'
B('Battle of Kollaa', '1939-12-07', '1940-03-13', (61.87, 32.1), 'E', WW, 'A', 'battle', 'FIN', 'SUN',
  'Woldemar Hägglund', 'Ivan Khabarov', None, None,
  'Finnish line holds until the armistice',
  'Finnish defenders held the Kollaa river line north of Lake Ladoga throughout the Winter War. Sniper Simo Häyhä made his reputation here.')
B('Battle of Raate Road', '1940-01-01', '1940-01-07', (64.85, 29.0), 'E', WW, 'A', 'battle', 'FIN', 'SUN',
  'Hjalmar Siilasvuo', 'Alexei Vinogradov', (6000, [13962, 25000]), (L(k=402, w=618), L(k=[4674, 17500], c=[1300, 2100])),
  'Soviet 44th Division cut to pieces in forest',
  'Finnish ski troops split a road-bound Soviet division into isolated pockets ("motti") and destroyed them. Captured equipment armed the Finnish army for months.')
B('Battle of Tolvajärvi', '1939-12-12', '1939-12-23', (62.27, 31.48), 'E', WW, 'A', 'battle', 'FIN', 'SUN',
  'Paavo Talvela', 'Ivan Beljajev', (4000, 20000), (L(k=630), L(k=[4000, 5000])),
  'First major Finnish victory of the Winter War',
  'Finnish forces routed the Soviet 139th Division north of Lake Ladoga. The victory raised Finnish morale at a critical moment.')
B('Battle of Taipale', '1939-12-06', '1940-03-13', (60.57, 30.42), 'E', WW, 'A', 'battle', 'FIN', 'SUN',
  'Paavo Talvela', 'Vladimir Grendal', None, None,
  'Finnish positions hold on the eastern Mannerheim Line',
  'The eastern anchor of the Mannerheim Line withstood repeated Soviet assaults over the River Taipale. Fighting was among the heaviest of the war.')
B('Battle of Summa', '1939-12-17', '1940-02-13', (60.6, 28.86), 'E', WW, 'X', 'battle', 'FIN', 'SUN',
  'Hugo Österman', 'Semyon Timoshenko', None, None,
  'Soviet breakthrough in February ends Finnish defence of main line',
  'Two Soviet offensives against the Summa sector of the Mannerheim Line. The second, with massive artillery, broke through and forced Finland to seek peace.')
B('Battle of Salla (1939)', '1939-11-30', '1939-12-23', (66.83, 28.67), 'E', WW, 'A', 'battle', 'FIN', 'SUN',
  'Kurt Wallenius', 'Mikhail Dukhanov', None, None,
  'Soviet advance toward Kemijärvi halted',
  'Finnish forces stopped a Soviet drive aimed at cutting Finland in half at its waist. Swedish volunteers later took over this sector.')
B('Battle of Dubno (1941)', '1941-06-23', '1941-06-30', (50.42, 25.75), 'E', BAR, 'X', 'battle', 'SUN', 'DEU',
  'Mikhail Kirponos;Dmitry Ryabyshev', 'Ewald von Kleist', None, None,
  'Soviet mechanised corps counter-attack fails with heavy tank losses',
  'Part of the huge tank battle in western Ukraine, often counted as the largest of 1941. Thousands of Soviet tanks were lost, but Army Group South was delayed by about a week.')
B('Battle of Lepel', '1941-07-06', '1941-07-10', (54.88, 28.7), 'E', BAR, 'X', 'battle', 'SUN', 'DEU',
  'Pavel Kurochkin;Ivan Alexeyenko', 'Hermann Hoth', None, None,
  'Soviet 5th and 7th Mechanized Corps destroyed counter-attacking near Senno',
  'A massive Soviet armoured counter-stroke near Vitebsk lost over 800 tanks. It failed to stop Army Group Centre\'s advance on Smolensk.')
B('Siege of Mogilev', '1941-07-03', '1941-07-26', (53.9, 30.33), 'E', BAR, 'X', 'siege', 'SUN', 'DEU',
  'Fyodor Bakunin', 'Heinz Guderian', None, None,
  'Encircled Soviet 61st Rifle Corps holds Mogilev for three weeks',
  'Mogilev\'s defenders tied down German infantry in the rear of Guderian\'s panzer group. The city became a symbol of early Soviet resistance.')
B('Battle of Yelnya', '1941-08-30', '1941-09-08', (54.58, 33.18), 'E', BAR, 'A', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Konstantin Rakutin', 'Fedor von Bock', None, (L(t=[31000, 31853]), L(t=[23000, 45000])),
  'Red Army retakes the Yelnya salient',
  'The first planned Soviet offensive to recapture territory from the Wehrmacht. Several divisions earned the new title "Guards".')
B('Battle of Tallinn (1941)', '1941-08-05', '1941-08-28', (59.44, 24.75), 'E', BAR, 'X', 'battle', 'SUN', 'DEU',
  'Vladimir Tributs', 'Georg von Küchler', None, None,
  'Soviet Baltic Fleet base captured; evacuation heavily mined',
  'German forces took the Estonian capital, forcing the Baltic Fleet to evacuate through minefields. The Tallinn evacuation lost dozens of ships and over 10,000 people.')
B('Soviet evacuation of Tallinn', '1941-08-27', '1941-08-31', (59.8, 24.0), 'E', BAR, 'X', 'naval', 'SUN', 'DEU FIN',
  'Vladimir Tributs', 'Hermann Göring', None, (L(k=[12400, 14968]), None),
  'Baltic Fleet reaches Kronstadt after losing scores of ships',
  'The convoy ran through dense German and Finnish minefields and air attack. It was one of the bloodiest naval disasters of the war, sometimes called the "Soviet Dunkirk".')
B('Battle of Moonsund (1941)', '1941-09-08', '1941-10-21', (58.4, 22.5), 'E', BAR, 'X', 'amphibious', 'SUN', 'DEU',
  'Aleksandr Yeliseyev', 'Siegfried Hänicke', (23663, 50000), None,
  'Estonian islands captured by German landings',
  'Operation Beowulf took the West Estonian archipelago. From there Soviet bombers had raided Berlin in August 1941.',
  n='Operation Beowulf (Moonsund 1941)')
B('Battle of Hanko (1941)', '1941-06-22', '1941-12-02', (59.83, 22.97), 'E', CW, 'X', 'siege', 'SUN', 'FIN',
  'Sergei Kabanov', 'Aaro Pajari', (25300, None), None,
  'Soviet base on Hanko peninsula evacuated after siege',
  'The Soviet lease on Hanko, extracted after the Winter War, was besieged by Finland. The garrison was evacuated by sea with heavy losses.')
B('Battle of Vyazma (1941)', '1941-10-02', '1941-10-13', (55.21, 34.3), 'E', 'Battle of Moscow', 'X', 'battle', 'SUN', 'DEU',
  'Ivan Konev;Semyon Budyonny', 'Fedor von Bock', None, (L(c=[600000, 688000]), None),
  'Huge Soviet encirclements at Vyazma and Bryansk',
  'Operation Typhoon\'s opening trapped four Soviet armies west of Vyazma. With Bryansk, around 600,000 Soviet soldiers were captured, but the pockets delayed the German drive on Moscow.',
  n='Battle of Vyazma–Bryansk')
B('Battle of Tula', '1941-10-24', '1941-12-05', (54.2, 37.62), 'E', 'Battle of Moscow', 'A', 'siege', 'SUN', 'DEU',
  'Ivan Boldin', 'Heinz Guderian', None, None,
  'Tula holds, blocking Guderian\'s southern approach to Moscow',
  'Workers\' regiments and the 50th Army defended the arms-making city. Guderian\'s failure to take Tula was critical to Moscow\'s survival.')
B('Tikhvin offensive', '1941-11-10', '1941-12-30', (59.64, 33.5), 'E', 'Siege of Leningrad', 'A', 'operation', 'SUN', 'DEU',
  'Kirill Meretskov', 'Wilhelm von Leeb', None, None,
  'Red Army retakes Tikhvin, reopening the route to Lake Ladoga',
  'Recapturing Tikhvin restored the rail link to the "Road of Life" across Lake Ladoga. It also ended German hopes of linking up with the Finns east of the lake.',
  n='Tikhvin offensive (1941)')
B('Kholm Pocket', '1942-01-21', '1942-05-05', (57.15, 31.18), 'E', GPW, 'X', 'siege', 'SUN', 'DEU',
  'Maksim Purkayev', 'Theodor Scherer', (None, 5500), None,
  'German garrison supplied by air holds out until relieved',
  'About 5,500 German troops held the town of Kholm for 105 days. Its success, like Demyansk, fed Hitler\'s belief that Stalingrad could be supplied from the air.')
B('Battle of Voronezh (1942)', '1942-06-28', '1942-07-24', (51.67, 39.2), 'E', CB, 'I', 'battle', 'SUN', 'DEU HUN',
  'Filipp Golikov;Nikolai Vatutin', 'Fedor von Bock;Maximilian von Weichs', None, None,
  'Germans take western Voronezh but are held on the Don',
  'The opening phase of Case Blue. Bock\'s delay at Voronezh slowed the drive to Stalingrad and led Hitler to dismiss him.')
B('Battle of Rostov (1942)', '1942-07-23', '1942-07-24', (47.23, 39.7), 'E', CB, 'X', 'battle', 'SUN', 'DEU',
  'Rodion Malinovsky', 'Ewald von Kleist', None, None,
  'Germans recapture Rostov-on-Don',
  'Rostov\'s quick fall opened the Caucasus. Stalin responded with Order No. 227, "Not one step back!"')
B('Battle of Kalach', '1942-07-25', '1942-08-11', (48.68, 43.52), 'E', 'Battle of Stalingrad', 'X', 'battle', 'SUN', 'DEU',
  'Vasily Gordov', 'Friedrich Paulus', None, None,
  'German Sixth Army destroys Soviet forces in the Don bend',
  'Sixth Army\'s encirclement of Soviet forces west of the Don opened the way to Stalingrad. Soviet resistance nonetheless cost the Germans time.')
B('Battle of Sinyavino', '1942-08-19', '1942-10-10', (59.83, 31.08), 'E', 'Siege of Leningrad', 'X', 'operation', 'SUN', 'DEU ESP',
  'Kirill Meretskov;Leonid Govorov', 'Erich von Manstein;Georg von Küchler', None, (L(t=[113674, 114000]), L(t=26000)),
  'Soviet attempt to break the Leningrad blockade fails',
  'The Sinyavino offensive failed to link up with Leningrad but forced Manstein\'s Eleventh Army to fight its way out. It wrecked German plans to storm Leningrad that autumn.',
  n='Sinyavino offensive (1942)')
B('Battle of Krasny Bor', '1943-02-10', '1943-02-13', (59.68, 30.67), 'E', 'Siege of Leningrad', 'X', 'battle', 'SUN', 'ESP DEU',
  'Vladimir Sviridov', 'Emilio Esteban Infantes', (44000, 5900), (L(t=[11000, 14000]), L(t=[3645, 4500])),
  'Spanish Blue Division holds against Soviet offensive',
  'The bloodiest day for the Spanish volunteer division on the Eastern Front. The front barely moved, as part of the failed Operation Polyarnaya Zvezda.')
B('Operation Gallop', '1943-01-29', '1943-02-18', (48.5, 38.0), 'E', GPW, 'X', 'operation', 'SUN', 'DEU',
  'Nikolai Vatutin', 'Erich von Manstein', None, None,
  'Soviet drive toward the Sea of Azov overextended and reversed',
  'Following Stalingrad the Red Army advanced deep into the Donbas. Manstein\'s counterstroke destroyed the Popov mobile group.')
B('Operation Star', '1943-02-02', '1943-03-03', (50.0, 36.25), 'E', GPW, 'X', 'operation', 'SUN', 'DEU',
  'Filipp Golikov', 'Erich von Manstein', None, None,
  'Kharkov liberated, then lost to Manstein\'s counter-offensive',
  'Voronezh Front retook Kursk and Kharkov in February 1943. The overextended advance was hit by the Third Battle of Kharkov.')
B('Tatsinskaya Raid', '1942-12-16', '1942-12-28', (48.2, 41.27), 'E', 'Operation Little Saturn', 'A', 'battle', 'SUN', 'DEU',
  'Vasily Badanov', 'Erich von Manstein', None, None,
  'Soviet tank corps overruns key Luftwaffe airfield for Stalingrad airlift',
  'Badanov\'s 24th Tank Corps raided 240 km behind German lines and destroyed dozens of transport aircraft. It crippled the airlift to Sixth Army.')
B('Battle of Novorossiysk (1943)', '1943-02-04', '1943-09-16', (44.72, 37.77), 'E', 'Battle of the Caucasus', 'A', 'amphibious', 'SUN', 'DEU ROU',
  'Ivan Petrov;Tsezar Kunikov', 'Erwin Jaenecke', None, None,
  'Malaya Zemlya bridgehead held; city liberated in September',
  'Soviet marines held a tiny bridgehead south of Novorossiysk for 225 days. Brezhnev later inflated the episode in Soviet memory.',
  n='Novorossiysk and Malaya Zemlya')
B('Battle of the Kuban bridgehead', '1943-02-01', '1943-10-09', (45.2, 37.8), 'E', 'Battle of the Caucasus', 'A', 'operation', 'SUN', 'DEU ROU',
  'Ivan Petrov', 'Ewald von Kleist;Richard Ruoff', None, None,
  'Germans evacuate the Kuban across the Kerch Strait',
  'Hitler kept Seventeenth Army in the Kuban as a springboard for renewed attack on the Caucasus. The bridgehead also saw the great Kuban air battles of 1943.',
  n='Kuban bridgehead')
B('Donbas strategic offensive (August 1943)', '1943-08-13', '1943-09-22', (48.0, 38.0), 'E', 'Battle of the Dnieper', 'A', 'operation', 'SUN', 'DEU',
  'Rodion Malinovsky;Fyodor Tolbukhin', 'Erich von Manstein', None, (L(t=273522), None),
  'Donbas industrial region liberated',
  'Southern and Southwestern Fronts drove Army Group South out of the Donets Basin. The Germans fell back to the Dnieper and the "Panther-Wotan line".')
B('Battle of Nevel (1943)', '1943-10-06', '1943-10-10', (56.02, 29.92), 'E', GPW, 'A', 'battle', 'SUN', 'DEU',
  'Andrey Yeryomenko', 'Georg von Küchler', None, None,
  'Soviet surprise attack seizes Nevel between two army groups',
  'A swift Soviet thrust captured Nevel at the junction of Army Groups North and Centre. It created a deep wedge that threatened both.')
B('Melitopol offensive', '1943-09-26', '1943-11-05', (46.84, 35.37), 'E', 'Battle of the Dnieper', 'A', 'operation', 'SUN', 'DEU ROU',
  'Fyodor Tolbukhin', 'Karl-Adolf Hollidt', None, (L(t=198749), None),
  'Wotan line broken; Crimea cut off',
  'After weeks of fighting Southern Front broke the German line at Melitopol. The advance isolated the German Seventeenth Army in the Crimea.')
B('Battle of Tannenberg Line', '1944-07-25', '1944-08-10', (59.37, 27.53), 'E', 'Battle of Narva (1944)', 'X', 'battle', 'SUN', 'DEU',
  'Leonid Govorov;Ivan Fedyuninsky', 'Felix Steiner', (136830, 22250), (L(t=[35000, 170000]), L(t=[10000, 14000])),
  'German defenders including Estonian conscripts hold the Blue Hills',
  'Steiner\'s III SS Panzer Corps, with many Estonians, held the Sinimäed hills against a much larger Soviet force. The line was abandoned in September as the Baltic collapsed elsewhere.')
B('Battle of Porkuni', '1944-09-21', '1944-09-21', (59.18, 26.2), 'E', 'Baltic Offensive (1944)', 'A', 'battle', 'SUN', 'DEU',
  'Lembit Pärn', 'Johannes Soodla', None, None,
  'Estonian Rifle Corps destroys an Estonian Waffen-SS battle group',
  'Estonians fighting in Soviet and German uniforms met in one of the war\'s tragic battles. It came as Germany evacuated mainland Estonia.')
B('Vyborg–Petrozavodsk offensive', '1944-06-10', '1944-08-09', (60.71, 28.75), 'E', CW, 'I', 'operation', 'SUN', 'FIN DEU',
  'Leonid Govorov;Kirill Meretskov', 'Carl Gustaf Emil Mannerheim', (450000, 268000), (L(t=[63000, 96000]), L(t=[44000, 63000])),
  'Soviets take Vyborg but are stopped; Finland seeks armistice',
  'The largest offensive against Finland broke through the Karelian Isthmus defences and took Vyborg. Finnish resistance at Tali-Ihantala and Ilomantsi then forced Moscow to accept a negotiated armistice.')
B('Battle of Ilomantsi', '1944-07-26', '1944-08-13', (62.67, 30.93), 'E', CW, 'A', 'battle', 'FIN', 'SUN',
  'Erkki Raappana', 'Filipp Gorolenko', None, (L(t=[1200, 1500]), L(t=[3000, 7000])),
  'Two Soviet divisions encircled and badly mauled',
  'One of the last battles of the Continuation War. The Finnish victory reinforced Finland\'s position in armistice talks.')
B('Battle of Vyborg Bay (1944)', '1944-06-20', '1944-07-11', (60.55, 28.6), 'E', CW, 'X', 'amphibious', 'SUN', 'FIN DEU',
  'Leonid Govorov', 'Karl Lennart Oesch', None, None,
  'Soviet landings take islands in Vyborg Bay',
  'Soviet forces captured the islands of Vyborg Bay to outflank the Finnish VKT line. Finnish counter-attacks held the mainland shore.')
B('Lapland War', '1944-09-15', '1945-04-27', (67.5, 25.5), 'E', 'Lapland War', 'A', 'operation', 'FIN', 'DEU',
  'Hjalmar Siilasvuo', 'Lothar Rendulic', (60000, 200000), (L(k=774, w=2904, m=262), L(k=1214, w=2000, c=1300)),
  'German Twentieth Mountain Army forced out of Finland to Norway',
  'Under the armistice Finland had to expel its former German allies. Retreating Germans burned much of Lapland, including Rovaniemi.')
B('Petsamo–Kirkenes offensive', '1944-10-07', '1944-10-29', (69.4, 30.5), 'E', 'Arctic campaign', 'A', 'operation', 'SUN', 'DEU',
  'Kirill Meretskov', 'Lothar Rendulic;Ferdinand Jodl', (133500, 56000), (L(k=6084, w=15149), L(k=[6000, 18000], c=713)),
  'Germans driven from Petsamo and north-east Norway',
  'The Soviet offensive in the Arctic took the Petsamo nickel mines and liberated Kirkenes. It was the first liberation of Norwegian territory.')
B('Operation Silver Fox', '1941-06-29', '1941-11-17', (69.3, 32.0), 'E', 'Arctic campaign', 'A', 'operation', 'SUN', 'DEU FIN',
  'Valerian Frolov', 'Eduard Dietl;Nikolaus von Falkenhorst', None, None,
  'German–Finnish offensive fails to reach Murmansk',
  'German mountain troops advanced toward Murmansk but stalled at the Litsa river. Murmansk remained open as the main port for Arctic convoys.')
B('Battle of Târgu Frumos', '1944-05-02', '1944-05-04', (47.21, 27.0), 'E', GPW, 'X', 'battle', 'SUN', 'DEU ROU',
  'Ivan Konev', 'Hasso von Manteuffel', None, None,
  'German Großdeutschland division repulses Soviet attack in Romania',
  'A defensive success later used by NATO as a case study in mobile defence. Recent research suggests the Soviet attack was smaller than once claimed.')
B('Battle of Turda', '1944-09-05', '1944-10-08', (46.57, 23.78), 'E', GPW, 'A', 'battle', 'ROU SUN', 'HUN DEU',
  'Nicolae Macici', 'Lajos Veress', None, None,
  'Hungarian-German offensive into southern Transylvania repulsed',
  'Romanian and Soviet troops, now fighting together, stopped a Hungarian push. Northern Transylvania was liberated soon after.')
B('Battle of Nyíregyháza', '1944-10-22', '1944-10-27', (47.95, 21.72), 'E', 'Battle of Debrecen', 'X', 'battle', 'SUN ROU', 'DEU HUN',
  'Issa Pliyev', 'Maximilian Fretter-Pico', None, None,
  'Soviet cavalry-mechanised group cut off and mauled',
  'Pliyev\'s group was trapped by German armoured counter-attacks after capturing Nyíregyháza. It was one of the last German tactical victories on the Eastern Front.')
B('Battle of Memel (1944–1945)', '1944-10-05', '1945-01-28', (55.71, 21.13), 'E', 'Baltic Offensive (1944)', 'A', 'siege', 'SUN', 'DEU',
  'Ivan Bagramyan', 'Hans Gollnick', None, None,
  'Memel held for months, then evacuated by sea',
  'Soviet forces reached the Baltic coast at Palanga, isolating Army Group North in Courland. Memel was finally abandoned in January 1945.')
B('Courland Pocket', '1944-10-10', '1945-05-09', (56.95, 22.0), 'E', GPW, 'X', 'siege', 'SUN', 'DEU',
  'Ivan Bagramyan;Andrey Yeryomenko;Leonid Govorov', 'Ferdinand Schörner;Carl Hilpert', None, (None, L(c=[180000, 203000])),
  'Army Group Courland holds out until the end of the war',
  'Six Soviet offensives failed to destroy about 30 German divisions trapped in western Latvia. Hitler refused to evacuate them, and they surrendered in May 1945.')
B('Gumbinnen operation', '1944-10-16', '1944-10-30', (54.6, 22.2), 'E', 'East Prussian Offensive', 'X', 'operation', 'SUN', 'DEU',
  'Ivan Chernyakhovsky', 'Friedrich Hossbach', None, None,
  'First Soviet incursion into East Prussia repulsed',
  'The Gumbinnen–Goldap operation was the Red Army\'s first push into German territory. German forces discovered the Nemmersdorf massacre on retaking ground.')
B('Battle of Kolberg (1945)', '1945-03-04', '1945-03-18', (54.18, 15.58), 'E', 'East Pomeranian Offensive', 'A', 'siege', 'POL SUN', 'DEU',
  'Władysław Korczyc', 'Fritz Fullriede', None, None,
  'Polish First Army takes Kolberg after evacuation of civilians',
  'The besieged Baltic port allowed about 70,000 civilians and soldiers to escape by sea. Polish troops then held the "wedding to the sea" ceremony there.')
B('Siege of Breslau', '1945-02-13', '1945-05-06', (51.11, 17.03), 'E', 'Vistula–Oder offensive', 'I', 'siege', 'SUN', 'DEU',
  'Vladimir Gluzdovsky', 'Hans von Ahlfen;Hermann Niehoff;Karl Hanke', (None, 50000), None,
  '"Festung Breslau" holds until after Hitler\'s death',
  'Breslau was besieged for nearly three months and surrendered only on 6 May 1945. Much of the city was destroyed, partly by the defenders themselves.')
B('Battle of Poznań (1945)', '1945-01-24', '1945-02-23', (52.41, 16.93), 'E', 'Vistula–Oder offensive', 'A', 'siege', 'SUN POL', 'DEU',
  'Vasily Chuikov', 'Ernst Gonell', None, (None, L(k=5000, c=23000)),
  'Fortress city stormed by Chuikov\'s 8th Guards Army',
  'The fortified city blocked a key route to Berlin for a month. Its fall freed Soviet forces for the push to the Oder.')
B('Siege of Küstrin', '1945-01-31', '1945-03-30', (52.58, 14.63), 'E', 'Battle of Berlin', 'A', 'siege', 'SUN', 'DEU',
  'Vasily Chuikov', 'Heinz Reinefarth', None, None,
  'Fortress on the Oder taken; Soviet bridgehead secured',
  'Küstrin guarded the main route from the Oder to Berlin. Its capture consolidated the bridgehead used for the final assault.')
B('Battle of Lauban', '1945-03-02', '1945-03-08', (51.12, 15.29), 'E', 'Vistula–Oder offensive', 'X', 'battle', 'SUN', 'DEU',
  'Ivan Konev', 'Walther Nehring', None, None,
  'Last German local victory; Lauban recaptured',
  'German forces encircled and destroyed Soviet units near Lauban in Silesia. Goebbels visited the town as a propaganda showcase.')
B('Battle of Bautzen (1945)', '1945-04-21', '1945-04-26', (51.18, 14.42), 'E', 'Battle of Berlin', 'X', 'battle', 'POL SUN', 'DEU',
  'Karol Świerczewski', 'Ferdinand Schörner', None, (L(t=[18000, 22000]), L(t=[6000, 8000])),
  'German counter-attack mauls Polish Second Army',
  'One of the last successful German counter-offensives of the war. Polish losses were among their heaviest of the war.')
B('Battle of the Oder–Neisse', '1945-04-16', '1945-04-19', (51.5, 14.7), 'E', 'Battle of Berlin', 'A', 'battle', 'SUN POL', 'DEU',
  'Ivan Konev', 'Ferdinand Schörner', None, None,
  'Konev forces the Neisse and turns north toward Berlin',
  'While Zhukov struggled at the Seelow Heights, Konev crossed the Neisse more easily. His tank armies raced north, turning the battle into a race for Berlin.')
B('Battle of Odessa (1944)', '1944-03-26', '1944-04-14', (46.48, 30.73), 'E', 'Dnieper–Carpathian offensive', 'A', 'operation', 'SUN', 'DEU ROU',
  'Rodion Malinovsky', 'Karl-Adolf Hollidt', None, None,
  'Odessa liberated',
  'The Odessa offensive cleared the Black Sea coast between the Bug and Dniester. Romania\'s own border now came under threat.',
  n='Odessa offensive')
B('Kamenets-Podolsky pocket', '1944-03-25', '1944-04-15', (48.68, 26.58), 'E', 'Dnieper–Carpathian offensive', 'I', 'battle', 'SUN', 'DEU',
  'Georgy Zhukov;Ivan Konev', 'Hans-Valentin Hube;Erich von Manstein', None, None,
  'German First Panzer Army escapes encirclement',
  'Hube\'s "wandering pocket" broke out westward to link up with II SS Panzer Corps. Hitler dismissed Manstein shortly afterward.')
B('Battle of Tarnopol (1944)', '1944-03-09', '1944-04-15', (49.55, 25.6), 'E', 'Dnieper–Carpathian offensive', 'A', 'siege', 'SUN', 'DEU',
  'Georgy Zhukov', 'Egon von Neindorff', (None, 4600), (None, L(c=[55, 2400])),
  'Fortress Tarnopol destroyed; only 55 defenders escape',
  'Declared a "fortified place" by Hitler, the city was held to the end. Of about 4,600 defenders only a handful reached German lines.')
B('Battle of Brody (1944)', '1944-07-13', '1944-07-22', (50.08, 25.15), 'E', 'Lvov–Sandomierz offensive', 'A', 'battle', 'SUN', 'DEU',
  'Ivan Konev', 'Arthur Hauffe', None, None,
  'XIII Corps encircled and destroyed, including the Galicia SS division',
  'About 30,000 Germans were trapped near Brody. The Ukrainian 14th SS Division "Galizien" was almost destroyed.')
B('Battle of Studzianki', '1944-08-09', '1944-08-16', (51.65, 21.53), 'E', 'Lvov–Sandomierz offensive', 'A', 'battle', 'POL SUN', 'DEU',
  'Aleksander Kaszuba', 'Hermann Balck', None, None,
  'Polish 1st Armoured Brigade holds Magnuszew bridgehead',
  'The first major battle of Polish armour of the Soviet-aligned army. It helped secure the Vistula bridgehead used in the 1945 offensive.')
B('Battle of Radzymin (1944)', '1944-07-31', '1944-08-10', (52.42, 21.18), 'E', 'Operation Bagration', 'X', 'battle', 'SUN', 'DEU',
  'Konstantin Rokossovsky;Aleksei Radzievsky', 'Walter Model', None, None,
  'German panzer counter-attack halts Soviet 2nd Tank Army before Warsaw',
  'Five panzer divisions struck the Soviet spearhead east of Warsaw as the Warsaw Uprising began. Its role in Soviet failure to aid the uprising is debated.')
B('Vitebsk–Orsha offensive', '1944-06-22', '1944-06-28', (55.19, 30.2), 'E', 'Operation Bagration', 'A', 'operation', 'SUN', 'DEU',
  'Ivan Bagramyan;Ivan Chernyakhovsky', 'Georg-Hans Reinhardt', None, None,
  'LIII Corps trapped at Vitebsk; Third Panzer Army shattered',
  'The northern opening of Bagration. Hitler\'s order to hold Vitebsk as a fortress doomed its garrison.')
B('Bobruysk offensive', '1944-06-24', '1944-06-29', (53.14, 29.22), 'E', 'Operation Bagration', 'A', 'operation', 'SUN', 'DEU',
  'Konstantin Rokossovsky', 'Hans Jordan', None, None,
  'German Ninth Army encircled at Bobruysk',
  'Rokossovsky\'s double thrust through the Pripyat marshes trapped tens of thousands. It opened the southern route to Minsk.')
B('Minsk offensive', '1944-06-29', '1944-07-04', (53.9, 27.56), 'E', 'Operation Bagration', 'A', 'operation', 'SUN', 'DEU',
  'Ivan Chernyakhovsky;Georgiy Zakharov', 'Walter Model', None, (None, L(c=[100000, 105000])),
  'Minsk liberated; Fourth Army trapped to the east',
  'Soviet pincers closed on the Belarusian capital, trapping around 100,000 Germans. On 17 July 57,000 prisoners were paraded through Moscow.')
B('Kaunas offensive', '1944-07-28', '1944-08-28', (54.9, 23.9), 'E', 'Operation Bagration', 'A', 'operation', 'SUN', 'DEU', 'Ivan Chernyakhovsky', 'Georg-Hans Reinhardt', None, None,
  'Kaunas liberated; Soviet forces reach East Prussian border',
  'The final phase of Bagration on the northern flank. It brought the Red Army to the frontier of Germany proper.')
B('Šiauliai offensive', '1944-07-05', '1944-07-31', (55.93, 23.31), 'E', 'Operation Bagration', 'A', 'operation', 'SUN', 'DEU',
  'Ivan Bagramyan', 'Georg-Hans Reinhardt', None, None,
  'Red Army reaches the Gulf of Riga, briefly cutting off Army Group North',
  'A Soviet tank corps reached the coast near Tukums. Operation Doppelkopf reopened a narrow corridor in August.')
B('Operation Doppelkopf', '1944-08-16', '1944-08-27', (56.97, 23.15), 'E', 'Baltic Offensive (1944)', 'X', 'operation', 'SUN', 'DEU',
  'Ivan Bagramyan', 'Georg-Hans Reinhardt', None, None,
  'German counter-attack reopens land link to Army Group North',
  'Panzer forces restored a corridor to Army Group North along the coast. It delayed but did not prevent its later isolation in Courland.')
B('Riga offensive (1944)', '1944-09-14', '1944-10-22', (56.95, 24.1), 'E', 'Baltic Offensive (1944)', 'A', 'operation', 'SUN', 'DEU',
  'Leonid Govorov;Ivan Maslennikov;Andrey Yeryomenko', 'Ferdinand Schörner', None, None,
  'Riga liberated',
  'Three Soviet fronts converged on the Latvian capital. Army Group North withdrew into Courland.')
B('Tallinn offensive', '1944-09-17', '1944-09-26', (59.44, 24.75), 'E', 'Baltic Offensive (1944)', 'A', 'operation', 'SUN', 'DEU',
  'Leonid Govorov', 'Ferdinand Schörner', None, None,
  'Mainland Estonia cleared as German forces evacuate',
  'The Germans abandoned Estonia in late September 1944. Thousands of Estonians fled by sea to Sweden and Germany.')
B('Moonsund landing operation', '1944-09-27', '1944-11-24', (58.4, 22.5), 'E', 'Baltic Offensive (1944)', 'A', 'amphibious', 'SUN', 'DEU',
  'Leonid Govorov', 'Ferdinand Schörner', None, None,
  'West Estonian islands retaken; Sworbe peninsula last to fall',
  'Soviet landings retook the Estonian islands three years after losing them. The fighting at Sõrve was particularly fierce.')
B('First Jassy–Kishinev offensive', '1944-04-08', '1944-06-06', (47.16, 27.58), 'E', 'Dnieper–Carpathian offensive', 'X', 'operation', 'SUN', 'DEU ROU',
  'Ivan Konev;Rodion Malinovsky', 'Ferdinand Schörner;Otto Wöhler;Petre Dumitrescu', None, None,
  'Soviet spring offensive into Romania halted',
  'German and Romanian forces stopped the first Soviet attempt to break into Romania. The front stayed stable until August 1944.')
B('Battle of Carei', '1944-10-19', '1944-10-25', (47.69, 22.47), 'E', 'Battle of Debrecen', 'A', 'battle', 'ROU SUN', 'HUN DEU',
  'Gheorghe Avramescu', 'Lajos Veress', None, None,
  'Last town of Romania retaken from Hungarian forces',
  'Romanian troops took Carei on 25 October, completing the recovery of Northern Transylvania. The date is now Romania\'s Armed Forces Day.')
B('Operation Konrad', '1945-01-01', '1945-01-26', (47.5, 18.5), 'E', 'Siege of Budapest', 'X', 'operation', 'SUN', 'DEU HUN',
  'Fyodor Tolbukhin', 'Herbert Otto Gille;Hermann Balck', None, None,
  'Three German relief attempts fail to reach Budapest',
  'IV SS Panzer Corps attacked three times to relieve the encircled Budapest garrison. The final attempt came within 25 km before being called off.')
B('Operation South Wind', '1945-02-17', '1945-02-24', (47.85, 18.3), 'E', 'Vienna offensive', 'X', 'operation', 'SUN', 'DEU HUN',
  'Mikhail Shumilov', 'Otto Wöhler', None, None,
  'Soviet Hron bridgehead eliminated',
  'The I SS Panzer Corps destroyed a Soviet bridgehead over the Hron river in Slovakia. It was one of the last successful German offensives.')
B('Bratislava–Brno offensive', '1945-03-25', '1945-05-05', (48.5, 17.5), 'E', 'Vienna offensive', 'A', 'operation', 'SUN ROU', 'DEU HUN',
  'Rodion Malinovsky', 'Otto Wöhler', None, None,
  'Bratislava and Brno liberated',
  'Second Ukrainian Front advanced through western Slovakia and Moravia. Romanian forces fought alongside.')
B('Moravská Ostrava offensive', '1945-03-10', '1945-05-05', (49.83, 18.28), 'E', 'Prague offensive', 'A', 'operation', 'SUN CSK', 'DEU',
  'Andrey Yeryomenko', 'Gotthard Heinrici;Ferdinand Schörner', None, None,
  'Ostrava industrial region taken after hard fighting',
  'A slow and costly Soviet advance into the Silesian–Moravian industrial area. The Czechoslovak Army Corps took part.')
B('Upper Silesian offensive', '1945-03-15', '1945-03-31', (50.35, 17.7), 'E', 'Vistula–Oder offensive', 'A', 'operation', 'SUN', 'DEU',
  'Ivan Konev', 'Ferdinand Schörner', None, None,
  'German forces trapped at Oppeln; Upper Silesia cleared',
  'Konev encircled several German divisions south-west of Oppeln. It secured his flank before the Berlin operation.')
B('Lower Silesian offensive', '1945-02-08', '1945-02-24', (51.2, 15.5), 'E', 'Vistula–Oder offensive', 'A', 'operation', 'SUN', 'DEU',
  'Ivan Konev', 'Ferdinand Schörner', None, None,
  'Soviet forces reach the Neisse and encircle Breslau',
  'Konev\'s armies advanced from the Oder to the Neisse. The operation surrounded the fortress of Breslau.')
B('Kerch–Eltigen operation', '1943-10-31', '1943-12-11', (45.25, 36.47), 'E', 'Crimean offensive', 'I', 'amphibious', 'SUN', 'DEU ROU',
  'Ivan Petrov;Sergei Gorshkov', 'Erwin Jaenecke', None, None,
  'Soviet bridgehead established near Kerch; Eltigen landing destroyed',
  'Soviet landings across the Kerch Strait created a lodgement on the Crimea. The southern landing at Eltigen was wiped out after 40 days.')
