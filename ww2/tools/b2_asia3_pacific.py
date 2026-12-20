"""Pacific: islands, naval, air, submarine, raids, Aleutians, New Guinea, Solomons, Philippines."""
from b2_asia_util import R
BATTLES = []
def b(*a, **k): R(BATTLES, *a, **k)
PW = 'Pacific War'
NG = 'New Guinea campaign'
SI = 'Solomon Islands campaign'
GC = 'Guadalcanal campaign'
PH1 = 'Philippines campaign (1941–1942)'
PH = 'Philippines campaign (1944–1945)'
GM = 'Gilbert and Marshall Islands campaign'
MP = 'Mariana and Palau Islands campaign'
AL = 'Aleutian Islands campaign'
VR = 'Volcano and Ryukyu Islands campaign'
AJ = 'Air raids on Japan'

b('Battle of Guam (1941)', '1941-12-08', '1941-12-10', 13.47, 144.75, 'P', PW, 'X', 'amphibious', 'USA', 'JPN',
  'George McMillin', 'Horii Tomitaro', 547, 5900, {'k': 17, 'c': 406}, {'k': 1},
  'Guam captured', 'The lightly defended US island fell in two days. It remained in Japanese hands until July 1944.')
b('Invasion of Tulagi (May 1942)', '1942-05-03', '1942-05-04', -9.1, 160.15, 'P', SI, 'X', 'amphibious', 'USA', 'JPN',
  'Frank Jack Fletcher', 'Shima Kiyohide', None, 400, {'t': 3}, {'k': 87},
  'Japanese seaplane base set up; US carrier raid', 'Japan seized Tulagi as part of the Port Moresby operation, and Yorktown\'s aircraft struck the anchorage. It opened the Coral Sea battle.', wt='Invasion of Tulagi (May 1942)')
b('Battle of the Points', '1942-01-23', '1942-02-13', 14.55, 120.45, 'P', PH1, 'A', 'battle', 'USA PHL', 'JPN',
  'Jonathan Wainwright', 'Homma Masaharu', None, 2000, None, {'k': 900},
  'Japanese amphibious landings on Bataan destroyed', 'Japanese battalions landed behind US-Filipino lines on Bataan\'s west coast. They were wiped out by improvised units including airmen and sailors.', wt='Battle of the Points')
b('Battle of the Pockets', '1942-01-26', '1942-02-17', 14.6, 120.5, 'P', PH1, 'A', 'battle', 'USA PHL', 'JPN',
  'Jonathan Wainwright', 'Kimura Naoki', None, None, None, None,
  'Japanese salients eliminated', 'Pockets of Japanese troops that broke through the Bataan line were surrounded and destroyed. The successes gave Bataan two more months.')
b('Bataan Death March', '1942-04-09', '1942-04-17', 14.8, 120.5, 'P', PH1, 'X', 'operation', 'USA PHL', 'JPN',
  'Edward P. King', 'Homma Masaharu', 76000, None, {'k': [5500, 18000]}, None,
  'Thousands of prisoners die on the march', 'Some 76,000 US and Filipino prisoners were forced to march about 100 km to Camp O\'Donnell. Thousands died of abuse, disease and executions.')
b('Battle of Mindanao (1942)', '1942-04-29', '1942-05-10', 7.8, 124.5, 'P', PH1, 'X', 'battle', 'USA PHL', 'JPN',
  'William F. Sharp', 'Kawaguchi Kiyotake', 25000, 5000, None, None,
  'Mindanao force surrenders', 'Japanese forces landed on Mindanao in the last phase of the Philippine conquest. Many Filipino soldiers refused to surrender and joined guerrilla groups.', wt='Japanese invasion of Mindanao', n='Battle of Mindanao (1942)')
b('Battle of Rabaul (1942)', '1942-01-23', '1942-01-23', -4.2, 152.18, 'P', NG, 'X', 'amphibious', 'AUS', 'JPN',
  'John Scanlan', 'Horii Tomitaro', 1400, 5300, {'k': 28, 'c': 1000}, {'k': 16},
  'Rabaul falls; becomes Japan\'s main base in the south', 'The Australian Lark Force was overwhelmed in a day. About a thousand prisoners died when the Montevideo Maru was sunk by a US submarine.')
b('Invasion of Lae–Salamaua', '1942-03-08', '1942-03-13', -6.73, 147.0, 'P', NG, 'X', 'amphibious', 'AUS', 'JPN',
  '', 'Kajioka Sadamichi', None, None, None, None,
  'Japanese land on New Guinea', 'Japanese forces seized Lae and Salamaua on the Huon Gulf. US carrier aircraft attacked the invasion fleet over the Owen Stanley range.', wt='Invasion of Salamaua–Lae')
b('Raid on Lae and Salamaua', '1942-03-10', '1942-03-10', -7.0, 147.0, 'P', NG, 'A', 'air', 'USA', 'JPN',
  'Wilson Brown', '', None, None, {'t': 1}, {'k': 130},
  'Carrier aircraft sink three transports', 'Aircraft from Lexington and Yorktown flew over the mountains to hit ships at Lae and Salamaua. The losses delayed Japanese plans for Port Moresby.', aircraftA=104)
b('Marshalls–Gilberts raids', '1942-02-01', '1942-02-01', 9.0, 168.0, 'P', PW, 'A', 'air', 'USA', 'JPN',
  'William Halsey;Frank Jack Fletcher', 'Inoue Shigeyoshi', None, None, {'k': 13}, {'k': 100},
  'First US carrier offensive of the war', 'Enterprise and Yorktown raided Kwajalein, Wotje and other atolls. Damage was modest but morale gains were large.')
b('Battle of Kokoda', '1942-07-27', '1942-07-29', -8.88, 147.73, 'P', NG, 'X', 'battle', 'AUS', 'JPN',
  'William Owen', 'Tsukamoto Hatsuo', 80, 660, {'k': 6}, {'k': 12},
  'Japanese seize Kokoda airstrip', 'The first battle along the Kokoda Track. The 39th Battalion lost the plateau and its commander.', wt='Battle of Kokoda')
b('Battle of Isurava', '1942-08-26', '1942-08-31', -8.97, 147.73, 'P', NG, 'X', 'battle', 'AUS', 'JPN',
  'Arnold Potts', 'Horii Tomitaro', 2290, 3000, {'k': 99, 'w': 111}, {'k': 140, 'w': 231},
  'Australians withdraw after hard fight', 'A stubborn Australian delaying action at Isurava. Private Bruce Kingsbury won the first Victoria Cross on Australian soil.')
b('Battle of Mission Ridge–Brigade Hill', '1942-09-06', '1942-09-09', -9.1, 147.6, 'P', NG, 'X', 'battle', 'AUS', 'JPN',
  'Arnold Potts', 'Horii Tomitaro', 1400, 1570, {'k': 87, 'w': 77}, {'k': 60, 'w': 165},
  'Australian brigade forced back', 'A Japanese envelopment broke the 21st Brigade\'s position. It was the last major Japanese success on the track.', wt='Battle of Mission Ridge–Brigade Hill')
b('Battle of Ioribaiwa', '1942-09-14', '1942-09-16', -9.27, 147.4, 'P', NG, 'I', 'battle', 'AUS', 'JPN',
  'Kenneth Eather', 'Horii Tomitaro', 2000, 2300, None, None,
  'Japanese high-water mark on the Kokoda Track', 'The Japanese reached Ioribaiwa within sight of Port Moresby. They were then ordered to withdraw because of Guadalcanal.')
b('Battle of Eora Creek', '1942-10-22', '1942-10-28', -9.0, 147.7, 'P', NG, 'A', 'battle', 'AUS', 'JPN',
  'Arthur Allen;George Vasey', 'Horii Tomitaro', 2000, 1100, {'k': 99, 'w': 192}, {'k': 69},
  'Japanese rearguard broken', 'The Australian counter-offensive met strong rearguards at Eora Creek. It reopened the way to Kokoda.', wt='Battle of Eora Creek–Templeton\'s Crossing II', n="Battle of Eora Creek–Templeton's Crossing")
b('Battle of Oivi–Gorari', '1942-11-04', '1942-11-11', -8.85, 148.0, 'P', NG, 'A', 'battle', 'AUS', 'JPN',
  'George Vasey', 'Horii Tomitaro', None, 2800, {'k': 121, 'w': 225}, {'k': 430},
  'Japanese South Seas Force routed', 'The Australians enveloped the Japanese at Gorari, ending the Kokoda campaign. General Horii drowned crossing the Kumusi river.')
b('Battle of Goodenough Island', '1942-10-22', '1942-10-26', -9.35, 150.3, 'P', NG, 'A', 'amphibious', 'AUS', 'JPN',
  'Arthur Arnold', '', 640, 290, {'k': 13}, {'k': 39},
  'Stranded Japanese evacuated', 'Australians landed to clear Japanese marines stranded during the Milne Bay operation. The island later became an Allied air base.')
b('Battle of Wau', '1943-01-29', '1943-01-31', -7.34, 146.72, 'P', NG, 'A', 'battle', 'AUS USA', 'JPN',
  'Murray Moten', 'Okabe Toru', 3200, 2500, {'k': 349}, {'k': 1200},
  'Airfield held by air-landed reinforcements', 'Japanese troops reached the edge of Wau airfield. Australian troops flown in under fire drove them back.')
b('Salamaua–Lae campaign', '1943-04-22', '1943-09-16', -7.0, 147.0, 'P', NG, 'A', 'operation', 'AUS USA', 'JPN',
  'Stanley Savige;Edmund Herring', 'Nakano Hidemitsu', 30000, 10000, {'k': 1083}, {'k': 8100},
  'Lae and Salamaua captured', 'A series of Australian and US operations converged on Lae. It drew Japanese troops away from Lae before the main assault.')
b('Landing at Nadzab', '1943-09-05', '1943-09-05', -6.57, 146.73, 'P', NG, 'A', 'air', 'USA AUS', 'JPN',
  'George Kenney;George Vasey', '', 1700, None, {'k': 0}, None,
  'Paratroopers seize Nadzab airfield', 'The US 503rd Parachute Infantry Regiment dropped unopposed in the Markham valley. Australian infantry were then flown in to attack Lae.')
b('Landing at Lae', '1943-09-04', '1943-09-16', -6.73, 147.0, 'P', NG, 'A', 'amphibious', 'AUS USA', 'JPN',
  'George Wootten;Daniel Barbey', 'Nakano Hidemitsu', None, None, {'k': 77}, None,
  'Lae captured in a pincer', 'The 9th Australian Division landed east of Lae while the 7th came from Nadzab. Lae fell on 16 September.')
b('Huon Peninsula campaign', '1943-09-22', '1944-03-01', -6.3, 147.5, 'P', NG, 'A', 'operation', 'AUS USA', 'JPN',
  'George Wootten;Frank Berryman', 'Adachi Hatazo', 13100, 12500, {'k': 1028}, {'k': 5500},
  'Huon Peninsula cleared', 'The Australians took Finschhafen and Sattelberg. It secured the Vitiaz Strait for the advance on New Britain.')
b('Battle of Sattelberg', '1943-11-17', '1943-11-25', -6.48, 147.78, 'P', NG, 'A', 'battle', 'AUS', 'JPN',
  'George Wootten', 'Katagiri Shigeru', None, None, None, None,
  'Mission hilltop taken', 'Australian infantry with Matilda tanks fought up steep jungle slopes to the old Lutheran mission. Sergeant Tom Derrick won the Victoria Cross.')
b('Finisterre Range campaign', '1943-09-17', '1944-04-24', -5.88, 145.9, 'P', NG, 'A', 'operation', 'AUS', 'JPN',
  'George Vasey', 'Nakai Masutaro', None, None, {'k': 204}, {'k': 800},
  'Shaggy Ridge captured', 'The 7th Australian Division fought up the Ramu valley. The capture of Shaggy Ridge opened the way to Madang.')
b('Battle of Arawe', '1943-12-15', '1944-02-24', -6.17, 149.0, 'P', 'New Britain campaign', 'A', 'amphibious', 'USA', 'JPN',
  'Julian W. Cunningham', 'Komori Masamitsu', 4750, 1000, {'k': 118, 'w': 352}, {'k': 304},
  'Diversionary beachhead held', 'A US cavalry regiment landed on New Britain\'s south coast. It diverted Japanese attention from Cape Gloucester.')
b('Battle of Cape Gloucester', '1943-12-26', '1944-01-16', -5.45, 148.4, 'P', 'New Britain campaign', 'A', 'amphibious', 'USA', 'JPN',
  'William H. Rupertus', 'Matsuda Iwao', 12500, 10500, {'k': 310, 'w': 1083}, {'k': 2000},
  'Airfields seized on New Britain', 'The 1st Marine Division landed in monsoon rains. It helped isolate Rabaul.')
b('Battle of Saidor', '1944-01-02', '1944-02-10', -5.63, 146.47, 'P', NG, 'A', 'amphibious', 'USA', 'JPN',
  'Clarence A. Martin', 'Adachi Hatazo', 7000, None, {'k': 55}, {'k': 1275},
  'Landing cuts Japanese line of retreat', 'US troops landed behind Japanese forces retreating from the Huon Peninsula. Many Japanese escaped through the mountains.', wt='Landing at Saidor')
b('Admiralty Islands campaign', '1944-02-29', '1944-05-18', -2.05, 147.4, 'P', NG, 'A', 'amphibious', 'USA AUS', 'JPN',
  'Innis P. Swift;William C. Chase', 'Ezaki Yoshio', 35000, 4000, {'k': 326, 'w': 1189}, {'k': 3280},
  'Manus becomes a major fleet base', 'A reconnaissance in force at Los Negros was reinforced into an invasion. Seeadler Harbour became a vast Allied naval base.')
b('Operations Reckless and Persecution', '1944-04-22', '1944-06-06', -2.6, 140.7, 'P', NG, 'A', 'amphibious', 'USA AUS', 'JPN',
  'Robert Eichelberger', 'Adachi Hatazo', 52000, 11000, {'k': 157, 'w': 1057}, {'k': 3300, 'c': 600},
  'Hollandia and Aitape seized', 'MacArthur leapfrogged 800 km past the Japanese 18th Army. Hollandia became his main headquarters and base.', n='Battle of Hollandia', wt='Battle of Hollandia')
b('Battle of Driniumor River', '1944-07-10', '1944-08-25', -3.15, 142.65, 'P', NG, 'A', 'battle', 'USA', 'JPN',
  'Charles P. Hall', 'Adachi Hatazo', 20000, 20000, {'k': 440, 'w': 2550}, {'k': 8800},
  '18th Army counter-attack defeated', 'The Japanese 18th Army attacked the Aitape perimeter to break out. It was shattered in jungle fighting along the river.')
b('Battle of Wakde', '1944-05-17', '1944-05-21', -1.95, 139.0, 'P', NG, 'A', 'amphibious', 'USA', 'JPN',
  'Jens A. Doe', '', None, 800, {'k': 40, 'w': 107}, {'k': 759, 'c': 4},
  'Island airfield taken', 'US troops seized Wakde island for its airfield. Fighting continued on the mainland at Lone Tree Hill.')
b('Battle of Lone Tree Hill', '1944-06-20', '1944-06-25', -1.95, 138.95, 'P', NG, 'A', 'battle', 'USA', 'JPN',
  'Franklin C. Sibert', 'Tagami Hachiro', None, None, {'k': 150, 'w': 550}, {'k': 1000},
  'Japanese position near Sarmi taken', 'A bitter fight for a coral ridge near Maffin Bay. It was one of the hardest small battles in New Guinea.')
b('Battle of Biak', '1944-05-27', '1944-08-17', -1.0, 136.0, 'P', NG, 'A', 'amphibious', 'USA', 'JPN',
  'Horace Fuller;Robert Eichelberger', 'Kuzume Naoyuki', 12000, 11400, {'k': 438, 'w': 2361}, {'k': 6125, 'c': 460},
  'Biak airfields taken after long fight', 'Japanese defenders in caves fought a new style of defence in depth. The Japanese navy\'s attempt to reinforce the island was abandoned before the Philippine Sea.')
b('Battle of Noemfoor', '1944-07-02', '1944-08-31', -1.05, 134.85, 'P', NG, 'A', 'amphibious', 'USA AUS', 'JPN',
  'Edwin D. Patrick', 'Shimizu Suesada', 13000, 2500, {'k': 66, 'w': 343}, {'k': 1730, 'c': 186},
  'Island airfields captured', 'A US task force including paratroopers took Noemfoor. Its airfields supported the advance to the Vogelkop.')
b('Battle of Sansapor', '1944-07-30', '1944-08-31', -0.5, 132.08, 'P', NG, 'A', 'amphibious', 'USA', 'JPN',
  'Franklin C. Sibert', '', None, None, {'k': 14}, {'k': 385},
  'Vogelkop airfields secured unopposed', 'The landing at Sansapor completed MacArthur\'s advance along New Guinea\'s north coast. It left Japanese forces stranded at Manokwari and Sorong.')
b('Battle of Morotai', '1944-09-15', '1945-08-15', 2.3, 128.4, 'P', NG, 'A', 'amphibious', 'USA AUS', 'JPN',
  'Charles P. Hall', 'Kawashima Takenobu', 40000, 500, {'k': 30, 'w': 85}, {'k': 300},
  'Air base set up to cover the Philippines', 'Taken the same day as Peleliu at far lower cost. Private Teruo Nakamura held out there until 1974.')
b('Aitape–Wewak campaign', '1944-11-01', '1945-08-15', -3.55, 143.6, 'P', NG, 'A', 'operation', 'AUS', 'JPN',
  'Jack Stevens', 'Adachi Hatazo', 13000, 35000, {'k': 451, 'w': 1163}, {'k': 9000},
  'Japanese 18th Army squeezed into the Prince Alexander Mountains', 'The Australian 6th Division cleared the coast and captured Wewak. Adachi surrendered on 13 September 1945.')
b('Bougainville campaign (1944–45)', '1944-11-01', '1945-08-15', -6.2, 155.5, 'P', SI, 'A', 'operation', 'AUS', 'JPN',
  'Stanley Savige', 'Kanda Masatane', 30000, 40000, {'k': 516, 'w': 1572}, {'k': 8500},
  'Japanese pushed into southern Bougainville', 'Australian II Corps took over from the Americans and launched an offensive. Critics questioned the cost of these "unnecessary campaigns".', wt='Bougainville campaign', n='Bougainville campaign (Australian phase)')
b('Battle of Slater\'s Knoll', '1945-03-28', '1945-04-06', -6.85, 155.6, 'P', SI, 'A', 'battle', 'AUS', 'JPN',
  'Stanley Savige', 'Kanda Masatane', None, 2400, {'k': 189}, {'k': 620},
  'Japanese counter-offensive smashed', 'The Japanese 6th Division attacked Australian positions. Matilda tanks helped break the attack in the last major battle on Bougainville.')
b('Battle of Tenaru', '1942-08-21', '1942-08-21', -9.42, 160.08, 'P', GC, 'A', 'battle', 'USA', 'JPN',
  'Alexander Vandegrift', 'Ichiki Kiyonao', 2500, 917, {'k': 44, 'w': 71}, {'k': 777, 'c': 15},
  'Ichiki detachment annihilated', 'Japan\'s first ground counter-attack on Guadalcanal. The Ichiki Detachment was destroyed charging across a sandbar.')
b('Battle of the Matanikau', '1942-09-23', '1942-10-09', -9.42, 159.93, 'P', GC, 'A', 'battle', 'USA', 'JPN',
  'Alexander Vandegrift', 'Maruyama Masao', None, None, {'k': 156}, {'k': 700},
  'Marines push west across the river', 'A series of Marine actions along the Matanikau river. They disrupted Japanese preparations for the October offensive.', wt='Actions along the Matanikau', n='Actions along the Matanikau')
b('Battle of Cape Esperance', '1942-10-11', '1942-10-12', -9.1, 159.6, 'P', GC, 'A', 'naval', 'USA', 'JPN',
  'Norman Scott', 'Goto Aritomo', 9, 8, {'k': 163}, {'k': [341, 454]},
  'US radar-directed night victory', 'US cruisers intercepted a Japanese bombardment force at night. Admiral Goto was mortally wounded, but a convoy still landed troops.')
b('Battle for Henderson Field', '1942-10-23', '1942-10-26', -9.43, 160.05, 'P', GC, 'A', 'battle', 'USA', 'JPN',
  'Alexander Vandegrift', 'Hyakutake Harukichi;Maruyama Masao', 23000, 20000, {'k': 86}, {'k': [2200, 3000]},
  'Japanese October offensive fails', 'The Japanese 2nd Division attacked the airfield perimeter through the jungle. Marine and Army defenders, including Sgt John Basilone, held.')
b('Battle of Tassafaronga', '1942-11-30', '1942-11-30', -9.25, 159.8, 'P', GC, 'X', 'naval', 'USA', 'JPN',
  'Carleton H. Wright', 'Tanaka Raizo', 11, 8, {'k': 395}, {'k': 197},
  'Japanese destroyers sink one cruiser and cripple three', 'A US cruiser force surprised a Japanese supply run but was devastated by Long Lance torpedoes. It was one of the worst US naval defeats.')
b('Battle of Rennell Island', '1943-01-29', '1943-01-30', -11.5, 160.2, 'P', GC, 'X', 'naval', 'USA', 'JPN',
  'Robert C. Giffen', '', 18, 43, {'k': 85}, {'t': 10},
  'USS Chicago sunk', 'Japanese torpedo bombers attacked a US cruiser force south of Guadalcanal. The Japanese evacuation of Guadalcanal went ahead unhindered.', aircraftX=43)
b('Operation Ke', '1943-01-14', '1943-02-07', -9.3, 159.75, 'P', GC, 'X', 'naval', 'USA', 'JPN',
  'William Halsey', 'Yamamoto Isoroku;Hashimoto Shintaro', None, None, None, None,
  'Japan evacuates Guadalcanal', 'Destroyers evacuated about 10,600 Japanese troops in three nights. The Americans did not realise until it was over.')
b('Operation I-Go', '1943-04-01', '1943-04-16', -9.0, 155.0, 'P', SI, 'X', 'air', 'USA AUS NZL', 'JPN',
  '', 'Yamamoto Isoroku', None, 350, {'t': 25}, {'t': 55},
  'Japanese air offensive has little effect', 'Carrier and land aircraft attacked Allied bases in the Solomons and New Guinea. Pilot claims were greatly exaggerated.', aircraftX=350, n='Operation I-Go')
b('Battle of Kula Gulf', '1943-07-06', '1943-07-06', -8.0, 157.2, 'P', SI, 'I', 'naval', 'USA', 'JPN',
  'Walden L. Ainsworth', 'Akiyama Teruo', 6, 10, {'k': 168}, {'k': 324},
  'USS Helena sunk; two Japanese destroyers lost', 'A night action during the New Georgia campaign. Most troops on the Japanese transport run landed.')
b('Battle of Kolombangara', '1943-07-13', '1943-07-13', -7.9, 157.1, 'P', SI, 'X', 'naval', 'USA NZL', 'JPN',
  'Walden L. Ainsworth', 'Izaki Shunji', 13, 6, {'k': 89}, {'k': 482},
  'Cruiser Jintsu sunk; Allied cruisers torpedoed', 'Japanese destroyers\' torpedoes damaged three Allied cruisers and sank a destroyer. The light cruiser Jintsu was sunk with Admiral Izaki.')
b('Battle of Munda Point', '1943-07-22', '1943-08-05', -8.33, 157.27, 'P', SI, 'A', 'battle', 'USA', 'JPN',
  'Oscar Griswold', 'Sasaki Noboru', 30000, 10500, {'k': 1195}, {'k': 2500},
  'Munda airfield captured', 'The main objective of the New Georgia campaign. Inexperienced US divisions struggled until reinforced.')
b('Battle of Vella Gulf', '1943-08-06', '1943-08-07', -7.9, 156.9, 'P', SI, 'A', 'naval', 'USA', 'JPN',
  'Frederick Moosbrugger', 'Sugiura Kaju', 6, 4, None, {'k': 1210},
  'Three Japanese destroyers sunk without US loss', 'US destroyers ambushed a Tokyo Express run at night with torpedoes. It was the first US night surface victory relying on destroyers alone.')
b('Battle of Vella Lavella (land)', '1943-08-15', '1943-10-09', -7.75, 156.65, 'P', SI, 'A', 'amphibious', 'USA NZL', 'JPN',
  'Theodore S. Wilkinson;Harold Barrowclough', 'Ijuin Matsuji', 9600, 750, {'k': 150}, {'k': 250},
  'Island seized, bypassing Kolombangara', 'The first major use of island-hopping in the Solomons. New Zealand troops cleared the north of the island.')
b('Naval Battle of Vella Lavella', '1943-10-06', '1943-10-07', -7.6, 156.5, 'P', SI, 'X', 'naval', 'USA', 'JPN',
  'Frank R. Walker', 'Ijuin Matsuji', 6, 9, {'k': 121}, {'k': 138},
  'Japanese evacuate the island garrison', 'Japanese destroyers covering the evacuation fought US destroyers. Each side lost one destroyer, and the evacuation succeeded.')
b('Battle of the Treasury Islands', '1943-10-25', '1943-11-12', -7.4, 155.6, 'P', SI, 'A', 'amphibious', 'NZL USA', 'JPN',
  'Robert Row', '', 7700, 225, {'k': 52}, {'k': 205},
  'New Zealanders take Treasury Islands', 'New Zealand\'s first opposed landing since Gallipoli. It prepared the way for Bougainville.')
b('Raid on Choiseul', '1943-10-27', '1943-11-04', -7.0, 156.9, 'P', SI, 'A', 'operation', 'USA', 'JPN',
  'Victor Krulak', '', 650, 3000, {'k': 13}, {'k': 143},
  'Diversion succeeds', 'A Marine parachute battalion raided Choiseul to distract from Bougainville. They were evacuated by PT boats, including one commanded by John F. Kennedy.', wt='Raid on Choiseul')
b('Battle of Empress Augusta Bay', '1943-11-02', '1943-11-02', -6.4, 154.6, 'P', SI, 'A', 'naval', 'USA', 'JPN',
  'Aaron S. Merrill', 'Omori Sentaro', 12, 10, {'k': 19}, {'k': 658},
  'Bougainville beachhead protected', 'US cruisers and destroyers turned back a Japanese force sent to attack transports. Japan lost a cruiser and a destroyer.')
b('Bombing of Rabaul (November 1943)', '1943-11-02', '1943-11-11', -4.2, 152.18, 'P', SI, 'A', 'air', 'USA NZL AUS', 'JPN',
  'George Kenney;Frederick Sherman', 'Kusaka Jinichi', None, None, {'t': 20}, {'t': 70},
  'Japanese cruiser force at Rabaul neutralised', 'Carrier strikes and Fifth Air Force raids damaged heavy cruisers at Rabaul. Japan withdrew its cruisers to Truk.')
b('Battle of Cape St. George', '1943-11-25', '1943-11-26', -5.0, 153.5, 'P', SI, 'A', 'naval', 'USA', 'JPN',
  'Arleigh Burke', 'Kagawa Kiyoto', 5, 5, None, {'k': 647},
  'Three Japanese destroyers sunk', 'Arleigh "31-Knot" Burke\'s destroyers caught a transport run off New Ireland. It was the last surface action of the Solomons campaign.')
b('Battle of Piva Forks', '1943-11-19', '1943-11-25', -6.2, 155.05, 'P', SI, 'A', 'battle', 'USA', 'JPN',
  'Allen H. Turnage', '', None, None, {'k': 115}, {'k': 1107},
  'Japanese counter-attacks on the perimeter beaten', 'Marines extended the Bougainville perimeter inland against Japanese positions. The airfields were then built in safety.', wt='Battle of Piva Forks')
b('Battle of Hellzapoppin Ridge and Hill 600A', '1943-12-06', '1943-12-24', -6.17, 155.07, 'P', SI, 'A', 'battle', 'USA', 'JPN',
  'Allen H. Turnage', '', None, None, {'k': 12}, {'k': 50},
  'Ridge cleared with air support', 'A Marine fight for a ridge overlooking Empress Augusta Bay. Close air support was critical.')
b('Battle of the Green Islands', '1944-02-15', '1944-02-27', -4.5, 154.15, 'P', SI, 'A', 'amphibious', 'NZL USA', 'JPN',
  'Harold Barrowclough', '', 5800, 120, {'k': 13}, {'k': 120},
  'Airfield built to tighten the ring around Rabaul', 'New Zealand and US troops took Nissan island. It completed the isolation of Rabaul.')
b('Battle of Emirau', '1944-03-20', '1944-03-20', -1.65, 149.98, 'P', SI, 'A', 'amphibious', 'USA', 'JPN',
  'Alfred H. Noble', '', 4000, None, None, None,
  'Unopposed landing closes Rabaul ring', 'The capture of Emirau completed Operation Cartwheel. Rabaul with some 100,000 Japanese was left to wither.', wt='Landing on Emirau')
b('Battle of Makin', '1943-11-20', '1943-11-24', 3.07, 172.8, 'P', GM, 'A', 'amphibious', 'USA', 'JPN',
  'Ralph C. Smith;Richmond K. Turner', 'Seizo Ishikawa', 6470, 800, {'k': 763, 'w': 185}, {'k': 395, 'c': 104},
  'Atoll taken; escort carrier sunk', 'The Army capture of Butaritari took longer than expected. The escort carrier Liscome Bay was torpedoed offshore with heavy loss of life.', n='Battle of Makin', figs=[('Wikipedia infobox', 763, 499, 'US total includes 644 lost on Liscome Bay')])
b('Makin Island raid', '1942-08-17', '1942-08-18', 3.07, 172.8, 'P', GM, 'A', 'operation', 'USA', 'JPN',
  'Evans Carlson', '', 222, 83, {'k': 30}, {'k': 83},
  'Raiders destroy garrison but leave nine behind', 'Carlson\'s Raiders landed from submarines on Makin. Nine Marines left behind were later beheaded.')
b('Battle of Eniwetok', '1944-02-17', '1944-02-23', 11.4, 162.3, 'P', GM, 'A', 'amphibious', 'USA', 'JPN',
  'Harry W. Hill;Thomas E. Watson', 'Nishida Yoshima', 8000, 3500, {'k': 313, 'w': 879}, {'k': 3380, 'c': 105},
  'Eniwetok atoll seized', 'The capture of Eniwetok gave the US a forward base for the Marianas. It was taken months ahead of schedule.')
b('Battle of Kwajalein: Roi-Namur', '1944-02-01', '1944-02-02', 9.4, 167.47, 'P', GM, 'A', 'amphibious', 'USA', 'JPN',
  'Harry Schmidt', 'Akiyama Monzo', 20000, 3500, {'k': 313, 'w': 502}, {'k': 3472, 'c': 91},
  'Twin islands taken in a day', 'The 4th Marine Division captured Roi and Namur in the northern Kwajalein atoll. A bunker full of torpedo warheads exploded, killing 20 Marines.', wt='Battle of Kwajalein', n='Landing on Roi-Namur')
b('Operation Desecrate One', '1944-03-30', '1944-03-31', 7.35, 134.47, 'P', MP, 'A', 'air', 'USA', 'JPN',
  'Marc Mitscher', 'Koga Mineichi', None, None, {'t': 25}, {'t': 150},
  'Palau anchorage struck', 'Fast carrier raids on Palau, Yap and Woleai sank dozens of ships. Admiral Koga died in an air crash escaping the threat.')
b('Battle of Angaur', '1944-09-17', '1944-10-22', 6.91, 134.14, 'P', MP, 'A', 'amphibious', 'USA', 'JPN',
  'Paul J. Mueller', 'Goto Ushio', 21000, 1400, {'k': 260, 'w': 1354}, {'k': 1338, 'c': 59},
  'Angaur captured; airfield built', 'The 81st Infantry Division captured Angaur alongside Peleliu. A bomber airfield was built there.')
b('Battle of Ulithi', '1944-09-23', '1944-09-23', 10.0, 139.7, 'P', MP, 'A', 'amphibious', 'USA', 'JPN',
  '', '', None, None, None, None,
  'Unopposed seizure of a vast lagoon', 'Ulithi became the largest US naval anchorage in the western Pacific. It served as the main fleet base for Leyte, Iwo Jima and Okinawa.', wt='Ulithi', n='Occupation of Ulithi')
b('Mariana Islands bombing: Japanese air attacks on the Mariana Islands', '1944-11-02', '1945-01-02', 15.0, 145.6, 'P', AJ, 'X', 'air', 'USA', 'JPN',
  '', '', None, None, {'k': 45}, {'t': 37},
  'B-29s destroyed on the ground', 'Japanese aircraft staging through Iwo Jima attacked B-29 bases on Saipan and Tinian. The raids were one reason for invading Iwo Jima.', wt='Japanese air attacks on the Mariana Islands', n='Japanese air attacks on the Mariana Islands')
b('Battle of Ormoc Bay', '1944-11-11', '1944-12-21', 11.0, 124.6, 'P', PH, 'A', 'naval', 'USA', 'JPN',
  'Arnold Struble', '', None, None, None, None,
  'Japanese reinforcement convoys destroyed', 'A series of air and sea battles to stop Japanese reinforcement of Leyte. Several destroyers and many transports were sunk on both sides.')
b('Battle of Mindoro', '1944-12-13', '1944-12-16', 12.35, 121.06, 'P', PH, 'A', 'amphibious', 'USA', 'JPN',
  'William C. Dunckel', '', 12000, 1000, {'k': 475}, {'k': 170},
  'Airfields for the Luzon invasion secured', 'US troops landed on Mindoro\'s southern coast with little opposition. Kamikaze attacks on the convoy caused most US casualties.')
b('Battle of Lingayen Gulf', '1945-01-06', '1945-01-09', 16.2, 120.3, 'P', PH, 'A', 'amphibious', 'USA AUS', 'JPN',
  'Walter Krueger;Jesse B. Oldendorf', 'Yamashita Tomoyuki', 203608, None, {'k': 738, 'w': 1400}, None,
  'Sixth Army lands on Luzon', 'The landing at the same place the Japanese had used in 1941. Kamikazes struck dozens of ships on the approach.', wt='Invasion of Lingayen Gulf', n='Invasion of Lingayen Gulf')
b('Raid at Cabanatuan', '1945-01-30', '1945-01-30', 15.5, 121.0, 'P', PH, 'A', 'operation', 'USA PHL', 'JPN',
  'Henry Mucci;Juan Pajota', '', 500, 1000, {'k': 4}, {'k': [530, 1000]},
  '552 prisoners freed', 'US Rangers and Filipino guerrillas freed Allied prisoners deep behind Japanese lines. It is one of the most successful rescue missions in US history.')
b('Raid on Los Baños', '1945-02-23', '1945-02-23', 14.17, 121.24, 'P', PH, 'A', 'operation', 'USA PHL', 'JPN',
  'Joseph Swing;John Ringler', '', 412, 250, {'k': 4}, {'k': 80},
  '2,147 civilian internees freed', 'Paratroopers, amphibious tractors and guerrillas freed internees at Los Baños camp. Japanese reprisals against nearby villagers followed.')
b('Battle of Corregidor (1945)', '1945-02-16', '1945-02-26', 14.38, 120.57, 'P', PH, 'A', 'amphibious', 'USA', 'JPN',
  'George M. Jones', 'Itagaki Akira', 7000, 6700, {'k': 207, 'w': 684}, {'k': 6550},
  'The Rock recaptured', 'Paratroopers dropped on the tiny island\'s Topside while infantry landed. Japanese defenders blew up ammunition tunnels, killing hundreds of both sides.')
b('Battle of the Visayas', '1945-03-18', '1945-07-30', 10.7, 122.56, 'P', PH, 'A', 'amphibious', 'USA PHL', 'JPN',
  'Robert Eichelberger;Rapp Brush', 'Suzuki Sosaku', None, 30000, {'k': 835}, {'k': 10000},
  'Panay, Cebu, Negros and Bohol liberated', 'Eighth Army landings cleared the central Philippine islands with guerrilla help. Many Japanese withdrew into the mountains.', wt='Battle of the Visayas')
b('Battle of Mindanao', '1945-03-10', '1945-08-15', 7.1, 125.6, 'P', PH, 'A', 'amphibious', 'USA PHL', 'JPN',
  'Robert Eichelberger;Franklin C. Sibert', 'Morozumi Gyosaku', None, 43000, {'k': 820}, {'k': 10540},
  'Mindanao largely liberated', 'US divisions and Filipino guerrillas cleared Mindanao, including Davao. Japanese remnants held out until the surrender.')
b('Battle of the Kiangan Pocket', '1945-06-01', '1945-09-02', 16.78, 121.08, 'P', PH, 'A', 'battle', 'USA PHL', 'JPN',
  'Walter Krueger;Russell Volckmann', 'Yamashita Tomoyuki', None, 65000, None, None,
  'Yamashita holds out until the end of the war', 'The last Japanese stronghold in northern Luzon. Yamashita surrendered on 2 September.', wt='Battle of Kiangan', n='Battle of Kiangan')
b('Battle of Wawa Dam', '1945-05-01', '1945-05-28', 14.73, 121.2, 'P', PH, 'A', 'battle', 'USA PHL', 'JPN',
  'Edwin D. Patrick', 'Yokoyama Shizuo', None, None, None, None,
  'Manila water supply secured', 'Fighting for the dam east of Manila. Its capture secured the city\'s water.')
b('Battle of Bessang Pass', '1945-06-14', '1945-06-14', 16.95, 120.6, 'P', PH, 'A', 'battle', 'PHL USA', 'JPN',
  'Russell Volckmann', 'Yamashita Tomoyuki', None, None, None, None,
  'Filipino guerrillas take the pass', 'The USAFIP-NL Filipino force captured the pass, cutting Yamashita\'s escape route. It is commemorated as a major Filipino victory.')
b('Battle of Kamikaze: USS Bunker Hill attack', '1945-05-11', '1945-05-11', 27.0, 128.5, 'P', VR, 'X', 'air', 'USA', 'JPN',
  'Marc Mitscher', '', 1, 2, {'k': 393, 'w': 264}, {'k': 2},
  'Carrier crippled by two kamikazes', 'Two kamikazes struck Mitscher\'s flagship off Okinawa. It was one of the deadliest attacks on a US ship.', wt='USS Bunker Hill (CV-17)', n='Kamikaze attack on USS Bunker Hill')
b('Battle of Kerama Retto', '1945-03-26', '1945-03-29', 26.2, 127.3, 'P', VR, 'A', 'amphibious', 'USA', 'JPN',
  'Andrew D. Bruce', '', None, 1000, {'k': 31}, {'k': 530},
  'Anchorage seized before Okinawa', 'The 77th Division took the islands west of Okinawa. Hundreds of suicide boats were captured; civilians died in forced mass suicides.', civ=[300, 400], wt='Kerama Retto', n='Capture of the Kerama Islands')
b('Battle of Ie Shima', '1945-04-16', '1945-04-21', 26.72, 127.78, 'P', VR, 'A', 'amphibious', 'USA', 'JPN',
  'Andrew D. Bruce', 'Igawa Masashi', None, 7000, {'k': 218, 'w': 900}, {'k': 4700},
  'Island airfield captured', 'Bitter fighting with civilians drawn into combat. War correspondent Ernie Pyle was killed there.', wt='Battle of Ie Shima')
b('Battle of Sugar Loaf Hill', '1945-05-12', '1945-05-18', 26.22, 127.69, 'P', VR, 'A', 'battle', 'USA', 'JPN',
  'Lemuel C. Shepherd Jr.', 'Ushijima Mitsuru', None, None, {'t': 2662}, None,
  'Key Shuri line strongpoint taken', 'A small hill on Okinawa\'s Shuri line changed hands repeatedly. The 6th Marine Division lost over 2,600 men.', wt='Battle of Okinawa', n='Battle of Sugar Loaf Hill')
b('Battle of Kakazu Ridge', '1945-04-09', '1945-04-24', 26.26, 127.74, 'P', VR, 'A', 'battle', 'USA', 'JPN',
  'John R. Hodge', 'Fujioka Takeo', None, None, {'t': 2800}, {'k': 5750},
  'Ridge abandoned by the Japanese', 'The first US assault on the Shuri defenses stalled at Kakazu Ridge. It showed how costly Okinawa would be.', wt='Battle of Okinawa', n='Battle of Kakazu Ridge')
b('Battle of Attu: Komandorski Islands', '1943-03-26', '1943-03-26', 53.3, 168.5, 'P', AL, 'A', 'naval', 'USA', 'JPN',
  'Charles McMorris', 'Hosogaya Boshiro', 6, 10, {'k': 7}, {'k': 14},
  'Japanese convoy turned back', 'A daylight gun duel in the Bering Sea with no carriers or submarines. Japan stopped reinforcing Attu by surface ship.', wt='Battle of the Komandorski Islands', n='Battle of the Komandorski Islands')
b('Japanese occupation of Kiska', '1942-06-06', '1943-07-28', 51.98, 177.5, 'P', AL, 'X', 'amphibious', 'USA', 'JPN',
  '', 'Hosogaya Boshiro', 10, 500, {'c': 10}, None,
  'Kiska occupied for 13 months', 'Japan seized Kiska and Attu as a diversion during Midway. It was the only US soil occupied in the war other than Pacific territories.', wt='Japanese occupation of Kiska')
b('Attack on Dutch Harbor', '1942-06-03', '1942-06-04', 53.89, -166.54, 'P', AL, 'I', 'air', 'USA', 'JPN',
  'Robert A. Theobald', 'Kakuta Kakuji', None, 2, {'k': 43}, {'k': 10},
  'Base damaged; Zero captured', 'Japanese carrier aircraft bombed the US base in the Aleutians. A downed Zero, the Akutan Zero, was recovered and studied.', aircraftX=35)
b('Operation Cottage', '1943-08-15', '1943-08-24', 51.98, 177.5, 'P', AL, 'A', 'amphibious', 'USA CAN', 'JPN',
  'Thomas C. Kinkaid;Charles Corlett', '', 34426, 0, {'k': 92, 'w': 221}, None,
  'Landing on an island already evacuated', 'Allied troops landed on Kiska only to find the Japanese had left. Friendly fire and mines caused over 300 casualties.', wt='Operation Cottage')
b('Japanese evacuation of Kiska', '1943-07-28', '1943-07-29', 51.98, 177.5, 'P', AL, 'X', 'naval', 'USA', 'JPN',
  '', 'Kimura Masatomi', None, 5183, None, None,
  'Garrison escapes in fog', 'Japanese cruisers and destroyers evacuated 5,183 men under cover of fog in under an hour. US forces did not notice for two weeks.', wt='Battle of the Aleutian Islands', n='Japanese evacuation of Kiska')
b('Bombing of Wake Island: Marcus Island raid', '1942-03-04', '1942-03-04', 24.28, 153.98, 'P', PW, 'A', 'air', 'USA', 'JPN',
  'William Halsey', '', None, None, {'t': 1}, None,
  'Raid closest to Japan before Doolittle', 'Enterprise aircraft struck Marcus Island within 1,000 miles of Tokyo. Damage was slight.', wt='Marcus Island', n='Raid on Marcus Island')
b('Attack on Sydney Harbour', '1942-05-31', '1942-06-01', -33.85, 151.23, 'P', PW, 'A', 'naval', 'AUS USA GBR NLD', 'JPN',
  'Gerard Muirhead-Gould', 'Sasaki Hankyu', None, 5, {'k': 21}, {'k': 6},
  'Midget submarines sink depot ship Kuttabul', 'Three Japanese midget submarines entered Sydney Harbour. One torpedoed HMAS Kuttabul; all three midgets were lost.')
b('Attack on Diego-Suarez', '1942-05-29', '1942-05-30', -12.27, 49.29, 'P', 'Battle of Madagascar', 'X', 'naval', 'GBR', 'JPN',
  '', 'Ishizaki Noboru', None, 2, {'k': 0}, {'k': 2},
  'Battleship Ramillies damaged', 'A Japanese midget submarine torpedoed HMS Ramillies and sank a tanker off Madagascar. Its crew died ashore in a firefight.', wt='Battle of Madagascar', n='Attack on Diego Suarez')
b('Bombardment of Fort Stevens', '1942-06-21', '1942-06-21', 46.2, -123.96, 'P', PW, 'X', 'naval', 'USA', 'JPN',
  '', 'Tagami Meiji', None, 1, None, None,
  'Submarine shells Oregon fort', 'Japanese submarine I-25 shelled Fort Stevens at the mouth of the Columbia river. It was the only attack on a mainland US military base in the war.')
b('Lookout Air Raids', '1942-09-09', '1942-09-29', 42.3, -124.2, 'P', PW, 'X', 'bombing', 'USA', 'JPN',
  '', 'Fujita Nobuo', None, 1, None, None,
  'Incendiaries dropped on Oregon forest', 'A seaplane from submarine I-25 dropped incendiary bombs to start forest fires. They were the only aerial bombing of the continental US by enemy aircraft.')
b('Fu-Go balloon bomb', '1944-11-03', '1945-04-30', 42.4, -121.0, 'P', PW, 'X', 'bombing', 'USA CAN', 'JPN',
  '', 'Kusaba Sueyoshi', None, None, None, None,
  '9,300 balloon bombs launched; six civilians killed', 'Japan launched hydrogen balloons carrying bombs on the jet stream to North America. Six picnickers died in Oregon in May 1945.', civ=6, n='Fu-Go balloon bombs', wt='Fu-Go balloon bomb')
b('Sinking of Shinano', '1944-11-29', '1944-11-29', 33.12, 137.0, 'P', PW, 'A', 'naval', 'USA', 'JPN',
  'Joseph F. Enright', 'Abe Toshio', 1, 4, None, {'k': 1435},
  'Largest carrier then built sunk by a submarine', 'USS Archerfish torpedoed the converted Yamato-class carrier Shinano on her maiden voyage. It is the largest warship ever sunk by a submarine.', wt='Japanese aircraft carrier Shinano', n='Sinking of the Shinano')
b('Sinking of Junyo Maru', '1944-09-18', '1944-09-18', -2.5, 101.0, 'P', PW, 'X', 'naval', 'GBR', 'JPN',
  '', '', None, None, {'k': 5620}, None,
  'Hell ship sunk with prisoners and romusha', 'British submarine HMS Tradewind torpedoed a Japanese ship carrying Allied prisoners and Javanese labourers. It was then one of the deadliest maritime disasters.', wt='Jun\'yō Maru', n='Sinking of Jun\'yō Maru')
b('Sinking of Rakuyo Maru', '1944-09-12', '1944-09-12', 18.7, 114.5, 'P', PW, 'X', 'naval', 'AUS GBR USA', 'JPN',
  'Eli Reich', '', None, None, {'k': 1159}, None,
  'Prisoners killed by friendly submarine', 'USS Sealion torpedoed the Rakuyo Maru, unaware it carried 1,317 Allied prisoners. US submarines later rescued 159 survivors.', wt='Rakuyō Maru', n='Sinking of the Rakuyō Maru')
b('Sinking of Taiho? Sinking of Kongō', '1944-11-21', '1944-11-21', 26.15, 121.4, 'P', PW, 'A', 'naval', 'USA', 'JPN',
  'Eli Reich', 'Shimazaki Toshio', 1, 1, None, {'k': 1250},
  'Only Japanese battleship sunk by a submarine', 'USS Sealion sank the battleship Kongō in the Formosa Strait. Few survived the explosion.', wt='Japanese battleship Kongō', n='Sinking of the Kongō', id='sinking-of-the-kongo')
b('Sinking of Tsushima Maru', '1944-08-22', '1944-08-22', 29.5, 129.5, 'P', PW, 'X', 'naval', 'USA', 'JPN',
  '', '', None, None, None, None,
  'Schoolchildren evacuated from Okinawa die', 'USS Bowfin sank the Tsushima Maru carrying evacuees from Okinawa. Some 1,484 civilians, including 784 schoolchildren, died.', civ=1484, wt='Tsushima Maru', n='Sinking of the Tsushima Maru')
b('Sinking of Ryusei Maru? Sinking of Toyama Maru', '1944-06-29', '1944-06-29', 27.8, 129.0, 'P', PW, 'A', 'naval', 'USA', 'JPN',
  '', '', None, None, None, {'k': 5600},
  'Troopship sunk with 5,600 soldiers', 'USS Sturgeon torpedoed the Toyama Maru carrying the 44th Independent Mixed Brigade to Okinawa. It was one of the deadliest troopship sinkings.', wt='Toyama Maru', n='Sinking of the Toyama Maru', id='sinking-of-the-toyama-maru')
b('Battle of Truk: Operation Hailstone second raid', '1944-04-29', '1944-04-30', 7.42, 151.78, 'P', PW, 'A', 'air', 'USA', 'JPN',
  'Marc Mitscher', '', None, None, {'t': 35}, {'t': 93},
  'Truk neutralised as a base', 'A second fast-carrier raid wrecked Truk\'s remaining aircraft and installations. The base was then bypassed.', wt='Operation Hailstone', n='Second carrier raid on Truk')
b('Raid on Hong Kong (January 1945)', '1945-01-16', '1945-01-16', 22.3, 114.17, 'P', 'South China Sea raid', 'A', 'air', 'USA', 'JPN',
  'William Halsey', '', None, None, None, None,
  'Shipping in Hong Kong struck', 'Part of Halsey\'s sweep into the South China Sea. Carrier aircraft hit ships and docks around Hong Kong.', wt='South China Sea raid', n='South China Sea raid (Operation Gratitude)')
b('Operation Meridian', '1945-01-24', '1945-01-29', -2.98, 104.76, 'B', 'Dutch East Indies campaign', 'A', 'air', 'GBR NZL', 'JPN',
  'Philip Vian', '', None, None, {'t': 41}, {'t': 38},
  'Palembang refineries badly damaged', 'British Pacific Fleet carriers attacked the Sumatran oil refineries. Japanese aviation fuel output fell sharply.')
b('Bombing of Tokyo (10 March 1945): Raid on Kure', '1945-07-24', '1945-07-28', 34.23, 132.55, 'P', AJ, 'A', 'air', 'USA GBR', 'JPN',
  'John S. McCain Sr.', '', None, None, {'t': 126}, None,
  'Remaining Japanese fleet sunk at anchor', 'Carrier aircraft sank or wrecked the battleships, carriers and cruisers left at Kure. The Imperial Japanese Navy ceased to exist as a fighting force.', wt='Attack on Kure and the Inland Sea (July 1945)', n='Attacks on Kure (July 1945)', aircraftA=[800, 1200])
b('Bombing of Osaka', '1945-03-13', '1945-08-14', 34.69, 135.5, 'P', AJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', None, None, None, None,
  'Japan\'s second city burned', 'Repeated B-29 fire raids destroyed much of Osaka. Over 10,000 civilians were killed.', civ=[10000, 15000], wt='Bombing of Osaka')
b('Bombing of Nagoya', '1945-03-12', '1945-05-17', 35.18, 136.9, 'P', AJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', None, None, None, None,
  'Aircraft industry centre devastated', 'Nagoya, centre of Japanese aircraft production, was hit by precision and fire raids. Large parts of the city burned.', civ=[8000, 8500], wt='Bombing of Nagoya in World War II', n='Bombing of Nagoya')
b('Bombing of Kobe', '1945-03-16', '1945-06-05', 34.69, 135.19, 'P', AJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', None, None, None, None,
  'Port city burned', 'Fire raids destroyed much of Kobe and killed about 8,800 people. The raids are portrayed in Grave of the Fireflies.', civ=8841, wt='Bombing of Kobe in World War II', n='Bombing of Kobe')
b('Bombing of Toyama', '1945-08-01', '1945-08-02', 36.7, 137.21, 'P', AJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', 182, None, None, None,
  'City 99.5% destroyed', 'The most destructive single raid on a Japanese city by proportion of area destroyed. About 2,700 civilians died.', civ=2737)
b('Operation Starvation', '1945-03-27', '1945-08-15', 34.0, 131.0, 'P', AJ, 'A', 'air', 'USA', 'JPN',
  'Curtis LeMay', '', None, None, {'t': 15}, None,
  'Japanese shipping strangled', 'B-29s laid more than 12,000 mines in Japanese waters. Mines sank or damaged some 670 ships.', aircraftA=160)
b('Air raids on Japan: Battle of Kyushu? Raids on Japan July 1945 naval bombardment', '1945-07-14', '1945-08-09', 42.3, 140.97, 'P', AJ, 'A', 'naval', 'USA GBR', 'JPN',
  'William Halsey', '', None, None, None, None,
  'Battleships shell Japanese mainland', 'Allied battleships bombarded steel towns such as Kamaishi and Muroran. It showed Japan had no means left to defend its coast.', wt='Naval bombardment of Japan', n='Naval bombardment of Japan', id='naval-bombardment-of-japan')
b('Bombing of Hamamatsu? Bombing of Yokohama', '1945-05-29', '1945-05-29', 35.44, 139.64, 'P', AJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay', '', 517, None, {'t': 7}, {'t': 26},
  'Yokohama city centre burned', 'A daylight fire raid with fighter escort destroyed about a third of Yokohama. Thousands of civilians died.', civ=[7000, 8000], wt='Bombing of Yokohama in World War II', n='Bombing of Yokohama', id='bombing-of-yokohama')
