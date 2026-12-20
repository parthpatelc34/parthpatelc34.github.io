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

MOSCOW = dict(
    id="battle-of-moscow", n="Battle of Moscow (Typhoon and the Soviet counteroffensive)",
    box=[33.00, 53.00, 39.50, 57.10], start="1941-09-30T06:00", end="1942-01-07T18:00",
    src="Glantz & House, When Titans Clashed (1995); Stahel, Operation Typhoon (2013) and The Battle for Moscow (2015); Braithwaite, Moscow 1941 (2006); Zhukov, Memoirs (1969); Ziemke & Bauer, Moscow to Stalingrad (1987)",
    phases=[
        ("1941-09-30T06:00", "Typhoon begins", "Army Group Centre, reinforced to some 1.9 million men and three panzer groups, opens Operation Typhoon. Guderian's 2nd Panzer Group strikes first, from the south toward Orel and Bryansk; on 2 October the 3rd and 4th Panzer Groups and the 4th and 9th Armies attack the Western and Reserve Fronts on the Smolensk–Moscow axis."),
        ("1941-10-07T12:00", "Vyazma and Bryansk", "The panzer pincers close at Vyazma on 7 October, encircling the Soviet 19th, 20th, 24th and 32nd Armies; further pockets form around Bryansk. Roughly 650,000 to 700,000 Soviet soldiers are captured. Stalin recalls Zhukov from Leningrad to take over the shattered Western Front and to build a new line at Mozhaisk with whatever can be found."),
        ("1941-10-16T08:00", "Moscow panic", "As the Germans take Kalinin to the north and Kaluga and Mozhaisk to the west, the government and foreign embassies are ordered to evacuate to Kuibyshev. Panic grips the capital on 16 October, with looting and a flight east. Stalin decides to remain; a state of siege is declared on 19 October and order is restored by the NKVD."),
        ("1941-10-25T12:00", "The rasputitsa", "Autumn rains turn the roads into rivers of mud. German supply collapses, the panzer divisions are stuck, and the offensive grinds to a halt along the Nara and Lama rivers. Guderian's drive on Tula is stopped by the city's workers' regiment and the 50th Army. Soviet reserves from the interior and from Siberia arrive in the lull."),
        ("1941-11-16T06:00", "The final push", "With the ground frozen, Army Group Centre resumes the attack. The 3rd and 4th Panzer Groups drive north of Moscow toward Klin and Solnechnogorsk, against Rokossovsky's 16th Army; Panfilov's 316th Rifle Division fights a famous delaying action near Volokolamsk. Guderian's 2nd Panzer Army tries to bypass Tula to the east."),
        ("1941-11-28T12:00", "At the gates", "The 7th Panzer Division seizes a bridge over the Moscow–Volga Canal at Yakhroma but is thrown back by the 1st Shock Army. On 30 November the 2nd Panzer Division reaches Krasnaya Polyana, some 30 km from the Kremlin. South of the capital, Guderian's spearheads reach Kashira, where Belov's cavalry corps halts them."),
        ("1941-12-05T03:00", "The counteroffensive", "In temperatures falling below minus 30 degrees, Konev's Kalinin Front attacks on 5 December and Zhukov's Western Front on the 6th, using the 1st Shock, 20th and 10th Armies held back in secret. Exhausted German units without winter clothing, their tanks and weapons frozen, are thrown back. Japan's attack on Pearl Harbor on 7 December changes the global picture."),
        ("1941-12-16T12:00", "Klin and Kalinin", "Klin is retaken on 15 December and Kalinin on the 16th. Hitler issues his 'stand fast' order, forbidding withdrawals, and dismisses Brauchitsch, taking personal command of the army; Guderian and Hoepner are later relieved. In the south, the 50th Army and Belov's cavalry relieve Tula and push west."),
        ("1941-12-30T12:00", "Kaluga", "The counteroffensive spreads along the whole front. Kaluga falls on 30 December; Volokolamsk and Naro-Fominsk have been retaken. Army Group Centre has been driven back 100 to 250 km in places, losing much of its heavy equipment, although its front does not collapse."),
        ("1942-01-07T18:00", "Moscow saved", "Stalin, overestimating German weakness, orders a general offensive along the entire front. In the Moscow sector it will founder in the deep snow by the spring, leaving the bitterly contested Rzhev salient. But the Wehrmacht's first strategic defeat has ended any hope of a quick victory over the Soviet Union."),
    ],
    units=[
        ("pg3", "3rd Panzer Group", "X", "army", "Hermann Hoth / Georg-Hans Reinhardt", [
            ("1941-09-30T06:00", 55.300, 33.300), ("1941-10-07T12:00", 55.250, 34.200, "engaged"), ("1941-10-16T08:00", 56.850, 35.850, "engaged"),
            ("1941-11-28T12:00", 56.300, 37.300, "engaged"), ("1941-12-16T12:00", 56.200, 36.300, "routed"), ("1942-01-07T18:00", 56.000, 35.400, 0.4)]),
        ("pg4", "4th Panzer Group", "X", "army", "Erich Hoepner", [
            ("1941-09-30T06:00", 54.600, 33.600), ("1941-10-07T12:00", 55.150, 34.400, "engaged"), ("1941-10-25T12:00", 55.600, 35.900, "engaged"),
            ("1941-11-28T12:00", 56.000, 37.200, "engaged"), ("1941-12-16T12:00", 55.950, 36.200, "engaged"), ("1942-01-07T18:00", 55.700, 35.400, 0.4)]),
        ("pz2", "2nd Panzer Group / 2nd Panzer Army", "X", "army", "Heinz Guderian", [
            ("1941-09-30T06:00", 53.100, 34.000, "engaged"), ("1941-10-25T12:00", 54.100, 37.300, "engaged"), ("1941-11-28T12:00", 54.500, 38.000, "engaged"),
            ("1941-12-16T12:00", 54.000, 37.100, "routed"), ("1942-01-07T18:00", 53.600, 36.200, 0.4)]),
        ("a4", "4th Army", "X", "army", "Günther von Kluge", [
            ("1941-09-30T06:00", 54.800, 33.500), ("1941-10-16T08:00", 55.100, 36.000, "engaged"), ("1941-11-28T12:00", 55.400, 36.700, "engaged"),
            ("1941-12-30T12:00", 54.900, 35.800, "engaged"), ("1942-01-07T18:00", 54.800, 35.400, "engaged")]),
        ("a9", "9th Army", "X", "army", "Adolf Strauss", [
            ("1941-09-30T06:00", 55.500, 33.200), ("1941-10-16T08:00", 56.700, 35.500, "engaged"), ("1941-11-28T12:00", 56.700, 35.900, "engaged"),
            ("1941-12-16T12:00", 56.600, 35.400, "routed"), ("1942-01-07T18:00", 56.300, 34.600, "engaged")]),
        ("pd2", "2nd Panzer Division", "X", "division", "Rudolf Veiel", [
            ("1941-10-07T12:00", 55.200, 34.400, "engaged"), ("1941-11-16T06:00", 56.000, 36.200, "engaged"), ("1941-11-30T12:00", 56.000, 37.450, "engaged"),
            ("1941-12-16T12:00", 56.050, 36.600, "routed"), ("1942-01-07T18:00", 56.000, 35.900, 0.3)]),
        ("ss2", "SS Division Das Reich", "X", "division", "Paul Hausser / Wilhelm Bittrich", [
            ("1941-10-07T12:00", 55.000, 34.400, "engaged"), ("1941-10-16T08:00", 55.500, 36.000, "engaged"), ("1941-11-28T12:00", 55.900, 36.900, "engaged"),
            ("1941-12-16T12:00", 55.900, 36.500, "routed"), ("1942-01-07T18:00", 55.800, 35.800, 0.3)]),
        ("pd4", "4th Panzer Division", "X", "division", "Willibald von Langermann / Heinrich Eberbach", [
            ("1941-09-30T06:00", 53.150, 34.200, "engaged"), ("1941-10-25T12:00", 54.150, 37.550, "engaged"), ("1941-11-28T12:00", 54.300, 37.800, "engaged"),
            ("1941-12-16T12:00", 54.000, 37.000, "routed"), ("1942-01-07T18:00", 53.600, 36.300, 0.25)]),
        ("wf", "Western Front (headquarters)", "A", "front", "Ivan Konev / Georgy Zhukov", [
            ("1941-09-30T06:00", 55.300, 34.500), ("1941-10-16T08:00", 55.700, 37.200), ("1941-12-05T03:00", 55.700, 37.200), ("1942-01-07T18:00", 55.700, 37.200)]),
        ("kf", "Kalinin Front", "A", "front", "Ivan Konev", [
            ("1941-10-20T12:00", 56.900, 36.300), ("1941-11-28T12:00", 56.900, 36.300, "engaged"), ("1941-12-16T12:00", 56.850, 35.900, "engaged"),
            ("1942-01-07T18:00", 56.500, 34.800, "engaged")]),
        ("a16", "16th Army", "A", "army", "Konstantin Rokossovsky", [
            ("1941-10-16T08:00", 56.030, 35.950, "engaged"), ("1941-11-16T06:00", 56.000, 36.300, "engaged"), ("1941-11-30T12:00", 55.950, 37.300, "engaged"),
            ("1941-12-16T12:00", 55.910, 36.860, "engaged"), ("1942-01-07T18:00", 56.000, 35.950, "engaged")]),
        ("rd316", "316th Rifle Division (8th Guards)", "A", "division", "Ivan Panfilov", [
            ("1941-10-16T08:00", 56.000, 35.900, "engaged"), ("1941-11-16T06:00", 56.000, 36.050, "engaged"), ("1941-11-28T12:00", 55.950, 36.800, 0.3),
            ("1941-12-16T12:00", 55.950, 36.700, "engaged")]),
        ("a5", "5th Army", "A", "army", "Dmitri Lelyushenko / Leonid Govorov", [
            ("1941-10-16T08:00", 55.500, 36.050, "engaged"), ("1941-11-16T06:00", 55.600, 36.500, "engaged"), ("1941-12-16T12:00", 55.550, 36.400, "engaged"),
            ("1942-01-07T18:00", 55.500, 36.000, "engaged")]),
        ("a50", "50th Army (Tula)", "A", "army", "Ivan Boldin", [
            ("1941-09-30T06:00", 53.300, 34.500, "engaged"), ("1941-10-25T12:00", 54.190, 37.620, "engaged"), ("1941-11-28T12:00", 54.190, 37.620, "surrounded"),
            ("1941-12-16T12:00", 54.100, 37.300, "engaged"), ("1941-12-30T12:00", 54.530, 36.270, "engaged")]),
        ("sh1", "1st Shock Army", "A", "army", "Vasily Kuznetsov", [
            ("1941-11-25T12:00", 56.400, 37.600), ("1941-11-28T12:00", 56.290, 37.480, "engaged"), ("1941-12-16T12:00", 56.300, 36.900, "engaged"),
            ("1942-01-07T18:00", 56.100, 36.200, "engaged")]),
        ("a20", "20th Army", "A", "army", "Andrey Vlasov", [
            ("1941-12-01T12:00", 56.000, 37.500), ("1941-12-06T12:00", 56.000, 37.400, "engaged"), ("1941-12-16T12:00", 56.150, 36.900, "engaged"),
            ("1942-01-07T18:00", 56.040, 35.960, "engaged")]),
        ("gc1", "1st Guards Cavalry Corps", "A", "corps", "Pavel Belov", [
            ("1941-11-26T12:00", 54.840, 38.150), ("1941-11-28T12:00", 54.800, 38.100, "engaged"), ("1941-12-16T12:00", 54.200, 37.300, "engaged"),
            ("1942-01-07T18:00", 54.300, 35.600, "engaged")]),
    ],
    lines=[
        ("1941-10-25T12:00", "X", [(35.90, 56.90), (36.00, 56.20), (35.95, 56.00), (36.40, 55.60), (36.75, 55.30), (36.50, 54.80), (37.30, 54.20), (37.20, 53.50)]),
        ("1941-12-05T03:00", "X", [(35.90, 56.90), (36.70, 56.40), (37.45, 56.30), (37.45, 56.00), (36.90, 55.80), (36.75, 55.40), (36.70, 54.90), (37.80, 54.60), (38.10, 54.20), (37.80, 53.70)]),
        ("1942-01-07T18:00", "X", [(35.00, 56.70), (35.40, 56.20), (35.90, 55.90), (35.60, 55.40), (35.30, 54.90), (35.80, 54.30), (36.30, 53.80)]),
    ],
    places=[
        ("Moscow (Kremlin)", 55.752, 37.617), ("Vyazma", 55.210, 34.300), ("Bryansk", 53.250, 34.370), ("Kalinin (Tver)", 56.860, 35.900),
        ("Mozhaisk", 55.500, 36.030), ("Volokolamsk", 56.040, 35.960), ("Klin", 56.330, 36.730), ("Solnechnogorsk", 56.180, 36.980),
        ("Yakhroma (canal bridge)", 56.290, 37.480), ("Krasnaya Polyana", 56.000, 37.450), ("Istra", 55.910, 36.860), ("Naro-Fominsk", 55.380, 36.730),
        ("Maloyaroslavets", 55.010, 36.460), ("Kaluga", 54.530, 36.270), ("Tula", 54.190, 37.620), ("Kashira", 54.840, 38.150),
        ("Perkhushkovo (Western Front HQ)", 55.700, 37.200),
    ],
)

DIEPPE = dict(
    id="dieppe-raid", n="Dieppe Raid (Operation Jubilee)",
    box=[0.85, 49.85, 1.30, 50.20], start="1942-08-19T03:45", end="1942-08-19T14:00",
    src="Stacey, Six Years of War (Canadian Official History vol. I, 1955); Villa, Unauthorized Action (1989); Atkin, Dieppe 1942 (1980); Neillands, The Dieppe Raid (2005); O'Keefe, One Day in August (2013)",
    phases=[
        ("1942-08-19T03:45", "Clash at sea", "The raiding force of 237 vessels, carrying 6,100 troops, nearly 5,000 of them from the 2nd Canadian Division, approaches the French coast. At 03:47 the landing craft of Group 5, carrying No. 3 Commando to Berneval, run into a German coastal convoy and its escort. The commandos' craft are scattered and the alarm is raised along part of the coast."),
        ("1942-08-19T04:50", "Flank landings", "On the far west, Lord Lovat's No. 4 Commando lands on time at Vasterival and Quiberville and storms the Hess battery at Varengeville, destroying its guns: the one complete success of the day. At Berneval only 18 men under Major Peter Young reach the cliffs, but they keep the Goebbels battery from firing on the fleet with sniping for several hours."),
        ("1942-08-19T04:52", "Pourville", "The South Saskatchewan Regiment lands at Pourville, but largely on the wrong side of the Scie river. Lieutenant-Colonel Cecil Merritt leads repeated rushes across the bridge under fire, winning the Victoria Cross. The Queen's Own Cameron Highlanders follow and push inland toward Quatre-Vents farm and St-Aubin airfield before being forced back."),
        ("1942-08-19T05:07", "Puys", "The Royal Regiment of Canada lands late, in daylight, on the narrow beach at Puys below a sea wall swept by machine guns. Of 556 men, about 200 are killed and most of the rest captured; only a handful return. With Puys unsilenced, guns on the eastern headland can fire into the flank of the main beach."),
        ("1942-08-19T05:20", "The main beach", "After a brief naval bombardment and fighter strafing, the Essex Scottish land on Red Beach and the Royal Hamilton Light Infantry on White Beach in front of the town. Fire from the headlands and the casino pins them on the shingle. The Calgary Regiment's Churchill tanks arrive late; many cannot climb the shingle or are stopped by the sea wall and anti-tank blocks."),
        ("1942-08-19T07:00", "Reserves thrown in", "Receiving a garbled message that the Essex Scottish have entered the town, General Roberts on HMS Calpe commits his floating reserve, Les Fusiliers Mont-Royal, who are cut down on landing. At 08:30 he also sends in the Royal Marine 'A' Commando; its commanding officer, Lieutenant-Colonel Phillipps, stands up to wave the following craft back and is killed."),
        ("1942-08-19T09:00", "Air battle", "Overhead, the RAF fights the largest single-day air battle of the war so far. Fighter Command loses 106 aircraft against about 48 German machines of JG 2 and JG 26 and bomber units. The air umbrella keeps losses among the ships low, but the destroyer HMS Berkeley is sunk by bombs."),
        ("1942-08-19T11:00", "Vanquish", "The withdrawal, codenamed Vanquish, begins at 11:00 under heavy fire. Landing craft are hit as men wade out; many cannot be reached. The Hamiltons and Essex Scottish lose most of their men on the beach. The last craft leave the main beach at about 12:20; the remaining troops surrender."),
        ("1942-08-19T14:00", "Aftermath", "Of 4,963 Canadians who embarked, 3,367 are killed, wounded or captured; the commandos, navy and RAF also suffer heavily. The German 302nd Infantry Division loses about 600 men. Dieppe shows that a defended port cannot be taken from the sea by direct assault, lessons applied in planning for Normandy."),
    ],
    units=[
        ("hq", "Force headquarters (HMS Calpe)", "A", "destroyer group", "John Hughes-Hallett / John Roberts", [
            ("1942-08-19T03:45", 50.050, 1.050), ("1942-08-19T05:20", 49.945, 1.065), ("1942-08-19T11:00", 49.950, 1.060, "engaged"), ("1942-08-19T14:00", 50.150, 1.050)]),
        ("rrc", "Royal Regiment of Canada", "A", "battalion", "Douglas Catto", [
            ("1942-08-19T03:45", 50.050, 1.120), ("1942-08-19T05:07", 49.937, 1.122, "engaged"), ("1942-08-19T07:00", 49.937, 1.122, "surrounded"),
            ("1942-08-19T08:30", 49.937, 1.122, "routed")]),
        ("ssr", "South Saskatchewan Regiment", "A", "battalion", "Cecil Merritt", [
            ("1942-08-19T03:45", 50.050, 1.020), ("1942-08-19T04:52", 49.917, 1.030, "engaged"), ("1942-08-19T07:00", 49.912, 1.040, "engaged"),
            ("1942-08-19T11:00", 49.917, 1.030, "engaged"), ("1942-08-19T12:00", 49.917, 1.030, 0.3)]),
        ("qoch", "Queen's Own Cameron Highlanders of Canada", "A", "battalion", "Alfred Gostling", [
            ("1942-08-19T03:45", 50.050, 1.010), ("1942-08-19T05:30", 49.917, 1.028, "engaged"), ("1942-08-19T07:00", 49.900, 1.050, "engaged"),
            ("1942-08-19T11:00", 49.917, 1.030, "engaged"), ("1942-08-19T12:00", 49.930, 1.020, 0.4)]),
        ("ess", "Essex Scottish Regiment (Red Beach)", "A", "battalion", "Fred Jasperson", [
            ("1942-08-19T03:45", 50.050, 1.090), ("1942-08-19T05:20", 49.928, 1.082, "engaged"), ("1942-08-19T09:00", 49.928, 1.082, "engaged"),
            ("1942-08-19T12:20", 49.928, 1.082, "routed")]),
        ("rhli", "Royal Hamilton Light Infantry (White Beach)", "A", "battalion", "Robert Labatt", [
            ("1942-08-19T03:45", 50.050, 1.070), ("1942-08-19T05:20", 49.929, 1.072, "engaged"), ("1942-08-19T09:00", 49.927, 1.074, "engaged"),
            ("1942-08-19T12:20", 49.929, 1.072, "routed")]),
        ("cal", "Calgary Regiment (14th Army Tank Battalion)", "A", "battalion", "Johnny Andrews", [
            ("1942-08-19T03:45", 50.050, 1.080), ("1942-08-19T05:35", 49.929, 1.077, "engaged"), ("1942-08-19T09:00", 49.928, 1.076, "engaged"),
            ("1942-08-19T12:20", 49.929, 1.077, "routed")]),
        ("fmr", "Les Fusiliers Mont-Royal", "A", "battalion", "Dollard Ménard", [
            ("1942-08-19T03:45", 50.060, 1.070), ("1942-08-19T07:00", 49.929, 1.070, "engaged"), ("1942-08-19T09:00", 49.929, 1.068, "engaged"),
            ("1942-08-19T12:20", 49.929, 1.070, "routed")]),
        ("c3", "No. 3 Commando", "A", "battalion", "John Durnford-Slater", [
            ("1942-08-19T03:45", 50.000, 1.200, "engaged"), ("1942-08-19T04:50", 49.960, 1.190, "engaged"), ("1942-08-19T07:30", 49.955, 1.200, "engaged"),
            ("1942-08-19T08:30", 49.970, 1.190, 0.2)]),
        ("c4", "No. 4 Commando", "A", "battalion", "Lord Lovat", [
            ("1942-08-19T03:45", 50.020, 0.960), ("1942-08-19T04:50", 49.915, 0.960, "engaged"), ("1942-08-19T06:30", 49.908, 0.966, "engaged"),
            ("1942-08-19T08:15", 49.915, 0.960), ("1942-08-19T10:00", 50.050, 0.960, 0.85)]),
        ("rm", "Royal Marine 'A' Commando", "A", "battalion", "Joseph Phillipps", [
            ("1942-08-19T03:45", 50.060, 1.060), ("1942-08-19T08:30", 49.940, 1.070, "engaged"), ("1942-08-19T08:45", 49.932, 1.075, 0.4),
            ("1942-08-19T10:00", 50.000, 1.060, 0.4)]),
        ("raf", "RAF and Allied fighter squadrons", "A", "air group", "Trafford Leigh-Mallory", [
            ("1942-08-19T04:45", 50.100, 1.050), ("1942-08-19T05:15", 49.930, 1.080, "engaged"), ("1942-08-19T09:00", 49.980, 1.080, "engaged"),
            ("1942-08-19T12:00", 49.990, 1.080, "engaged"), ("1942-08-19T14:00", 50.150, 1.050, 0.7)]),
        ("d302", "German 302nd Infantry Division", "X", "division", "Conrad Haase", [
            ("1942-08-19T03:45", 49.890, 1.080), ("1942-08-19T05:20", 49.900, 1.080, "engaged"), ("1942-08-19T09:00", 49.910, 1.080, "engaged"),
            ("1942-08-19T14:00", 49.910, 1.080)]),
        ("ir571", "571st Infantry Regiment", "X", "regiment", "Hermann Bartel", [
            ("1942-08-19T03:45", 49.920, 1.080), ("1942-08-19T05:20", 49.926, 1.080, "engaged"), ("1942-08-19T09:00", 49.926, 1.078, "engaged"),
            ("1942-08-19T12:30", 49.928, 1.076, "engaged")]),
        ("hess", "Hess battery (813th Army Coastal Artillery)", "X", "battalion", "Hauptmann Schöler", [
            ("1942-08-19T03:45", 49.908, 0.966), ("1942-08-19T05:00", 49.908, 0.966, "engaged"), ("1942-08-19T06:30", 49.908, 0.966, "routed"),
            ("1942-08-19T08:00", 49.908, 0.966, "routed")]),
        ("goeb", "Goebbels battery (Berneval)", "X", "battalion", "", [
            ("1942-08-19T03:45", 49.952, 1.205), ("1942-08-19T05:00", 49.952, 1.205, "engaged"), ("1942-08-19T07:30", 49.952, 1.205, "engaged"),
            ("1942-08-19T10:00", 49.952, 1.205, "engaged")]),
        ("conv", "German coastal convoy escort", "X", "destroyer group", "", [
            ("1942-08-19T03:00", 50.080, 1.250), ("1942-08-19T03:47", 50.010, 1.200, "engaged"), ("1942-08-19T04:30", 49.980, 1.230, "engaged"),
            ("1942-08-19T06:00", 49.950, 1.150, 0.5)]),
        ("lw", "Luftwaffe (JG 2, JG 26, KG 2)", "X", "air group", "Hugo Sperrle", [
            ("1942-08-19T05:00", 49.880, 1.090), ("1942-08-19T07:00", 49.960, 1.070, "engaged"), ("1942-08-19T10:00", 49.990, 1.060, "engaged"),
            ("1942-08-19T13:00", 50.050, 1.050, "engaged")]),
    ],
    lines=[],
    places=[
        ("Dieppe", 49.925, 1.080), ("Casino", 49.929, 1.072), ("Red Beach", 49.928, 1.082), ("White Beach", 49.929, 1.072),
        ("Blue Beach (Puys)", 49.937, 1.122), ("Green Beach (Pourville)", 49.917, 1.030), ("Orange Beaches (Vasterival)", 49.915, 0.960),
        ("Yellow Beaches (Berneval)", 49.960, 1.190), ("Hess battery (Varengeville)", 49.908, 0.966), ("Goebbels battery", 49.952, 1.205),
        ("Quatre-Vents farm", 49.900, 1.050), ("St-Aubin airfield", 49.885, 1.085), ("Arques-la-Bataille", 49.880, 1.128), ("Scie river bridge", 49.915, 1.031),
    ],
)

KASSERINE = dict(
    id="battle-of-kasserine-pass", n="Battle of Kasserine Pass",
    box=[8.00, 34.35, 9.90, 35.70], start="1943-02-14T06:00", end="1943-02-25T12:00",
    src="Howe, Northwest Africa: Seizing the Initiative in the West (US Army, 1957); Blumenson, Kasserine Pass (1967); Atkinson, An Army at Dawn (2002); Calhoun, Kasserine Pass 1943 (Osprey)",
    phases=[
        ("1943-02-14T06:00", "Frühlingswind", "Behind a sandstorm, the 10th and 21st Panzer Divisions of von Arnim's 5th Panzer Army strike through the Faïd Pass and around the south of the US positions at Sidi Bou Zid. Combat Command A of the 1st Armored Division is overrun; American infantry on the isolated hills of Djebel Lessouda and Djebel Ksaira are cut off."),
        ("1943-02-15T12:00", "Combat Command C destroyed", "A counterattack by Combat Command C across open plain toward Sidi Bou Zid runs into German tanks and anti-tank guns and loses most of a tank battalion. Colonel Drake's 168th Infantry on Djebel Ksaira tries to break out on foot at night; most are captured. In two days the 1st Armored Division loses some 100 tanks."),
        ("1943-02-17T12:00", "Sbeitla and Gafsa", "The Americans abandon Sbeitla, where Combat Command B covers the retreat, and Gafsa and Feriana in the south, together with their airfields. Rommel, his Afrikakorps group having occupied Gafsa, urges a deep thrust through Tebessa against the Allied supply base. The Comando Supremo approves a shorter thrust north toward Le Kef."),
        ("1943-02-19T06:00", "Into the pass", "Rommel attacks the Kasserine Pass, held by Colonel Stark's improvised force of the 26th Infantry, the 19th Engineer Regiment and supporting units, and toward Sbiba, where British and American troops block the road. Mist, rain and stubborn defence on the heights hold the Afrikakorps' assault group throughout the first day."),
        ("1943-02-20T12:00", "The pass breaks", "With the 10th Panzer Division's battle group and Italian Centauro tanks thrown in, and Nebelwerfer rockets fired for the first time in Africa, the defence of the pass collapses in the afternoon. American engineers and infantry stream back in disorder. Panzers push north toward Thala and west toward Djebel Hamra and Tebessa."),
        ("1943-02-21T18:00", "Thala", "The British 26th Armoured Brigade under Brigadier Dunphie fights a series of delaying actions up the Thala road, losing many tanks. That evening a German column led by a captured Valentine tank gets inside the Thala position, but is beaten off in close fighting. Overnight the 9th Infantry Division's artillery arrives after a 1,300 km march."),
        ("1943-02-22T06:00", "The guns at Thala and Djebel Hamra", "At dawn 48 American guns of the 9th Division artillery join the British in pounding the German assembly areas before Thala, and Rommel does not renew the attack there. Toward Tebessa, Combat Command B and the 16th Infantry hold the Bou Chebka pass and Djebel Hamra, beating off the Afrikakorps group."),
        ("1943-02-23T12:00", "Rommel withdraws", "Recognising that the Allies have been reinforced, Rommel breaks off the offensive on 22 February and withdraws through the pass, laying mines. The Allies, slow to follow, reoccupy the pass on the 25th. US losses exceed 6,000 men and 180 tanks. Eisenhower relieves Fredendall and puts George Patton in command of II Corps."),
    ],
    units=[
        ("pd10", "10th Panzer Division", "X", "division", "Fritz von Broich", [
            ("1943-02-14T06:00", 34.950, 9.680, "engaged"), ("1943-02-15T12:00", 34.880, 9.500, "engaged"), ("1943-02-17T12:00", 35.230, 9.130, "engaged"),
            ("1943-02-20T12:00", 35.230, 8.770, "engaged"), ("1943-02-21T18:00", 35.500, 8.680, "engaged"), ("1943-02-23T12:00", 35.220, 8.760)]),
        ("pd21", "21st Panzer Division", "X", "division", "Hans-Georg Hildebrandt", [
            ("1943-02-14T06:00", 34.780, 9.550, "engaged"), ("1943-02-15T12:00", 34.870, 9.470, "engaged"), ("1943-02-17T12:00", 35.240, 9.130, "engaged"),
            ("1943-02-20T12:00", 35.450, 9.050, "engaged"), ("1943-02-23T12:00", 35.300, 9.150)]),
        ("dak", "Deutsches Afrikakorps assault group", "X", "division", "Erwin Rommel / Kurt von Liebenstein", [
            ("1943-02-15T12:00", 34.420, 8.780), ("1943-02-17T12:00", 34.950, 8.570, "engaged"), ("1943-02-19T06:00", 35.200, 8.790, "engaged"),
            ("1943-02-22T06:00", 35.280, 8.580, "engaged"), ("1943-02-23T12:00", 35.170, 8.830)]),
        ("cen", "Italian 131st Armoured Division Centauro", "X", "division", "Giorgio Carlo Calvi di Bergolo", [
            ("1943-02-15T12:00", 34.450, 8.800), ("1943-02-17T12:00", 34.900, 8.600), ("1943-02-20T12:00", 35.220, 8.760, "engaged"),
            ("1943-02-22T06:00", 35.260, 8.650, "engaged"), ("1943-02-25T12:00", 35.150, 8.850)]),
        ("ii", "US II Corps (headquarters)", "A", "corps", "Lloyd Fredendall", [
            ("1943-02-14T06:00", 35.380, 8.230), ("1943-02-19T06:00", 35.380, 8.230), ("1943-02-22T06:00", 35.380, 8.230), ("1943-02-25T12:00", 35.380, 8.230)]),
        ("ad1", "US 1st Armored Division", "A", "division", "Orlando Ward", [
            ("1943-02-14T06:00", 35.230, 9.130), ("1943-02-17T12:00", 35.200, 8.900, "engaged"), ("1943-02-20T12:00", 35.300, 8.500),
            ("1943-02-22T06:00", 35.300, 8.580, "engaged"), ("1943-02-25T12:00", 35.250, 8.650)]),
        ("cca", "Combat Command A", "A", "brigade", "Raymond McQuillin", [
            ("1943-02-14T06:00", 34.870, 9.500, "engaged"), ("1943-02-15T12:00", 35.000, 9.300, 0.3), ("1943-02-17T12:00", 35.230, 9.100, 0.3),
            ("1943-02-20T12:00", 35.350, 8.600, 0.3)]),
        ("ccb", "Combat Command B", "A", "brigade", "Paul Robinett", [
            ("1943-02-14T06:00", 35.600, 9.300), ("1943-02-17T12:00", 35.230, 9.120, "engaged"), ("1943-02-20T12:00", 35.350, 8.550),
            ("1943-02-22T06:00", 35.270, 8.600, "engaged"), ("1943-02-25T12:00", 35.220, 8.740)]),
        ("ccc", "Combat Command C", "A", "brigade", "Robert Stack / James Alger", [
            ("1943-02-14T18:00", 35.100, 9.250), ("1943-02-15T12:00", 34.900, 9.480, "engaged"), ("1943-02-15T18:00", 34.950, 9.350, "routed"),
            ("1943-02-17T12:00", 35.200, 9.100, 0.2)]),
        ("i168", "168th Infantry Regiment", "A", "regiment", "Thomas Drake", [
            ("1943-02-14T06:00", 34.820, 9.480, "engaged"), ("1943-02-15T12:00", 34.820, 9.480, "surrounded"), ("1943-02-17T06:00", 34.850, 9.400, "routed"),
            ("1943-02-18T12:00", 34.850, 9.400, "routed")]),
        ("stk", "Stark Force (26th Infantry and 19th Engineers)", "A", "regiment", "Alexander Stark", [
            ("1943-02-18T18:00", 35.240, 8.760), ("1943-02-19T06:00", 35.230, 8.760, "engaged"), ("1943-02-20T12:00", 35.240, 8.750, "routed"),
            ("1943-02-21T18:00", 35.330, 8.620, 0.3)]),
        ("ab26", "British 26th Armoured Brigade (Gore and Dunphie)", "A", "brigade", "Charles Dunphie", [
            ("1943-02-19T06:00", 35.500, 8.700), ("1943-02-20T12:00", 35.300, 8.730, "engaged"), ("1943-02-21T18:00", 35.540, 8.680, "engaged"),
            ("1943-02-22T06:00", 35.570, 8.670, 0.4), ("1943-02-25T12:00", 35.400, 8.700)]),
        ("d9a", "US 9th Infantry Division artillery", "A", "regiment", "S. LeRoy Irwin", [
            ("1943-02-21T18:00", 35.650, 8.500), ("1943-02-22T06:00", 35.570, 8.670, "engaged"), ("1943-02-23T12:00", 35.560, 8.670, "engaged"),
            ("1943-02-25T12:00", 35.450, 8.700)]),
        ("gds1", "British 1st Guards Brigade", "A", "brigade", "Richard Copland-Griffiths", [
            ("1943-02-17T12:00", 35.600, 9.100), ("1943-02-19T06:00", 35.540, 9.070, "engaged"), ("1943-02-21T18:00", 35.540, 9.070, "engaged"),
            ("1943-02-25T12:00", 35.450, 9.100)]),
        ("id34", "US 34th Infantry Division", "A", "division", "Charles Ryder", [
            ("1943-02-14T06:00", 35.650, 9.200), ("1943-02-19T06:00", 35.540, 9.040, "engaged"), ("1943-02-21T18:00", 35.540, 9.040, "engaged"),
            ("1943-02-25T12:00", 35.450, 9.050)]),
        ("i16", "16th Infantry Regiment (Bou Chebka)", "A", "regiment", "Henry Cheadle", [
            ("1943-02-20T12:00", 35.200, 8.450), ("1943-02-21T18:00", 35.200, 8.500, "engaged"), ("1943-02-22T06:00", 35.250, 8.550, "engaged"),
            ("1943-02-25T12:00", 35.200, 8.650)]),
    ],
    lines=[
        ("1943-02-14T06:00", "A", [(9.75, 35.30), (9.68, 34.97), (9.55, 34.75), (9.10, 34.50), (8.80, 34.42)]),
        ("1943-02-19T06:00", "A", [(9.30, 35.70), (9.10, 35.55), (8.95, 35.40), (8.76, 35.24), (8.55, 35.15), (8.40, 34.90)]),
        ("1943-02-21T18:00", "X", [(9.10, 35.45), (8.95, 35.35), (8.72, 35.50), (8.65, 35.45), (8.62, 35.28), (8.50, 35.20)]),
    ],
    places=[
        ("Kasserine Pass", 35.235, 8.755), ("Kasserine", 35.170, 8.830), ("Thala", 35.570, 8.670), ("Sbiba", 35.540, 9.070),
        ("Sbeitla", 35.230, 9.130), ("Sidi Bou Zid", 34.870, 9.500), ("Faïd Pass", 34.960, 9.680), ("Djebel Lessouda", 34.930, 9.450),
        ("Djebel Ksaira", 34.810, 9.480), ("Feriana", 34.950, 8.570), ("Gafsa", 34.425, 8.780), ("Tebessa", 35.400, 8.120),
        ("Djebel Hamra", 35.270, 8.620), ("Bou Chebka", 35.180, 8.500), ("Haidra", 35.560, 8.460),
    ],
)
