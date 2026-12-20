"""Tactical (unit-by-unit) data, second set: Sedan 1940, Pearl Harbor, Crete, Moscow, Dieppe,
Kasserine Pass, Tarawa, Anzio, Bagration, Okinawa.
Coordinates approximate; large formations are placed at their headquarters or main axis of effort;
ships and air groups at their reported operating areas."""

SEDAN = dict(
    id="battle-of-sedan-1940", n="Battle of Sedan (Meuse crossing, 1940)",
    box=[4.55, 49.50, 5.20, 49.85], start="1940-05-12T06:00", end="1940-05-15T20:00",
    src="Frieser, The Blitzkrieg Legend (2005); Doughty, The Breaking Point: Sedan and the Fall of France (1990); Guderian, Panzer Leader (1952); Horne, To Lose a Battle (1969)",
    phases=[
        ("1940-05-12T06:00", "Through the Ardennes", "Guderian's XIX Panzer Corps, spearhead of Panzer Group Kleist, emerges from the Ardennes forest after two days of driving through Luxembourg and southern Belgium. The 1st Panzer Division takes Bouillon on the Semois early on 12 May. French light cavalry of the 5th Light Cavalry Division falls back across the Meuse, blowing the bridges at Sedan behind it."),
        ("1940-05-12T19:00", "Sedan reached", "By evening German motorcycle troops enter Sedan on the north bank, which the French have abandoned. Across the river the 55th Infantry Division, a reservist B-series formation of General Grandsard's X Corps, holds bunkers and field works on the Marfée heights. French commanders expect the Germans to need several days to bring up artillery before any crossing."),
        ("1940-05-13T08:00", "The air bombardment", "Instead of waiting for artillery, Guderian relies on the Luftwaffe. From the morning of 13 May and with peak intensity from 15:00, some 1,200 sorties of Stukas and medium bombers pound the French positions around Sedan in a rolling bombardment. Casualties are light, but the noise and the howling dive-bombers break the nerve of the inexperienced French gunners and infantry."),
        ("1940-05-13T16:00", "The crossing", "At 16:00 rubber boats push off. The 1st Rifle Regiment under Hermann Balck crosses at Glaire and Gaulier, with the Grossdeutschland Regiment beside it, assault engineers knocking out bunkers by hand. The 2nd Panzer Division crosses near Donchery and the 10th Panzer Division at Wadelincourt, where only a handful of men of the 86th Rifle Regiment get across at first."),
        ("1940-05-13T23:00", "Panic at Bulson", "Balck's riflemen push on without orders and reach the heights near Chéhéry by midnight, eight kilometres from the river. Behind the French lines a false rumour that German tanks are at Bulson causes the 55th Division's artillery and rear units to flee. The 'Bulson panic' strips the defence of its guns before a single German tank has crossed the Meuse."),
        ("1940-05-14T07:00", "Counterattack at Bulson", "A pontoon bridge at Gaulier is completed in the night and tanks roll across. The long-delayed French counterattack by the 213th Infantry Regiment and the 7th Tank Battalion finally moves off around 07:00 toward the bridgehead, but meets German panzers near Bulson and Chéhéry and is broken up by mid-morning."),
        ("1940-05-14T12:00", "The bridges under air attack", "Allied bombers of the RAF Advanced Air Striking Force and French squadrons attack the Gaulier bridge throughout the day. German flak around the crossing shoots down dozens of aircraft; the Fairey Battle squadrons lose some 40 of 70 aircraft in what becomes the RAF's costliest day of the campaign. The bridge remains intact."),
        ("1940-05-14T17:00", "Guderian turns west", "Guderian decides to swing the 1st and 2nd Panzer Divisions west across the Ardennes Canal toward the Channel, leaving the 10th Panzer Division and the Grossdeutschland Regiment to guard the southern flank. The French 3rd Armoured Division and 3rd Motorised Division assemble for a counterattack, but General Flavigny disperses their tanks in a defensive screen instead."),
        ("1940-05-15T08:00", "Stonne", "On the southern flank, the village of Stonne changes hands repeatedly as French B1 bis tanks of the 3rd Armoured Division fight the Grossdeutschland Regiment and 10th Panzer Division; Captain Billotte's single tank destroys 13 German tanks in the village street. To the west, the 1st Panzer Division forces its way through the French 53rd Division and spahis at La Horgne and Bouvellemont."),
        ("1940-05-15T20:00", "Breakout", "By the evening of 15 May the last French line west of the Meuse has been breached. Balck's exhausted riflemen take Bouvellemont, and the road west lies open. Guderian's panzers will reach the Channel at Abbeville on 20 May, cutting off the Allied armies in Belgium. On 15 May Reynaud tells Churchill by telephone: 'We have been defeated.'"),
    ],
    units=[
        ("xix", "XIX Panzer Corps (headquarters)", "X", "corps", "Heinz Guderian", [
            ("1940-05-12T06:00", 49.790, 5.065), ("1940-05-13T12:00", 49.735, 4.960), ("1940-05-14T12:00", 49.700, 4.930), ("1940-05-15T12:00", 49.660, 4.850)]),
        ("pz1", "1st Panzer Division", "X", "division", "Friedrich Kirchner", [
            ("1940-05-12T06:00", 49.790, 5.065, "engaged"), ("1940-05-12T19:00", 49.715, 4.945), ("1940-05-13T16:00", 49.712, 4.925, "engaged"),
            ("1940-05-14T07:00", 49.640, 4.900, "engaged"), ("1940-05-14T17:00", 49.640, 4.820), ("1940-05-15T20:00", 49.580, 4.715, "engaged")]),
        ("sr1", "1st Rifle Regiment", "X", "regiment", "Hermann Balck", [
            ("1940-05-12T19:00", 49.718, 4.940), ("1940-05-13T16:00", 49.710, 4.922, "engaged"), ("1940-05-13T23:00", 49.645, 4.865, "engaged"),
            ("1940-05-14T17:00", 49.625, 4.800), ("1940-05-15T20:00", 49.577, 4.715, 0.5)]),
        ("gd", "Infantry Regiment Grossdeutschland", "X", "regiment", "Gerhard von Schwerin", [
            ("1940-05-12T19:00", 49.725, 4.950), ("1940-05-13T16:00", 49.708, 4.930, "engaged"), ("1940-05-13T23:00", 49.665, 4.920, "engaged"),
            ("1940-05-14T17:00", 49.600, 4.900), ("1940-05-15T08:00", 49.553, 4.918, "engaged"), ("1940-05-15T20:00", 49.560, 4.915, 0.5)]),
        ("pz2", "2nd Panzer Division", "X", "division", "Rudolf Veiel", [
            ("1940-05-12T06:00", 49.800, 4.990), ("1940-05-13T16:00", 49.705, 4.875, "engaged"), ("1940-05-14T12:00", 49.680, 4.840, "engaged"),
            ("1940-05-14T17:00", 49.650, 4.780), ("1940-05-15T20:00", 49.640, 4.640, "engaged")]),
        ("pz10", "10th Panzer Division", "X", "division", "Ferdinand Schaal", [
            ("1940-05-12T06:00", 49.780, 5.150), ("1940-05-13T16:00", 49.690, 4.960, "engaged"), ("1940-05-14T12:00", 49.640, 4.950, "engaged"),
            ("1940-05-15T08:00", 49.570, 4.930, "engaged"), ("1940-05-15T20:00", 49.575, 4.930, "engaged")]),
        ("lw", "Luftwaffe close-support (VIII Fliegerkorps and Luftflotte 3 bombers)", "X", "air group", "Wolfram von Richthofen / Bruno Loerzer", [
            ("1940-05-13T08:00", 49.700, 4.935, "engaged"), ("1940-05-13T15:00", 49.680, 4.930, "engaged"), ("1940-05-14T12:00", 49.640, 4.900, "engaged"),
            ("1940-05-15T12:00", 49.580, 4.800, "engaged")]),
        ("d55", "French 55th Infantry Division", "A", "division", "Henri Lafontaine", [
            ("1940-05-12T06:00", 49.680, 4.930), ("1940-05-13T16:00", 49.685, 4.930, "engaged"), ("1940-05-13T23:00", 49.620, 4.930, "routed"),
            ("1940-05-14T17:00", 49.560, 4.900, 0.15)]),
        ("d71", "French 71st Infantry Division", "A", "division", "Joseph Baudet", [
            ("1940-05-12T06:00", 49.640, 5.020), ("1940-05-13T16:00", 49.660, 5.000, "engaged"), ("1940-05-14T07:00", 49.620, 4.990, "routed"),
            ("1940-05-15T12:00", 49.560, 5.000, 0.3)]),
        ("x", "French X Corps (headquarters)", "A", "corps", "Pierre-Paul Grandsard", [
            ("1940-05-12T06:00", 49.590, 4.960), ("1940-05-13T16:00", 49.590, 4.960), ("1940-05-14T12:00", 49.560, 4.980), ("1940-05-15T12:00", 49.530, 5.000)]),
        ("lc5", "French 5th Light Cavalry Division", "A", "division", "Jean-Marie Chanoine", [
            ("1940-05-12T06:00", 49.790, 5.000, "engaged"), ("1940-05-12T19:00", 49.700, 4.940), ("1940-05-13T16:00", 49.620, 4.880), ("1940-05-14T17:00", 49.580, 4.760)]),
        ("ri213", "213th Infantry Regiment", "A", "regiment", "Pierre-Paul Labarthe", [
            ("1940-05-13T23:00", 49.590, 4.830), ("1940-05-14T07:00", 49.615, 4.880, "engaged"), ("1940-05-14T12:00", 49.610, 4.870, "routed"), ("1940-05-15T12:00", 49.580, 4.820, 0.2)]),
        ("bcc7", "7th Tank Battalion (FCM 36)", "A", "battalion", "Major Giordani", [
            ("1940-05-13T23:00", 49.600, 4.840), ("1940-05-14T07:00", 49.625, 4.890, "engaged"), ("1940-05-14T12:00", 49.620, 4.880, "routed"), ("1940-05-15T12:00", 49.590, 4.830, 0.1)]),
        ("dcr3", "French 3rd Armoured Division (3e DCR)", "A", "division", "Antoine Brocard", [
            ("1940-05-14T07:00", 49.520, 4.850), ("1940-05-14T17:00", 49.545, 4.880), ("1940-05-15T08:00", 49.555, 4.915, "engaged"), ("1940-05-15T20:00", 49.540, 4.900, "engaged")]),
        ("dim3", "French 3rd Motorised Infantry Division", "A", "division", "Paul Bertin-Boussu", [
            ("1940-05-14T07:00", 49.520, 4.950), ("1940-05-14T17:00", 49.545, 4.950), ("1940-05-15T08:00", 49.555, 4.935, "engaged"), ("1940-05-15T20:00", 49.550, 4.930, "engaged")]),
        ("aasf", "RAF Advanced Air Striking Force (Fairey Battles) and French bombers", "A", "air group", "Patrick Playfair", [
            ("1940-05-14T06:00", 49.600, 4.700), ("1940-05-14T12:00", 49.712, 4.925, "engaged"), ("1940-05-14T16:00", 49.705, 4.890, "engaged"), ("1940-05-14T20:00", 49.600, 4.700, 0.3)]),
    ],
    lines=[
        ("1940-05-12T19:00", "A", [(4.75, 49.75), (4.87, 49.705), (4.92, 49.715), (4.95, 49.700), (4.97, 49.690), (5.05, 49.650), (5.12, 49.610)]),
        ("1940-05-13T23:00", "X", [(4.87, 49.705), (4.86, 49.660), (4.88, 49.640), (4.92, 49.650), (4.96, 49.670), (4.97, 49.690)]),
        ("1940-05-14T17:00", "X", [(4.85, 49.710), (4.78, 49.680), (4.76, 49.620), (4.85, 49.590), (4.95, 49.590), (5.00, 49.640), (4.98, 49.690)]),
        ("1940-05-15T20:00", "X", [(4.85, 49.710), (4.66, 49.670), (4.68, 49.580), (4.80, 49.560), (4.92, 49.560), (5.00, 49.600), (4.98, 49.690)]),
    ],
    places=[
        ("Sedan", 49.702, 4.940), ("Glaire", 49.718, 4.925), ("Gaulier (pontoon bridge)", 49.712, 4.928), ("Donchery", 49.697, 4.873),
        ("Wadelincourt", 49.686, 4.948), ("Marfée heights", 49.675, 4.920), ("Frénois", 49.670, 4.925), ("Chéhéry", 49.643, 4.865),
        ("Bulson", 49.620, 4.925), ("Stonne", 49.552, 4.918), ("Bouvellemont", 49.577, 4.715), ("La Horgne", 49.620, 4.730),
        ("Bouillon", 49.794, 5.068), ("Mouzon", 49.607, 5.079), ("Vendresse", 49.605, 4.800), ("Omont", 49.595, 4.733),
    ],
)

PEARL = dict(
    id="attack-on-pearl-harbor", n="Attack on Pearl Harbor",
    box=[-158.50, 21.00, -157.40, 26.40], start="1941-12-07T05:30", end="1941-12-07T13:00",
    src="Prange, At Dawn We Slept (1981); Prange, Goldstein & Dillon, December 7, 1941 (1988); Zimm, Attack on Pearl Harbor: Strategy, Combat, Myths, Deceptions (2011); Morison, History of US Naval Operations vol. III (1948)",
    phases=[
        ("1941-12-07T05:30", "Kido Butai", "Admiral Nagumo's striking force of six carriers, two battleships, two heavy cruisers and nine destroyers has crossed the North Pacific in radio silence and stands about 230 miles north of Oahu. At 06:00 local time the first wave of 183 aircraft under Commander Mitsuo Fuchida begins to take off into a heavy swell."),
        ("1941-12-07T06:40", "First shots", "Off the harbour entrance the old destroyer USS Ward, alerted by the minesweeper Condor, fires on and depth-charges a Japanese midget submarine trying to follow a ship through the anti-submarine net. Ward's report reaches headquarters but is treated cautiously; no general alert is issued. Five midget submarines have been launched from mother submarines; none achieves anything."),
        ("1941-12-07T07:02", "Opana radar", "Privates Lockard and Elliott at the Army's Opana mobile radar station near Kahuku Point detect a huge formation 132 miles to the north. The duty officer at the information centre, assuming it is a flight of B-17s expected from California, tells them not to worry. The second Japanese wave of 167 aircraft is already launching."),
        ("1941-12-07T07:53", "Tora! Tora! Tora!", "Fuchida's planes pass Kahuku Point and split up. Dive-bombers strike the airfields at Wheeler, Hickam, Kaneohe and Ford Island, wrecking aircraft parked wingtip to wingtip against sabotage. At 07:53 Fuchida signals that surprise has been achieved. Torpedo bombers descend over the hills and run in low across the harbour against Battleship Row."),
        ("1941-12-07T08:10", "Arizona explodes", "Torpedoes tear open Oklahoma, which capsizes within minutes, trapping hundreds of men, and West Virginia, which settles upright. At about 08:10 an armour-piercing bomb detonates Arizona's forward magazines; the explosion kills 1,177 of her crew, nearly half of all Americans killed in the attack. California is also hit and begins slowly to sink."),
        ("1941-12-07T08:40", "Nevada sorties", "During a short lull Nevada, the only battleship to get under way, backs out of her berth astern of the burning Arizona and heads down the channel. Anti-aircraft fire, now fully manned, grows heavy. A few Army pilots, including Lieutenants George Welch and Kenneth Taylor, take off from the auxiliary field at Haleiwa and shoot down several Japanese aircraft."),
        ("1941-12-07T08:55", "Second wave", "The second wave under Lieutenant-Commander Shigekazu Shimazaki arrives, hitting Kaneohe, Hickam and the navy yard. Its dive-bombers concentrate on Nevada, which is hit repeatedly; to avoid sinking in and blocking the channel she is beached at Hospital Point. Pennsylvania in dry dock and the destroyers Cassin, Downes and Shaw are also hit; Shaw's forward magazine explodes."),
        ("1941-12-07T10:00", "Withdrawal", "By 10:00 the last attackers are heading north to the carriers. Eight battleships have been sunk or damaged, along with three cruisers, three destroyers and other vessels; 188 aircraft are destroyed and 2,403 Americans killed. Japan loses 29 aircraft and five midget submarines. The fuel tanks, repair shops and submarine base are untouched, and the US carriers are at sea."),
        ("1941-12-07T13:00", "Nagumo turns away", "Aircraft from Enterprise that arrived during the attack have suffered losses to both sides' fire. Commander Genda and others favour a third strike on the dockyards and oil, but Nagumo, worried about the unlocated American carriers and his fuel, recovers his aircraft and turns north-west at about 13:30. The US Pacific Fleet's battle line is crippled, but the war has united America."),
    ],
    units=[
        ("cd1", "Carrier Division 1 (Akagi, Kaga)", "X", "carrier", "Chuichi Nagumo", [
            ("1941-12-07T05:30", 26.000, -157.950), ("1941-12-07T06:20", 25.950, -157.950), ("1941-12-07T10:00", 25.700, -157.900), ("1941-12-07T13:00", 25.850, -158.050)]),
        ("cd2", "Carrier Division 2 (Soryu, Hiryu)", "X", "carrier", "Tamon Yamaguchi", [
            ("1941-12-07T05:30", 26.020, -158.100), ("1941-12-07T06:20", 25.970, -158.100), ("1941-12-07T10:00", 25.720, -158.050), ("1941-12-07T13:00", 25.870, -158.200)]),
        ("cd5", "Carrier Division 5 (Shokaku, Zuikaku)", "X", "carrier", "Chuichi Hara", [
            ("1941-12-07T05:30", 26.020, -157.800), ("1941-12-07T06:20", 25.970, -157.800), ("1941-12-07T10:00", 25.720, -157.760), ("1941-12-07T13:00", 25.870, -157.900)]),
        ("supp", "Support Force (Hiei, Kirishima, Tone, Chikuma)", "X", "battleship", "Gunichi Mikawa", [
            ("1941-12-07T05:30", 25.900, -157.950), ("1941-12-07T06:20", 25.880, -157.950), ("1941-12-07T10:00", 25.620, -157.900), ("1941-12-07T13:00", 25.780, -158.050)]),
        ("w1h", "First wave: level bombers", "X", "air group", "Mitsuo Fuchida", [
            ("1941-12-07T06:20", 25.950, -157.950), ("1941-12-07T07:40", 21.710, -157.990), ("1941-12-07T08:05", 21.364, -157.950, "engaged"),
            ("1941-12-07T08:40", 21.500, -158.050), ("1941-12-07T10:30", 25.700, -157.900, 0.95)]),
        ("w1t", "First wave: torpedo bombers", "X", "air group", "Shigeharu Murata", [
            ("1941-12-07T06:20", 25.950, -157.950), ("1941-12-07T07:40", 21.600, -158.120), ("1941-12-07T07:57", 21.362, -157.952, "engaged"),
            ("1941-12-07T08:30", 21.300, -158.200), ("1941-12-07T10:30", 25.700, -157.900, 0.9)]),
        ("w1d", "First wave: dive-bombers and fighters", "X", "air group", "Kakuichi Takahashi / Shigeru Itaya", [
            ("1941-12-07T06:20", 25.950, -157.950), ("1941-12-07T07:40", 21.710, -157.990), ("1941-12-07T07:55", 21.330, -157.950, "engaged"),
            ("1941-12-07T08:10", 21.480, -158.040, "engaged"), ("1941-12-07T10:30", 25.700, -157.900, 0.95)]),
        ("w2", "Second wave", "X", "air group", "Shigekazu Shimazaki", [
            ("1941-12-07T07:15", 25.950, -157.950), ("1941-12-07T08:40", 21.600, -157.850), ("1941-12-07T08:55", 21.450, -157.770, "engaged"),
            ("1941-12-07T09:10", 21.355, -157.955, "engaged"), ("1941-12-07T11:30", 25.750, -157.900, 0.85)]),
        ("ms", "Special Attack Unit (midget submarines)", "X", "submarine", "Hanku Sasaki", [
            ("1941-12-07T05:30", 21.200, -157.980), ("1941-12-07T06:40", 21.290, -157.975, "sunk"), ("1941-12-07T08:40", 21.350, -157.960, "engaged"),
            ("1941-12-07T10:00", 21.250, -157.900, "sunk")]),
        ("ward", "USS Ward", "A", "destroyer group", "William Outerbridge", [
            ("1941-12-07T05:30", 21.280, -157.980), ("1941-12-07T06:40", 21.290, -157.975, "engaged"), ("1941-12-07T08:00", 21.270, -157.990), ("1941-12-07T13:00", 21.260, -157.990)]),
        ("ariz", "USS Arizona", "A", "battleship", "Franklin Van Valkenburgh", [
            ("1941-12-07T05:30", 21.3650, -157.9500), ("1941-12-07T07:57", 21.3650, -157.9500, "engaged"), ("1941-12-07T08:10", 21.3650, -157.9500, "sunk"),
            ("1941-12-07T13:00", 21.3650, -157.9500, "sunk")]),
        ("okla", "USS Oklahoma and USS Maryland", "A", "battleship", "Howard Bode", [
            ("1941-12-07T05:30", 21.3622, -157.9528), ("1941-12-07T07:57", 21.3622, -157.9528, "engaged"), ("1941-12-07T08:10", 21.3622, -157.9528, "sunk"),
            ("1941-12-07T13:00", 21.3622, -157.9528, "sunk")]),
        ("wva", "USS West Virginia and USS Tennessee", "A", "battleship", "Mervyn Bennion", [
            ("1941-12-07T05:30", 21.3636, -157.9514), ("1941-12-07T07:58", 21.3636, -157.9514, "engaged"), ("1941-12-07T08:30", 21.3636, -157.9514, "sunk"),
            ("1941-12-07T13:00", 21.3636, -157.9514, "sunk")]),
        ("cal", "USS California", "A", "battleship", "Joel Bunkley", [
            ("1941-12-07T05:30", 21.3598, -157.9556), ("1941-12-07T08:05", 21.3598, -157.9556, "engaged"), ("1941-12-07T10:00", 21.3598, -157.9556, 0.3),
            ("1941-12-07T13:00", 21.3598, -157.9556, "sunk")]),
        ("nev", "USS Nevada", "A", "battleship", "Francis Thomas (acting)", [
            ("1941-12-07T05:30", 21.3662, -157.9488), ("1941-12-07T08:40", 21.3610, -157.9540, "engaged"), ("1941-12-07T09:00", 21.3480, -157.9620, "engaged"),
            ("1941-12-07T09:10", 21.3440, -157.9660, 0.3), ("1941-12-07T13:00", 21.3440, -157.9660, 0.3)]),
        ("penn", "USS Pennsylvania and destroyers in Dry Dock No. 1", "A", "battleship", "Charles Cooke", [
            ("1941-12-07T05:30", 21.3540, -157.9470), ("1941-12-07T08:55", 21.3540, -157.9470, "engaged"), ("1941-12-07T09:30", 21.3540, -157.9470, 0.6),
            ("1941-12-07T13:00", 21.3540, -157.9470, 0.6)]),
        ("aaf", "Army fighters from Haleiwa (Welch, Taylor)", "A", "air group", "George Welch / Kenneth Taylor", [
            ("1941-12-07T08:15", 21.600, -158.100), ("1941-12-07T08:30", 21.330, -158.050, "engaged"), ("1941-12-07T09:00", 21.480, -158.040, "engaged"),
            ("1941-12-07T10:00", 21.600, -158.100)]),
        ("ent", "Enterprise scouting flight (VS-6)", "A", "air group", "Howard Young", [
            ("1941-12-07T06:30", 21.400, -158.480), ("1941-12-07T08:20", 21.320, -158.050, "engaged"), ("1941-12-07T09:00", 21.360, -157.950, 0.6),
            ("1941-12-07T13:00", 21.360, -157.950, 0.6)]),
    ],
    lines=[],
    places=[
        ("Ford Island", 21.3640, -157.9600), ("Battleship Row", 21.3640, -157.9510), ("Navy Yard dry docks", 21.3540, -157.9470),
        ("Hospital Point", 21.3440, -157.9660), ("Harbour entrance", 21.3200, -157.9700), ("Hickam Field", 21.3300, -157.9500),
        ("Wheeler Field", 21.4800, -158.0400), ("Kaneohe Naval Air Station", 21.4500, -157.7700), ("Bellows Field", 21.3600, -157.7100),
        ("Ewa Marine air station", 21.3300, -158.0500), ("Haleiwa auxiliary field", 21.6000, -158.1000), ("Opana radar station", 21.7000, -157.9900),
        ("Kahuku Point", 21.7100, -157.9900), ("Honolulu", 21.3100, -157.8600), ("Kido Butai launch area", 26.0000, -157.9500),
    ],
)

CRETE = dict(
    id="battle-of-crete", n="Battle of Crete (Operation Merkur)",
    box=[23.10, 34.90, 25.40, 35.90], start="1941-05-20T06:00", end="1941-06-01T12:00",
    src="Beevor, Crete: The Battle and the Resistance (1991); Davin, Crete (NZ Official History, 1953); Long, Greece, Crete and Syria (Australian Official History, 1953); Antill, Crete 1941 (Osprey, 2005)",
    phases=[
        ("1941-05-20T06:00", "Glider assault at Maleme", "After a heavy air bombardment, gliders and paratroops of the Luftlande-Sturm-Regiment come down around Maleme airfield and the Tavronitis river bed in western Crete. The New Zealand 22nd Battalion on Hill 107 overlooking the airfield cuts them up badly; many paratroops are killed in the air or before reaching their weapons containers. To the east the 3rd Parachute Regiment drops into 'Prison Valley' near Galatas."),
        ("1941-05-20T16:00", "Afternoon drops", "A second wave drops at Rethymno and Heraklion. At both places the defenders, warned by Ultra intelligence of the plan, inflict heavy losses; the 2nd Parachute Regiment at Rethymno is pinned against the Australian 2/1st and 2/11th Battalions, and the 1st Parachute Regiment at Heraklion is shot to pieces by the British 14th Brigade. By nightfall no German objective has been taken."),
        ("1941-05-21T03:00", "Hill 107 abandoned", "Out of touch with his companies and lacking reinforcements, Lieutenant-Colonel Andrew withdraws the 22nd Battalion from Hill 107 during the night. Brigadier Hargest does not counterattack. On the morning of the 21st the Germans occupy the hill, and Ju 52 transports begin landing mountain troops of the 5th Mountain Division on the airfield under shellfire. This is the turning point of the battle."),
        ("1941-05-21T23:00", "Naval night action", "Royal Navy cruisers and destroyers of Force D intercept a German convoy of caiques carrying mountain troops north of Crete and scatter or sink most of it. Next day, in the Kythera and Antikythera straits, the Luftwaffe takes its revenge: the cruisers Gloucester and Fiji and the destroyer Greyhound are sunk, and the battleship Warspite is damaged."),
        ("1941-05-22T03:30", "Counterattack fails", "The New Zealand 20th and 28th (Maori) Battalions counterattack toward Maleme before dawn, delayed by the late arrival of the relieving Australian battalion. They reach the edge of the airfield in daylight but are driven back by aircraft and machine guns. The Germans are now landing a battalion every few hours, and Ringel takes command in the west."),
        ("1941-05-25T16:00", "Galatas", "After the New Zealanders fall back to a line east of Platanias, Ringel's mountain troops and paratroops attack Galatas. The village falls, then is retaken at dusk by a bayonet charge of the 23rd Battalion and two light tanks under Kippenberger's 10th Brigade. The success is temporary: the line must withdraw again that night."),
        ("1941-05-27T06:00", "42nd Street", "Freyberg receives permission to evacuate. Canea falls. At '42nd Street', a sunken road near Souda Bay, Australians and New Zealanders launch a ferocious bayonet charge that halts the German 141st Mountain Regiment and allows the rearguard to disengage. Layforce commandos cover the retreat south over the White Mountains toward the small fishing village of Sphakia."),
        ("1941-05-28T23:00", "Heraklion evacuated", "On the night of 28–29 May the Royal Navy takes off the whole Heraklion garrison of some 4,000 men. On the voyage back, air attacks sink the destroyers Imperial and Hereward and damage the cruisers Orion and Dido, killing hundreds of soldiers on board. At Rethymno, the Australians, never told of the evacuation, fight on until 30 May and are captured."),
        ("1941-05-30T22:00", "Sphakia", "Over four nights, warships take off men from the beach at Sphakia while the rearguard holds the passes behind. About 16,500 troops are evacuated from Crete in all; some 12,000 are left behind and taken prisoner. Freyberg flies out on the night of 30 May. The Royal Navy loses three cruisers and six destroyers sunk in the campaign."),
        ("1941-06-01T12:00", "Pyrrhic victory", "Crete surrenders on 1 June. German losses of roughly 6,000 killed and wounded, mostly among the elite paratroops, and some 350 aircraft destroyed or damaged, convince Hitler that the day of the large airborne assault is over. Allied killed, wounded and captured total about 16,000; Cretan civilians who took up arms face savage reprisals at Kondomari, Kandanos and elsewhere."),
    ],
    units=[
        ("crf", "Creforce (headquarters)", "A", "division", "Bernard Freyberg", [
            ("1941-05-20T06:00", 35.500, 24.050), ("1941-05-25T16:00", 35.495, 24.060), ("1941-05-27T06:00", 35.400, 24.100), ("1941-05-30T22:00", 35.210, 24.140)]),
        ("nz5", "5th New Zealand Brigade", "A", "brigade", "James Hargest", [
            ("1941-05-20T06:00", 35.510, 23.880, "engaged"), ("1941-05-22T03:30", 35.520, 23.850, "engaged"), ("1941-05-23T12:00", 35.505, 23.930),
            ("1941-05-27T06:00", 35.480, 24.090, "engaged"), ("1941-05-30T22:00", 35.210, 24.140, 0.4)]),
        ("b22", "22nd New Zealand Battalion", "A", "battalion", "Leslie Andrew", [
            ("1941-05-20T06:00", 35.522, 23.838, "engaged"), ("1941-05-21T03:00", 35.515, 23.860, 0.5), ("1941-05-22T03:30", 35.518, 23.850, "engaged"),
            ("1941-05-27T06:00", 35.480, 24.080, 0.3)]),
        ("nz4", "4th New Zealand Brigade", "A", "brigade", "Lindsay Inglis", [
            ("1941-05-20T06:00", 35.500, 23.990), ("1941-05-22T03:30", 35.505, 23.960, "engaged"), ("1941-05-25T16:00", 35.500, 23.975, "engaged"),
            ("1941-05-28T12:00", 35.350, 24.120), ("1941-05-30T22:00", 35.210, 24.140)]),
        ("nz10", "10th New Zealand Brigade", "A", "brigade", "Howard Kippenberger", [
            ("1941-05-20T06:00", 35.495, 23.965, "engaged"), ("1941-05-22T12:00", 35.495, 23.965, "engaged"), ("1941-05-25T16:00", 35.500, 23.970, "engaged"),
            ("1941-05-27T06:00", 35.480, 24.060, 0.3)]),
        ("aus19", "19th Australian Brigade", "A", "brigade", "George Vasey", [
            ("1941-05-20T06:00", 35.490, 24.000), ("1941-05-25T16:00", 35.500, 23.985, "engaged"), ("1941-05-27T06:00", 35.485, 24.085, "engaged"),
            ("1941-05-29T12:00", 35.260, 24.130, "engaged"), ("1941-05-31T22:00", 35.210, 24.140, 0.4)]),
        ("aus21", "Rethymno force (2/1st and 2/11th Australian Battalions)", "A", "battalion", "Ian Campbell", [
            ("1941-05-20T16:00", 35.375, 24.560, "engaged"), ("1941-05-23T12:00", 35.378, 24.565, "engaged"), ("1941-05-27T06:00", 35.375, 24.560, "engaged"),
            ("1941-05-30T12:00", 35.375, 24.560, "surrounded")]),
        ("b14", "14th Infantry Brigade (Heraklion)", "A", "brigade", "Brian Chappel", [
            ("1941-05-20T16:00", 35.338, 25.170, "engaged"), ("1941-05-24T12:00", 35.338, 25.165, "engaged"), ("1941-05-28T23:00", 35.345, 25.140),
            ("1941-05-29T06:00", 35.600, 25.200)]),
        ("lay", "Layforce (commandos)", "A", "brigade", "Robert Laycock", [
            ("1941-05-26T23:00", 35.490, 24.110), ("1941-05-27T06:00", 35.470, 24.090, "engaged"), ("1941-05-29T12:00", 35.270, 24.130, "engaged"),
            ("1941-05-31T22:00", 35.210, 24.140, 0.3)]),
        ("frcd", "Royal Navy Forces C and D (cruisers and destroyers)", "A", "cruiser", "Irvine Glennie / Edward King", [
            ("1941-05-21T20:00", 35.850, 24.000), ("1941-05-21T23:00", 35.750, 23.900, "engaged"), ("1941-05-22T12:00", 35.850, 23.200, "engaged"),
            ("1941-05-22T16:00", 35.800, 23.150, 0.5)]),
        ("lsr", "Luftlande-Sturm-Regiment (glider and parachute assault)", "X", "regiment", "Eugen Meindl", [
            ("1941-05-20T06:00", 35.525, 23.825, "engaged"), ("1941-05-21T03:00", 35.522, 23.838, "engaged"), ("1941-05-22T03:30", 35.525, 23.840, "engaged"),
            ("1941-05-25T16:00", 35.505, 23.930, 0.4)]),
        ("fj3", "3rd Parachute Regiment", "X", "regiment", "Richard Heidrich", [
            ("1941-05-20T06:00", 35.480, 23.930, "engaged"), ("1941-05-22T12:00", 35.480, 23.940, "engaged"), ("1941-05-25T16:00", 35.495, 23.960, "engaged"),
            ("1941-05-27T06:00", 35.505, 24.020, "engaged")]),
        ("fj2", "2nd Parachute Regiment (Rethymno)", "X", "regiment", "Alfred Sturm", [
            ("1941-05-20T16:00", 35.380, 24.580, "engaged"), ("1941-05-21T12:00", 35.380, 24.590, "routed"), ("1941-05-26T12:00", 35.370, 24.540, "engaged"),
            ("1941-05-30T12:00", 35.375, 24.560, "engaged")]),
        ("fj1", "1st Parachute Regiment (Heraklion)", "X", "regiment", "Bruno Bräuer", [
            ("1941-05-20T16:00", 35.330, 25.200, "engaged"), ("1941-05-22T12:00", 35.320, 25.100, 0.4), ("1941-05-26T12:00", 35.330, 25.110, "engaged"),
            ("1941-05-29T12:00", 35.338, 25.170)]),
        ("geb5", "5th Mountain Division", "X", "division", "Julius Ringel", [
            ("1941-05-21T16:00", 35.530, 23.835), ("1941-05-23T12:00", 35.515, 23.890, "engaged"), ("1941-05-25T16:00", 35.500, 23.950, "engaged"),
            ("1941-05-27T06:00", 35.490, 24.060, "engaged"), ("1941-05-30T12:00", 35.280, 24.140, "engaged")]),
        ("geb141", "141st Mountain Regiment (to the east)", "X", "regiment", "Maximilian Jais", [
            ("1941-05-23T12:00", 35.480, 23.900), ("1941-05-26T12:00", 35.470, 24.000, "engaged"), ("1941-05-27T06:00", 35.475, 24.080, "engaged"),
            ("1941-05-29T12:00", 35.370, 24.400, "engaged"), ("1941-05-30T12:00", 35.375, 24.560, "engaged")]),
        ("viii", "VIII Fliegerkorps", "X", "air group", "Wolfram von Richthofen", [
            ("1941-05-20T06:00", 35.520, 23.840, "engaged"), ("1941-05-22T12:00", 35.850, 23.200, "engaged"), ("1941-05-25T16:00", 35.500, 23.970, "engaged"),
            ("1941-05-29T06:00", 35.600, 25.200, "engaged"), ("1941-05-31T12:00", 35.200, 24.140, "engaged")]),
        ("geb85", "85th Mountain Regiment", "X", "regiment", "Hans Krakau", [
            ("1941-05-24T12:00", 35.480, 23.880), ("1941-05-25T16:00", 35.470, 23.960, "engaged"), ("1941-05-28T12:00", 35.420, 24.150, "engaged"),
            ("1941-05-30T12:00", 35.375, 24.560, "engaged"), ("1941-06-01T12:00", 35.338, 25.150)]),
    ],
    lines=[
        ("1941-05-21T12:00", "X", [(23.80, 35.530), (23.80, 35.500), (23.85, 35.500), (23.87, 35.520)]),
        ("1941-05-25T16:00", "A", [(23.93, 35.520), (23.955, 35.505), (23.965, 35.490), (23.96, 35.470)]),
        ("1941-05-27T06:00", "A", [(24.07, 35.495), (24.075, 35.480), (24.08, 35.460)]),
    ],
    places=[
        ("Maleme airfield", 35.530, 23.830), ("Hill 107", 35.522, 23.838), ("Tavronitis river", 35.520, 23.815), ("Platanias", 35.513, 23.900),
        ("Galatas", 35.497, 23.968), ("Prison Valley (Agia)", 35.478, 23.935), ("Canea (Chania)", 35.512, 24.018), ("Souda Bay", 35.490, 24.100),
        ("42nd Street", 35.485, 24.080), ("Rethymno", 35.366, 24.480), ("Rethymno airstrip", 35.378, 24.560), ("Heraklion", 35.339, 25.134),
        ("Heraklion airfield", 35.340, 25.180), ("Sphakia", 35.200, 24.140), ("Kastelli Kissamou", 35.497, 23.650), ("Kondomari", 35.510, 23.850),
    ],
)
