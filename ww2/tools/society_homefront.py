"""Home fronts. Figures are standard values from the literature, compiled from memory (v=0); ranges where sources differ.
Rations: grams per week for an ordinary adult civilian, kcal = average daily intake (approximate)."""
SRC_RATION = "Collingham, The Taste of War (2011); Zweiniger-Bargielowska, Austerity in Britain; Barber & Harrison, The Soviet Home Front; Johnston, The Japanese Economy in the Second World War; Wikipedia: Rationing in the United Kingdom / United States / Germany"
RATIONS = [
 # c, year, meat, fat, sugar, bread, kcal, note
 ("GBR", 1940, 454, 227, 340, None, 3000, "Meat rationed by price (1s 10d a week); bread was never rationed during the war."),
 ("GBR", 1942, 400, 227, 227, None, 2900, "Fats = butter, margarine and lard; points scheme for tinned goods."),
 ("GBR", 1944, 400, 227, 227, None, 2900, None),
 ("GBR", 1945, 340, 198, 227, None, 2850, "Bread was rationed only after the war, 1946–48."),
 ("DEU", 1939, 500, 270, 250, 2400, 2435, "'Normal consumer' rations from September 1939."),
 ("DEU", 1942, 300, 206, 225, 2000, 1980, "Cuts of April 1942 caused unrest; partly restored after the harvest of occupied territories."),
 ("DEU", 1944, 250, 218, 225, 2425, 1930, None),
 ("DEU", 1945, 137, 75, 125, 1700, 1410, "Final months: distribution breaking down."),
 ("SUN", 1942, 300, 100, 100, 2800, [1100, 1500], "Dependants (category 4); category 1 workers got 5,600 g of bread a week."),
 ("SUN", 1943, 300, 100, 100, 2800, [1100, 1500], "Ration cards often could not be honoured; collective-farm markets and plots filled the gap."),
 ("SUN", 1944, 300, 100, 100, 2800, [1300, 1700], None),
 ("JPN", 1941, None, None, 140, 2310, 2100, "Staple rice ration 330 g a day from April 1941, increasingly replaced by barley, sweet potato and soy."),
 ("JPN", 1943, None, None, 70, 2310, 1960, None),
 ("JPN", 1944, None, None, None, 2310, 1900, "Sugar disappeared from the ration."),
 ("JPN", 1945, None, None, None, 2080, [1500, 1680], "Staple cut 10% to 297 g a day in July 1945."),
 ("USA", 1942, None, None, 227, None, 3300, "Sugar rationed from May 1942 at half a pound a week."),
 ("USA", 1943, 794, None, 227, None, 3300, "Meat, fats and cheese rationed by red points from March 1943, about 28 oz of meat a week."),
 ("USA", 1945, 794, None, 227, None, 3300, None),
]
SIEGE = [("Leningrad, workers, 20 Nov 1941", 1750), ("Leningrad, others, 20 Nov 1941", 875), ("USSR, heavy workers, 1942", 8400), ("USSR, workers (cat. 1), 1942", 5600), ("USSR, dependants, 1942", 2800)]

SRC_MOB = "Ellis, World War II: The Encyclopedia of Facts and Figures (1993); Harrison (ed.), The Economics of World War II; Wikipedia: World War II casualties"
# c, total mobilised (millions), 1939 population (millions)
MOB = [("SUN", [29.6, 34.5], 168.5), ("DEU", [17.9, 18.2], 79.4), ("USA", 16.1, 131.0), ("CHN", 14.0, 517.0), ("JPN", [7.4, 9.1], 71.4),
       ("GBR", 5.9, 47.8), ("FRA", 5.0, 41.7), ("ITA", [3.1, 4.5], 44.4), ("IND", 2.6, 378.0), ("POL", 1.0, 35.1), ("CAN", 1.1, 11.3),
       ("AUS", 1.0, 7.0), ("ROU", 1.2, 19.9), ("HUN", 0.9, 9.1), ("FIN", 0.53, 3.7), ("YUG", 0.8, 15.4), ("NZL", 0.19, 1.6)]

SRC_WOM = "Overy, Why the Allies Won (1995); Summerfield, Women Workers in the Second World War; Goldin, 'The Role of World War II in the Rise of Women's Employment' (1991); Barber & Harrison"
# women as % of the civilian labour force, c, ~1939, ~1944
WOMEN = [("SUN", 38, 55, "1940 and 1943"), ("DEU", 37, 51, "native Germans only; millions of foreign forced labourers also worked"),
         ("GBR", 26, 37, None), ("USA", 25, 36, "1940 and 1945"), ("JPN", 37, 42, "1940 and 1944")]

SRC_INT = "War Relocation Authority, Final Report (1946); Burton et al., Confinement and Ethnicity (NPS, 1999); Densho Encyclopedia; Wikipedia"
# id, name, kind, c, lat, lon, peak population, open, close, txt, wiki
INTERN = [
 ("manzanar", "Manzanar", "WRA camp", "USA", 36.728, -118.154, 10046, "1942-03-21", "1945-11-21", "In the Owens Valley of California, the best-known camp, photographed by Ansel Adams and Dorothea Lange.", "Manzanar"),
 ("tule-lake", "Tule Lake", "WRA camp", "USA", 41.889, -121.375, 18789, "1942-05-27", "1946-03-20", "The largest camp; from 1943 a high-security 'segregation center' for those judged disloyal after the loyalty questionnaire.", "Tule_Lake_National_Monument"),
 ("poston", "Poston", "WRA camp", "USA", 33.987, -114.401, 17814, "1942-05-08", "1945-11-28", "Three camps on the Colorado River Indian Reservation in Arizona.", "Poston_War_Relocation_Center"),
 ("gila-river", "Gila River", "WRA camp", "USA", 33.068, -111.731, 13348, "1942-07-20", "1945-11-10", "On the Gila River Indian Reservation south of Phoenix.", "Gila_River_War_Relocation_Center"),
 ("heart-mountain", "Heart Mountain", "WRA camp", "USA", 44.671, -108.948, 10767, "1942-08-12", "1945-11-10", "In Wyoming; home of the Fair Play Committee draft resisters.", "Heart_Mountain_Relocation_Center"),
 ("minidoka", "Minidoka", "WRA camp", "USA", 42.679, -114.244, 9397, "1942-08-10", "1945-10-28", "In southern Idaho, holding people mainly from Seattle and Portland.", "Minidoka_National_Historic_Site"),
 ("topaz", "Topaz", "WRA camp", "USA", 39.418, -112.772, 8130, "1942-09-11", "1945-10-31", "In the Utah desert; James Wakasa was shot dead by a guard here in 1943.", "Topaz_War_Relocation_Center"),
 ("amache", "Granada (Amache)", "WRA camp", "USA", 38.049, -102.329, 7318, "1942-08-27", "1945-10-15", "The smallest WRA camp, in south-east Colorado.", "Granada_War_Relocation_Center"),
 ("rohwer", "Rohwer", "WRA camp", "USA", 33.766, -91.275, 8475, "1942-09-18", "1945-11-30", "In the Arkansas Delta.", "Rohwer_War_Relocation_Center"),
 ("jerome", "Jerome", "WRA camp", "USA", 33.411, -91.466, 8497, "1942-10-06", "1944-06-30", "In Arkansas; the last camp to open and the first to close.", "Jerome_War_Relocation_Center"),
 ("crystal-city", "Crystal City", "Justice Department camp", "USA", 28.677, -99.828, 4000, "1942-12-01", "1947-11-01", "A family internment camp in Texas for Japanese, German and Italian nationals and Latin Americans deported to the US.", "Crystal_City_Internment_Camp"),
 ("hastings-park", "Hastings Park", "Assembly centre", "CAN", 49.282, -123.037, 8000, "1942-03-16", "1942-09-30", "Vancouver livestock barns used to hold Japanese Canadians before they were sent inland.", "Hastings_Park"),
 ("tashme", "Tashme", "Internment camp", "CAN", 49.27, -121.02, 2636, "1942-09-01", "1946-12-31", "The largest of the British Columbia interior camps for Japanese Canadians.", "Tashme"),
 ("isle-of-man", "Isle of Man camps", "Internment camp", "GBR", 54.15, -4.48, 14000, "1940-05-27", "1945-09-01", "Boarding houses in Douglas, Ramsey and Port Erin held German, Austrian and Italian 'enemy aliens', many of them Jewish refugees.", "Hutchinson_Internment_Camp"),
 ("hay", "Hay", "Internment camp", "AUS", -34.51, 144.84, 2542, "1940-09-07", "1946-05-01", "Held the 'Dunera boys', refugees deported from Britain on HMT Dunera in 1940.", "Hay_internment_and_POW_camps"),
 ("tatura", "Tatura", "Internment camp", "AUS", -36.44, 145.23, 4000, "1940-01-01", "1947-01-01", "A group of camps in Victoria holding German, Italian and Japanese civilians, including the Templer community from Palestine.", "Tatura,_Victoria"),
]
INTERN_TOTALS = [("Japanese Americans removed from the West Coast", 120000, "USA"), ("Japanese Canadians removed from coastal British Columbia", 22000, "CAN"),
                 ("Enemy aliens interned in Britain, 1940", 27000, "GBR"), ("Internees held in Australia", 12000, "AUS")]

SRC_EVAC = "Titmuss, Problems of Social Policy (1950); Harrison, Accounting for War; Wikipedia: Operation Pied Piper, Evacuation in the Soviet Union, Kinderlandverschickung"
EVAC = [
 ("pied-piper", "Operation Pied Piper", "GBR", "1939-09-01", "1939-09-03", [1500000, 3500000], "In three days 1.5 million people, mostly schoolchildren and mothers with young children, were moved from British cities by the official scheme, and perhaps 2 million more privately. Many drifted home during the Phoney War, and new waves followed the Blitz and the V-weapons.", "Operation_Pied_Piper"),
 ("soviet-industry", "Evacuation of Soviet industry", "SUN", "1941-07-01", "1941-12-31", [16000000, 17000000], "About 1,500 large factories were dismantled and shipped east by rail to the Urals, Siberia and Central Asia in the second half of 1941, with 16 million or more people. Many were producing again within months; Tankograd in Chelyabinsk was the best known.", "Evacuation_in_the_Soviet_Union"),
 ("leningrad", "Evacuation of Leningrad", "SUN", "1941-06-29", "1943-03-31", 1400000, "Around 1.4 million people were taken out of the besieged city, many over the ice road across Lake Ladoga.", "Siege_of_Leningrad"),
 ("klv", "Kinderlandverschickung", "DEU", "1940-09-27", "1945-05-08", [2000000, 2800000], "German children from bombed cities were sent to camps and host families in the countryside and occupied territories, often under Hitler Youth supervision.", "Kinderlandverschickung"),
 ("japan-gakudo", "Evacuation of Japanese schoolchildren", "JPN", "1944-08-04", "1945-08-15", [450000, 600000], "From August 1944 primary-school children from Tokyo and other cities were moved in school groups to temples and inns in the countryside before the B-29 raids.", "Evacuations_of_civilians_in_Japan_during_World_War_II"),
 ("finnish-war-children", "Finnish war children", "FIN", "1939-11-30", "1945-12-31", 70000, "About 70,000 Finnish children were sent to Sweden and Denmark; some never returned.", "Finnish_war_children"),
]
