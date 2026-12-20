# More corps and divisions with famous moves: Europe and Mediterranean (supplement to moves_corps1).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moves_corps1 import F, S_DE, S_EF, S_NW, S_US, S_UK, S_IT, S_SU, S_DA  # noqa

FORCES = [
F("de-2nd-panzer-division", "2nd Panzer Division", "X", "DEU", "division", "Rudolf Veiel 1938-01-01 1942-02-17; Heinrich Freiherr von Lüttwitz 1944-02-05 1944-08-31; Meinrad von Lauchert 1944-12-15 1945-03-20", """
1940-05-10 49.90 6.10 Ardennes with XIX Panzer Corps
1940-05-13 49.70 4.90 Meuse at Donchery
1940-05-20 50.10 1.83 First to the Channel at Abbeville / Noyelles
1941-04-09 40.63 22.94 Greece: Salonika
1941-10-10 54.80 34.50 Typhoon, Vyazma
1941-12-01 56.10 37.40 Moscow canal front
1944-06-13 49.10 -0.70 Normandy: Caumont
1944-08-20 48.85 0.00 Falaise pocket
1944-12-16 50.10 6.10 Ardennes: Clervaux
1944-12-24 50.26 5.06 Celles, 9 km from the Meuse; destroyed by US 2nd Armored
""", src=S_NW),
F("de-10th-panzer-division", "10th Panzer Division", "X", "DEU", "division", "Ferdinand Schaal 1939-09-01 1941-08-01; Wolfgang Fischer 1941-08-02 1943-02-01; Friedrich von Broich 1943-02-01 1943-05-12", """
1940-05-13 49.70 4.95 Sedan crossing (Wadelincourt)
1940-05-15 49.55 4.90 Stonne
1940-05-26 50.95 1.85 Calais captured
1941-10-14 55.50 35.50 Borodino with Das Reich
1942-11-12 36.80 10.18 Air-ferried to Tunisia
1942-12-01 36.73 9.20 Tebourba
1943-02-14 34.95 9.80 Sidi Bou Zid
1943-02-21 35.25 8.70 Kasserine/Thala
1943-03-23 34.42 8.78 El Guettar
1943-05-12 37.27 9.87 Surrenders in Tunisia
""", src=S_DA),
F("de-1st-panzer-division-1940", "1st Panzer Division", "X", "DEU", "division", "Rudolf Schmidt 1939-09-01 1939-11-01; Friedrich Kirchner 1939-11-01 1941-07-17; Walter Krüger 1941-07-17 1944-01-01; Werner Marcks 1944-02-01 1944-09-01", """
1939-09-04 50.80 19.10 Poland: Częstochowa to Warsaw
1940-05-13 49.70 4.94 Sedan crossing (Glaire)
1940-05-20 49.92 2.30 Amiens
1941-06-26 55.87 26.53 Barbarossa: Daugavpils
1941-10-14 56.86 35.90 Kalinin
1943-07-15 37.97 23.73 Greece occupation
1944-02-01 49.50 30.50 Korsun relief
1945-03-06 47.00 18.30 Spring Awakening
""", src=S_EF),
F("de-11th-panzer-division", "11th Panzer Division (Ghost Division)", "X", "DEU", "division", "Hermann Balck 1942-05-16 1943-03-04; Wend von Wietersheim 1944-08-10 1945-05-04", """
1941-04-12 44.82 20.46 Belgrade
1942-12-07 48.60 42.70 Chir river: State Farm 79 under Balck
1943-02-20 48.50 35.50 Manstein's backhand blow
1943-07-05 50.85 36.40 Kursk
1944-02-01 49.30 31.00 Korsun pocket
1944-08-20 43.90 4.90 Southern France: retreat up the Rhône
1944-09-25 48.70 6.70 Lorraine vs US 4th Armored
1945-05-04 49.70 12.90 Surrenders in Bavaria/Bohemia
""", src=S_EF),
F("de-9th-ss-hohenstaufen", "9th SS Panzer Division Hohenstaufen", "X", "DEU", "division", "Wilhelm Bittrich 1943-02-15 1944-06-29; Walter Harzer 1944-07-10 1944-10-10; Sylvester Stadler 1944-10-10 1945-05-08", """
1944-04-05 49.30 26.00 Relieves 1st Panzer Army (Hube's pocket)
1944-06-29 49.10 -0.55 Normandy: Odon counterattack
1944-08-20 48.90 0.20 Opens the Falaise gap from outside
1944-09-17 52.03 5.93 Refitting near Arnhem
1944-09-21 51.98 5.91 Retakes Arnhem bridge
1944-12-20 50.30 5.80 Ardennes
1945-03-06 47.00 18.30 Spring Awakening
1945-05-08 48.30 14.30 Surrenders in Austria
""", src=S_NW),
F("de-1st-mountain-division", "1st Mountain Division (Edelweiss)", "X", "DEU", "division", "Ludwig Kübler 1938-04-01 1940-10-25; Hubert Lanz 1940-10-25 1942-12-20", """
1939-09-15 49.84 24.03 Poland: Lvov
1941-06-30 49.84 24.03 Barbarossa: Lvov
1941-08-07 48.75 30.22 Uman
1942-08-21 43.35 42.44 Swastika planted on Mount Elbrus
1942-09-01 43.60 41.30 Klukhor pass
1943-09-01 40.40 20.70 Balkans: Kefalonia massacre (detachment)
1944-10-20 44.82 20.46 Belgrade retreat
""", src=S_EF),
F("de-6th-army-ll-stalingrad-xiv-pz", "XIV Panzer Corps (Stalingrad)", "X", "DEU", "corps", "Gustav von Wietersheim 1942-03-01 1942-09-15; Hans-Valentin Hube 1942-09-15 1943-01-18", """
1942-07-23 48.70 42.00 Kalach bridgehead battle
1942-08-23 48.80 44.30 Breaks through to the Volga at Rynok
1942-09-15 48.82 44.60 Northern Stalingrad / Spartakovka
1942-10-14 48.78 44.58 Tractor factory assault
1942-11-22 48.80 43.80 Encircled
1943-01-31 48.71 44.50 Destroyed in the Stalingrad pocket
""", parent="de-6th-army", src=S_EF),
F("su-18th-29th-tank-corps-prokhorovka", "18th and 29th Tank Corps (Prokhorovka)", "A", "SUN", "corps", "Boris Bakharov 1943-02-01 1944-01-01; Ivan Kirichenko 1943-02-01 1944-02-01", """
1943-07-09 50.90 37.40 Ordered to Prokhorovka with 5th Guards Tank Army
1943-07-12 51.03 36.73 Prokhorovka: charge against LSSAH
1943-08-05 50.60 36.58 Belgorod liberated
1943-08-23 49.99 36.23 Kharkov liberated
1944-01-28 48.50 32.30 Kirovograd
1944-06-26 54.50 30.40 Bagration: Orsha
1944-07-03 53.90 27.57 Minsk
""", parent="su-5th-guards-tank-army", src=S_SU),
F("su-3rd-guards-tank-corps-bagration", "3rd Guards Tank Corps", "A", "SUN", "corps", "Pavel Rotmistrov 1942-04-01 1943-02-22; Ivan Vovchenko 1943-02-22 1944-12-01", """
1942-11-25 47.80 43.80 Stalingrad counteroffensive (as 7th Tank Corps, Rotmistrov)
1942-12-25 47.88 43.50 Kotelnikovo
1943-07-12 51.00 36.80 Kursk
1944-06-28 54.20 29.20 Bagration: Berezina at Borisov
1944-07-03 53.90 27.57 Minsk
1944-07-13 54.68 25.28 Vilnius
1945-01-20 53.50 20.50 East Prussia
""", src=S_SU),
F("su-4th-mechanized-corps-uranus", "4th Mechanized Corps (Uranus, 3rd Guards Mech)", "A", "SUN", "corps", "Vasily Volsky 1942-09-01 1943-01-01", """
1942-11-20 48.30 44.40 Uranus: attacks from south of Stalingrad
1942-11-22 48.40 43.80 Sovetsky
1942-11-23 48.61 43.69 Meets 4th Tank Corps at Kalach: 6th Army encircled
1942-12-18 48.30 43.90 Holds against Winter Storm on the Myshkova
1943-01-15 47.40 40.20 Pursuit toward Rostov
1943-02-14 47.23 39.70 Rostov liberated
""", parent="su-stalingrad-front", src=S_SU),
F("su-26th-tank-corps-kalach", "26th Tank Corps (Kalach bridge)", "A", "SUN", "corps", "Alexei Rodin 1942-04-01 1942-12-01", """
1942-11-19 49.50 42.80 Uranus: breaks Romanian 3rd Army at Serafimovich
1942-11-21 49.00 43.20 Drives southeast
1942-11-22 48.70 43.60 Lt Col Filippov seizes Don bridge at Kalach by night ruse
1942-11-23 48.61 43.69 Link-up at Sovetsky
1942-12-08 48.60 43.20 Becomes 1st Guards Tank Corps
1943-01-10 48.90 43.60 Operation Ring, Stalingrad
""", parent="su-southwestern-front", src=S_SU),
# --------- US / UK further ---------
F("us-vii-corps", "US VII Corps (Collins)", "A", "USA", "corps", "J. Lawton Collins 1944-02-14 1945-05-08", """
1944-06-06 49.42 -1.18 Utah Beach
1944-06-27 49.64 -1.62 Cherbourg captured
1944-07-25 49.10 -1.10 Cobra breakout
1944-08-20 48.60 -0.60 Falaise pocket south jaw
1944-09-02 50.45 3.95 Mons pocket
1944-10-21 50.78 6.08 Aachen
1944-12-24 50.26 5.20 Ardennes: blocks the Meuse at Celles
1945-03-06 50.94 6.96 Cologne
1945-04-01 51.72 8.75 Ruhr encirclement at Lippstadt/Paderborn
1945-04-25 51.50 12.00 Mulde river
""", parent="us-1st-army", src=S_US),
F("us-xv-corps", "US XV Corps (Haislip)", "A", "USA", "corps", "Wade Haislip 1943-02-15 1945-06-01", """
1944-08-04 48.07 -0.77 Laval, Patton's sweep
1944-08-08 48.00 0.20 Le Mans
1944-08-13 48.43 0.09 Argentan, southern jaw of Falaise gap
1944-08-19 49.00 1.60 Mantes: first Seine crossing
1944-11-23 48.58 7.75 Saverne Gap; 2e DB to Strasbourg
1945-03-20 49.40 7.30 Saar–Palatinate
1945-04-20 49.45 11.08 Nuremberg
1945-04-30 48.14 11.58 Munich
""", parent="us-3rd-army", src=S_US),
F("us-viii-corps", "US VIII Corps (Middleton)", "A", "USA", "corps", "Troy Middleton 1944-03-01 1945-06-01", """
1944-07-03 49.30 -1.50 La Haye-du-Puits
1944-07-28 49.05 -1.45 Coutances
1944-08-01 48.69 -1.36 Avranches into Brittany
1944-09-18 48.39 -4.49 Brest falls
1944-12-16 50.00 5.72 Ardennes: HQ at Bastogne, front shattered
1944-12-19 49.68 5.82 HQ to Neufchâteau
1945-03-25 50.36 7.60 Rhine at Boppard
1945-04-10 50.98 11.32 Weimar region (Buchenwald)
""", parent="us-3rd-army", src=S_US),
F("us-106th-infantry-division", "US 106th Infantry Division", "A", "USA", "division", "Alan Jones 1943-03-15 1944-12-22", """
1944-12-11 50.27 6.40 Takes over Schnee Eifel line
1944-12-16 50.27 6.40 Ardennes: attacked by Volksgrenadiers
1944-12-19 50.25 6.30 Two regiments surrender on the Schnee Eifel
1944-12-21 50.28 6.12 St. Vith defence with 7th Armored
1944-12-23 50.30 6.00 Withdraws behind the Salm
1945-01-15 50.40 5.90 Reconstituting
""", parent="us-1st-army", src=S_US),
F("us-7th-armored-division", "US 7th Armored Division (St. Vith)", "A", "USA", "division", "Lindsay Silvester 1944-03-01 1944-11-01; Robert Hasbrouck 1944-11-01 1945-08-01", """
1944-08-14 48.40 0.10 Lands, joins Third Army
1944-08-25 48.85 2.95 Melun, Seine
1944-09-07 49.16 5.38 Verdun
1944-10-27 51.40 5.80 Peel marshes, Holland
1944-12-17 50.28 6.12 Ardennes: St. Vith
1944-12-23 50.30 5.90 Withdrawal through Vielsalm
1945-01-23 50.28 6.12 Retakes St. Vith
1945-04-15 51.30 8.00 Ruhr
""", parent="us-1st-army", src=S_US),
F("us-9th-armored-ccb-remagen", "US 9th Armored Division (Remagen)", "A", "USA", "division", "John Leonard 1942-10-01 1945-06-01", """
1944-12-16 49.85 6.30 Ardennes: southern shoulder, Echternach–Bastogne
1944-12-21 50.00 5.72 CCB at St. Vith, CCR at Bastogne
1945-02-28 50.70 6.50 Roer
1945-03-07 50.58 7.24 Seizes Ludendorff bridge at Remagen intact
1945-03-25 50.50 7.60 Breakout from Remagen bridgehead
1945-04-15 51.20 12.40 Leipzig
""", parent="us-1st-army", src=S_US),
F("us-10th-mountain-division", "US 10th Mountain Division", "A", "USA", "division", "George Hays 1944-11-23 1945-11-30", """
1945-01-13 43.72 10.40 Arrives Italy at Pisa
1945-02-19 44.18 10.90 Riva Ridge night climb
1945-02-20 44.16 10.92 Monte Belvedere
1945-04-14 44.35 11.00 Spring offensive
1945-04-23 44.96 10.91 Po crossed
1945-04-30 45.80 10.85 Lake Garda
""", parent="us-5th-army", src=S_IT),
F("us-30th-infantry-division", "US 30th Infantry Division 'Old Hickory'", "A", "USA", "division", "Leland Hobbs 1942-09-12 1945-09-01", """
1944-07-07 49.20 -1.10 Vire river crossing
1944-07-25 49.10 -1.10 Cobra; bombed by own aircraft
1944-08-07 48.65 -0.98 Mortain: Hill 317 holds
1944-10-16 50.85 6.10 Aachen encirclement
1944-12-18 50.42 5.90 Ardennes: stops Peiper at Stoumont
1945-03-24 51.68 6.60 Rhine crossing
1945-04-17 52.12 11.63 Magdeburg
""", parent="us-1st-army", src=S_US),
F("us-90th-infantry-division", "US 90th Infantry Division", "A", "USA", "division", "Eugene Landrum 1944-06-13 1944-07-30; Raymond McLain 1944-07-30 1944-10-15; James Van Fleet 1944-10-15 1945-02-15", """
1944-06-06 49.42 -1.18 Utah follow-up
1944-07-10 49.30 -1.40 Mahlmann line
1944-08-19 48.84 0.05 Chambois: closes the Falaise gap with the Poles
1944-09-08 49.11 6.17 Metz approach
1944-11-09 49.43 6.35 Moselle crossing at Koenigsmacker
1945-01-10 50.00 5.90 Ardennes
1945-04-25 49.80 12.40 Flossenbürg
""", parent="us-3rd-army", src=S_US),
F("us-1st-special-service-force", "1st Special Service Force 'Devil's Brigade'", "A", "USA", "division", "Robert Frederick 1942-07-09 1944-06-23", """
1943-08-15 51.95 177.50 Kiska
1943-12-03 41.38 14.02 Monte la Difensa
1944-01-06 41.45 14.00 Monte Majo
1944-02-02 41.45 12.80 Anzio: Mussolini canal
1944-06-04 41.90 12.50 First into Rome
1944-08-15 43.00 6.40 Dragoon: Îles d'Hyères
1944-12-05 43.70 7.25 Disbanded at Menton
""", parent="us-5th-army", src=S_US),
F("uk-xxx-corps", "British XXX Corps", "A", "GBR", "corps", "Willoughby Norrie 1941-11-01 1942-07-07; Oliver Leese 1942-09-10 1943-12-01; Gerard Bucknall 1944-01-01 1944-08-03; Brian Horrocks 1944-08-04 1945-06-01", """
1941-11-18 31.40 24.50 Crusader opens
1942-10-23 30.85 28.90 Alamein: main infantry assault
1943-03-20 33.50 10.30 Mareth
1943-07-10 36.70 15.10 Sicily: Pachino
1944-06-06 49.34 -0.55 Gold Beach
1944-08-30 49.89 2.30 Amiens
1944-09-03 50.85 4.35 Brussels
1944-09-17 51.25 5.40 Market Garden: Joe's bridge, Neerpelt
1944-09-21 51.84 5.86 Nijmegen; stopped at Elst
1944-12-25 50.30 5.10 Ardennes: Meuse
1945-02-08 51.75 6.00 Veritable
1945-04-26 53.08 8.80 Bremen
""", parent="uk-2nd-army", src=S_UK),
F("uk-viii-corps", "British VIII Corps (O'Connor)", "A", "GBR", "corps", "Richard O'Connor 1944-01-21 1944-11-27; Evelyn Barker 1944-12-01 1945-06-01", """
1944-06-26 49.17 -0.55 Epsom
1944-07-18 49.15 -0.25 Goodwood
1944-07-30 49.00 -0.85 Bluecoat
1944-09-20 51.45 5.65 Market Garden east flank
1945-03-24 51.70 6.55 Rhine (Plunder)
1945-04-19 53.20 10.40 Lüneburg; Elbe
1945-05-02 53.87 10.68 Lübeck
""", parent="uk-2nd-army", src=S_UK),
F("uk-xiii-corps-compass", "XIII Corps (Western Desert Force, Compass)", "A", "GBR", "corps", "Richard O'Connor 1940-06-17 1941-04-07; Alfred Godwin-Austen 1941-09-01 1942-02-01; William Gott 1942-02-01 1942-08-07; Brian Horrocks 1942-08-15 1943-06-01; Miles Dempsey 1943-06-01 1943-10-01", """
1940-12-09 31.60 25.90 Compass: Sidi Barrani
1941-01-05 31.76 25.08 Bardia
1941-01-22 32.08 23.95 Tobruk
1941-01-30 32.76 22.64 Derna
1941-02-07 31.20 20.00 Beda Fomm; O'Connor later captured
1941-11-27 32.08 23.95 Crusader: relieves Tobruk
1942-10-23 30.70 28.70 Alamein, southern sector
1943-09-03 38.10 15.65 Reggio: Operation Baytown
""", parent="uk-western-desert-force", src=S_UK),
F("pl-2nd-corps-3rd-carpathian", "3rd Carpathian Rifle Division", "A", "POL", "division", "Bolesław Duch 1943-05-01 1945-05-08", """
1941-08-20 32.08 23.95 Carpathian Brigade at Tobruk
1944-05-12 41.49 13.81 Monte Cassino first assault
1944-05-18 41.49 13.81 Polish flag over the monastery
1944-06-21 43.00 13.70 Adriatic coast
1944-07-18 43.62 13.51 Ancona
1944-09-01 43.90 12.90 Gothic Line, Pesaro
1945-04-21 44.50 11.35 Bologna
""", parent="pl-2nd-corps", src=S_UK),
]
