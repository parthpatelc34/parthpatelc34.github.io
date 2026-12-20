# Corps and divisions with famous moves: Europe, Mediterranean, North Africa.
S_DE = ["Tessin, Verbände und Truppen der deutschen Wehrmacht und Waffen-SS", "Frieser, The Blitzkrieg Legend 2005", "Wikipedia (division articles)"]
S_DA = ["Jentz, Panzertruppen 1996", "Playfair, The Mediterranean and Middle East (UK official history)", "Wikipedia"]
S_EF = ["Glantz & House, When Titans Clashed 1995", "Glantz, Atlas and survey of the Eastern Front", "Wikipedia"]
S_NW = ["Ellis, Victory in the West (UK official history)", "US Army in WWII (Green Books)", "Stanton, Order of Battle U.S. Army WWII 1984", "Wikipedia"]
S_US = ["Stanton, Order of Battle U.S. Army WWII 1984", "US Army in WWII (Green Books)", "Wikipedia"]
S_UK = ["Joslen, Orders of Battle UK 1960", "Ellis, Victory in the West", "Playfair, Mediterranean and Middle East", "Wikipedia"]
S_IT = ["US Army in WWII: Salerno to Cassino / Cassino to the Alps", "Molony, The Mediterranean and Middle East vols V-VI", "Wikipedia"]
S_CA = ["Stacey, The Victory Campaign (Canadian official history)", "Nicholson, The Canadians in Italy", "Wikipedia"]
S_SU = ["Glantz & House, When Titans Clashed 1995", "Glantz, Colossus Reborn 2005", "Wikipedia"]


def F(id, n, side, c, kind, cmd, st, parent=None, src=None):
    if "Division" in n or "division" in id:
        kind = "division"
    d = {"id": id, "n": n, "side": side, "c": c, "kind": kind, "cmd": cmd, "st": st, "src": src or S_DE}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
# ---------------- German, 1939-41 ----------------
F("de-xix-panzer-corps-1940", "XIX Panzer Corps (Guderian, 1940)", "X", "DEU", "corps", "Heinz Guderian 1939-07-01 1940-06-01", """
1939-09-01 53.70 17.60 Polish campaign: attacks across the Corridor from Pomerania
1939-09-05 53.35 18.40 Corridor cut at the Vistula; Tuchola forest battle won
1939-09-09 53.50 21.00 Transferred to East Prussia; drives south behind Warsaw
1939-09-14 52.40 23.00 Thrust down the Bug toward Brest
1939-09-17 52.08 23.65 Brest-Litovsk citadel taken; meets Soviets
1940-05-10 49.75 6.30 Fall Gelb: crosses Luxembourg into the Ardennes
1940-05-12 49.70 4.95 Reaches the Meuse at Sedan
1940-05-13 49.70 4.94 Meuse crossing at Sedan
1940-05-15 49.70 4.60 Breakout west; Stonne battle on the flank
1940-05-17 49.80 3.70 Montcornet; halt-order dispute with Kleist
1940-05-20 50.10 1.83 2nd Panzer reaches the Channel at Abbeville
1940-05-23 50.73 1.62 Boulogne invested; 10th Panzer at Calais
1940-05-24 50.95 2.10 Halt order on the Aa canal before Dunkirk
1940-06-01 49.50 4.40 Renamed Panzer Group Guderian for Fall Rot
""", parent="ag-a"),
F("de-panzergruppe-guderian-1940", "Panzer Group Guderian (Fall Rot)", "X", "DEU", "corps", "Heinz Guderian 1940-06-01 1940-11-16", """
1940-06-09 49.50 4.40 Attacks across the Aisne near Rethel
1940-06-11 49.10 4.40 Breakthrough in Champagne
1940-06-13 48.95 4.36 Châlons-sur-Marne
1940-06-15 47.90 5.33 Langres reached
1940-06-17 46.95 6.33 Pontarlier on the Swiss frontier: Maginot Line cut off
1940-06-22 47.60 6.80 Belfort area; French armies in Alsace-Lorraine surrender
""", parent="ag-a"),
F("de-7th-panzer-division-1940", "7th Panzer Division (Rommel, 1940)", "X", "DEU", "corps", "Erwin Rommel 1940-02-15 1941-02-14", """
1940-05-10 50.30 6.15 Crosses Belgian frontier through the Ardennes
1940-05-13 50.26 4.91 Meuse crossing at Houx/Dinant
1940-05-15 50.20 4.55 Philippeville; French 1st Armoured Division smashed
1940-05-17 50.10 3.95 Night drive through Maginot extension to Avesnes and Landrecies
1940-05-21 50.29 2.78 Arras counterattack by British; halts the division
1940-05-27 50.55 2.90 Lille encirclement
1940-06-05 49.95 1.80 Breaks the Somme line
1940-06-10 49.87 0.40 Reaches the Channel near Fécamp
1940-06-12 49.85 0.63 St-Valéry-en-Caux: 51st Highland Division surrenders
1940-06-19 49.64 -1.62 Cherbourg surrenders to Rommel
""", parent="ag-a"),
F("de-panzergruppe-2-1941", "Panzer Group 2 (Guderian, 1941)", "X", "DEU", "corps", "Heinz Guderian 1940-11-16 1941-12-25", """
1941-06-22 52.08 23.65 Barbarossa: crosses the Bug either side of Brest
1941-06-28 53.13 26.00 Baranovichi; Białystok-Minsk pocket closing
1941-07-04 53.15 29.22 Bobruisk; across the Berezina
1941-07-10 53.90 30.33 Dnieper crossed near Mogilev
1941-07-16 54.78 32.05 Smolensk taken (29th Motorized)
1941-08-01 53.60 32.80 Roslavl pocket
1941-08-25 52.50 33.00 Turns south toward Ukraine
1941-09-14 50.73 33.47 Meets Kleist at Lokhvitsa: Kiev pocket closed
1941-09-30 52.30 34.20 Operation Typhoon begins from Glukhov
1941-10-03 52.97 36.07 Orel taken in a coup de main
1941-10-25 53.50 36.50 Mtsensk; stopped by Katukov's tanks
1941-11-25 54.20 37.62 Tula outflanked
1941-12-05 54.00 38.30 Soviet counteroffensive; retreat begins
""", parent="ag-centre"),
F("de-panzergruppe-3-1941", "Panzer Group 3 (Hoth, 1941)", "X", "DEU", "corps", "Hermann Hoth 1940-11-16 1941-10-05; Georg-Hans Reinhardt 1941-10-05 1942-01-01", """
1941-06-22 54.40 23.40 Barbarossa: crosses the Niemen from Suwałki
1941-06-24 54.68 25.28 Vilnius taken
1941-06-28 53.90 27.57 Minsk entered; meets Guderian
1941-07-09 55.19 30.20 Vitebsk
1941-07-16 55.60 31.20 Demidov / Velizh; Smolensk pocket's north arm
1941-10-02 55.20 33.00 Typhoon: Vyazma pocket closed
1941-10-14 56.86 35.90 Kalinin taken
1941-11-28 56.35 37.50 Yakhroma bridgehead on the Moscow–Volga canal
1941-12-06 56.20 36.00 Soviet counteroffensive pushes it back
""", parent="ag-centre"),
F("de-panzergruppe-1-1941", "Panzer Group 1 (Kleist, 1941)", "X", "DEU", "corps", "Ewald von Kleist 1940-11-16 1941-10-25", """
1941-06-22 50.60 24.00 Barbarossa: attacks from Lublin area
1941-06-26 50.40 25.70 Dubno–Brody tank battle
1941-07-07 50.25 28.66 Zhitomir
1941-07-11 50.40 30.10 Outskirts of Kiev (Irpen)
1941-08-07 48.75 30.22 Uman pocket closed
1941-08-25 48.45 35.04 Dnepropetrovsk bridgehead
1941-09-14 50.73 33.47 Meets Guderian at Lokhvitsa
1941-10-07 46.75 36.80 Sea of Azov encirclement (Chernigovka)
1941-10-25 47.22 39.70 Renamed 1st Panzer Army; drives on Rostov
""", parent="ag-south"),
F("de-panzergruppe-4-1941", "Panzer Group 4 (Hoepner, 1941)", "X", "DEU", "corps", "Erich Hoepner 1941-02-15 1942-01-01", """
1941-06-22 55.10 21.90 Barbarossa: attacks from East Prussia into Lithuania
1941-06-26 55.87 26.53 Manstein's LVI Corps seizes Daugavpils bridges
1941-07-04 57.82 28.33 Pskov / Ostrov; Stalin Line breached
1941-07-15 58.20 30.00 Soltsy counterattack against LVI Corps
1941-08-15 59.10 29.80 Luga line broken
1941-09-08 59.80 30.40 Leningrad isolated; to Army Group Centre
1941-10-02 54.80 34.50 Typhoon: Vyazma pocket from the south
1941-10-18 55.50 36.00 Mozhaisk line
1941-12-02 55.90 37.20 Krasnaya Polyana–Khimki, nearest approach to Moscow
""", parent="ag-north"),
F("de-lvi-panzer-corps-1941", "LVI Panzer Corps (Manstein, 1941)", "X", "DEU", "corps", "Erich von Manstein 1941-02-15 1941-09-12", """
1941-06-22 55.10 22.10 Attacks from Tilsit area
1941-06-24 55.40 23.90 Ariogala bridge
1941-06-26 55.87 26.53 8th Panzer seizes Dvina bridges at Daugavpils
1941-07-02 56.30 27.40 Rezekne; waits for infantry
1941-07-14 58.20 30.10 Cut off near Soltsy by Soviet counterattack
1941-08-18 57.90 31.80 Staraya Russa relief battle
1941-09-12 57.80 31.40 Manstein leaves for 11th Army
""", parent="ag-north"),
F("de-dak-corps", "Deutsches Afrikakorps", "X", "DEU", "corps", "Erwin Rommel 1941-02-14 1941-08-15; Ludwig Crüwell 1941-09-01 1942-05-29; Walther Nehring 1942-05-29 1942-08-31; Wilhelm von Thoma 1942-09-17 1942-11-04; Gustav Fehn 1942-11-05 1943-01-15; Hans Cramer 1943-03-05 1943-05-13", """
1941-02-14 32.90 13.18 First troops land at Tripoli
1941-03-31 30.20 19.60 Mersa Brega attack
1941-04-04 32.10 20.06 Benghazi falls
1941-04-11 32.08 23.95 Tobruk invested
1941-04-26 31.55 25.15 Sollum and Halfaya Pass
1941-06-15 31.60 25.10 Battleaxe repulsed
1941-11-23 31.73 24.85 Sidi Rezegh 'Totensonntag'
1941-12-24 30.20 19.80 Crusader: retreat to Agedabia/El Agheila
1942-01-29 32.10 20.06 Benghazi retaken
1942-05-27 31.70 23.30 Gazala: sweep round Bir Hakeim
1942-06-21 32.08 23.95 Tobruk captured
1942-07-01 30.85 28.95 First Alamein
1942-08-31 30.70 28.80 Alam Halfa
1942-10-23 30.85 28.90 Second Alamein
1942-11-13 32.08 23.95 Tobruk abandoned in retreat
1943-01-23 32.90 13.18 Tripoli abandoned
1943-02-19 35.25 8.70 Kasserine Pass
1943-03-06 33.55 10.70 Medenine
1943-05-12 36.85 10.95 Surrender at Cap Bon
""", parent="de-panzer-army-africa", src=S_DA),
F("de-15th-panzer-division", "15th Panzer Division", "X", "DEU", "corps", "Heinrich von Prittwitz 1941-03-22 1941-04-10; Walter Neumann-Silkow 1941-06-16 1941-12-06; Gustav von Vaerst 1941-12-09 1942-05-28; Heinz von Randow 1942-07-15 1942-08-25; Willibald Borowietz 1942-11-10 1943-05-13", """
1941-04-25 31.75 25.05 Arrives at Sollum front
1941-06-15 31.60 25.10 Halfaya; defeats Battleaxe
1941-11-23 31.73 24.85 Sidi Rezegh
1942-05-27 31.60 23.50 Gazala: hooks round Bir Hakeim
1942-06-05 31.75 23.20 The Cauldron
1942-06-21 32.08 23.95 Tobruk
1942-07-01 30.85 28.95 First Alamein
1942-10-26 30.86 28.95 Kidney Ridge counterattacks
1942-11-04 30.85 29.00 Broken at Alamein
1943-02-14 34.40 9.60 Retreat into Tunisia
1943-03-06 33.55 10.70 Medenine
1943-05-13 36.80 10.70 Surrenders in Tunisia
""", parent="de-dak-corps", src=S_DA),
F("de-21st-panzer-division", "21st Panzer Division", "X", "DEU", "corps", "Johann von Ravenstein 1941-08-01 1941-11-29; Georg von Bismarck 1942-02-11 1942-08-31; Heinz von Randow 1942-09-18 1942-12-21; Hans-Georg Hildebrandt 1943-01-01 1943-04-25; Edgar Feuchtinger 1943-05-15 1945-01-25; Werner Marcks 1945-02-12 1945-05-08", """
1941-11-18 31.70 24.40 Crusader: defends Tobruk perimeter
1941-11-24 31.60 25.20 Rommel's 'dash to the wire'
1942-05-27 31.50 23.50 Gazala
1942-06-21 32.08 23.95 Tobruk captured
1942-07-01 30.85 28.90 First Alamein
1942-11-02 30.86 28.95 Tel el Aqqaqir; Alamein lost
1943-02-14 34.95 9.80 Sidi Bou Zid; US 1st Armored mauled
1943-02-20 35.25 8.70 Sbiba / Kasserine
1943-05-13 36.80 10.40 Surrenders in Tunisia
1944-06-06 49.20 -0.35 Rebuilt; counterattacks to the coast at Lion-sur-Mer on D-Day
1944-07-18 49.15 -0.25 Goodwood
1944-08-20 48.90 0.20 Escapes Falaise pocket
1944-12-31 49.00 7.70 Nordwind in Alsace
1945-02-01 52.50 15.00 East to the Oder
1945-04-20 51.80 14.30 Destroyed in the Halbe pocket
""", parent="de-dak-corps", src=S_DA),
F("de-90th-light-division", "90th Light (Afrika) Division", "X", "DEU", "corps", "Max Sümmermann 1941-07-17 1941-11-28; Ulrich Kleemann 1942-04-29 1942-06-14; Theodor Graf von Sponeck 1942-09-22 1943-05-12", """
1941-11-26 31.95 24.00 Crusader: Tobruk–Bardia front (as Afrika Division)
1942-05-27 31.50 23.60 Gazala: swings wide to El Adem
1942-06-11 31.45 23.48 Bir Hakeim falls
1942-06-23 31.80 25.30 Pursuit into Egypt
1942-06-28 31.35 27.24 Mersa Matruh
1942-07-01 30.90 28.95 Stopped at El Alamein box
1942-11-04 30.90 29.00 Rearguard from Alamein
1943-01-20 32.30 15.10 Rearguard through Tripolitania
1943-03-20 33.80 10.20 Mareth Line
1943-04-06 34.10 10.00 Wadi Akarit
1943-04-20 36.10 10.40 Enfidaville
1943-05-12 36.45 10.50 Last German division to surrender in Africa
""", parent="de-dak-corps", src=S_DA),
F("it-ariete-division", "132nd Armoured Division Ariete", "X", "ITA", "corps", "Ettore Baldassarre 1939-11-15 1941-07-10; Mario Balotta 1941-07-22 1942-01-19; Giuseppe De Stefanis 1942-01-20 1942-06-27; Adolfo Infante 1942-07-26 1942-09-16; Francesco Arena 1942-09-17 1942-12-08", """
1941-02-24 32.90 13.18 Lands at Tripoli
1941-04-08 32.77 22.64 Mechili taken with Rommel
1941-11-19 31.40 23.90 Bir el Gubi: halts British 22nd Armoured Brigade
1942-05-27 31.43 23.48 Gazala: attacks Bir Hakeim
1942-06-21 32.08 23.95 Tobruk
1942-07-03 30.80 28.75 First Alamein; heavy losses
1942-10-23 30.70 28.70 Second Alamein, southern sector
1942-11-04 30.80 28.85 Destroyed covering the Axis retreat
""", parent="de-panzer-army-africa", src=S_DA),
# ---------------- German, Eastern Front 1942-45 ----------------
F("de-xlviii-panzer-corps", "XLVIII Panzer Corps", "X", "DEU", "corps", "Werner Kempf 1941-06-22 1942-09-28; Ferdinand Heim 1942-11-01 1942-11-19; Otto von Knobelsdorff 1942-11-30 1943-05-06; Hermann Balck 1943-11-15 1944-08-04; Fritz-Hubert Gräser 1944-08-19 1944-09-20", """
1942-06-28 51.40 37.40 Case Blue: drive to Voronezh
1942-07-07 51.67 39.20 Voronezh
1942-11-19 49.40 42.80 Uranus: fails to restore Romanian front on the Chir
1942-12-08 48.50 42.50 Chir river battles under Balck's 11th Panzer
1943-07-05 50.90 36.40 Kursk: southern pincer with Grossdeutschland
1943-07-12 51.00 36.25 Oboyan road; Pena river
1943-11-15 50.25 28.66 Zhitomir–Brusilov counterstroke
1944-01-20 49.60 30.50 Korsun relief efforts
1944-07-18 50.00 24.70 Brody pocket battles
1944-08-15 50.30 21.40 Baranów bridgehead
""", parent="de-4th-panzer-army", src=S_EF),
F("de-ii-ss-panzer-corps", "II SS Panzer Corps", "X", "DEU", "corps", "Paul Hausser 1942-06-01 1943-06-28; Wilhelm Bittrich 1944-07-10 1945-05-08", """
1943-02-10 49.99 36.23 Defends Kharkov; Hausser defies Hitler and withdraws
1943-03-14 49.99 36.23 Kharkov retaken
1943-03-18 50.60 36.58 Belgorod retaken
1943-07-05 50.85 36.50 Kursk: penetrates to Teterevino
1943-07-12 51.03 36.73 Prokhorovka
1943-08-01 47.80 38.70 Mius river counteroffensive
1944-04-05 49.30 26.00 Relieves 1st Panzer Army at Hube's pocket
1944-06-29 49.10 -0.55 Normandy: Odon / Hill 112 counterattack
1944-08-20 48.90 0.20 Breaks open the Falaise gap from outside
1944-09-17 51.98 5.90 Arnhem: 9th and 10th SS defeat 1st Airborne
1944-12-20 50.30 5.70 Ardennes, second wave
1945-03-06 47.00 18.30 Spring Awakening, Hungary
1945-04-13 48.21 16.37 Vienna lost
1945-05-08 48.30 14.30 Surrenders to US forces
""", src=S_EF),
F("de-grossdeutschland-division", "Panzergrenadier Division Grossdeutschland", "X", "DEU", "corps", "Walter Hörnlein 1942-04-01 1944-01-31; Hasso von Manteuffel 1944-02-01 1944-09-01; Karl Lorenz 1944-09-01 1945-05-08", """
1942-06-28 51.30 37.60 Case Blue: spearheads the drive on Voronezh
1942-07-06 51.67 39.20 Voronezh
1942-08-15 47.30 39.90 Down to the Don–Manych
1942-11-25 56.10 32.30 Rzhev salient; Operation Mars defence
1943-03-15 49.99 36.23 Kharkov counteroffensive
1943-07-05 50.90 36.40 Kursk: Panthers' debut at Cherkasskoye
1943-10-15 48.80 33.30 Dnieper bend at Krivoi Rog
1944-05-03 47.20 27.10 Târgu Frumos, Romania
1944-08-20 57.00 23.50 Courland link-up (Doppelkopf, Tukums)
1944-10-15 54.90 21.70 Memel
1945-03-25 54.70 20.20 Destroyed at Balga, East Prussia
""", src=S_EF),
F("de-lssah-division", "1st SS Panzer Division Leibstandarte SS Adolf Hitler", "X", "DEU", "corps", "Sepp Dietrich 1933-03-17 1943-07-04; Theodor Wisch 1943-07-04 1944-08-20; Wilhelm Mohnke 1944-08-20 1945-02-06; Otto Kumm 1945-02-06 1945-05-08", """
1940-05-10 52.20 6.80 Netherlands, then Dunkirk perimeter (Wormhoudt)
1941-04-06 41.30 22.00 Greece: Klidi Pass, Klisoura
1941-07-01 50.60 25.50 Barbarossa with Panzer Group 1
1941-11-20 47.23 39.70 Rostov taken then lost
1943-03-14 49.99 36.23 Third battle of Kharkov
1943-07-12 51.03 36.73 Prokhorovka
1943-08-15 45.50 9.20 To Italy (disarming the Italian army)
1943-11-20 50.25 28.66 Zhitomir counterstroke
1944-03-30 49.30 26.70 Kamenets-Podolsky pocket
1944-07-01 49.15 -0.35 Normandy: Caen
1944-08-07 48.68 -1.00 Mortain counterattack
1944-12-16 50.42 6.27 Ardennes: Kampfgruppe Peiper; Malmedy massacre
1944-12-24 50.42 5.80 Peiper stranded at La Gleize
1945-03-06 47.00 18.30 Spring Awakening
1945-05-08 48.10 14.40 Surrenders in Austria
""", src=S_EF),
F("de-das-reich-division", "2nd SS Panzer Division Das Reich", "X", "DEU", "corps", "Paul Hausser 1939-10-10 1941-10-14; Walter Krüger 1943-03-29 1943-10-23; Heinz Lammerding 1943-12-23 1944-07-24; Werner Ostendorff 1945-01-29 1945-03-09", """
1940-05-12 51.70 5.30 Netherlands and France
1941-04-12 44.82 20.46 Belgrade captured (Klingenberg's coup)
1941-07-01 52.40 25.00 Barbarossa with Panzer Group 2
1941-12-02 55.90 37.00 Istra; nearest approach to Moscow
1943-03-14 49.99 36.23 Third Kharkov
1943-07-05 50.80 36.55 Kursk
1944-06-08 44.60 1.40 Leaves Montauban for Normandy
1944-06-09 45.20 1.80 Tulle hangings
1944-06-10 45.93 1.04 Oradour-sur-Glane massacre
1944-06-30 49.10 -1.10 Normandy
1944-07-30 48.90 -1.30 Roncey pocket breakout
1944-12-24 50.30 5.60 Ardennes (Baraque de Fraiture, Manhay)
1945-03-06 47.00 18.30 Spring Awakening
1945-04-10 48.21 16.37 Vienna fighting
""", src=S_EF),
F("de-totenkopf-division", "3rd SS Panzer Division Totenkopf", "X", "DEU", "corps", "Theodor Eicke 1939-11-01 1943-02-26; Hermann Priess 1943-10-21 1944-06-21; Hellmuth Becker 1944-06-21 1945-05-08", """
1940-05-27 50.60 2.70 Le Paradis massacre near Dunkirk
1941-06-24 55.80 24.00 Barbarossa with Army Group North
1942-02-08 57.25 31.80 Encircled in the Demyansk pocket
1942-10-20 57.30 31.50 Withdrawn after Demyansk
1943-03-14 49.99 36.23 Third Kharkov
1943-07-12 51.05 36.70 Kursk: Psel bridgehead at Prokhorovka
1944-08-01 52.25 21.30 Before Warsaw (Radzymin)
1945-01-01 47.50 18.60 Konrad relief of Budapest
1945-05-08 48.30 14.50 Surrenders to US, handed to Soviets
""", src=S_EF),
F("de-wiking-division", "5th SS Panzer Division Wiking", "X", "DEU", "corps", "Felix Steiner 1940-12-01 1943-05-01; Herbert Gille 1943-05-01 1944-08-06; Johannes Mühlenkamp 1944-08-06 1944-10-09", """
1941-06-30 49.84 24.03 Barbarossa via Lvov
1941-11-20 47.23 39.70 Rostov
1942-08-10 44.60 40.10 Maikop
1942-10-25 43.30 44.90 Malgobek, nearest to Grozny oil
1944-02-17 49.40 31.30 Breakout from Korsun–Cherkassy pocket
1944-07-25 52.40 21.20 Warsaw defence
1945-01-07 47.60 18.40 Konrad, Budapest relief
1945-03-06 47.00 18.30 Spring Awakening
""", src=S_EF),
F("de-6th-panzer-division-1942", "6th Panzer Division (Winter Storm)", "X", "DEU", "corps", "Erhard Raus 1942-04-01 1943-02-07", """
1942-11-30 47.88 43.50 Arrives at Kotelnikovo from France
1942-12-12 47.80 43.70 Operation Winter Storm launched
1942-12-15 48.10 43.90 Aksai river
1942-12-19 48.30 44.00 Myshkova river, 48 km from Stalingrad
1942-12-24 47.90 43.60 Pulled back as front collapses
1943-01-10 48.20 41.00 Defence of the lower Donets
""", parent="de-4th-panzer-army", src=S_EF),
# ---------------- German, West 1944-45 ----------------
F("de-hitlerjugend-division", "12th SS Panzer Division Hitlerjugend", "X", "DEU", "corps", "Fritz Witt 1943-07-01 1944-06-14; Kurt Meyer 1944-06-14 1944-09-06; Hugo Kraas 1944-11-13 1945-05-08", """
1944-06-06 49.10 0.80 D-Day: moves from Lisieux–Evreux area
1944-06-07 49.21 -0.42 Ardenne Abbey; Canadian POWs murdered
1944-06-13 49.20 -0.40 Witt killed; Meyer takes over
1944-07-08 49.18 -0.37 Caen north lost (Charnwood)
1944-08-09 49.05 -0.20 Totalize: Cintheaux; Wittmann killed
1944-08-16 48.90 -0.20 Falaise
1944-08-20 48.85 0.00 Falaise gap
1944-09-05 50.00 4.70 Remnant over the Meuse; Meyer captured
1944-12-17 50.40 6.30 Ardennes: Krinkelt-Rocherath / Elsenborn
1945-03-06 47.00 18.30 Spring Awakening, Hungary
1945-05-08 48.20 14.50 Surrenders at Enns, Austria
""", src=S_NW),
F("de-panzer-lehr-division", "Panzer Lehr Division", "X", "DEU", "corps", "Fritz Bayerlein 1944-01-10 1945-01-20; Horst Niemack 1945-01-20 1945-04-15", """
1944-06-06 48.40 0.10 D-Day: marches from Le Mans area by day under air attack
1944-06-09 49.20 -0.60 Tilly-sur-Seulles
1944-06-13 49.16 -0.65 Villers-Bocage
1944-07-11 49.18 -1.10 Counterattack west of the Vire
1944-07-25 49.10 -1.20 Annihilated in carpet bombing (Cobra)
1944-12-18 50.00 5.70 Ardennes: Bastogne, Wardin
1944-12-24 50.20 5.10 Celles, westernmost thrust
1945-03-10 50.55 7.25 Remagen bridgehead counterattacks
1945-04-15 51.30 8.20 Destroyed in the Ruhr pocket
""", src=S_NW),
F("de-116th-panzer-division", "116th Panzer Division (Windhund)", "X", "DEU", "corps", "Gerhard Graf von Schwerin 1944-05-01 1944-09-13; Siegfried von Waldenburg 1944-09-19 1945-04-18", """
1944-07-20 49.20 -0.60 Arrives in Normandy from the Seine
1944-08-07 48.70 -1.00 Mortain counterattack
1944-08-20 48.85 0.00 Escapes Falaise gap
1944-09-12 50.77 6.08 Aachen: Schwerin's refusal to fight in the city
1944-11-05 50.70 6.35 Hürtgen Forest: Vossenack, Schmidt
1944-12-16 50.10 6.10 Ardennes: Houffalize
1944-12-24 50.25 5.30 Marche, Verdenne
1945-02-15 51.70 6.10 Reichswald
1945-04-18 51.50 8.40 Surrenders in the Ruhr pocket
""", src=S_NW),
F("de-1st-parachute-division", "1st Parachute Division (Cassino)", "X", "DEU", "corps", "Richard Heidrich 1943-02-01 1944-11-01; Karl-Lothar Schulz 1944-11-01 1945-05-02", """
1943-07-14 37.40 15.00 Sicily: Primosole bridge
1943-09-10 41.00 17.00 Apulia, Foggia
1943-12-20 42.35 14.40 Ortona street fighting
1944-02-24 41.49 13.81 Cassino town and monastery
1944-05-18 41.49 13.81 Withdraws from Monastery Hill
1944-07-20 43.50 11.50 Gothic Line approaches
1945-04-20 44.50 11.40 Bologna
1945-05-02 45.00 12.00 Surrenders in Italy
""", parent="de-10th-army-1943", src=S_IT),
F("de-hermann-goering-division", "Fallschirm-Panzer Division Hermann Göring", "X", "DEU", "corps", "Paul Conrath 1942-10-15 1944-04-15; Wilhelm Schmalz 1944-04-15 1944-10-01", """
1943-01-20 36.80 10.20 Tunisia
1943-07-11 37.05 14.25 Sicily: counterattacks at Gela beachhead
1943-08-17 38.20 15.60 Evacuated across the Messina strait
1943-09-12 40.65 14.90 Salerno counterattacks
1943-10-14 41.08 14.33 Volturno
1944-05-25 41.70 12.85 Valmontone, Anzio breakout
1944-07-25 52.20 21.20 Transferred to Warsaw front
1945-01-20 54.50 21.00 East Prussia
""", src=S_IT),
# ---------------- Soviet ----------------
F("su-1st-guards-tank-corps", "1st Guards Tank Corps (ex-26th Tank Corps)", "A", "SUN", "corps", "Alexei Rodin 1942-12-08 1943-02-05; Alexander Kukushkin 1943-02-05 1943-03-15; Mikhail Panov 1943-03-15 1945-05-09", """
1942-12-08 48.60 43.20 26th Tank Corps redesignated 1st Guards Tank Corps for its role in Uranus
1943-01-29 48.90 38.40 Operation Gallop into the Donbas; honorific 'Don' awarded 27 January
1943-03-01 49.40 36.60 Third Battle of Kharkov
1943-07-12 53.20 36.00 Kutuzov offensive on the Orel salient
1943-11-15 52.40 30.40 Gomel-Rechitsa offensive in Belarus
1944-06-24 52.80 29.30 Bagration: Bobruisk encirclement
1944-07-08 52.10 26.10 Baranovichi–Pinsk
1945-02-20 52.80 15.10 East Pomeranian offensive
1945-04-25 52.52 13.38 Berlin
""", src=S_SU),
F("su-2nd-guards-tank-corps", "2nd Guards Tank Corps (Tatsinskaya)", "A", "SUN", "corps", "Vasily Badanov 1942-12-16 1943-06-01; Alexei Burdeinyi 1943-06-01 1945-05-09", """
1942-12-16 49.50 40.50 Little Saturn: as 24th Tank Corps, deep raid
1942-12-24 48.20 41.27 Seizes Tatsinskaya airfield, destroys transports
1942-12-28 48.20 41.27 Breaks out of encirclement
1943-07-12 51.03 36.73 Prokhorovka
1943-09-25 54.78 32.05 Smolensk
1944-06-26 54.50 30.40 Bagration: Orsha
1944-07-03 53.90 27.57 Minsk liberated
1944-07-13 54.68 25.28 Vilnius
1944-10-16 54.60 22.30 Gumbinnen
1945-04-09 54.71 20.51 Königsberg
""", src=S_SU),
F("su-316th-rifle-division", "316th Rifle Division (8th Guards, Panfilov)", "A", "SUN", "corps", "Ivan Panfilov 1941-07-12 1941-11-18; Vasily Revyakin 1941-11-19 1941-12-10", """
1941-07-15 43.25 76.92 Formed at Alma-Ata
1941-09-15 58.50 33.00 Deployed in Novgorod region
1941-10-15 56.03 35.95 Rushed to Volokolamsk
1941-10-27 56.03 35.95 Volokolamsk lost after heavy fighting
1941-11-16 55.95 36.15 Dubosekovo: '28 Panfilovtsy' legend
1941-11-18 56.00 36.30 Gusenevo: Panfilov killed; becomes 8th Guards
1941-12-07 55.90 36.80 Kryukovo counteroffensive
""", parent="su-16th-army", src=S_SU),
F("su-13th-guards-rifle-division", "13th Guards Rifle Division (Rodimtsev)", "A", "SUN", "corps", "Alexander Rodimtsev 1942-01-19 1943-05-04; Gleb Baklanov 1943-05-04 1945-05-09", """
1942-05-15 50.00 36.80 Second Kharkov
1942-09-14 48.72 44.53 Crosses the Volga into central Stalingrad
1942-09-20 48.74 44.53 Mamayev Kurgan and the central station
1942-10-15 48.71 44.52 'Pavlov's House' holding the riverbank
1943-02-02 48.71 44.52 Stalingrad victory
1943-07-12 51.00 36.80 Kursk (Oboyan sector)
1943-09-25 48.70 34.40 Dnieper crossing
1944-04-10 47.20 29.10 Dniester
1944-08-20 50.40 21.80 Sandomierz bridgehead
1945-01-12 50.40 21.30 Vistula–Oder
1945-04-25 51.10 13.70 Elbe at Torgau region
1945-05-09 50.08 14.42 Prague
""", parent="su-62nd-army", src=S_SU),
F("su-1st-guards-cavalry-corps", "1st Guards Cavalry Corps (Belov)", "A", "SUN", "corps", "Pavel Belov 1941-11-26 1942-06-28; Viktor Baranov 1942-06-29 1945-05-09", """
1941-11-26 54.80 38.25 Kashira counterattack against Guderian
1941-12-10 53.80 37.80 Moscow counteroffensive south of Tula
1942-01-27 54.90 34.80 Breaks into German rear toward Vyazma
1942-03-20 54.70 34.10 Raid behind Army Group Centre with paratroopers
1942-07-15 54.10 34.30 Escapes to Soviet lines near Kirov
1943-08-25 49.00 37.60 Donbass
1944-01-28 50.60 26.20 Rovno–Lutsk
1944-07-25 50.80 22.50 Lvov–Sandomierz
1945-04-20 51.40 14.80 Berlin operation (Spremberg)
""", parent="su-western-front", src=S_SU),
# ---------------- US: North Africa, Italy, NW Europe ----------------
F("us-1st-armored-division", "US 1st Armored Division 'Old Ironsides'", "A", "USA", "corps", "Orlando Ward 1942-03-01 1943-04-05; Ernest Harmon 1943-04-05 1944-07-01; Vernon Prichard 1944-07-01 1945-05-02", """
1942-11-08 35.70 -0.64 Torch: lands at Oran
1942-11-26 36.80 9.80 Djedeida; deepest approach to Tunis
1943-02-14 34.95 9.80 Sidi Bou Zid
1943-02-19 35.25 8.70 Kasserine Pass
1943-05-08 37.27 9.87 Mateur and Bizerte
1943-11-10 41.30 14.10 Italy: Mignano gap
1944-01-25 41.45 12.62 Anzio beachhead
1944-05-23 41.55 12.75 Breakout from Anzio
1944-06-05 41.90 12.50 Rome
1944-09-10 44.00 11.20 Gothic Line
1945-04-20 44.60 11.00 Po valley
1945-05-02 45.80 9.30 Lake Como
""", parent="us-5th-army", src=S_US),
F("us-2nd-armored-division", "US 2nd Armored Division 'Hell on Wheels'", "A", "USA", "corps", "Ernest Harmon 1942-07-17 1943-04-06; Edward Brooks 1944-04-01 1944-09-12; Ernest Harmon 1944-09-12 1945-01-19; Isaac White 1945-01-19 1945-06-01", """
1942-11-08 34.00 -6.85 Torch: Safi and Casablanca
1943-07-10 37.06 14.25 Sicily: Gela / Licata
1943-07-22 38.11 13.36 Palermo
1944-06-10 49.35 -1.10 Normandy: Omaha follow-up
1944-07-28 48.95 -1.25 Cobra breakout, Saint-Lô
1944-08-25 49.20 1.20 Seine
1944-09-12 50.85 5.70 Belgium; Albert canal
1944-10-12 50.85 6.10 Siegfried Line, Übach
1944-12-26 50.26 5.06 Ardennes: destroys 2nd Panzer at Celles
1945-04-11 52.12 11.63 Elbe at Magdeburg
1945-07-04 52.52 13.38 Berlin occupation
""", parent="us-1st-army", src=S_US),
F("us-3rd-armored-division", "US 3rd Armored Division 'Spearhead'", "A", "USA", "corps", "Leroy Watson 1942-08-15 1944-08-07; Maurice Rose 1944-08-07 1945-03-30; Doyle Hickey 1945-03-30 1945-06-01", """
1944-06-24 49.35 -1.10 Lands Normandy
1944-07-28 49.00 -1.30 Cobra
1944-08-15 48.75 -0.50 Mortain / Falaise
1944-09-02 50.45 3.95 Mons pocket
1944-09-12 50.73 6.15 First to cross the German frontier near Roetgen
1944-12-20 50.30 5.70 Ardennes: Manhay–Hotton
1945-03-07 50.94 6.96 Cologne
1945-04-01 51.72 8.75 Closes Ruhr pocket at Paderborn; Rose killed
1945-04-20 51.85 12.24 Dessau
""", parent="us-1st-army", src=S_US),
F("us-4th-armored-division", "US 4th Armored Division", "A", "USA", "corps", "John S. Wood 1942-05-15 1944-12-03; Hugh Gaffey 1944-12-03 1945-03-20; William Hoge 1945-03-20 1945-06-01", """
1944-07-28 49.10 -1.45 Breaks out at Coutances
1944-08-01 48.69 -1.36 Avranches
1944-08-05 48.11 -1.68 Rennes
1944-08-13 47.66 -2.76 Vannes; Lorient
1944-08-25 48.30 4.07 Troyes; drive east
1944-09-19 48.76 6.65 Arracourt tank battles
1944-11-20 48.80 7.00 Saar advance
1944-12-26 50.00 5.72 Relieves Bastogne (Abrams)
1945-03-12 50.36 7.60 Rhine at Koblenz
1945-04-04 50.98 10.31 Ohrdruf camp
1945-05-06 50.20 12.80 Czechoslovakia
""", parent="us-3rd-army", src=S_US),
F("us-82nd-airborne-division", "US 82nd Airborne Division", "A", "USA", "corps", "Matthew Ridgway 1942-06-26 1944-08-27; James Gavin 1944-08-28 1946-03-26", """
1943-07-10 37.05 14.30 Sicily: drop near Gela
1943-09-14 40.50 15.00 Salerno reinforcement drop
1943-10-01 40.85 14.27 Naples
1944-06-06 49.41 -1.32 Normandy: Sainte-Mère-Église
1944-06-09 49.39 -1.37 La Fière causeway
1944-09-17 51.80 5.88 Market Garden: Groesbeek
1944-09-20 51.84 5.86 Waal crossing; Nijmegen bridge
1944-12-20 50.33 5.80 Ardennes: Salm river, Cheneux
1945-04-03 51.05 6.95 Rhine at Cologne
1945-05-02 53.38 11.03 Ludwigslust; meets Soviets
""", parent="us-1st-army", src=S_US),
F("us-101st-airborne-division", "US 101st Airborne Division", "A", "USA", "corps", "William C. Lee 1942-08-15 1944-03-01; Maxwell Taylor 1944-03-14 1945-08-01", """
1944-06-06 49.40 -1.24 Normandy: drop behind Utah Beach
1944-06-12 49.31 -1.25 Carentan
1944-09-17 51.60 5.40 Market Garden: Son and Veghel
1944-09-24 51.58 5.53 'Hell's Highway' defence
1944-12-19 50.00 5.72 Rushed by truck to Bastogne
1944-12-22 50.00 5.72 'Nuts!': siege of Bastogne
1945-01-20 48.80 7.70 Alsace (Haguenau)
1945-04-05 51.30 7.00 Ruhr pocket
1945-05-04 47.63 13.00 Berchtesgaden
""", parent="us-1st-army", src=S_US),
F("us-1st-infantry-division", "US 1st Infantry Division 'Big Red One'", "A", "USA", "corps", "Terry Allen 1942-08-07 1943-08-07; Clarence Huebner 1943-08-07 1944-12-10; Clift Andrus 1944-12-11 1945-09-01", """
1942-11-08 35.70 -0.64 Torch: Oran
1943-02-20 35.25 8.70 Kasserine
1943-03-23 34.42 8.78 El Guettar
1943-07-10 37.06 14.25 Sicily: Gela
1943-08-06 37.84 14.24 Troina
1944-06-06 49.37 -0.87 D-Day: Omaha Beach
1944-07-28 49.00 -1.20 Cobra
1944-09-02 50.45 3.95 Mons pocket
1944-10-21 50.78 6.08 Aachen captured
1944-11-20 50.75 6.35 Hürtgen Forest
1944-12-18 50.45 6.15 Ardennes: Butgenbach
1945-04-17 51.30 10.50 Harz pocket
1945-05-07 50.05 12.40 Cheb, Czechoslovakia
""", parent="us-1st-army", src=S_US),
F("us-3rd-infantry-division", "US 3rd Infantry Division 'Rock of the Marne'", "A", "USA", "corps", "Lucian Truscott 1943-03-08 1944-02-17; John O'Daniel 1944-02-17 1945-07-01", """
1942-11-08 33.97 -6.85 Torch: Fedala, Morocco
1943-07-10 37.10 13.93 Sicily: Licata
1943-07-22 38.11 13.36 Palermo
1943-08-17 38.19 15.55 Messina
1943-09-18 40.60 15.00 Salerno
1943-11-05 41.38 14.10 Mignano
1944-01-22 41.45 12.62 Anzio
1944-05-23 41.60 12.80 Cisterna breakout
1944-08-15 43.30 6.70 Dragoon: Saint-Tropez
1944-09-15 47.24 6.02 Besançon
1945-01-26 48.10 7.36 Colmar pocket (Audie Murphy)
1945-04-20 49.45 11.08 Nuremberg
1945-05-04 47.63 13.00 Berchtesgaden / Salzburg
""", parent="us-7th-army", src=S_US),
F("us-4th-infantry-division", "US 4th Infantry Division 'Ivy'", "A", "USA", "corps", "Raymond Barton 1942-07-03 1944-12-26; Harold Blakeley 1944-12-27 1945-10-01", """
1944-06-06 49.42 -1.18 D-Day: Utah Beach
1944-06-25 49.64 -1.62 Cherbourg
1944-07-25 49.10 -1.15 Cobra
1944-08-25 48.86 2.35 Paris liberation with 2e DB
1944-09-14 50.25 6.40 Siegfried Line, Schnee Eifel
1944-11-16 50.65 6.35 Hürtgen Forest
1944-12-16 49.80 6.30 Ardennes: holds the southern shoulder at Echternach
1945-03-25 49.60 9.40 Main river
1945-05-02 47.70 11.80 Bavaria
""", parent="us-1st-army", src=S_US),
F("us-29th-infantry-division", "US 29th Infantry Division 'Blue and Gray'", "A", "USA", "corps", "Charles Gerhardt 1943-07-01 1945-10-01", """
1944-06-06 49.37 -0.91 D-Day: Omaha Beach (116th Infantry)
1944-06-09 49.33 -1.06 Isigny
1944-07-18 49.12 -1.09 Saint-Lô captured
1944-08-15 48.85 -0.90 Vire
1944-09-18 48.39 -4.49 Brest
1944-11-16 50.95 6.25 Roer river, Jülich
1945-02-23 51.05 6.35 Roer crossing (Grenade)
1945-03-01 51.19 6.44 Mönchengladbach
1945-05-04 53.40 10.40 Elbe
""", parent="us-1st-army", src=S_US),
F("us-36th-infantry-division", "US 36th Infantry Division 'Texas'", "A", "USA", "corps", "Fred Walker 1941-09-12 1944-07-07; John Dahlquist 1944-07-07 1945-12-15", """
1943-09-09 40.42 15.00 Salerno: Paestum
1943-12-15 41.40 13.95 San Pietro
1944-01-20 41.43 13.83 Rapido river disaster
1944-05-30 41.70 12.80 Velletri, Monte Artemisio
1944-06-05 41.90 12.50 Rome
1944-08-15 43.42 6.78 Dragoon: Saint-Raphaël
1944-08-28 44.55 4.75 Montélimar battle
1944-10-25 48.15 6.75 Vosges: 'Lost Battalion' rescued
1945-03-25 49.40 8.50 Rhine crossings
1945-05-06 47.60 12.30 Kufstein; Göring captured
""", parent="us-7th-army", src=S_US),
F("us-45th-infantry-division", "US 45th Infantry Division 'Thunderbird'", "A", "USA", "corps", "Troy Middleton 1942-10-27 1943-10-01; William Eagles 1943-10-01 1944-12-01; Robert Frederick 1944-12-01 1945-09-01", """
1943-07-10 36.95 14.45 Sicily: Scoglitti
1943-08-01 38.03 14.03 Santo Stefano, north coast
1943-09-10 40.50 15.00 Salerno
1944-02-16 41.50 12.63 Anzio: holds the Factory and Flyover
1944-08-15 43.33 6.70 Dragoon: Sainte-Maxime
1944-09-20 48.18 6.45 Épinal, Moselle
1945-03-20 49.40 7.70 Siegfried Line
1945-04-20 49.45 11.08 Nuremberg
1945-04-29 48.27 11.47 Dachau liberated
1945-04-30 48.14 11.58 Munich
""", parent="us-7th-army", src=S_US),
# ---------------- British and Commonwealth ----------------
F("uk-7th-armoured-division", "7th Armoured Division 'Desert Rats'", "A", "GBR", "corps", "Michael O'Moore Creagh 1939-12-04 1941-09-03; William Gott 1941-09-03 1942-02-06; Frank Messervy 1942-03-09 1942-06-19; John Harding 1942-09-14 1943-01-19; Bobby Erskine 1943-01-24 1944-08-04; Lewis Lyne 1944-11-22 1946-01-01", """
1940-12-09 31.60 25.90 Operation Compass begins from Sidi Barrani
1941-01-22 32.08 23.95 Tobruk captured by Western Desert Force
1941-02-07 31.20 20.00 Beda Fomm: Italian 10th Army trapped
1941-11-21 31.73 24.85 Crusader: Sidi Rezegh
1942-05-27 31.50 23.50 Gazala: HQ overrun
1942-08-31 30.70 28.80 Alam Halfa
1942-10-23 30.70 28.70 Second Alamein, south
1943-01-23 32.90 13.18 Tripoli
1943-05-07 36.80 10.18 First into Tunis
1943-09-15 40.68 14.76 Salerno, then Naples
1944-06-13 49.16 -0.65 Villers-Bocage ambush by Wittmann
1944-07-18 49.15 -0.30 Goodwood
1944-09-03 50.85 4.35 Ghent
1945-01-16 51.05 6.00 Blackcock, Roer triangle
1945-05-03 53.55 10.00 Hamburg surrenders
1945-07-21 52.52 13.38 Berlin Victory Parade
""", parent="uk-8th-army", src=S_UK),
F("uk-1st-airborne-division", "British 1st Airborne Division", "A", "GBR", "corps", "Frederick Browning 1941-11-01 1943-03-01; George Hopkinson 1943-03-01 1943-09-10; Ernest Down 1943-09-10 1944-01-10; Roy Urquhart 1944-01-10 1945-06-01", """
1942-11-12 36.80 7.10 1st Parachute Brigade: Bône, Tunisia
1943-07-13 37.40 15.00 Primosole and Ponte Grande, Sicily
1943-09-09 40.47 17.24 Taranto seaborne landing; Hopkinson killed
1944-09-17 51.98 5.80 Market Garden: lands at Wolfheze
1944-09-18 51.98 5.91 Frost's battalion at Arnhem bridge
1944-09-21 51.99 5.82 Oosterbeek perimeter
1944-09-25 51.97 5.84 Operation Berlin: withdrawal across the Rhine
1945-05-10 59.91 10.75 Norway: Operation Doomsday at Oslo
""", parent="uk-2nd-army", src=S_UK),
F("uk-6th-airborne-division", "British 6th Airborne Division", "A", "GBR", "corps", "Richard Gale 1943-05-03 1944-12-08; Eric Bols 1944-12-08 1945-08-01", """
1944-06-06 49.24 -0.27 Normandy: Pegasus Bridge, Merville battery
1944-06-12 49.20 -0.21 Bréville
1944-08-17 49.30 0.10 Advance to the Seine (Paddle)
1944-12-25 50.20 5.20 Ardennes: Bure
1945-03-24 51.68 6.60 Operation Varsity: Hamminkeln
1945-04-05 52.30 7.90 Osnabrück
1945-05-02 53.89 11.47 Wismar, meets Soviets
""", parent="uk-2nd-army", src=S_UK),
F("uk-50th-division", "50th (Northumbrian) Infantry Division", "A", "GBR", "corps", "Giffard Martel 1939-09-01 1940-12-01; William Ramsden 1941-01-01 1942-07-07; John Nichols 1942-07-07 1943-04-12; Sidney Kirkman 1943-04-12 1944-01-14; Douglas Graham 1944-01-14 1944-11-29", """
1940-05-21 50.29 2.78 Arras counterattack
1940-06-01 51.03 2.38 Dunkirk evacuation
1942-06-14 31.80 23.20 Gazala: breaks out west through the Italians
1942-10-23 30.70 28.80 Alamein
1943-03-20 33.50 10.30 Mareth Line
1943-07-10 36.80 15.10 Sicily: Avola, Primosole
1944-06-06 49.34 -0.55 D-Day: Gold Beach
1944-06-07 49.27 -0.70 Bayeux liberated
1944-06-25 49.20 -0.70 Tilly-sur-Seulles
1944-09-07 51.10 5.20 Gheel bridgehead
1944-10-15 51.90 5.80 The Island, Nijmegen
""", parent="uk-2nd-army", src=S_UK),
F("uk-51st-highland-division", "51st (Highland) Division", "A", "GBR", "corps", "Victor Fortune 1940-03-01 1940-06-12; Douglas Wimberley 1941-08-01 1943-08-01; Charles Bullen-Smith 1943-08-01 1944-07-26; Tom Rennie 1944-07-26 1945-03-24", """
1940-05-15 49.20 6.30 Saar front, Maginot Line
1940-06-12 49.85 0.63 Surrenders at Saint-Valéry-en-Caux
1942-10-23 30.83 28.90 Re-formed: Alamein assault
1943-01-23 32.90 13.18 Tripoli
1943-04-06 34.10 10.00 Wadi Akarit
1943-07-10 36.70 15.10 Sicily
1944-06-10 49.24 -0.27 Normandy: Orne bridgehead
1944-08-08 49.10 -0.30 Totalize
1944-09-02 49.85 0.63 Retakes Saint-Valéry
1944-09-12 49.49 0.11 Le Havre captured
1945-01-15 50.20 5.70 Ardennes
1945-02-10 51.75 6.00 Reichswald (Veritable)
1945-03-24 51.80 6.40 Rhine crossing at Rees; Rennie killed
1945-05-08 53.55 8.58 Bremerhaven
""", parent="uk-8th-army", src=S_UK),
F("uk-guards-armoured-division", "Guards Armoured Division", "A", "GBR", "corps", "Oliver Leese 1941-06-17 1942-09-12; Allan Adair 1942-09-12 1945-06-01", """
1944-06-28 49.30 -0.40 Lands Normandy
1944-07-18 49.15 -0.25 Goodwood: Cagny
1944-07-30 49.00 -0.85 Bluecoat
1944-09-01 50.30 2.80 Arras
1944-09-03 50.85 4.35 Liberates Brussels
1944-09-17 51.20 5.40 Market Garden: breakout from Neerpelt
1944-09-20 51.84 5.86 Nijmegen bridge with 82nd Airborne
1945-02-12 51.70 6.10 Reichswald
1945-04-26 53.20 9.30 Bremen–Cuxhaven
""", parent="uk-2nd-army", src=S_UK),
F("uk-11th-armoured-division", "11th Armoured Division", "A", "GBR", "corps", "Percy Hobart 1941-03-09 1942-10-01; Pip Roberts 1943-12-06 1946-01-01", """
1944-06-26 49.17 -0.55 Epsom: Hill 112
1944-07-18 49.15 -0.25 Goodwood
1944-08-01 49.00 -0.85 Bluecoat
1944-08-31 49.89 2.30 Amiens
1944-09-04 51.22 4.40 Antwerp and docks captured intact
1944-09-22 51.50 5.70 Market Garden right flank
1944-12-25 50.30 4.90 Ardennes: Meuse line
1945-04-15 52.76 9.91 Bergen-Belsen liberated
1945-05-02 53.87 10.68 Lübeck
""", parent="uk-2nd-army", src=S_UK),
F("nz-2nd-division", "2nd New Zealand Division", "A", "NZL", "corps", "Bernard Freyberg 1940-01-05 1945-11-22", """
1941-04-10 40.10 22.30 Greece: Olympus–Aliakmon line
1941-04-26 37.90 23.10 Evacuated from Greece
1941-05-20 35.50 23.80 Crete: Maleme
1941-11-23 31.73 24.85 Crusader: Sidi Rezegh, Belhamed
1942-06-28 31.35 27.24 Minqar Qaim breakout
1942-07-14 30.80 28.75 Ruweisat Ridge
1942-11-02 30.85 28.90 Supercharge at Alamein
1943-03-26 33.70 9.80 Tebaga Gap left hook
1943-04-20 36.10 10.40 Takrouna
1943-12-05 42.20 14.30 Sangro, Orsogna
1944-03-15 41.49 13.81 Cassino
1944-08-04 43.77 11.25 Florence
1945-05-02 45.65 13.78 Trieste
""", parent="uk-8th-army", src=S_UK),
F("au-9th-division", "9th Australian Division 'Rats of Tobruk'", "A", "AUS", "corps", "Leslie Morshead 1941-02-14 1943-03-01; George Wootten 1943-03-01 1945-10-01", """
1941-03-31 30.20 19.60 Cyrenaica
1941-04-10 32.08 23.95 Tobruk siege begins
1941-10-25 32.08 23.95 Relieved by sea after 7 months
1942-07-10 30.85 28.85 Tel el Eisa, First Alamein
1942-10-31 30.88 28.90 Thompson's Post, Second Alamein
1943-09-04 -6.75 147.20 New Guinea: landing at Lae
1943-09-22 -6.55 147.85 Finschhafen
1943-11-26 -6.40 147.80 Sattelberg
1945-05-01 3.37 117.60 Borneo: Tarakan
1945-06-10 5.30 115.25 Labuan and Brunei
""", parent="uk-8th-army", src=S_UK),
F("in-4th-indian-division", "4th Indian Division 'Red Eagles'", "A", "IND", "corps", "Noel Beresford-Peirse 1940-01-01 1941-04-14; Frank Messervy 1941-04-14 1942-01-01; Francis Tuker 1942-01-01 1944-02-01", """
1940-12-09 31.60 25.90 Compass: Sidi Barrani
1941-02-01 15.60 37.60 Eritrea: Agordat
1941-03-27 15.77 38.45 Keren captured
1941-06-15 31.60 25.10 Battleaxe
1941-11-22 31.70 25.20 Crusader: Omars
1942-10-23 30.70 28.85 Alamein: Ruweisat Ridge
1943-04-06 34.10 10.00 Wadi Akarit
1943-05-12 36.50 10.40 Takes von Arnim's surrender
1944-02-16 41.49 13.81 Cassino: monastery attacks
1944-09-01 43.70 12.70 Gothic Line
1944-12-15 37.97 23.73 Greece
""", parent="uk-8th-army", src=S_UK),
F("pl-1st-armoured-division", "Polish 1st Armoured Division", "A", "POL", "corps", "Stanisław Maczek 1942-02-25 1945-05-08", """
1944-08-01 49.30 -0.40 Lands in Normandy
1944-08-08 49.05 -0.25 Totalize
1944-08-19 48.86 0.09 Hill 262 'Maczuga': corks the Falaise gap
1944-08-21 48.86 0.09 Link-up with US 90th at Chambois
1944-09-06 51.20 3.20 Ypres–Ghent
1944-10-29 51.59 4.78 Breda liberated
1945-04-12 53.10 7.20 Emsland
1945-05-06 53.48 7.47 Wilhelmshaven surrender
""", parent="ca-1st-army", src=S_CA),
F("fr-2e-db", "French 2nd Armoured Division (2e DB, Leclerc)", "A", "FRA", "corps", "Philippe Leclerc 1943-08-24 1945-06-01", """
1941-03-01 24.20 23.30 Kufra captured by Leclerc's Free French column
1943-01-26 32.90 13.18 Force L reaches Tripoli from Chad
1944-08-01 49.40 -1.20 Lands at Utah Beach
1944-08-13 48.43 0.09 Alençon
1944-08-25 48.86 2.35 Liberates Paris
1944-09-13 48.30 6.30 Dompaire tank battle
1944-11-23 48.58 7.75 Strasbourg liberated
1945-02-01 48.10 7.36 Colmar pocket
1945-05-04 47.63 13.00 Berchtesgaden
""", parent="us-3rd-army", src=S_NW),
F("ca-1st-infantry-division", "1st Canadian Infantry Division", "A", "CAN", "corps", "Guy Simonds 1943-04-29 1943-10-31; Chris Vokes 1943-11-01 1944-11-30; Harry Foster 1944-12-01 1945-06-01", """
1943-07-10 36.70 15.10 Sicily: Pachino
1943-07-29 37.65 14.75 Agira
1943-09-03 38.10 15.65 Reggio di Calabria
1943-12-28 42.35 14.40 Ortona captured
1944-05-23 41.40 13.65 Hitler Line
1944-09-01 43.80 12.80 Gothic Line
1944-09-21 44.06 12.57 Rimini
1945-04-15 52.20 5.90 Netherlands: Apeldoorn
""", parent="uk-8th-army", src=S_CA),
F("ca-2nd-infantry-division", "2nd Canadian Infantry Division", "A", "CAN", "corps", "John Hamilton Roberts 1941-05-01 1943-04-01; Charles Foulkes 1944-01-01 1944-11-01; Bruce Matthews 1944-11-01 1945-06-01", """
1942-08-19 49.93 1.08 Dieppe Raid
1944-07-20 49.10 -0.35 Verrières Ridge (Atlantic, Spring)
1944-08-15 48.90 -0.20 Falaise
1944-09-01 49.93 1.08 Re-enters Dieppe
1944-10-01 51.25 4.45 Antwerp
1944-10-30 51.47 4.10 Scheldt: South Beveland
1945-02-15 51.70 6.00 Rhineland
1945-04-15 53.22 6.57 Groningen
""", parent="ca-1st-army", src=S_CA),
F("ca-3rd-infantry-division", "3rd Canadian Infantry Division", "A", "CAN", "corps", "Rod Keller 1942-09-01 1944-08-08; Daniel Spry 1944-08-18 1945-03-22; Ralph Keefler 1945-03-23 1945-06-01", """
1944-06-06 49.33 -0.45 D-Day: Juno Beach
1944-06-07 49.21 -0.42 Authie; met by Hitlerjugend
1944-07-04 49.18 -0.45 Carpiquet
1944-07-09 49.18 -0.37 Caen
1944-08-14 48.95 -0.20 Tractable
1944-09-22 50.73 1.62 Boulogne
1944-10-01 50.95 1.85 Calais
1944-11-03 51.40 3.50 Breskens pocket
1945-02-08 51.80 5.90 Veritable
1945-04-15 53.20 7.00 Emden
""", parent="ca-1st-army", src=S_CA),
F("uk-5th-indian-division", "5th Indian Division 'Ball of Fire'", "A", "IND", "corps", "Lewis Heath 1940-07-01 1941-04-14; Harold Briggs 1942-05-01 1944-07-01; Geoffry Evans 1944-07-01 1944-09-01", """
1940-11-06 15.50 36.50 Sudan: Gallabat
1941-03-27 15.77 38.45 Keren
1941-04-08 15.60 39.45 Massawa
1942-06-05 31.75 23.20 Gazala: the Cauldron
1944-02-08 21.10 92.20 Arakan: Admin Box
1944-04-20 24.82 93.94 Flown to Imphal
1944-06-22 25.20 94.00 Meets Kohima road at Milestone 109
1944-10-15 23.80 93.80 Tiddim road pursuit
""", parent="brit-14th-army", src=S_UK),
]
