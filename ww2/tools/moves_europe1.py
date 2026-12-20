# German army groups 1939-45; Polish, French, British 1939-40 armies; Norway.
S_DE = ["Tessin, Verbände und Truppen der deutschen Wehrmacht und Waffen-SS", "Wikipedia (army group/army articles)"]
S_40 = ["Frieser, The Blitzkrieg Legend 2005", "Wikipedia"]
S_39 = ["Zaloga & Madej, The Polish Campaign 1939 1985", "Wikipedia"]


def F(id, n, side, c, kind, cmd, st, parent=None, src=None):
    d = {"id": id, "n": n, "side": side, "c": c, "kind": kind, "cmd": cmd, "st": st, "src": src or S_DE}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
F("ag-north-1939", "Army Group North (1939)", "X", "DEU", "army group", "Fedor von Bock 1939-09-01 1939-10-03", """
1939-09-01 53.80 15.20 Invasion of Poland from Pomerania and East Prussia
1939-09-05 53.40 18.40 Corridor cut; 4th Army reaches the Vistula
1939-09-10 53.10 20.90 3rd Army drives on the Narew
1939-09-16 52.60 21.50 Guderian's XIX Corps reaches Brest; Warsaw encircled from the north
1939-09-28 52.25 21.00 Warsaw surrenders
1939-10-03 52.40 20.80 Campaign ends; HQ moves west (becomes Army Group B)
""", src=S_39),
F("ag-south-1939", "Army Group South (1939)", "X", "DEU", "army group", "Gerd von Rundstedt 1939-09-01 1939-10-03", """
1939-09-01 50.70 18.00 Invasion from Silesia and Slovakia
1939-09-06 50.06 19.94 Kraków taken
1939-09-08 51.75 19.45 10th Army near Łódź and Warsaw outskirts
1939-09-12 52.10 19.60 Battle of the Bzura begins
1939-09-18 52.20 20.10 Bzura pocket destroyed
1939-09-25 50.60 22.80 Advance halted at demarcation line with Soviets
1939-10-03 51.10 17.00 Campaign ends; staff to the west (becomes Army Group A)
""", src=S_39),
F("ag-a", "Army Group A (1939-40)", "X", "DEU", "army group", "Gerd von Rundstedt 1939-10-25 1940-10-15", """
1939-10-25 50.70 6.20 Formed on the Western Front opposite the Ardennes
1940-05-10 50.15 6.50 Ardennes thrust (Fall Gelb) begins
1940-05-14 49.70 5.10 Meuse crossed at Sedan and Dinant
1940-05-20 50.10 2.80 Panzers reach the Channel at Abbeville
1940-06-05 49.60 4.30 Fall Rot: attack across the Aisne
1940-06-20 47.50 5.00 Pursuit to Swiss border; Maginot Line rear sealed
1940-07-15 49.20 0.80 Occupation duties, northern France; staff becomes Army Group D/West
"""),
F("ag-a-1942", "Army Group A (1942-45)", "X", "DEU", "army group", "Wilhelm List 1942-07-07 1942-09-10; Ewald von Kleist 1942-11-22 1944-03-30; Ferdinand Schörner 1944-05-07 1944-07-23; Josef Harpe 1944-09-28 1945-01-17", """
1942-07-07 47.90 37.60 Re-formed from Army Group South for Case Blue (Caucasus)
1942-08-09 44.60 40.10 Maikop taken
1942-09-01 44.70 42.00 Halted on the Terek
1942-11-22 44.04 43.06 HQ Pyatigorsk area; 1st Panzer Army at Ordzhonikidze
1943-01-15 45.00 41.00 Withdrawal from the Caucasus
1943-02-20 45.10 37.30 Holds Kuban bridgehead (17th Army)
1943-10-15 46.50 33.80 Kuban evacuated; defends Crimea and lower Dnieper
1944-03-30 47.00 29.80 Pushed into Romania; renamed Army Group South Ukraine
1944-09-28 50.50 21.50 Re-formed from Army Group North Ukraine on the Vistula
1945-01-12 50.70 20.80 Vistula–Oder offensive shatters front
1945-01-25 50.60 17.50 Renamed Army Group Centre (Silesia)
"""),
F("ag-b", "Army Group B (1939-41)", "X", "DEU", "army group", "Fedor von Bock 1939-10-12 1941-03-31", """
1939-10-12 51.20 7.20 Formed on the Lower Rhine
1940-05-10 51.80 5.90 Invades the Netherlands and Belgium
1940-05-15 52.00 4.50 Dutch capitulate
1940-05-28 50.90 4.20 Belgian army surrenders
1940-06-05 49.90 2.30 Fall Rot along the Somme
1940-06-14 48.86 2.35 Paris occupied
1940-06-25 46.80 0.50 Armistice; reaches the Loire and beyond
1940-09-01 49.00 1.00 Sea Lion assembly in Normandy/Channel coast
1941-03-31 52.40 20.00 Transfers east, becomes Army Group Centre
"""),
F("ag-b-1942", "Army Group B (1942-45)", "X", "DEU", "army group", "Maximilian von Weichs 1942-07-07 1943-02-14; Erwin Rommel 1943-07-14 1944-07-17; Günther von Kluge 1944-07-19 1944-08-17; Walter Model 1944-08-17 1945-04-21", """
1942-07-07 50.60 37.80 Re-formed for Case Blue, driving on Voronezh
1942-07-09 51.66 39.20 Voronezh reached
1942-08-23 49.90 43.00 6th Army to the Volga; HQ Starobelsk
1942-11-19 49.25 38.90 Uranus; Romanian and Italian armies broken
1943-01-20 50.40 37.80 Don front collapses; Ostrogozhsk-Rossosh and Voronezh-Kastornoye
1943-02-14 50.00 36.20 Disbanded into Army Group South
1943-07-14 45.50 9.20 Re-formed in Munich then Northern Italy (Rommel)
1943-09-08 45.40 10.90 Disarms Italian army in the north (Achse)
1943-11-21 49.40 2.10 Moves to France; inspects Atlantic Wall
1944-03-01 49.05 1.60 HQ La Roche-Guyon
1944-06-06 49.15 -0.40 Normandy landings; fights Overlord
1944-08-20 48.80 0.10 Falaise pocket; retreat to the Seine
1944-09-05 51.00 5.50 Rebuilds in Belgium–Netherlands
1944-09-20 51.85 5.90 Defeats Market Garden at Arnhem
1944-12-16 50.25 6.10 Ardennes offensive (Wacht am Rhein)
1945-02-15 51.40 6.40 Rhineland defence
1945-04-01 51.50 8.30 Encircled in the Ruhr Pocket
1945-04-18 51.25 6.80 Ruhr pocket surrenders; Model dies 21 April
"""),
F("ag-c", "Army Group C (1939-40)", "X", "DEU", "army group", "Wilhelm von Leeb 1939-08-26 1940-10-20", """
1939-09-01 49.20 7.50 Holds the West Wall during Poland campaign
1940-05-10 48.80 7.70 Pins the Maginot Line
1940-06-15 48.30 7.70 Operation Tiger and Kleiner Bär break the Maginot Line
1940-06-22 48.40 6.50 Lorraine/Alsace forces trapped
1940-10-20 50.00 8.30 Becomes Army Group North in the east (1941)
"""),
F("ag-c-1943", "Army Group C (Italy 1943-45)", "X", "DEU", "army group", "Albert Kesselring 1943-11-21 1945-03-09; Heinrich von Vietinghoff 1945-03-10 1945-05-02", """
1943-11-21 41.90 12.50 Re-formed in Italy as Commander South-West
1944-01-22 41.50 12.70 Anzio landing contained; Gustav Line
1944-05-25 41.80 13.20 Gustav Line broken; retreat north of Rome
1944-06-15 42.80 11.80 Withdrawal to the Trasimene line
1944-08-25 43.90 11.20 Gothic Line
1944-12-15 44.30 11.80 Holds the Apennines and Romagna
1945-04-09 44.50 11.80 Spring offensive in Italy
1945-04-25 45.40 11.40 Retreat across the Po
1945-05-02 46.50 11.35 Surrender at Caserta takes effect (Bolzano HQ)
"""),
F("ag-north", "Army Group North", "X", "DEU", "army group", "Wilhelm von Leeb 1941-06-22 1942-01-16; Georg von Küchler 1942-01-17 1944-01-31; Walter Model 1944-01-31 1944-03-30; Georg Lindemann 1944-03-31 1944-07-04; Ferdinand Schörner 1944-07-23 1945-01-15", """
1941-06-22 55.00 21.80 Barbarossa: from East Prussia into the Baltic
1941-06-26 55.90 24.40 Panzer Group 4 seizes Dvina crossings at Daugavpils
1941-07-10 57.80 28.30 Pskov; advance on Leningrad
1941-08-10 58.60 29.70 Luga line breached
1941-09-08 59.95 31.00 Shlisselburg taken; Leningrad blockade begins
1941-10-16 58.80 31.30 Tikhvin offensive
1941-12-09 59.50 31.90 Tikhvin lost
1942-02-08 57.80 31.50 Demyansk pocket encircled
1942-04-21 57.90 31.70 Demyansk relieved
1942-07-01 59.00 31.20 Lyuban/Volkhov pocket destroyed (2nd Shock Army)
1942-09-01 59.70 30.80 Siege lines; Sinyavino
1943-01-18 59.90 31.10 Iskra opens land corridor to Leningrad
1943-03-01 58.00 30.00 Demyansk evacuated
1944-01-14 59.30 30.00 Leningrad-Novgorod offensive breaks the siege
1944-02-25 57.80 28.30 Retreat to the Panther Line (Narva-Pskov)
1944-07-10 56.95 24.10 HQ Riga; Bagration rips open southern flank
1944-08-01 57.00 24.10 Cut off at Tukums, briefly reconnected (Doppelkopf)
1944-10-10 56.50 21.60 Cut off in Courland
1945-01-25 56.70 22.30 Renamed Army Group Courland
"""),
F("ag-courland", "Army Group Courland", "X", "DEU", "army group", "Lothar Rendulic 1945-01-25 1945-03-10; Carl Hilpert 1945-03-10 1945-05-09", """
1945-01-25 56.70 22.30 Formed from Army Group North in the Courland pocket
1945-02-20 56.70 22.00 Fourth Courland battle
1945-03-18 56.80 22.20 Sixth Courland battle
1945-05-09 56.70 22.30 Surrenders with 180,000 men
"""),
F("ag-centre", "Army Group Centre", "X", "DEU", "army group", "Fedor von Bock 1941-06-22 1941-12-18; Günther von Kluge 1941-12-19 1943-10-12; Ernst Busch 1943-10-12 1944-06-28; Walter Model 1944-06-28 1944-08-16; Georg-Hans Reinhardt 1944-08-16 1945-01-25; Ferdinand Schörner 1945-01-25 1945-05-08", """
1941-06-22 52.20 22.40 Barbarossa: Bug crossing at Brest
1941-06-28 53.90 27.55 Białystok–Minsk pocket closes
1941-07-16 54.78 32.05 Smolensk reached
1941-08-15 54.60 32.30 Smolensk pocket destroyed; Guderian sent south
1941-10-02 54.70 33.50 Typhoon: Vyazma and Bryansk pockets
1941-10-20 55.30 35.00 Mud; Mozhaisk line
1941-11-15 55.60 36.50 Final drive on Moscow
1941-12-05 55.90 37.10 Halted at Moscow's gates; Soviet counteroffensive
1942-01-15 55.00 35.20 Rzhev-Vyazma salient
1942-07-30 56.20 34.40 First Rzhev-Sychevka offensive repulsed
1942-11-25 55.90 34.00 Operation Mars repulsed
1943-03-01 55.20 33.30 Büffel: Rzhev salient evacuated
1943-07-05 52.40 36.20 Kursk: 9th Army attacks northern face
1943-08-05 53.25 34.37 Orel and Bryansk lost (Kutuzov)
1943-09-25 54.78 32.05 Smolensk lost
1943-11-10 53.90 30.30 Panther line; Gomel and Vitebsk
1944-01-15 53.90 28.70 HQ Minsk; front Vitebsk-Orsha-Bobruisk
1944-06-22 54.30 29.30 Bagration: collapse of the army group
1944-07-03 53.90 27.55 Minsk falls; 4th Army destroyed
1944-07-28 52.30 22.20 Front reaches the Vistula and East Prussia
1944-10-16 54.40 22.50 Gumbinnen-Goldap fighting in East Prussia
1945-01-13 54.20 21.30 East Prussian offensive
1945-01-25 54.50 20.80 Renamed Army Group North (East Prussia)
1945-01-26 50.60 17.50 Name passes to former Army Group A in Silesia (Schörner)
1945-02-20 51.00 15.90 Holds Silesia and Czech borderlands
1945-04-16 51.20 14.80 Lusatia; Bautzen counterattack
1945-05-08 50.08 14.42 Surrenders in Bohemia after Prague offensive
"""),
F("ag-south", "Army Group South (1941-42)", "X", "DEU", "army group", "Gerd von Rundstedt 1941-06-22 1941-12-01; Walther von Reichenau 1941-12-01 1942-01-17; Fedor von Bock 1942-01-18 1942-07-07", """
1941-06-22 50.30 23.60 Barbarossa from southern Poland and Romania
1941-07-07 50.25 28.65 Zhitomir; Stalin Line breached
1941-08-08 48.70 30.50 Uman pocket
1941-09-19 50.45 30.52 Kiev encirclement; Kiev falls
1941-10-24 49.99 36.23 Kharkov taken
1941-11-21 47.22 39.72 Rostov taken (lost 29 Nov)
1942-01-20 49.40 36.80 Winter battles; Izyum salient
1942-05-28 49.20 36.90 Second Battle of Kharkov
1942-06-28 51.00 37.80 Case Blue begins; split into A and B 7 July
"""),
F("ag-south-1943", "Army Group South (1943-44)", "X", "DEU", "army group", "Erich von Manstein 1943-02-14 1944-03-30", """
1943-02-14 48.47 35.04 Re-formed under Manstein (HQ Zaporozhye)
1943-03-15 49.99 36.23 Third Battle of Kharkov, Kharkov retaken
1943-07-05 50.60 36.60 Citadel: southern face of Kursk
1943-08-23 49.99 36.23 Kharkov lost again
1943-09-30 48.50 33.50 Retreat behind the Dnieper
1944-01-28 49.30 31.30 Korsun–Cherkassy pocket
1944-03-25 48.70 26.60 1st Panzer Army in Kamenets-Podolsky pocket
1944-04-05 49.80 24.00 Renamed Army Group North Ukraine
"""),
F("ag-south-1944", "Army Group South (Hungary 1944-45)", "X", "DEU", "army group", "Johannes Friessner 1944-09-24 1944-12-22; Otto Wöhler 1944-12-23 1945-04-07; Lothar Rendulic 1945-04-07 1945-05-08", """
1944-09-24 47.50 19.00 Name revived for Army Group South Ukraine in Hungary
1944-12-26 47.50 19.04 Budapest encircled
1945-03-06 46.90 18.20 Spring Awakening at Lake Balaton
1945-04-01 47.70 16.50 Driven into Austria
1945-04-13 48.21 16.37 Vienna lost
1945-05-08 48.00 14.40 Renamed Army Group Ostmark; surrenders to Americans
"""),
F("ag-north-ukraine", "Army Group North Ukraine", "X", "DEU", "army group", "Walter Model 1944-04-05 1944-06-28; Josef Harpe 1944-06-28 1944-09-23", """
1944-04-05 49.80 24.00 Formed from Army Group South (HQ Lviv region)
1944-05-15 49.40 25.60 Front along the Dniester-Brody line
1944-07-13 50.10 25.20 Lvov–Sandomierz offensive; Brody pocket
1944-07-27 49.84 24.03 Lviv lost
1944-08-10 50.40 21.60 Sandomierz bridgehead fighting
1944-09-23 50.50 21.50 Renamed Army Group A
"""),
F("ag-south-ukraine", "Army Group South Ukraine", "X", "DEU", "army group", "Ferdinand Schörner 1944-03-31 1944-07-23; Johannes Friessner 1944-07-25 1944-09-23", """
1944-03-31 47.10 28.00 Formed from Army Group A on the Dniester
1944-05-01 47.20 27.60 First Jassy-Kishinev offensive held
1944-05-12 44.60 33.50 17th Army evacuated from Sevastopol
1944-08-20 47.15 27.60 Second Jassy-Kishinev offensive
1944-08-23 46.30 28.20 Romania changes sides; 6th Army encircled
1944-09-01 46.20 24.80 Remnants flee into Transylvania
1944-09-23 47.00 21.90 Renamed Army Group South (Hungary)
"""),
F("ag-e", "Army Group E", "X", "DEU", "army group", "Alexander Löhr 1943-01-01 1945-05-09", """
1943-01-01 40.64 22.94 Formed in Salonika (Greece, Aegean)
1943-09-15 37.98 23.73 Takes over Italian zones in Greece
1943-10-01 36.40 27.90 Dodecanese campaign
1944-10-12 37.98 23.73 Evacuates Athens
1944-11-01 40.64 22.94 Withdrawal through Macedonia
1944-11-20 42.00 21.43 Skopje; retreat up the Vardar and Ibar
1945-01-15 43.85 18.40 Sarajevo
1945-04-15 45.30 17.00 Holds Croatia
1945-05-09 46.30 15.20 Surrenders in Slovenia/Austria border
"""),
F("ag-f", "Army Group F", "X", "DEU", "army group", "Maximilian von Weichs 1943-08-12 1945-03-25", """
1943-08-12 44.80 20.45 Formed in Belgrade (Southeast)
1943-11-01 44.20 17.90 Anti-partisan operations in Bosnia
1944-05-25 44.35 16.50 Operation Rösselsprung at Drvar
1944-09-20 44.80 20.45 Defends Belgrade
1944-10-20 44.60 19.40 Belgrade lost; Syrmian front
1945-03-25 45.10 18.70 Dissolved into Army Group E
"""),
F("ag-g", "Army Group G", "X", "DEU", "army group", "Johannes Blaskowitz 1944-05-12 1944-09-21; Hermann Balck 1944-09-21 1944-12-23; Johannes Blaskowitz 1944-12-24 1945-01-28; Paul Hausser 1945-01-29 1945-04-02; Friedrich Schulz 1945-04-02 1945-05-06", """
1944-05-12 44.84 -0.58 Formed in southern France (Toulouse/Bordeaux)
1944-08-15 43.50 6.00 Dragoon landings; ordered to withdraw
1944-08-28 45.00 4.80 Retreats up the Rhône
1944-09-12 47.50 6.00 Links with Army Group B at Dijon
1944-10-01 48.60 6.80 Lorraine and Vosges defence
1944-11-25 48.58 7.75 Strasbourg lost
1945-01-01 49.10 7.60 Operation Nordwind
1945-03-20 49.40 8.00 Saar-Palatinate overrun
1945-04-15 49.00 10.00 Retreat through Württemberg and Bavaria
1945-05-06 47.60 12.70 Surrenders at Haar near Munich
"""),
F("ag-h", "Army Group H", "X", "DEU", "army group", "Kurt Student 1944-11-11 1945-01-28; Johannes Blaskowitz 1945-01-28 1945-05-05", """
1944-11-11 51.90 5.80 Formed for Netherlands and Lower Rhine
1945-02-08 51.75 6.10 Veritable: Reichswald
1945-03-24 51.65 6.60 Rhine crossings at Wesel
1945-04-10 52.50 6.50 Split; Netherlands cut off
1945-05-05 52.10 5.10 Surrenders in the Netherlands
"""),
F("ag-vistula", "Army Group Vistula", "X", "DEU", "army group", "Heinrich Himmler 1945-01-24 1945-03-20; Gotthard Heinrici 1945-03-20 1945-04-28; Kurt von Tippelskirch 1945-04-29 1945-05-03", """
1945-01-24 53.40 16.70 Formed (HQ Deutsch Krone) to close gap in Pomerania
1945-02-16 53.30 15.10 Operation Solstice at Stargard
1945-03-05 53.90 15.70 East Pomeranian offensive breaks the front
1945-04-01 52.65 14.40 Holds the Oder line
1945-04-16 52.55 14.40 Seelow Heights
1945-04-25 53.20 13.60 Northern Germany; 3rd Panzer Army falls back
1945-05-03 53.60 11.40 Surrenders to Western Allies in Mecklenburg
"""),
F("oberkommando-west", "Commander-in-Chief West (OB West)", "X", "DEU", "army group", "Gerd von Rundstedt 1942-03-15 1944-07-02; Günther von Kluge 1944-07-03 1944-08-17; Walter Model 1944-08-17 1944-09-05; Gerd von Rundstedt 1944-09-05 1945-03-10; Albert Kesselring 1945-03-10 1945-05-08", """
1942-03-15 48.88 2.20 HQ Saint-Germain-en-Laye
1942-08-19 49.93 1.08 Dieppe raid defeated
1944-06-06 48.88 2.20 Normandy
1944-08-17 49.50 3.50 Retreat across the Seine
1944-09-15 50.40 7.60 HQ Ziegenberg/Koblenz area
1944-12-16 50.35 8.70 Adlerhorst; Ardennes offensive
1945-03-25 50.00 9.80 Rhine front collapses
1945-04-20 48.00 11.00 Southern Germany
1945-05-08 47.80 12.70 Surrender
"""),
F("army-norway", "Army of Norway / 20th Mountain Army", "X", "DEU", "army", "Nikolaus von Falkenhorst 1940-04-09 1944-12-18; Eduard Dietl 1942-01-14 1944-06-23; Lothar Rendulic 1944-06-28 1945-01-15; Franz Böhme 1945-01-15 1945-05-08", """
1940-04-09 59.91 10.75 Operation Weserübung: Oslo, Bergen, Trondheim, Narvik
1940-04-20 61.10 10.50 Drives up Gudbrandsdal and Østerdal
1940-05-03 63.43 10.40 Linked up at Trondheim; Namsos/Åndalsnes evacuated
1940-06-10 68.44 17.43 Narvik retaken after Allied evacuation; Norway surrenders
1941-06-29 69.40 31.00 Operation Silver Fox: drive on Murmansk
1941-09-20 69.30 31.50 Halted on the Litsa river
1942-06-01 66.50 25.70 20th Mountain Army HQ Rovaniemi (Lapland)
1943-06-01 68.00 28.00 Static front at Kandalaksha, Kestenga and Litsa
1944-09-15 66.50 25.70 Finland exits; Operation Birke withdrawal
1944-10-07 69.40 30.80 Petsamo-Kirkenes offensive
1944-10-25 69.73 30.05 Kirkenes lost
1944-11-15 69.65 18.95 Retreat to Lyngen line (Nordlicht)
1945-05-08 59.91 10.75 Surrenders in Norway
"""),
F("polish-armia-pomorze", "Polish Army Pomorze", "A", "POL", "army", "Władysław Bortnowski 1939-09-01 1939-09-21", """
1939-09-01 53.50 18.00 Defends the Polish Corridor
1939-09-03 53.20 18.30 Battle of Tuchola Forest; cut off
1939-09-08 52.70 19.00 Retreats to Toruń–Kutno
1939-09-09 52.15 19.80 Bzura counteroffensive with Army Poznań
1939-09-21 52.20 20.20 Destroyed in the Bzura pocket
""", src=S_39),
F("polish-armia-poznan", "Polish Army Poznań", "A", "POL", "army", "Tadeusz Kutrzeba 1939-09-01 1939-09-22", """
1939-09-01 52.40 17.00 Holds Greater Poland salient
1939-09-06 52.30 18.50 Withdraws east, bypassed
1939-09-09 52.15 19.70 Launches Bzura counteroffensive
1939-09-16 52.30 20.20 Encircled
1939-09-22 52.25 20.70 Remnants break into Warsaw
""", src=S_39),
F("polish-armia-lodz", "Polish Army Łódź", "A", "POL", "army", "Juliusz Rómmel 1939-09-01 1939-09-08", """
1939-09-01 51.30 18.70 Holds the Warta line
1939-09-04 51.40 19.00 Battle of the Warta
1939-09-06 51.60 19.50 Front broken; withdraws to Modlin and Warsaw
1939-09-08 52.40 20.70 Reaches Modlin
""", src=S_39),
F("polish-armia-krakow", "Polish Army Kraków", "A", "POL", "army", "Antoni Szylling 1939-09-01 1939-09-20", """
1939-09-01 50.30 19.00 Defends Silesia and Kraków
1939-09-02 50.25 19.15 Battle of Mokra / Silesian border battles
1939-09-06 50.06 19.94 Abandons Kraków
1939-09-12 50.60 21.90 Retreats behind the San
1939-09-20 50.55 23.00 Surrenders after the Battle of Tomaszów Lubelski
""", src=S_39),
F("polish-armia-modlin", "Polish Army Modlin", "A", "POL", "army", "Emil Krukowicz-Przedrzymirski 1939-09-01 1939-09-29", """
1939-09-01 53.10 20.50 Mława position
1939-09-03 53.10 20.38 Battle of Mława; front broken
1939-09-07 52.60 21.10 Withdraws to the Narew and Modlin
1939-09-29 52.44 20.70 Modlin fortress surrenders
""", src=S_39),
F("polish-armia-prusy", "Polish Army Prusy", "A", "POL", "army", "Stefan Dąb-Biernacki 1939-09-01 1939-09-10", """
1939-09-01 51.50 20.00 Reserve army around Piotrków
1939-09-05 51.40 19.70 Battle of Piotrków
1939-09-08 51.40 21.20 Shattered; crosses the Vistula
1939-09-10 51.40 21.90 Absorbed into other formations
""", src=S_39),
F("polish-armia-lublin", "Polish Army Lublin", "A", "POL", "army", "Tadeusz Piskor 1939-09-04 1939-09-20", """
1939-09-04 51.25 22.57 Formed to defend the Vistula-San line
1939-09-13 50.80 22.60 Withdraws south-east
1939-09-17 50.50 23.40 Battle of Tomaszów Lubelski
1939-09-20 50.45 23.42 Surrenders
""", src=S_39),
F("french-1st-army-1940", "French 1st Army (1940)", "A", "FRA", "army", "Georges Blanchard 1939-09-02 1940-05-25; René Prioux 1940-05-26 1940-05-29", """
1939-10-01 50.40 3.40 Deployed on the Belgian border (Valenciennes)
1940-05-10 50.40 4.00 Dyle Plan: moves into Belgium
1940-05-13 50.50 4.70 Gembloux gap (Battle of Gembloux, Hannut)
1940-05-17 50.40 3.70 Withdraws to the Escaut
1940-05-28 50.60 3.06 Encircled at Lille
1940-06-01 50.63 3.06 Lille garrison surrenders; part evacuated via Dunkirk
""", src=S_40),
F("french-7th-army-1940", "French 7th Army (1940)", "A", "FRA", "army", "Henri Giraud 1939-09-02 1940-05-15; Aubert Frère 1940-05-17 1940-06-25", """
1939-10-01 51.00 2.40 Reserve near Dunkirk
1940-05-11 51.55 4.60 Breda variant: rushes into the Netherlands
1940-05-14 51.30 4.40 Falls back to Antwerp
1940-05-20 49.85 2.30 Re-formed on the Somme
1940-06-05 49.90 2.30 Weygand Line on the Somme
1940-06-15 47.90 1.90 Retreats to the Loire
1940-06-25 45.80 1.30 Armistice
""", src=S_40),
F("french-9th-army-1940", "French 9th Army (1940)", "A", "FRA", "army", "André Corap 1939-09-02 1940-05-15; Henri Giraud 1940-05-15 1940-05-19", """
1940-05-10 50.00 4.70 Advances to the Meuse (Givet–Namur)
1940-05-13 50.26 4.91 Rommel crosses at Dinant
1940-05-15 49.95 4.40 Front collapses
1940-05-19 49.90 3.30 Destroyed; Giraud captured
""", src=S_40),
F("french-2nd-army-1940", "French 2nd Army (1940)", "A", "FRA", "army", "Charles Huntziger 1939-09-02 1940-06-10", """
1940-05-10 49.65 5.20 Holds Sedan sector
1940-05-13 49.70 4.94 Guderian crosses the Meuse at Sedan
1940-05-16 49.50 5.10 Stonne; holds south shoulder
1940-06-10 49.20 5.00 Argonne
1940-06-20 48.20 5.80 Retreat into Lorraine
1940-06-22 48.00 6.20 Surrenders in the Lorraine pocket
""", src=S_40),
F("bef-1940", "British Expeditionary Force", "A", "GBR", "army", "Lord Gort 1939-09-03 1940-06-01", """
1939-09-25 50.60 3.20 Deployed on the Franco-Belgian border (Lille)
1940-05-10 50.70 4.40 Advances to the Dyle (Louvain)
1940-05-16 50.80 3.80 Withdrawal to the Escaut
1940-05-21 50.30 2.78 Arras counter-attack
1940-05-26 51.00 2.60 Falls back on Dunkirk; Operation Dynamo
1940-06-04 51.03 2.37 Evacuation complete
""", src=S_40),
F("belgian-army-1940", "Belgian Army", "A", "BEL", "army", "King Leopold III 1940-05-10 1940-05-28", """
1940-05-10 50.95 5.70 Albert Canal; Eben-Emael falls
1940-05-12 51.00 4.70 KW line (Dyle)
1940-05-18 51.10 3.80 Withdraws to the Scheldt
1940-05-24 50.90 3.30 Battle of the Lys
1940-05-28 51.05 3.20 Capitulates
""", src=S_40),
F("dutch-army-1940", "Royal Netherlands Army", "A", "NLD", "army", "Henri Winkelman 1940-05-10 1940-05-15", """
1940-05-10 52.10 5.30 Grebbe line and Fortress Holland
1940-05-13 51.97 5.60 Grebbeberg falls
1940-05-14 51.92 4.48 Rotterdam bombed
1940-05-15 52.08 4.30 Capitulation
""", src=S_40),
F("norway-allied-1940", "Allied expeditionary forces, Norway", "A", "GBR", "corps", "Pierce Mackesy 1940-04-15 1940-05-13; Claude Auchinleck 1940-05-13 1940-06-08", """
1940-04-14 68.80 16.50 Landings at Harstad (Narvik)
1940-04-17 64.47 11.50 Namsos landings (Mauriceforce)
1940-04-20 61.10 10.40 Åndalsnes / Gudbrandsdal (Sickleforce)
1940-05-02 62.57 7.69 Southern Norway evacuated
1940-05-28 68.44 17.43 Narvik captured
1940-06-08 68.80 16.50 Evacuated
""", src=["Wikipedia, Norwegian campaign"]),
]
