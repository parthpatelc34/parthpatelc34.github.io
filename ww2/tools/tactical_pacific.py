"""Tactical (unit-by-unit) data: Midway, Iwo Jima, Leyte Gulf.
Midway longitudes west of 180 are written as continuous values below -180 (e.g. 179.4E -> -180.6) so tracks do not wrap."""

MIDWAY = dict(
    id="battle-of-midway", n="Battle of Midway",
    box=[-181.20, 27.40, -175.80, 33.40], start="1942-06-03T09:00", end="1942-06-07T06:00",
    src="Parshall & Tully, Shattered Sword (2005); Lundstrom, The First Team (1984); Morison, History of US Naval Operations vol. IV (1949); Symonds, The Battle of Midway (2011)",
    phases=[
        ("1942-06-03T09:00", "Contact", "A PBY Catalina from Midway sights the Japanese invasion transports some 700 miles to the west-south-west. B-17s from Midway bomb them that afternoon without hits. Nimitz, forewarned by codebreakers at Station Hypo, has placed Task Forces 16 and 17 north-east of Midway at 'Point Luck', where Nagumo does not suspect them."),
        ("1942-06-04T04:30", "Strike on Midway", "Nagumo's four carriers launch 108 aircraft under Lieutenant Joichi Tomonaga against Midway. Search planes are launched, but the cruiser Tone's No. 4 floatplane is delayed by a catapult problem; its sector is the one that holds the American carriers. At 05:34 a PBY reports the carrier force; Fletcher orders Spruance to attack."),
        ("1942-06-04T06:30", "Midway bombed", "Japanese aircraft shatter Midway's Marine fighter squadron and damage installations on Sand and Eastern Islands, but the runway remains usable. Tomonaga signals that a second strike is needed. Midway's own bombers, torpedo planes and B-17s attack the Kido Butai between 07:10 and 08:30 and score no hits, but keep the carriers manoeuvring."),
        ("1942-06-04T07:15", "Nagumo's dilemma", "Nagumo orders his reserve aircraft re-armed with bombs for a second Midway strike. At 07:40 Tone's scout reports enemy ships, and later a carrier. Nagumo reverses the order, choosing to recover the Midway strike before launching a properly armed attack, so his hangars fill with aircraft, fuel and loose ordnance. Spruance has already launched at 07:00."),
        ("1942-06-04T09:20", "Torpedo squadrons", "Torpedo Squadron 8 from Hornet under Lieutenant Commander John Waldron finds the Japanese carriers alone and is wiped out; Ensign George Gay is the only survivor. VT-6 from Enterprise and VT-3 from Yorktown follow, losing most of their planes. No torpedoes hit, but the Zero combat air patrol is drawn down to sea level."),
        ("1942-06-04T10:22", "Five minutes", "Dive bombers arrive almost simultaneously: Enterprise's squadrons under Lieutenant Commander Wade McClusky, having followed the destroyer Arashi, hit Kaga and Akagi, while Yorktown's VB-3 under Maxwell Leslie strikes Soryu. Within minutes three carriers are burning wrecks, their decks crowded with armed and fuelled aircraft."),
        ("1942-06-04T12:00", "Hiryu strikes back", "Rear Admiral Tamon Yamaguchi's Hiryu, steaming apart from the others, launches two strikes. Eighteen Val dive bombers hit Yorktown with three bombs around 12:10; repaired, she is hit by two torpedoes from Tomonaga's torpedo planes at 14:40 and abandoned. Fletcher transfers his flag to the cruiser Astoria and hands tactical command to Spruance."),
        ("1942-06-04T17:00", "Hiryu hit", "A strike of 24 dive bombers from Enterprise, including refugees from Yorktown, hits Hiryu with four bombs at about 17:03. Soryu and Kaga sink that evening. Spruance turns east during the night to avoid a surface battle with Yamamoto's battleships, which are racing toward Midway in hope of a night action."),
        ("1942-06-05T02:55", "Yamamoto cancels", "Akagi is scuttled by Japanese destroyer torpedoes before dawn; Hiryu is scuttled and sinks around 09:00 with Yamaguchi aboard. Yamamoto calls off the Midway operation. The heavy cruisers Mogami and Mikuma collide while evading the US submarine Tambor, and fall behind the retreating force."),
        ("1942-06-06T09:00", "Mikuma sunk", "Aircraft from Enterprise and Hornet attack the crippled cruisers on 6 June, sinking Mikuma and badly damaging Mogami, which escapes. Meanwhile the Japanese submarine I-168 finds the crippled Yorktown under tow and torpedoes her and the destroyer Hammann alongside."),
        ("1942-06-07T05:00", "Yorktown sinks", "Yorktown capsizes and sinks early on 7 June. Japan has lost four fleet carriers, a heavy cruiser, some 250 aircraft and over 3,000 men, including many skilled maintenance crews. The United States has lost Yorktown, Hammann, about 150 aircraft and 307 men. Japan's offensive power in the Pacific is broken."),
    ],
    units=[
        ("akagi", "Akagi (Nagumo's flagship)", "X", "carrier", "Taijiro Aoki", [
            ("1942-06-03T09:00", 32.800, -177.800), ("1942-06-04T04:30", 30.700, -178.900), ("1942-06-04T09:00", 30.550, -179.050, "engaged"),
            ("1942-06-04T10:26", 30.500, -179.130, "engaged"), ("1942-06-05T02:00", 30.500, -179.130, "sunk")]),
        ("kaga", "Kaga", "X", "carrier", "Jisaku Okada", [
            ("1942-06-03T09:00", 32.780, -177.760), ("1942-06-04T04:30", 30.680, -178.860), ("1942-06-04T09:00", 30.530, -179.000, "engaged"),
            ("1942-06-04T10:22", 30.400, -179.200, "engaged"), ("1942-06-04T19:25", 30.330, -179.280, "sunk")]),
        ("soryu", "Soryu", "X", "carrier", "Ryusaku Yanagimoto", [
            ("1942-06-03T09:00", 32.820, -177.740), ("1942-06-04T04:30", 30.720, -178.840), ("1942-06-04T09:00", 30.600, -179.000, "engaged"),
            ("1942-06-04T10:25", 30.640, -179.150, "engaged"), ("1942-06-04T19:13", 30.630, -179.220, "sunk")]),
        ("hiryu", "Hiryu", "X", "carrier", "Tamon Yamaguchi", [
            ("1942-06-03T09:00", 32.840, -177.720), ("1942-06-04T04:30", 30.740, -178.820), ("1942-06-04T11:00", 30.900, -178.900, "engaged"),
            ("1942-06-04T17:03", 31.300, -179.200, "engaged"), ("1942-06-05T09:12", 31.450, -180.620, "sunk")]),
        ("kirishima", "Kirishima and Haruna (BatDiv 3, 2nd section)", "X", "battleship", "Gunichi Mikawa", [
            ("1942-06-03T09:00", 32.750, -177.850), ("1942-06-04T09:00", 30.580, -179.020, "engaged"), ("1942-06-04T17:00", 31.200, -179.150),
            ("1942-06-05T12:00", 31.800, -180.900)]),
        ("tone", "Tone and Chikuma (CruDiv 8)", "X", "cruiser", "Hiroaki Abe", [
            ("1942-06-03T09:00", 32.850, -177.900), ("1942-06-04T05:00", 30.750, -178.850), ("1942-06-04T12:00", 30.950, -178.950, "engaged"),
            ("1942-06-05T12:00", 31.800, -180.800)]),
        ("tomonaga", "First strike wave (Tomonaga)", "X", "air group", "Joichi Tomonaga", [
            ("1942-06-04T04:30", 30.700, -178.900), ("1942-06-04T06:30", 28.210, -177.370, "engaged"), ("1942-06-04T08:40", 30.580, -179.050),
            ("1942-06-04T14:40", 31.900, -177.500, "engaged"), ("1942-06-04T15:30", 31.200, -178.800, 0.2)]),
        ("crudiv7", "Mogami and Mikuma (CruDiv 7)", "X", "cruiser", "Takeo Kurita", [
            ("1942-06-04T12:00", 28.300, -180.200), ("1942-06-05T02:15", 28.400, -179.600, "engaged"), ("1942-06-05T12:00", 28.800, -180.600, 0.6),
            ("1942-06-06T09:00", 29.300, -181.150, "engaged")]),
        ("transports", "Midway Invasion Transport Group", "X", "task force", "Raizo Tanaka", [
            ("1942-06-03T09:00", 27.500, -180.900), ("1942-06-04T04:00", 27.700, -180.100), ("1942-06-04T12:00", 27.700, -180.300),
            ("1942-06-05T06:00", 27.500, -181.100)]),
        ("enterprise", "USS Enterprise (TF 16)", "A", "carrier", "Raymond Spruance", [
            ("1942-06-03T09:00", 32.300, -176.300), ("1942-06-04T07:00", 31.600, -176.500, "engaged"), ("1942-06-04T12:00", 31.800, -176.900),
            ("1942-06-04T17:00", 31.700, -177.150), ("1942-06-05T00:00", 31.900, -176.400), ("1942-06-06T09:00", 30.500, -177.600, "engaged")]),
        ("hornet", "USS Hornet (TF 16)", "A", "carrier", "Marc Mitscher", [
            ("1942-06-03T09:00", 32.330, -176.280), ("1942-06-04T07:00", 31.650, -176.480, "engaged"), ("1942-06-04T12:00", 31.850, -176.880),
            ("1942-06-04T17:00", 31.750, -177.100), ("1942-06-05T00:00", 31.950, -176.380), ("1942-06-06T09:00", 30.550, -177.580, "engaged")]),
        ("yorktown", "USS Yorktown (TF 17)", "A", "carrier", "Frank Jack Fletcher", [
            ("1942-06-03T09:00", 32.400, -176.100), ("1942-06-04T08:38", 32.100, -176.300, "engaged"), ("1942-06-04T12:10", 32.200, -176.700, "engaged"),
            ("1942-06-04T14:42", 32.200, -176.750, "engaged"), ("1942-06-06T13:36", 30.700, -176.500, "engaged"), ("1942-06-07T05:01", 30.600, -176.570, "sunk")]),
        ("mcclusky", "Enterprise Air Group (McClusky)", "A", "air group", "Wade McClusky", [
            ("1942-06-04T07:45", 31.600, -176.500), ("1942-06-04T09:20", 30.300, -178.800), ("1942-06-04T10:22", 30.450, -179.150, "engaged"),
            ("1942-06-04T11:50", 31.700, -176.800, 0.5)]),
        ("vt8", "Torpedo Squadron 8 (Hornet)", "A", "air group", "John Waldron", [
            ("1942-06-04T07:55", 31.650, -176.480), ("1942-06-04T08:30", 31.200, -177.600), ("1942-06-04T09:20", 30.600, -178.950, "engaged"),
            ("1942-06-04T09:40", 30.600, -179.000, "sunk")]),
        ("vb3", "Bombing Squadron 3 (Yorktown)", "A", "air group", "Maxwell Leslie", [
            ("1942-06-04T08:40", 32.100, -176.300), ("1942-06-04T09:30", 31.300, -177.800), ("1942-06-04T10:25", 30.640, -179.130, "engaged"),
            ("1942-06-04T11:30", 32.000, -176.600)]),
        ("midway_air", "Midway air garrison (MAG-22 and Army bombers)", "A", "air group", "Cyril Simard", [
            ("1942-06-03T09:00", 28.210, -177.370), ("1942-06-04T06:30", 28.210, -177.370, "engaged"), ("1942-06-04T07:55", 30.600, -179.000, "engaged"),
            ("1942-06-04T10:00", 28.210, -177.370, 0.4), ("1942-06-05T08:00", 28.700, -179.700, "engaged")]),
        ("nautilus", "USS Nautilus (submarine)", "A", "submarine", "William Brockman", [
            ("1942-06-04T04:00", 30.200, -178.600), ("1942-06-04T08:00", 30.550, -179.020, "engaged"), ("1942-06-04T14:00", 30.380, -179.250, "engaged"),
            ("1942-06-05T12:00", 30.200, -179.000)]),
        ("hammann", "USS Hammann", "A", "destroyer group", "Arnold True", [
            ("1942-06-03T09:00", 32.400, -176.080), ("1942-06-04T15:00", 32.150, -176.750), ("1942-06-06T06:00", 30.700, -176.480),
            ("1942-06-06T13:36", 30.700, -176.500, "sunk")]),
    ],
    lines=[],
    places=[
        ("Midway Atoll (Sand and Eastern Islands)", 28.208, -177.375), ("Kure Atoll", 28.420, -178.330), ("Point Luck (TF 16/17 rendezvous)", 32.000, -176.000),
        ("Kaga sinks", 30.330, -179.280), ("Akagi scuttled", 30.500, -179.130), ("Soryu sinks", 30.630, -179.220), ("Hiryu scuttled", 31.450, -180.620),
        ("Yorktown hit by Hiryu's strikes", 32.200, -176.750), ("Yorktown sinks", 30.600, -176.570), ("Mogami–Mikuma collision", 28.400, -179.600),
        ("Mikuma attacked", 29.300, -181.150), ("Japanese launch point 04:30", 30.700, -178.900),
    ],
)

IWO = dict(
    id="battle-of-iwo-jima", n="Battle of Iwo Jima",
    box=[141.255, 24.735, 141.375, 24.815], start="1945-02-19T06:40", end="1945-03-26T18:00",
    src="Bartley, Iwo Jima: Amphibious Epic (USMC Historical Branch, 1954); Garand & Strobridge, Western Pacific Operations (USMC, 1971); Alexander, Closing In (1994); Burrell, The Ghosts of Iwo Jima (2006)",
    phases=[
        ("1945-02-19T06:40", "Pre-landing bombardment", "After three days of naval gunfire, battleships including Tennessee, Idaho, Nevada and Texas open the final bombardment off the south-east coast. General Tadamichi Kuribayashi has forbidden beach defence and banzai charges: his 21,000 men wait in 18 km of tunnels, pillboxes and caves, many untouched by the shelling."),
        ("1945-02-19T09:00", "H-Hour", "The 4th and 5th Marine Divisions land abreast on two kilometres of black volcanic ash beaches, Green and Red (5th) and Yellow and Blue (4th). Vehicles bog down in the soft terraces. After about an hour, as the beaches fill, Japanese artillery and mortars on Suribachi and the northern plateau open a devastating fire. By nightfall 30,000 Marines are ashore; 2,400 are casualties."),
        ("1945-02-19T10:35", "Across the neck", "The 1st Battalion, 28th Marines, races across the island's narrowest point, about 700 metres, reaching the west coast by 10:35 and cutting off Mount Suribachi. The 27th Marines push to the edge of Airfield No. 1, while the 4th Division's 23rd and 25th Marines grind into the defences near the Quarry on the right flank."),
        ("1945-02-23T10:20", "Flag on Suribachi", "After three days of fighting at the base of the volcano, a patrol of E Company, 2nd Battalion, 28th Marines, raises a small flag on the summit at 10:20. Around noon a larger replacement is raised and photographed by Joe Rosenthal. Navy Secretary Forrestal, watching from the beach, remarks that it means a Marine Corps for the next 500 years."),
        ("1945-02-24T09:00", "3rd Division into the centre", "The 3rd Marine Division, its 21st Marines landed on the 21st, attacks up the centre across Airfield No. 2 in a fierce battle for the cross-runway area. The main defensive belt, anchored on Hill 382, Turkey Knob and the Amphitheater in the 4th Division zone, becomes known as the 'Meat Grinder'."),
        ("1945-03-01T08:00", "Hill 382 and Motoyama", "The 3rd Division takes the ruins of Motoyama village and Hill 362-B's surroundings and pushes toward Airfield No. 3. The 4th Division seizes Hill 382 after a week of fighting that costs it thousands of men. On 4 March the first crippled B-29, Dinah Might, lands on Airfield No. 1, the first of some 2,250 emergency landings by war's end."),
        ("1945-03-07T05:00", "Night attack on Hill 362-C", "The 3rd Division mounts a rare pre-dawn attack without preparatory fire toward Hill 362-C, gaining surprise. The 5th Division fights up the west coast through Nishi Ridge and Hill 362-A. Kuribayashi's defenders are cut into separate pockets, but still resist from interconnected caves."),
        ("1945-03-09T12:00", "To the sea", "A patrol of the 3rd Marine Division reaches the north-east coast on 9 March and sends back a canteen of seawater, splitting the defenders. On 8–9 March Japanese naval troops under Captain Inouye mount a large night attack against the 4th Division; nearly 800 are killed. The 4th Division clears the 'Cushman's Pocket' area by mid-March."),
        ("1945-03-16T18:00", "Island declared secure", "The island is officially declared secured on 16 March, though the 5th Division is still fighting into the gorge near Kitano Point, where Kuribayashi has his final command post. Only about 1,500 Japanese remain. The Army's 147th Infantry Regiment begins taking over garrison duties."),
        ("1945-03-26T05:15", "Last attack", "Before dawn on 26 March some 300 Japanese survivors attack Army Air Force and Seabee camps near Airfield No. 2, killing about 50 airmen before being wiped out. Kuribayashi probably died around this time. Nearly all 21,000 defenders are dead; 216 are captured. American casualties total about 26,000, including 6,800 killed."),
    ],
    units=[
        ("mar4", "4th Marine Division", "A", "division", "Clifton Cates", [
            ("1945-02-19T09:00", 24.770, 141.310, "engaged"), ("1945-02-21T12:00", 24.775, 141.312, "engaged"), ("1945-02-26T12:00", 24.783, 141.330, "engaged"),
            ("1945-03-03T12:00", 24.792, 141.335, "engaged"), ("1945-03-10T12:00", 24.790, 141.345, "engaged"), ("1945-03-16T18:00", 24.795, 141.348, 0.45)]),
        ("mar5", "5th Marine Division", "A", "division", "Keller Rockey", [
            ("1945-02-19T09:00", 24.758, 141.296, "engaged"), ("1945-02-21T12:00", 24.768, 141.295, "engaged"), ("1945-02-26T12:00", 24.782, 141.300, "engaged"),
            ("1945-03-05T12:00", 24.795, 141.305, "engaged"), ("1945-03-16T12:00", 24.805, 141.310, "engaged"), ("1945-03-26T12:00", 24.805, 141.313, 0.4)]),
        ("mar3", "3rd Marine Division", "A", "division", "Graves Erskine", [
            ("1945-02-21T12:00", 24.765, 141.300), ("1945-02-24T09:00", 24.778, 141.312, "engaged"), ("1945-03-01T08:00", 24.788, 141.318, "engaged"),
            ("1945-03-07T05:00", 24.795, 141.322, "engaged"), ("1945-03-09T12:00", 24.800, 141.330, "engaged"), ("1945-03-16T18:00", 24.798, 141.325, 0.5)]),
        ("r28", "28th Marine Regiment", "A", "regiment", "Harry Liversedge", [
            ("1945-02-19T09:00", 24.756, 141.293, "engaged"), ("1945-02-19T10:35", 24.756, 141.285, "engaged"), ("1945-02-23T10:20", 24.751, 141.289, "engaged"),
            ("1945-03-05T12:00", 24.796, 141.300, "engaged"), ("1945-03-16T12:00", 24.806, 141.307, "engaged")]),
        ("r27", "27th Marine Regiment", "A", "regiment", "Thomas Wornham", [
            ("1945-02-19T09:00", 24.760, 141.298, "engaged"), ("1945-02-20T12:00", 24.768, 141.295, "engaged"), ("1945-02-26T12:00", 24.785, 141.298, "engaged"),
            ("1945-03-10T12:00", 24.800, 141.305, "engaged"), ("1945-03-20T12:00", 24.806, 141.311, 0.35)]),
        ("r23", "23rd Marine Regiment", "A", "regiment", "Walter Wensinger", [
            ("1945-02-19T09:00", 24.765, 141.305, "engaged"), ("1945-02-20T12:00", 24.773, 141.306, "engaged"), ("1945-02-26T12:00", 24.785, 141.325, "engaged"),
            ("1945-03-03T12:00", 24.792, 141.333, "engaged"), ("1945-03-12T12:00", 24.793, 141.345, 0.4)]),
        ("r25", "25th Marine Regiment", "A", "regiment", "John Lanigan", [
            ("1945-02-19T09:00", 24.771, 141.316, "engaged"), ("1945-02-20T12:00", 24.774, 141.320, "engaged"), ("1945-02-28T12:00", 24.783, 141.338, "engaged"),
            ("1945-03-08T12:00", 24.788, 141.348, "engaged"), ("1945-03-14T12:00", 24.792, 141.352, 0.4)]),
        ("r21", "21st Marine Regiment", "A", "regiment", "Hartnoll Withers", [
            ("1945-02-21T12:00", 24.768, 141.303), ("1945-02-24T09:00", 24.780, 141.312, "engaged"), ("1945-03-01T08:00", 24.790, 141.318, "engaged"),
            ("1945-03-09T12:00", 24.800, 141.332, "engaged"), ("1945-03-16T18:00", 24.800, 141.330, 0.45)]),
        ("tennessee", "USS Tennessee", "A", "battleship", "Andrew Mayer", [
            ("1945-02-19T06:40", 24.760, 141.355), ("1945-02-21T12:00", 24.775, 141.365), ("1945-03-01T12:00", 24.790, 141.370), ("1945-03-07T12:00", 24.780, 141.370)]),
        ("a147", "US Army 147th Infantry Regiment", "A", "regiment", "Robert Johnson", [
            ("1945-03-20T12:00", 24.765, 141.300), ("1945-03-22T12:00", 24.785, 141.315, "engaged"), ("1945-03-24T12:00", 24.795, 141.320, "engaged"),
            ("1945-03-26T12:00", 24.790, 141.318, "engaged")]),
        ("x109", "109th Division (Kuribayashi HQ)", "X", "division", "Tadamichi Kuribayashi", [
            ("1945-02-19T06:40", 24.800, 141.310), ("1945-03-01T12:00", 24.803, 141.312, "engaged"), ("1945-03-10T12:00", 24.805, 141.312, "surrounded"),
            ("1945-03-17T12:00", 24.807, 141.311, "surrounded"), ("1945-03-26T05:15", 24.780, 141.305, "routed")]),
        ("x145", "145th Infantry Regiment", "X", "regiment", "Masuo Ikeda", [
            ("1945-02-19T06:40", 24.782, 141.300), ("1945-02-24T12:00", 24.783, 141.305, "engaged"), ("1945-03-02T12:00", 24.795, 141.305, "engaged"),
            ("1945-03-10T12:00", 24.802, 141.308, "surrounded"), ("1945-03-20T12:00", 24.806, 141.310, "routed")]),
        ("suribachi", "Suribachi garrison (312th Independent Infantry Bn and naval units)", "X", "battalion", "Kanehiko Atsuchi", [
            ("1945-02-19T06:40", 24.752, 141.290), ("1945-02-19T12:00", 24.754, 141.291, "engaged"), ("1945-02-21T12:00", 24.752, 141.289, "surrounded"),
            ("1945-02-23T10:20", 24.751, 141.289, "routed")]),
        ("mixbde2", "2nd Mixed Brigade", "X", "brigade", "Sadasue Senda", [
            ("1945-02-19T06:40", 24.785, 141.330), ("1945-02-25T12:00", 24.787, 141.335, "engaged"), ("1945-03-03T12:00", 24.790, 141.342, "engaged"),
            ("1945-03-09T00:00", 24.792, 141.345, "engaged"), ("1945-03-14T12:00", 24.793, 141.350, "routed")]),
        ("tank26", "26th Tank Regiment", "X", "regiment", "Takeichi Nishi", [
            ("1945-02-19T06:40", 24.795, 141.320), ("1945-02-25T12:00", 24.790, 141.322, "engaged"), ("1945-03-07T12:00", 24.797, 141.328, "engaged"),
            ("1945-03-12T12:00", 24.800, 141.335, "surrounded"), ("1945-03-21T12:00", 24.800, 141.338, "routed")]),
        ("navy", "Naval Guard Force (Ichimaru)", "X", "regiment", "Toshinosuke Ichimaru", [
            ("1945-02-19T06:40", 24.797, 141.315), ("1945-03-01T12:00", 24.800, 141.318, "engaged"), ("1945-03-08T23:00", 24.790, 141.335, "engaged"),
            ("1945-03-17T12:00", 24.807, 141.313, "surrounded"), ("1945-03-26T05:15", 24.780, 141.305, "routed")]),
    ],
    lines=[
        ("1945-02-19T18:00", "A", [(141.283, 24.756), (141.295, 24.770), (141.305, 24.772), (141.316, 24.775)]),
        ("1945-02-23T12:00", "A", [(141.285, 24.772), (141.298, 24.778), (141.308, 24.778), (141.322, 24.778)]),
        ("1945-03-01T12:00", "A", [(141.290, 24.786), (141.303, 24.790), (141.316, 24.790), (141.328, 24.786), (141.340, 24.782)]),
        ("1945-03-10T12:00", "A", [(141.297, 24.796), (141.306, 24.800), (141.320, 24.800), (141.332, 24.802), (141.345, 24.792), (141.350, 24.786)]),
        ("1945-03-16T18:00", "A", [(141.300, 24.802), (141.308, 24.805), (141.316, 24.806), (141.322, 24.805)]),
    ],
    places=[
        ("Mount Suribachi", 24.751, 141.289), ("Green Beach", 24.755, 141.294), ("Red Beaches", 24.761, 141.299), ("Yellow Beaches", 24.766, 141.306),
        ("Blue Beaches", 24.771, 141.313), ("The Quarry", 24.775, 141.320), ("Airfield No. 1 (Chidori)", 24.773, 141.297), ("Airfield No. 2 (Motoyama)", 24.786, 141.316),
        ("Airfield No. 3 (unfinished)", 24.798, 141.330), ("Motoyama village", 24.792, 141.320), ("Hill 382", 24.787, 141.334), ("Turkey Knob and the Amphitheater", 24.785, 141.338),
        ("Hill 362-A", 24.790, 141.302), ("Nishi Ridge", 24.794, 141.304), ("Hill 362-C", 24.800, 141.330), ("Cushman's Pocket", 24.797, 141.325),
        ("Tachiiwa Point", 24.790, 141.352), ("Kitano Point", 24.810, 141.311), ("Kuribayashi's last command post (the Gorge)", 24.806, 141.311),
    ],
)

LEYTE = dict(
    id="battle-of-leyte-gulf", n="Battle of Leyte Gulf",
    box=[116.80, 8.60, 127.20, 20.20], start="1944-10-23T01:00", end="1944-10-26T18:00",
    src="Morison, History of US Naval Operations vol. XII: Leyte (1958); Cutler, The Battle of Leyte Gulf (1994); Hornfischer, The Last Stand of the Tin Can Sailors (2004); Tully, Battle of Surigao Strait (2009)",
    phases=[
        ("1944-10-23T01:00", "Palawan Passage", "Admiral Takeo Kurita's Centre Force, five battleships including Yamato and Musashi with ten heavy cruisers, steams north-east from Brunei through the Palawan Passage to attack the American landings at Leyte. Shortly after midnight the US submarines Darter and Dace detect it; at dawn they torpedo three heavy cruisers, sinking Atago, Kurita's flagship, and Maya. Kurita swims to a destroyer."),
        ("1944-10-24T08:00", "Sibuyan Sea", "Halsey's Third Fleet carriers find Kurita entering the Sibuyan Sea and launch wave after wave of strikes. Land-based Japanese aircraft from Luzon hit Sherman's group to the north, and a single bomb starts fires that later detonate the light carrier Princeton's torpedo magazine, badly damaging the cruiser Birmingham alongside."),
        ("1944-10-24T19:35", "Musashi sinks", "Hit by some 19 torpedoes and 17 bombs, the super-battleship Musashi capsizes and sinks with over 1,000 of her crew. Kurita turns west, then, after dark, turns back east toward San Bernardino Strait. Halsey, believing Centre Force crippled and having found Ozawa's carriers to the north, takes all three available carrier groups and his battleships north."),
        ("1944-10-25T03:00", "Surigao Strait", "Vice Admiral Nishimura's Southern Force, battleships Yamashiro and Fuso with a cruiser and four destroyers, enters Surigao Strait. PT boats and destroyer torpedo attacks sink Fuso and three destroyers. At 03:51 Oldendorf's six old battleships, five of them Pearl Harbor survivors, 'cross the T' and open fire by radar; Yamashiro sinks at 04:19 with Nishimura."),
        ("1944-10-25T04:30", "Shima retreats", "Vice Admiral Shima's Second Striking Force follows Nishimura into the strait, finds burning wreckage, fires torpedoes at radar shadows and collides with the damaged Mogami before retiring. It is the last battleship-versus-battleship action in history. American aircraft and ships pursue the cripples at dawn."),
        ("1944-10-25T06:45", "Off Samar", "Kurita's Centre Force, having passed unopposed through San Bernardino Strait, surprises Rear Admiral Clifton Sprague's Taffy 3, six escort carriers with three destroyers and four destroyer escorts. Sprague runs east into a rain squall, launches every aircraft and calls for help. Yamato opens fire at 17 miles, the first time her 18.1-inch guns are fired against an enemy ship."),
        ("1944-10-25T07:30", "Tin can sailors", "The destroyers Johnston, Hoel and Heermann and the destroyer escort Samuel B. Roberts charge the Japanese battleships and cruisers with torpedoes and 5-inch guns. Johnston, Hoel and Samuel B. Roberts are sunk. Torpedoes cripple the heavy cruiser Kumano, and Yamato is forced to turn away from the fight. Aircraft from Taffies 2 and 3 attack relentlessly."),
        ("1944-10-25T08:00", "Cape Engaño", "Far to the north, Halsey's carriers strike Vice Admiral Ozawa's Northern Force, the decoy built around four carriers with few aircraft. During the day Zuikaku, the last survivor of the Pearl Harbor attack, Zuiho, Chitose and Chiyoda are all sunk. A signal from Nimitz, 'Where is, repeat, where is Task Force Thirty Four, the world wonders', reaches Halsey around 10:00."),
        ("1944-10-25T09:11", "Kurita breaks off", "Gambier Bay, the only American carrier sunk by naval gunfire in the war, goes down at 09:07. Three Japanese heavy cruisers are lost to air and destroyer attacks. Uncertain of what he faces and with his formation scattered, Kurita turns north at 09:11 and later abandons his attack on Leyte Gulf. The first organised kamikaze attacks hit the escort carriers; St. Lo sinks."),
        ("1944-10-25T11:15", "Halsey turns south", "Halsey turns the fast battleships of Task Force 34 south at 11:15 to help Kinkaid, leaving Mitscher's carriers to finish Ozawa. The battleships arrive off San Bernardino Strait shortly after midnight, about three hours after Kurita has passed back through it; only the straggling destroyer Nowaki is caught and sunk."),
        ("1944-10-26T08:30", "Pursuit and aftermath", "American aircraft pursue Kurita's retreating force across the Sibuyan Sea, sinking the light cruiser Noshiro. Japan has lost four carriers, three battleships, ten cruisers and eleven destroyers, and some 10,000 men; the Imperial Navy can no longer fight as a fleet. US losses are one light carrier, two escort carriers, two destroyers, a destroyer escort and about 3,000 men."),
    ],
    units=[
        ("yamato", "Yamato (Centre Force)", "X", "battleship", "Takeo Kurita", [
            ("1944-10-23T01:00", 9.200, 117.300), ("1944-10-23T12:00", 10.300, 118.300), ("1944-10-24T08:00", 12.300, 121.800, "engaged"),
            ("1944-10-24T17:15", 12.800, 122.600), ("1944-10-25T00:35", 12.550, 124.200), ("1944-10-25T06:45", 11.700, 126.000, "engaged"),
            ("1944-10-25T09:11", 11.500, 126.100, "engaged"), ("1944-10-25T21:30", 12.550, 124.200), ("1944-10-26T08:30", 12.200, 122.300, "engaged")]),
        ("musashi", "Musashi", "X", "battleship", "Toshihira Inoguchi", [
            ("1944-10-23T01:00", 9.180, 117.280), ("1944-10-23T12:00", 10.280, 118.280), ("1944-10-24T10:30", 12.500, 122.100, "engaged"),
            ("1944-10-24T15:30", 12.800, 122.500, "engaged"), ("1944-10-24T19:35", 12.833, 122.583, "sunk")]),
        ("atago", "Atago and Maya", "X", "cruiser", "Takeo Kurita", [
            ("1944-10-23T01:00", 9.250, 117.320), ("1944-10-23T05:00", 9.470, 117.280), ("1944-10-23T06:33", 9.470, 117.280, "engaged"),
            ("1944-10-23T06:53", 9.470, 117.280, "sunk")]),
        ("kongo", "Kongo and Haruna (Centre Force)", "X", "battleship", "Yoshio Suzuki", [
            ("1944-10-23T12:00", 10.250, 118.250), ("1944-10-24T12:00", 12.600, 122.200, "engaged"), ("1944-10-25T00:35", 12.560, 124.220),
            ("1944-10-25T07:30", 11.650, 126.100, "engaged"), ("1944-10-25T21:30", 12.560, 124.220), ("1944-10-26T12:00", 12.000, 121.500)]),
        ("cruisers", "Centre Force heavy cruisers (Chokai, Chikuma, Suzuya, Kumano, Haguro, Tone)", "X", "cruiser", "Kazutaka Shiraishi", [
            ("1944-10-23T12:00", 10.320, 118.320), ("1944-10-24T12:00", 12.650, 122.300, "engaged"), ("1944-10-25T00:35", 12.540, 124.180),
            ("1944-10-25T07:30", 11.500, 126.150, "engaged"), ("1944-10-25T09:30", 11.400, 126.200, 0.5), ("1944-10-26T12:00", 12.100, 121.700, 0.4)]),
        ("yamashiro", "Yamashiro and Fuso (Southern Force)", "X", "battleship", "Shoji Nishimura", [
            ("1944-10-23T01:00", 8.700, 119.500), ("1944-10-24T09:00", 8.800, 122.500, "engaged"), ("1944-10-24T23:00", 9.700, 124.800),
            ("1944-10-25T03:00", 10.050, 125.350, "engaged"), ("1944-10-25T04:19", 10.230, 125.380, "sunk")]),
        ("shima", "Second Striking Force (Nachi, Ashigara)", "X", "cruiser", "Kiyohide Shima", [
            ("1944-10-23T12:00", 11.800, 120.000), ("1944-10-24T12:00", 9.300, 123.000), ("1944-10-25T04:00", 10.100, 125.350, "engaged"),
            ("1944-10-25T08:00", 9.500, 125.100), ("1944-10-26T12:00", 8.800, 122.000)]),
        ("zuikaku", "Zuikaku (Northern Force flagship)", "X", "carrier", "Jisaburo Ozawa", [
            ("1944-10-23T12:00", 20.000, 126.500), ("1944-10-24T12:00", 18.800, 126.400, "engaged"), ("1944-10-25T08:00", 19.300, 125.800, "engaged"),
            ("1944-10-25T14:14", 19.333, 125.250, "sunk")]),
        ("zuiho", "Zuiho, Chitose and Chiyoda", "X", "carrier", "Jisaburo Ozawa", [
            ("1944-10-23T12:00", 20.050, 126.550), ("1944-10-24T12:00", 18.850, 126.450, "engaged"), ("1944-10-25T08:00", 19.250, 126.000, "engaged"),
            ("1944-10-25T09:37", 19.330, 126.250, "engaged"), ("1944-10-25T16:55", 19.300, 126.300, "sunk")]),
        ("isehyuga", "Ise and Hyuga (hybrid battleship-carriers)", "X", "battleship", "Chiaki Matsuda", [
            ("1944-10-23T12:00", 20.100, 126.600), ("1944-10-24T12:00", 18.900, 126.500), ("1944-10-25T12:00", 19.400, 126.000, "engaged"),
            ("1944-10-26T12:00", 20.150, 125.000)]),
        ("darter", "USS Darter and USS Dace (submarines)", "A", "submarine", "David McClintock", [
            ("1944-10-23T01:00", 9.600, 117.400), ("1944-10-23T06:33", 9.480, 117.270, "engaged"), ("1944-10-24T00:00", 9.400, 116.950),
            ("1944-10-25T12:00", 9.600, 117.000)]),
        ("tg383", "TG 38.3 (Sherman) with Princeton", "A", "task force", "Frederick Sherman", [
            ("1944-10-23T12:00", 15.000, 124.500), ("1944-10-24T09:38", 15.350, 123.500, "engaged"), ("1944-10-24T17:24", 15.350, 123.520, "engaged"),
            ("1944-10-25T08:00", 18.000, 126.100, "engaged"), ("1944-10-26T12:00", 16.500, 126.000)]),
        ("tg382", "TG 38.2 (Bogan) with Intrepid", "A", "task force", "Gerald Bogan", [
            ("1944-10-23T12:00", 13.000, 125.800), ("1944-10-24T08:00", 13.100, 125.600, "engaged"), ("1944-10-25T08:00", 17.800, 126.300, "engaged"),
            ("1944-10-26T08:30", 13.200, 125.700, "engaged")]),
        ("tg384", "TG 38.4 (Davison) with Enterprise and Franklin", "A", "task force", "Ralph Davison", [
            ("1944-10-23T12:00", 11.500, 126.300), ("1944-10-24T12:00", 12.200, 126.000, "engaged"), ("1944-10-25T08:00", 17.700, 126.500, "engaged"),
            ("1944-10-26T08:30", 13.000, 125.900, "engaged")]),
        ("tf34", "TF 34 (Lee): Iowa and New Jersey with Halsey", "A", "battleship", "Willis Lee", [
            ("1944-10-24T12:00", 13.200, 125.700), ("1944-10-25T08:00", 17.500, 126.300), ("1944-10-25T11:15", 18.200, 126.300),
            ("1944-10-26T01:00", 12.650, 124.600, "engaged"), ("1944-10-26T12:00", 12.900, 125.300)]),
        ("oldendorf", "TG 77.2 (Oldendorf): West Virginia, Tennessee, California, Maryland, Mississippi, Pennsylvania", "A", "battleship", "Jesse Oldendorf", [
            ("1944-10-23T12:00", 10.900, 125.250), ("1944-10-24T22:00", 10.580, 125.420), ("1944-10-25T03:51", 10.550, 125.400, "engaged"),
            ("1944-10-25T06:00", 10.300, 125.400, "engaged"), ("1944-10-26T12:00", 10.800, 125.250)]),
        ("taffy3", "Taffy 3 escort carriers (Sprague)", "A", "carrier", "Clifton Sprague", [
            ("1944-10-23T12:00", 11.000, 126.000), ("1944-10-25T06:45", 11.700, 126.250, "engaged"), ("1944-10-25T08:00", 11.500, 126.000, "engaged"),
            ("1944-10-25T09:30", 11.100, 125.900, "engaged"), ("1944-10-25T11:00", 11.000, 125.800, "engaged"), ("1944-10-26T12:00", 10.500, 126.000, 0.6)]),
        ("tincans", "Taffy 3 screen: Johnston, Hoel, Heermann, Samuel B. Roberts", "A", "destroyer group", "Ernest Evans", [
            ("1944-10-25T06:45", 11.720, 126.230), ("1944-10-25T07:30", 11.650, 126.150, "engaged"), ("1944-10-25T08:55", 11.450, 126.050, "engaged"),
            ("1944-10-25T10:10", 11.450, 126.050, "sunk")]),
        ("gambier", "USS Gambier Bay", "A", "carrier", "Walter Viewig", [
            ("1944-10-25T06:45", 11.700, 126.260, "engaged"), ("1944-10-25T08:10", 11.420, 126.150, "engaged"), ("1944-10-25T08:45", 11.330, 126.200, "engaged"),
            ("1944-10-25T09:07", 11.317, 126.200, "sunk")]),
        ("taffy2", "Taffy 2 escort carriers (Stump)", "A", "carrier", "Felix Stump", [
            ("1944-10-23T12:00", 10.800, 126.100), ("1944-10-25T07:00", 11.000, 126.150, "engaged"), ("1944-10-25T12:00", 10.900, 126.000, "engaged"),
            ("1944-10-26T08:30", 10.700, 126.000, "engaged")]),
        ("amphib", "Seventh Fleet amphibious shipping off Leyte (Kinkaid)", "A", "task force", "Thomas Kinkaid", [
            ("1944-10-23T01:00", 11.050, 125.100), ("1944-10-24T12:00", 11.000, 125.100, "engaged"), ("1944-10-25T09:00", 11.000, 125.100),
            ("1944-10-26T12:00", 11.000, 125.100)]),
    ],
    lines=[],
    places=[
        ("Palawan Passage (Atago sunk)", 9.470, 117.280), ("Sibuyan Sea (Musashi sunk)", 12.833, 122.583), ("San Bernardino Strait", 12.550, 124.200),
        ("Surigao Strait", 10.300, 125.400), ("Yamashiro sinks", 10.230, 125.380), ("Leyte Gulf", 10.900, 125.250), ("Tacloban", 11.244, 125.004),
        ("Dulag", 10.953, 125.031), ("Off Samar (Taffy 3 action)", 11.600, 126.150), ("Gambier Bay sinks", 11.317, 126.200),
        ("Princeton sinks", 15.350, 123.520), ("Cape Engaño (Luzon)", 18.580, 122.140), ("Zuikaku sinks", 19.333, 125.250),
        ("Mindoro Strait", 12.700, 120.700), ("Homonhon Island", 10.730, 125.720), ("Suluan Island", 10.750, 125.950),
    ],
)

BATTLES = [MIDWAY, IWO, LEYTE]
