"""Side-level commanders and strengths for the 20 tactical battles (memory, v:0).
Unit rows come from data/tactical/<id>.json; this adds sides, totals, parents and unit strengths."""
SIDES = {
 'normandy-landings': {'A': ('Dwight D. Eisenhower', 'c. 156,000 landed on 6 June'), 'X': ('Gerd von Rundstedt', 'c. 50,000 in the invasion area'), 'src': "Ellis, Victory in the West vol. I; Harrison, Cross-Channel Attack; Wikipedia 'Normandy landings'"},
 'battle-of-the-bulge': {'A': ('Dwight D. Eisenhower', 'c. 83,000 initially, 610,000 committed'), 'X': ('Walter Model', 'c. 410,000 initially, 450,000-500,000 committed'), 'src': "Cole, The Ardennes; Wikipedia 'Battle of the Bulge'"},
 'operation-market-garden': {'A': ('Bernard Montgomery', 'c. 41,600 airborne, XXX Corps c. 50,000'), 'X': ('Walter Model', 'c. 85,000-100,000'), 'src': "Ryan, A Bridge Too Far; Wikipedia 'Operation Market Garden'"},
 'battle-of-berlin': {'A': ('Georgy Zhukov', 'c. 1.5 million (1st Belorussian), 2.5 million with Konev and Rokossovsky'), 'X': ('Gotthard Heinrici', 'c. 750,000-1,000,000'), 'src': "Le Tissier, Race for the Reichstag; Beevor, Berlin; Wikipedia 'Battle of Berlin'"},
 'battle-of-stalingrad': {'A': ('Andrei Yeremenko', 'c. 1.1 million by November 1942'), 'X': ('Friedrich Paulus', 'c. 1 million incl. Romanian, Italian, Hungarian armies'), 'src': "Glantz & House, Stalingrad trilogy; Wikipedia 'Battle of Stalingrad'"},
 'battle-of-kursk': {'A': ('Georgy Zhukov', 'c. 1.9 million incl. Steppe Front reserve'), 'X': ('Erich von Manstein', 'c. 780,000 (Kluge in the north)'), 'src': "Glantz & House, The Battle of Kursk; Wikipedia 'Battle of Kursk'"},
 'second-battle-of-el-alamein': {'A': ('Bernard Montgomery', 'c. 195,000, 1,029 tanks'), 'X': ('Erwin Rommel', 'c. 116,000, 547 tanks'), 'src': "Playfair, The Mediterranean and Middle East vol. IV; Wikipedia 'Second Battle of El Alamein'"},
 'battle-of-midway': {'A': ('Chester Nimitz', '3 carriers, c. 233 carrier aircraft + Midway air group'), 'X': ('Isoroku Yamamoto', '4 fleet carriers (Nagumo), c. 248 carrier aircraft'), 'src': "Parshall & Tully, Shattered Sword; Wikipedia 'Battle of Midway'"},
 'battle-of-iwo-jima': {'A': ('Holland Smith', 'c. 70,000 Marines (V Amphibious Corps)'), 'X': ('Tadamichi Kuribayashi', 'c. 21,000'), 'src': "Bartley, Iwo Jima: Amphibious Epic; Wikipedia 'Battle of Iwo Jima'"},
 'battle-of-leyte-gulf': {'A': ('William Halsey / Thomas Kinkaid', '8 fleet + 8 light carriers, 18 escort carriers, 12 battleships'), 'X': ('Soemu Toyoda', '1 fleet + 3 light carriers, 9 battleships'), 'src': "Morison vol. XII; Wikipedia 'Battle of Leyte Gulf'"},
 'battle-of-sedan-1940': {'A': ('Charles Huntziger', 'French 2nd Army: 55th and 71st Infantry Divisions at the crossing'), 'X': ('Heinz Guderian', 'XIX Panzer Corps: 3 panzer divisions + Grossdeutschland'), 'src': "Doughty, The Breaking Point; Frieser, The Blitzkrieg Legend; Wikipedia 'Battle of Sedan (1940)'"},
 'attack-on-pearl-harbor': {'A': ('Husband Kimmel', '8 battleships, c. 390 aircraft on Oahu'), 'X': ('Chuichi Nagumo', '6 carriers, 353 aircraft in two waves'), 'src': "Prange, At Dawn We Slept; Wikipedia 'Attack on Pearl Harbor'"},
 'battle-of-crete': {'A': ('Bernard Freyberg', 'c. 42,000 British, Commonwealth and Greek'), 'X': ('Kurt Student', 'c. 22,000 airborne and mountain troops'), 'src': "Davin, Crete (NZ Official History); Wikipedia 'Battle of Crete'"},
 'battle-of-moscow': {'A': ('Georgy Zhukov', 'c. 1.25 million in October, more in December'), 'X': ('Fedor von Bock', 'c. 1.9 million (Army Group Centre)'), 'src': "Glantz, Barbarossa; Wikipedia 'Battle of Moscow'"},
 'dieppe-raid': {'A': ('John Hughes-Hallett / John Roberts', 'c. 6,050 (c. 5,000 Canadian)'), 'X': ('Conrad Haase', 'c. 1,500 (302nd Infantry Division in the area)'), 'src': "Stacey, Six Years of War; Wikipedia 'Dieppe Raid'"},
 'battle-of-kasserine-pass': {'A': ('Lloyd Fredendall', 'US II Corps c. 30,000'), 'X': ('Erwin Rommel', 'c. 22,000'), 'src': "Howe, Northwest Africa; Wikipedia 'Battle of the Kasserine Pass'"},
 'battle-of-tarawa': {'A': ('Julian C. Smith', 'c. 18,000 (2nd Marine Division)'), 'X': ('Keiji Shibazaki', 'c. 4,800 incl. 2,200 labourers'), 'src': "Alexander, Utmost Savagery; Wikipedia 'Battle of Tarawa'"},
 'operation-shingle': {'A': ('John P. Lucas, later Lucian Truscott', 'c. 36,000 landed, c. 150,000 by May'), 'X': ('Albert Kesselring / Eberhard von Mackensen', 'c. 100,000-135,000 (14th Army)'), 'src': "Blumenson, Salerno to Cassino; Wikipedia 'Operation Shingle'"},
 'operation-bagration': {'A': ('Georgy Zhukov / Aleksandr Vasilevsky', 'c. 1.7-2.3 million'), 'X': ('Ernst Busch, later Walter Model', 'c. 850,000 (Army Group Centre)'), 'src': "Glantz & House, When Titans Clashed; Zaloga, Bagration 1944; Wikipedia 'Operation Bagration'"},
 'battle-of-okinawa': {'A': ('Simon Bolivar Buckner Jr.', 'c. 183,000 assault troops (Tenth Army)'), 'X': ('Mitsuru Ushijima', 'c. 76,000-120,000 incl. Okinawan conscripts'), 'src': "Appleman et al., Okinawa: The Last Battle; Wikipedia 'Battle of Okinawa'"},
}

# unit id -> parent unit id (within the same battle file), where clear
PARENTS = {
 'battle-of-kursk': {'xlvii': 'x9', 'xli': 'x9', 'lah': 'iiss', 'dasreich': 'iiss', 'totenkopf': 'iiss', 'gd': 'xlviii'},
 'operation-shingle': {'fjk1': 'a14', 'pzk76': 'a14'},
 'battle-of-okinawa': {'iii': 'a10', 'xxiv': 'a10'},
 'battle-of-stalingrad': {'li': 'a6', 'xiv': 'a6', 'lvii': 'pz4'},
 'operation-bagration': {'pa3': 'agc', 'a4': 'agc', 'a9': 'agc', 'a2': 'agc', 'liii': 'pa3', 'xxxv': 'a9'},
 'battle-of-moscow': {'a16': 'wf', 'a5': 'wf', 'a50': 'wf', 'sh1': 'wf', 'a20': 'wf', 'gc1': 'wf'},
}
