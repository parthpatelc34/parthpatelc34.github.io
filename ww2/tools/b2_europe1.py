"""battles2: Europe 1939-1941 (Poland, West 1939-40, Norway, Atlantic, early air war)."""
from bcommon import B, L
POL = 'Invasion of Poland'
NOR = 'Norwegian campaign'
FR = 'Battle of France'
BA = 'Battle of the Atlantic'
BB = 'Battle of Britain'
WE = 'Western Front (1939-1940)'

B('Battle of Mokra', '1939-09-01', '1939-09-01', (50.85, 18.93), 'E', POL, 'A', 'battle', 'POL', 'DEU',
  'Julian Filipowicz', 'Georg-Hans Reinhardt', None, (L(t=500), L(t=800)),
  'Polish Volhynian Cavalry Brigade holds off 4th Panzer Division',
  'On the first day of the war a Polish cavalry brigade with anti-tank guns and an armoured train stopped a panzer division for a day. It showed the Wehrmacht that Polish resistance would be stubborn.',
  tanksX=295)
B('Battle of Mława', '1939-09-01', '1939-09-03', (53.11, 20.37), 'E', POL, 'X', 'battle', 'POL', 'DEU',
  'Emil Krukowicz-Przedrzymirski', 'Georg von Küchler', None, None,
  'Polish fortified line outflanked after three days of defence',
  'The Polish Modlin Army held fortified positions north of Warsaw against the German Third Army. Its eventual withdrawal opened the northern approach to the capital.')
B('Battle of the Border', '1939-09-01', '1939-09-03', (51.0, 18.5), 'E', POL, 'X', 'battle', 'POL', 'DEU',
  'Edward Rydz-Śmigły', 'Fedor von Bock;Gerd von Rundstedt', None, None,
  'German armies break through Polish frontier defences',
  'The opening frontier battles in which German armies pierced the forward Polish deployment. Poland\'s decision to defend its long border left it vulnerable to deep panzer thrusts.')
B('Battle of Wizna', '1939-09-07', '1939-09-10', (53.2, 22.38), 'E', POL, 'X', 'battle', 'POL', 'DEU',
  'Władysław Raginis', 'Heinz Guderian', (720, 40000), None,
  'Small Polish garrison delays Guderian\'s corps for three days',
  'Around 700 Polish soldiers in bunkers held off Guderian\'s XIX Panzer Corps. Commander Raginis killed himself rather than surrender; the battle became known as the "Polish Thermopylae".')
B('Battle of Tomaszów Lubelski', '1939-09-17', '1939-09-26', (50.45, 23.42), 'E', POL, 'X', 'battle', 'POL', 'DEU SUN',
  'Tadeusz Piskor;Stanisław Dąbek', 'Walther von Reichenau;Leonhard Kaupisch', None, None,
  'Polish Kraków and Lublin Armies destroyed; second largest battle of the campaign',
  'Two Polish armies tried to break through to Lwów and the Romanian bridgehead but were trapped between German forces. Around 30,000 Poles surrendered, ending organised resistance in southern Poland.')
B('Battle of Kock (1939)', '1939-10-02', '1939-10-05', (51.64, 22.45), 'E', POL, 'X', 'battle', 'POL', 'DEU',
  'Franciszek Kleeberg', 'Gustav von Wietersheim', (18000, None), None,
  'Last Polish field army surrenders, ending the September campaign',
  'Kleeberg\'s Independent Operational Group Polesie fought the final battle of the Polish campaign. It surrendered only because it had run out of ammunition and supplies.')
B('Battle of Grodno (1939)', '1939-09-20', '1939-09-22', (53.68, 23.83), 'E', 'Soviet invasion of Poland', 'X', 'battle', 'POL', 'SUN',
  'Józef Olszyna-Wilczyński', 'Ivan Boldin', None, (L(k=644), L(k=57, w=159)),
  'Soviet forces take Grodno after improvised Polish defence',
  'Soldiers, police and teenage volunteers defended Grodno against the invading Red Army. It was the most significant urban fighting of the Soviet invasion of Poland.')
B('Battle of Hel', '1939-09-01', '1939-10-02', (54.6, 18.8), 'E', POL, 'X', 'siege', 'POL', 'DEU',
  'Józef Unrug;Włodzimierz Steyer', 'Georg von Küchler', (2800, None), None,
  'Hel peninsula garrison capitulates, the last Polish coastal stronghold',
  'Polish naval and coastal forces held the Hel peninsula for a month. It was among the last organised Polish positions to surrender.')
B('Saar Offensive', '1939-09-07', '1939-10-16', (49.2, 7.0), 'W', WE, 'I', 'operation', 'FRA', 'DEU',
  'Maurice Gamelin', 'Erwin von Witzleben', None, None,
  'French advance a few kilometres into Germany, then withdraw',
  'France\'s half-hearted push into the Saar was abandoned once Poland was collapsing. It marked the start of the "Phoney War" and Allied passivity in the west.')
B('Battle of Heligoland Bight (1939)', '1939-12-18', '1939-12-18', (54.2, 7.9), 'G', 'Western Front air war', 'X', 'air', 'GBR', 'DEU',
  'Richard Kellett', 'Carl Schumacher', None, (L(k=57), L(k=2)),
  'Unescorted Wellington formation shot up by German fighters',
  'Radar-guided German fighters destroyed over half of a 22-bomber Wellington force. RAF Bomber Command concluded that unescorted daylight bombing was too costly and turned to night attacks.',
  aircraftA=22, wt='Battle of the Heligoland Bight (1939)')
B('Altmark incident', '1940-02-16', '1940-02-16', (58.9, 6.0), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'Philip Vian', 'Heinrich Dau', None, (None, L(k=8)),
  'HMS Cossack frees 299 British prisoners in Norwegian waters',
  'British destroyermen boarded the German supply ship Altmark in neutral Norwegian waters and released prisoners from the Graf Spee\'s raids. The violation of Norwegian neutrality helped persuade Hitler to invade Norway.')
B('Battle of Drøbak Sound', '1940-04-09', '1940-04-09', (59.65, 10.63), 'W', NOR, 'A', 'naval', 'NOR', 'DEU',
  'Birger Eriksen', 'Oskar Kummetz', None, (None, L(k=[600, 1000])),
  'Oscarsborg fortress sinks the heavy cruiser Blücher',
  'Old guns and torpedoes at Oscarsborg sank Blücher as it carried occupation troops to Oslo. The delay let the King, government and gold reserves escape the capital.')
B('Battle of Midtskogen', '1940-04-10', '1940-04-10', (60.9, 11.6), 'W', NOR, 'A', 'battle', 'NOR', 'DEU',
  'Ole Berg', 'Eberhard Spiller', (90, 100), (L(w=3), L(k=5)),
  'Norwegian ambush turns back German paratroops pursuing the King',
  'Norwegian volunteers stopped a German raid aimed at capturing King Haakon VII and his government. The German air attaché leading it was killed.')
B('Battle of Dombås', '1940-04-14', '1940-04-19', (62.07, 9.12), 'W', NOR, 'A', 'battle', 'NOR', 'DEU',
  'Jørgen Jensen', 'Herbert Schmidt', None, None,
  'German paratroop company destroyed in central Norway',
  'Germany dropped paratroopers to cut the rail junction at Dombås. Norwegian troops forced them to surrender after five days, keeping the line open for Allied landings.')
B('Battle of Kvam', '1940-04-25', '1940-04-26', (61.67, 9.7), 'W', NOR, 'X', 'battle', 'GBR', 'DEU',
  'Harold de Riemer Morgan', 'Kurt Pellengahr', None, None,
  'British rearguard delays Germans in Gudbrandsdal valley',
  'One of the first engagements between British and German regular troops in the war. The British withdrew after stopping the German advance for two days.')
B('Battle of Hegra Fortress', '1940-04-15', '1940-05-05', (63.47, 11.13), 'W', NOR, 'X', 'siege', 'NOR', 'DEU',
  'Reidar Holtermann', 'Hans Hesse', (251, None), None,
  'Improvised Norwegian garrison holds out for 25 days',
  'Volunteers occupied an old fortress east of Trondheim and resisted siege for nearly four weeks. It became a symbol of Norwegian resistance.')
B('Namsos campaign', '1940-04-14', '1940-05-03', (64.47, 11.5), 'W', NOR, 'X', 'amphibious', 'GBR FRA NOR', 'DEU',
  'Adrian Carton de Wiart', 'Kurt Woytasch', None, None,
  'Allied landing to retake Trondheim fails; forces evacuated',
  'British and French troops landed north of Trondheim but lacked air cover and artillery. Luftwaffe attacks forced their evacuation after three weeks.')
B('Åndalsnes landings', '1940-04-17', '1940-05-02', (62.57, 7.69), 'W', NOR, 'X', 'amphibious', 'GBR NOR', 'DEU',
  'Bernard Paget', 'Nikolaus von Falkenhorst', None, None,
  'Southern pincer on Trondheim collapses; troops evacuated',
  'The southern half of the Allied plan to retake Trondheim. Defeat in the valleys and evacuation contributed to Chamberlain\'s fall as prime minister.')
B('First Battle of Narvik', '1940-04-10', '1940-04-10', (68.43, 17.42), 'W', NOR, 'I', 'naval', 'GBR', 'DEU',
  'Bernard Warburton-Lee', 'Friedrich Bonte', None, (L(k=147), L(k=176)),
  'Two German and two British destroyers sunk in Ofotfjord',
  'British destroyers surprised the German flotilla at Narvik, killing Commodore Bonte. Warburton-Lee was killed and won a posthumous Victoria Cross.',
  ships=10)
B('Second Battle of Narvik', '1940-04-13', '1940-04-13', (68.43, 17.42), 'W', NOR, 'A', 'naval', 'GBR', 'DEU',
  'William Whitworth', 'Erich Bey', None, (L(k=28), L(k=128)),
  'HMS Warspite and destroyers sink all eight remaining German destroyers',
  'The battleship Warspite led destroyers into the fjord and wiped out the German flotilla. Germany lost half its destroyer fleet in the Narvik battles.')
B('Operation Juno', '1940-06-08', '1940-06-08', (67.5, 4.0), 'A', NOR, 'X', 'naval', 'GBR', 'DEU',
  'Guy D\'Oyly-Hughes', 'Wilhelm Marschall', None, (L(k=1519), L(k=50)),
  'Scharnhorst and Gneisenau sink carrier HMS Glorious and two destroyers',
  'The German battleships caught HMS Glorious during the evacuation from Norway. Over 1,500 British sailors and airmen died, but Scharnhorst was torpedoed by HMS Acasta.')
B('Battle of Maastricht', '1940-05-10', '1940-05-10', (50.85, 5.69), 'W', FR, 'X', 'battle', 'NLD', 'DEU',
  'Alexander Govers', 'Walther von Reichenau', None, None,
  'German forces seize Maastricht; Meuse bridges blown',
  'The Dutch garrison of Maastricht resisted briefly and blew the bridges. The Germans quickly crossed into Belgium toward the Albert Canal.')
B('Battle for The Hague', '1940-05-10', '1940-05-10', (52.08, 4.3), 'W', 'Battle of the Netherlands', 'A', 'battle', 'NLD', 'DEU',
  'Henri Winkelman', 'Hans von Sponeck', None, (L(k=515), L(k=[134, 400], w=700, c=1745)),
  'German airborne attempt to seize the Dutch government fails',
  'German airborne troops tried to capture The Hague and the Dutch royal family. Dutch counter-attacks retook the airfields and captured about 1,200 Germans, many shipped to Britain.')
B('Battle of the Grebbeberg', '1940-05-11', '1940-05-13', (51.95, 5.6), 'W', 'Battle of the Netherlands', 'X', 'battle', 'NLD', 'DEU',
  'Jan Joseph Godfried van Voorst tot Voorst', 'Hans Wilhelm Ritter von Hubicki', None, (L(k=417), L(k=275)),
  'Germans break the Grebbe Line',
  'SS and army troops broke through the main Dutch defence line in the east. Together with the Rotterdam bombing it led to Dutch capitulation.')
B('Battle of Rotterdam', '1940-05-10', '1940-05-14', (51.92, 4.48), 'W', 'Battle of the Netherlands', 'X', 'battle', 'NLD', 'DEU',
  'Pieter Scharroo', 'Kurt Student;Rudolf Schmidt', None, None,
  'German airborne troops hold Maas bridges until city surrenders',
  'German paratroops seized the Rotterdam bridges but Dutch marines held the north bank for four days. Resistance ended after the city centre was bombed.')
B('Battle of the Afsluitdijk', '1940-05-12', '1940-05-14', (53.07, 5.33), 'W', 'Battle of the Netherlands', 'A', 'battle', 'NLD', 'DEU',
  'Christiaan Boers', 'Kurt Feldt', None, (L(k=1, w=2), L(k=5, w=25)),
  'Dutch Kornwerderzand fortifications repel German attacks',
  'Casemates on the enclosure dam repelled a German cavalry division. It was one of the few clear Dutch defensive successes of the campaign.')
B('Battle of Gembloux (1940)', '1940-05-14', '1940-05-15', (50.56, 4.69), 'W', FR, 'I', 'battle', 'FRA', 'DEU',
  'René Prioux;Georges Blanchard', 'Erich Hoepner', None, (None, L(k=304, w=413)),
  'French First Army halts XVI Panzer Corps, then withdraws',
  'French troops checked German armour on the Dyle line. They had to retreat anyway because of the breakthrough at Sedan.')
B('Battle of Montcornet', '1940-05-17', '1940-05-17', (49.69, 4.02), 'W', FR, 'X', 'battle', 'FRA', 'DEU',
  'Charles de Gaulle', 'Heinz Guderian', None, None,
  'De Gaulle\'s 4th Armoured Division counter-attack repulsed',
  'An improvised French armoured counter-attack on Guderian\'s flank briefly threatened the panzer corridor. It failed for lack of support, but made de Gaulle\'s reputation.')
B('Battle of Lille (1940)', '1940-05-28', '1940-05-31', (50.63, 3.06), 'W', FR, 'X', 'siege', 'FRA', 'DEU',
  'Jean-Baptiste Molinié', 'Erwin Rommel;Alfred Wäger', (40000, 110000), None,
  'Encircled French troops surrender with honours of war',
  'Half of the French First Army held Lille against seven German divisions for four days. This tied down forces that could have attacked the Dunkirk perimeter.', wt='Siege of Lille (1940)')
B('Siege of Calais (1940)', '1940-05-22', '1940-05-26', (50.95, 1.85), 'W', FR, 'X', 'siege', 'GBR FRA', 'DEU',
  'Claude Nicholson', 'Ferdinand Schaal', (4000, None), (L(k=300, c=3500), None),
  'British garrison destroyed; Calais falls',
  'Churchill ordered the Calais garrison to fight to the end. Its resistance helped delay German forces heading for Dunkirk.')
B('Battle of Boulogne', '1940-05-22', '1940-05-25', (50.73, 1.61), 'W', FR, 'X', 'battle', 'GBR FRA', 'DEU',
  'William Fox-Pitt', 'Rudolf Veiel', None, None,
  'Guards evacuated by destroyers; Boulogne falls',
  'Two Guards battalions and French troops defended the Channel port before most were evacuated under fire. The town fell to 2nd Panzer Division.')
B('Battle of the Lys (1940)', '1940-05-23', '1940-05-28', (50.95, 3.3), 'W', FR, 'X', 'battle', 'BEL', 'DEU',
  'Leopold III', 'Walther von Reichenau', None, None,
  'Belgian army ground down; capitulation on 28 May',
  'The Belgian army\'s last stand on the Lys river protected the BEF\'s eastern flank. King Leopold surrendered when his army was exhausted.')
B('Battle of Abbeville', '1940-05-27', '1940-06-04', (50.1, 1.83), 'W', FR, 'X', 'battle', 'FRA GBR', 'DEU',
  'Charles de Gaulle;Robert Altmayer', 'Erich von Manstein', None, None,
  'Allied attacks fail to eliminate German Somme bridgehead',
  'French and British armour attacked the German bridgehead south of the Somme several times. It survived and became a springboard for Fall Rot.')
B('Battle of Saint-Valery-en-Caux', '1940-06-04', '1940-06-12', (49.87, 0.71), 'W', FR, 'X', 'battle', 'GBR FRA', 'DEU',
  'Victor Fortune', 'Erwin Rommel', None, (L(c=10000), None),
  '51st (Highland) Division surrounded and forced to surrender',
  'Rommel\'s 7th Panzer Division trapped the Highland Division against the coast. Fog prevented evacuation, and around 10,000 British troops surrendered.')
B('Battle of Saumur (1940)', '1940-06-18', '1940-06-20', (47.26, -0.08), 'W', FR, 'X', 'battle', 'FRA', 'DEU',
  'Charles Michon', 'Kurt Feldt', (2500, None), None,
  'Cavalry cadets hold Loire crossings for two days',
  'Officer cadets of the Saumur cavalry school defended the Loire bridges after the armistice was requested. It became a celebrated act of French defiance.')
B('Operation Aerial', '1940-06-15', '1940-06-25', (47.2, -1.55), 'A', FR, 'A', 'naval', 'GBR', 'DEU',
  'William James', 'Hermann Göring', None, None,
  'About 190,000 more Allied personnel evacuated from western France',
  'After Dunkirk a further evacuation took Allied troops and civilians from ports on the Atlantic coast. It included the sinking of the Lancastria, Britain\'s worst maritime disaster.')
B('RMS Lancastria', '1940-06-17', '1940-06-17', (47.15, -2.33), 'A', FR, 'X', 'air', 'GBR', 'DEU',
  'Rudolph Sharp', '', None, (L(k=[3500, 5800]), None),
  'Troopship sunk by Luftwaffe off Saint-Nazaire',
  'The Cunard liner, overloaded with evacuating troops and civilians, sank in 20 minutes. It remains the largest loss of life in British maritime history.',
  n='Sinking of the Lancastria')
B('Attack on Mers-el-Kébir', '1940-07-03', '1940-07-03', (35.73, -0.69), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR', 'VFR',
  'James Somerville', 'Marcel-Bruno Gensoul', None, (L(k=2), L(k=1297)),
  'Royal Navy shells the French fleet to prevent its use by Germany',
  'Britain attacked its former ally\'s fleet in Algeria, sinking the Bretagne and damaging others. It demonstrated British resolve but embittered Vichy France.')
B('Battle of Dakar', '1940-09-23', '1940-09-25', (14.69, -17.44), 'A', 'West African campaign', 'X', 'amphibious', 'GBR FRA', 'VFR',
  'John Cunningham;Charles de Gaulle', 'Pierre Boisson', None, None,
  'Anglo-Free French attempt to take Dakar repulsed',
  'Operation Menace tried to persuade or force Vichy French West Africa to join de Gaulle. Strong resistance damaged British warships and the operation was abandoned.')
B('Battle of Gabon', '1940-11-08', '1940-11-12', (0.39, 9.45), 'A', 'West African campaign', 'A', 'battle', 'FRA GBR', 'VFR',
  'Philippe Leclerc;Marie-Pierre Kœnig', 'Georges Masson', None, None,
  'Free French take Libreville; French Equatorial Africa rallies to de Gaulle',
  'A small civil war between French forces in central Africa. It secured French Equatorial Africa as a base for Free France.')
B('Adlertag', '1940-08-13', '1940-08-13', (51.0, 0.5), 'G', BB, 'A', 'air', 'GBR', 'DEU',
  'Hugh Dowding;Keith Park', 'Hermann Göring;Albert Kesselring', None, (L(k=3), L(k=[45, 48])),
  'Opening of the main German air assault fails to cripple Fighter Command',
  '"Eagle Day" was meant to destroy the RAF within days. Poor intelligence led to attacks on the wrong airfields, and German losses were heavy.',
  n='Adlertag (Eagle Day)')
B('The Hardest Day', '1940-08-18', '1940-08-18', (51.3, 0.0), 'G', BB, 'I', 'air', 'GBR', 'DEU',
  'Keith Park;Trafford Leigh-Mallory', 'Albert Kesselring;Hugo Sperrle', None, (L(k=10), L(k=94)),
  'Both sides suffer their heaviest losses of the battle',
  'Large raids on Kenley, Biggin Hill and other sector stations caused heavy damage. The Luftwaffe lost so many Ju 87s that it withdrew them from the battle.')
B('Battle of Britain Day', '1940-09-15', '1940-09-15', (51.5, -0.1), 'G', BB, 'A', 'air', 'GBR', 'DEU',
  'Keith Park;Trafford Leigh-Mallory', 'Albert Kesselring', None, (L(k=[14, 16], w=14), L(k=[63, 81], c=[63, 65])),
  'Two massive German raids on London repelled',
  'Fighter Command met two large daylight raids with every available squadron. Two days later Hitler postponed the invasion of Britain indefinitely.', turn=True)
B('Convoy HX 84', '1940-11-05', '1940-11-05', (52.8, -32.2), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'Edward Fegen', 'Theodor Krancke', None, (L(k=206), None),
  'Admiral Scheer sinks Jervis Bay and five merchant ships; most of the convoy escapes',
  'The armed merchant cruiser Jervis Bay sacrificed itself against the pocket battleship Admiral Scheer. Its fight let 32 of 37 ships scatter and escape.')
B('Convoy HX 72', '1940-09-20', '1940-09-22', (55.0, -22.0), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'Unknown', 'Otto Kretschmer;Joachim Schepke;Günther Prien', None, None,
  'U-boat wolf pack sinks 11 ships',
  'One of the first wolf-pack attacks of the "Happy Time". Surfaced U-boats attacked at night when escorts were scarce.')
B('Convoy OB 293', '1941-03-02', '1941-03-08', (60.0, -20.0), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'James Rowland', 'Günther Prien;Otto Kretschmer', None, (None, L(k=45)),
  'Escorts sink U-47 and U-70 and damage U-99 and U-A',
  'U-47 under Günther Prien, the ace who had sunk HMS Royal Oak, was lost with all hands. Along with the loss of Kretschmer and Schepke days later, it ended the first "Happy Time".')
B('Convoy HX 112', '1941-03-15', '1941-03-17', (61.0, -12.0), 'A', BA, 'A', 'naval', 'GBR', 'DEU',
  'Donald Macintyre', 'Otto Kretschmer;Joachim Schepke', None, None,
  'U-99 and U-100 lost; Kretschmer captured, Schepke killed',
  'HMS Walker and Vanoc sank two leading aces\' U-boats in one night. U-100 was the first U-boat located by ship-borne radar.')
B('Operation Claymore', '1941-03-04', '1941-03-04', (68.2, 14.5), 'W', NOR, 'A', 'amphibious', 'GBR NOR', 'DEU',
  'Charles Haydon', '', (500, None), (None, L(c=228)),
  'Commandos destroy fish-oil plants in the Lofoten Islands',
  'The first large British commando raid. It captured Enigma rotor wheels and codebooks from the trawler Krebs, helping Bletchley Park read naval Enigma.')
B('Operation Anklet', '1941-12-26', '1941-12-27', (68.1, 13.6), 'W', NOR, 'A', 'amphibious', 'GBR NOR', 'DEU',
  'L. E. H. Hamilton', '', (300, None), None,
  'Second Lofoten raid; islands briefly occupied',
  'A diversionary raid timed with the Vaagso operation. It drew German attention to Norway, where Hitler kept large garrisons for the rest of the war.')
B('Operation Archery', '1941-12-27', '1941-12-27', (61.94, 5.11), 'W', NOR, 'A', 'amphibious', 'GBR NOR', 'DEU',
  'John Durnford-Slater;Joseph Haydon', '', (570, None), (L(k=22, w=57), L(k=150, c=98)),
  'Commandos raid Vågsøy, destroying installations and shipping',
  'A combined-operations raid with naval and air support on the Norwegian coast. It persuaded Hitler to reinforce Norway with 30,000 more troops.',
  n='Vaagso Raid (Operation Archery)')
B('Operation Colossus', '1941-02-10', '1941-02-10', (40.88, 15.6), 'M', 'Italian theatre raids', 'X', 'operation', 'GBR', 'ITA',
  'T. A. G. Pritchard', '', (38, None), (L(c=35), None),
  'First British paratroop raid damages Tragino aqueduct; raiders captured',
  'Britain\'s first airborne operation targeted an aqueduct in southern Italy. Damage was quickly repaired, but lessons shaped later airborne forces.')
B('Raid on Bruneval', '1942-02-27', '1942-02-28', (49.67, 0.16), 'W', 'Combined Operations raids', 'A', 'operation', 'GBR', 'DEU',
  'John Frost', '', (120, None), (L(k=2, w=6, c=6), L(k=5, c=2)),
  'Paratroopers capture components of a Würzburg radar',
  'Operation Biting seized key parts of a German radar set and a technician. Analysis helped Britain develop countermeasures such as Window.', wt='Operation Biting')
B('Operation Josephine B', '1941-06-07', '1941-06-07', (44.85, -0.55), 'W', 'SOE operations', 'A', 'operation', 'GBR FRA', 'DEU',
  'Raymond Cabard', '', (3, None), None,
  'SOE saboteurs destroy transformers at Pessac power station',
  'A tiny SOE team crippled a power station supplying the U-boat base at Bordeaux. It was among the first successful SOE sabotage missions.')
B('Operation Postmaster', '1942-01-14', '1942-01-14', (3.75, 8.78), 'A', BA, 'A', 'operation', 'GBR', 'ITA DEU',
  'Gus March-Phillipps', '', (32, None), None,
  'SOE cuts out Italian and German ships from neutral Fernando Po',
  'Commandos seized three Axis vessels from a Spanish island harbour. The raid became one of the inspirations for Ian Fleming\'s James Bond.')
B('Sinking of HMS Royal Oak', '1939-10-14', '1939-10-14', (58.93, -2.98), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'William Benn', 'Günther Prien', None, (L(k=835), None),
  'U-47 penetrates Scapa Flow and sinks battleship Royal Oak',
  'Prien slipped into the Home Fleet anchorage and torpedoed the battleship. The shock led to the construction of the Churchill Barriers.',
  n='Sinking of HMS Royal Oak', wt='HMS Royal Oak (08)')
B('Sinking of HMS Courageous', '1939-09-17', '1939-09-17', (50.17, -14.75), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'W. T. Makeig-Jones', 'Otto Schuhart', None, (L(k=519), None),
  'U-29 sinks the aircraft carrier Courageous',
  'The first British warship lost in the war. It ended the use of fleet carriers in anti-submarine hunting groups.', wt='HMS Courageous (50)')
B('Sinking of SS Athenia', '1939-09-03', '1939-09-03', (56.7, -14.1), 'A', BA, 'X', 'naval', 'GBR', 'DEU',
  'James Cook', 'Fritz-Julius Lemp', None, (L(k=117), None),
  'U-30 torpedoes a passenger liner on the first day of Britain\'s war',
  'The sinking killed 117 civilians and crew, including Americans. Germany denied responsibility until after the war.', wt='SS Athenia')
B('Sinking of HMS Barham', '1941-11-25', '1941-11-25', (32.57, 26.4), 'M', 'Battle of the Mediterranean', 'X', 'naval', 'GBR', 'DEU',
  'Geoffrey Cooke', 'Hans-Dietrich von Tiesenhausen', None, (L(k=862), None),
  'U-331 sinks the battleship Barham',
  'Barham capsized and exploded within minutes, filmed by a newsreel camera. Britain concealed the loss for months.', wt='HMS Barham (04)')
B('Sinking of HMS Ark Royal', '1941-11-13', '1941-11-14', (36.0, -4.75), 'M', 'Battle of the Mediterranean', 'X', 'naval', 'GBR', 'DEU',
  'Loben Maund', 'Friedrich Guggenberger', None, (L(k=1), None),
  'U-81 torpedoes the carrier, which sinks under tow',
  'Ark Royal had played a key part in sinking Bismarck and supplying Malta. Its loss weakened Force H at a critical moment.', wt='HMS Ark Royal (91)')
B('Raid on Alexandria (1941)', '1941-12-19', '1941-12-19', (31.2, 29.88), 'M', 'Battle of the Mediterranean', 'X', 'naval', 'GBR', 'ITA',
  'Andrew Cunningham', 'Luigi Durand de la Penne', (None, 6), (L(k=8), L(c=6)),
  'Italian frogmen disable battleships Queen Elizabeth and Valiant',
  'Human torpedoes slipped into Alexandria harbour and mined two British battleships. With the losses at sea that winter it left the Mediterranean Fleet without battleships.')
B('Battle of Cape Bon (1941)', '1941-12-13', '1941-12-13', (37.08, 11.05), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR NLD', 'ITA',
  'Graham Stokes', 'Antonino Toscano', None, (None, L(k=[617, 900])),
  'Allied destroyers sink two Italian light cruisers carrying fuel',
  'Four destroyers ambushed the cruisers Alberico da Barbiano and Alberto di Giussano at night. Both sank, carrying deck cargoes of fuel for Libya.')
B('Battle of the Duisburg Convoy', '1941-11-09', '1941-11-09', (37.0, 18.0), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR', 'ITA',
  'William Agnew', 'Bruno Brivonesi', None, None,
  'Force K from Malta destroys an entire Axis convoy',
  'Radar-equipped British cruisers sank all seven merchant ships and a destroyer in a night action. Axis supplies to North Africa fell sharply, aiding Operation Crusader.')
B('Battle of Cape Spada', '1940-07-19', '1940-07-19', (35.7, 23.8), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'AUS GBR', 'ITA',
  'John Collins', 'Ferdinando Casardi', None, (L(k=1), L(k=121, c=555)),
  'HMAS Sydney sinks Italian cruiser Bartolomeo Colleoni',
  'An Australian cruiser and British destroyers caught two Italian cruisers off Crete. The action boosted Allied confidence early in the naval war.')
B('Battle of Cape Passero (1940)', '1940-10-12', '1940-10-12', (36.5, 15.5), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR', 'ITA',
  'Andrew Cunningham', 'Carlo Margottini', None, None,
  'HMS Ajax sinks two Italian torpedo boats and a destroyer',
  'A night action in which radar-less Italian torpedo boats attacked a British cruiser. It showed Royal Navy superiority in night fighting.')
B('Battle of Cape Spartivento', '1940-11-27', '1940-11-27', (38.0, 9.0), 'M', 'Battle of the Mediterranean', 'I', 'naval', 'GBR', 'ITA',
  'James Somerville', 'Inigo Campioni', None, None,
  'Inconclusive clash; British convoy reaches Malta',
  'Force H and the Italian fleet exchanged fire south of Sardinia before both withdrew. Somerville was briefly investigated for not pressing the attack.')
B('Battle of the Tarigo Convoy', '1941-04-16', '1941-04-16', (34.9, 11.5), 'M', 'Battle of the Mediterranean', 'A', 'naval', 'GBR', 'ITA DEU',
  'Philip Mack', 'Pietro de Cristofaro', None, (L(k=[41, 43]), L(k=[350, 1800])),
  'British destroyers wipe out an Axis convoy off Kerkennah',
  'Four British destroyers sank all five merchant ships and three escorting destroyers. Hundreds of Afrika Korps troops and equipment were lost.')
B('Operation Excess', '1941-01-06', '1941-01-11', (37.0, 13.0), 'M', 'Siege of Malta (World War II)', 'X', 'naval', 'GBR', 'DEU ITA',
  'Andrew Cunningham;James Somerville', 'Hans Geisler', None, None,
  'Convoys reach Malta but HMS Illustrious crippled by Stukas',
  'The first appearance of Fliegerkorps X over the Mediterranean. The carrier Illustrious barely survived, marking the arrival of the Luftwaffe in the theatre.')
B('Operation Hats', '1940-08-30', '1940-09-05', (36.0, 18.0), 'M', 'Siege of Malta (World War II)', 'A', 'naval', 'GBR', 'ITA',
  'Andrew Cunningham;James Somerville', 'Inigo Campioni', None, None,
  'Reinforcements including HMS Illustrious reach the Mediterranean Fleet',
  'A complex fleet operation that brought radar-equipped carrier and battleships to Alexandria. The Italian fleet declined battle.')
B('Operation Substance', '1941-07-21', '1941-07-27', (37.5, 10.0), 'M', 'Siege of Malta (World War II)', 'A', 'naval', 'GBR', 'ITA',
  'James Somerville', 'Angelo Iachino', None, None,
  'Convoy delivers supplies to Malta despite air attacks',
  'Six merchant ships reached Malta, though a destroyer was sunk. It sustained the island\'s offensive against Axis supply lines.')
B('Operation Halberd', '1941-09-24', '1941-09-30', (37.5, 9.0), 'M', 'Siege of Malta (World War II)', 'A', 'naval', 'GBR', 'ITA',
  'James Somerville', 'Angelo Iachino', None, None,
  'Eight of nine merchantmen reach Malta',
  'A heavily escorted convoy brought enough supplies to last Malta into 1942. HMS Nelson was torpedoed by an Italian aircraft.')
B('First Battle of Sirte', '1941-12-17', '1941-12-17', (32.5, 18.5), 'M', 'Battle of the Mediterranean', 'I', 'naval', 'GBR', 'ITA',
  'Philip Vian', 'Angelo Iachino', None, None,
  'Brief inconclusive fleet clash while both sides\' convoys pass',
  'A short exchange of fire between escorting forces. Both convoys reached their destinations.')
B('Second Battle of Sirte', '1942-03-22', '1942-03-22', (33.5, 17.5), 'M', 'Siege of Malta (World War II)', 'I', 'naval', 'GBR', 'ITA',
  'Philip Vian', 'Angelo Iachino', None, (L(k=39), L(k=[0, 1])),
  'British light cruisers fend off Italian battleship Littorio',
  'Smoke screens and torpedo threats kept a superior Italian force from the Malta convoy. But the convoy was destroyed by air attack afterwards, with little cargo landed.')
B('Operation Harpoon (1942)', '1942-06-12', '1942-06-16', (37.5, 10.5), 'M', 'Siege of Malta (World War II)', 'X', 'naval', 'GBR', 'ITA DEU',
  'Alban Curteis', 'Alberto Da Zara', None, None,
  'Only two of six merchant ships reach Malta',
  'The western half of a two-pronged convoy effort to relieve Malta. Italian cruisers and aircraft sank four merchantmen and two destroyers.')
B('Operation Vigorous', '1942-06-11', '1942-06-16', (33.5, 25.0), 'M', 'Siege of Malta (World War II)', 'X', 'naval', 'GBR AUS', 'ITA DEU',
  'Philip Vian;Henry Harwood', 'Angelo Iachino', None, None,
  'Eastern Malta convoy turns back without reaching the island',
  'Threatened by the Italian fleet and attacked from the air, the convoy from Alexandria gave up. Malta\'s supply crisis deepened until Pedestal in August.')
B('Battle of Sidi Barrani', '1940-12-10', '1940-12-11', (31.61, 25.93), 'M', 'Western Desert campaign', 'A', 'battle', 'GBR IND', 'ITA',
  'Richard O\'Connor', 'Pietro Maletti', None, (L(k=624), L(c=38300)),
  'Opening of Compass: Italian camps overrun, 38,000 captured',
  'British and Indian forces outflanked the fortified Italian camps. General Maletti was killed and the Italian Tenth Army began to collapse.')
B('Capture of Tobruk', '1941-01-21', '1941-01-22', (32.08, 23.96), 'M', 'Western Desert campaign', 'A', 'battle', 'AUS GBR', 'ITA',
  'Iven Mackay', 'Petassi Manella', None, (L(k=49, w=306), L(c=25000)),
  'Australian 6th Division captures Tobruk',
  'Tobruk\'s fall gave the British a deep-water port in Libya. The same fortifications were later used in its long siege.', wt='British capture of Tobruk')
B('Italian invasion of Egypt', '1940-09-09', '1940-09-16', (31.6, 25.9), 'M', 'Western Desert campaign', 'X', 'operation', 'GBR', 'ITA',
  'Richard O\'Connor', 'Rodolfo Graziani', None, (L(k=40), L(k=120, w=410)),
  'Italian Tenth Army advances to Sidi Barrani and halts',
  'Italy advanced about 100 km into Egypt before digging in. The pause gave the British time to plan Operation Compass.')
B('Operation Brevity', '1941-05-15', '1941-05-16', (31.56, 25.15), 'M', 'Western Desert campaign', 'X', 'operation', 'GBR', 'DEU ITA',
  'William Gott', 'Erwin Rommel', None, None,
  'Brief British gains at Halfaya Pass reversed',
  'A limited offensive to weaken Rommel on the Egyptian frontier. Halfaya Pass was lost again within days.')
B('Operation Battleaxe', '1941-06-15', '1941-06-17', (31.56, 25.15), 'M', 'Western Desert campaign', 'X', 'operation', 'GBR IND', 'DEU ITA',
  'Noel Beresford-Peirse;Archibald Wavell', 'Erwin Rommel', None, (L(k=122, w=588, m=259), L(k=93, w=350, m=235)),
  'British offensive to relieve Tobruk fails; Wavell replaced',
  'German 88 mm guns destroyed British tanks at Halfaya and Hafid Ridge. Churchill replaced Wavell with Auchinleck after the defeat.',
  tanksA=190, tanksX=170)
B('Battle of Sidi Rezegh', '1941-11-21', '1941-11-23', (31.95, 24.3), 'M', 'Western Desert campaign', 'X', 'battle', 'GBR NZL ZAF', 'DEU ITA',
  'Alan Cunningham;Willoughby Norrie', 'Erwin Rommel;Ludwig Crüwell', None, None,
  'Afrika Korps destroys much of British armour and a South African brigade',
  'The central tank battle of Operation Crusader. Despite heavy British losses, Rommel\'s "dash to the wire" afterwards left him overextended.')
B('Battle of Bir el Gubi', '1941-11-19', '1941-12-07', (31.68, 23.68), 'M', 'Western Desert campaign', 'X', 'battle', 'GBR IND', 'ITA',
  'Willoughby Norrie', 'Mario Balotta', None, None,
  'Italian Ariete Division repulses British armour',
  'The Ariete armoured division beat off 22nd Armoured Brigade. It was a rare Italian armoured success in the desert war.')
B('Siege of Giarabub', '1940-12-25', '1941-03-21', (29.74, 24.52), 'M', 'Western Desert campaign', 'A', 'siege', 'AUS GBR', 'ITA',
  'George Wootten', 'Salvatore Castagna', None, (L(k=17, w=77), L(k=250, c=1300)),
  'Australians capture the isolated Italian oasis fortress',
  'The Italian garrison held out for over three months after the coast was lost. Its stand was celebrated in Italian propaganda.')
B('Capture of Kufra', '1941-01-31', '1941-03-01', (24.2, 23.3), 'M', 'Western Desert campaign', 'A', 'siege', 'FRA', 'ITA',
  'Philippe Leclerc', 'Lorenzo Colonna', (426, 430), (L(k=4, w=21), L(k=3, w=4, c=282)),
  'Free French column captures Kufra oasis fort',
  'Leclerc\'s small force crossed the Sahara from Chad to seize the Italian fort. His troops swore to fight until the French flag flew over Strasbourg.')
B('Battle of Gondar', '1941-11-13', '1941-11-27', (12.6, 37.47), 'M', 'East African campaign (World War II)', 'A', 'battle', 'GBR IND', 'ITA',
  'Charles Fowkes', 'Guglielmo Nasi', None, (L(k=[500, 2000]), L(k=4000, c=23500)),
  'Last Italian stronghold in East Africa surrenders',
  'Gondar\'s fall ended Italian resistance in East Africa. Ethiopia regained independence, the first country liberated from the Axis.')
B('Battle of Amba Alagi (1941)', '1941-05-04', '1941-05-19', (12.97, 39.55), 'M', 'East African campaign (World War II)', 'A', 'siege', 'GBR IND ZAF', 'ITA',
  'Mosley Mayne;Dan Pienaar', 'Prince Amedeo, Duke of Aosta', None, (None, L(c=[5000, 7000])),
  'Duke of Aosta surrenders with honours of war',
  'The Viceroy of Italian East Africa was besieged in a mountain stronghold. His surrender marked the effective end of Mussolini\'s East African empire.')
B('Battle of Culqualber', '1941-08-06', '1941-11-21', (12.36, 37.67), 'M', 'East African campaign (World War II)', 'A', 'siege', 'GBR', 'ITA',
  'Charles Fowkes', 'Augusto Ugolini', None, None,
  'Italian carabinieri position falls after three months',
  'A battalion of Carabinieri defended a pass near Gondar in a prolonged siege. Their resistance earned the unit Italy\'s highest military honour.')
B('Italian conquest of British Somaliland', '1940-08-03', '1940-08-19', (9.56, 44.06), 'M', 'East African campaign (World War II)', 'X', 'operation', 'GBR IND', 'ITA',
  'Arthur Reginald Chater;Alfred Godwin-Austen', 'Guglielmo Nasi', (4507, 24000), (L(k=50, w=105, m=120), L(k=465, w=1530)),
  'British evacuate Berbera after Battle of Tug Argan',
  'The only Italian conquest of British territory in the war. It was reversed in March 1941.')
B('Operation Appearance', '1941-03-16', '1941-03-16', (10.44, 45.02), 'M', 'East African campaign (World War II)', 'A', 'amphibious', 'GBR IND', 'ITA',
  'Arthur Reginald Chater', '', None, None,
  'British retake Berbera from the sea',
  'An amphibious landing from Aden recaptured British Somaliland. It reopened a supply route to the advance into Ethiopia.')
B('East African campaign (World War II)', '1940-06-10', '1941-11-27', (9.0, 38.75), 'M', 'East African campaign (World War II)', 'A', 'operation', 'GBR IND ZAF BEL', 'ITA',
  'Archibald Wavell;William Platt;Alan Cunningham', 'Prince Amedeo, Duke of Aosta', (None, 250000), None,
  'Italian East Africa conquered',
  'Commonwealth forces with Ethiopian patriots destroyed Italy\'s East African empire. Haile Selassie returned to Addis Ababa in May 1941.')
B('Battle of Habbaniya', '1941-04-30', '1941-05-06', (33.37, 43.57), 'M', 'Anglo-Iraqi War', 'A', 'siege', 'GBR', 'IRQ',
  'Harry George Smart', 'Rashid Ali al-Gaylani', None, None,
  'RAF training base breaks Iraqi siege',
  'Improvised RAF squadrons attacked the Iraqi troops surrounding their base. The breakout turned the Anglo-Iraqi War in Britain\'s favour.')
B('Battle of Damascus (1941)', '1941-06-18', '1941-06-21', (33.51, 36.29), 'M', 'Syria–Lebanon campaign', 'A', 'battle', 'GBR AUS IND FRA', 'VFR',
  'John Lavarack;Paul Legentilhomme', 'Henri Dentz', None, None,
  'Allied forces occupy Damascus',
  'Indian, Australian and Free French troops took the Syrian capital. Frenchmen fighting Frenchmen made it one of the war\'s most bitter small campaigns.')
B('Battle of the Litani River', '1941-06-09', '1941-06-09', (33.33, 35.25), 'M', 'Syria–Lebanon campaign', 'A', 'battle', 'AUS GBR', 'VFR',
  'John Lavarack', 'Henri Dentz', None, None,
  'Australians and commandos force the Litani crossing',
  'No. 11 Commando landed behind Vichy positions as the Australian 7th Division crossed the river. Moshe Dayan lost his eye in the preliminary operations.')
