# Western Allied army groups/armies, Mediterranean & North Africa, fleets.
S = ["US Army in World War II (Green Books)", "Ellis, Victory in the West 1962-68", "Playfair, The Mediterranean and Middle East", "Wikipedia"]
SN = ["Roskill, The War at Sea 1954-61", "Wikipedia"]


def F(id, n, c, side, cmd, st, kind="army", parent=None, src=None):
    d = {"id": id, "n": n, "side": side, "c": c, "kind": kind, "cmd": cmd, "st": st, "src": src or S}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
F("us-12th-army-group", "US 12th Army Group", "USA", "A", "Omar Bradley 1944-08-01 1945-07-31", """
1944-08-01 49.10 -1.10 Activated in Normandy
1944-08-25 48.86 2.35 Paris liberated
1944-09-15 49.60 5.00 Verdun; supply crisis
1944-10-20 49.60 6.10 HQ Luxembourg
1944-12-16 49.61 6.13 Ardennes counter-offensive
1945-03-07 50.58 7.24 Remagen
1945-04-01 51.50 8.40 Ruhr encircled
1945-04-25 51.56 13.00 Torgau link-up
1945-05-08 50.20 12.00 V-E Day
"""),
F("us-6th-army-group", "US 6th Army Group", "USA", "A", "Jacob Devers 1944-09-15 1945-07-20", """
1944-09-15 47.30 5.00 Activated after Dragoon (Dijon)
1944-11-23 48.58 7.75 Strasbourg liberated
1945-01-01 48.90 7.60 Nordwind
1945-02-09 48.08 7.36 Colmar Pocket closed
1945-03-26 49.50 8.40 Rhine crossings at Worms
1945-04-20 49.45 11.08 Nuremberg
1945-05-04 47.80 13.00 Salzburg and Berchtesgaden
"""),
F("21st-army-group", "21st Army Group", "GBR", "A", "Bernard Montgomery 1944-01-01 1945-08-01", """
1944-06-06 49.30 -0.50 D-Day: commands all Overlord ground forces
1944-07-18 49.15 -0.30 Goodwood and Caen
1944-08-21 48.90 -0.20 Falaise pocket closed
1944-09-04 51.22 4.40 Antwerp
1944-09-17 51.40 5.50 Market Garden
1944-11-08 51.44 3.60 Scheldt cleared
1945-02-08 51.75 6.10 Veritable/Grenade
1945-03-24 51.65 6.60 Plunder: Rhine at Wesel
1945-04-19 53.20 10.40 Lüneburg; Elbe
1945-05-04 53.25 10.40 German surrender at Lüneburg Heath
"""),
F("us-1st-army", "US First Army", "USA", "A", "Omar Bradley 1943-10-20 1944-08-01; Courtney Hodges 1944-08-01 1945-06-01", """
1944-06-06 49.37 -0.87 Omaha and Utah beaches
1944-06-26 49.63 -1.62 Cherbourg
1944-07-18 49.12 -1.09 Saint-Lô
1944-07-25 49.10 -1.20 Cobra breakout
1944-08-07 48.65 -0.95 Mortain
1944-08-25 48.86 2.35 Paris
1944-09-04 50.60 3.90 Mons pocket
1944-09-12 50.77 6.08 Aachen; West Wall
1944-10-21 50.77 6.08 Aachen taken
1944-11-15 50.70 6.30 Hürtgen Forest
1944-12-16 50.40 6.20 Ardennes (Elsenborn, St Vith)
1945-01-16 50.13 5.90 Houffalize link-up
1945-03-07 50.58 7.24 Remagen bridge
1945-04-01 51.70 8.75 Ruhr pocket closed at Lippstadt
1945-04-18 51.34 12.37 Leipzig
1945-04-25 51.56 13.00 Torgau: meets Red Army
"""),
F("us-3rd-army", "US Third Army", "USA", "A", "George S. Patton 1944-01-26 1945-10-07", """
1944-08-01 48.70 -1.40 Activated at Avranches
1944-08-07 48.10 -1.68 Brittany: Rennes
1944-08-13 48.43 0.09 Argentan
1944-08-25 48.40 3.00 Seine at Melun
1944-08-31 49.16 5.38 Verdun; out of fuel on the Meuse
1944-09-15 48.69 6.18 Nancy
1944-11-22 49.12 6.18 Metz falls
1944-12-19 49.80 5.70 Turns north to relieve Bastogne
1944-12-26 50.00 5.72 Bastogne relieved
1945-02-20 49.75 6.64 Trier
1945-03-22 49.90 8.30 Rhine at Oppenheim
1945-04-04 50.80 10.50 Thuringia; Ohrdruf, Buchenwald
1945-04-23 49.30 12.50 Bavaria
1945-05-06 49.75 13.38 Pilsen; into Austria (Linz)
"""),
F("us-7th-army", "US Seventh Army", "USA", "A", "George S. Patton 1943-07-10 1944-01-01; Alexander Patch 1944-03-02 1945-06-01", """
1943-07-10 37.06 14.25 Husky: Gela and Licata
1943-07-22 38.12 13.36 Palermo
1943-08-17 38.19 15.55 Messina
1944-08-15 43.30 6.70 Dragoon: Côte d'Azur
1944-08-28 43.30 5.37 Marseille and Toulon
1944-09-03 45.76 4.84 Lyon
1944-09-15 47.30 6.10 Besançon
1944-11-23 48.58 7.75 Strasbourg
1945-01-05 48.95 7.70 Nordwind
1945-03-20 49.20 7.60 Saar-Palatinate
1945-04-20 49.45 11.08 Nuremberg
1945-04-30 48.14 11.58 Munich; Dachau
1945-05-04 47.80 12.40 Berchtesgaden; Brenner link-up with 5th Army
"""),
F("us-9th-army", "US Ninth Army", "USA", "A", "William Hood Simpson 1944-05-22 1945-10-10", """
1944-09-05 48.39 -4.49 Brest siege (VIII Corps)
1944-10-01 50.30 5.80 Ardennes sector
1944-11-16 50.90 6.20 Roer offensive (Queen)
1945-02-23 51.00 6.30 Grenade: Roer crossing
1945-03-24 51.60 6.70 Rhine crossing (Flashpoint)
1945-04-01 51.70 8.75 Ruhr encircled
1945-04-12 52.10 11.70 Elbe at Magdeburg
1945-05-04 52.50 11.80 Halts on the Elbe
"""),
F("us-5th-army", "US Fifth Army", "USA", "A", "Mark W. Clark 1943-01-05 1944-12-16; Lucian Truscott 1944-12-16 1945-07-01", """
1943-01-05 35.70 -0.63 Activated at Oujda/Oran
1943-09-09 40.50 14.95 Salerno landings
1943-10-01 40.85 14.27 Naples
1943-10-13 41.10 14.30 Volturno crossing
1943-12-15 41.40 13.90 Winter Line; San Pietro
1944-01-22 41.45 12.62 Anzio landing
1944-02-15 41.49 13.81 Monte Cassino
1944-05-23 41.50 12.70 Anzio breakout
1944-06-04 41.90 12.50 Rome
1944-07-19 43.70 10.40 Arno; Pisa, Livorno
1944-09-10 44.10 11.25 Gothic Line: Futa and Giogo passes
1944-10-25 44.30 11.40 Halted south of Bologna
1945-04-14 44.30 11.10 Spring offensive
1945-04-21 44.49 11.34 Bologna
1945-04-29 45.46 9.19 Milan; Po valley
1945-05-04 47.00 11.50 Brenner Pass
"""),
F("15th-army-group", "Allied 15th Army Group / Allied Armies in Italy", "GBR", "A", "Harold Alexander 1943-07-10 1944-12-12; Mark W. Clark 1944-12-16 1945-07-01", """
1943-07-10 36.80 14.50 Sicily (Husky)
1943-09-09 40.50 14.95 Italy: Salerno and Calabria
1943-11-15 41.20 14.00 Caserta HQ; Winter Line
1944-05-11 41.40 13.70 Diadem
1944-06-04 41.90 12.50 Rome
1944-08-25 43.80 11.80 Olive: Gothic Line
1945-04-09 44.40 11.80 Grapeshot
1945-05-02 45.40 11.20 German surrender in Italy
"""),
F("18th-army-group", "Allied 18th Army Group (Tunisia)", "GBR", "A", "Harold Alexander 1943-02-19 1943-05-13", """
1943-02-19 35.20 8.70 Kasserine crisis
1943-03-20 33.80 10.00 Mareth
1943-04-07 34.50 9.90 Wadi Akarit; link-up with US II Corps
1943-05-07 36.80 10.18 Tunis and Bizerte taken
1943-05-13 36.90 10.80 Axis surrender
"""),
F("uk-8th-army", "British Eighth Army", "GBR", "A", "Alan Cunningham 1941-09-26 1941-11-26; Neil Ritchie 1941-11-26 1942-06-25; Claude Auchinleck 1942-06-25 1942-08-13; Bernard Montgomery 1942-08-13 1943-12-31; Oliver Leese 1944-01-01 1944-10-01; Richard McCreery 1944-10-01 1945-07-01", """
1941-09-26 31.40 27.20 Formed from Western Desert Force
1941-11-18 31.60 24.70 Crusader
1941-11-26 31.80 23.90 Sidi Rezegh; Ritchie takes over
1941-12-10 32.08 23.96 Tobruk relieved
1941-12-24 32.12 20.07 Benghazi
1942-02-06 32.60 23.00 Gazala line
1942-06-14 31.90 23.50 Gazala lost; retreat
1942-06-28 31.35 27.24 Mersa Matruh
1942-07-01 30.83 28.95 First Alamein
1942-08-31 30.70 28.95 Alam el Halfa
1942-10-23 30.83 28.95 Second Alamein
1942-11-13 32.08 23.96 Tobruk
1942-11-20 32.12 20.07 Benghazi
1943-01-23 32.90 13.18 Tripoli
1943-03-20 33.50 10.30 Mareth
1943-04-06 34.10 10.00 Wadi Akarit
1943-05-12 36.10 10.40 Enfidaville
1943-07-10 36.80 15.10 Sicily: east coast
1943-08-17 38.19 15.55 Messina
1943-09-03 38.20 15.70 Calabria (Baytown)
1943-11-20 42.10 14.70 Sangro
1943-12-28 42.35 14.40 Ortona
1944-05-11 41.40 13.80 Diadem: Cassino and the Liri valley
1944-06-20 43.10 12.10 Lake Trasimene
1944-08-04 43.77 11.25 Florence
1944-09-21 44.06 12.57 Rimini
1944-12-16 44.29 11.88 Faenza
1945-04-18 44.60 11.85 Argenta Gap
1945-05-02 45.65 13.77 Trieste
"""),
F("uk-western-desert-force", "Western Desert Force", "GBR", "A", "Richard O'Connor 1940-06-17 1941-04-07", """
1940-06-14 31.55 25.10 Fort Capuzzo raid
1940-09-16 31.35 27.24 Falls back to Mersa Matruh
1940-12-09 31.60 26.00 Compass: Sidi Barrani
1941-01-05 31.76 25.10 Bardia
1941-01-22 32.08 23.96 Tobruk
1941-02-07 31.20 20.20 Beda Fomm
1941-04-07 32.50 22.60 O'Connor captured; retreat
""", kind="corps"),
F("uk-1st-army", "British First Army", "GBR", "A", "Kenneth Anderson 1942-08-09 1943-05-13", """
1942-11-08 36.76 3.06 Torch: Algiers
1942-11-28 36.80 9.80 Tebourba; Tunis race fails
1942-12-24 36.75 9.75 Longstop Hill
1943-02-26 36.70 9.30 Ochsenkopf
1943-04-22 36.80 9.70 Vulcan offensive
1943-05-07 36.80 10.18 Tunis
"""),
F("us-ii-corps-africa", "US II Corps (North Africa & Sicily)", "USA", "A", "Lloyd Fredendall 1942-11-08 1943-03-06; George S. Patton 1943-03-06 1943-04-15; Omar Bradley 1943-04-15 1943-09-01", """
1942-11-08 35.70 -0.63 Torch: Oran
1943-02-19 35.27 8.75 Kasserine Pass
1943-03-23 34.43 8.78 El Guettar
1943-05-09 37.27 9.87 Bizerte
1943-07-10 37.00 14.30 Sicily: Gela
1943-08-17 38.20 14.90 North coast toward Messina
""", kind="corps"),
F("uk-2nd-army", "British Second Army", "GBR", "A", "Miles Dempsey 1944-01-26 1945-06-01", """
1944-06-06 49.33 -0.40 Gold, Juno and Sword beaches
1944-06-26 49.15 -0.55 Epsom
1944-07-09 49.18 -0.37 Caen (north half)
1944-07-18 49.12 -0.30 Goodwood
1944-07-30 49.00 -0.85 Bluecoat
1944-09-03 50.85 4.35 Brussels
1944-09-04 51.22 4.40 Antwerp
1944-09-17 51.70 5.70 Market Garden
1944-11-20 51.30 5.90 Maas
1945-03-24 51.65 6.60 Rhine crossing
1945-04-19 53.10 10.40 Lüneburg
1945-05-02 53.55 9.99 Hamburg; Lübeck
"""),
F("ca-1st-army", "First Canadian Army", "CAN", "A", "Harry Crerar 1944-03-20 1945-07-30", """
1944-07-23 49.15 -0.30 Operational in Normandy
1944-08-08 49.00 -0.25 Totalize
1944-08-14 48.95 -0.15 Tractable; Falaise
1944-09-01 49.93 1.08 Dieppe
1944-09-22 50.73 1.61 Boulogne and Calais
1944-10-02 51.35 4.30 Scheldt
1944-11-08 51.50 3.60 Walcheren
1945-02-08 51.75 6.00 Veritable: Reichswald
1945-04-12 52.20 6.00 Apeldoorn; northern Netherlands
1945-05-05 52.70 7.30 German surrender in NW Europe
"""),
F("fr-1st-army-1944", "French First Army (1944–45)", "FRA", "A", "Jean de Lattre de Tassigny 1944-08-15 1945-07-29", """
1944-08-16 43.20 6.50 Lands in Provence (Army B)
1944-08-28 43.30 5.37 Toulon and Marseille liberated
1944-09-12 47.30 5.00 Dijon
1944-11-20 47.75 7.34 Mulhouse
1945-02-09 48.08 7.36 Colmar pocket cleared
1945-04-02 49.00 8.40 Rhine crossing at Speyer; Karlsruhe
1945-04-20 48.78 9.18 Stuttgart
1945-05-05 47.50 9.75 Ulm; Austria (Arlberg)
"""),
F("pl-2nd-corps", "Polish II Corps", "POL", "A", "Władysław Anders 1943-07-21 1945-05-09", """
1942-08-15 37.47 49.46 Anders' Army evacuated from the USSR via Krasnovodsk to Pahlevi, Persia
1942-09-15 35.47 44.39 Army in the East concentrates in Iraq (Kirkuk–Khanaqin)
1943-07-21 35.47 44.39 II Corps formed in Iraq
1943-09-15 32.00 34.90 Moves to Palestine for training
1943-12-21 40.63 17.94 Lands in southern Italy (Taranto)
1944-05-11 41.49 13.81 Monte Cassino
1944-05-18 41.49 13.81 Monastery taken
1944-07-18 43.62 13.51 Ancona
1944-08-25 43.90 12.90 Gothic Line, Pesaro
1945-04-21 44.49 11.34 Bologna
""", kind="corps"),
F("fr-armee-alpes-1940", "French Army of the Alps", "FRA", "A", "René Olry 1939-12-01 1940-06-25", """
1940-06-10 45.20 6.70 Alpine front
1940-06-21 43.78 7.50 Italian offensive at Menton repulsed
1940-06-25 45.18 5.72 Armistice
"""),
F("it-army-group-west-1940", "Italian Army Group West", "ITA", "X", "Umberto di Savoia 1940-06-10 1940-06-25", """
1940-06-10 45.00 7.20 Alpine front
1940-06-21 44.40 7.20 Offensive in the Alps
1940-06-24 43.78 7.50 Menton
1940-06-25 45.00 7.20 Franco-Italian armistice
""", kind="army group"),
F("gr-army-epirus", "Greek Army (Epirus & W. Macedonia)", "GRC", "A", "Alexandros Papagos 1940-10-28 1941-04-23", """
1940-10-28 39.60 20.80 Italian invasion
1940-11-14 40.50 20.80 Counteroffensive
1940-11-22 40.62 20.78 Korçë
1940-12-08 39.87 20.00 Gjirokastër; Sarandë
1941-01-10 40.30 20.00 Klisura Pass
1941-04-06 41.30 23.30 Metaxas Line (Germany attacks)
1941-04-20 39.70 20.85 Epirus army surrenders
"""),
F("yu-army-1941", "Royal Yugoslav Army", "YUG", "A", "Dušan Simović 1941-04-06 1941-04-17", """
1941-04-06 44.80 20.45 Invasion of Yugoslavia
1941-04-10 45.81 15.98 Zagreb lost
1941-04-12 44.80 20.45 Belgrade lost
1941-04-17 43.85 18.40 Capitulation
"""),
F("yu-partisans", "Yugoslav Partisans (main operational group)", "YUG", "A", "Josip Broz Tito 1941-07-04 1945-05-15", """
1941-09-24 43.85 19.84 Užice Republic
1941-12-21 43.50 19.40 Rudo; 1st Proletarian Brigade
1942-11-26 44.80 16.20 Bihać Republic
1943-02-20 43.60 17.90 Neretva
1943-06-10 43.35 18.80 Sutjeska
1943-11-29 44.35 17.27 AVNOJ at Jajce
1944-05-25 44.35 16.50 Drvar raid
1944-10-20 44.80 20.45 Belgrade liberated
1945-04-12 45.10 18.70 Syrmian front broken
1945-05-01 45.65 13.77 Trieste
""", kind="army group"),
F("home-fleet", "Royal Navy Home Fleet", "GBR", "A", "Charles Forbes 1938-04-12 1940-12-02; John Tovey 1940-12-02 1943-05-08; Bruce Fraser 1943-05-08 1944-06-14; Henry Moore 1944-06-14 1945-11-24", """
1939-09-03 58.85 -3.10 Scapa Flow
1939-10-14 58.85 -3.10 Royal Oak sunk at Scapa; fleet disperses
1939-11-25 62.00 -4.00 Hunt for Scharnhorst after Rawalpindi
1940-04-09 62.00 4.50 Norway: covers landings
1940-04-13 68.40 16.80 Second Battle of Narvik
1940-06-08 68.50 4.00 Glorious sunk
1941-05-24 63.30 -32.00 Hunt for Bismarck (Denmark Strait)
1941-05-27 48.17 -16.20 Bismarck sunk
1942-03-09 68.00 10.00 Tirpitz attacked off Lofoten
1942-07-04 74.00 25.00 PQ 17
1942-12-31 73.00 30.00 Barents Sea
1943-12-26 72.50 28.00 North Cape: Scharnhorst sunk
1944-04-03 70.00 23.30 Operation Tungsten vs Tirpitz
1944-06-06 49.50 -0.80 Neptune support
1945-05-08 58.85 -3.10 Scapa Flow
""", kind="fleet", src=SN),
F("force-h", "Force H", "GBR", "A", "James Somerville 1940-06-28 1942-03-01; Edward Syfret 1942-01-01 1943-01-01; Algernon Willis 1943-03-01 1943-10-01", """
1940-06-28 36.14 -5.35 Formed at Gibraltar
1940-07-03 35.72 -0.62 Mers-el-Kébir
1940-09-23 14.70 -17.40 Dakar
1940-11-27 37.80 9.00 Cape Spartivento
1941-02-09 44.40 8.90 Bombards Genoa
1941-05-26 48.50 -16.50 Ark Royal's Swordfish cripple Bismarck
1941-07-21 37.50 6.00 Malta convoys (Substance)
1941-11-14 36.10 -4.90 Ark Royal sunk
1942-05-05 -12.30 49.30 Madagascar (Ironclad)
1942-08-11 37.80 4.00 Pedestal
1942-11-08 36.80 0.50 Torch
1943-07-10 36.50 16.00 Husky cover
1943-09-09 40.20 14.60 Avalanche cover
1943-10-01 36.14 -5.35 Disbanded
""", kind="fleet", src=SN),
F("mediterranean-fleet", "Royal Navy Mediterranean Fleet", "GBR", "A", "Andrew Cunningham 1939-06-01 1942-04-01; Henry Harwood 1942-04-20 1943-02-01; Andrew Cunningham 1943-02-20 1943-10-15; John Cunningham 1943-10-15 1946-01-01", """
1939-09-03 31.20 29.90 Alexandria
1940-07-09 38.00 17.50 Battle of Calabria
1940-11-11 40.47 17.23 Taranto raid
1941-03-28 35.50 21.80 Cape Matapan
1941-04-21 32.90 13.20 Bombards Tripoli
1941-05-22 35.70 24.00 Crete evacuation; heavy losses
1941-12-19 31.20 29.90 Italian frogmen cripple battleships at Alexandria
1942-03-22 33.70 18.00 Second Sirte
1942-06-15 34.50 21.00 Vigorous convoy
1943-07-10 36.80 15.50 Husky
1943-09-10 35.90 14.50 Italian fleet surrenders at Malta
1944-08-15 43.20 6.70 Dragoon
1944-10-15 37.94 23.64 Piraeus; Greece reoccupied
1945-05-08 40.80 14.30 Naples
""", kind="fleet", src=SN),
F("regia-marina-battle-fleet", "Italian battle fleet (Regia Marina)", "ITA", "X", "Inigo Campioni 1939-12-01 1940-12-08; Angelo Iachino 1940-12-09 1943-04-05; Carlo Bergamini 1943-04-05 1943-09-09", """
1940-06-10 40.47 17.23 Taranto
1940-07-09 38.00 17.50 Battle of Calabria
1940-11-11 40.47 17.23 Taranto raid
1940-11-27 38.00 9.00 Cape Spartivento
1941-03-28 35.50 21.80 Matapan
1941-12-17 33.50 18.00 First Sirte
1942-03-22 33.70 18.00 Second Sirte
1942-06-15 35.00 19.00 Mid-June convoy battles
1943-01-01 44.40 8.90 Fleet at La Spezia/Genoa
1943-09-09 41.20 8.80 Sails to surrender; Roma sunk
1943-09-10 35.90 14.50 Surrenders at Malta
""", kind="fleet", src=SN),
F("kriegsmarine-surface-group", "Kriegsmarine battle group (Bismarck, Tirpitz, Scharnhorst)", "DEU", "X", "Günther Lütjens 1940-06-18 1941-05-27; Otto Ciliax 1942-02-11 1942-02-13", """
1940-01-25 53.50 8.10 Wilhelmshaven
1940-06-08 68.50 4.00 Operation Juno: Glorious sunk
1941-03-01 45.00 -40.00 Operation Berlin (Scharnhorst, Gneisenau)
1941-03-22 48.38 -4.49 Brest
1941-05-24 63.30 -32.00 Bismarck sinks Hood
1941-05-27 48.17 -16.20 Bismarck sunk
1942-02-12 51.00 1.50 Channel Dash
1942-03-15 63.50 10.30 Tirpitz in Trondheim fjord
1942-07-05 71.00 22.00 Rösselsprung vs PQ 17
1943-09-08 78.20 15.60 Raid on Spitsbergen
1943-12-26 72.50 28.00 Scharnhorst sunk off North Cape
1944-11-12 69.65 18.95 Tirpitz sunk at Tromsø
""", kind="task force", src=SN),
]
