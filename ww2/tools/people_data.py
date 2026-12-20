"""Curated key figures. P(wiki title, country, side, role, born, died, battles, bio, fate)."""
PEOPLE = []
def P(t, c, side, role, born, died, battles, bio, fate=None):
    PEOPLE.append(dict(t=t, c=c, side=side, role=role, born=born, died=died, battles=battles, bio=bio, fate=fate))

# ---------------- Germany ----------------
P("Adolf Hitler", "DEU", "X", "Führer and Chancellor of Germany", "1889-04-20", "1945-04-30",
  ["invasion-of-poland", "operation-barbarossa", "battle-of-berlin"],
  "Austrian-born leader of the Nazi Party who became chancellor in 1933 and dictator soon after. He launched the war by invading Poland, took personal command of the army in December 1941, and was the driving force behind the Holocaust.",
  "Suicide in the Berlin Führerbunker, 30 April 1945")
P("Hermann Göring", "DEU", "X", "Reichsmarschall, commander of the Luftwaffe", "1893-01-12", "1946-10-15",
  ["battle-of-britain", "battle-of-stalingrad"],
  "First World War fighter ace and Hitler's designated successor for most of the war. His Luftwaffe failed to defeat the RAF in 1940 and to supply Stalingrad by air in 1942–43.",
  "Sentenced to death at Nuremberg; suicide the night before his execution, 1946")
P("Heinrich Himmler", "DEU", "X", "Reichsführer-SS, chief of German police", "1900-10-07", "1945-05-23", [],
  "Head of the SS, the Gestapo and the concentration camp system, he was a principal architect of the Holocaust. Late in the war he also commanded army groups, and was stripped of his offices after trying to negotiate with the Western Allies.",
  "Suicide in British custody, May 1945")
P("Joseph Goebbels", "DEU", "X", "Reich Minister of Propaganda", "1897-10-29", "1945-05-01", ["battle-of-berlin"],
  "Controlled German press, radio and film from 1933 and proclaimed 'total war' in a famous speech in February 1943. He remained with Hitler in the Berlin bunker to the end.",
  "Suicide with his wife after they killed their six children, Berlin, May 1945")
P("Reinhard Heydrich", "DEU", "X", "Head of the Reich Security Main Office", "1904-03-07", "1942-06-04", ["wannsee-conference"],
  "Himmler's deputy, he organised the Einsatzgruppen and chaired the Wannsee Conference in January 1942 to coordinate the Final Solution. He was also acting Reich Protector of Bohemia and Moravia.",
  "Mortally wounded by Czechoslovak parachutists in Prague, 1942")
P("Adolf Eichmann", "DEU", "X", "SS officer, organiser of deportations", "1906-03-19", "1962-06-01", ["wannsee-conference"],
  "Head of the Gestapo's Jewish affairs office, he organised the transport of millions of Jews to ghettos and death camps, including the deportation of Hungarian Jews in 1944.",
  "Captured in Argentina by Israeli agents; tried and hanged in Israel, 1962")
P("Albert Speer", "DEU", "X", "Minister of Armaments and War Production", "1905-03-19", "1981-09-01", [],
  "Hitler's architect, he became armaments minister in 1942 and greatly increased German output, relying heavily on forced and slave labour.",
  "Sentenced to 20 years at Nuremberg; released 1966")
P("Joachim von Ribbentrop", "DEU", "X", "Foreign Minister", "1893-04-30", "1946-10-16", [],
  "Nazi foreign minister from 1938, he negotiated the Molotov–Ribbentrop Pact with the Soviet Union in August 1939.",
  "Hanged at Nuremberg, 1946")
P("Rudolf Hess", "DEU", "X", "Deputy Führer", "1894-04-26", "1987-08-17", [],
  "Hitler's deputy in the Nazi Party, he flew alone to Scotland in May 1941 in an apparent attempt to negotiate peace and was held prisoner for the rest of the war.",
  "Life imprisonment at Nuremberg; died in Spandau prison, 1987")
P("Martin Bormann", "DEU", "X", "Head of the Party Chancellery, Hitler's secretary", "1900-06-17", "1945-05-02", ["battle-of-berlin"],
  "Controlled access to Hitler and the Nazi Party machinery in the later war years. He fled the bunker on 1–2 May 1945.",
  "Died escaping Berlin; sentenced to death in absentia at Nuremberg")
P("Wilhelm Keitel", "DEU", "X", "Field Marshal, Chief of OKW", "1882-09-22", "1946-10-16", ["german-instrument-of-surrender"],
  "Head of the Armed Forces High Command throughout the war, he signed many criminal orders and the final surrender in Berlin on 8 May 1945.",
  "Hanged at Nuremberg, 1946")
P("Alfred Jodl", "DEU", "X", "Colonel General, OKW Chief of Operations", "1890-05-10", "1946-10-16", ["german-instrument-of-surrender"],
  "Hitler's chief operational planner for most of the war, he signed the unconditional surrender at Reims on 7 May 1945.",
  "Hanged at Nuremberg, 1946")
P("Erwin Rommel", "DEU", "X", "Field Marshal, Afrika Korps and Army Group B", "1891-11-15", "1944-10-14",
  ["battle-of-france", "battle-of-gazala", "second-battle-of-el-alamein", "battle-of-the-kasserine-pass", "battle-of-normandy"],
  "Led the 7th Panzer Division in France in 1940 and won fame as the 'Desert Fox' in North Africa, capturing Tobruk in 1942 before defeat at El Alamein. He commanded the defences of the Atlantic Wall in Normandy in 1944.",
  "Forced to take poison after being linked to the 20 July plot, 1944")
P("Erich von Manstein", "DEU", "X", "Field Marshal, Army Group South", "1887-11-24", "1973-06-09",
  ["battle-of-france", "siege-of-sevastopol-1941-1942", "operation-winter-storm", "third-battle-of-kharkov", "battle-of-kursk"],
  "Devised the Ardennes plan that defeated France in 1940, took Sevastopol in 1942 and stabilised the southern front after Stalingrad by retaking Kharkov. Hitler dismissed him in March 1944.",
  "Convicted of war crimes by a British court, 1949; released 1953")
P("Heinz Guderian", "DEU", "X", "Colonel General, panzer commander, Chief of the General Staff", "1888-06-17", "1954-05-14",
  ["invasion-of-poland", "battle-of-france", "battle-of-kiev-1941", "battle-of-moscow"],
  "The leading theorist of German armoured warfare, his panzer corps crossed the Meuse at Sedan in 1940 and his panzer group led the drive on Moscow in 1941. He was Army Chief of Staff from July 1944 to March 1945.",
  "Held as a POW until 1948; not tried")
P("Gerd von Rundstedt", "DEU", "X", "Field Marshal, Commander-in-Chief West", "1875-12-12", "1953-02-24",
  ["invasion-of-poland", "battle-of-france", "operation-barbarossa", "battle-of-normandy", "battle-of-the-bulge"],
  "Senior German field commander who led army groups in Poland, France and the invasion of the USSR. He was repeatedly dismissed and recalled, and was Commander-in-Chief West during D-Day and the Ardennes offensive.",
  "Held by the British; released on health grounds 1949")
P("Fedor von Bock", "DEU", "X", "Field Marshal, Army Group Centre", "1880-12-03", "1945-05-04",
  ["invasion-of-poland", "battle-of-france", "operation-barbarossa", "battle-of-moscow"],
  "Commanded army groups in Poland and France and led Army Group Centre in the drive on Moscow in 1941. Hitler dismissed him in July 1942 during Case Blue.",
  "Killed by a British fighter strafing his car, May 1945")
P("Wilhelm Ritter von Leeb", "DEU", "X", "Field Marshal, Army Group North", "1876-09-05", "1956-04-29", ["operation-barbarossa", "siege-of-leningrad"],
  "Commanded Army Group North in the advance on Leningrad in 1941 and resigned in January 1942 after Hitler refused his request to withdraw.",
  "Sentenced to time served at the High Command Trial, 1948")
P("Walter Model", "DEU", "X", "Field Marshal, Army Group B", "1891-01-24", "1945-04-21", ["battle-of-kursk", "operation-market-garden", "battle-of-the-bulge", "ruhr-pocket"],
  "Nicknamed 'Hitler's fireman' for restoring collapsing fronts, he led Ninth Army at Kursk and Army Group B against Market Garden and in the Ardennes. His army group was trapped in the Ruhr pocket in April 1945.",
  "Suicide near Duisburg, April 1945")
P("Friedrich Paulus", "DEU", "X", "Field Marshal, Sixth Army", "1890-09-23", "1957-02-01", ["battle-of-stalingrad", "second-battle-of-kharkov"],
  "A staff officer who helped plan Barbarossa, he commanded Sixth Army at Stalingrad and surrendered on 31 January 1943, a day after promotion to field marshal.",
  "Soviet prisoner until 1953; testified at Nuremberg; lived in East Germany")
P("Albert Kesselring", "DEU", "X", "Field Marshal, Commander-in-Chief South", "1885-11-30", "1960-07-16", ["battle-of-britain", "battle-of-monte-cassino", "battle-of-anzio", "gothic-line"],
  "Led air fleets in Poland, France and the Battle of Britain, then commanded the skilful German defence of Italy from 1943 to 1945.",
  "Death sentence for reprisal killings commuted; released 1952")
P("Karl Dönitz", "DEU", "X", "Grand Admiral, U-boat commander, last Reich President", "1891-09-16", "1980-12-24", ["battle-of-the-atlantic"],
  "Commanded the U-boat arm and from 1943 the whole navy. Hitler named him his successor, and he presided over Germany's surrender in May 1945.",
  "Sentenced to 10 years at Nuremberg")
P("Erich Raeder", "DEU", "X", "Grand Admiral, navy commander-in-chief", "1876-04-24", "1960-11-06", ["operation-weserubung", "battle-of-the-barents-sea"],
  "Head of the German navy from 1928, he pressed for the invasion of Norway. He resigned in January 1943 after Hitler raged at the navy's failure in the Barents Sea.",
  "Life imprisonment at Nuremberg; released 1955")
P("Walther von Brauchitsch", "DEU", "X", "Field Marshal, Commander-in-Chief of the Army", "1881-10-04", "1948-10-18", ["invasion-of-poland", "battle-of-france", "battle-of-moscow"],
  "Nominal head of the army during the victories of 1939–41, he was dismissed after the failure before Moscow in December 1941.",
  "Died in British custody awaiting trial, 1948")
P("Franz Halder", "DEU", "X", "Colonel General, Chief of the Army General Staff", "1884-06-30", "1972-04-02", ["operation-barbarossa", "case-blue"],
  "Planned the campaigns of 1939–42 as army chief of staff until Hitler dismissed him in September 1942. Arrested after the 20 July plot, he survived the camps.",
  "Survived Dachau; later advised the US Army's historical division")
P("Claus von Stauffenberg", "DEU", "X", "Colonel, leader of the 20 July plot", "1907-11-15", "1944-07-21", [],
  "A staff officer badly wounded in Tunisia, he planted the briefcase bomb at the Wolf's Lair on 20 July 1944 in an attempt to kill Hitler and overthrow the regime.",
  "Executed by firing squad in Berlin the same night")
P("Hans-Ulrich Rudel", "DEU", "X", "Colonel, Stuka pilot", "1916-07-02", "1982-12-18", ["operation-barbarossa", "battle-of-kursk"],
  "The most decorated German serviceman of the war, credited with destroying over 500 tanks and sinking the battleship Marat in Stuka dive bombers.",
  "Surrendered to US forces 1945; unrepentant Nazi in postwar exile")
P("Günther Prien", "DEU", "X", "U-boat commander, U-47", "1908-01-16", "1941-03-07", ["battle-of-the-atlantic"],
  "Sank the battleship Royal Oak inside Scapa Flow in October 1939 and became a leading U-boat ace of the 'happy time'.",
  "Lost with U-47 in the North Atlantic, March 1941")
P("Gotthard Heinrici", "DEU", "X", "Colonel General, Army Group Vistula", "1886-12-25", "1971-12-13", ["battle-of-the-seelow-heights", "battle-of-berlin"],
  "A defensive specialist who commanded Army Group Vistula and held the Seelow Heights against Zhukov for three days in April 1945.",
  "Prisoner of war until 1948")
P("Hans von Luck", "DEU", "X", "Colonel, panzer officer", "1911-07-15", "1997-05-01", ["battle-of-france", "operation-goodwood"],
  "A panzer officer who served under Rommel in France and Africa and fought east of Caen in Normandy in 1944.",
  "Soviet prisoner until 1950")
P("Sepp Dietrich", "DEU", "X", "SS-Oberst-Gruppenführer, Sixth Panzer Army", "1892-05-28", "1966-04-21", ["battle-of-the-bulge", "battle-for-caen", "operation-spring-awakening"],
  "Commander of Hitler's bodyguard unit, the Leibstandarte, who led the main armoured thrust of the Ardennes offensive.",
  "Convicted for the Malmedy massacre; released 1955")

# ---------------- Italy ----------------
P("Benito Mussolini", "ITA", "X", "Duce, Prime Minister of Italy", "1883-07-29", "1945-04-28", ["italian-invasion-of-france", "allied-invasion-of-sicily"],
  "Founder of Fascism and dictator of Italy from 1922, he took Italy into the war in June 1940. Deposed in July 1943, he was rescued by the Germans and headed a puppet republic in the north.",
  "Shot by Italian partisans near Lake Como, April 1945")
P("Galeazzo Ciano", "ITA", "X", "Foreign Minister", "1903-03-18", "1944-01-11", [],
  "Mussolini's son-in-law and foreign minister from 1936 to 1943, whose diaries are a key source. He voted against Mussolini at the Grand Council in July 1943.",
  "Executed for treason by the Fascist Social Republic, 1944")
P("Pietro Badoglio", "ITA", "X", "Marshal, Prime Minister 1943–44", "1871-09-28", "1956-11-01", ["armistice-of-cassibile"],
  "Chief of staff during the failed invasion of Greece, he replaced Mussolini as prime minister in July 1943 and concluded the armistice with the Allies.",
  "Died in Italy, never tried")
P("Rodolfo Graziani", "ITA", "X", "Marshal, commander in Libya", "1882-08-11", "1955-01-11", ["italian-invasion-of-egypt", "operation-compass"],
  "Led the invasion of Egypt in 1940 and was routed by Operation Compass. Later he was defence minister of Mussolini's Social Republic.",
  "Sentenced to 19 years in 1950; released after months")
P("Italo Balbo", "ITA", "X", "Air Marshal, Governor of Libya", "1896-06-06", "1940-06-28", [],
  "Fascist leader and pioneering aviator who governed Libya.",
  "Shot down by mistake by Italian anti-aircraft fire over Tobruk, June 1940")
P("Victor Emmanuel III", "ITA", "X", "King of Italy", "1869-11-11", "1947-12-28", ["armistice-of-cassibile"],
  "King since 1900, he appointed Mussolini in 1922 and dismissed and arrested him in July 1943 before fleeing Rome.",
  "Abdicated May 1946; died in exile in Egypt")
P("Ettore Bastico", "ITA", "X", "Marshal, Commander-in-Chief North Africa", "1876-04-09", "1972-12-02", ["operation-crusader", "battle-of-gazala"],
  "Nominal superior of Rommel in Libya from 1941 to 1943.", None)
P("Giovanni Messe", "ITA", "X", "Marshal, First Italian Army", "1883-12-10", "1968-12-18", ["tunisian-campaign"],
  "Led the Italian corps in Russia in 1941–42 and the First Army in Tunisia, surrendering in May 1943 shortly after being made marshal.", None)

# ---------------- Japan ----------------
P("Hirohito", "JPN", "X", "Emperor of Japan", "1901-04-29", "1989-01-07", ["surrender-of-japan"],
  "Reigned as the Shōwa Emperor from 1926. He sanctioned the war, and in August 1945 his intervention broke the deadlock in favour of surrender, which he announced by radio.",
  "Not tried; remained emperor under the 1947 constitution")
P("Hideki Tojo", "JPN", "X", "General, Prime Minister 1941–44", "1884-12-30", "1948-12-23", ["attack-on-pearl-harbor"],
  "Army minister and then prime minister from October 1941, he led Japan into war with the US and Britain. He resigned after the fall of Saipan in July 1944.",
  "Hanged after the Tokyo war crimes trial, 1948")
P("Fumimaro Konoe", "JPN", "X", "Prime Minister 1937–39, 1940–41", "1891-10-12", "1945-12-16", ["marco-polo-bridge-incident"],
  "Prime minister when the war with China began in 1937, he signed the Tripartite Pact in 1940 and resigned in October 1941.",
  "Suicide before arrest as a war crimes suspect, 1945")
P("Isoroku Yamamoto", "JPN", "X", "Admiral, Commander-in-Chief Combined Fleet", "1884-04-04", "1943-04-18", ["attack-on-pearl-harbor", "battle-of-midway", "guadalcanal-campaign"],
  "Planned the attack on Pearl Harbor despite doubting Japan could win a long war with the United States. His Midway plan ended in disaster.",
  "Shot down by US fighters over Bougainville after his itinerary was decrypted, 1943")
P("Chuichi Nagumo", "JPN", "X", "Vice Admiral, First Air Fleet", "1887-03-25", "1944-07-06", ["attack-on-pearl-harbor", "indian-ocean-raid", "battle-of-midway", "battle-of-saipan"],
  "Commanded the carrier striking force at Pearl Harbor and lost all four of his carriers at Midway.",
  "Suicide on Saipan, 1944")
P("Tomoyuki Yamashita", "JPN", "X", "General, 25th Army and 14th Area Army", "1885-11-08", "1946-02-23", ["malayan-campaign", "battle-of-singapore", "battle-of-luzon"],
  "Known as the 'Tiger of Malaya' after conquering Malaya and Singapore in 1942. He defended Luzon in 1944–45.",
  "Hanged after a US military tribunal, 1946")
P("Masaharu Homma", "JPN", "X", "Lieutenant General, 14th Army", "1887-11-27", "1946-04-03", ["philippines-campaign-1941-1942", "battle-of-bataan"],
  "Led the invasion of the Philippines in 1941–42.",
  "Executed for the Bataan Death March, 1946")
P("Tadamichi Kuribayashi", "JPN", "X", "General, commander on Iwo Jima", "1891-07-07", "1945-03-26", ["battle-of-iwo-jima"],
  "Abandoned beach defence and fortified Iwo Jima with tunnels and bunkers, inflicting more casualties than his garrison suffered.",
  "Killed in the final days on Iwo Jima, 1945")
P("Mitsuru Ushijima", "JPN", "X", "Lieutenant General, 32nd Army", "1887-07-31", "1945-06-22", ["battle-of-okinawa"],
  "Conducted the prolonged defence of Okinawa from the Shuri line.",
  "Suicide on Okinawa, June 1945")
P("Takeo Kurita", "JPN", "X", "Vice Admiral, Centre Force", "1889-04-28", "1977-12-19", ["battle-of-leyte-gulf", "battle-of-midway"],
  "Led the main battleship force at Leyte Gulf and controversially turned back off Samar with the US landing fleet in reach.", None)
P("Jisaburō Ozawa", "JPN", "X", "Vice Admiral, Mobile Fleet", "1886-10-02", "1966-11-09", ["battle-of-the-philippine-sea", "battle-of-leyte-gulf"],
  "Commanded Japan's carriers at the Philippine Sea and the decoy Northern Force at Leyte Gulf.", None)
P("Hisaichi Terauchi", "JPN", "X", "Field Marshal, Southern Expeditionary Army", "1879-08-08", "1946-06-12", ["malayan-campaign", "dutch-east-indies-campaign"],
  "Commanded all Japanese armies in South-East Asia from 1941.",
  "Died in British custody in Malaya, 1946")
P("Renya Mutaguchi", "JPN", "X", "Lieutenant General, 15th Army", "1888-10-07", "1966-08-02", ["battle-of-imphal", "battle-of-kohima"],
  "Launched the 1944 U-Go offensive into India, which ended in Japan's worst land defeat to that date.", None)
P("Iwane Matsui", "JPN", "X", "General, Central China Area Army", "1878-07-27", "1948-12-23", ["battle-of-shanghai", "battle-of-nanking"],
  "Commanded Japanese forces at Shanghai and Nanjing in 1937.",
  "Hanged after the Tokyo trial for failing to prevent the Nanjing Massacre, 1948")
P("Kantarō Suzuki", "JPN", "X", "Admiral, Prime Minister 1945", "1868-01-18", "1948-04-17", ["surrender-of-japan"],
  "Became prime minister in April 1945 and led the government that accepted surrender in August.", None)
P("Shigenori Tōgō", "JPN", "X", "Foreign Minister", "1882-12-10", "1950-07-23", ["surrender-of-japan"],
  "Foreign minister in 1941 and again in 1945, when he pressed for acceptance of the Potsdam Declaration.",
  "Sentenced to 20 years at the Tokyo trial; died in prison 1950")
P("Korechika Anami", "JPN", "X", "General, War Minister 1945", "1887-02-21", "1945-08-15", ["surrender-of-japan"],
  "Opposed unconditional surrender in the final cabinet debates.",
  "Suicide on the morning of 15 August 1945")
P("Mitsuo Fuchida", "JPN", "X", "Commander, naval aviator", "1902-12-03", "1976-05-30", ["attack-on-pearl-harbor", "bombing-of-darwin", "battle-of-midway"],
  "Led the first wave of the attack on Pearl Harbor and the raid on Darwin.",
  "Became a Christian evangelist after the war")
P("Saburō Sakai", "JPN", "X", "Naval fighter ace", "1916-08-25", "2000-09-22", ["guadalcanal-campaign", "battle-of-iwo-jima"],
  "One of Japan's leading Zero fighter aces, badly wounded over Guadalcanal in 1942.", None)

# ---------------- Other Axis ----------------
P("Ion Antonescu", "ROU", "X", "Marshal, Conducător of Romania", "1882-06-14", "1946-06-01", ["siege-of-odessa-1941", "battle-of-stalingrad"],
  "Military dictator of Romania from 1940, he joined the invasion of the USSR. His regime killed hundreds of thousands of Jews and Roma.",
  "Overthrown in August 1944; executed 1946")
P("Miklós Horthy", "HUN", "X", "Regent of Hungary", "1868-06-18", "1957-02-09", [],
  "Ruled Hungary from 1920 and joined the Axis. After he tried to leave the war in October 1944 the Germans deposed him.",
  "Died in exile in Portugal")
P("Carl Gustaf Emil Mannerheim", "FIN", "X", "Marshal, commander-in-chief of Finland", "1867-06-04", "1951-01-27", ["winter-war", "continuation-war"],
  "Led Finland's defence in the Winter War of 1939–40 and the Continuation War alongside Germany. As president from August 1944 he negotiated Finland's exit from the war.",
  "Died in Switzerland, 1951")
P("Ante Pavelić", "HRV", "X", "Poglavnik of the Independent State of Croatia", "1889-07-14", "1959-12-28", [],
  "Leader of the Ustaše, whose puppet state murdered hundreds of thousands of Serbs, Jews and Roma.",
  "Escaped to Argentina; died in Spain after an assassination attempt")
P("Philippe Pétain", "FRA", "X", "Marshal, Chief of the French State (Vichy)", "1856-04-24", "1951-07-23", [],
  "The hero of Verdun in 1916, he requested the armistice in June 1940 and led the collaborationist Vichy regime.",
  "Death sentence commuted to life imprisonment, 1945")
P("Pierre Laval", "FRA", "X", "Vichy Prime Minister", "1883-06-28", "1945-10-15", [],
  "Leading collaborator who headed Vichy's government from 1942 and supplied French labour to Germany.",
  "Executed for treason, 1945")
P("Vidkun Quisling", "NOR", "X", "Minister-President of occupied Norway", "1887-07-18", "1945-10-24", ["operation-weserubung"],
  "Norwegian fascist whose name became a word for traitor.",
  "Executed for treason, 1945")
P("Subhas Chandra Bose", "IND", "X", "Head of the Indian National Army", "1897-01-23", "1945-08-18", ["battle-of-imphal"],
  "Indian nationalist who allied with Germany and Japan and led the Indian National Army against British India.",
  "Died after a plane crash in Taiwan, 1945")
P("Wang Jingwei", "CHN", "X", "Head of the collaborationist Nanjing government", "1883-05-04", "1944-11-10", [],
  "Former Nationalist leader who defected and headed a Japanese puppet government from 1940.",
  "Died in Japan of illness, 1944")

# ---------------- United Kingdom & Commonwealth ----------------
P("Winston Churchill", "GBR", "A", "Prime Minister of the United Kingdom", "1874-11-30", "1965-01-24", ["battle-of-britain", "yalta-conference"],
  "Became prime minister on 10 May 1940 and led Britain's refusal to make peace after the fall of France. His speeches and partnership with Roosevelt shaped the Grand Alliance.",
  "Lost the July 1945 election; prime minister again 1951–55")
P("Neville Chamberlain", "GBR", "A", "Prime Minister 1937–40", "1869-03-18", "1940-11-09", [],
  "Pursued appeasement and signed the Munich Agreement in 1938, then declared war on Germany in September 1939. He resigned after the Norwegian debacle.",
  "Died of cancer, November 1940")
P("George VI", "GBR", "A", "King of the United Kingdom", "1895-12-14", "1952-02-06", ["the-blitz"],
  "Remained in London during the Blitz with Queen Elizabeth, becoming a symbol of national resistance.", None)
P("Alan Brooke, 1st Viscount Alanbrooke", "GBR", "A", "Field Marshal, Chief of the Imperial General Staff", "1883-07-23", "1963-06-17", ["dunkirk-evacuation"],
  "Commanded a corps in France in 1940 and as CIGS from December 1941 was Churchill's principal military adviser and Britain's chief strategist.", None)
P("Bernard Montgomery", "GBR", "A", "Field Marshal, Eighth Army and 21st Army Group", "1887-11-17", "1976-03-24",
  ["second-battle-of-el-alamein", "allied-invasion-of-sicily", "operation-overlord", "operation-market-garden", "operation-plunder"],
  "Won the decisive victory at El Alamein in 1942, then commanded Allied ground forces in Normandy. He accepted the German surrender in north-west Europe at Lüneburg Heath in May 1945.", None)
P("Harold Alexander", "GBR", "A", "Field Marshal, Commander-in-Chief Middle East and Italy", "1891-12-10", "1969-06-16", ["dunkirk-evacuation", "tunisian-campaign", "battle-of-monte-cassino"],
  "Commanded the last troops out of Dunkirk and the retreat from Burma, then directed the campaigns in Tunisia, Sicily and Italy.", None)
P("Archibald Wavell", "GBR", "A", "Field Marshal, Commander-in-Chief Middle East and India", "1883-05-05", "1950-05-24", ["operation-compass", "battle-of-singapore"],
  "Directed Operation Compass and the East African campaign, then led the ill-fated ABDA command in 1942. He became Viceroy of India in 1943.", None)
P("Claude Auchinleck", "GBR", "A", "General, Commander-in-Chief Middle East", "1884-06-21", "1981-03-23", ["operation-crusader", "first-battle-of-el-alamein"],
  "Halted Rommel at the first battle of El Alamein in July 1942 but was replaced weeks later. He later commanded the Indian Army.", None)
P("Richard O'Connor", "GBR", "A", "Lieutenant General, Western Desert Force", "1889-08-21", "1981-06-17", ["operation-compass", "battle-of-beda-fomm", "operation-goodwood"],
  "Destroyed the Italian Tenth Army in 1940–41. Captured in April 1941, he escaped from Italian captivity and led VIII Corps in Normandy.", None)
P("William Slim", "GBR", "A", "Field Marshal, Fourteenth Army", "1891-08-06", "1970-12-14", ["japanese-conquest-of-burma", "battle-of-imphal", "battle-of-kohima", "battle-of-meiktila-and-mandalay"],
  "Led the retreat from Burma in 1942, then rebuilt the 'Forgotten' Fourteenth Army that defeated the Japanese at Imphal and Kohima and reconquered Burma.", None)
P("Hugh Dowding", "GBR", "A", "Air Chief Marshal, Fighter Command", "1882-04-24", "1970-02-15", ["battle-of-britain"],
  "Built the radar-linked air defence system that won the Battle of Britain.", None)
P("Keith Park", "NZL", "A", "Air Vice-Marshal, 11 Group", "1892-06-15", "1975-02-06", ["battle-of-britain", "siege-of-malta-world-war-ii"],
  "New Zealander who commanded the fighter group defending London and south-east England in 1940, and later the air defence of Malta.", None)
P("Arthur Harris", "GBR", "A", "Air Chief Marshal, Bomber Command", "1892-04-13", "1984-04-05", ["bombing-of-hamburg-in-world-war-ii", "bombing-of-dresden"],
  "Led RAF Bomber Command from 1942 and championed area bombing of German cities.", None)
P("Andrew Cunningham", "GBR", "A", "Admiral of the Fleet, Mediterranean Fleet", "1883-01-07", "1963-06-12", ["battle-of-taranto", "battle-of-cape-matapan", "battle-of-crete"],
  "Led the Mediterranean Fleet to victories at Taranto and Cape Matapan and became First Sea Lord in 1943.", None)
P("Bertram Ramsay", "GBR", "A", "Admiral, naval commander of Dynamo and Neptune", "1883-01-20", "1945-01-02", ["dunkirk-evacuation", "normandy-landings"],
  "Organised the Dunkirk evacuation and was naval commander for the D-Day landings.",
  "Killed in an air crash in France, January 1945")
P("Louis Mountbatten", "GBR", "A", "Admiral, Supreme Allied Commander South East Asia", "1900-06-25", "1979-08-27", ["dieppe-raid", "burma-campaign"],
  "Chief of Combined Operations, including the Dieppe Raid, then supreme commander in South-East Asia from 1943.",
  "Last Viceroy of India; killed by the IRA in 1979")
P("Arthur Tedder", "GBR", "A", "Air Chief Marshal, Deputy Supreme Commander", "1890-07-11", "1967-06-03", ["operation-overlord", "operation-torch"],
  "Commanded Allied air forces in the Mediterranean and was Eisenhower's deputy for Overlord.", None)
P("Orde Wingate", "GBR", "A", "Major General, Chindits", "1903-02-26", "1944-03-24", ["operation-longcloth", "operation-thursday"],
  "Led the Chindit long-range penetration raids behind Japanese lines in Burma.",
  "Killed in an air crash in India, March 1944")
P("Arthur Percival", "GBR", "A", "Lieutenant General, Malaya Command", "1887-12-26", "1966-01-31", ["malayan-campaign", "battle-of-singapore"],
  "Surrendered Singapore in February 1942. He attended the Japanese surrender in Tokyo Bay.",
  "Japanese prisoner until 1945")
P("Alan Turing", "GBR", "A", "Codebreaker, Bletchley Park", "1912-06-23", "1954-06-07", ["battle-of-the-atlantic"],
  "Mathematician who designed the Bombe machine and led the breaking of German naval Enigma.", None)
P("Miles Dempsey", "GBR", "A", "General, British Second Army", "1896-12-15", "1969-06-05", ["battle-for-caen", "operation-market-garden", "operation-plunder"],
  "Commanded the British Second Army from D-Day to the end of the war.", None)
P("Roy Urquhart", "GBR", "A", "Major General, 1st Airborne Division", "1901-11-28", "1988-12-13", ["battle-of-arnhem"],
  "Commanded the British airborne troops at Arnhem.", None)
P("John Frost (British Army officer)", "GBR", "A", "Lieutenant Colonel, 2nd Parachute Battalion", "1912-12-31", "1993-05-21", ["battle-of-arnhem", "operation-biting"],
  "Led the battalion that held the north end of the Arnhem road bridge for four days in September 1944.", "Captured at Arnhem")
P("Guy Gibson", "GBR", "A", "Wing Commander, 617 Squadron", "1918-08-12", "1944-09-19", ["operation-chastise"],
  "Led the 'Dambusters' raid on the Ruhr dams in May 1943, earning the Victoria Cross.",
  "Killed on a bombing mission, 1944")
P("John Curtin", "AUS", "A", "Prime Minister of Australia", "1885-01-08", "1945-07-05", ["kokoda-track-campaign"],
  "Led Australia from 1941, turning to the United States for defence after the fall of Singapore.",
  "Died in office, July 1945")
P("Thomas Blamey", "AUS", "A", "Field Marshal, Commander Allied Land Forces", "1884-01-24", "1951-05-27", ["kokoda-track-campaign", "battle-of-greece"],
  "Australia's senior soldier, commanding in Greece in 1941 and in New Guinea.", None)
P("Leslie Morshead", "AUS", "A", "Lieutenant General, 9th Division", "1889-09-18", "1959-09-26", ["siege-of-tobruk", "second-battle-of-el-alamein"],
  "Commanded the 'Rats of Tobruk' during the 1941 siege.", None)
P("Bernard Freyberg", "NZL", "A", "Lieutenant General, 2nd New Zealand Division", "1889-03-21", "1963-07-04", ["battle-of-crete", "battle-of-monte-cassino", "second-battle-of-el-alamein"],
  "Commanded New Zealand's forces and the defence of Crete in 1941.", None)
P("William Lyon Mackenzie King", "CAN", "A", "Prime Minister of Canada", "1874-12-17", "1950-07-22", [],
  "Led Canada through the war, during which it mobilised over a million people from a population of 11 million.", None)
P("Harry Crerar", "CAN", "A", "General, First Canadian Army", "1888-04-28", "1965-04-01", ["battle-of-the-scheldt", "operation-veritable"],
  "Commanded the First Canadian Army in north-west Europe in 1944–45.", None)
P("Guy Simonds", "CAN", "A", "Lieutenant General, II Canadian Corps", "1903-04-23", "1974-05-15", ["falaise-pocket", "battle-of-the-scheldt"],
  "Innovative Canadian corps commander in Normandy and the Scheldt.", None)
P("Jan Smuts", "ZAF", "A", "Prime Minister of South Africa, Field Marshal", "1870-05-24", "1950-09-11", [],
  "Took South Africa into the war in 1939 and served as a close adviser to Churchill.", None)

# ---------------- United States ----------------
P("Franklin D. Roosevelt", "USA", "A", "President of the United States", "1882-01-30", "1945-04-12", ["yalta-conference"],
  "Supported Britain through Lend-Lease before Pearl Harbor, then led the US into war and shaped the Allied coalition and the United Nations.",
  "Died of a cerebral haemorrhage, April 1945")
P("Harry S. Truman", "USA", "A", "President of the United States", "1884-05-08", "1972-12-26", ["atomic-bombings-of-hiroshima-and-nagasaki"],
  "Became president on Roosevelt's death in April 1945, attended the Potsdam Conference and authorised the atomic bombings of Japan.", None)
P("George Marshall", "USA", "A", "General of the Army, Chief of Staff", "1880-12-31", "1959-10-16", ["operation-overlord"],
  "Expanded the US Army from under 200,000 to over 8 million and was the chief architect of Allied victory in Churchill's words.",
  "Secretary of State; Nobel Peace Prize 1953")
P("Dwight D. Eisenhower", "USA", "A", "General of the Army, Supreme Allied Commander", "1890-10-14", "1969-03-28",
  ["operation-torch", "allied-invasion-of-sicily", "operation-overlord", "battle-of-the-bulge"],
  "Commanded the invasions of North Africa, Sicily and Italy, and as Supreme Commander led Overlord and the campaign in north-west Europe.",
  "President of the United States 1953–61")
P("Douglas MacArthur", "USA", "A", "General of the Army, South West Pacific Area", "1880-01-26", "1964-04-05",
  ["philippines-campaign-1941-1942", "new-guinea-campaign", "battle-of-leyte", "battle-of-luzon", "surrender-of-japan"],
  "Commanded in the Philippines in 1941–42 and led the advance through New Guinea and back to the Philippines. He accepted Japan's surrender aboard USS Missouri.",
  "Ran the occupation of Japan; relieved in Korea, 1951")
P("Chester W. Nimitz", "USA", "A", "Fleet Admiral, Pacific Fleet", "1885-02-24", "1966-02-20", ["battle-of-midway", "guadalcanal-campaign", "battle-of-the-philippine-sea", "battle-of-okinawa"],
  "Took command of the Pacific Fleet after Pearl Harbor and directed the central Pacific campaign from Midway to Okinawa.", None)
P("Ernest King", "USA", "A", "Fleet Admiral, Chief of Naval Operations", "1878-11-23", "1956-06-25", ["battle-of-the-atlantic", "guadalcanal-campaign"],
  "Commander-in-Chief of the US Fleet and the navy's top strategist, pressing for the Pacific war.", None)
P("Raymond A. Spruance", "USA", "A", "Admiral, Fifth Fleet", "1886-07-03", "1969-12-13", ["battle-of-midway", "battle-of-the-philippine-sea", "battle-of-iwo-jima", "battle-of-okinawa"],
  "Commanded the carriers that won at Midway and later the Fifth Fleet across the central Pacific.", None)
P("William Halsey Jr.", "USA", "A", "Fleet Admiral, Third Fleet", "1882-10-30", "1959-08-16", ["doolittle-raid", "guadalcanal-campaign", "battle-of-leyte-gulf"],
  "Aggressive carrier commander who led the South Pacific campaign and the Third Fleet at Leyte Gulf.", None)
P("Joseph Rochefort", "USA", "A", "Commander, Station Hypo codebreaker", "1900-05-12", "1976-07-20", ["battle-of-midway"],
  "Led the Pearl Harbor codebreaking unit that identified Midway as Japan's target.", None)
P("George S. Patton", "USA", "A", "General, Third Army", "1885-11-11", "1945-12-21", ["operation-torch", "allied-invasion-of-sicily", "operation-cobra", "battle-of-the-bulge"],
  "Flamboyant armoured commander who led the Seventh Army in Sicily and the Third Army's sweep across France and relief of Bastogne.",
  "Died after a car accident in Germany, December 1945")
P("Omar Bradley", "USA", "A", "General, 12th Army Group", "1893-02-12", "1981-04-08", ["normandy-landings", "operation-cobra", "battle-of-the-bulge"],
  "Led US First Army on D-Day and then the 12th Army Group, the largest American field command in history.", None)
P("Mark W. Clark", "USA", "A", "General, Fifth Army", "1896-05-01", "1984-04-17", ["allied-invasion-of-italy", "battle-of-anzio", "battle-of-monte-cassino"],
  "Led the Fifth Army in Italy and entered Rome in June 1944.", None)
P("Joseph Stilwell", "USA", "A", "General, China-Burma-India theatre", "1883-03-19", "1946-10-12", ["japanese-conquest-of-burma", "battle-of-myitkyina"],
  "'Vinegar Joe' was Chiang Kai-shek's chief of staff and led Chinese troops in Burma until recalled in 1944.", None)
P("Claire Lee Chennault", "USA", "A", "Major General, Flying Tigers and Fourteenth Air Force", "1893-09-06", "1958-07-27", [],
  "Organised the American Volunteer Group, the Flying Tigers, in China and later commanded US air forces there.", None)
P("Henry H. Arnold", "USA", "A", "General of the Army, US Army Air Forces", "1886-06-25", "1950-01-15", [],
  "Commanded the US Army Air Forces as they grew to over two million personnel.", None)
P("Carl Spaatz", "USA", "A", "General, US Strategic Air Forces in Europe", "1891-06-28", "1974-07-14", [],
  "Directed the American strategic bombing of Germany and later of Japan.", None)
P("Curtis LeMay", "USA", "A", "Major General, XXI Bomber Command", "1906-11-15", "1990-10-01", ["bombing-of-tokyo-10-march-1945"],
  "Switched B-29s to low-level night incendiary raids on Japanese cities in 1945.", None)
P("Jimmy Doolittle", "USA", "A", "General, Doolittle Raid and Eighth Air Force", "1896-12-14", "1993-09-27", ["doolittle-raid"],
  "Led the April 1942 carrier-launched bomber raid on Tokyo and later commanded the Eighth Air Force.", None)
P("Matthew Ridgway", "USA", "A", "Major General, 82nd Airborne Division", "1895-03-03", "1993-07-26", ["american-airborne-landings-in-normandy", "operation-varsity"],
  "Commanded the 82nd Airborne in Sicily and Normandy and later the XVIII Airborne Corps.", None)
P("Anthony McAuliffe", "USA", "A", "Brigadier General, 101st Airborne Division", "1898-07-02", "1975-08-11", ["siege-of-bastogne"],
  "Acting commander at Bastogne who answered a German surrender demand with 'Nuts!'.", None)
P("Alexander Vandegrift", "USA", "A", "General, 1st Marine Division", "1887-03-13", "1973-05-08", ["guadalcanal-campaign"],
  "Commanded the Marines on Guadalcanal and won the Medal of Honor.", None)
P("Holland Smith", "USA", "A", "General, V Amphibious Corps", "1882-04-20", "1967-01-12", ["battle-of-saipan", "battle-of-iwo-jima"],
  "Known as the father of US amphibious warfare.", None)
P("Simon Bolivar Buckner Jr.", "USA", "A", "Lieutenant General, Tenth Army", "1886-07-18", "1945-06-18", ["battle-of-okinawa"],
  "Commanded the US Tenth Army on Okinawa.",
  "Killed by Japanese artillery on Okinawa, the highest-ranking US officer killed by enemy fire in the war")
P("Leslie Groves", "USA", "A", "Major General, Manhattan Project", "1896-08-17", "1970-07-13", ["atomic-bombings-of-hiroshima-and-nagasaki"],
  "Directed the Manhattan Project that built the atomic bomb.", None)
P("J. Robert Oppenheimer", "USA", "A", "Director, Los Alamos Laboratory", "1904-04-22", "1967-02-18", ["atomic-bombings-of-hiroshima-and-nagasaki"],
  "Physicist who led the laboratory that designed the first atomic bombs.", None)
P("Paul Tibbets", "USA", "A", "Colonel, pilot of Enola Gay", "1915-02-23", "2007-11-01", ["atomic-bombings-of-hiroshima-and-nagasaki"],
  "Commanded the 509th Composite Group and flew the B-29 that bombed Hiroshima.", None)
P("Audie Murphy", "USA", "A", "Lieutenant, 3rd Infantry Division", "1925-06-20", "1971-05-28", ["operation-dragoon", "colmar-pocket"],
  "One of the most decorated American soldiers of the war, awarded the Medal of Honor near Colmar in 1945.", None)
P("Henry L. Stimson", "USA", "A", "Secretary of War", "1867-09-21", "1950-10-20", ["atomic-bombings-of-hiroshima-and-nagasaki"],
  "Oversaw the US Army's expansion and the Manhattan Project.", None)
P("Lucian Truscott", "USA", "A", "General, VI Corps and Fifth Army", "1895-01-09", "1965-09-12", ["battle-of-anzio", "operation-dragoon"],
  "Took over the Anzio beachhead in 1944 and later commanded the Fifth Army.", None)
P("Courtney Hodges", "USA", "A", "General, First Army", "1887-01-05", "1966-01-16", ["battle-of-hurtgen-forest", "battle-of-the-bulge", "battle-of-remagen"],
  "Commanded US First Army from August 1944 to the end of the war.", None)

# ---------------- Soviet Union ----------------
P("Joseph Stalin", "SUN", "A", "General Secretary, Chairman of the State Defence Committee", "1878-12-18", "1953-03-05", ["battle-of-moscow", "battle-of-stalingrad", "yalta-conference"],
  "Dictator of the Soviet Union, he signed the 1939 pact with Hitler, then led the USSR as supreme commander after the German invasion.",
  "Died in Moscow, 1953")
P("Vyacheslav Molotov", "SUN", "A", "People's Commissar for Foreign Affairs", "1890-03-09", "1986-11-08", ["yalta-conference"],
  "Signed the Molotov–Ribbentrop Pact and announced the German invasion to the Soviet people by radio.", None)
P("Georgy Zhukov", "SUN", "A", "Marshal of the Soviet Union, Deputy Supreme Commander", "1896-12-01", "1974-06-18",
  ["battles-of-khalkhin-gol", "battle-of-moscow", "operation-uranus", "operation-bagration", "vistula-oder-offensive", "battle-of-berlin"],
  "Defeated the Japanese at Khalkhin Gol in 1939, organised the defence of Leningrad and Moscow, helped plan Stalingrad's counter-offensive, and captured Berlin. He accepted Germany's surrender in Berlin.",
  "Sidelined by Stalin after the war; defence minister 1955–57")
P("Aleksandr Vasilevsky", "SUN", "A", "Marshal, Chief of the General Staff", "1895-09-30", "1977-12-05", ["operation-uranus", "operation-bagration", "soviet-invasion-of-manchuria"],
  "Chief of the General Staff from 1942, co-planner of Stalingrad and Bagration, and commander of the invasion of Manchuria.", None)
P("Konstantin Rokossovsky", "SUN", "A", "Marshal, front commander", "1896-12-21", "1968-08-03", ["battle-of-moscow", "operation-ring", "battle-of-kursk", "operation-bagration"],
  "Arrested and tortured in the purges, he was released in 1940 and became one of the best Soviet commanders, forcing the surrender at Stalingrad and leading at Kursk and Bagration.", None)
P("Ivan Konev", "SUN", "A", "Marshal, 1st Ukrainian Front", "1897-12-28", "1973-05-21", ["korsun-cherkassy-pocket", "lvov-sandomierz-offensive", "vistula-oder-offensive", "battle-of-berlin", "prague-offensive"],
  "Led fronts in Ukraine and Poland, and his troops liberated Auschwitz and raced Zhukov's into Berlin.", None)
P("Vasily Chuikov", "SUN", "A", "General, 62nd (8th Guards) Army", "1900-02-12", "1982-03-18", ["battle-of-stalingrad", "battle-of-berlin"],
  "Commanded the defence of Stalingrad's ruins and received the surrender of Berlin's garrison.", None)
P("Nikolai Vatutin", "SUN", "A", "General, Voronezh and 1st Ukrainian Fronts", "1901-12-16", "1944-04-15", ["operation-uranus", "battle-of-kursk", "battle-of-kiev-1943"],
  "Commanded the southern face at Kursk and liberated Kiev.",
  "Mortally wounded by Ukrainian nationalist insurgents, 1944")
P("Semyon Timoshenko", "SUN", "A", "Marshal, People's Commissar of Defence", "1895-02-18", "1970-03-31", ["winter-war", "battle-of-smolensk-1941", "second-battle-of-kharkov"],
  "Broke the Mannerheim Line in 1940 and commanded in 1941–42 until the Kharkov disaster.", None)
P("Kliment Voroshilov", "SUN", "A", "Marshal, Leningrad Front", "1881-02-04", "1969-12-02", ["siege-of-leningrad"],
  "Stalin's crony who failed to hold the approaches to Leningrad in 1941.", None)
P("Lavrentiy Beria", "SUN", "A", "Head of the NKVD", "1899-03-29", "1953-12-23", [],
  "Ran the Soviet secret police, the Gulag and later the atomic bomb project; responsible for the Katyn massacre and deportations of whole peoples.",
  "Executed after Stalin's death, 1953")
P("Nikolai Kuznetsov (admiral)", "SUN", "A", "Admiral, People's Commissar of the Navy", "1904-07-24", "1974-12-06", [],
  "Put the Soviet fleet on alert hours before the German attack in June 1941.", None)
P("Mikhail Kirponos", "SUN", "A", "Colonel General, Southwestern Front", "1892-01-12", "1941-09-20", ["battle-of-brody-1941", "battle-of-kiev-1941"],
  "Commanded the front encircled at Kiev.",
  "Killed attempting to break out of the Kiev pocket")
P("Dmitry Pavlov (general)", "SUN", "A", "General, Western Front", "1897-11-04", "1941-07-22", ["battle-of-bialystok-minsk"],
  "Commander of the front destroyed in the first weeks of Barbarossa.",
  "Shot on Stalin's orders, July 1941")
P("Pavel Rotmistrov", "SUN", "A", "General, 5th Guards Tank Army", "1901-06-23", "1982-04-06", ["battle-of-prokhorovka", "operation-bagration"],
  "Led the tank army that attacked at Prokhorovka.", None)
P("Ivan Chernyakhovsky", "SUN", "A", "General, 3rd Belorussian Front", "1906-06-29", "1945-02-18", ["operation-bagration", "east-prussian-offensive"],
  "The youngest Soviet front commander.",
  "Killed by shellfire in East Prussia, 1945")
P("Andrey Vlasov", "SUN", "X", "Lieutenant General, Russian Liberation Army", "1901-09-14", "1946-08-01", ["battle-of-moscow", "lyuban-offensive-operation"],
  "Captured in 1942, he defected and led a German-sponsored Russian army.",
  "Hanged in Moscow, 1946")
P("Vasily Zaytsev", "SUN", "A", "Sniper, 62nd Army", "1915-03-23", "1991-12-15", ["battle-of-stalingrad"],
  "Famous sniper credited with 225 kills at Stalingrad.", None)
P("Lyudmila Pavlichenko", "SUN", "A", "Sniper", "1916-07-12", "1974-10-10", ["siege-of-odessa-1941", "siege-of-sevastopol-1941-1942"],
  "Credited with 309 kills, among the most successful snipers in history.", None)
P("Ivan Kozhedub", "SUN", "A", "Fighter pilot", "1920-06-08", "1991-08-08", ["battle-of-kursk", "battle-of-berlin"],
  "Top-scoring Allied fighter ace, with 64 victories.", None)
P("Alexander Pokryshkin", "SUN", "A", "Fighter pilot", "1913-03-06", "1985-11-13", ["battle-of-the-caucasus"],
  "Soviet ace with 59 official victories, three times Hero of the Soviet Union.", None)
P("Richard Sorge", "SUN", "A", "Soviet spy in Tokyo", "1895-10-04", "1944-11-07", ["battle-of-moscow"],
  "German journalist in Tokyo who reported that Japan would not attack the USSR in 1941.",
  "Hanged in Tokyo, 1944")

# ---------------- France & occupied Europe ----------------
P("Charles de Gaulle", "FRA", "A", "Leader of Free France", "1890-11-22", "1970-11-09", ["battle-of-france", "liberation-of-paris"],
  "A junior general who refused the armistice in 1940 and led the Free French from London, then headed the provisional government after liberation.",
  "President of France 1959–69")
P("Philippe Leclerc de Hauteclocque", "FRA", "A", "General, 2nd Armoured Division", "1902-11-22", "1947-11-28", ["liberation-of-paris"],
  "Led Free French forces across the Sahara and liberated Paris and Strasbourg.", "Killed in an air crash, 1947")
P("Jean de Lattre de Tassigny", "FRA", "A", "General, French First Army", "1889-02-02", "1952-01-11", ["operation-dragoon", "colmar-pocket"],
  "Led French forces from Provence to the Danube and signed the German surrender for France.", None)
P("Alphonse Juin", "FRA", "A", "General, French Expeditionary Corps in Italy", "1888-12-16", "1967-01-27", ["battle-of-monte-cassino"],
  "His colonial mountain troops broke the Gustav Line in May 1944.", None)
P("Maurice Gamelin", "FRA", "A", "General, Allied commander-in-chief 1939–40", "1872-09-20", "1958-04-18", ["battle-of-france"],
  "Commanded French forces until dismissed during the German breakthrough of May 1940.", None)
P("Jean Moulin", "FRA", "A", "Resistance leader", "1899-06-20", "1943-07-08", [],
  "De Gaulle's envoy who unified the French Resistance.",
  "Died after torture by the Gestapo, 1943")
P("Władysław Sikorski", "POL", "A", "Prime Minister of Poland in exile", "1881-05-20", "1943-07-04", [],
  "Led the Polish government-in-exile and its armed forces.",
  "Killed in an air crash at Gibraltar, 1943")
P("Władysław Anders", "POL", "A", "General, Polish II Corps", "1892-08-11", "1970-05-12", ["battle-of-monte-cassino"],
  "Led Polish soldiers out of Soviet captivity and captured Monte Cassino in May 1944.", "Remained in exile in London")
P("Tadeusz Bór-Komorowski", "POL", "A", "General, Home Army commander", "1895-06-01", "1966-08-24", ["warsaw-uprising"],
  "Commanded the Home Army during the Warsaw Uprising of 1944.", "German prisoner; later exile in London")
P("Stanisław Maczek", "POL", "A", "General, 1st Armoured Division", "1892-03-31", "1994-12-11", ["falaise-pocket", "battle-of-the-scheldt"],
  "His division helped close the Falaise gap and liberated Breda.", None)
P("Witold Pilecki", "POL", "A", "Captain, Home Army", "1901-05-13", "1948-05-25", ["warsaw-uprising"],
  "Volunteered to be imprisoned in Auschwitz to organise resistance and report on it, escaping in 1943.",
  "Executed by Poland's communist regime, 1948")
P("Josip Broz Tito", "YUG", "A", "Marshal, leader of the Yugoslav Partisans", "1892-05-07", "1980-05-04", ["battle-of-the-neretva", "battle-of-the-sutjeska", "belgrade-offensive"],
  "Led the communist Partisans, the largest resistance army in occupied Europe, and liberated much of Yugoslavia with Soviet help.",
  "Ruled Yugoslavia until 1980")
P("Draža Mihailović", "YUG", "A", "General, Chetnik leader", "1893-04-27", "1946-07-17", [],
  "Led the royalist Chetnik resistance, which increasingly collaborated with the Axis against the Partisans.",
  "Executed by the Yugoslav government, 1946")
P("Wilhelmina of the Netherlands", "NLD", "A", "Queen of the Netherlands", "1880-08-31", "1962-11-28", ["battle-of-the-netherlands"],
  "Led Dutch resistance in radio broadcasts from exile in London.", None)
P("Haakon VII", "NOR", "A", "King of Norway", "1872-08-03", "1957-09-21", ["operation-weserubung"],
  "Refused German demands to appoint Quisling and led Norway from exile.", None)
P("Edvard Beneš", "CSK", "A", "President of Czechoslovakia in exile", "1884-05-28", "1948-09-03", [],
  "Led the Czechoslovak government-in-exile and approved the assassination of Heydrich.", None)
P("Ioannis Metaxas", "GRC", "A", "Prime Minister of Greece", "1871-04-12", "1941-01-29", ["greco-italian-war"],
  "Dictator who rejected Italy's ultimatum in October 1940 with the reply remembered as 'Ochi' (No).", "Died in office, January 1941")
P("Raoul Wallenberg", "SWE", "N", "Swedish diplomat in Budapest", "1912-08-04", "1947-07-17", [],
  "Issued protective passports that saved thousands of Hungarian Jews in 1944.",
  "Disappeared in Soviet custody; Moscow said he died in 1947")
P("Oskar Schindler", "DEU", "N", "Industrialist", "1908-04-28", "1974-10-09", [],
  "Nazi Party member who saved about 1,200 Jews by employing them in his factories.", None)
P("Anne Frank", "NLD", "A", "Diarist", "1929-06-12", "1945-02-15", [],
  "German-born Jewish girl whose diary written in hiding in Amsterdam became one of the best-known books of the war. Her death date is uncertain, February or March 1945.",
  "Died of typhus in Bergen-Belsen")
P("Mordechai Anielewicz", "POL", "A", "Commander, Jewish Combat Organisation", "1919-01-01", "1943-05-08", ["warsaw-ghetto-uprising"],
  "Led the Warsaw Ghetto Uprising in April–May 1943. Birth year sometimes given as 1920.",
  "Died in the command bunker at Miła 18")

# ---------------- China & Asia ----------------
P("Chiang Kai-shek", "CHN", "A", "Generalissimo, leader of the Republic of China", "1887-10-31", "1975-04-05", ["battle-of-shanghai", "battle-of-wuhan"],
  "Led Nationalist China through eight years of war with Japan.",
  "Lost the civil war and retreated to Taiwan, 1949")
P("Mao Zedong", "CHN", "A", "Chairman of the Chinese Communist Party", "1893-12-26", "1976-09-09", ["hundred-regiments-offensive"],
  "Led the Communists from Yan'an, expanding their forces and territory during the war.",
  "Founded the People's Republic of China, 1949")
P("Zhu De", "CHN", "A", "Commander-in-chief, Eighth Route Army", "1886-12-01", "1976-07-06", ["hundred-regiments-offensive"],
  "Commanded Communist forces against Japan.", None)
P("Peng Dehuai", "CHN", "A", "Deputy commander, Eighth Route Army", "1898-10-24", "1974-11-29", ["hundred-regiments-offensive"],
  "Directed the Hundred Regiments Offensive of 1940.", None)
P("Li Zongren", "CHN", "A", "General, 5th War Area", "1891-08-13", "1969-01-30", ["battle-of-taierzhuang", "battle-of-xuzhou"],
  "Won the victory at Taierzhuang in 1938.", None)
P("Xue Yue", "CHN", "A", "General, 9th War Area", "1896-12-26", "1998-05-03", ["battle-of-changsha-1939", "battle-of-wuhan"],
  "Defended Changsha against repeated Japanese offensives.", None)
P("Sun Li-jen", "CHN", "A", "General, New 38th Division", "1900-12-08", "1990-11-19", ["battle-of-yenangyaung", "battle-of-myitkyina"],
  "Chinese commander in Burma, trained in the US.", None)
P("Zhang Zizhong", "CHN", "A", "General, 33rd Army Group", "1891-08-11", "1940-05-16", ["battle-of-taierzhuang", "battle-of-zaoyang-yichang"],
  "Highest-ranking Chinese officer killed in the war.", "Killed in action at Zaoyang–Yichang, 1940")
P("Manuel L. Quezon", "PHL", "A", "President of the Philippine Commonwealth", "1878-08-19", "1944-08-01", ["philippines-campaign-1941-1942"],
  "Led the Philippine government-in-exile in the United States.", "Died of tuberculosis, 1944")
P("Ho Chi Minh", "VNM", "A", "Leader of the Viet Minh", "1890-05-19", "1969-09-02", [],
  "Led resistance to the Japanese in Indochina and declared Vietnamese independence on 2 September 1945.", None)
