"""Burma, India, Malaya, Dutch East Indies, Indochina, Thailand and Borneo engagements."""
from b2_asia_util import R
BATTLES = []
def b(*a, **k): R(BATTLES, *a, **k)
BU = 'Burma campaign'
MC = 'Malayan campaign'
DEI = 'Dutch East Indies campaign'
BO = 'Borneo campaign'

b('Japanese invasion of French Indochina', '1940-09-22', '1940-09-26', 21.85, 106.76, 'B', 'Second Sino-Japanese War', 'X', 'battle', 'VFR', 'JPN',
  'Maurice Martin', 'Nakamura Aketo', None, None, {'t': 900}, {'k': 67, 'w': 205},
  'Japan occupies northern Indochina', 'Japanese troops attacked French positions at Lang Son after a basing agreement. The occupation closed the Haiphong route to China and prompted a US scrap-metal embargo.')
b('Franco-Thai War', '1940-10-01', '1941-05-09', 13.5, 103.0, 'B', 'Franco-Thai War', 'I', 'battle', 'VFR', 'THA',
  'Jean Decoux', 'Plaek Phibunsongkhram', 50000, 60000, {'t': 321}, {'t': 400},
  'Japan-mediated settlement gives Thailand border provinces', 'Thailand attacked Vichy French Indochina to recover lost territories. Japan imposed a settlement that strengthened its influence in both countries.')
b('Battle of Ko Chang', '1941-01-17', '1941-01-17', 11.95, 102.3, 'B', 'Franco-Thai War', 'A', 'naval', 'VFR', 'THA',
  'Régis Bérenger', 'Luang Phrom Viraphan', None, None, None, {'k': 36},
  'Thai coastal defence ships sunk', 'A French cruiser squadron destroyed much of the Thai navy in the Gulf of Thailand. It was France\'s only clear success in the war.')
b('Japanese invasion of Thailand', '1941-12-08', '1941-12-08', 7.2, 100.6, 'B', MC, 'X', 'amphibious', 'THA', 'JPN',
  'Plaek Phibunsongkhram', 'Yamashita Tomoyuki', None, None, {'k': 141}, {'k': 141},
  'Thailand agrees to a ceasefire within hours', 'Japanese troops landed at Songkhla, Pattani and elsewhere and crossed from Indochina. Thailand allowed passage and later allied with Japan.')
b('Battle of Kota Bharu', '1941-12-08', '1941-12-09', 6.13, 102.24, 'B', MC, 'X', 'amphibious', 'GBR IND AUS', 'JPN',
  'Berthold Key', 'Takumi Hiroshi', 6000, 5300, {'t': 465}, {'k': 320, 'w': 538},
  'Japanese beachhead and airfield secured', 'The first landing of the Pacific War, about an hour before the attack on Pearl Harbor. RAAF Hudsons sank a transport but the airfield was abandoned.')
b('Battle of Jitra', '1941-12-11', '1941-12-13', 6.27, 100.42, 'B', MC, 'X', 'battle', 'GBR IND', 'JPN',
  'David Murray-Lyon', 'Matsui Takuro', 6000, 1500, {'t': 3000}, {'k': 27, 'w': 83},
  'British line in north Malaya collapses', 'A small Japanese force with tanks broke the 11th Indian Division\'s position in heavy rain. The defeat set the pattern of the campaign.')
b('Battle of Kampar', '1941-12-30', '1942-01-02', 4.3, 101.15, 'B', MC, 'A', 'battle', 'GBR IND', 'JPN',
  'Archibald Paris', 'Matsui Takuro', 1300, 9000, {'t': 150}, {'t': 500},
  'British withdraw after a stout defense', 'British and Indian troops held strong hill positions for four days. They withdrew when Japanese landings threatened their flank.')
b('Battle of Slim River', '1942-01-05', '1942-01-07', 3.83, 101.4, 'B', MC, 'X', 'battle', 'GBR IND', 'JPN',
  'Archibald Paris', 'Shimada Toyosaku', 4000, 2000, {'k': 500, 'c': 3200}, {'k': 77, 'w': 60},
  '11th Indian Division shattered by a night tank attack', 'A Japanese tank column drove through two brigades along the trunk road. The disaster opened the way to Kuala Lumpur.')
b('Battle of Muar', '1942-01-14', '1942-01-22', 2.05, 102.57, 'B', MC, 'X', 'battle', 'AUS GBR IND', 'JPN',
  'Gordon Bennett;Charles Anderson', 'Nishimura Takuma', 4000, 8000, {'t': 3100}, {'k': 700, 'w': 800},
  'Allied force destroyed; Parit Sulong massacre', 'Australian and Indian troops fought a costly delaying action in Johor. Wounded prisoners left behind were massacred at Parit Sulong.')
b('Battle of Gemas', '1942-01-14', '1942-01-15', 2.58, 102.61, 'B', MC, 'A', 'battle', 'AUS', 'JPN',
  'Frederick Galleghan', 'Mukaida Munehiko', 800, None, {'t': 88}, {'t': [600, 1000]},
  'Australian ambush at Gemencheh bridge', 'The 2/30th Battalion ambushed Japanese cyclists at a demolished bridge. The success only briefly slowed the advance.')
b('Battle of Endau', '1942-01-26', '1942-01-27', 2.65, 103.62, 'B', MC, 'X', 'naval', 'GBR AUS', 'JPN',
  'William Moran', 'Shintaro Hashimoto', 2, None, {'k': 100}, None,
  'Allied destroyer sunk; landing not stopped', 'RAF Vildebeests and two destroyers attacked a Japanese convoy off Endau. HMS Thanet was sunk and the obsolete bombers were cut to pieces.')
b('Battle of Pasir Panjang', '1942-02-13', '1942-02-15', 1.28, 103.78, 'B', MC, 'X', 'battle', 'GBR', 'JPN',
  'Adnan bin Saidi', 'Renya Mutaguchi', 1400, 13000, {'k': 159}, None,
  'Malay Regiment overwhelmed', 'The 1st Malay Brigade fought to the end on Bukit Chandu. Lt Adnan bin Saidi became a Malaysian and Singaporean national hero.')
b('Battle of Kranji', '1942-02-09', '1942-02-10', 1.42, 103.74, 'B', MC, 'X', 'battle', 'AUS', 'JPN',
  'Duncan Maxwell', 'Nishimura Takuma', None, None, None, None,
  'Japanese secure second landing on Singapore', 'The Imperial Guards crossed near the Johor causeway. Japanese troops suffered heavily from burning oil, but Australian withdrawals let them through.')
b('Battle of Bukit Timah', '1942-02-11', '1942-02-12', 1.34, 103.78, 'B', MC, 'X', 'battle', 'GBR AUS', 'JPN',
  'Arthur Percival', 'Yamashita Tomoyuki', None, None, None, None,
  'Japanese seize Singapore\'s high ground and reservoirs', 'Capture of the hill and the main supply depots in the centre of the island. It made the British position untenable.')
b('Battle of Tarakan (1942)', '1942-01-11', '1942-01-12', 3.3, 117.6, 'B', DEI, 'X', 'amphibious', 'NLD', 'JPN',
  'Simon de Waal', 'Sakaguchi Shizuo', 1365, 6600, {'k': 300, 'w': 40, 'c': 871}, {'k': 255},
  'Oil island taken', 'Japan\'s first objective in the Indies was Tarakan\'s oilfields. Dutch prisoners were later executed in reprisal for sabotage.')
b('Battle of Balikpapan (1942)', '1942-01-23', '1942-01-25', -1.27, 116.83, 'B', DEI, 'X', 'naval', 'USA NLD', 'JPN',
  'Paul H. Talbot', 'Nishimura Shoji', 4, 16, None, {'t': 4},
  'US destroyers sink transports; oil port falls', 'Four US destroyers made a night torpedo attack on the invasion convoy, sinking several transports. It was the US Navy\'s first surface action since 1898.')
b('Battle of Manado', '1942-01-11', '1942-01-12', 1.48, 124.84, 'B', DEI, 'X', 'amphibious', 'NLD', 'JPN',
  'B.F.A. Schillmöller', 'Mori Kunizo', 1500, 3707, {'k': 140, 'c': 48}, {'k': 44, 'w': 244},
  'First Japanese paratroop drop', 'Japanese naval paratroopers dropped on Langoan airfield in Celebes alongside seaborne landings. It was Japan\'s first airborne operation of the war.')
b('Battle of Ambon', '1942-01-30', '1942-02-03', -3.7, 128.18, 'B', DEI, 'X', 'amphibious', 'AUS NLD', 'JPN',
  'William Scott;J.R.L. Kapitz', 'Ito Takeo', 3700, 5300, {'k': 340, 'c': 2182}, {'k': 95, 'w': 185},
  'Island taken; Laha massacre', 'The Gull Force of Australians and Dutch troops surrendered after four days. Over 300 prisoners were massacred at Laha, and three-quarters of the rest died in captivity.')
b('Battle of Makassar Strait', '1942-02-04', '1942-02-04', -7.0, 117.0, 'B', DEI, 'X', 'naval', 'USA NLD', 'JPN',
  'Karel Doorman', 'Nishizo Tsukahara', 11, 37, {'k': 70}, None,
  'Allied cruiser force driven off by air attack', 'Japanese bombers damaged USS Houston and Marblehead. The striking force abandoned its attack on Japanese convoys.', aircraftX=37)
b('Battle of Palembang', '1942-02-13', '1942-02-15', -2.98, 104.76, 'B', DEI, 'X', 'air', 'GBR NLD AUS', 'JPN',
  'Henry Maltby', 'Ozawa Jisaburo', None, None, None, None,
  'Paratroopers seize oil refineries', 'Japanese army paratroopers dropped on the airfield and refineries at Palembang in Sumatra. The oil was vital to Japan\'s war economy.')
b('Battle of Badung Strait', '1942-02-19', '1942-02-20', -8.75, 115.4, 'B', DEI, 'X', 'naval', 'NLD USA', 'JPN',
  'Karel Doorman', 'Kubo Kyuji', 10, 4, None, {'k': 25, 'w': 83},
  'Dutch destroyer sunk; Bali landing stands', 'A night attack by an Allied striking force on Japanese ships off Bali failed. Japanese destroyers sank HNLMS Piet Hein.')
b('Battle of Timor', '1942-02-19', '1943-02-10', -9.0, 125.5, 'B', DEI, 'X', 'battle', 'AUS NLD', 'JPN',
  'William Leggatt;Bernard Callinan', 'Doi Sadashichi', 2050, 12000, {'k': 531}, {'k': 4000},
  'Australian commandos wage a year-long guerrilla war', 'After the main force surrendered, Sparrow Force commandos fought on in Portuguese Timor with local help. Tens of thousands of Timorese civilians died.', civ=[40000, 70000])
b('Battle of Sunda Strait', '1942-02-28', '1942-03-01', -5.9, 106.0, 'B', DEI, 'X', 'naval', 'USA AUS', 'JPN',
  'Albert Rooks;Hector Waller', 'Kurita Takeo', 2, 15, {'k': 1071}, {'k': 10},
  'USS Houston and HMAS Perth sunk', 'The two cruisers escaping the Java Sea battle ran into the Japanese invasion fleet. They sank or damaged several transports before going down.')
b('Second Battle of the Java Sea', '1942-03-01', '1942-03-01', -5.0, 111.0, 'B', DEI, 'X', 'naval', 'GBR USA', 'JPN',
  'Oliver Gordon', 'Takagi Takeo', 3, 9, {'c': 800}, None,
  'HMS Exeter and two destroyers sunk', 'The last Allied warships fleeing Surabaya were caught by Japanese cruisers. It ended Allied naval resistance in the Indies.')
b('Battle of Java (1942)', '1942-02-28', '1942-03-12', -7.0, 110.0, 'B', DEI, 'X', 'battle', 'NLD GBR AUS USA', 'JPN',
  'Hein ter Poorten', 'Imamura Hitoshi', 34250, 40000, None, None,
  'Dutch East Indies surrender', 'Japanese armies landed at three points and overran Java in ten days. The surrender at Kalijati ended Dutch rule until 1945.')
b('Christmas Island Mutiny and invasion', '1942-03-31', '1942-04-01', -10.48, 105.63, 'B', DEI, 'X', 'amphibious', 'GBR', 'JPN',
  '', 'Shoji Nishimura', 32, 850, None, None,
  'Island taken after mutiny', 'Indian troops killed their British officers before the Japanese landed. USS Seawolf torpedoed the cruiser Naka during the operation.', wt='Battle of Christmas Island', n='Invasion of Christmas Island')
b('Battle of Tavoy', '1942-01-15', '1942-01-19', 14.08, 98.2, 'B', BU, 'X', 'battle', 'GBR IND', 'JPN',
  '', 'Iida Shojiro', None, None, None, None,
  'Tavoy airfield falls', 'The first Japanese thrust into Burma, cutting off the airfield at Mergui. It marked the start of the Burma campaign.')
b('Battle of Bilin River', '1942-02-14', '1942-02-18', 17.22, 97.22, 'B', BU, 'X', 'battle', 'GBR IND', 'JPN',
  'John Smyth', 'Sakurai Shozo', None, None, None, None,
  '17th Indian Division withdraws to the Sittang', 'Four days of jungle fighting along the Bilin river. The retreat led to the disaster at Sittang Bridge.')
b('Battle of Pegu', '1942-03-03', '1942-03-07', 17.33, 96.48, 'B', BU, 'X', 'battle', 'GBR IND', 'JPN',
  'John Henry Anstice', 'Takeuchi Hiroshi', None, None, None, None,
  '7th Armoured Brigade breaks out; Rangoon abandoned', 'British tanks fought through roadblocks while Rangoon was evacuated. General Alexander narrowly escaped encirclement at Taukkyan.')
b('Battle of Toungoo', '1942-03-19', '1942-03-30', 18.94, 96.43, 'B', BU, 'X', 'battle', 'CHN', 'JPN',
  'Dai Anlan', 'Takeuchi Hiroshi', 9000, 20000, {'t': 2500}, {'t': 2000},
  'Chinese 200th Division escapes encirclement', 'The Chinese Expeditionary Force\'s first battle in Burma. Dai Anlan\'s division held Toungoo for 12 days before breaking out.')
b('Battle of Oktwin', '1942-03-20', '1942-03-23', 19.06, 96.42, 'B', BU, 'X', 'battle', 'CHN', 'JPN',
  'Dai Anlan', 'Takeuchi Hiroshi', None, None, None, None,
  'Chinese covering force falls back on Toungoo', 'A Chinese delaying action north of the Kan river screened Toungoo. It bought time but not the position.')
b('Battle of Prome', '1942-03-28', '1942-04-01', 18.82, 95.22, 'B', BU, 'X', 'battle', 'GBR IND', 'JPN',
  'William Slim', 'Sakurai Shozo', None, None, None, None,
  'British withdraw up the Irrawaddy', 'Burma Corps attempted a counter-attack at Shwedaung and lost heavily to the Japanese and the Burma Independence Army. The retreat towards India continued.')
b('Battle of Lashio', '1942-04-29', '1942-04-29', 22.93, 97.75, 'B', BU, 'X', 'battle', 'CHN', 'JPN',
  '', 'Watanabe Masao', None, None, None, None,
  'Burma Road cut', 'Japanese armour reached Lashio, the southern terminus of the Burma Road. China\'s last land supply route was closed until 1945.', wt='Battle of Yunnan-Burma Road', n='Fall of Lashio')
b('Battle of Donbaik', '1943-01-07', '1943-03-18', 20.33, 92.78, 'B', 'Arakan campaign 1942–1943', 'X', 'battle', 'GBR IND', 'JPN',
  'Wilfrid Lloyd', 'Koga Takishi', None, None, None, None,
  'British attacks on Japanese bunkers fail', 'Repeated British and Indian assaults on log bunkers in the Mayu peninsula failed bloodily. The failure led to changes in jungle training.', wt='Arakan campaign 1942–1943', n='Battles at Donbaik')
b('Operation Thursday', '1944-03-05', '1944-08-27', 24.5, 96.4, 'B', BU, 'I', 'operation', 'GBR USA', 'JPN',
  'Orde Wingate;Walter Lentaigne', 'Mutaguchi Renya', 20000, None, {'k': 1034, 'w': 2752}, None,
  'Chindits operate behind Japanese lines', 'The second Chindit expedition flew a brigade-sized force by glider and transport into Burma. Wingate died in an air crash in March.', wt='Chindits', n='Operation Thursday (second Chindit expedition)')
b('Battle of Sangshak', '1944-03-19', '1944-03-26', 24.6, 94.38, 'B', BU, 'X', 'battle', 'IND GBR', 'JPN',
  'Maxwell Hope-Thompson', 'Miyazaki Shigesaburo', 2000, 4000, {'t': 650}, {'t': 580},
  'Delay won for Kohima', 'The 50th Indian Parachute Brigade held up the Japanese 31st Division for six days. The delay helped Kohima\'s defense.')
b('Battle of the Tennis Court', '1944-04-04', '1944-04-18', 25.67, 94.11, 'B', 'Battle of Kohima', 'A', 'battle', 'GBR IND', 'JPN',
  'Hugh Richards', 'Sato Kotoku', 1500, 15000, None, None,
  'Garrison holds until relieved', 'The siege of Kohima\'s Garrison Hill reached its climax across the Deputy Commissioner\'s tennis court. Grenades were thrown across the court\'s width.', wt='Battle of Kohima', n='Siege of Kohima Garrison Hill')
b('Battle of Mogaung', '1944-06-06', '1944-06-26', 25.3, 96.93, 'B', BU, 'A', 'battle', 'GBR CHN', 'JPN',
  'Mike Calvert', '', None, None, {'t': 800}, None,
  'Chindits and Chinese capture Mogaung', 'Calvert\'s 77th Brigade took Mogaung after costly fighting, with help from the Chinese 38th Division. It was the Chindits\' biggest success.', wt='Siege of Myitkyina', n='Battle of Mogaung')
b('Battle of Walawbum', '1944-03-03', '1944-03-07', 26.45, 96.6, 'B', BU, 'A', 'battle', 'USA CHN', 'JPN',
  'Frank Merrill;Joseph Stilwell', 'Tanaka Shinichi', None, None, {'k': 8, 'w': 37}, {'k': 800},
  'Merrill\'s Marauders block the Japanese line', 'Merrill\'s Marauders established a roadblock behind the Japanese 18th Division. The division withdrew south through the Hukawng valley.', wt="Merrill's Marauders", n='Battle of Walawbum')
b('Battle of Nhpum Ga', '1944-03-28', '1944-04-09', 26.12, 96.75, 'B', BU, 'A', 'siege', 'USA', 'JPN',
  'George McGee', '', 800, None, {'k': 57, 'w': 302}, {'k': 400},
  'Marauder battalion relieved', 'The 2nd Battalion of Merrill\'s Marauders was besieged on a hilltop for ten days. It was relieved after the fiercest Marauder fighting.', wt="Merrill's Marauders", n='Siege of Nhpum Ga')
b('Battle of Ramree Island', '1945-01-14', '1945-02-22', 19.1, 93.85, 'B', BU, 'A', 'amphibious', 'GBR IND', 'JPN',
  'Philip Christison', 'Nagazawa Kan', None, 980, None, {'k': 500, 'c': 20},
  'Island captured for airfields', 'The British took Ramree for airfields supplying the Fourteenth Army. Japanese troops retreated through mangrove swamps, where some may have been taken by crocodiles.')
b('Battle of Hill 170', '1945-01-22', '1945-02-01', 20.08, 93.33, 'B', BU, 'A', 'battle', 'GBR IND', 'JPN',
  'Philip Christison', 'Miyazaki Shigesaburo', None, None, {'k': 45, 'w': 90}, {'k': 340},
  'Commandos hold Kangaw ridge', 'British commandos landed at Kangaw and held Hill 170 against Japanese counter-attacks. It cut the escape route of Japanese troops in Arakan.', wt='Battle of Hill 170')
b('Battle of the Irrawaddy crossings', '1945-01-14', '1945-02-28', 21.6, 95.5, 'B', BU, 'A', 'operation', 'GBR IND', 'JPN',
  'William Slim;Frank Messervy;Montagu Stopford', 'Kimura Hyotaro', None, None, None, None,
  'Fourteenth Army crosses the river', 'XXXIII and IV Corps forced crossings of the Irrawaddy, the widest river-crossing operation of the war. They drew the Japanese away from the decisive blow at Meiktila.', wt='Battle of Meiktila and Mandalay', n='Irrawaddy crossings')
b('Battle of Pyawbwe', '1945-04-10', '1945-04-11', 20.6, 96.05, 'B', BU, 'A', 'battle', 'IND GBR', 'JPN',
  'Frank Messervy', 'Honda Masaki', None, None, None, {'k': 1100},
  'Last Japanese defense of central Burma broken', 'The 17th Indian Division destroyed the Japanese Thirty-Third Army\'s blocking position. The drive on Rangoon began.', wt='Battle of Pyawbwe')
b('Battle of the Sittang Bend', '1945-07-02', '1945-08-07', 17.4, 96.9, 'B', BU, 'A', 'battle', 'GBR IND', 'JPN',
  'Montagu Stopford', 'Sakurai Shozo', None, None, {'t': 435}, {'k': 10000},
  'Japanese breakout costs half their force', 'Japanese troops trapped in the Pegu Yomas tried to break out east across the Sittang. Some 10,000 were killed, the last major land battle of the Burma campaign.', wt='Battle of the Sittang Bend')
b('Battle of Mandalay Hill', '1945-03-08', '1945-03-20', 21.99, 96.1, 'B', BU, 'A', 'battle', 'IND GBR', 'JPN',
  'Pete Rees', 'Kimura Hyotaro', None, None, None, None,
  'Mandalay and Fort Dufferin taken', 'The 19th Indian Division stormed Mandalay Hill and besieged Fort Dufferin. Mandalay\'s fall returned Burma\'s royal capital to British hands.', wt='Battle of Meiktila and Mandalay', n='Capture of Mandalay')
b('Burma National Army', '1945-03-27', '1945-05-01', 19.0, 96.0, 'B', BU, 'A', 'uprising', 'GBR', 'JPN',
  'Aung San', '', 11000, None, None, None,
  'Burma National Army changes sides', 'Aung San\'s Burma National Army rose against the Japanese with British support. 27 March is still marked as Armed Forces Day in Myanmar.', wt='Burma National Army', n='Burma National Army uprising')
b('Japanese coup d\'état in French Indochina', '1945-03-09', '1945-05-15', 21.03, 105.85, 'B', 'Japanese coup d\'état in French Indochina', 'X', 'operation', 'FRA', 'JPN',
  'Eugène Mordant;Gabriel Sabattier', 'Tsuchihashi Yuitsu', 65000, 55000, {'k': 2129, 'c': 12000}, {'t': 1000},
  'Japan overthrows French rule', 'Operation Meigo disarmed the French garrison across Indochina in a night. Some columns fought their way into China; the coup opened the way for Viet Minh power.')
b('Battle of Lang Son (1945)', '1945-03-09', '1945-03-12', 21.85, 106.76, 'B', "Japanese coup d'état in French Indochina", 'X', 'battle', 'FRA', 'JPN',
  'Émile Lemonnier', 'Nagano Yuichiro', 4000, 6000, {'k': 544}, {'k': 250},
  'Garrison massacred after surrender', 'The French garrison of Lang Son resisted the coup. Lemonnier was beheaded after refusing to order surrender, and hundreds of prisoners were killed.', wt='Battle of Lạng Sơn')
b('Battle of Tarakan (1945)', '1945-05-01', '1945-06-21', 3.3, 117.6, 'B', BO, 'A', 'amphibious', 'AUS NLD USA', 'JPN',
  'David Whitehead', 'Tokuichi Tokoi', 15532, 2200, {'k': 225, 'w': 669}, {'k': 1540, 'c': 252},
  'Island taken; airfield too damaged to use', 'Opening of the Australian Borneo operations. The capture proved costly for an airfield that could not be repaired in time.')
b('Battle of North Borneo', '1945-06-10', '1945-08-15', 5.3, 115.2, 'B', BO, 'A', 'amphibious', 'AUS', 'JPN',
  'George Wootten', 'Baba Masao', 29000, 8800, {'k': 114, 'w': 221}, {'k': 1234, 'c': 130},
  'Brunei Bay and Labuan secured', 'The Australian 9th Division landed at Labuan and Brunei Bay to secure oil and a fleet base. Local guerrillas helped clear the interior.', n='Battle of North Borneo (Labuan)')
b('Battle of Balikpapan (1945)', '1945-07-01', '1945-07-21', -1.27, 116.83, 'B', BO, 'A', 'amphibious', 'AUS NLD USA', 'JPN',
  'Edward Milford', 'Kanda Masatane', 33000, 8400, {'k': 229, 'w': 634}, {'k': 2032, 'c': 63},
  'Last large Allied amphibious landing of the war', 'The Australian 7th Division landed after a heavy naval bombardment. The oil port was secured weeks before the war ended.')
b('Sandakan Death Marches', '1945-01-01', '1945-08-15', 5.84, 118.12, 'B', BO, 'X', 'operation', 'AUS GBR', 'JPN',
  '', 'Hoshijima Susumi', 2434, None, {'k': 2428}, None,
  'Only six of 2,434 prisoners survive', 'Australian and British prisoners were marched from Sandakan to Ranau through the jungle. It was the worst atrocity against Australians in the war.', wt='Sandakan Death Marches', n='Sandakan death marches')
b('Operation Jaywick', '1943-09-26', '1943-09-27', 1.26, 103.85, 'B', MC, 'A', 'operation', 'AUS GBR', 'JPN',
  'Ivan Lyon', '', 14, None, None, None,
  'Seven Japanese ships sunk or damaged in Singapore harbour', 'Commandos sailed a captured fishing boat, the Krait, from Australia and paddled canoes into Singapore harbour. They attached limpet mines and returned without loss.', ships=7)
b('Operation Rimau', '1944-09-10', '1944-10-15', 1.0, 104.0, 'B', MC, 'X', 'operation', 'AUS GBR', 'JPN',
  'Ivan Lyon', '', 23, None, {'k': 23}, None,
  'Raid fails; all participants killed', 'A follow-up raid on Singapore was discovered before attacking. Every commando died in action or was executed after capture.')
b('Operation Zipper', '1945-09-09', '1945-09-12', 2.6, 101.7, 'B', MC, 'A', 'amphibious', 'GBR IND', 'JPN',
  'Louis Mountbatten;Ouvry Lindfield Roberts', '', 100000, None, None, None,
  'Unopposed reoccupation of Malaya', 'Planned as an invasion, the landings on the west coast of Malaya went ahead after Japan\'s surrender. Poor beaches would have made an opposed landing very difficult.')
b('Operation Tiderace', '1945-09-04', '1945-09-12', 1.29, 103.85, 'B', MC, 'A', 'operation', 'GBR IND', 'JPN',
  'Louis Mountbatten', 'Itagaki Seishiro', None, 77000, None, None,
  'Singapore reoccupied', 'British forces reoccupied Singapore unopposed. The formal Japanese surrender in South-East Asia was signed there on 12 September 1945.')
b('Attack on Ceylon: Easter Sunday Raid', '1942-04-05', '1942-04-05', 6.93, 79.85, 'B', 'Indian Ocean raid', 'X', 'air', 'GBR', 'JPN',
  'Geoffrey Layton', 'Nagumo Chuichi', None, 127, {'k': 424}, {'t': 7},
  'Colombo bombed; two cruisers sunk at sea', 'Nagumo\'s carriers struck Colombo harbour and sank HMS Dorsetshire and Cornwall at sea. Sri Lankans remember it as the Easter Sunday Raid.', wt='Easter Sunday Raid', n='Easter Sunday Raid on Colombo')
b('Battle of the Andaman Islands: Port Blair', '1942-03-23', '1942-03-23', 11.67, 92.73, 'B', BU, 'X', 'amphibious', 'GBR', 'JPN',
  '', '', 300, None, None, None,
  'Andaman Islands occupied', 'Japanese forces occupied the Andaman Islands without resistance. Subhas Chandra Bose later visited, but real power stayed with the Japanese navy.', wt='Japanese occupation of the Andaman and Nicobar Islands', n='Japanese occupation of the Andaman Islands')
b('Bombing of Calcutta', '1942-12-20', '1944-12-24', 22.57, 88.36, 'B', BU, 'X', 'bombing', 'GBR IND', 'JPN',
  '', '', None, None, None, None,
  'Port and docks raided', 'Japanese aircraft repeatedly bombed Calcutta, the main supply base for the Burma front. The raids caused panic and an exodus of workers.', civ=[600, 1000], wt='Bombing of Calcutta', n='Bombing of Calcutta')
b('The Hump', '1942-04-01', '1945-11-30', 26.0, 96.0, 'B', BU, 'A', 'air', 'USA GBR CHN', 'JPN',
  'William H. Tunner', '', None, None, {'k': 1659}, None,
  '650,000 tons flown to China', 'The airlift over the Himalayas from India to Kunming kept China supplied after the Burma Road closed. Over 590 aircraft were lost to weather, terrain and Japanese fighters.', aircraftA=594, n='The Hump airlift')
b('Operation Longcloth: Battle of Kangla Tongbi? Battle of Nunshigum', '1944-04-06', '1944-04-13', 24.95, 94.0, 'B', 'Battle of Imphal', 'A', 'battle', 'IND GBR', 'JPN',
  'Douglas Gracey', 'Yamamoto Tsunoru', None, None, None, None,
  'Ridge overlooking Imphal retaken', 'Indian infantry and British Lee tanks of the Carabiniers recaptured Nunshigum hill. It removed a direct threat to the Imphal plain\'s airfields.', wt='Battle of Imphal', n='Battle of Nunshigum')
b('Battle of the Shenam Saddle', '1944-04-01', '1944-07-31', 24.42, 94.1, 'B', 'Battle of Imphal', 'A', 'battle', 'IND GBR', 'JPN',
  'Douglas Gracey', 'Yamamoto Tsunoru', None, None, None, None,
  'Japanese drive on Palel held', 'A months-long struggle for hills along the Tamu–Palel road. Japanese armour and infantry failed to break through.', wt='Battle of Imphal', n='Battle of Shenam Saddle')
b('Battle of Bishenpur', '1944-04-15', '1944-06-30', 24.62, 93.77, 'B', 'Battle of Imphal', 'A', 'battle', 'IND GBR', 'JPN',
  'David Tennant Cowan', 'Yanagida Motozo;Tanaka Nobuo', None, None, None, None,
  'Japanese 33rd Division held south of Imphal', 'Some of the hardest fighting of the Imphal campaign took place around Bishenpur and the Silchar track. The Japanese division was bled white.', wt='Battle of Imphal', n='Battle of Bishenpur')
b('Battle of Ukhrul', '1944-06-23', '1944-07-08', 25.12, 94.36, 'B', 'Battle of Imphal', 'A', 'battle', 'IND GBR', 'JPN',
  'Geoffry Scoones', 'Sato Kotoku', None, None, None, None,
  'Retreating Japanese 31st Division routed', 'British and Indian forces cut off Japanese units withdrawing from Kohima. It completed the destruction of the U-Go offensive.', wt='Battle of Imphal', n='Battle of Ukhrul')
