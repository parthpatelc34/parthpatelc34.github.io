# Major Soviet armies; Finnish, Romanian, Hungarian, Italian, Bulgarian armies.
S = ["Glantz & House, When Titans Clashed 1995", "Axworthy, Third Axis Fourth Ally 1995", "Wikipedia"]


def F(id, n, c, side, cmd, st, kind="army", parent=None):
    d = {"id": id, "n": n, "side": side, "c": c, "kind": kind, "cmd": cmd, "st": st, "src": S}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
F("su-62nd-army", "62nd Army / 8th Guards Army", "SUN", "A", "Vasily Chuikov 1942-09-12 1945-05-09", """
1942-07-15 48.90 43.00 Don bend defence
1942-08-20 48.70 44.20 Falls back on Stalingrad
1942-09-13 48.71 44.51 Defends Stalingrad city
1942-10-14 48.78 44.58 Tractor factory battles
1942-11-11 48.75 44.55 Last German assault
1943-02-02 48.71 44.51 Victory at Stalingrad
1943-04-16 48.80 37.50 8th Guards Army on the Donets (Izyum)
1943-10-25 48.45 35.04 Dnepropetrovsk/Zaporozhye
1944-04-10 46.48 30.73 Odessa
1944-08-01 51.80 21.60 Magnuszew bridgehead
1945-01-14 51.80 21.40 Vistula–Oder
1945-02-23 52.41 16.93 Poznań taken
1945-04-16 52.60 14.20 Seelow Heights
1945-05-02 52.50 13.38 Berlin: receives Weidling's surrender
""", parent="su-don-front"),
F("su-64th-army", "64th Army / 7th Guards Army", "SUN", "A", "Mikhail Shumilov 1942-08-04 1945-05-09", """
1942-08-10 48.20 43.80 Southern approaches to Stalingrad
1942-09-20 48.55 44.45 Beketovka
1943-01-31 48.71 44.51 Captures Paulus
1943-07-05 50.50 36.80 Kursk southern face (7th Guards)
1943-10-01 49.10 33.40 Dnieper
1944-08-20 47.20 27.60 Iași–Chișinău
1945-02-13 47.50 19.04 Budapest
1945-05-09 49.20 16.60 Brno/Prague
"""),
F("su-1st-guards-tank-army", "1st Guards Tank Army", "SUN", "A", "Mikhail Katukov 1943-01-30 1945-05-09", """
1943-07-05 50.90 36.50 Kursk: Oboyan axis
1943-08-05 50.60 36.00 Belgorod-Kharkov
1944-01-10 49.40 28.80 Zhitomir-Berdichev
1944-03-25 48.70 26.60 Chernovtsy; Hube's pocket
1944-07-20 50.40 24.20 Lvov–Sandomierz
1944-08-15 51.80 21.60 Magnuszew
1945-01-20 52.40 17.20 Vistula–Oder: Poznań, Łódź
1945-03-05 54.00 15.60 Kolberg, Pomerania
1945-04-16 52.60 14.30 Seelow
1945-05-02 52.50 13.38 Berlin
"""),
F("su-2nd-guards-tank-army", "2nd Guards Tank Army", "SUN", "A", "Semyon Bogdanov 1943-01-01 1945-05-09", """
1943-07-05 52.30 36.30 Kursk north
1943-09-15 51.40 33.40 Chernigov-Pripyat
1944-03-10 48.80 30.20 Uman
1944-07-24 51.25 22.57 Lublin liberated
1944-07-31 52.20 21.20 Radzymin/Wołomin before Warsaw
1945-01-20 52.40 18.60 Vistula–Oder
1945-02-15 53.10 15.40 Pomerania
1945-04-20 52.65 13.40 Berlin from the north
1945-05-02 52.52 13.30 Berlin
"""),
F("su-3rd-guards-tank-army", "3rd Guards Tank Army", "SUN", "A", "Pavel Rybalko 1943-05-14 1945-05-09", """
1943-07-26 53.00 36.20 Orel
1943-09-22 49.70 31.50 Bukrin bridgehead
1943-11-03 50.60 30.50 Lyutezh; Kiev liberated
1944-03-20 49.60 26.90 Proskurov
1944-07-20 49.84 24.03 Lviv
1945-01-19 50.20 19.00 Upper Silesia
1945-04-16 51.60 14.70 Neisse; Cottbus
1945-04-25 52.40 13.30 Berlin from the south
1945-05-09 50.08 14.42 Prague
"""),
F("su-4th-tank-army", "4th (Guards) Tank Army", "SUN", "A", "Dmitry Lelyushenko 1944-03-17 1945-05-09", """
1943-07-26 53.00 35.80 Orel
1944-03-20 49.40 26.60 Kamenets-Podolsky
1944-07-20 49.84 24.03 Lviv
1945-01-15 50.70 20.50 Vistula–Oder: Kielce
1945-02-10 51.20 15.30 Lower Silesia
1945-04-25 52.40 13.00 Encircles Berlin from the west (Ketzin)
1945-05-09 50.08 14.42 Prague
"""),
F("su-5th-guards-tank-army", "5th Guards Tank Army", "SUN", "A", "Pavel Rotmistrov 1943-02-22 1944-08-08; Vasily Volsky 1944-08-08 1945-04-01", """
1943-07-12 51.03 36.73 Prokhorovka
1943-08-23 49.99 36.23 Kharkov
1944-02-17 49.30 31.40 Korsun
1944-03-20 47.80 28.80 Bessarabia
1944-06-26 54.50 30.40 Bagration: Orsha–Minsk
1944-07-13 54.69 25.28 Vilnius
1945-01-26 54.10 19.40 Elbing; East Prussia cut off
1945-04-01 54.35 18.65 Danzig
"""),
F("su-6th-guards-tank-army", "6th Guards Tank Army", "SUN", "A", "Andrei Kravchenko 1944-01-20 1945-05-09", """
1944-02-10 49.30 31.40 Korsun
1944-08-20 47.20 27.60 Iași–Chișinău
1944-08-31 44.43 26.10 Bucharest
1944-10-20 47.50 21.60 Debrecen
1945-03-20 47.30 18.30 Vienna offensive
1945-04-13 48.21 16.37 Vienna
1945-05-09 49.60 15.60 Prague
"""),
F("su-2nd-shock-army", "2nd Shock Army", "SUN", "A", "Andrey Vlasov 1942-04-20 1942-07-12; Ivan Fedyuninsky 1943-12-01 1945-05-09", """
1942-01-07 58.90 31.60 Lyuban offensive
1942-03-20 58.80 31.40 Cut off at Myasnoy Bor
1942-06-25 58.90 31.30 Destroyed; Vlasov captured
1943-01-18 59.90 31.10 Iskra
1944-01-14 59.90 29.20 Oranienbaum breakout
1944-02-15 59.38 28.20 Narva
1944-09-22 59.44 24.75 Tallinn
1945-02-10 53.80 18.80 East Pomerania
1945-05-05 54.30 13.10 Stralsund/Rügen
"""),
F("su-5th-shock-army", "5th Shock Army", "SUN", "A", "Nikolai Berzarin 1944-05-01 1945-05-09", """
1942-12-20 48.30 43.00 Formed for Stalingrad outer front
1943-07-17 47.80 38.80 Mius
1944-04-10 46.48 30.73 Odessa
1944-08-25 47.00 28.85 Chișinău
1945-01-14 51.80 21.50 Magnuszew
1945-02-02 52.60 14.60 Oder at Kienitz
1945-04-21 52.50 13.60 Berlin
1945-05-02 52.52 13.40 Berlin centre
"""),
F("su-1st-shock-army", "1st Shock Army", "SUN", "A", "Vasily Kuznetsov 1941-11-25 1942-05-01", """
1941-11-28 56.33 37.50 Yakhroma counterattack
1941-12-15 56.33 36.70 Klin liberated
1942-02-25 57.30 32.00 Demyansk
1944-07-15 57.40 27.60 Baltic
1945-01-01 56.70 22.40 Courland
"""),
F("su-16th-army", "16th Army / 11th Guards Army", "SUN", "A", "Konstantin Rokossovsky 1941-08-11 1942-07-08; Ivan Bagramyan 1942-07-08 1943-11-25; Kuzma Galitsky 1943-11-25 1945-05-09", """
1941-08-10 54.78 32.05 Smolensk
1941-10-20 55.90 35.90 Volokolamsk
1941-12-01 55.90 37.00 Kryukovo, Moscow
1942-01-15 55.80 35.90 Moscow counteroffensive
1943-07-12 53.70 35.20 11th Guards Army: Kutuzov
1944-06-23 54.50 30.40 Bagration: Orsha
1944-10-16 54.40 22.30 Gumbinnen
1945-04-09 54.71 20.51 Königsberg
"""),
F("su-21st-army", "21st Army / 6th Guards Army", "SUN", "A", "Ivan Chistyakov 1942-10-15 1945-05-09", """
1942-11-19 49.40 43.00 Uranus: Kletskaya
1943-02-02 48.70 44.40 Stalingrad
1943-07-05 50.90 36.50 Kursk: Oboyan (6th Guards)
1944-06-23 55.30 29.80 Vitebsk
1944-10-10 55.80 21.80 Memel
1945-02-15 56.70 22.40 Courland
"""),
F("su-65th-army", "65th Army", "SUN", "A", "Pavel Batov 1942-10-22 1945-05-09", """
1942-11-19 49.30 43.50 Uranus
1943-01-10 48.70 44.10 Ring
1943-07-05 52.00 35.50 Kursk salient
1943-11-20 52.40 30.40 Gomel-Rechitsa
1944-06-24 52.90 29.30 Bobruisk
1944-09-01 52.60 21.20 Narew, Serock
1945-03-28 54.35 18.65 Danzig
1945-04-26 53.42 14.55 Stettin
"""),
F("su-1st-polish-army", "Polish 1st Army", "POL", "A", "Zygmunt Berling 1944-07-21 1944-10-03; Stanisław Popławski 1944-10-04 1945-05-09", """
1943-10-12 54.20 31.00 Battle of Lenino (1st Division)
1944-07-25 51.40 23.80 Crosses the Bug
1944-09-15 52.25 21.05 Attempts to aid Warsaw Uprising
1945-01-17 52.23 21.01 Enters Warsaw
1945-03-18 54.18 15.58 Kolberg
1945-04-16 52.80 14.20 Oder
1945-05-03 52.80 12.20 Reaches the Elbe
""", parent="su-don-front"),
F("fi-army-of-karelia", "Finnish Army of Karelia", "FIN", "X", "Erik Heinrichs 1941-06-29 1942-01-17; Karl Lennart Oesch 1941-06-29 1944-06-15", """
1941-07-10 62.00 31.00 Continuation War: Ladoga Karelia offensive
1941-08-15 61.70 31.90 Reaches Lake Ladoga
1941-10-01 61.78 34.35 Petrozavodsk taken
1941-12-06 62.90 34.40 Medvezhyegorsk; front stabilises on Svir
1943-06-01 61.30 33.60 Static Svir front
1944-06-21 61.30 33.60 Svir offensive; withdrawal
1944-07-15 61.90 31.00 U-line
1944-09-04 61.90 31.00 Ceasefire
"""),
F("fi-karelian-isthmus", "Finnish Army on the Karelian Isthmus (II/IV Corps)", "FIN", "X", "Carl Gustaf Mannerheim 1939-11-30 1944-09-19; Harald Öhquist 1939-11-30 1940-03-13", """
1939-11-30 60.30 29.30 Winter War: Mannerheim Line
1940-02-11 60.40 29.00 Summa breakthrough
1940-03-13 60.71 28.75 Vyborg; Moscow peace
1941-08-31 60.30 29.30 Recaptures the Isthmus to old border
1944-06-10 60.20 29.40 Soviet Vyborg–Petrozavodsk offensive
1944-06-20 60.71 28.75 Vyborg lost
1944-06-30 60.80 28.90 Tali-Ihantala
1944-09-19 60.90 28.90 Moscow Armistice
1944-10-01 65.75 24.60 Lapland War against Germans (Tornio)
1944-11-15 68.40 23.50 Lapland cleared
""", kind="corps"),
F("ro-3rd-army", "Romanian 3rd Army", "ROU", "X", "Petre Dumitrescu 1941-06-22 1944-08-30", """
1941-06-22 47.80 26.00 Bukovina
1941-07-05 48.29 25.93 Chernivtsi retaken
1941-10-01 47.20 35.00 Nogai steppe; Sea of Azov
1942-01-01 45.00 34.10 Crimea
1942-08-20 47.20 39.50 Kuban
1942-10-05 49.40 42.60 Don front, Serafimovich
1942-11-19 49.40 42.80 Shattered by Uranus
1942-12-15 48.50 41.00 Chir river
1943-08-01 46.80 35.00 Lower Dnieper
1944-08-30 46.30 29.50 Dnister; destroyed
"""),
F("ro-4th-army", "Romanian 4th Army", "ROU", "X", "Nicolae Ciupercă 1941-06-22 1941-09-09; Iosif Iacobici 1941-09-09 1941-10-16; Constantin Constantinescu-Claps 1942-03-01 1943-02-01", """
1941-06-22 47.20 27.60 Prut
1941-08-08 46.60 30.20 Siege of Odessa begins
1941-10-16 46.48 30.73 Odessa taken
1942-09-01 48.00 44.40 South of Stalingrad, Kalmyk steppe
1942-11-20 47.90 44.20 Broken by Uranus southern pincer
1944-08-20 47.40 26.80 Iași
1944-09-15 46.50 23.50 Fights Hungarians in Transylvania (Allied side)
1945-04-20 48.40 18.60 Slovakia
"""),
F("hu-2nd-army", "Hungarian 2nd Army", "HUN", "X", "Gusztáv Jány 1942-04-01 1943-08-05", """
1942-06-28 51.70 37.20 Case Blue
1942-08-01 51.00 39.30 Don south of Voronezh
1943-01-12 50.90 39.40 Ostrogozhsk–Rossosh offensive; collapse
1943-02-01 50.40 37.50 Retreat west
1943-04-01 51.70 36.20 Withdrawn home
1944-10-01 46.50 23.80 Transylvania
"""),
F("hu-1st-army", "Hungarian 1st Army", "HUN", "X", "Géza Lakatos 1944-04-01 1944-08-01; Béla Miklós 1944-08-01 1944-10-16", """
1944-04-15 48.60 24.50 Galicia, Kolomyia
1944-07-25 48.80 24.20 Lvov-Sandomierz retreat
1944-09-15 48.60 23.50 Carpathians; Uzhok
1944-11-15 48.70 21.25 Košice
1945-01-15 49.00 20.00 Slovakia
1945-05-08 49.70 16.10 Surrenders in Moravia
"""),
F("hu-3rd-army", "Hungarian 3rd Army", "HUN", "X", "József Heszlényi 1944-09-01 1945-04-01", """
1944-09-15 46.25 20.15 Banat counterattack
1944-10-10 46.80 20.00 Tisza
1944-12-10 47.10 19.10 South of Budapest
1945-03-20 47.30 17.50 Balaton–Danube
1945-05-08 48.10 15.00 Surrenders in Austria
"""),
F("it-8th-army", "Italian 8th Army (ARMIR)", "ITA", "X", "Italo Gariboldi 1942-07-09 1943-03-31", """
1941-08-01 47.80 32.00 CSIR enters Ukraine
1941-10-20 48.00 37.80 Donbas (CSIR)
1942-07-15 48.70 39.20 ARMIR formed, Voroshilovgrad
1942-08-20 49.70 41.10 Middle Don (First defensive battle)
1942-12-16 49.80 40.40 Little Saturn breaks front
1943-01-20 50.20 39.60 Alpini corps retreat; Nikolayevka
1943-01-26 50.36 38.85 Nikolayevka breakout
1943-03-31 50.40 30.50 Withdrawn to Italy
"""),
F("it-10th-army", "Italian 10th Army", "ITA", "X", "Mario Berti 1940-06-10 1940-12-23; Giuseppe Tellera 1940-12-23 1941-02-07", """
1940-06-10 32.10 23.50 Libya; border skirmishes
1940-09-13 31.60 25.10 Invasion of Egypt
1940-09-16 31.63 26.00 Halts at Sidi Barrani
1940-12-09 31.60 25.90 Operation Compass: camps overrun
1941-01-05 31.76 25.10 Bardia falls
1941-01-22 32.08 23.96 Tobruk falls
1941-02-07 31.20 20.20 Destroyed at Beda Fomm
"""),
F("it-5th-army-libya", "Italian 5th Army (Libya)", "ITA", "X", "Italo Gariboldi 1940-06-10 1941-07-01", """
1940-06-10 32.90 13.18 Tripolitania facing Tunisia
1941-02-15 31.20 16.60 Sirte line
1941-06-01 32.90 13.18 Garrison, Tripoli
"""),
F("it-9th-11th-albania", "Italian armies in Albania (9th/11th)", "ITA", "X", "Sebastiano Visconti Prasca 1940-10-28 1940-11-09; Ubaldo Soddu 1940-11-09 1940-12-30; Ugo Cavallero 1940-12-30 1941-04-23", """
1940-10-28 40.10 20.30 Invasion of Greece from Albania
1940-11-08 39.90 20.70 Defeated in the Pindus
1940-11-22 40.62 20.78 Korçë lost
1940-12-15 40.20 20.10 Gjirokastër lost; front near Tepelenë
1941-03-09 40.30 20.10 Spring offensive fails
1941-04-23 39.70 20.85 Greek surrender after German invasion
"""),
F("it-2nd-army", "Italian 2nd Army", "ITA", "X", "Vittorio Ambrosio 1941-04-06 1942-01-20; Mario Roatta 1942-01-20 1943-02-05; Mario Robotti 1943-02-05 1943-09-08", """
1941-04-06 45.90 13.70 Invades Yugoslavia from Julian March
1941-04-11 45.33 14.44 Rijeka-Sušak; Ljubljana
1941-04-17 43.50 16.40 Split; Dalmatia
1942-07-01 46.05 14.51 Anti-partisan operations, Slovenia
1943-01-20 44.00 17.20 Case White (Neretva)
1943-09-08 45.33 14.44 Armistice; dissolved
"""),
F("it-6th-army-sicily", "Italian 6th Army (Sicily)", "ITA", "X", "Alfredo Guzzoni 1943-05-20 1943-08-17", """
1943-07-10 37.10 14.20 Allied landings (Husky)
1943-07-15 37.50 14.30 Falls back to Etna line
1943-08-05 37.80 14.80 Etna line
1943-08-17 38.19 15.55 Messina; evacuation
"""),
F("bg-1st-army", "Bulgarian 1st Army", "BGR", "A", "Vladimir Stoychev 1944-09-09 1945-05-09", """
1944-10-08 42.70 23.30 Joins Soviet side, Niš operation
1944-11-15 42.13 21.71 Kosovo; Kumanovo
1945-03-06 46.20 18.10 Drava; Lake Balaton
1945-05-09 46.60 15.60 Reaches Austria (Klagenfurt area)
"""),
]
