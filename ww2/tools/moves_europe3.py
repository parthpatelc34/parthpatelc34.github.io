# Soviet fronts.
S = ["Glantz & House, When Titans Clashed 1995", "Erickson, The Road to Stalingrad / The Road to Berlin", "Wikipedia"]


def F(id, n, cmd, st, kind="front", parent=None):
    d = {"id": id, "n": n, "side": "A", "c": "SUN", "kind": kind, "cmd": cmd, "st": st, "src": S}
    if parent:
        d["parent"] = parent
    return d


FORCES = [
F("su-northwestern-front", "Northwestern Front", "Fyodor Kuznetsov 1941-06-22 1941-07-03; Pyotr Sobennikov 1941-07-04 1941-08-23; Pavel Kurochkin 1941-08-23 1942-10-05; Semyon Timoshenko 1942-10-05 1943-03-14; Ivan Konev 1943-03-14 1943-06-22", """
1941-06-22 54.90 23.90 Baltic Special Military District; border battles
1941-06-24 55.40 23.30 Raseiniai tank battle
1941-07-01 56.95 24.10 Riga lost; behind the Dvina
1941-07-14 58.20 30.00 Soltsy counterattack
1941-08-15 57.99 31.35 Staraya Russa counteroffensive
1941-10-01 57.50 32.00 Valdai hills
1942-01-07 57.40 32.00 Demyansk offensive
1942-02-25 57.15 32.40 Demyansk pocket
1943-02-28 57.80 31.70 Demyansk withdrawal pursued
1943-03-15 57.99 31.35 Staraya Russa operation
1943-11-20 57.80 31.40 Disbanded
"""),
F("su-western-front", "Western Front", "Dmitry Pavlov 1941-06-22 1941-06-30; Semyon Timoshenko 1941-07-02 1941-09-12; Ivan Konev 1941-09-12 1941-10-10; Georgy Zhukov 1941-10-10 1942-08-26; Ivan Konev 1942-08-26 1943-02-27; Vasily Sokolovsky 1943-02-28 1944-04-15", """
1941-06-22 53.90 27.55 Western Special MD; HQ Minsk
1941-06-28 53.90 27.55 Białystok–Minsk pocket; front destroyed
1941-07-10 54.80 32.00 Rebuilt; Smolensk
1941-08-30 54.50 33.30 Yelnya offensive
1941-10-02 55.00 34.50 Vyazma catastrophe
1941-10-15 55.50 36.00 Mozhaisk line (Zhukov)
1941-11-20 55.70 37.00 Defence of Moscow (HQ Perkhushkovo)
1941-12-05 55.80 37.30 Moscow counteroffensive
1942-01-08 55.20 35.20 Rzhev-Vyazma offensive
1942-08-04 55.70 34.80 Pogoreloye Gorodishche (Rzhev-Sychevka)
1942-11-25 55.80 34.60 Operation Mars
1943-03-02 55.20 34.30 Rzhev salient retaken
1943-07-12 53.70 35.20 Kutuzov (Orel)
1943-08-07 54.50 33.40 Smolensk offensive
1943-09-25 54.78 32.05 Smolensk liberated
1943-11-15 54.70 30.80 Orsha offensives
1944-04-24 54.70 31.10 Split into 2nd and 3rd Belorussian Fronts
"""),
F("su-southwestern-front", "Southwestern Front", "Mikhail Kirponos 1941-06-22 1941-09-20; Semyon Timoshenko 1941-09-30 1942-07-12; Nikolai Vatutin 1942-10-25 1943-10-20; Rodion Malinovsky 1943-03-27 1943-10-20", """
1941-06-22 50.40 25.20 Kiev Special MD; HQ Ternopil
1941-06-26 50.40 25.70 Dubno-Brody tank counterattack
1941-07-10 50.45 30.52 Kiev defence
1941-09-15 50.20 32.40 Encircled east of Kiev; Kirponos killed
1941-10-15 50.00 37.50 Rebuilt; Kharkov
1942-05-12 49.30 36.50 Second Kharkov; Barvenkovo pocket
1942-07-12 48.70 43.00 Becomes Stalingrad Front
1942-10-25 49.50 42.70 Re-formed (Vatutin) north of the Don
1942-11-19 49.40 42.40 Uranus: Serafimovich bridgehead
1942-11-23 48.60 43.70 Kalach; link-up closes the ring
1942-12-16 49.30 40.40 Little Saturn
1943-01-29 49.00 38.40 Gallop toward Donbas
1943-02-25 48.40 37.50 Defeated by Manstein's backhand blow
1943-07-17 48.60 38.10 Izyum-Barvenkovo; Donbas
1943-09-08 48.00 37.80 Stalino liberated
1943-10-14 47.84 35.14 Zaporozhye; renamed 3rd Ukrainian Front
"""),
F("su-southern-front", "Southern Front", "Ivan Tyulenev 1941-06-25 1941-08-30; Dmitry Ryabyshev 1941-08-30 1941-10-05; Yakov Cherevichenko 1941-10-05 1941-12-24; Rodion Malinovsky 1941-12-24 1942-07-28; Rodion Malinovsky 1943-02-02 1943-03-22; Fyodor Tolbukhin 1943-03-22 1943-10-20", """
1941-06-25 47.00 28.85 Formed on the Prut
1941-07-25 47.20 29.80 Pushed back across the Dniester
1941-08-10 48.75 30.20 Uman pocket (6th, 12th Armies lost)
1941-08-20 46.97 32.00 Mykolaiv, lower Dnieper
1941-10-07 46.90 36.80 Sea of Azov pocket
1941-11-28 47.22 39.72 Rostov counteroffensive liberates Rostov
1942-01-18 48.60 37.20 Barvenkovo-Lozovaya offensive
1942-07-24 47.22 39.72 Rostov lost again; merged into North Caucasus
1943-02-14 47.22 39.72 Re-formed, Rostov liberated
1943-07-17 47.80 38.60 Mius offensive
1943-08-30 47.10 37.55 Taganrog and Mariupol
1943-10-14 46.84 35.37 Melitopol; renamed 4th Ukrainian Front
"""),
F("su-northern-front", "Northern Front / Leningrad Front", "Markian Popov 1941-06-24 1941-09-05; Kliment Voroshilov 1941-09-05 1941-09-11; Georgy Zhukov 1941-09-13 1941-10-07; Mikhail Khozin 1941-10-27 1942-06-08; Leonid Govorov 1942-06-09 1945-05-09", """
1941-06-24 59.94 30.31 Northern Front, Leningrad
1941-07-10 58.70 29.80 Luga line
1941-08-23 59.94 30.31 Split; Leningrad Front formed
1941-09-08 59.85 30.40 Blockade begins
1941-09-20 59.80 30.10 Zhukov stabilises Pulkovo
1942-01-01 59.94 30.31 Road of Life over Lake Ladoga
1943-01-18 59.93 31.05 Iskra: Shlisselburg corridor opened
1944-01-14 59.80 29.90 Krasnoye Selo–Ropsha offensive
1944-01-27 59.30 29.80 Siege lifted
1944-02-15 59.38 28.20 Narva bridgeheads
1944-06-10 60.30 29.50 Vyborg offensive against Finland
1944-06-20 60.71 28.75 Vyborg taken
1944-07-26 59.38 28.20 Narva taken
1944-09-22 59.44 24.75 Tallinn liberated
1945-02-15 56.70 22.20 Courland blockade
1945-05-09 56.70 22.30 Courland surrender
"""),
F("su-karelian-front", "Karelian Front", "Valerian Frolov 1941-09-01 1944-02-21; Kirill Meretskov 1944-02-22 1945-03-01", """
1941-09-01 64.00 34.50 Formed; HQ Belomorsk
1941-10-01 68.97 33.08 Murmansk and Kandalaksha defence
1942-04-28 69.40 31.80 Litsa offensive
1943-06-01 64.52 34.77 Static front, Belomorsk
1944-06-21 61.80 34.30 Svir-Petrozavodsk offensive
1944-06-28 61.78 34.35 Petrozavodsk liberated
1944-10-07 69.40 31.00 Petsamo-Kirkenes offensive
1944-10-15 69.40 31.10 Petsamo taken
1944-10-25 69.73 30.05 Kirkenes liberated
1945-03-01 69.00 33.00 Disbanded; staff to Far East
"""),
F("su-bryansk-front", "Bryansk Front", "Andrey Yeryomenko 1941-08-16 1941-10-13; Filipp Golikov 1942-04-03 1942-07-07; Max Reyter 1942-09-28 1943-03-12; Markian Popov 1943-06-05 1943-10-10", """
1941-08-16 53.25 34.37 Formed to stop Guderian
1941-09-01 52.80 33.30 Roslavl-Novozybkov counterattack
1941-10-06 53.20 34.40 Bryansk pocket
1941-11-10 53.00 37.00 Disbanded, re-formed Dec
1942-06-28 52.20 37.70 Case Blue strikes
1942-07-07 51.66 39.20 Voronezh
1943-01-25 51.70 37.80 Voronezh-Kastornoye
1943-07-12 53.10 36.00 Kutuzov: Orel
1943-08-05 52.97 36.07 Orel liberated
1943-09-17 53.25 34.37 Bryansk liberated
1943-10-20 53.20 31.00 Renamed Baltic Front
"""),
F("su-kalinin-front", "Kalinin Front / 1st Baltic Front", "Ivan Konev 1941-10-19 1942-08-26; Maksim Purkayev 1942-08-26 1943-04-25; Andrey Yeryomenko 1943-04-25 1943-11-19; Ivan Bagramyan 1943-11-19 1945-02-24", """
1941-10-19 56.86 35.90 Formed at Kalinin
1941-12-16 56.86 35.90 Kalinin liberated
1942-01-20 55.90 33.00 Toropets-Kholm; deep salient
1942-11-25 55.90 33.20 Mars: Belyi
1943-01-17 56.34 30.52 Velikiye Luki taken
1943-10-06 56.00 29.90 Nevel offensive
1943-10-20 56.00 29.90 Renamed 1st Baltic Front
1944-06-23 55.30 29.80 Bagration: Vitebsk
1944-07-04 55.49 28.78 Polotsk
1944-07-31 56.97 23.17 Tukums; reaches Gulf of Riga
1944-10-05 55.75 21.40 Memel offensive
1944-10-10 55.70 21.10 Baltic coast; Courland cut off
1945-02-24 54.70 20.50 Becomes Samland group
"""),
F("su-stalingrad-front", "Stalingrad Front", "Semyon Timoshenko 1942-07-12 1942-07-23; Vasily Gordov 1942-07-23 1942-08-12; Andrey Yeryomenko 1942-08-13 1942-12-31", """
1942-07-12 48.71 44.51 Formed at Stalingrad
1942-08-20 48.40 44.30 Defends the city approaches
1942-09-30 48.40 44.60 Southeastern (Stalingrad) Front south of the city
1942-11-20 48.30 44.50 Uranus: southern pincer from Lake Sarpa
1942-12-24 47.80 43.10 Kotelnikovo; Winter Storm repulsed
1943-01-01 47.50 42.50 Renamed Southern Front
"""),
F("su-4th-ukrainian-front", "4th Ukrainian Front", "Fyodor Tolbukhin 1943-10-20 1944-05-15; Ivan Petrov 1944-08-05 1945-03-26; Andrey Yeryomenko 1945-03-26 1945-05-11", """
1943-10-20 46.84 35.37 4th Ukrainian Front formed (Melitopol)
1943-11-01 46.15 33.70 Perekop
1944-02-08 47.57 34.40 Nikopol liberated
1944-04-08 46.00 34.00 Crimean offensive
1944-05-09 44.60 33.50 Sevastopol liberated
1944-08-05 48.60 22.30 Re-formed in the Carpathians (Uzhhorod)
1944-09-08 49.30 21.70 East Carpathian operation; Dukla Pass
1944-10-27 48.60 22.30 Uzhhorod
1945-01-20 49.00 21.20 Western Carpathians; Prešov, Košice
1945-04-30 49.85 18.27 Moravska Ostrava
1945-05-11 50.08 14.42 Prague
"""),
F("su-don-front", "Don Front / Central Front / 1st Belorussian Front", "Konstantin Rokossovsky 1942-09-30 1944-11-15; Georgy Zhukov 1944-11-16 1945-05-09", """
1942-09-30 49.20 44.00 Don Front formed (HQ Malaya Ivanovka)
1942-11-19 49.00 43.40 Uranus: Kletskaya
1943-01-10 48.70 44.20 Operation Ring
1943-02-02 48.71 44.51 Paulus surrenders
1943-02-15 52.20 36.10 Central Front: Kursk salient
1943-07-05 52.20 36.40 Kursk: northern face
1943-07-15 52.50 36.30 Counteroffensive on Orel
1943-08-26 52.00 34.30 Chernigov-Pripyat
1943-11-26 52.43 31.00 Gomel liberated
1944-02-24 52.40 29.80 Rogachev-Zhlobin
1944-06-24 52.90 29.30 Bagration: Bobruisk pocket
1944-07-03 53.90 27.55 Minsk liberated
1944-07-28 52.10 23.70 Brest; Lublin–Brest offensive
1944-08-01 52.20 21.30 Magnuszew bridgehead; Warsaw uprising
1944-11-16 51.90 21.50 Zhukov takes command
1945-01-14 51.90 21.40 Vistula–Oder offensive
1945-01-17 52.23 21.01 Warsaw liberated
1945-02-03 52.60 14.60 Oder at Küstrin
1945-03-05 53.70 15.80 East Pomeranian offensive
1945-04-16 52.55 14.40 Seelow Heights
1945-04-25 52.52 13.40 Berlin encircled
1945-05-02 52.52 13.40 Berlin surrenders
"""),
F("su-voronezh-front", "Voronezh Front / 1st Ukrainian Front", "Filipp Golikov 1942-07-07 1943-03-28; Nikolai Vatutin 1943-03-28 1944-03-01; Georgy Zhukov 1944-03-02 1944-05-24; Ivan Konev 1944-05-24 1945-05-09", """
1942-07-07 51.66 39.20 Formed at Voronezh
1943-01-13 50.40 39.00 Ostrogozhsk-Rossosh
1943-02-16 49.99 36.23 Kharkov liberated (Star)
1943-03-15 50.60 36.60 Kharkov lost again
1943-07-05 50.90 36.50 Kursk: southern face; Prokhorovka
1943-08-03 50.40 36.00 Belgorod-Kharkov (Rumyantsev)
1943-09-25 49.70 31.50 Bukrin bridgehead
1943-10-20 50.45 30.52 Renamed 1st Ukrainian Front
1943-11-06 50.45 30.52 Kiev liberated
1944-01-28 49.40 31.20 Korsun pocket
1944-03-04 49.60 26.90 Proskurov-Chernovtsy
1944-07-13 50.10 25.20 Lvov-Sandomierz
1944-07-27 49.84 24.03 Lviv liberated
1944-08-15 50.60 21.60 Sandomierz bridgehead
1945-01-12 50.60 21.30 Vistula–Oder offensive
1945-01-19 50.06 19.94 Kraków liberated
1945-02-08 51.10 16.20 Lower Silesia
1945-02-15 51.11 17.03 Breslau besieged
1945-03-15 50.40 17.90 Upper Silesia
1945-04-16 51.60 14.70 Neisse crossing; Berlin from the south
1945-04-25 51.90 12.90 Torgau: meets US 1st Army
1945-05-09 50.08 14.42 Prague
"""),
F("su-steppe-front", "Steppe Front / 2nd Ukrainian Front", "Ivan Konev 1943-07-09 1944-05-21; Rodion Malinovsky 1944-05-22 1945-05-09", """
1943-07-09 51.00 37.80 Reserve behind Kursk
1943-08-05 50.60 36.58 Belgorod liberated
1943-08-23 49.99 36.23 Kharkov liberated for good
1943-09-30 49.10 33.40 Dnieper at Kremenchug
1943-10-20 48.80 33.30 Renamed 2nd Ukrainian Front
1943-11-15 48.50 33.00 Krivoi Rog
1944-01-08 48.51 32.26 Kirovograd
1944-02-17 49.40 31.20 Korsun–Cherkassy pocket destroyed
1944-03-05 48.70 30.00 Uman–Botoșani mud offensive
1944-04-15 47.20 27.40 Romania; Târgu Frumos
1944-08-20 47.15 27.60 Iași–Chișinău offensive
1944-08-31 44.43 26.10 Bucharest
1944-10-06 46.80 21.00 Debrecen operation
1944-10-29 47.00 19.80 Budapest offensive begins
1944-12-26 47.50 19.04 Budapest encircled
1945-02-13 47.50 19.04 Budapest falls
1945-03-25 48.10 18.20 Bratislava-Brno
1945-04-26 49.20 16.60 Brno
1945-05-09 49.60 15.60 Prague offensive
"""),
F("su-belorussian-2nd-front", "2nd Belorussian Front", "Ivan Petrov 1944-04-24 1944-06-06; Georgiy Zakharov 1944-06-07 1944-11-17; Konstantin Rokossovsky 1944-11-17 1945-05-09", """
1944-04-24 54.00 31.10 Formed from Western Front
1944-06-23 53.90 30.40 Bagration: Mogilev
1944-07-03 53.90 27.55 Minsk
1944-07-14 53.68 23.83 Grodno
1944-08-10 53.30 22.20 Narew and Osowiec
1944-11-01 53.00 21.20 Narew bridgeheads (Różan, Serock)
1945-01-14 53.00 21.10 East Prussian offensive
1945-01-26 54.10 19.40 Reaches the Baltic at Elbing
1945-02-10 53.70 18.10 East Pomeranian offensive
1945-03-28 54.35 18.65 Danzig liberated
1945-04-20 53.40 14.40 Lower Oder; Stettin
1945-05-03 53.90 11.40 Meets British at Wismar
"""),
F("su-belorussian-3rd-front", "3rd Belorussian Front", "Ivan Chernyakhovsky 1944-04-24 1945-02-18; Aleksandr Vasilevsky 1945-02-20 1945-04-26", """
1944-04-24 54.70 31.10 Formed
1944-06-23 54.50 30.40 Bagration: Vitebsk and Orsha
1944-06-27 54.50 30.40 Orsha liberated
1944-07-13 54.69 25.28 Vilnius liberated
1944-08-01 54.90 23.90 Kaunas
1944-10-16 54.40 22.50 Gumbinnen offensive
1945-01-13 54.60 21.80 East Prussian (Insterburg-Königsberg) offensive
1945-01-30 54.71 20.51 Königsberg invested
1945-02-18 54.40 20.30 Chernyakhovsky killed at Mehlsack
1945-03-29 54.50 20.00 Heiligenbeil pocket
1945-04-09 54.71 20.51 Königsberg falls
1945-04-25 54.65 19.90 Pillau taken
"""),
F("su-baltic-2nd-front", "2nd Baltic Front", "Markian Popov 1943-10-20 1944-04-20; Andrey Yeryomenko 1944-04-21 1945-02-09; Leonid Govorov 1945-02-09 1945-04-01", """
1943-10-20 56.30 30.50 Formed from Bryansk Front staff
1944-01-14 56.80 29.80 Leningrad-Novgorod (Nevel–Novosokolniki)
1944-07-10 56.50 28.30 Rezhitsa-Dvinsk
1944-07-27 55.87 26.53 Daugavpils
1944-09-14 56.90 25.20 Riga offensive
1944-10-13 56.95 24.10 Riga liberated
1944-12-01 56.70 22.70 Courland
1945-04-01 56.70 22.70 Merged into Leningrad Front
"""),
F("su-baltic-3rd-front", "3rd Baltic Front", "Ivan Maslennikov 1944-04-21 1944-10-16", """
1944-04-21 57.80 28.30 Formed near Pskov
1944-07-23 57.82 28.33 Pskov liberated
1944-08-10 57.80 27.00 Tartu offensive
1944-09-17 58.40 26.70 Tartu; Baltic offensive
1944-09-25 58.38 24.50 Pärnu
1944-10-16 57.50 25.40 Disbanded
"""),
F("su-ukrainian-3rd-front", "3rd Ukrainian Front", "Rodion Malinovsky 1943-10-20 1944-05-15; Fyodor Tolbukhin 1944-05-15 1945-05-09", """
1943-10-20 47.84 35.14 Formed from Southwestern Front at Zaporozhye
1943-10-25 48.45 35.04 Dnepropetrovsk liberated
1944-02-22 47.90 33.40 Krivoi Rog
1944-03-28 46.97 32.00 Mykolaiv
1944-04-10 46.48 30.73 Odessa liberated
1944-08-20 46.80 29.40 Iași–Chișinău: Tighina bridgehead
1944-09-08 43.20 27.90 Enters Bulgaria (Varna)
1944-10-14 44.80 20.45 Belgrade offensive with partisans
1944-11-25 45.90 18.70 Batina; Danube crossed
1944-12-26 47.30 18.60 Budapest encirclement (west)
1945-03-06 46.90 18.20 Lake Balaton defence
1945-03-16 47.20 18.40 Vienna offensive
1945-04-13 48.21 16.37 Vienna liberated
1945-05-09 47.10 15.40 Graz; Styria
"""),
F("su-north-caucasus-front", "North Caucasus / Transcaucasus Front", "Semyon Budyonny 1942-05-20 1942-09-01; Ivan Tyulenev 1942-08-15 1945-04-01; Ivan Maslennikov 1943-01-24 1943-05-13; Ivan Petrov 1943-05-13 1943-11-20", """
1941-12-26 45.36 36.47 Kerch-Feodosia landings (Transcaucasus/Caucasus Front)
1942-05-15 45.36 36.47 Kerch catastrophe
1942-07-28 45.03 38.98 Krasnodar
1942-09-10 44.72 37.77 Novorossiysk defended
1942-11-01 43.05 44.60 Ordzhonikidze defended
1943-01-24 44.04 43.06 Pursuit; North Caucasus Front re-formed
1943-02-12 45.03 38.98 Krasnodar liberated
1943-04-29 45.20 38.10 Blue Line (Kuban air battles)
1943-09-16 44.72 37.77 Novorossiysk liberated
1943-10-09 45.30 36.60 Taman peninsula cleared
1943-11-01 45.36 36.47 Kerch landings; becomes Separate Coastal Army
"""),
F("su-reserve-front", "Reserve Front", "Ivan Bogdanov 1941-07-29 1941-07-30; Georgy Zhukov 1941-07-30 1941-09-12; Semyon Budyonny 1941-09-13 1941-10-08", """
1941-07-30 54.80 34.30 Formed behind Western Front
1941-08-30 54.60 33.30 Yelnya offensive
1941-09-06 54.58 33.18 Yelnya liberated
1941-10-07 55.20 34.30 Destroyed at Vyazma
1941-10-10 55.50 36.00 Merged into Western Front
"""),
F("su-volkhov-front", "Volkhov Front", "Kirill Meretskov 1941-12-17 1945-02-15", """
1941-12-17 59.20 32.40 Formed after Tikhvin counteroffensive
1942-01-07 58.90 31.60 Lyuban offensive
1942-06-25 58.90 31.30 2nd Shock Army destroyed at Myasnoy Bor
1942-08-27 59.80 31.20 Sinyavino offensive
1943-01-18 59.90 31.20 Iskra: links with Leningrad Front
1944-01-14 58.52 31.27 Novgorod-Luga offensive
1944-01-20 58.52 31.27 Novgorod liberated
1944-02-15 58.70 29.80 Disbanded
"""),
]
