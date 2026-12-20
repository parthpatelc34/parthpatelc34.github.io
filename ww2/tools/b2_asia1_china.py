"""Second Sino-Japanese War incl. Communist/guerrilla actions, and Soviet-Japanese border battles."""
from b2_asia_util import R
BATTLES = []
def b(*a, **k): R(BATTLES, *a, **k)
SJ = 'Second Sino-Japanese War'
SB = 'Soviet–Japanese border conflicts'
CI = 'Operation Ichi-Go'

b('Battle of Nankou', '1937-08-08', '1937-08-26', 40.25, 116.13, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Tang Enbo', 'Itagaki Seishiro', 60000, 70000, {'t': 33000}, {'t': 15000},
  'Japanese capture Nankou pass', 'Chinese troops held the Nankou pass north-west of Beiping for nearly three weeks. Its loss opened Chahar and Suiyuan to the Japanese and the Kwantung Army.')
b('Battle of Xinkou', '1937-10-13', '1937-11-02', 38.6, 112.75, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Wei Lihuang;Yan Xishan;Zhu De', 'Itagaki Seishiro', 280000, 140000, {'t': 100000}, {'t': [20000, 30000]},
  'Japanese breakthrough after heavy fighting', 'The bloodiest battle of the Taiyuan campaign, with Nationalist and Communist forces cooperating. Its collapse led to the fall of Taiyuan and Japanese control of northern Shanxi.')
b('Battle of Niangziguan', '1937-10-11', '1937-10-26', 37.97, 113.87, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Huang Shaohong;Sun Lianzhong', 'Kawagishi Bunzaburo', None, None, None, None,
  'Japanese force the pass', 'Fighting for the Niangzi Pass on the Hebei–Shanxi border. Its loss outflanked the Xinkou line and doomed Taiyuan.')
b('Battle of Yangmingbao', '1937-10-19', '1937-10-19', 39.15, 112.9, 'C', SJ, 'A', 'air', 'CHN', 'JPN',
  'Chen Xilian', '', 700, 200, {'k': 10}, {'k': 100},
  'Communist raid destroys parked aircraft', 'A battalion of the Eighth Route Army\'s 129th Division raided a Japanese airfield at night, destroying some two dozen aircraft. It became one of the Communists\' best-known early successes.', aircraftX=24)
b('Battle of Taiyuan', '1937-09-01', '1937-11-09', 37.87, 112.55, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Yan Xishan;Wei Lihuang', 'Itagaki Seishiro', 580000, 140000, {'t': 100000}, {'t': 30000},
  'Taiyuan falls', 'Capture of the Shanxi provincial capital, ending large-scale conventional resistance in north China. Communist guerrilla bases later grew in the Shanxi mountains behind Japanese lines.', wt='Battle of Taiyuan (1937)', n='Fall of Taiyuan')
b('Battle of Sihang Warehouse', '1937-10-26', '1937-11-01', 31.24, 121.47, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Xie Jinyuan;Yang Ruifu', '', 414, None, {'k': 10, 'w': 37}, {'t': 200},
  'Defenders withdraw into the International Settlement', 'The \"Eight Hundred Heroes\" held a warehouse in Shanghai in view of the foreign concessions. The stand covered the Chinese retreat and was a major propaganda victory.')
b('Battle of Luodian', '1937-08-23', '1937-09-30', 31.42, 121.33, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Chen Cheng;Luo Zhuoying', 'Matsui Iwane', 300000, 100000, {'t': 50000}, {'t': 10000},
  'Japanese take Luodian at great cost', 'A key junction north-west of Shanghai, nicknamed the \"meat grinder\". It was one of the costliest episodes of the Battle of Shanghai.')
b('Battle of Taierzhuang campaign: Linyi', '1938-02-21', '1938-03-29', 35.1, 118.35, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Pang Bingxun;Zhang Zizhong', 'Itagaki Seishiro', None, None, None, None,
  'Japanese 5th Division held off', 'Chinese defense of Linyi prevented the Japanese 5th Division from linking with the 10th Division. This set up the Chinese victory at Taierzhuang.', wt='Battle of Linyi', n='Battle of Linyi')
b('Battle of Lanfeng', '1938-05-21', '1938-06-01', 34.85, 114.85, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Xue Yue;Gui Yongqing', 'Doihara Kenji', 150000, 20000, None, None,
  'Chinese fail to destroy 14th Division', 'A Chinese attempt to trap Doihara\'s 14th Division in eastern Henan failed. The defeat led to the breaching of the Yellow River dikes.')
b('1938 Yellow River flood', '1938-06-09', '1938-06-30', 34.9, 113.65, 'C', SJ, 'A', 'operation', 'CHN', 'JPN',
  'Chiang Kai-shek;Shang Zhen', '', None, None, None, None,
  'Japanese advance on Zhengzhou halted', 'Nationalist troops broke the Yellow River dikes at Huayuankou to stop the Japanese advance. The flood delayed the Wuhan campaign but killed hundreds of thousands of Chinese civilians.', civ=[400000, 500000])
b('Battle of Wanjialing', '1938-10-01', '1938-10-10', 29.3, 115.55, 'C', 'Battle of Wuhan', 'A', 'battle', 'CHN', 'JPN',
  'Xue Yue', 'Matsuura Junrokuro', 100000, 20000, None, {'t': [10000, 15000]},
  'Japanese 106th Division largely destroyed', 'During the defense of Wuhan, Xue Yue encircled the Japanese 106th Division in the hills south of the Yangtze. It was one of China\'s clearest tactical victories of 1938.')
b('Battle of Lake Khasan', '1938-07-29', '1938-08-11', 42.45, 130.6, 'C', SB, 'A', 'battle', 'SUN', 'JPN',
  'Vasily Blyukher;Grigori Shtern', 'Suetaka Kamezo', 22950, 7000, {'k': 792, 'w': 2752, 't': 3544}, {'k': 526, 'w': 913, 't': 1439},
  'Soviet hold the disputed heights', 'Soviet and Japanese forces fought over Zaozyornaya hill near the Korea–Manchukuo–USSR border. Japan accepted a ceasefire and the Soviets kept the heights.', n='Battle of Lake Khasan (Changkufeng)')
b('Battle of Kunlun Pass campaign: Southern Guangxi', '1939-11-15', '1940-11-30', 22.82, 108.32, 'C', SJ, 'I', 'operation', 'CHN', 'JPN',
  'Bai Chongxi;Du Yuming', 'Ando Rikichi', None, None, None, None,
  'Japanese take Nanning, later withdraw', 'Japan occupied Nanning to cut supply routes from French Indochina. The Chinese counter-attacked at Kunlun Pass and the Japanese pulled out a year later.', wt='Battle of South Guangxi', n='Battle of South Guangxi')
b('1939–40 Winter Offensive', '1939-11-26', '1940-04-01', 30.6, 114.3, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Chiang Kai-shek;Chen Cheng', 'Okamura Yasuji', None, None, {'t': [50000, 75000]}, {'t': [8000, 20000]},
  'Chinese general offensive fails', 'China\'s largest offensive of the war, launched on several fronts at once. It made little ground and showed the limits of the Chinese army\'s offensive capacity.', wt='1939–40 Winter Offensive')
b('Battle of Suixian–Zaoyang', '1939-05-01', '1939-05-24', 31.85, 113.0, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Li Zongren', 'Okamura Yasuji', 200000, 110000, {'t': 28000}, {'t': 13000},
  'Japanese withdraw to start lines', 'Japan\'s Eleventh Army tried to destroy the Fifth War Zone in Hubei. It was forced back, and both sides returned roughly to their positions.', wt='Battle of Suixian–Zaoyang')
b('Battle of Wuyuan', '1940-03-16', '1940-04-01', 41.1, 108.27, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Fu Zuoyi', 'Mizuno Takeshi', None, None, None, {'t': 3000},
  'Chinese recapture Wuyuan in Suiyuan', 'Fu Zuoyi\'s troops retook Wuyuan, killing the local Japanese commander. It was one of few Chinese victories in Inner Mongolia.')
b('Battle of South Shanxi', '1941-05-07', '1941-06-15', 35.2, 111.7, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Wei Lihuang', 'Tada Hayao', 180000, 100000, {'k': 42000, 'c': 35000}, {'t': 3000},
  'Chinese driven from Zhongtiao mountains', 'Also called the Battle of Zhongtiao Mountains. A crushing Japanese victory that destroyed the Nationalist presence north of the Yellow River in Shanxi.')
b('New Fourth Army incident', '1941-01-04', '1941-01-14', 30.45, 118.2, 'C', SJ, 'I', 'battle', 'CHN', '',
  'Xiang Ying;Ye Ting', 'Gu Zhutong;Shangguan Yunxiang', 9000, 80000, {'t': 7000}, None,
  'Communist headquarters column destroyed by Nationalists', 'Nationalist troops ambushed the New Fourth Army headquarters column in southern Anhui. It effectively ended the united front between the Kuomintang and the Communists.', n='New Fourth Army Incident (Wannan)')
b('Battle of Huangtuling', '1939-11-03', '1939-11-08', 39.35, 115.1, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Yang Chengwu', 'Abe Norihide', None, 1500, None, {'t': 900},
  'Japanese column ambushed; Gen. Abe killed', 'Eighth Route Army forces ambushed a Japanese column in the Taihang mountains. Lt Gen Abe Norihide was killed by mortar fire, a rare death of a Japanese general.', wt='Battle of Huangtuling')
b('Battle of Guangzhou', '1938-10-12', '1938-10-29', 23.13, 113.26, 'C', SJ, 'X', 'amphibious', 'CHN', 'JPN',
  'Yu Hanmou', 'Furusho Motoo', 100000, 70000, None, None,
  'Canton falls', 'Japanese landing at Bias Bay and swift advance on Guangzhou. It cut China\'s main link to Hong Kong and foreign supplies.', wt='Canton Operation', n='Canton Operation')
b('Hainan Island Operation', '1939-02-10', '1939-02-14', 19.95, 110.35, 'C', SJ, 'X', 'amphibious', 'CHN', 'JPN',
  'Wang Yi', 'Kondo Nobutake;Iida Shojiro', None, None, None, None,
  'Japan seizes Hainan', 'Japan occupied Hainan to tighten the blockade of south China. The island became a springboard for the 1941 invasion of Malaya.')
b('Battle of Shantou', '1939-06-21', '1939-06-27', 23.35, 116.68, 'C', SJ, 'X', 'amphibious', 'CHN', 'JPN',
  'Yu Hanmou', '', None, None, None, None,
  'Swatow captured', 'Japanese landing at the port of Swatow (Shantou). It was part of the effort to close the south China coast to imports.')
b('Battle of West Suiyuan', '1940-01-28', '1940-04-01', 40.8, 107.4, 'C', SJ, 'I', 'battle', 'CHN', 'JPN',
  'Fu Zuoyi', 'Okabe Naozaburo', None, None, None, None,
  'Japanese raid, then Chinese counter-attack', 'Japanese forces pushed into western Suiyuan before being driven back. It included the Chinese recapture of Wuyuan.')
b('Battle of Northern Burma and Western Yunnan', '1943-10-01', '1945-03-30', 25.0, 98.5, 'C', 'Burma campaign', 'A', 'operation', 'CHN USA GBR', 'JPN',
  'Joseph Stilwell;Wei Lihuang;Sun Li-jen', 'Honda Masaki;Tanaka Shinichi', 300000, 100000, {'t': 67000}, {'t': [48000, 60000]},
  'Ledo-Burma road reopened', 'Chinese armies from India and Yunnan advanced to meet in northern Burma. Their success reopened the land route to China in early 1945.')
b('Battle of Mount Song', '1944-06-04', '1944-09-07', 24.72, 98.78, 'C', 'Burma campaign', 'A', 'siege', 'CHN', 'JPN',
  'Song Xilian;Li Mi', 'Kanemitsu Keijiro', 20000, 1300, {'k': 7600}, {'k': 1250},
  'Japanese garrison wiped out', 'Chinese Y-Force reduced a fortified Japanese position overlooking the Burma Road. Engineers tunnelled under the summit and blew it with three tons of explosive.', wt='Battle of Mount Song')
b('Battle of Tengchong', '1944-06-27', '1944-09-14', 25.02, 98.49, 'C', 'Burma campaign', 'A', 'siege', 'CHN USA', 'JPN',
  'Huo Kuizhang', 'Kurahashi Takeo', 40000, 2000, {'k': 9168}, {'k': 2000},
  'Walled city taken; garrison annihilated', 'Chinese troops, backed by US air power, stormed the walled city of Tengchong house by house. Almost the entire Japanese garrison died.', wt='Battle of Tengchong')
b('Battle of Longling', '1944-06-01', '1944-11-03', 24.58, 98.69, 'C', 'Burma campaign', 'A', 'battle', 'CHN', 'JPN',
  'Wei Lihuang', 'Matsuyama Yuzo', None, None, None, None,
  'Longling captured', 'The last major Japanese strongpoint on the Burma Road in Yunnan. Its fall opened the way to Wanding and the link-up with the Ledo Road.')
b('Battle of Central Henan', '1944-04-17', '1944-05-25', 34.62, 112.45, 'C', CI, 'X', 'battle', 'CHN', 'JPN',
  'Tang Enbo;Jiang Dingwen', 'Okamura Yasuji;Uchiyama Eitaro', 400000, 150000, {'t': 37000}, {'t': 4000},
  'Japanese overrun Henan; Luoyang falls', 'Opening phase of Ichi-Go, also called Operation Kogo. Chinese armies weakened by famine collapsed and peasants turned on retreating troops.', n='Battle of Central Henan (Operation Kogo)')
b('Battle of Luoyang', '1944-05-07', '1944-05-25', 34.67, 112.45, 'C', CI, 'X', 'siege', 'CHN', 'JPN',
  'Wu Shaozhou', 'Uchiyama Eitaro', 20000, 50000, None, None,
  'City taken after two weeks', 'Luoyang was the last Chinese stronghold in Henan during Operation Kogo. Its defenders held out until the Japanese armoured division broke in.', wt='Battle of Luoyang')
b('Battle of West Henan–North Hubei', '1945-03-21', '1945-05-11', 33.0, 111.5, 'C', SJ, 'I', 'battle', 'CHN', 'JPN',
  'Liu Zhi;Li Zongren', 'Takahashi Tan', None, None, None, None,
  'Japanese take Laohekou airfield; front stabilises', 'Japan\'s last offensive in central China aimed at US airfields. It captured Laohekou but was contained.', wt='Battle of West Henan–North Hubei')
b('Second Guangxi Campaign', '1945-04-15', '1945-08-15', 24.3, 109.4, 'C', SJ, 'A', 'operation', 'CHN USA', 'JPN',
  'Zhang Fakui', 'Okamura Yasuji', None, None, None, None,
  'Chinese recover Liuzhou and Guilin', 'As Japan withdrew forces to the coast, Chinese armies retook much of Guangxi. Guilin was recaptured in July 1945.')
b('Battle of Northern and Eastern Henan 1938', '1938-01-01', '1938-06-01', 34.8, 114.3, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Cheng Qian;Song Zheyuan', 'Doihara Kenji', None, None, None, None,
  'Japanese advance to Kaifeng', 'Japanese armies pushed across northern Henan during the Xuzhou campaign, capturing Kaifeng in June 1938. The dikes were breached shortly after.', n='Northern and Eastern Henan campaign (1938)')
b('Battle of Xiushui River', '1939-03-20', '1939-03-27', 28.95, 115.55, 'C', 'Battle of Nanchang', 'X', 'battle', 'CHN', 'JPN',
  'Luo Zhuoying', 'Okamura Yasuji', None, None, None, None,
  'Japanese cross the Xiushui, using poison gas', 'The Japanese 101st and 106th divisions forced the river line north of Nanchang. Chinese sources report extensive use of chemical weapons.', wt='Battle of Nanchang', n='Xiushui River crossing')
b('Battle of Ichang', '1940-06-01', '1940-06-12', 30.69, 111.29, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Chen Cheng', 'Sonobe Waichiro', None, None, None, None,
  'Yichang captured', 'The final phase of the Zaoyang–Yichang campaign took the Yangtze port of Yichang. Its airfield let Japanese bombers reach Chongqing more easily.', wt='Battle of Zaoyang–Yichang', n='Fall of Yichang')
b('Battle of Zhejiang–Jiangxi: Battle of Jinhua', '1942-05-15', '1942-05-28', 29.08, 119.65, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Gu Zhutong', 'Sawada Shigeru', None, None, None, None,
  'Jinhua falls', 'Part of Japan\'s reprisal campaign after the Doolittle Raid, aimed at airfields in Zhejiang. Captured airfields were destroyed and surrounding villages ravaged.', wt='Zhejiang-Jiangxi campaign', n='Battle of Jinhua (1942)')
b('Battle of South Henan', '1941-01-30', '1941-03-01', 33.0, 114.0, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Li Zongren;Tang Enbo', 'Sonobe Waichiro', 150000, 70000, None, None,
  'Japanese withdraw after inconclusive drive', 'The Japanese 11th Army attempted to destroy Chinese forces in southern Henan. Chinese forces avoided encirclement and Japan returned to its start lines.', wt='Battle of South Henan')
b('Sanko Sakusen', '1940-12-01', '1945-08-15', 38.5, 114.5, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Peng Dehuai;Nie Rongzhen', 'Okamura Yasuji;Tada Hayao', None, None, None, None,
  'Communist base areas shrink by half', 'The "Three Alls" scorched-earth campaign answered the Hundred Regiments Offensive. Japanese mopping-up operations killed millions of civilians and halved the population of Communist base areas by 1942.',
  civ=[2700000, 2700000], n='Three Alls campaign (Sanko Sakusen)')
b('Battle of Pingxingguan Second: Guanjiayao', '1940-10-29', '1940-11-01', 36.65, 113.45, 'C', 'Hundred Regiments Offensive', 'I', 'battle', 'CHN', 'JPN',
  'Liu Bocheng;Deng Xiaoping', '', None, 500, None, None,
  'Costly Communist assault on a Japanese battalion', 'Part of the Hundred Regiments Offensive\'s counter-sweep phase. The Eighth Route Army\'s 129th Division surrounded a Japanese battalion but suffered heavy losses.', n='Battle of Guanjiayao', wt='Hundred Regiments Offensive')
b('1942 Japanese May Day sweep in Hebei', '1942-05-01', '1942-06-20', 38.3, 115.8, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Lü Zhengcao', 'Okamura Yasuji', None, 50000, None, None,
  'Central Hebei base area devastated', 'A massive Japanese encirclement campaign against the Communist base on the central Hebei plain. Tens of thousands of civilians and guerrillas were killed in the "May Day Mopping-up".', n='May Day Mopping-up in Central Hebei', wt='Sanko Sakusen')
b('Pingxingguan Operation Ichi-Go: Battle of Guilin–Liuzhou Hengyang aftermath (Battle of Dushan)', '1944-11-01', '1944-12-10', 25.83, 107.55, 'C', CI, 'A', 'battle', 'CHN USA', 'JPN',
  'Tang Enbo;He Yingqin', '', None, None, None, None,
  'Japanese advance halted at Dushan', 'The deepest point of the Ichi-Go offensive in Guizhou. Japanese troops turned back short of threatening Guiyang and Chongqing.', n='Battle of Dushan (Qiannan incident)', wt='Battle of Guilin–Liuzhou')
b('Battle of Suichuan–Ganzhou', '1945-01-15', '1945-02-10', 26.3, 114.5, 'C', CI, 'X', 'battle', 'CHN', 'JPN',
  'Xue Yue', '', None, None, None, None,
  'US airfields at Suichuan and Ganzhou lost', 'The final phase of Ichi-Go seized remaining US airfields in Jiangxi. It completed the Japanese corridor from Korea to Indochina.', wt='Operation Ichi-Go', n='Suichuan–Ganzhou airfield offensive')
b('Battle of Khalkhin Gol: Bain Tsagan', '1939-07-03', '1939-07-05', 47.75, 118.6, 'C', SB, 'A', 'battle', 'SUN MNG', 'JPN',
  'Georgy Zhukov', 'Komatsubara Michitaro;Kobayashi Koichi', 12500, 10000, {'t': 1000}, {'t': 800},
  'Japanese bridgehead across the Khalkhin Gol destroyed', 'Zhukov threw tanks without infantry support against a Japanese force that had crossed the river. The costly counter-attack nonetheless drove the Japanese back to the east bank.', tanksA=186, wt='Battles of Khalkhin Gol', n='Battle of Bain Tsagan')
b('Nomonhan air battles', '1939-05-22', '1939-09-15', 47.7, 118.5, 'C', SB, 'A', 'air', 'SUN MNG', 'JPN',
  'Yakov Smushkevich', 'Giga Tetsuji', None, None, {'t': 207}, {'t': 162},
  'Soviets gain air superiority', 'The largest air battles before 1940, fought over the Mongolia–Manchukuo border. Initial Japanese success gave way to Soviet numbers and experienced pilots sent from Spain.', wt='Battles of Khalkhin Gol', n='Air battles over Nomonhan', aircraftA=900, aircraftX=450)
b('Kantokuen', '1941-07-07', '1941-09-06', 45.0, 128.0, 'C', SB, 'I', 'operation', 'SUN', 'JPN',
  'Iosif Apanasenko', 'Umezu Yoshijiro', None, 700000, None, None,
  'Japan masses troops, then chooses the south', 'The Kwantung Army\'s special maneuvers doubled its strength to some 700,000 men for a possible attack on the USSR. Japan instead decided on the southern advance, freeing Soviet divisions for Moscow.', n='Kantokuen (Kwantung Army Special Maneuvers)')
b('Battle of Mutanchiang', '1945-08-12', '1945-08-16', 44.58, 129.6, 'C', 'Soviet invasion of Manchuria', 'A', 'battle', 'SUN', 'JPN',
  'Kirill Meretskov;Afanasy Beloborodov', 'Shimizu Noritsune', 100000, 50000, {'t': 7000}, {'t': 40000},
  'Mudanjiang taken', 'The heaviest fighting of the Manchurian campaign, as the 1st Far Eastern Front pushed west from Primorye. Japanese suicide squads with demolition charges attacked Soviet tanks.', wt='Battle of Mutanchiang')
b('Hutou Fortress', '1945-08-09', '1945-08-26', 45.98, 133.65, 'C', 'Soviet invasion of Manchuria', 'A', 'siege', 'SUN', 'JPN',
  'Kirill Meretskov', 'Oki Masao', None, 1900, None, {'k': 1850},
  'Fortress falls after Japanese surrender', 'A great Japanese fortified complex facing the Ussuri river. The garrison fought on after Japan surrendered, and almost all died.', n='Battle of Hutou')
b('Invasion of South Sakhalin', '1945-08-11', '1945-08-25', 47.5, 142.5, 'C', 'Soviet–Japanese War', 'A', 'amphibious', 'SUN', 'JPN',
  'Leonid Cheremisov', 'Mineki Toichiro', 20000, 20000, {'k': 1200, 'w': 2600}, {'k': 700, 'c': 18320},
  'Soviets occupy Karafuto', 'Soviet forces crossed the 50th parallel and landed on the west coast of southern Sakhalin. The island has been Russian since.', civ=[3500, 4000])
b('Invasion of the Kuril Islands', '1945-08-18', '1945-09-01', 50.7, 156.2, 'C', 'Soviet–Japanese War', 'A', 'amphibious', 'SUN', 'JPN',
  'Aleksey Gnechko', 'Fusaki Tsutsumi', 8800, 80000, {'k': 516, 'w': 1046}, {'k': 369, 'c': 50442},
  'Soviets occupy the Kurils', 'Began with a bloody landing on Shumshu in the north. The occupation of the southern Kurils remains a dispute between Russia and Japan.')
b('Battle of Shumshu', '1945-08-18', '1945-08-23', 50.75, 156.3, 'C', 'Soviet–Japanese War', 'A', 'amphibious', 'SUN', 'JPN',
  'Aleksey Gnechko', 'Fusaki Tsutsumi', 8821, 8500, {'t': 1567}, {'t': 1018},
  'Japanese surrender after costly fight', 'The only Kuril battle with heavy fighting, after Japan had already announced surrender. The Japanese tank regiment\'s counter-attack slowed the Soviet landing.')
b('Soviet landings in Korea', '1945-08-12', '1945-08-24', 41.78, 129.8, 'C', 'Soviet–Japanese War', 'A', 'amphibious', 'SUN', 'JPN',
  'Ivan Yumashev', '', None, None, None, None,
  'Soviet Pacific Fleet seizes north Korean ports', 'Landings at Unggi, Najin and Seishin (Chongjin) cut the Kwantung Army off from Korea. Soviet occupation north of the 38th parallel followed.', wt='Seishin Operation', n='Seishin operation')
b('Khingan–Mukden offensive operation', '1945-08-09', '1945-09-02', 45.0, 120.0, 'C', 'Soviet invasion of Manchuria', 'A', 'operation', 'SUN MNG', 'JPN MNK',
  'Rodion Malinovsky;Issa Pliyev', 'Ushiroku Jun', 654040, None, {'k': 2228, 'w': 6155}, None,
  'Transbaikal Front crosses the Greater Khingan', 'The main Soviet thrust crossed the Gobi and the Greater Khingan mountains with the 6th Guards Tank Army. It reached Mukden and Changchun within ten days.', tanksA=2359)
b('Harbin–Kirin operation', '1945-08-09', '1945-09-02', 45.0, 129.0, 'C', 'Soviet invasion of Manchuria', 'A', 'operation', 'SUN', 'JPN MNK',
  'Kirill Meretskov', 'Yamada Otozo', 586000, None, {'k': 6324}, None,
  '1st Far Eastern Front breaks the eastern border fortifications', 'Pushed through heavily fortified hill country on the Soviet Maritime border. Took Mudanjiang, Harbin and Jilin.')
b('Sungari offensive operation', '1945-08-09', '1945-09-02', 47.5, 132.0, 'C', 'Soviet invasion of Manchuria', 'A', 'operation', 'SUN', 'JPN MNK',
  'Maksim Purkayev', '', 337000, None, {'k': 2449}, None,
  'Advance up the Amur and Sungari', 'The 2nd Far Eastern Front crossed the Amur with the Amur river flotilla. It linked up with other fronts at Harbin.')
b('Battle of Beiping–Hankou Railway', '1937-08-01', '1937-12-31', 37.0, 114.5, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Cheng Qian;Song Zheyuan', 'Terauchi Hisaichi', None, None, None, None,
  'Japanese advance down the Ping-Han railway to Anyang', 'Japan\'s North China Area Army pushed south along the railway to Baoding, Shijiazhuang and Anyang. Most of Hebei fell by the end of 1937.', n='Beiping–Hankou Railway Operation', wt='Beiping–Hankou Railway Operation')
b('Tianjin–Pukou Railway Operation', '1937-08-01', '1937-12-31', 37.5, 116.8, 'C', SJ, 'X', 'operation', 'CHN', 'JPN',
  'Song Zheyuan;Han Fuju', 'Terauchi Hisaichi', None, None, None, None,
  'Japanese reach the Yellow River in Shandong', 'Japanese forces advanced along the Tianjin–Pukou railway, and Han Fuju abandoned Jinan without a fight. He was executed for it.')
b('Raid on Shinchiku', '1943-11-25', '1943-11-25', 24.82, 120.93, 'C', SJ, 'A', 'air', 'USA CHN', 'JPN',
  'Claire Chennault', '', 30, None, None, {'t': 42},
  'Japanese airfield on Taiwan struck', 'The US Fourteenth Air Force\'s first raid on Taiwan, from Suichuan. Over 40 Japanese aircraft were claimed destroyed for no US losses.', wt='Air raid on Shinchiku')
b('Bombing of Taipei', '1945-05-31', '1945-05-31', 25.04, 121.51, 'C', SJ, 'A', 'bombing', 'USA', 'JPN',
  '', '', 117, None, None, None,
  'Central Taipei heavily damaged', 'The heaviest US raid on Taiwan by Fifth Air Force B-24s. Thousands of civilians were killed or made homeless.', civ=3000)
b('Operation Matterhorn', '1944-06-05', '1945-03-30', 30.0, 104.0, 'C', 'Air raids on Japan', 'I', 'bombing', 'USA', 'JPN',
  'Kenneth Wolfe;Curtis LeMay', '', None, None, {'t': 125}, None,
  'First B-29 campaign, from India and China', 'B-29s from bases in India staging through Chengdu raided Kyushu, Manchuria and Southeast Asia. Logistics limited results, and the force moved to the Marianas.', aircraftA=[150, 200])
b('Bombing of Yawata (June 1944)', '1944-06-15', '1944-06-16', 33.87, 130.8, 'C', 'Air raids on Japan', 'X', 'bombing', 'USA', 'JPN',
  'Kenneth Wolfe', '', 75, None, {'t': 7}, None,
  'First B-29 raid on Japan; little damage', 'The first raid on the Japanese home islands since the Doolittle Raid. Only one bomb hit the steel works, but it showed Japan was within reach.', wt='Bombing of Yawata (June 1944)')
b('Bombing of Hankou', '1944-12-18', '1944-12-18', 30.58, 114.28, 'C', SJ, 'A', 'bombing', 'USA', 'JPN',
  'Curtis LeMay;Claire Chennault', '', 77, None, None, None,
  'Japanese base city burned out', 'B-29s and Fourteenth Air Force aircraft fire-bombed the Japanese supply base at Hankou. Fires burned for three days, a test of incendiary tactics later used against Japan.', civ=[20000, 40000], wt='Bombing of Hankou')
b('Flying Tigers: First AVG combat', '1941-12-20', '1941-12-20', 25.04, 102.71, 'C', SJ, 'A', 'air', 'CHN USA', 'JPN',
  'Claire Chennault', '', 24, 10, None, {'t': [3, 4]},
  'Unescorted Japanese bombers mauled over Kunming', 'The American Volunteer Group\'s first combat broke up a raid on Kunming. Japan did not bomb Kunming again while the AVG was based there.', wt='Flying Tigers', n='AVG first combat over Kunming')
b('Battle of Wuhan air battle (29 April 1938)', '1938-04-29', '1938-04-29', 30.6, 114.3, 'C', SJ, 'A', 'air', 'CHN SUN', 'JPN',
  'Mao Bangchu', '', 64, 57, {'t': 12}, {'t': 21},
  'Japanese raid on the Emperor\'s birthday repulsed', 'The largest air battle over Wuhan, with Soviet volunteer pilots flying alongside the Chinese air force. Japan lost an estimated 21 aircraft.', wt='Battle of Wuhan', n='Air battle of 29 April 1938 over Wuhan')
b('Battle of Taiyuan air: Shanghai 14 August 1937', '1937-08-14', '1937-08-14', 30.3, 120.2, 'C', SJ, 'A', 'air', 'CHN', 'JPN',
  'Gao Zhihang', '', 27, 18, {'t': 0}, {'t': [2, 6]},
  'Japanese bombers turned back over Hangzhou', 'Chinese fighters intercepted Japanese naval bombers flying from Taiwan over Jianqiao airfield. The date became China\'s Air Force Day.', wt='Battle of Shanghai', n='Air battle over Hangzhou (Air Force Day)')
b('Bombing of Chongqing: Wuhan bombing of Guangzhou', '1938-05-28', '1938-06-30', 23.13, 113.26, 'C', SJ, 'X', 'bombing', 'CHN', 'JPN',
  '', '', None, None, None, None,
  'Guangzhou heavily bombed', 'A sustained Japanese bombing campaign against Canton\'s civilian districts. International outrage led the League of Nations to condemn the raids.', civ=[1000, 1500], wt='Bombing of Guangzhou', n='Bombing of Guangzhou')
b('Panay incident', '1937-12-12', '1937-12-12', 31.7, 118.1, 'C', SJ, 'X', 'naval', 'USA', 'JPN',
  'James J. Hughes', 'Kanichi Okumiya', 1, 24, {'k': 3, 'w': 48}, None,
  'US gunboat sunk; Japan apologises', 'Japanese naval aircraft sank USS Panay on the Yangtze above Nanjing. Japan paid an indemnity and war was avoided, but US opinion hardened.')
b('Battle of West Hubei: Shipai', '1943-05-28', '1943-06-03', 30.8, 111.2, 'C', SJ, 'A', 'battle', 'CHN', 'JPN',
  'Hu Lien', 'Yokoyama Isamu', 10000, None, None, None,
  'Shipai fortress holds', 'The fortress guarding the Yangtze gorges and the approach to Chongqing. Its defense marked the high-water mark of the West Hubei offensive.', wt='Battle of West Hubei', n='Defense of Shipai Fortress')
b('Battle of Wuhan: Tianjiazhen', '1938-09-01', '1938-09-29', 29.85, 115.4, 'C', 'Battle of Wuhan', 'X', 'siege', 'CHN', 'JPN',
  'Li Pinxian', 'Imamura Katsuji', None, None, None, None,
  'Fortress on the Yangtze falls', 'The Tianjiazhen fortress blocked the Yangtze route to Wuhan. Its fall after a month of fighting opened the river approach.', wt='Battle of Wuhan', n='Battle of Tianjiazhen')
b('Battle of Xinyang? Wuhan: Battle of Madang', '1938-06-24', '1938-06-29', 29.85, 116.3, 'C', 'Battle of Wuhan', 'X', 'battle', 'CHN', 'JPN',
  'Li Yunheng', 'Hata Shunroku', None, None, None, None,
  'Yangtze boom fortress at Madang falls', 'Japanese marines and the river fleet overran the Madang barrier fortress. Its rapid fall exposed Jiujiang.', wt='Battle of Wuhan', n='Battle of Madang')
b('Battle of Changsha: Battle of Shanggao second: Zhejiang Jiangxi Battle of Quzhou', '1942-06-03', '1942-06-07', 28.97, 118.87, 'C', SJ, 'X', 'battle', 'CHN', 'JPN',
  'Gu Zhutong', 'Sawada Shigeru', None, None, None, None,
  'Quzhou airfield captured and destroyed', 'Quzhou was the intended landing field for the Doolittle raiders. Japanese troops seized it, tore up the runway and spread biological agents in the region.', wt='Zhejiang-Jiangxi campaign', n='Battle of Quzhou (1942)')
b('Battle of Shanghai: Hangzhou Bay landing', '1937-11-05', '1937-11-12', 30.75, 121.3, 'C', SJ, 'X', 'amphibious', 'CHN', 'JPN',
  'Zhang Fakui', 'Yanagawa Heisuke', None, 100000, None, None,
  'Chinese Shanghai front outflanked', 'The Japanese 10th Army landed at Jinshanwei on Hangzhou Bay behind the Chinese lines. The Chinese defense of Shanghai collapsed into a rout towards Nanjing.', wt='Battle of Shanghai', n='Hangzhou Bay landing (Jinshanwei)')
