from bcommon import B, L
SSJ = 'Second Sino-Japanese War'
KR = 'Krivosheev, Soviet Casualties and Combat Losses (1997)'

# ---------------- China 1937-1945 ----------------
B('Marco Polo Bridge incident', '1937-07-07', '1937-07-09', (39.85, 116.21), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Song Zheyuan;Ji Xingwen', 'Kiyoshi Katsuki;Mutaguchi Renya', None, None,
  'Skirmish escalates; Japan reinforces North China',
  'A night clash between Chinese and Japanese troops at Lugou Bridge near Beiping. Neither side backed down, and it became the opening of full-scale war between China and Japan.',
  n='Marco Polo Bridge Incident')
B('Battle of Beiping–Tianjin', '1937-07-25', '1937-07-31', (39.5, 116.7), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Song Zheyuan', 'Kiyoshi Katsuki', (100000, 180000), None,
  'Japan takes Beiping and Tianjin',
  'Japan seized the two great cities of North China within weeks. The fall opened the North China Plain to Japanese advance.')
B('Battle of Shanghai', '1937-08-13', '1937-11-26', (31.23, 121.47), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Chiang Kai-shek;Zhang Zhizhong;Chen Cheng', 'Iwane Matsui;Heisuke Yanagawa', (700000, 300000),
  (L(t=[187200, 300000]), L(t=[40672, 98335])),
  'Japanese victory after three months of urban and riverine fighting',
  'One of the largest and bloodiest battles of the war, fought partly to draw Western attention. Chiang committed his best German-trained divisions, which were badly mauled, but the stand bought time to move industry inland.',
  figs=[('Chinese official (He Yingqin)', 187200, None), ('Japanese official', None, 40672, 'killed and wounded'), ('Chinese estimate', None, 98335)])
B('Battle of Pingxingguan', '1937-09-24', '1937-09-25', (39.25, 113.88), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Lin Biao', 'Seishirō Itagaki', None, None,
  'Communist Eighth Route Army ambushes a Japanese supply column',
  'A small ambush by the Communist 115th Division, celebrated as China\'s first victory of the war. Its propaganda value far exceeded its military effect.')
B('Battle of Taiyuan', '1937-09-01', '1937-11-09', (37.87, 112.55), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Yan Xishan;Wei Lihuang', 'Seishirō Itagaki;Kōtarō Nakamura', (580000, 140000), (L(t=100000), None),
  'Japan captures Taiyuan and most of Shanxi',
  'A string of battles including Xinkou in which Nationalist and Shanxi armies tried to hold the mountain province. Japanese control of Shanxi\'s cities followed, while Communist guerrillas spread in the countryside.')
B('Battle of Nanking', '1937-12-01', '1937-12-13', (32.06, 118.8), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Tang Shengzhi', 'Iwane Matsui;Prince Asaka Yasuhiko', ([73790, 100000], [70000, 200000]),
  (None, L(k=1558, w=4619)), 'Japan captures the Nationalist capital; Nanjing Massacre follows',
  'The capital fell after a short defence. Japanese troops then killed tens of thousands to hundreds of thousands of prisoners and civilians and committed mass rape in the Nanjing Massacre; estimates range widely.',
  civ=[40000, 300000], figs=[('Japanese records', None, 6177, 'killed and wounded'), ('IMTFE (Tokyo Tribunal)', None, None, 'over 200,000 massacre victims'), ('Nanjing Tribunal (1947)', None, None, '300,000 massacre victims')],
  src=['Askew, The Nanjing Incident (2002)', 'Fogel ed., The Nanjing Massacre in History and Historiography (2000)'])
B('Battle of Tai\'erzhuang', '1938-03-24', '1938-04-07', (34.56, 117.73), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Li Zongren;Bai Chongxi;Sun Lianzhong', 'Rensuke Isogai;Itagaki Seishirō', (100000, 40000),
  (L(t=20000), L(t=[11984, 20000])), 'Chinese victory; Japanese 10th Division forced to withdraw',
  'China\'s first major victory of the war, shattering the image of Japanese invincibility. It delayed but did not stop the Japanese drive on Xuzhou.',
  figs=[('Japanese records', None, 11984), ('Chinese claims', None, 20000)])
B('Battle of Xuzhou', '1937-12-01', '1938-05-31', (34.26, 117.19), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Li Zongren;Bai Chongxi', 'Shunroku Hata;Juzo Nishio', (600000, 400000), (L(t=100000), None),
  'Japan captures Xuzhou, linking its northern and central fronts',
  'Japan aimed to encircle large Chinese armies, but most escaped. To slow the follow-up advance, Nationalists breached the Yellow River dykes, causing a flood that killed hundreds of thousands of civilians.')
B('Battle of Wuhan', '1938-06-11', '1938-10-27', (30.59, 114.3), 'C', SSJ, 'X', 'battle', 'CHN SUN', 'JPN',
  'Chiang Kai-shek;Chen Cheng;Xue Yue;Li Zongren', 'Shunroku Hata;Yasuji Okamura;Prince Higashikuni', (1100000, [350000, 400000]),
  (L(t=[225000, 400000]), L(t=[35500, 256000])), 'Japan takes Wuhan; government moves to Chongqing',
  'The largest battle of the early war, involving over a million Chinese troops. Japan took the city but failed to destroy the Chinese army or force surrender, and the war settled into stalemate.',
  figs=[('Japanese records', None, 35500), ('Chinese claims', None, 256000), ('Chinese estimates', [225000, 400000], None)],
  note='Allied column includes Soviet volunteer airmen.')
B('Battle of Nanchang', '1939-03-17', '1939-05-09', (28.68, 115.86), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Xue Yue;Luo Zhuoying', 'Yasuji Okamura', (200000, 120000), (L(t=51328), L(t=24000)),
  'Japan captures Nanchang', 'Japan secured Nanchang and its airfields; a Chinese counteroffensive in April failed to retake it.')
B('Battle of Changsha (1939)', '1939-09-17', '1939-10-06', (28.2, 112.97), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Xue Yue', 'Yasuji Okamura', (240000, 120000), None,
  'Japanese withdraw; Chinese claim victory', 'The first of four Japanese attempts on Changsha, capital of Hunan. Xue Yue\'s defence-in-depth forced the Japanese back.')
B('Battle of Kunlun Pass', '1939-12-18', '1940-01-11', (23.17, 108.65), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Bai Chongxi;Du Yuming', 'Masao Nakamura', (100000, 20000), (L(t=14000), L(t=[5000, 8000])),
  'Chinese recapture Kunlun Pass', 'A mechanised Chinese 5th Corps retook the strategic pass in Guangxi, killing the commander of a Japanese brigade. It was a rare offensive success for China.')
B('Battle of Zaoyang–Yichang', '1940-05-01', '1940-06-24', (30.7, 111.29), 'C', SSJ, 'X', 'battle', 'CHN', 'JPN',
  'Li Zongren;Zhang Zizhong;Chen Cheng', 'Waichirō Sonobe', (350000, 150000), None,
  'Japan captures Yichang; Gen. Zhang Zizhong killed',
  'Japan took Yichang, the gateway to Sichuan, giving its bombers bases closer to Chongqing. Zhang Zizhong became the highest-ranking Allied general killed in action.')
B('Hundred Regiments Offensive', '1940-08-20', '1940-12-05', (37.8, 113.5), 'C', SSJ, 'I', 'operation', 'CHN', 'JPN',
  'Peng Dehuai;Zhu De', 'Hayao Tada', (400000, 270000), (L(t=22000), L(t=[20000, 21000])),
  'Railways and mines damaged; brutal Japanese reprisals followed',
  'The Communists\' largest offensive of the war, against railways and blockhouses in North China. It provoked the Japanese "Three Alls" pacification campaigns that devastated Communist base areas.')
B('Bombing of Chongqing', '1938-02-18', '1943-08-23', (29.56, 106.55), 'C', SSJ, 'I', 'bombing', 'CHN', 'JPN',
  'Chiang Kai-shek', 'Shigeru Fukudome', None, None,
  'Wartime capital survives over five years of terror bombing',
  'Japan bombed China\'s wartime capital hundreds of times to break civilian morale. The city endured, and the campaign became a symbol of Chinese resistance.')
B('Battle of Shanggao', '1941-03-14', '1941-04-09', (28.23, 114.92), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Luo Zhuoying', 'Kenichi Ōga', None, (L(t=[7000, 15000]), L(t=[15000, 24000])),
  'Chinese victory', 'A Japanese thrust in Jiangxi was encircled and beaten back. It was counted among China\'s most decisive battlefield wins of the middle war.')
B('Battle of Changsha (1941)', '1941-09-06', '1941-10-08', (28.2, 112.97), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Xue Yue', 'Korechika Anami', None, None,
  'Japan briefly enters Changsha then withdraws', 'Japanese forces briefly reached Changsha before pulling back. Both sides claimed success.')
B('Battle of Changsha (1942)', '1941-12-24', '1942-01-15', (28.2, 112.97), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Xue Yue', 'Korechika Anami', (300000, 120000), None,
  'Chinese victory; Japanese repulsed', 'Launched just after Pearl Harbor to pin Chinese troops, the attack failed. Coming amid Allied defeats elsewhere, it was widely publicised as an Allied victory.')
B('Zhejiang-Jiangxi campaign', '1942-05-15', '1942-09-07', (28.9, 118.9), 'C', SSJ, 'X', 'operation', 'CHN', 'JPN',
  'Gu Zhutong', 'Shunroku Hata', None, None,
  'Japan destroys airfields used by the Doolittle raiders',
  'A punitive campaign after the Doolittle Raid. Japanese troops destroyed airfields and carried out massacres and biological-weapon attacks, killing an estimated 250,000 civilians.',
  civ=250000, src=['Scott, Target Tokyo (2015)'])
B('Battle of West Hubei', '1943-05-05', '1943-06-14', (30.7, 111.29), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Chen Cheng', 'Isamu Yokoyama', None, None,
  'Japanese advance toward Chongqing turned back', 'Japan probed toward the Yangtze gorges guarding Sichuan. Chinese forces, with US air support, held the line at Shipai fortress.')
B('Battle of Changde', '1943-11-02', '1943-12-20', (29.03, 111.7), 'C', SSJ, 'A', 'battle', 'CHN', 'JPN',
  'Sun Lianzhong;Yu Chengwan', 'Isamu Yokoyama', None, None,
  'City retaken by China after a Japanese withdrawal',
  'The 57th Division held Changde to near-annihilation before Japan withdrew. Japan reportedly used chemical and biological weapons in the campaign.')
B('Operation Ichi-Go', '1944-04-19', '1944-12-31', (27.0, 112.0), 'C', SSJ, 'X', 'operation', 'CHN USA', 'JPN',
  'Chiang Kai-shek;Xue Yue;Tang Enbo;Claire Chennault', 'Shunroku Hata;Yasuji Okamura', (1000000, 500000),
  (L(t=[500000, 750000]), L(t=[100000, 110000])),
  'Japan opens a land corridor to Indochina and overruns US air bases',
  'Japan\'s largest offensive of the war, cutting through Henan, Hunan and Guangxi. It shattered Nationalist armies and prestige, though the captured airfields mattered little once the US bombed Japan from the Marianas.',
  src=['Peattie, Drea & van de Ven, The Battle for China (2011)'])
B('Battle of Changsha (1944)', '1944-05-27', '1944-06-18', (28.2, 112.97), 'C', 'Operation Ichi-Go', 'X', 'battle', 'CHN', 'JPN',
  'Xue Yue', 'Isamu Yokoyama', None, None,
  'Japan captures Changsha', 'After three failures, Japan took Changsha within weeks during Ichi-Go.')
B('Battle of Hengyang', '1944-06-22', '1944-08-08', (26.89, 112.57), 'C', 'Operation Ichi-Go', 'X', 'siege', 'CHN', 'JPN',
  'Fang Xianjue', 'Isamu Yokoyama', (17000, 110000), (L(t=15000), L(t=[19380, 60000])),
  'City falls after a 47-day siege', 'The longest defence of a city in the war, by the Chinese 10th Army. Japanese casualties were heavy before the garrison capitulated.',
  figs=[('Japanese records', None, 19380), ('Chinese claims', None, 60000)])
B('Battle of Guilin–Liuzhou', '1944-09-10', '1944-12-14', (25.27, 110.29), 'C', 'Operation Ichi-Go', 'X', 'battle', 'CHN USA', 'JPN',
  'Bai Chongxi;Zhang Fakui', 'Yasuji Okamura', None, None,
  'Japan takes Guilin and Liuzhou and their US airfields', 'The final phase of Ichi-Go, which destroyed the US Fourteenth Air Force\'s forward bases in Guangxi.')
B('Battle of West Hunan', '1945-04-09', '1945-06-07', (27.2, 110.5), 'C', SSJ, 'A', 'battle', 'CHN USA', 'JPN',
  'He Yingqin;Wang Yaowu', 'Ichiro Sakanishi', None, None,
  'Chinese victory; last major Japanese offensive in China fails', 'US-equipped Chinese armies defeated a Japanese drive on the Zhijiang airfield. Japan began to withdraw from central China afterwards.')
B('Battles of Khalkhin Gol', '1939-05-11', '1939-09-16', (47.8, 118.6), 'C', 'Soviet–Japanese border conflicts', 'A', 'battle', 'SUN MNG', 'JPN MNK',
  'Georgy Zhukov;Khorloogiin Choibalsan', 'Michitarō Komatsubara', (73961, 38000),
  (L(k=9703, w=15952), L(t=[17716, 45000])), 'Decisive Soviet victory; border restored',
  'Zhukov\'s armoured encirclement destroyed a Japanese division. The defeat pushed Japan toward a "southern" strategy against the Western powers rather than war with the USSR.',
  turn=True, figs=[('Japanese records', None, 17716, '8,440 killed, 8,766 wounded'), ('Soviet claims', None, [45000, 61000])], src=[KR])
B('Soviet invasion of Manchuria', '1945-08-09', '1945-08-20', (45.0, 125.0), 'C', 'Soviet–Japanese War', 'A', 'operation', 'SUN MNG', 'JPN MNK',
  'Aleksandr Vasilevsky;Rodion Malinovsky;Kirill Meretskov', 'Otozō Yamada', (1577725, [713000, 1217000]),
  (L(k=12031, w=24425), L(k=[21389, 83737], c=[594000, 609000])),
  'Kwantung Army destroyed; Manchuria, Korea north of 38th parallel, Sakhalin occupied',
  'A massive three-front offensive that overran Manchuria in under two weeks. Together with the atomic bombs it helped convince Japan\'s leaders to surrender.',
  figs=[('Krivosheev', 36456, None), ('Japanese sources', None, 21389, 'killed'), ('Soviet claims', None, 83737, 'killed')], src=[KR, 'Glantz, August Storm (2003)'])

# ---------------- Europe 1939-1941 ----------------
B('Invasion of Poland', '1939-09-01', '1939-10-06', (52.0, 19.5), 'E', 'Invasion of Poland', 'X', 'operation', 'POL', 'DEU SVK SUN',
  'Edward Rydz-Śmigły', 'Fedor von Bock;Gerd von Rundstedt;Mikhail Kovalyov', (950000, [1500000, 1966516]),
  (L(k=66000, w=133700, c=694000), L(k=16343, w=27280, m=320)), 'Poland partitioned between Germany and the USSR',
  'The German invasion began the war in Europe; Britain and France declared war on 3 September. The Soviet Union invaded from the east on 17 September under the secret protocol of the Molotov–Ribbentrop Pact.',
  turn=True, note='Soviet Union listed in the axis column because it invaded Poland in 1939.', tanksX=2750)
B('Battle of Westerplatte', '1939-09-01', '1939-09-07', (54.41, 18.67), 'E', 'Invasion of Poland', 'X', 'siege', 'POL', 'DEU',
  'Henryk Sucharski', 'Friedrich Eberhardt', (210, 3400), (L(k=15, w=40), L(k=[50, 300])),
  'Polish garrison surrenders after a week', 'The first shots of the war were fired by the battleship Schleswig-Holstein at this small depot. Its seven-day defence became a Polish symbol.')
B('Battle of the Bzura', '1939-09-09', '1939-09-22', (52.2, 20.0), 'E', 'Invasion of Poland', 'X', 'battle', 'POL', 'DEU',
  'Tadeusz Kutrzeba', 'Gerd von Rundstedt;Johannes Blaskowitz', (225000, 425000), (L(k=18000, c=[120000, 170000]), L(k=8000)),
  'German victory', 'The largest battle of the Polish campaign, a Polish counter-attack on the German flank. After initial success it was encircled and destroyed.')
B('Siege of Warsaw (1939)', '1939-09-08', '1939-09-28', (52.23, 21.01), 'E', 'Invasion of Poland', 'X', 'siege', 'POL', 'DEU',
  'Juliusz Rómmel;Stefan Starzyński', 'Johannes Blaskowitz', (140000, 175000), (L(k=6000, w=16000, c=100000), L(t=[1500, 5000])),
  'Warsaw capitulates', 'German artillery and bombing pounded the capital for three weeks, killing about 25,000 civilians.', civ=25000)
B('Battle of the River Plate', '1939-12-13', '1939-12-13', (-34.8, -55.0), 'A', 'Battle of the Atlantic', 'A', 'naval', 'GBR NZL', 'DEU',
  'Henry Harwood', 'Hans Langsdorff', None, (L(k=72, w=28), L(k=36, w=60)),
  'Admiral Graf Spee scuttled off Montevideo', 'The first major naval battle of the war. Three British cruisers drove the German pocket battleship into port, where her captain scuttled her.')
B('Winter War', '1939-11-30', '1940-03-13', (61.0, 30.0), 'E', 'Winter War', 'A', 'operation', 'SUN', 'FIN',
  'Kliment Voroshilov;Semyon Timoshenko;Kirill Meretskov', 'Carl Gustaf Emil Mannerheim', ([760578, 1000000], [300000, 340000]),
  (L(k=[126875, 167976], w=[188671, 207538], c=5572), L(k=25904, w=43557, c=[800, 1100])),
  'Moscow Peace Treaty; Finland cedes 9% of its territory but stays independent',
  'The USSR attacked Finland and was initially humiliated by a much smaller army. It eventually broke through and took Karelia, but the poor showing convinced Hitler the Red Army was weak.',
  note='Finland was not yet an Axis partner; it is placed in the axis column because the USSR is coded Allied throughout. w=A means a Soviet victory.',
  figs=[('Krivosheev (1997)', 333084, None), ('Sokolov', [600000, 1000000], None), ('Finnish official', None, 70000)], src=[KR])
B('Battle of Suomussalmi', '1939-12-07', '1940-01-08', (64.89, 28.91), 'E', 'Winter War', 'X', 'battle', 'SUN', 'FIN',
  'Aleksey Vinogradov', 'Hjalmar Siilasvuo', (45000, 11000), (L(t=[13000, 23000]), L(k=900, w=1770)),
  'Finnish victory (two Soviet divisions destroyed)', 'Finnish ski troops cut Soviet columns into pockets ("motti") and destroyed them in deep cold. It became the emblem of the Winter War.',
  note='w=X here denotes Finnish victory.')
B('Norwegian campaign', '1940-04-08', '1940-06-10', (63.0, 11.0), 'W', 'Norwegian campaign', 'X', 'operation', 'NOR GBR FRA POL', 'DEU',
  'Otto Ruge;Claude Auchinleck;Marie Émile Béthouart', 'Nikolaus von Falkenhorst;Eduard Dietl', None,
  (L(k=[4100, 6100]), L(k=[3692, 5296], w=1604)), 'German conquest of Norway',
  'Germany seized Norway to secure Swedish iron ore and Atlantic bases. The Allied failure brought down Chamberlain and made Churchill prime minister, but the Kriegsmarine lost much of its surface fleet.')
B('Battles of Narvik', '1940-04-09', '1940-06-08', (68.44, 17.43), 'W', 'Norwegian campaign', 'X', 'battle', 'NOR GBR FRA POL', 'DEU',
  'Carl Gustav Fleischer;Claude Auchinleck;Marie Émile Béthouart', 'Eduard Dietl;Friedrich Bonte', (24500, 5600), None,
  'Allies take Narvik, then evacuate when France collapses',
  'Ten German destroyers were sunk in the fjords and the Allies retook the port in late May. The Allies withdrew in June because of the crisis in France.')
B('Battle of France', '1940-05-10', '1940-06-25', (49.5, 3.0), 'W', 'Battle of France', 'X', 'operation', 'FRA GBR BEL NLD POL CSK LUX', 'DEU ITA',
  'Maurice Gamelin;Maxime Weygand;Lord Gort;King Leopold III', 'Gerd von Rundstedt;Fedor von Bock;Wilhelm Ritter von Leeb', (3300000, 3350000),
  (L(c=1900000, t=2260000), L(k=27074, w=111034, m=18384, t=156492)),
  'Fall of France; armistice of 22 June',
  'Germany\'s armoured thrust through the Ardennes cut off the best Allied armies and defeated France in six weeks. It left Britain standing alone and gave Germany control of western Europe.',
  turn=True, tanksX=2445, note='Allied total = c. 360,000 killed or wounded plus 1.9 million captured.',
  figs=[('Frieser, The Blitzkrieg Legend (2005)', None, 156492, 'German'), ('French official', 85310, None, 'French military dead')],
  src=['Frieser, The Blitzkrieg Legend (2005)'])
B('Battle of the Netherlands', '1940-05-10', '1940-05-14', (52.0, 5.0), 'W', 'Battle of France', 'X', 'battle', 'NLD FRA GBR', 'DEU',
  'Henri Winkelman', 'Fedor von Bock;Georg von Küchler;Kurt Student', (280000, 750000), (L(k=2332, w=7000), L(k=2032, w=6000)),
  'Dutch capitulation after the bombing of Rotterdam', 'Airborne landings and a fast ground advance overwhelmed the Dutch. The threat to bomb other cities after Rotterdam forced surrender.')
B('Rotterdam Blitz', '1940-05-14', '1940-05-14', (51.92, 4.48), 'W', 'Battle of France', 'X', 'bombing', 'NLD', 'DEU',
  'Pieter Scharroo', 'Rudolf Schmidt;Albert Kesselring', None, None, 'City centre destroyed; Dutch surrender',
  'German bombers destroyed central Rotterdam during surrender negotiations, killing about 850 people. Britain lifted restrictions on bombing German industry the next day.', civ=[814, 884])
B('Battle of Fort Eben-Emael', '1940-05-10', '1940-05-11', (50.8, 5.68), 'W', 'Battle of France', 'X', 'battle', 'BEL', 'DEU',
  'Jean Jottrand', 'Rudolf Witzig', (1200, 493), (L(k=60, w=40, c=1000), L(k=6, w=20)),
  'German glider troops capture the fortress', 'A tiny glider-borne force neutralised Belgium\'s strongest fort in a day, opening the Meuse crossings.')
B('Battle of Sedan (1940)', '1940-05-12', '1940-05-15', (49.7, 4.94), 'W', 'Battle of France', 'X', 'battle', 'FRA', 'DEU',
  'Charles Huntziger', 'Heinz Guderian;Paul Ludwig Ewald von Kleist', None, None, 'German breakthrough on the Meuse',
  'Guderian\'s panzers crossed the Meuse with massive air support and broke the French line. The breakthrough decided the campaign.', turn=True)
B('Battle of Hannut', '1940-05-12', '1940-05-14', (50.67, 5.08), 'W', 'Battle of France', 'I', 'battle', 'FRA', 'DEU',
  'René Prioux', 'Erich Hoepner', None, None, 'French tactical success, strategic withdrawal',
  'The first large tank battle of the war, between French cavalry and German panzers. It drew Allied attention north while the real blow fell at Sedan.')
B('Battle of Arras (1940)', '1940-05-21', '1940-05-21', (50.29, 2.78), 'W', 'Battle of France', 'X', 'battle', 'GBR FRA', 'DEU',
  'Harold Franklyn', 'Erwin Rommel', None, None, 'British counter-attack repulsed',
  'A limited British armoured counter-attack that shocked Rommel and German command. It may have contributed to the halt order before Dunkirk.')
B('Dunkirk evacuation', '1940-05-26', '1940-06-04', (51.03, 2.37), 'W', 'Battle of France', 'X', 'operation', 'GBR FRA BEL', 'DEU',
  'Bertram Ramsay;Lord Gort;Jean-Marie Abrial', 'Gerd von Rundstedt;Fedor von Bock', None, None,
  '338,226 Allied troops evacuated; heavy equipment lost',
  'Operation Dynamo rescued the bulk of the British Expeditionary Force and many French troops. It preserved the core of the British Army, though the equipment it left behind was enormous.', turn=True)
B('Fall Rot', '1940-06-05', '1940-06-25', (48.5, 2.5), 'W', 'Battle of France', 'X', 'operation', 'FRA GBR', 'DEU ITA',
  'Maxime Weygand', 'Fedor von Bock;Gerd von Rundstedt', None, None, 'Defeat of France; Paris occupied 14 June',
  'The second phase of the German offensive broke the Weygand Line on the Somme and Aisne. France sought an armistice on 17 June.')
B('Italian invasion of France', '1940-06-10', '1940-06-25', (44.0, 7.0), 'W', 'Battle of France', 'I', 'battle', 'FRA', 'ITA',
  'René Olry', 'Prince Umberto', (180000, 300000), (L(k=40, w=84, m=150), L(k=631, w=2631, m=616)),
  'Armistice; small Italian gains in the Alps', 'Mussolini attacked a France already beaten by Germany. The Army of the Alps held the Italians to minimal gains.')
B('Battle of Britain', '1940-07-10', '1940-10-31', (51.3, 0.3), 'W', 'Battle of Britain', 'A', 'air', 'GBR CAN POL NZL AUS CSK', 'DEU ITA',
  'Hugh Dowding;Keith Park;Trafford Leigh-Mallory', 'Hermann Göring;Albert Kesselring;Hugo Sperrle', None,
  (L(k=1542, w=422), L(k=2585, w=735, c=925)), 'Luftwaffe fails to win air superiority; invasion postponed',
  'The first campaign fought entirely in the air. RAF Fighter Command, aided by radar, denied Germany the air superiority needed for an invasion of Britain.',
  turn=True, aircraftA=1744, aircraftX=1977, civ=23002,
  note='aircraftA/aircraftX here are aircraft destroyed, not committed.',
  figs=[('Wikipedia/Bungay', 1964, 3510, 'aircrew killed+wounded+captured'), ('Overy, The Battle of Britain (2000)', None, None, 'Luftwaffe lost 1,887 aircraft vs RAF 1,547')],
  src=['Bungay, The Most Dangerous Enemy (2000)', 'Overy, The Battle of Britain (2000)'])
B('The Blitz', '1940-09-07', '1941-05-11', (51.51, -0.13), 'W', 'Battle of Britain', 'A', 'bombing', 'GBR', 'DEU',
  'Hugh Dowding;Sholto Douglas', 'Hermann Göring;Hugo Sperrle;Albert Kesselring', None, None,
  'German night bombing fails to break Britain',
  'Eight months of German night raids on London and other cities. About 43,000 civilians were killed, but British war production and morale held.', civ=43500)
B('Coventry Blitz', '1940-11-14', '1940-11-15', (52.41, -1.51), 'W', 'Battle of Britain', 'X', 'bombing', 'GBR', 'DEU',
  '', 'Hugo Sperrle', None, None, 'City centre and cathedral destroyed',
  'The most concentrated raid on a British city in 1940, codenamed Moonlight Sonata. It killed 568 people and gave rise to the German verb "coventrieren".', civ=568)
