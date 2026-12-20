# German field and panzer armies.
S = ["Tessin, Verbände und Truppen der deutschen Wehrmacht 1965-80", "Glantz & House, When Titans Clashed 1995", "Wikipedia"]


def F(id, n, cmd, st, parent=None, kind="army", c="DEU", side="X"):
    d = {"id": id, "n": n, "side": side, "c": c, "kind": kind, "cmd": cmd, "st": st, "src": S}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
F("de-1st-panzer-army", "1st Panzer Army (Panzer Group 1)", "Ewald von Kleist 1940-11-16 1942-11-21; Eberhard von Mackensen 1942-11-22 1943-10-29; Hans-Valentin Hube 1943-10-29 1944-04-21; Erhard Raus 1944-05-01 1944-08-15; Gotthard Heinrici 1944-08-16 1945-03-19; Walther Nehring 1945-03-22 1945-05-08", """
1941-06-22 50.70 24.00 Panzer Group 1 attacks towards Kiev
1941-06-26 50.40 25.20 Brody-Dubno tank battle
1941-07-10 50.25 28.65 Zhitomir
1941-08-08 48.75 30.20 Closes Uman pocket
1941-09-15 50.05 32.95 Meets Guderian at Lokhvytsia, closing Kiev pocket
1941-10-07 46.90 36.80 Sea of Azov encirclement
1941-11-21 47.22 39.72 Takes Rostov
1941-11-29 47.30 38.90 Forced out of Rostov to the Mius
1942-05-17 49.10 37.20 Strikes Izyum bulge (Fridericus)
1942-07-23 47.22 39.72 Retakes Rostov
1942-08-09 44.61 40.10 Maikop
1942-08-25 43.80 44.10 Mozdok on the Terek
1942-11-05 43.05 44.60 Halted before Ordzhonikidze
1943-01-10 44.04 43.06 Retreat from Caucasus via Rostov
1943-02-20 48.30 37.80 Donbas; Third Kharkov
1943-08-20 48.10 37.80 Donbas operation
1943-10-15 47.90 35.20 Zaporozhye bridgehead
1944-01-28 49.10 31.20 Korsun relief attempt
1944-03-25 48.68 26.58 Encircled at Kamenets-Podolsky (Hube's pocket)
1944-04-07 49.10 25.30 Breaks out at Buchach
1944-07-15 49.30 23.40 Carpathian foothills
1944-09-15 49.40 21.60 Dukla Pass battles
1945-01-20 49.80 18.80 Moravska Ostrava/Upper Silesia
1945-05-08 49.60 17.20 Surrenders in Moravia
""", parent="ag-south"),
F("de-2nd-panzer-army", "2nd Panzer Army (Panzer Group 2)", "Heinz Guderian 1940-11-16 1941-12-25; Rudolf Schmidt 1941-12-26 1943-04-10; Lothar Rendulic 1943-08-14 1944-06-24; Maximilian de Angelis 1944-07-18 1945-05-08", """
1941-06-22 52.10 23.70 Panzer Group 2 crosses the Bug near Brest
1941-06-28 53.70 27.00 Minsk pocket closed
1941-07-16 54.80 32.30 Smolensk
1941-08-20 53.20 32.20 Roslavl; turns south
1941-09-15 50.05 32.95 Closes Kiev pocket at Lokhvytsia
1941-10-03 52.97 36.07 Orel captured
1941-11-15 54.20 37.60 Drive on Tula
1941-12-10 53.80 37.20 Pushed back from Tula
1942-03-01 53.00 36.00 Orel salient
1943-07-12 53.10 35.80 Kutuzov offensive
1943-08-14 44.80 20.45 Transferred to Balkans (HQ Kragujevac/Belgrade)
1944-10-15 45.60 17.60 Withdraws to the Drava
1945-03-06 46.40 17.50 South of Lake Balaton (Spring Awakening)
1945-05-08 46.70 15.50 Surrenders in Styria
""", parent="ag-centre"),
F("de-3rd-panzer-army", "3rd Panzer Army (Panzer Group 3)", "Hermann Hoth 1940-11-16 1941-10-05; Georg-Hans Reinhardt 1941-10-05 1944-08-15; Erhard Raus 1944-08-16 1945-03-10; Hasso von Manteuffel 1945-03-10 1945-05-03", """
1941-06-22 54.40 23.40 Panzer Group 3 attacks from Suwałki
1941-06-24 54.69 25.28 Vilnius
1941-06-28 53.90 27.55 Minsk pocket
1941-07-09 55.19 30.20 Vitebsk
1941-07-16 55.00 32.30 Closes Smolensk pocket east of the city
1941-10-07 55.20 34.30 Vyazma pocket
1941-10-14 56.86 35.90 Kalinin
1941-11-28 56.33 37.50 Reaches Moscow-Volga Canal at Yakhroma
1941-12-15 56.20 35.40 Retreat west
1942-03-01 55.20 31.20 Vitebsk
1943-10-06 56.10 30.20 Nevel breached
1944-06-23 55.19 30.20 Bagration: Vitebsk encircled
1944-07-15 54.90 23.90 Kaunas
1944-10-05 55.70 21.40 Memel encircled
1945-01-15 54.70 21.40 East Prussia, Insterburg
1945-02-20 53.50 14.80 Moved to Pomerania/Stettin
1945-04-20 53.30 14.20 Oder north of Berlin
1945-05-03 53.70 11.60 Surrenders to Western Allies
"""),
F("de-4th-panzer-army", "4th Panzer Army (Panzer Group 4)", "Erich Hoepner 1941-02-15 1942-01-08; Richard Ruoff 1942-01-08 1942-06-01; Hermann Hoth 1942-06-01 1943-11-26; Erhard Raus 1943-11-26 1944-05-18; Josef Harpe 1944-05-18 1944-06-28; Walther Nehring 1944-06-28 1944-08-05; Hermann Balck 1944-08-05 1944-09-21; Fritz-Hubert Gräser 1944-09-21 1945-05-08", """
1941-06-22 55.10 22.00 Panzer Group 4 from Tilsit into Lithuania
1941-06-26 55.87 26.53 Daugavpils
1941-07-10 57.80 28.30 Pskov
1941-08-20 59.10 29.80 Luga; Leningrad approaches
1941-09-15 59.70 30.10 Krasnogvardeysk; ordered to Moscow
1941-10-10 54.90 35.40 Vyazma pocket
1941-11-25 56.00 36.80 Klin–Istra drive on Moscow
1942-01-10 55.40 35.20 Gzhatsk–Vyazma
1942-07-01 51.30 38.00 Case Blue toward Voronezh
1942-08-20 48.50 44.10 Approaches Stalingrad from the south
1942-11-23 47.90 43.40 Partly trapped; remnants south of the pocket
1942-12-12 47.60 43.20 Winter Storm relief toward Stalingrad
1943-03-10 49.99 36.23 Retakes Kharkov
1943-07-05 50.90 36.40 Citadel; Prokhorovka
1943-11-06 50.45 30.52 Kiev lost
1944-03-15 49.80 25.80 Tarnopol
1944-07-20 50.40 23.50 Lvov-Sandomierz
1944-09-15 50.50 21.60 Vistula
1945-01-15 50.90 19.10 Collapse in Vistula-Oder
1945-02-15 51.50 15.40 Neisse river, Lower Silesia
1945-04-16 51.50 14.60 Neisse; Spremberg
1945-05-08 50.80 14.10 Surrenders near Dresden/Bohemia
"""),
F("de-5th-panzer-army", "5th Panzer Army (Tunisia)", "Hans-Jürgen von Arnim 1942-12-08 1943-03-09; Gustav von Vaerst 1943-03-09 1943-05-09", """
1942-12-08 36.80 10.18 Formed in Tunisia
1943-02-14 35.20 9.20 Sidi Bou Zid / Kasserine
1943-02-26 36.70 9.40 Operation Ochsenkopf
1943-04-25 36.90 9.90 Longstop Hill; Bizerte-Tunis perimeter
1943-05-09 37.10 10.20 Surrenders at Bizerte
"""),
F("de-5th-panzer-army-1944", "5th Panzer Army (1944-45)", "Leo Geyr von Schweppenburg 1944-01-24 1944-07-05; Heinrich Eberbach 1944-07-05 1944-08-09; Josef Dietrich 1944-08-09 1944-09-09; Hasso von Manteuffel 1944-09-10 1945-03-08; Josef Harpe 1945-03-09 1945-04-17", """
1944-01-24 49.40 1.10 Re-formed as Panzer Group West
1944-06-10 49.15 -0.40 Caen front
1944-07-18 49.10 -0.25 Goodwood
1944-08-18 48.85 -0.10 Falaise gap
1944-09-18 48.70 6.40 Lorraine: Arracourt
1944-12-16 50.25 6.10 Ardennes; Bastogne
1945-02-20 50.90 6.40 Roer river
1945-04-17 51.40 7.20 Ruhr pocket; surrenders
"""),
F("de-6th-ss-panzer-army", "6th (SS) Panzer Army", "Josef Dietrich 1944-09-14 1945-05-08", """
1944-09-14 52.30 8.00 Formed in Westphalia
1944-12-16 50.40 6.30 Ardennes northern attack (Elsenborn)
1945-01-15 50.60 7.40 Withdrawn
1945-03-06 47.05 18.30 Spring Awakening at Lake Balaton
1945-03-25 47.40 16.70 Retreat into Austria
1945-04-13 48.21 16.37 Vienna
1945-05-08 48.00 14.70 Surrenders to Americans
"""),
F("de-panzer-army-africa", "Afrika Korps / Panzer Army Africa", "Erwin Rommel 1941-02-12 1943-03-09; Georg Stumme 1942-09-22 1942-10-24; Giovanni Messe 1943-02-23 1943-05-13", """
1941-02-14 32.90 13.18 First troops land at Tripoli
1941-03-31 30.75 19.20 Mersa Brega; first offensive
1941-04-11 32.08 23.96 Tobruk besieged
1941-05-15 31.60 25.10 Halfaya Pass (Brevity)
1941-06-15 31.60 25.10 Battleaxe repulsed
1941-11-18 31.80 24.60 Crusader; Sidi Rezegh
1941-12-31 30.70 20.20 Withdrawal to El Agheila
1942-01-21 30.75 19.50 Second offensive
1942-02-06 32.60 23.00 Gazala line
1942-05-26 32.00 23.40 Gazala battle
1942-06-21 32.08 23.96 Tobruk taken
1942-07-01 30.83 28.95 First El Alamein
1942-08-30 30.70 28.95 Alam el Halfa
1942-10-23 30.83 28.95 Second El Alamein
1942-11-13 32.08 23.96 Retreat; Tobruk abandoned
1942-12-15 30.40 19.00 El Agheila
1943-01-23 32.90 13.18 Tripoli abandoned
1943-02-20 35.20 8.70 Kasserine Pass
1943-03-06 33.50 10.40 Medenine; renamed 1st Italian Army
1943-03-27 33.80 10.00 Mareth line lost
1943-04-12 36.10 10.30 Enfidaville
1943-05-13 36.90 10.80 Surrenders at Cape Bon
""", side="X"),
F("de-army-high-command-africa", "Army Group Africa", "Erwin Rommel 1943-02-23 1943-03-09; Hans-Jürgen von Arnim 1943-03-09 1943-05-12", """
1943-02-23 36.80 10.18 Formed in Tunisia
1943-03-20 35.50 10.00 Mareth and Gafsa
1943-04-22 36.70 10.00 Final Allied offensive
1943-05-12 36.90 10.80 Surrenders (Arnim captured)
"""),
F("de-2nd-army", "2nd Army", "Maximilian von Weichs 1940-10-20 1942-07-13; Hans von Salmuth 1942-07-15 1943-02-03; Walter Weiss 1943-02-04 1945-03-12; Dietrich von Saucken 1945-03-12 1945-05-08", """
1941-04-06 46.50 15.50 Invasion of Yugoslavia from Austria
1941-04-12 45.81 15.98 Zagreb
1941-04-17 43.85 18.40 Sarajevo; Yugoslav surrender
1941-07-10 52.40 26.00 Pripet marshes, behind Army Group Centre
1941-08-25 52.40 31.00 Gomel
1941-10-06 53.25 34.37 Bryansk pocket
1942-01-20 51.70 36.20 Kursk
1942-07-07 51.66 39.20 Voronezh
1943-01-25 51.40 37.50 Voronezh-Kastornoye pocket
1943-03-10 51.70 35.60 West face of Kursk salient
1943-10-01 52.40 31.00 Gomel
1944-03-01 52.10 26.10 Pinsk and Pripet marshes
1944-07-20 52.10 23.70 Brest pocket
1944-09-01 52.60 21.60 Narew
1945-01-20 53.80 19.00 Driven into West Prussia
1945-03-28 54.35 18.65 Danzig and Gdynia lost
1945-05-08 54.35 18.90 Surrenders on the Vistula spit and Hel
"""),
F("de-4th-army", "4th Army", "Günther von Kluge 1939-09-01 1941-12-18; Ludwig Kübler 1941-12-19 1942-01-20; Gotthard Heinrici 1942-01-20 1944-06-04; Kurt von Tippelskirch 1944-06-05 1944-07-18; Friedrich Hossbach 1944-07-19 1945-01-29; Friedrich-Wilhelm Müller 1945-01-29 1945-04-27", """
1939-09-01 53.50 17.50 Corridor (Poland)
1940-05-10 50.50 5.80 Ardennes; Rommel's 7th Panzer
1940-05-21 50.30 2.70 Arras
1940-06-10 49.40 1.10 Seine crossing at Rouen
1940-06-20 47.20 -1.50 Loire, Nantes
1941-06-22 52.20 23.70 Brest-Litovsk fortress
1941-07-15 53.90 30.30 Mogilev
1941-10-05 54.80 34.20 Typhoon: Yukhnov
1941-12-01 55.40 36.70 Naro-Fominsk
1942-02-01 54.60 35.30 Yukhnov–Spas-Demensk
1943-03-25 54.40 32.80 Smolensk-Roslavl
1943-10-01 54.10 30.50 Orsha–Mogilev
1944-06-28 53.90 29.30 Trapped east of Minsk
1944-07-25 54.10 22.30 Rebuilt on East Prussian frontier
1945-01-20 54.10 20.50 Heilsberg
1945-03-29 54.60 19.90 Heiligenbeil pocket
"""),
F("de-6th-army", "6th Army", "Walther von Reichenau 1939-10-10 1941-12-29; Friedrich Paulus 1942-01-05 1943-01-31; Karl-Adolf Hollidt 1943-03-05 1944-04-08; Maximilian de Angelis 1944-04-08 1944-07-17; Maximilian Fretter-Pico 1944-07-17 1944-12-23; Hermann Balck 1944-12-23 1945-05-08", """
1940-05-10 51.00 5.50 Belgium: Liège, Brussels
1940-05-28 51.05 3.70 Belgian surrender
1940-06-10 49.30 2.20 Oise; Paris flank
1941-06-22 50.60 24.10 Barbarossa (south)
1941-09-19 50.45 30.52 Kiev
1941-10-24 49.99 36.23 Kharkov
1942-05-20 49.30 36.80 Second Kharkov
1942-07-20 49.00 41.00 Drive to the Don bend
1942-08-23 48.80 44.50 Reaches the Volga north of Stalingrad
1942-09-15 48.71 44.51 Battle of Stalingrad
1942-11-23 48.70 44.30 Encircled
1943-01-31 48.71 44.51 Paulus surrenders
1943-03-05 47.80 39.00 Re-formed on the Mius (ex Armee-Abteilung Hollidt)
1943-08-25 47.20 38.50 Mius front collapses
1943-10-20 47.30 35.10 Melitopol
1944-02-10 47.60 34.40 Nikopol bridgehead lost
1944-04-08 46.48 30.73 Odessa
1944-08-25 46.80 28.40 Destroyed again at Kishinev
1944-11-01 47.30 21.00 Re-formed in Hungary
1945-03-06 47.10 18.40 Balaton
1945-05-08 47.20 15.00 Surrenders in Austria
"""),
F("de-9th-army", "9th Army", "Adolf Strauss 1940-05-15 1942-01-15; Walter Model 1942-01-16 1943-11-04; Hans Jordan 1943-11-04 1944-06-27; Nikolaus von Vormann 1944-06-27 1944-09-21; Smilo von Lüttwitz 1944-09-21 1945-01-20; Theodor Busse 1945-01-21 1945-05-08", """
1940-06-05 49.40 3.20 Aisne
1941-06-22 53.10 23.10 Barbarossa from Suwałki area
1941-07-10 55.00 28.50 Polotsk-Vitebsk
1941-10-14 56.86 35.90 Kalinin
1942-01-20 56.25 34.30 Rzhev salient
1942-11-25 55.90 34.20 Defeats Mars
1943-03-10 54.90 32.20 Büffel withdrawal
1943-07-05 52.40 36.20 Kursk northern face (Ponyri)
1943-08-15 53.20 34.40 Bryansk
1943-11-15 52.40 31.00 Gomel
1944-06-27 53.15 29.20 Bobruisk pocket
1944-08-01 52.25 21.00 Warsaw; Radzymin tank battle
1944-08-15 52.23 21.01 Suppresses the Warsaw Uprising
1945-01-17 52.20 21.00 Warsaw lost
1945-02-15 52.40 14.60 Oder front, Küstrin
1945-04-16 52.55 14.40 Seelow Heights
1945-04-26 52.15 13.90 Encircled at Halbe
1945-05-01 52.20 12.50 Breaks through to the Elbe
"""),
F("de-11th-army", "11th Army", "Eugen von Schobert 1941-06-22 1941-09-12; Erich von Manstein 1941-09-17 1942-11-21", """
1941-06-22 47.20 27.60 Romania; Operation München
1941-07-20 47.00 28.80 Bessarabia
1941-08-20 46.70 32.60 Kherson; lower Dnieper
1941-09-25 46.15 33.70 Perekop isthmus
1941-11-01 45.00 34.10 Crimea overrun
1941-12-17 44.60 33.50 First assault on Sevastopol
1942-01-15 45.10 35.40 Feodosia counterattack
1942-05-08 45.36 36.47 Bustard Hunt, Kerch
1942-07-04 44.60 33.50 Sevastopol taken
1942-09-01 59.40 30.90 Transferred to Leningrad (Nordlicht)
1942-11-21 56.30 30.50 Staff becomes Army Group Don
"""),
F("ag-don", "Army Group Don", "Erich von Manstein 1942-11-27 1943-02-14", """
1942-11-27 48.00 41.00 Formed at Novocherkassk to relieve Stalingrad
1942-12-12 47.60 43.20 Winter Storm
1942-12-24 47.50 41.50 Relief abandoned; Little Saturn
1943-01-25 47.40 40.10 Holds Rostov corridor
1943-02-14 47.85 35.10 Becomes Army Group South (Zaporozhye)
"""),
F("de-16th-army", "16th Army", "Ernst Busch 1939-10-26 1943-10-11; Christian Hansen 1943-10-12 1944-07-30; Paul Laux 1944-07-30 1944-09-02; Carl Hilpert 1944-09-03 1945-03-10", """
1940-05-10 49.90 6.30 Luxembourg; protects Ardennes flank
1940-06-15 49.10 6.20 Verdun–Metz
1941-06-22 55.00 22.50 Barbarossa (Army Group North)
1941-07-20 57.30 29.30 Kholm-Staraya Russa
1941-09-01 57.99 31.35 Staraya Russa, Lake Ilmen
1942-02-08 57.15 32.40 II Corps encircled at Demyansk
1942-05-01 57.17 31.80 Kholm and Demyansk relieved
1943-03-01 57.90 31.30 Demyansk evacuated
1943-10-06 56.00 29.90 Nevel
1944-02-25 57.00 28.80 Panther line
1944-07-15 56.50 26.50 Latvia
1944-10-10 56.80 22.30 Courland
1945-05-09 56.80 22.30 Surrenders
"""),
F("de-18th-army", "18th Army", "Georg von Küchler 1939-11-05 1942-01-16; Georg Lindemann 1942-01-16 1944-03-29; Herbert Loch 1944-03-29 1944-09-02; Ehrenfried Boege 1944-09-05 1945-05-08", """
1940-05-10 51.80 5.90 Invasion of the Netherlands
1940-05-28 51.03 2.37 Dunkirk
1940-06-14 48.86 2.35 Enters Paris
1941-06-22 55.70 21.20 Barbarossa into Latvia
1941-07-01 56.95 24.10 Riga
1941-08-28 59.44 24.75 Tallinn
1941-09-25 59.80 30.20 Siege of Leningrad
1942-06-25 59.10 31.70 Liubań pocket (Vlasov) destroyed
1943-01-18 59.85 31.20 Sinyavino; Iskra
1944-01-20 59.00 29.80 Driven from Leningrad
1944-02-15 59.38 28.20 Narva
1944-09-20 57.50 25.00 Estonia evacuated (Aster)
1944-10-15 56.70 22.00 Courland
1945-05-09 56.80 21.80 Surrenders in Courland
"""),
F("de-17th-army", "17th Army", "Carl-Heinrich von Stülpnagel 1940-12-15 1941-10-04; Hermann Hoth 1941-10-05 1942-04-20; Richard Ruoff 1942-06-01 1943-06-24; Erwin Jaenecke 1943-06-25 1944-05-01; Karl Allmendinger 1944-05-01 1944-07-25; Friedrich Schulz 1944-07-25 1945-03-30; Wilhelm Hasse 1945-03-30 1945-05-08", """
1941-06-22 50.30 23.60 Barbarossa from southern Poland
1941-07-01 49.84 24.03 Lviv
1941-08-05 48.75 30.20 Uman
1941-10-25 49.10 37.00 Donets basin
1942-07-25 47.22 39.72 Rostov
1942-09-10 44.72 37.77 Novorossiysk
1942-11-01 44.40 39.00 Tuapse offensive halted
1943-02-15 45.20 38.00 Kuban bridgehead
1943-10-09 45.30 36.60 Evacuated to Crimea
1944-04-08 45.50 34.00 Crimea offensive
1944-05-12 44.60 33.50 Sevastopol; destroyed at Chersonese
1944-08-01 49.60 21.90 Re-formed in southern Poland
1945-02-01 50.60 17.80 Silesia
1945-05-08 50.40 16.30 Surrenders in Sudetenland
"""),
F("de-7th-army", "7th Army", "Friedrich Dollmann 1939-08-25 1944-06-28; Paul Hausser 1944-06-29 1944-08-20; Heinrich Eberbach 1944-08-21 1944-08-30; Erich Brandenberger 1944-09-03 1945-02-20; Hans Felber 1945-02-20 1945-03-26; Hans von Obstfelder 1945-03-26 1945-05-08", """
1940-06-15 48.10 7.60 Crosses the Upper Rhine (Kleiner Bär)
1940-06-22 48.00 6.90 Vosges
1941-06-01 48.10 -1.70 Brittany occupation (HQ Le Mans)
1944-06-06 49.30 -1.00 Normandy, Cotentin
1944-06-26 49.63 -1.62 Cherbourg lost
1944-07-25 49.10 -1.10 Cobra breaks front at Saint-Lô
1944-08-07 48.70 -0.90 Mortain counterattack
1944-08-20 48.85 -0.10 Falaise pocket
1944-09-15 50.20 6.30 West Wall, Eifel
1944-12-16 49.90 6.20 Ardennes southern flank
1945-03-10 50.00 7.20 Eifel overrun
1945-04-10 50.60 10.40 Thuringia
1945-05-08 50.10 12.50 Surrenders near Czech border
"""),
F("de-15th-army", "15th Army", "Curt Haase 1941-01-15 1942-11-20; Hans von Salmuth 1943-08-01 1944-08-23; Gustav-Adolf von Zangen 1944-08-23 1945-04-18", """
1941-03-01 50.30 2.20 Channel coast occupation
1943-08-01 50.69 3.17 HQ Tourcoing; Pas-de-Calais
1944-06-06 50.95 1.85 Held for expected Calais landing
1944-09-04 51.40 3.60 Escapes across the Scheldt
1944-10-31 51.45 3.60 Battle of the Scheldt
1945-01-20 50.80 6.30 Roer
1945-03-05 50.90 6.95 Cologne
1945-04-18 50.90 7.70 Ruhr pocket surrender
"""),
F("de-1st-parachute-army", "1st Parachute Army", "Kurt Student 1944-09-04 1944-10-31; Alfred Schlemm 1944-11-01 1945-03-20; Günther Blumentritt 1945-03-28 1945-04-10", """
1944-09-04 51.40 5.40 Formed to plug the gap in Holland
1944-09-17 51.60 5.40 Market Garden corridor
1944-11-20 51.50 6.00 Maas
1945-02-08 51.75 6.10 Reichswald
1945-03-10 51.65 6.60 Wesel bridgehead
1945-03-24 51.65 6.60 Rhine crossing
1945-04-20 52.80 8.80 North German plain; Bremen
1945-05-04 53.50 9.00 Surrenders
"""),
F("de-10th-army", "10th Army (1939)", "Walter von Reichenau 1939-08-15 1939-10-10", """
1939-09-01 51.00 18.70 Poland: main thrust from Silesia
1939-09-08 52.10 20.80 Reaches Warsaw outskirts
1939-09-18 52.20 20.10 Bzura
"""),
F("de-10th-army-1943", "10th Army (Italy 1943-45)", "Heinrich von Vietinghoff 1943-08-22 1944-10-23; Traugott Herr 1945-02-15 1945-05-02", """
1943-08-22 40.70 15.30 Formed in southern Italy
1943-09-09 40.50 14.95 Salerno counterattack
1943-10-12 41.10 14.20 Volturno line
1943-12-15 41.40 13.90 Bernhardt Line
1944-01-17 41.49 13.81 Gustav Line, Cassino
1944-05-18 41.49 13.81 Cassino lost
1944-06-04 41.90 12.50 Rome abandoned
1944-07-20 43.60 13.20 Adriatic front
1944-09-15 43.95 12.70 Gothic Line, Rimini
1944-12-20 44.20 12.10 Romagna
1945-04-15 44.60 11.80 Argenta Gap
1945-05-02 45.90 12.40 Surrenders
"""),
F("de-14th-army", "14th Army (1939)", "Wilhelm List 1939-08-26 1939-10-13", """
1939-09-01 49.60 19.80 Poland from Slovakia
1939-09-06 50.06 19.94 Kraków
1939-09-14 49.84 24.03 Lwów siege
"""),
F("de-14th-army-1943", "14th Army (Italy 1943-45)", "Eberhard von Mackensen 1943-11-21 1944-06-05; Joachim Lemelsen 1944-06-05 1945-02-15", """
1943-11-21 45.40 10.90 Formed in northern Italy
1944-02-16 41.50 12.65 Anzio counteroffensive
1944-05-25 41.70 12.80 Breakout at Anzio
1944-07-05 43.30 11.00 Arezzo–Siena
1944-09-15 44.10 11.25 Futa pass
1944-12-26 44.10 10.50 Serchio
1945-04-20 44.50 11.00 Po valley collapse
1945-05-02 45.80 10.90 Surrenders
"""),
F("de-12th-army", "12th Army (1939-42)", "Wilhelm List 1939-10-13 1941-10-15; Walter Kuntze 1941-10-29 1942-08-08; Alexander Löhr 1942-08-08 1942-12-31", """
1940-05-10 50.00 6.00 Ardennes behind Kleist
1940-06-10 49.10 4.00 Champagne
1941-04-06 41.80 23.10 Invasion of Greece and Yugoslavia from Bulgaria
1941-04-09 40.64 22.94 Salonika
1941-04-27 37.98 23.73 Athens
1941-06-01 37.98 23.73 Occupation of Greece (Wehrmacht Commander South-East)
1942-12-31 40.64 22.94 HQ Salonika; upgraded to Army Group E on 1 January 1943
"""),
F("de-12th-army-1945", "12th Army (1945)", "Walther Wenck 1945-04-10 1945-05-07", """
1945-04-10 52.10 11.70 Re-formed on the Elbe
1945-04-28 52.30 12.90 Relief attack toward Berlin and Potsdam
1945-05-01 52.20 12.60 Holds corridor for 9th Army
1945-05-07 52.60 12.00 Surrenders to Americans at Tangermünde
"""),
F("de-8th-army", "8th Army (1939)", "Johannes Blaskowitz 1939-09-01 1939-10-20", """
1939-09-01 51.40 17.90 Poland: Kalisz–Łódź
1939-09-14 52.20 19.50 Bzura
"""),
F("de-8th-army-1943", "8th Army (1943-45)", "Otto Wöhler 1943-08-22 1944-12-22; Hans Kreysing 1944-12-28 1945-05-08", """
1943-08-22 49.99 36.23 Ex Armee-Abteilung Kempf; Kharkov
1943-10-01 49.00 32.00 Dnieper bend
1944-02-17 49.30 31.40 Korsun–Cherkassy
1944-04-10 47.40 27.00 Romania
1944-08-25 46.80 25.50 Carpathians
1944-10-15 47.50 21.60 Debrecen tank battle
1944-12-15 48.10 19.30 North Hungary/Slovakia
1945-04-20 48.70 16.60 Moravia
1945-05-08 48.20 14.20 Surrenders in Austria
"""),
F("de-panzer-group-west", "Panzer Group Kleist (1940)", "Ewald von Kleist 1940-03-01 1940-06-25", """
1940-05-10 49.90 6.30 Ardennes
1940-05-13 49.70 4.94 Sedan
1940-05-20 50.10 1.80 Abbeville; Channel reached
1940-05-24 50.95 2.10 Halt order at Aa canal
1940-06-09 49.40 3.30 Champagne
1940-06-20 46.10 4.80 Lyon
""", kind="corps"),
F("de-armee-abteilung-kempf", "Army Detachment Kempf", "Werner Kempf 1943-02-01 1943-08-16", """
1943-02-01 50.30 36.90 Kharkov
1943-03-14 49.99 36.23 Retakes Kharkov
1943-07-05 50.50 36.80 Kursk: right flank on the Donets
1943-08-16 49.90 36.30 Becomes 8th Army
""", kind="corps"),
F("de-army-ostpreussen", "Army East Prussia", "Dietrich von Saucken 1945-04-07 1945-05-09", """
1945-04-07 54.65 19.60 Formed from 2nd Army remnants, Vistula delta & Samland
1945-04-26 54.65 19.90 Pillau lost
1945-05-09 54.40 18.90 Surrenders on Hel/Vistula spit
"""),
]
