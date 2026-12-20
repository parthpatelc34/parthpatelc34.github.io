"""Famous WW2 photographs: Wikipedia article whose lead image is the photo, theatre code (core.js TH), year.
fetch_society.py resolves each to its Commons file, thumbnail, date, description, author and licence."""
PHOTOS = [
 # Europe, west
 ("Invasion of Poland", "H", 1939), ("Battle of Westerplatte", "H", 1939), ("Siege of Warsaw (1939)", "H", 1939),
 ("Dunkirk evacuation", "W", 1940), ("Battle of France", "W", 1940), ("Fall of Paris", "W", 1940),
 ("Battle of Britain", "G", 1940), ("The Blitz", "G", 1940), ("St Paul's Survives", "G", 1940), ("Coventry Blitz", "G", 1940),
 ("Rotterdam Blitz", "G", 1940), ("Normandy landings", "W", 1944), ("Into the Jaws of Death", "W", 1944),
 ("Omaha Beach", "W", 1944), ("Liberation of Paris", "W", 1944), ("Operation Market Garden", "W", 1944),
 ("Battle of the Bulge", "W", 1944), ("Malmedy massacre", "W", 1944), ("Siege of Bastogne", "W", 1944),
 ("Battle of Hürtgen Forest", "W", 1944), ("Ludendorff Bridge", "W", 1945), ("Operation Plunder", "W", 1945),
 ("Elbe Day", "W", 1945), ("Bombing of Dresden in World War II", "G", 1945), ("Bombing of Hamburg in World War II", "G", 1943),
 ("Operation Chastise", "G", 1943), ("Schweinfurt–Regensburg mission", "G", 1943), ("Memphis Belle (aircraft)", "G", 1943),
 ("Victory in Europe Day", "W", 1945), ("German Instrument of Surrender", "W", 1945), ("Liberation of Bergen-Belsen concentration camp", "W", 1945),
 ("Dachau liberation", "W", 1945), ("Buchenwald concentration camp", "W", 1945),
 # East
 ("Operation Barbarossa", "E", 1941), ("Battle of Moscow", "E", 1941), ("Siege of Leningrad", "E", 1942), ("Road of Life", "E", 1942),
 ("Battle of Stalingrad", "E", 1942), ("Battle of Kursk", "E", 1943), ("Battle of Prokhorovka", "E", 1943), ("Operation Bagration", "E", 1944),
 ("Warsaw Uprising", "E", 1944), ("Raising a Flag over the Reichstag", "E", 1945), ("Battle of Berlin", "E", 1945),
 ("Battle of Kiev (1941)", "E", 1941), ("Babi Yar", "E", 1941), ("Moscow Victory Parade of 1945", "E", 1945),
 ("Kombat (photograph)", "E", 1942), ("Battle of Sevastopol (1941–1942)", "E", 1942), ("Siege of Budapest", "E", 1945),
 ("Warsaw Ghetto Uprising", "E", 1943), ("The Warsaw Ghetto Boy", "E", 1943), ("Auschwitz concentration camp", "E", 1945),
 # Mediterranean
 ("Second Battle of El Alamein", "M", 1942), ("Siege of Tobruk", "M", 1941), ("Battle of Crete", "M", 1941), ("Siege of Malta (World War II)", "M", 1942),
 ("Operation Torch", "M", 1942), ("Battle of Kasserine Pass", "M", 1943), ("Allied invasion of Sicily", "M", 1943),
 ("Battle of Monte Cassino", "M", 1944), ("Operation Shingle", "M", 1944), ("Battle of Taranto", "M", 1940), ("Battle of Cape Matapan", "M", 1941),
 ("Operation Pedestal", "M", 1942), ("Death of Benito Mussolini", "M", 1945), ("Battle of Greece", "M", 1941),
 # Atlantic
 ("Battle of the Atlantic", "A", 1942), ("Last battle of the battleship Bismarck", "A", 1941), ("Sinking of the Bismarck", "A", 1941),
 ("Arctic convoys of World War II", "A", 1942), ("Convoy PQ 17", "A", 1942), ("Battle of the River Plate", "A", 1939), ("Laconia incident", "A", 1942),
 # Pacific
 ("Attack on Pearl Harbor", "P", 1941), ("USS Arizona (BB-39)", "P", 1941), ("USS Shaw (DD-373)", "P", 1941), ("Doolittle Raid", "P", 1942),
 ("Battle of the Coral Sea", "P", 1942), ("Battle of Midway", "P", 1942), ("Guadalcanal campaign", "P", 1942), ("Battle of Tarawa", "P", 1943),
 ("Battle of Saipan", "P", 1944), ("Battle of the Philippine Sea", "P", 1944), ("Battle of Leyte Gulf", "P", 1944), ("Battle of Peleliu", "P", 1944),
 ("Raising the Flag on Iwo Jima", "P", 1945), ("Battle of Iwo Jima", "P", 1945), ("Battle of Okinawa", "P", 1945), ("Kamikaze", "P", 1944),
 ("USS Bunker Hill (CV-17)", "P", 1945), ("Japanese battleship Yamato", "P", 1945), ("Bataan Death March", "P", 1942), ("Fall of Corregidor", "P", 1942),
 ("Atomic bombings of Hiroshima and Nagasaki", "P", 1945), ("Nagasaki", "P", 1945), ("Little Boy", "P", 1945), ("Enola Gay", "P", 1945),
 ("Bombing of Tokyo (10 March 1945)", "P", 1945), ("Japanese Instrument of Surrender", "P", 1945), ("Surrender of Japan", "P", 1945),
 ("V-J Day in Times Square", "P", 1945), ("Battle of Makin", "P", 1943), ("Battle of Kwajalein", "P", 1944), ("Battle of Manila (1945)", "P", 1945),
 # China, Burma
 ("Bloody Saturday (photograph)", "C", 1937), ("Battle of Shanghai", "C", 1937), ("Nanjing Massacre", "C", 1937), ("Bombing of Chongqing", "C", 1939),
 ("Battle of Taierzhuang", "C", 1938), ("Hundred Regiments Offensive", "C", 1940), ("Flying Tigers", "C", 1942), ("The Hump", "C", 1943),
 ("Burma Railway", "B", 1943), ("Battle of Kohima", "B", 1944), ("Battle of Imphal", "B", 1944), ("Chindits", "B", 1943), ("Merrill's Marauders", "B", 1944),
 ("Fall of Singapore", "B", 1942), ("Battle of Hong Kong", "B", 1941), ("Sinking of Prince of Wales and Repulse", "B", 1941), ("Ledo Road", "B", 1944),
 # Home fronts and leaders
 ("Tehran Conference", "H", 1943), ("Yalta Conference", "H", 1945), ("Potsdam Conference", "H", 1945), ("Casablanca Conference", "H", 1943),
 ("Atlantic Charter", "H", 1941), ("Rosie the Riveter", "H", 1942), ("Internment of Japanese Americans", "H", 1942), ("Migrant Mother", "H", 1936),
 ("Operation Pied Piper", "H", 1939), ("Munich Agreement", "H", 1938), ("Molotov–Ribbentrop Pact", "H", 1939), ("Nuremberg trials", "H", 1945),
 ("Kindertransport", "H", 1939), ("Women's Land Army", "H", 1943),
]
