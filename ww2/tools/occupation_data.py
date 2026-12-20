"""Holocaust detail, occupation regimes, resistance and reprisals (round 3, agent 'occupation').
Figures are standard published ones; `v` is set by build_occupation.py when a fetched Wikipedia summary confirms them."""
W = "https://en.wikipedia.org/wiki/"
DAW = "Dawidowicz, The War Against the Jews (1975), as tabulated in Wikipedia 'The Holocaust'"

# Jewish victims by country: pre-war Jewish population, murdered (Dawidowicz estimates)
VICTIMS = [
    # n, c, pre, dead
    ("Poland", "POL", 3300000, 3000000), ("Baltic states", None, 253000, 228000),
    ("Germany and Austria", "DEU", 240000, 210000), ("Bohemia and Moravia", "CSK", 90000, 80000),
    ("Slovakia", "SVK", 90000, 75000), ("Greece", "GRC", 70000, 54000), ("Netherlands", "NLD", 140000, 105000),
    ("Hungary", "HUN", 650000, 450000), ("Byelorussian SSR", "SUN", 375000, 245000),
    ("Ukrainian SSR", "SUN", 1500000, 900000), ("Belgium", "BEL", 65000, 40000), ("Yugoslavia", "YUG", 43000, 26000),
    ("Romania", "ROU", 600000, 300000), ("Norway", "NOR", 1800, 900), ("France", "FRA", 350000, 90000),
    ("Bulgaria", "BGR", 64000, 14000), ("Italy", "ITA", 40000, 8000), ("Luxembourg", "LUX", 5000, 1000),
    ("Russian SFSR", "SUN", 975000, 107000), ("Denmark", "DNK", 8000, 52), ("Finland", "FIN", 2000, 22),
]

# Major mass shootings and killing actions of the Holocaust
MASSACRES = [
    # n, d0, d1, place, c, la, lo, dead, by, wiki, txt
    ("Babi Yar", "1941-09-29", "1941-09-30", "Kiev", "SUN", 50.471, 30.449, 33771, "Einsatzgruppe C, Sonderkommando 4a, police battalions", "Babi_Yar",
     "The Jews of Kiev were marched to a ravine on the edge of the city and shot over two days, the largest single massacre of the shooting phase of the Holocaust."),
    ("Kamianets-Podilskyi massacre", "1941-08-27", "1941-08-28", "Kamianets-Podilskyi", "SUN", 48.678, 26.585, 23600, "Friedrich Jeckeln's police battalions", "Kamianets-Podilskyi_massacre",
     "Mostly Jews deported from Hungary, with local Jews, shot outside the town: the first killing of more than 20,000 in one action."),
    ("Odessa massacre", "1941-10-22", "1941-10-24", "Odessa", "SUN", 46.482, 30.723, [25000, 34000], "Romanian and German troops", "Odessa_massacre",
     "Reprisal for a bomb at the Romanian headquarters, turned into the murder of the city's Jews by shooting and burning."),
    ("Rumbula massacre", "1941-11-30", "1941-12-08", "Riga", "SUN", 56.882, 24.244, 25000, "Einsatzgruppe A, Arajs Kommando", "Rumbula_massacre",
     "The Riga ghetto was emptied over two days a week apart; about 24,000 Latvian Jews and 1,000 German Jews were shot in Rumbula forest."),
    ("Ninth Fort, Great Action", "1941-10-29", None, "Kaunas", "SUN", 54.942, 23.879, 9200, "Einsatzkommando 3, Lithuanian auxiliaries", "Kaunas_massacre_of_October_1941",
     "The largest single killing of Lithuanian Jews: men, women and children taken from the Kaunas ghetto and shot at the Ninth Fort."),
    ("Ponary massacre", "1941-07-01", "1944-07-01", "Vilnius", "SUN", 54.627, 25.165, [70000, 100000], "Einsatzkommando 9, Ypatingasis būrys", "Ponary_massacre",
     "Pits in a forest outside Vilnius where 70,000 Jews and many Poles and Soviet prisoners were shot over three years."),
    ("Drobytsky Yar", "1941-12-15", "1942-01-31", "Kharkov", "SUN", 49.935, 36.398, [15000, 20000], "Sonderkommando 4a", "Drobytsky_Yar",
     "The Jews of Kharkov were shot in a ravine southeast of the city through the winter."),
    ("Operation Harvest Festival", "1943-11-03", "1943-11-04", "Majdanek, Trawniki and Poniatowa", "POL", 51.22, 22.60, [42000, 43000], "SS and police", "Operation_Harvest_Festival",
     "After revolts at Treblinka and Sobibor, the Jews of the Lublin labour camps were shot in two days, the largest German massacre of Jews in a single operation."),
    ("Iași pogrom", "1941-06-29", "1941-07-06", "Iași", "ROU", 47.158, 27.601, 13266, "Romanian police and army, German troops", "Iași_pogrom",
     "Jews were killed in the streets of Iași and on two sealed 'death trains'; the Romanian government later put the toll at 13,266."),
    ("Lviv pogroms", "1941-06-30", "1941-07-25", "Lviv", "SUN", 49.842, 24.032, [6000, 8000], "Ukrainian militia, Einsatzgruppe C", "Lviv_pogroms_(July_1941)",
     "Pogroms and shootings in the first weeks after the German capture of Lviv."),
    ("Jedwabne pogrom", "1941-07-10", None, "Jedwabne", "POL", 53.288, 22.305, [340, 1600], "Polish townspeople under German police", "Jedwabne_pogrom",
     "Jews of the town were herded into a barn and burned by their Polish neighbours in the presence of German police."),
]

# Deportations of Jews from western, southern and central Europe
TRANSPORTS = [
    # n, from, c, d0, d1, dep, surv, trains, to, wiki
    ("France", "Drancy and other camps", "FRA", "1942-03-27", "1944-08-17", 75721, 2500, 79, "Auschwitz, Sobibor, Majdanek, Kaunas", "Drancy_internment_camp"),
    ("Netherlands", "Westerbork and Vught", "NLD", "1942-07-15", "1944-09-13", 107000, 5200, 98, "Auschwitz, Sobibor, Theresienstadt, Bergen-Belsen", "Westerbork_transit_camp"),
    ("Belgium", "Mechelen (Dossin barracks)", "BEL", "1942-08-04", "1944-07-31", 25484, 1207, 28, "Auschwitz", "Mechelen_transit_camp"),
    ("Hungary", "Hungarian provinces, then Budapest region", "HUN", "1944-05-15", "1944-07-09", 437402, None, 147, "Auschwitz", "Holocaust_in_Hungary"),
    ("Greece: Thessaloniki", "Baron Hirsch quarter, Thessaloniki", "GRC", "1943-03-15", "1943-08-10", [45000, 49000], 1950, 19, "Auschwitz", "History_of_the_Jews_in_Thessaloniki"),
    ("Slovakia, 1942", "Slovak assembly camps", "SVK", "1942-03-25", "1942-10-20", 57628, 800, 57, "Auschwitz, Majdanek and the Lublin district", "The_Holocaust_in_Slovakia"),
    ("Warsaw ghetto, Great Action", "Umschlagplatz, Warsaw", "POL", "1942-07-22", "1942-09-21", [254000, 265000], None, None, "Treblinka", "Grossaktion_Warsaw"),
    ("Theresienstadt to the East", "Theresienstadt ghetto", "CSK", "1942-01-09", "1944-10-28", 88000, 3600, 63, "Riga, Izbica, Treblinka, Maly Trostenets, Auschwitz", "Theresienstadt_Ghetto"),
    ("Italy", "Rome, Fossoli, Bolzano, Trieste", "ITA", "1943-10-18", "1944-12-14", [7500, 8500], 840, None, "Auschwitz, Bergen-Belsen", "The_Holocaust_in_Italy"),
    ("Norway", "Oslo harbour (SS Donau and others)", "NOR", "1942-11-26", "1943-02-24", 772, 34, 4, "Auschwitz", "The_Holocaust_in_Norway"),
]

# Höfle telegram, 11 January 1943: arrivals to 31 December 1942
REINHARD = [("Bełżec", 434508), ("Sobibor", 101370), ("Treblinka", 713555), ("Majdanek (Lublin)", 24733)]

LIBERATION = [
    # camp name as in camps.json, date, by
    ("Majdanek", "1944-07-23", "SUN"), ("Natzweiler-Struthof", "1944-11-23", "FRA"), ("Auschwitz", "1945-01-27", "SUN"),
    ("Gross-Rosen", "1945-02-13", "SUN"), ("Ohrdruf", "1945-04-04", "USA"), ("Buchenwald", "1945-04-11", "USA"),
    ("Mittelbau-Dora", "1945-04-11", "USA"), ("Bergen-Belsen", "1945-04-15", "GBR"), ("Sachsenhausen", "1945-04-22", "SUN"),
    ("Flossenbürg", "1945-04-23", "USA"), ("Dachau", "1945-04-29", "USA"), ("Ravensbrück", "1945-04-30", "SUN"),
    ("Neuengamme", "1945-05-02", "GBR"), ("Mauthausen", "1945-05-05", "USA"), ("Theresienstadt", "1945-05-08", "SUN"),
    ("Stutthof", "1945-05-09", "SUN"),
]

# Occupation regimes. k: A annexed, O military occupation, C client state, P puppet government
REGIMES = [
    # c, n, k, by, d0, d1, wiki
    ("AUT", "Austria (Anschluss)", "A", "DEU", "1938-03-13", "1945-04-27", "Anschluss"),
    ("CSK", "Sudetenland", "A", "DEU", "1938-10-01", "1945-05-08", "Reichsgau_Sudetenland"),
    ("CSK", "Protectorate of Bohemia and Moravia", "O", "DEU", "1939-03-16", "1945-05-09", "Protectorate_of_Bohemia_and_Moravia"),
    ("SVK", "Slovak Republic", "C", "DEU", "1939-03-14", "1945-04-04", "Slovak_Republic_(1939–1945)"),
    ("ALB", "Albania under Italy", "A", "ITA", "1939-04-07", "1943-09-08", "Italian_protectorate_of_Albania_(1939–1943)"),
    ("ALB", "Albania under Germany", "O", "DEU", "1943-09-10", "1944-11-29", "German_occupation_of_Albania"),
    ("POL", "Western Poland annexed to the Reich", "A", "DEU", "1939-10-08", "1945-03-30", "Polish_areas_annexed_by_Nazi_Germany"),
    ("POL", "General Government", "O", "DEU", "1939-10-26", "1945-01-19", "General_Government"),
    ("POL", "Eastern Poland annexed by the USSR", "A", "SUN", "1939-11-01", "1941-06-30", "Soviet_annexation_of_Eastern_Galicia,_Volhynia_and_Northern_Bukovina"),
    ("DNK", "Denmark", "O", "DEU", "1940-04-09", "1945-05-05", "Occupation_of_Denmark"),
    ("NOR", "Reichskommissariat Norwegen", "O", "DEU", "1940-04-09", "1945-05-08", "Reichskommissariat_Norwegen"),
    ("NOR", "Quisling government", "P", "DEU", "1942-02-01", "1945-05-08", "Quisling_regime"),
    ("NLD", "Reichskommissariat Niederlande", "O", "DEU", "1940-05-15", "1945-05-05", "German_occupation_of_the_Netherlands"),
    ("BEL", "Belgium and Northern France", "O", "DEU", "1940-05-28", "1944-09-04", "German_occupation_of_Belgium_during_World_War_II"),
    ("LUX", "Luxembourg", "A", "DEU", "1940-05-10", "1944-09-10", "German_occupation_of_Luxembourg_during_World_War_II"),
    ("FRA", "Occupied zone of France", "O", "DEU", "1940-06-22", "1944-08-25", "Zone_occupée"),
    ("FRA", "Vichy France", "C", "DEU", "1940-07-10", "1944-08-20", "Vichy_France"),
    ("FRA", "Alsace-Moselle", "A", "DEU", "1940-06-25", "1944-11-23", "Alsace-Moselle"),
    ("FRA", "Italian zone of France", "O", "ITA", "1940-06-25", "1943-09-08", "Italian_occupation_of_France_during_World_War_II"),
    ("GBR", "Channel Islands", "O", "DEU", "1940-06-30", "1945-05-09", "German_occupation_of_the_Channel_Islands"),
    ("EST", "Baltic states annexed by the USSR", "A", "SUN", "1940-06-17", "1941-07-01", "Occupation_of_the_Baltic_states"),
    ("EST", "Reichskommissariat Ostland", "O", "DEU", "1941-07-25", "1944-09-22", "Reichskommissariat_Ostland"),
    ("SUN", "Reichskommissariat Ukraine", "O", "DEU", "1941-09-01", "1944-03-01", "Reichskommissariat_Ukraine"),
    ("SUN", "Transnistria Governorate", "A", "ROU", "1941-08-19", "1944-01-29", "Transnistria_Governorate"),
    ("YUG", "Independent State of Croatia", "P", "DEU", "1941-04-10", "1945-05-08", "Independent_State_of_Croatia"),
    ("YUG", "Military administration in Serbia", "O", "DEU", "1941-04-22", "1944-10-20", "Territory_of_the_Military_Commander_in_Serbia"),
    ("YUG", "Italian-annexed Slovenia and Dalmatia", "A", "ITA", "1941-05-03", "1943-09-08", "Province_of_Ljubljana"),
    ("GRC", "Axis occupation of Greece", "O", "DEU", "1941-04-27", "1944-10-12", "Axis_occupation_of_Greece"),
    ("GRC", "Hellenic State (collaborationist)", "P", "DEU", "1941-04-30", "1944-10-12", "Hellenic_State_(1941–1944)"),
    ("GRC", "Bulgarian-annexed Thrace and Macedonia", "A", "BGR", "1941-04-20", "1944-10-25", "Bulgarian_occupation_of_Greece_during_World_War_II"),
    ("HUN", "German occupation of Hungary", "O", "DEU", "1944-03-19", "1945-04-04", "German_occupation_of_Hungary"),
    ("ITA", "Italian Social Republic", "P", "DEU", "1943-09-23", "1945-04-25", "Italian_Social_Republic"),
    ("CHN", "Manchukuo", "P", "JPN", "1932-03-01", "1945-08-19", "Manchukuo"),
    ("CHN", "Wang Jingwei regime", "P", "JPN", "1940-03-30", "1945-08-16", "Wang_Jingwei_regime"),
    ("CHN", "Hong Kong", "O", "JPN", "1941-12-25", "1945-08-30", "Japanese_occupation_of_Hong_Kong"),
    ("VNM", "French Indochina under Japanese control", "C", "JPN", "1940-09-22", "1945-03-09", "Japanese_invasion_of_French_Indochina"),
    ("VNM", "Empire of Vietnam", "P", "JPN", "1945-03-11", "1945-08-23", "Empire_of_Vietnam"),
    ("THA", "Thailand allied with Japan", "C", "JPN", "1941-12-21", "1945-08-16", "Thailand_in_World_War_II"),
    ("PHL", "Japanese occupation of the Philippines", "O", "JPN", "1942-01-02", "1945-09-02", "Japanese_occupation_of_the_Philippines"),
    ("PHL", "Second Philippine Republic", "P", "JPN", "1943-10-14", "1945-08-17", "Second_Philippine_Republic"),
    ("MYS", "Malaya and Singapore", "O", "JPN", "1942-02-15", "1945-09-12", "Japanese_occupation_of_Malaya"),
    ("IDN", "Dutch East Indies", "O", "JPN", "1942-03-09", "1945-08-17", "Japanese_occupation_of_the_Dutch_East_Indies"),
    ("MMR", "Burma", "O", "JPN", "1942-05-20", "1945-05-03", "Japanese_occupation_of_Burma"),
    ("MMR", "State of Burma", "P", "JPN", "1943-08-01", "1945-03-27", "State_of_Burma"),
    ("USA", "Guam", "O", "JPN", "1941-12-10", "1944-08-10", "Japanese_occupation_of_Guam"),
]

RESISTANCE = [
    # n, c, peak, peak_year, d0, d1, wiki, txt
    ("Home Army (Armia Krajowa)", "POL", [300000, 400000], 1944, "1942-02-14", "1945-01-19", "Home_Army",
     "The main Polish underground army, loyal to the government in exile in London; it fought the Warsaw Uprising of 1944."),
    ("Yugoslav Partisans", "YUG", 800000, 1945, "1941-06-22", "1945-05-15", "Yugoslav_Partisans",
     "Tito's communist-led army, the largest resistance movement in occupied Europe, which liberated most of Yugoslavia itself."),
    ("Chetniks", "YUG", [93000, 150000], 1943, "1941-04-17", "1945-05-15", "Chetniks",
     "Draža Mihailović's royalist Serb movement, which by 1943 often collaborated with the Italians and Germans against the Partisans."),
    ("Soviet partisans", "SUN", [250000, 500000], 1944, "1941-06-29", "1944-08-01", "Soviet_partisans",
     "Bands in the forests and marshes behind German lines, increasingly directed from Moscow, strongest in Belarus."),
    ("French Forces of the Interior", "FRA", [100000, 400000], 1944, "1940-06-18", "1944-10-01", "French_Forces_of_the_Interior",
     "The resistance networks and maquis, merged into one force in 1944; their numbers swelled after D-Day."),
    ("Italian resistance", "ITA", [200000, 300000], 1945, "1943-09-08", "1945-05-02", "Italian_resistance_movement",
     "Partisan brigades in German-occupied northern Italy, which rose in the cities in April 1945."),
    ("ELAS", "GRC", 50000, 1944, "1942-02-16", "1945-02-12", "Greek_People's_Liberation_Army",
     "The army of the communist-led National Liberation Front, the largest Greek resistance force."),
    ("EDES", "GRC", 12000, 1944, "1941-09-09", "1945-01-01", "National_Republican_Greek_League",
     "Napoleon Zervas's republican resistance army in Epirus."),
    ("National Liberation Movement", "ALB", 70000, 1944, "1942-09-16", "1944-11-29", "National_Liberation_Movement_(Albania)",
     "Communist-led Albanian partisans who drove out the Germans in November 1944."),
    ("Milorg", "NOR", 40000, 1945, "1941-12-01", "1945-05-08", "Milorg", "Norway's military resistance, tied to the government in exile in London."),
    ("Danish resistance", "DNK", 50000, 1945, "1940-04-09", "1945-05-05", "Danish_resistance_movement",
     "Sabotage and an underground press, which in 1943 ferried most Danish Jews to Sweden."),
    ("Slovak National Uprising", "SVK", [60000, 80000], 1944, "1944-08-29", "1944-10-28", "Slovak_National_Uprising",
     "An armed rising of Slovak army units and partisans against the Tiso regime and the Germans."),
    ("Ukrainian Insurgent Army", "SUN", [25000, 100000], 1944, "1942-10-14", "1949-12-31", "Ukrainian_Insurgent_Army",
     "Nationalist army that fought Germans, Soviets and Poles, and carried out the massacres of Poles in Volhynia."),
    ("Jewish Combat Organization (ŻOB)", "POL", [500, 750], 1943, "1942-07-28", "1944-10-02", "Jewish_Combat_Organization",
     "Young Jewish fighters who led the Warsaw Ghetto Uprising of April–May 1943."),
    ("Bielski partisans", "SUN", 1236, 1944, "1942-08-01", "1944-07-01", "Bielski_partisans",
     "A Jewish band in the forests of western Belarus that sheltered more than 1,200 people."),
    ("Philippine guerrillas", "PHL", 260000, 1945, "1942-04-09", "1945-08-15", "Philippine_resistance_against_Japan",
     "American-led and Filipino guerrilla units across the islands, supplied by submarine from Australia."),
    ("Hukbalahap", "PHL", [15000, 30000], 1944, "1942-03-29", "1945-08-15", "Hukbalahap", "Communist-led peasant army in central Luzon."),
    ("Malayan Peoples' Anti-Japanese Army", "MYS", [6000, 10000], 1945, "1941-12-18", "1945-12-01", "Malayan_Peoples'_Anti-Japanese_Army",
     "Mostly ethnic Chinese communist guerrillas in the jungles of Malaya."),
    ("Viet Minh", "VNM", 5000, 1945, "1941-05-19", "1945-08-19", "Viet_Minh", "Ho Chi Minh's independence league, which seized power in the August Revolution of 1945."),
]

REPRISALS = [
    # n, d0, d1, place, c, la, lo, dead, by, why, wiki
    ("Kragujevac massacre", "1941-10-21", None, "Kragujevac", "YUG", 44.016, 20.917, [2778, 2794], "Wehrmacht", "100 hostages for every German soldier killed, 50 for every one wounded", "Kragujevac_massacre"),
    ("Kraljevo massacre", "1941-10-15", "1941-10-20", "Kraljevo", "YUG", 43.725, 20.689, [1736, 2255], "Wehrmacht", "Partisan siege of the town", "Kraljevo_massacre"),
    ("Kondomari massacre", "1941-06-02", None, "Kondomari, Crete", "GRC", 35.507, 23.918, [23, 60], "Fallschirmjäger", "Cretan resistance to the airborne invasion", "Massacre_of_Kondomari"),
    ("Lidice massacre", "1942-06-10", None, "Lidice", "CSK", 50.143, 14.190, 340, "SS and Order Police", "The assassination of Reinhard Heydrich", "Lidice_massacre"),
    ("Ležáky", "1942-06-24", None, "Ležáky", "CSK", 49.835, 15.911, 33, "SS and Gestapo", "A radio transmitter of the Heydrich assassins found in the village", "Ležáky"),
    ("Kortelisy massacre", "1942-09-23", None, "Kortelisy", "SUN", 51.627, 24.384, 2875, "German police battalion", "Anti-partisan operation", "Kortelisy_massacre"),
    ("Domenikon massacre", "1943-02-16", None, "Domenikon", "GRC", 39.795, 22.240, 150, "Italian army", "A partisan ambush that killed nine Italian soldiers", "Domenikon_massacre"),
    ("Koriukivka massacre", "1943-03-01", "1943-03-02", "Koriukivka", "SUN", 51.774, 32.257, 6700, "German and Hungarian troops", "Partisan raid on the town", "Koriukivka_massacre"),
    ("Khatyn massacre", "1943-03-22", None, "Khatyn", "SUN", 54.335, 27.947, 149, "Schutzmannschaft Battalion 118, Dirlewanger", "Partisan ambush that killed a German officer", "Khatyn_massacre"),
    ("Massacre of the Acqui Division", "1943-09-21", "1943-09-26", "Cephalonia", "GRC", 38.180, 20.489, [1650, 5000], "1st Mountain Division", "Italian garrison resisted disarmament after Italy's surrender", "Massacre_of_the_Acqui_Division"),
    ("Massacre of Kalavryta", "1943-12-13", None, "Kalavryta", "GRC", 38.033, 22.112, [438, 700], "117th Jäger Division", "Execution of 77 German prisoners by ELAS", "Massacre_of_Kalavryta"),
    ("Ardeatine massacre", "1944-03-24", None, "Rome", "ITA", 41.857, 12.510, 335, "SS and SD under Kappler", "Partisan bomb in Via Rasella that killed 33 German police", "Ardeatine_massacre"),
    ("Tulle massacre", "1944-06-09", None, "Tulle", "FRA", 45.267, 1.770, 99, "2nd SS Panzer Division Das Reich", "Maquis attack on the German garrison", "Tulle_massacre"),
    ("Oradour-sur-Glane massacre", "1944-06-10", None, "Oradour-sur-Glane", "FRA", 45.928, 1.041, 643, "2nd SS Panzer Division Das Reich", "Resistance activity and the capture of an SS officer", "Oradour-sur-Glane_massacre"),
    ("Distomo massacre", "1944-06-10", None, "Distomo", "GRC", 38.428, 22.667, 218, "4th SS Polizei Division", "A partisan ambush", "Distomo_massacre"),
    ("Wola massacre", "1944-08-05", "1944-08-12", "Warsaw", "POL", 52.236, 20.960, [40000, 50000], "SS, Dirlewanger Brigade, police", "Himmler's order to crush the Warsaw Uprising", "Wola_massacre"),
    ("Sant'Anna di Stazzema massacre", "1944-08-12", None, "Sant'Anna di Stazzema", "ITA", 43.977, 10.297, 560, "16th SS Panzergrenadier Division", "Anti-partisan sweep", "Sant'Anna_di_Stazzema_massacre"),
    ("Marzabotto massacre", "1944-09-29", "1944-10-05", "Marzabotto", "ITA", 44.337, 11.205, [770, 1830], "16th SS Panzergrenadier Division", "Anti-partisan sweep against the Stella Rossa brigade", "Marzabotto_massacre"),
    ("Putten raid", "1944-10-01", None, "Putten", "NLD", 52.25, 5.53, 552, "Wehrmacht", "Resistance ambush of a German car; 602 men deported, 48 returned", "Putten_raid"),
    ("Sook Ching", "1942-02-18", "1942-03-04", "Singapore", "MYS", 1.29, 103.85, [5000, 50000], "Kempeitai", "Purge of 'anti-Japanese' Chinese after the fall of Singapore", "Sook_Ching"),
    ("Manila massacre", "1945-02-03", "1945-03-03", "Manila", "PHL", 14.59, 120.975, 100000, "Imperial Japanese Navy and Army", "The American recapture of Manila", "Manila_massacre"),
]
