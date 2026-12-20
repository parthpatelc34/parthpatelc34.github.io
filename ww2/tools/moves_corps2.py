# Corps and divisions with famous moves: Asia-Pacific.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moves_corps1 import F  # noqa

S_JP = ["Senshi Sōsho (Japanese official history)", "Madej, Japanese Armed Forces Order of Battle 1981", "Wikipedia"]
S_MY = ["Kirby, The War Against Japan vol I (UK official history)", "Smith, Singapore Burning 2005", "Wikipedia"]
S_BU = ["Kirby, The War Against Japan vols II-IV", "Allen, Burma: The Longest War 1984", "Wikipedia"]
S_PH = ["Morton, The Fall of the Philippines (US Army in WWII)", "Smith, Triumph in the Philippines", "Wikipedia"]
S_MC = ["USMC Historical Branch, History of U.S. Marine Corps Operations in WWII", "Wikipedia"]
S_PA = ["US Army in WWII: The War in the Pacific series", "Stanton, Order of Battle U.S. Army WWII", "Wikipedia"]
S_AU = ["Long / McCarthy / Dexter, Australia in the War of 1939-45 (official history)", "Wikipedia"]
S_CN = ["Harmsen, Shanghai 1937 2013", "van de Ven et al., Battle for China 2011", "Wikipedia"]

FORCES = [
# ---------------- Japanese ----------------
F("ija-5th-division", "IJA 5th Division (Malaya)", "X", "JPN", "division", "Takuro Matsui 1941-04-01 1942-11-01", """
1937-09-25 39.00 113.90 China: defeated at Pingxingguan by 115th Division
1938-04-01 34.55 117.70 Taierzhuang / Xuzhou
1939-11-24 22.80 108.35 Nanning, Guangxi
1941-12-08 6.88 100.92 Lands at Singora and Pattani, Thailand
1941-12-12 6.40 100.40 Jitra line broken
1941-12-26 4.85 100.74 Kampar / Perak river
1942-01-07 3.70 101.50 Slim River
1942-01-11 3.14 101.69 Kuala Lumpur
1942-01-25 1.85 103.30 Johore, Kluang
1942-01-31 1.46 103.76 Johor Bahru; causeway cut
1942-02-08 1.40 103.70 Crosses Johore Strait
1942-02-15 1.33 103.80 Bukit Timah; Singapore surrenders
""", parent="ija-25th-army", src=S_MY),
F("ija-18th-division", "IJA 18th Division (Chrysanthemum)", "X", "JPN", "division", "Renya Mutaguchi 1941-04-01 1942-03-04; Shinichi Tanaka 1943-03-01 1944-09-01", """
1937-11-05 30.75 121.30 Hangzhou Bay landing behind Shanghai
1937-12-13 32.06 118.78 Nanking
1938-10-12 22.60 114.50 Bias Bay landing; Canton
1941-12-08 6.13 102.24 Kota Bharu landing (Takumi Detachment)
1942-01-26 2.03 102.57 Muar / Endau
1942-02-08 1.40 103.70 Crosses to Singapore island
1942-02-15 1.33 103.80 Singapore surrenders
1942-04-15 21.97 96.08 Burma: Mandalay
1942-05-15 25.38 97.40 Myitkyina
1944-02-01 26.40 96.70 Hukawng valley vs Stilwell
1944-03-29 26.40 96.73 Walawbum / Shaduzup
1944-06-26 25.10 96.30 Kamaing; Mogaung lost
1945-03-01 21.00 96.00 Meiktila counterattacks
""", parent="ija-25th-army", src=S_MY),
F("ija-konoe-division", "Imperial Guards Division (Malaya)", "X", "JPN", "division", "Takuma Nishimura 1941-06-20 1942-04-30", """
1941-12-08 13.75 100.50 Enters Bangkok
1942-01-15 2.03 102.57 Muar river; Parit Sulong massacre
1942-01-22 1.85 102.93 Batu Pahat
1942-02-09 1.43 103.79 Kranji, Singapore
1942-02-15 1.33 103.80 Singapore surrenders
1942-03-12 3.59 98.67 Sumatra: Medan
""", parent="ija-25th-army", src=S_MY),
F("ija-48th-division", "IJA 48th Division (Philippines, Java)", "X", "JPN", "division", "Yuitsu Tsuchihashi 1941-11-01 1943-01-01", """
1941-12-22 16.20 120.40 Lingayen Gulf landing
1941-12-28 15.70 120.70 Agno and central plain
1942-01-02 14.60 121.00 Manila entered
1942-01-05 15.00 120.70 Calumpit; pulled out for Java
1942-03-01 -6.85 111.80 Java: Kragan landing
1942-03-08 -7.25 112.75 Surabaya
1942-10-01 -8.55 125.55 Timor
""", parent="ija-14th-army", src=S_PH),
F("ija-16th-division", "IJA 16th Division (Philippines, Leyte)", "X", "JPN", "division", "Susumu Morioka 1941-09-01 1942-08-01; Shiro Makino 1944-03-01 1944-12-31", """
1937-12-13 32.06 118.78 Nanking
1941-12-24 14.05 121.85 Lamon Bay landing, Luzon
1942-01-02 14.60 121.00 Manila
1942-02-08 14.60 120.50 Bataan: Abucay line
1944-10-20 11.20 125.00 Leyte: Tacloban–Dulag defence
1944-11-15 11.00 124.70 Leyte interior; division destroyed
""", parent="ija-14th-army", src=S_PH),
F("ija-2nd-division", "IJA 2nd Division (Sendai, Guadalcanal)", "X", "JPN", "division", "Masao Maruyama 1941-07-01 1943-01-01", """
1939-07-01 47.80 118.50 Nomonhan (elements)
1942-03-01 -6.10 106.15 Java: Merak landing
1942-10-09 -9.40 159.90 Guadalcanal: lands at Tassafaronga
1942-10-24 -9.47 160.05 Maruyama trail attack on Henderson Field
1942-10-26 -9.47 160.06 Edson's Ridge: attack fails
1943-02-07 -9.25 159.70 Evacuated from Cape Esperance
1944-04-10 17.50 96.00 Burma
1945-03-15 20.90 95.60 Irrawaddy, Meiktila front
""", parent="ija-17th-army", src=S_JP),
F("ija-38th-division", "IJA 38th Division (Hong Kong, Guadalcanal)", "X", "JPN", "division", "Tadayoshi Sano 1941-11-01 1943-01-01", """
1941-12-08 22.45 114.10 Crosses into the New Territories
1941-12-10 22.37 114.15 Gin Drinkers line breached
1941-12-18 22.28 114.22 Lands on Hong Kong island
1941-12-25 22.28 114.16 Hong Kong surrenders ('Black Christmas')
1942-02-14 -2.98 104.75 Palembang, Sumatra
1942-11-14 -9.40 159.90 Guadalcanal reinforcement convoy destroyed
1943-02-07 -9.25 159.70 Evacuated
1943-10-01 -4.20 152.18 Rabaul garrison
""", parent="ija-23rd-army", src=S_JP),
F("ija-33rd-division", "IJA 33rd Division (Burma)", "X", "JPN", "division", "Shozo Sakurai 1941-11-01 1942-12-01; Motoso Yanagida 1943-03-01 1944-05-15; Nobuo Tanaka 1944-05-15 1945-05-01", """
1942-01-20 16.70 98.55 Crosses from Thailand at Kawkareik
1942-02-22 17.45 97.05 Sittang bridge
1942-03-08 16.80 96.15 Rangoon
1942-04-18 20.15 94.90 Yenangyaung oilfields
1942-05-05 22.00 95.10 Monywa; pursuit to Chindwin
1944-03-08 23.50 93.70 U-Go: Tiddim road; cuts off 17th Indian
1944-04-15 24.45 93.75 Bishenpur
1944-07-15 24.20 93.70 Withdraws
1945-02-15 21.90 95.90 Irrawaddy bridgeheads
""", parent="ija-15th-army", src=S_BU),
F("ija-31st-division", "IJA 31st Division (Kohima)", "X", "JPN", "division", "Kotoku Sato 1943-03-22 1944-07-07", """
1944-03-15 24.20 95.10 U-Go: crosses the Chindwin at Homalin
1944-03-26 25.00 94.60 Sangshak with 50th Indian Para Brigade
1944-04-05 25.67 94.10 Kohima: siege of the garrison
1944-04-18 25.67 94.10 Garrison relieved by 2nd Division
1944-05-13 25.67 94.11 Tennis court battle ends
1944-05-31 25.60 94.20 Sato retreats against orders
1944-07-07 24.80 94.90 Ukhrul retreat; Sato dismissed
""", parent="ija-15th-army", src=S_BU),
F("ija-15th-division", "IJA 15th Division (Imphal)", "X", "JPN", "division", "Masafumi Yamauchi 1943-06-01 1944-06-10", """
1944-03-15 24.30 94.90 Crosses Chindwin at Thaungdut
1944-03-28 24.90 94.00 Cuts Imphal–Kohima road at Kangpokpi
1944-04-06 24.95 94.03 Nunshigum ridge
1944-05-15 24.95 93.97 Imphal northern front
1944-06-22 25.20 94.00 Road reopened at MS 109
1944-07-20 24.00 94.30 Retreat to the Chindwin
""", parent="ija-15th-army", src=S_BU),
F("ija-55th-division", "IJA 55th Division (Arakan, Ha-Go)", "X", "JPN", "division", "Hiroshi Takeuchi 1941-11-01 1942-10-01; Tadashi Hanaya 1943-10-01 1944-12-01", """
1942-01-20 16.50 98.50 Invades Burma via Kawkareik
1942-03-30 18.80 96.45 Toungoo vs Chinese 200th Division
1943-03-01 20.30 92.95 Arakan: Donbaik
1944-02-04 20.90 92.40 Ha-Go: Sakurai column infiltrates
1944-02-08 21.04 92.38 Admin Box siege
1944-02-24 21.00 92.30 Defeated
1945-01-21 19.30 93.85 Ramree
""", parent="ija-28th-army", src=S_BU),
F("ija-6th-division", "IJA 6th Division (Kumamoto)", "X", "JPN", "division", "Hisao Tani 1937-08-01 1937-12-28; Masatane Kanda 1942-03-01 1945-08-15", """
1937-08-20 39.80 116.00 North China: Peiping–Hankow line
1937-11-05 30.75 121.30 Hangzhou Bay landing
1937-12-13 32.06 118.78 Nanking massacre
1938-10-25 30.58 114.30 Wuhan
1943-01-01 -4.20 152.18 Rabaul
1943-11-08 -6.20 155.50 Bougainville
1944-03-08 -6.22 155.10 Torokina counterattack fails
1945-08-15 -6.70 155.80 Surrender, Bougainville
""", parent="ija-17th-army", src=S_JP),
F("ija-11th-division", "IJA 11th Division (Shanghai 1937)", "X", "JPN", "division", "Kiyotake Yamamuro 1937-08-01 1938-07-01", """
1937-08-23 31.40 121.48 Lands at Chuanshakou / Wusong
1937-09-15 31.38 121.30 Luodian
1937-10-25 31.30 121.30 Dachang falls
1937-11-12 31.23 121.47 Shanghai taken
1937-11-25 31.50 120.30 Wuxi
1937-12-10 32.00 119.70 Zhenjiang
""", parent="ija-shanghai-expeditionary-army", src=S_CN),
# ---------------- US Marines and Army ----------------
F("usmc-1st-marine-division", "1st Marine Division 'The Old Breed'", "A", "USA", "division", "Alexander Vandegrift 1942-03-23 1943-07-08; William Rupertus 1943-07-08 1944-11-02; Pedro del Valle 1944-11-02 1945-10-01", """
1942-06-26 -41.29 174.78 Arrives Wellington, New Zealand
1942-08-07 -9.42 160.05 Guadalcanal: Red Beach, Lunga
1942-09-13 -9.47 160.06 Edson's Ridge
1942-10-25 -9.45 160.00 Henderson Field holds
1942-12-09 -9.43 160.04 Relieved; to Australia
1943-12-26 -5.55 148.40 Cape Gloucester, New Britain
1944-09-15 7.00 134.25 Peleliu
1944-10-15 7.00 134.24 Bloody Nose Ridge
1945-04-01 26.38 127.73 Okinawa: Hagushi beaches
1945-05-11 26.22 127.72 Shuri: Wana Ridge
1945-05-29 26.22 127.72 Shuri castle taken
""", parent="usmc-iii-ac", src=S_MC),
F("usmc-2nd-marine-division", "2nd Marine Division", "A", "USA", "division", "Julian Smith 1943-05-01 1944-04-10; Thomas Watson 1944-04-10 1945-07-01", """
1942-11-04 -9.43 160.04 Guadalcanal (2nd and 8th Marines)
1943-02-01 -9.35 159.90 Final Guadalcanal offensive
1943-11-20 1.35 172.93 Tarawa: Betio
1943-11-23 1.35 172.93 Betio secured
1944-06-15 15.18 145.70 Saipan
1944-07-09 15.25 145.80 Saipan secured
1944-07-24 15.00 145.63 Tinian
1945-04-01 26.15 127.80 Okinawa diversion off Minatoga
1945-09-23 32.75 129.87 Nagasaki occupation
""", parent="usmc-v-ac", src=S_MC),
F("usmc-3rd-marine-division", "3rd Marine Division", "A", "USA", "division", "Allen Turnage 1943-09-01 1944-09-01; Graves Erskine 1944-10-01 1945-10-01", """
1943-11-01 -6.40 155.05 Bougainville: Cape Torokina
1943-11-20 -6.30 155.10 Piva Forks
1944-07-21 13.43 144.68 Guam: Asan
1944-08-10 13.55 144.85 Guam secured
1945-02-24 24.78 141.32 Iwo Jima: central plateau
1945-03-16 24.79 141.33 Iwo Jima secured
""", parent="usmc-iii-ac", src=S_MC),
F("usmc-4th-marine-division", "4th Marine Division", "A", "USA", "division", "Harry Schmidt 1943-08-16 1944-07-11; Clifton Cates 1944-07-12 1945-11-01", """
1944-02-01 9.40 167.47 Kwajalein: Roi-Namur
1944-06-15 15.13 145.70 Saipan: Chalan Kanoa
1944-07-09 15.27 145.80 Marpi Point
1944-07-24 15.08 145.62 Tinian
1945-02-19 24.76 141.30 Iwo Jima: Blue beaches
1945-03-01 24.77 141.32 Meat Grinder (Hill 382)
1945-03-16 24.79 141.33 Iwo Jima secured
""", parent="usmc-v-ac", src=S_MC),
F("usmc-5th-marine-division", "5th Marine Division", "A", "USA", "division", "Keller Rockey 1944-02-01 1945-12-05", """
1944-08-15 19.98 -155.66 Camp Tarawa, Hawaii training
1945-02-19 24.75 141.29 Iwo Jima: Green and Red beaches
1945-02-23 24.75 141.29 Flag raising on Mount Suribachi
1945-03-26 24.80 141.31 Kitano Point; island secured
1945-04-15 19.98 -155.66 Returns to Hawaii
1945-09-22 33.59 130.40 Sasebo/Kyushu occupation
""", parent="usmc-v-ac", src=S_MC),
F("usmc-6th-marine-division", "6th Marine Division", "A", "USA", "division", "Lemuel Shepherd 1944-09-07 1946-01-01", """
1945-04-01 26.40 127.72 Okinawa: Hagushi
1945-04-13 26.85 128.25 Northern tip of Okinawa
1945-04-17 26.68 127.90 Motobu: Mount Yae-Take
1945-05-12 26.22 127.69 Sugar Loaf Hill
1945-06-04 26.19 127.65 Oroku peninsula landing
1945-06-21 26.10 127.70 Okinawa secured
1945-09-15 36.07 120.38 Tsingtao, China
""", parent="usmc-iii-ac", src=S_MC),
F("us-americal-division", "Americal Division", "A", "USA", "division", "Alexander Patch 1942-05-24 1942-12-31; Edmund Sebree 1943-01-02 1943-05-01; John Hodge 1943-05-01 1944-04-01; William Arnold 1944-11-01 1945-12-01", """
1942-05-27 -22.27 166.45 Formed on New Caledonia
1942-10-13 -9.42 160.05 164th Infantry lands on Guadalcanal
1942-10-25 -9.45 160.00 Defends Henderson Field
1943-01-10 -9.40 159.90 Mount Austen, Galloping Horse
1943-02-09 -9.25 159.70 Guadalcanal secured
1944-03-08 -6.22 155.10 Bougainville perimeter defence
1945-03-26 10.30 123.90 Cebu
1945-04-10 9.30 123.30 Negros, Bohol
1945-09-08 35.45 139.64 Yokohama occupation
""", parent="us-eighth-army", src=S_PA),
F("us-7th-infantry-division-pac", "US 7th Infantry Division 'Hourglass'", "A", "USA", "division", "Albert Brown 1942-10-01 1943-05-16; Charles Corlett 1943-05-16 1944-02-15; Archibald Arnold 1944-02-15 1945-11-01", """
1943-05-11 52.83 173.20 Attu
1943-05-29 52.90 173.20 Attu banzai charge; island secured
1944-02-01 8.72 167.73 Kwajalein island
1944-10-20 10.95 125.02 Leyte: Dulag
1944-12-10 10.90 124.40 Ormoc
1945-04-01 26.35 127.75 Okinawa
1945-04-19 26.28 127.75 Kakazu ridge
1945-06-21 26.10 127.70 Okinawa secured
""", parent="us-xxiv-corps", src=S_PA),
F("us-32nd-infantry-division", "US 32nd Infantry Division 'Red Arrow'", "A", "USA", "division", "Edwin Harding 1942-02-01 1942-12-01; William Gill 1943-02-01 1945-11-01", """
1942-05-14 -27.47 153.02 Arrives Australia
1942-10-15 -9.50 149.00 Flown to New Guinea
1942-11-19 -8.65 148.40 Buna offensive
1943-01-02 -8.65 148.40 Buna taken
1944-01-02 -5.75 145.90 Saidor
1944-07-10 -3.15 142.40 Aitape: Driniumor river
1944-11-15 11.10 124.50 Leyte: Breakneck Ridge
1945-05-28 16.40 120.90 Luzon: Villa Verde Trail
""", parent="us-sixth-army", src=S_PA),
F("us-1st-cavalry-division", "US 1st Cavalry Division", "A", "USA", "division", "Innis Swift 1941-12-01 1944-04-01; Verne Mudge 1944-07-01 1945-02-28; Hugh Hoffman 1945-02-28 1945-06-01", """
1944-02-29 -2.05 147.40 Admiralty Islands: Los Negros
1944-03-18 -2.03 147.30 Manus
1944-10-20 11.25 125.00 Leyte: White beach, Tacloban
1944-12-31 11.20 124.70 Leyte valley
1945-01-27 15.90 120.50 Luzon: Lingayen
1945-02-03 14.60 121.00 'Flying column' reaches Manila; Santo Tomas
1945-03-03 14.58 120.98 Manila secured
1945-09-08 35.68 139.75 Tokyo occupation
""", parent="us-sixth-army", src=S_PA),
F("us-11th-airborne-division", "US 11th Airborne Division", "A", "USA", "division", "Joseph Swing 1943-02-25 1948-01-01", """
1944-11-18 10.95 125.00 Leyte
1944-12-06 10.97 124.75 Burauen airfields attacked by Japanese paratroops
1945-01-31 14.00 120.62 Nasugbu, Luzon
1945-02-03 14.13 120.95 Tagaytay drop
1945-02-23 14.17 121.24 Los Baños camp raid
1945-06-23 18.20 121.70 Aparri drop
1945-08-30 35.40 139.45 Atsugi: first into Japan
""", parent="us-sixth-army", src=S_PA),
F("us-27th-infantry-division", "US 27th Infantry Division", "A", "USA", "division", "Ralph Smith 1942-11-20 1944-06-24; George Griner 1944-06-28 1945-11-01", """
1943-11-20 3.05 172.80 Makin
1944-02-19 11.50 162.35 Eniwetok
1944-06-16 15.15 145.72 Saipan
1944-07-07 15.23 145.75 Largest banzai charge of the war
1945-04-09 26.30 127.75 Okinawa: Kakazu
1945-04-25 26.27 127.75 Machinato
""", parent="us-xxiv-corps", src=S_PA),
# ---------------- British, Indian, Australian ----------------
F("in-17th-indian-division", "17th Indian Division 'Black Cat'", "A", "IND", "division", "John Smyth 1941-12-01 1942-03-01; David Cowan 1942-03-01 1945-06-01", """
1942-01-20 16.50 97.70 Moulmein / Bilin
1942-02-23 17.45 97.05 Sittang bridge blown with two brigades on far side
1942-03-08 17.65 95.80 Pegu; Rangoon abandoned
1942-04-20 20.15 94.90 Yenangyaung
1942-05-15 24.50 94.40 Retreat into India via Tamu
1944-03-15 23.40 93.70 Fights out of Tiddim encirclement
1944-04-04 24.60 93.80 Into Imphal plain
1945-02-21 21.20 94.90 Kinkaing–Nyaungu dash
1945-03-04 20.88 95.86 Meiktila captured
1945-04-30 17.65 96.50 Pegu; monsoon halts at Rangoon's door
""", parent="brit-iv-corps", src=S_BU),
F("in-20th-indian-division", "20th Indian Division", "A", "IND", "division", "Douglas Gracey 1942-04-01 1946-01-01", """
1944-03-15 24.40 94.30 Tamu
1944-04-05 24.40 94.10 Shenam saddle and Palel
1944-07-20 24.20 94.30 Pursuit to Chindwin
1945-02-13 21.80 95.40 Irrawaddy at Myinmu
1945-03-20 21.97 96.08 Mandalay region
1945-04-15 19.50 94.80 Down the Irrawaddy to Prome
1945-09-13 10.78 106.70 Saigon occupation
""", parent="brit-xxxiii-corps", src=S_BU),
F("uk-2nd-division-kohima", "British 2nd Infantry Division (Kohima)", "A", "GBR", "division", "John Grover 1942-04-01 1944-07-01; Cameron Nicholson 1944-07-01 1945-06-01", """
1940-05-27 50.65 2.70 Le Paradis / La Bassée (France)
1944-04-05 25.90 93.73 Dimapur
1944-04-18 25.67 94.10 Relieves Kohima garrison
1944-05-13 25.67 94.11 Tennis court cleared
1944-06-22 25.20 94.00 Meets IV Corps at MS 109
1945-01-10 22.40 95.10 Shwebo
1945-02-25 21.90 95.80 Ngazun bridgehead
1945-03-20 21.97 96.08 Mandalay / Ava
""", parent="brit-xxxiii-corps", src=S_BU),
F("in-11th-indian-division", "11th Indian Division (Malaya)", "A", "IND", "division", "David Murray-Lyon 1941-01-01 1941-12-23; Archibald Paris 1941-12-23 1942-01-08; Berthold Key 1942-01-08 1942-02-15", """
1941-12-08 6.40 100.40 Matador aborted; Jitra line
1941-12-12 6.40 100.40 Jitra lost
1941-12-17 5.40 100.40 Behind the Krian
1941-12-30 4.40 101.10 Kampar holds four days
1942-01-07 3.70 101.50 Slim river disaster
1942-01-25 1.85 103.30 Johore
1942-02-15 1.40 103.83 Surrenders at Singapore
""", src=S_MY),
F("in-7th-indian-division", "7th Indian Division 'Golden Arrow'", "A", "IND", "division", "Frank Messervy 1943-08-01 1944-12-01; Geoffrey Evans 1944-12-01 1945-06-01", """
1943-12-01 21.10 92.20 Arakan: Mayu range
1944-02-06 21.04 92.38 Admin Box at Sinzweya
1944-02-24 21.04 92.38 Box relieved
1944-05-01 25.67 94.10 Flown to Kohima
1945-02-14 21.17 94.87 Irrawaddy crossing at Nyaungu
1945-03-10 21.00 95.10 Holds Nyaungu bridgehead
1945-04-15 20.20 94.90 Irrawaddy valley
""", parent="brit-xv-corps", src=S_BU),
F("au-7th-division", "7th Australian Division", "A", "AUS", "division", "John Lavarack 1940-04-01 1941-03-01; Arthur Allen 1941-03-01 1942-10-28; George Vasey 1942-10-28 1944-07-01; Edward Milford 1944-07-01 1945-10-01", """
1941-06-08 33.30 35.20 Syria–Lebanon campaign: Litani
1941-07-12 33.89 35.50 Damour; Beirut
1942-08-26 -9.20 147.60 Kokoda track: Isurava
1942-11-02 -8.90 147.70 Kokoda retaken
1942-12-18 -8.65 148.40 Gona and Buna
1943-09-05 -6.60 146.70 Nadzab airborne landing
1943-09-16 -6.75 147.00 Lae
1943-10-04 -6.15 146.30 Ramu valley, Dumpu
1944-01-21 -5.90 145.80 Shaggy Ridge
1945-07-01 -1.25 116.83 Balikpapan, Borneo
""", parent="aus-new-guinea-force", src=S_AU),
F("au-39th-battalion", "39th Australian Infantry Battalion (Kokoda)", "A", "AUS", "division", "William Owen 1942-07-07 1942-07-29; Ralph Honner 1942-08-16 1942-11-01", """
1942-07-07 -9.40 147.20 Leaves Port Moresby up the Kokoda track
1942-07-23 -8.80 148.00 Awala, first contact
1942-07-29 -8.88 147.73 Kokoda; Owen killed
1942-08-08 -8.88 147.73 Kokoda retaken then lost
1942-08-26 -9.00 147.70 Isurava last stand
1942-09-06 -9.30 147.60 Withdrawn exhausted
1942-12-10 -8.75 148.30 Gona
""", parent="aus-new-guinea-force", src=S_AU),
F("chn-200th-division", "Chinese 200th Division (Toungoo)", "A", "CHN", "division", "Dai Anlan 1941-01-01 1942-05-26", """
1942-03-08 19.40 96.20 Enters Burma, Toungoo
1942-03-19 18.94 96.43 Toungoo: holds 12 days vs 55th Division
1942-03-30 18.94 96.43 Breaks out north
1942-04-25 20.50 97.00 Taunggyi retaken
1942-05-18 22.40 97.00 Ambushed in Shan states; Dai mortally wounded
1942-06-15 24.00 98.80 Reaches Yunnan
""", parent="chn-x-force", src=S_BU),
F("chn-88th-division-shanghai", "Chinese 88th Division (Shanghai, Sihang)", "A", "CHN", "division", "Sun Yuanliang 1937-08-01 1938-01-01", """
1937-08-13 31.27 121.48 Attacks Japanese marines at Zhabei
1937-09-01 31.27 121.48 Zhabei line
1937-10-26 31.24 121.47 Withdraws; 524th Regiment stays at Sihang Warehouse
1937-11-01 31.24 121.47 Sihang defenders interned in Settlement
1937-12-12 32.06 118.78 Nanking: Yuhuatai defence
1937-12-13 32.06 118.78 Nanking falls
""", parent="chn-1937-shanghai-defence", src=S_CN),
F("chn-74th-corps", "Chinese 74th Corps (Changsha, Changde)", "A", "CHN", "corps", "Yu Jishi 1937-09-01 1939-01-01; Wang Yaowu 1939-01-01 1944-01-01", """
1937-11-20 31.30 121.30 Shanghai
1938-07-15 29.70 116.00 Wanjialing (Wuhan campaign)
1941-03-15 28.40 115.10 Shanggao victory
1941-12-30 28.20 112.97 Third Changsha
1943-11-20 29.03 111.70 Changde: 57th Division siege
1944-06-18 27.20 111.50 Hengyang relief efforts
1945-04-15 27.10 110.60 West Hunan victory (Zhijiang)
""", parent="chn-9th-war-zone", src=S_CN),
]
