"""Tactical (unit-by-unit) data: Stalingrad, Kursk, Second El Alamein.
Coordinates approximate; armies/corps are placed at their headquarters or main axis of effort."""

STALINGRAD = dict(
    id="battle-of-stalingrad", n="Battle of Stalingrad",
    box=[42.50, 47.50, 45.00, 49.80], start="1942-08-23T06:00", end="1943-02-02T18:00",
    src="Glantz & House, To the Gates of Stalingrad / Endgame at Stalingrad (2009–14); Beevor, Stalingrad (1998); Ziemke & Bauer, Moscow to Stalingrad (US Army, 1987); Chuikov, The Beginning of the Road (1959)",
    phases=[
        ("1942-08-23T06:00", "To the Volga", "The XIV Panzer Corps bursts out of its Don bridgehead at Vertyachy and drives 60 km across the steppe, reaching the Volga at Rynok north of Stalingrad by late afternoon. That evening Luftflotte 4 launches a massive raid that sets the city ablaze and kills thousands of civilians. Hoth's 4th Panzer Army closes from the south-west via Abganerovo."),
        ("1942-09-13T06:00", "Assault on the city", "After the Soviet 62nd and 64th Armies are forced back into the city, Paulus's 6th Army launches its first general assault. The 71st and 295th Infantry Divisions push toward the central landing stage and Mamayev Kurgan; Chuikov, newly appointed to command the 62nd Army, moves his headquarters to a bunker in the Tsaritsa gorge, then onto the Volga bank."),
        ("1942-09-15T03:00", "Rodimtsev crosses", "The 13th Guards Rifle Division under Alexander Rodimtsev crosses the Volga under fire on the night of 14–15 September and lands at the central ferry. It retakes Mamayev Kurgan and fights for the main railway station, which changes hands many times. Of 10,000 men, only some 320 will survive the battle unwounded."),
        ("1942-09-22T12:00", "Grain elevator and the south", "German troops clear the southern districts, taking the giant grain elevator after days of fighting, and reach the Volga near the Tsaritsa, splitting the 62nd Army from the 64th at Kuporosnoye. Sergeant Pavlov's platoon occupies a four-storey building on 9 January Square that it will hold for 58 days."),
        ("1942-10-14T06:00", "The factory district", "Paulus launches his largest assault, with five divisions supported by hundreds of tanks and Stukas, against the Tractor Factory. It falls on 15 October, splitting the 62nd Army again; Colonel Gorokhov's group is cut off near Rynok and Spartanovka. Fighting moves to the Barrikady gun factory and Red October steel works in ruins only a few hundred metres from the river."),
        ("1942-11-11T06:30", "Hubertus", "Paulus's final offensive, using specialist pioneer battalions, gains the Volga bank south of the Barrikady, leaving Lyudnikov's 138th Rifle Division on an island of ground 700 metres wide. The 62nd Army now holds only scattered bridgeheads on the river's edge, but the Volga begins to freeze and Soviet reserves are massing in secret on the flanks."),
        ("1942-11-19T07:20", "Operation Uranus: north", "In freezing fog, 3,500 guns open the counteroffensive. Romanenko's 5th Tank Army and Chistyakov's 21st Army break through the Romanian 3rd Army from the Serafimovich and Kletskaya bridgeheads on the Don. Romanian troops fight hard in places but lack anti-tank weapons; the XLVIII Panzer Corps, the only reserve, is too weak to restore the front."),
        ("1942-11-20T10:00", "Uranus: south", "South of the city, Yeremenko's Stalingrad Front attacks the Romanian 4th Army between the lakes Sarpa, Tsatsa and Barmantsak. The 51st and 57th Armies break through, and Volsky's 4th Mechanised and 13th Tank Corps head north-west across the steppe toward Sovetsky and the Don."),
        ("1942-11-23T16:00", "Encirclement at Kalach", "On 22 November the 26th Tank Corps seizes the Don bridge at Kalach in a coup de main with headlights blazing. On the 23rd, the 4th Tank Corps from the north and the 4th Mechanised Corps from the south meet at Sovetsky. Some 290,000 Axis troops of the 6th Army and part of the 4th Panzer Army are surrounded. Hitler forbids a breakout, trusting Göring's promise of an airlift."),
        ("1942-12-12T05:00", "Winter Storm", "Manstein's relief attempt begins from Kotelnikovo. Hoth's LVII Panzer Corps, led by the 6th Panzer Division, advances 120 km against stiff resistance and reaches the Myshkova River, some 48 km from the pocket, on 19 December. Paulus does not break out. Malinovsky's 2nd Guards Army arrives to block, and the Soviet Little Saturn offensive threatens the whole southern wing."),
        ("1942-12-24T06:00", "Relief fails", "Little Saturn smashes the Italian 8th Army on the middle Don and Badanov's 24th Tank Corps raids the Tatsinskaya airfield, a key airlift base. Manstein must withdraw the 6th Panzer Division; Hoth's corps falls back from the Myshkova. Inside the pocket, starvation, frostbite and typhus spread; the airlift delivers only a fraction of the 300 tonnes a day needed."),
        ("1943-01-10T08:05", "Operation Ring", "After Paulus rejects a surrender ultimatum, Rokossovsky's Don Front, with seven armies, attacks from the west. Pitomnik, the main airfield, falls on 16 January and Gumrak on the 22nd, ending effective air supply. Tens of thousands of wounded lie in cellars without care as the pocket shrinks toward the ruined city."),
        ("1943-01-26T09:00", "Pocket split", "The 21st Army links with Rodimtsev's division near the Red October settlement and Mamayev Kurgan, splitting the pocket in two. Paulus moves into the basement of the Univermag department store on Red Square. Hitler promotes him to field marshal on 30 January, expecting that no German field marshal will surrender."),
        ("1943-02-02T12:00", "Surrender", "Paulus surrenders the southern pocket on 31 January; General Strecker's XI Corps in the Tractor Factory gives up on 2 February. About 91,000 men go into captivity, of whom only around 5,000 return home. Axis losses in the campaign approach 800,000 killed, wounded and captured; Soviet military casualties exceed one million."),
    ],
    units=[
        ("a6", "German 6th Army (headquarters)", "X", "army", "Friedrich Paulus", [
            ("1942-08-23T06:00", 48.900, 43.650), ("1942-09-13T06:00", 48.780, 44.150), ("1942-11-22T12:00", 48.700, 44.000, "surrounded"),
            ("1942-12-20T12:00", 48.780, 44.380, "surrounded"), ("1943-01-22T12:00", 48.720, 44.450, "surrounded"), ("1943-01-31T07:00", 48.708, 44.517, "routed")]),
        ("li", "LI Army Corps", "X", "corps", "Walther von Seydlitz-Kurzbach", [
            ("1942-08-25T12:00", 48.780, 44.200), ("1942-09-13T06:00", 48.730, 44.450, "engaged"), ("1942-10-14T06:00", 48.775, 44.560, "engaged"),
            ("1942-11-11T06:30", 48.770, 44.570, "engaged"), ("1942-12-20T12:00", 48.740, 44.500, "surrounded"), ("1943-01-31T12:00", 48.710, 44.515, "routed")]),
        ("xiv", "XIV Panzer Corps", "X", "corps", "Gustav von Wietersheim / Hans-Valentin Hube", [
            ("1942-08-23T06:00", 48.900, 43.700, "engaged"), ("1942-08-23T16:00", 48.860, 44.560, "engaged"), ("1942-10-14T06:00", 48.850, 44.450, "engaged"),
            ("1942-11-25T12:00", 48.700, 43.900, "surrounded"), ("1943-01-20T12:00", 48.780, 44.350, "surrounded"), ("1943-02-02T12:00", 48.800, 44.580, "routed")]),
        ("pz4", "4th Panzer Army", "X", "army", "Hermann Hoth", [
            ("1942-08-23T06:00", 48.150, 44.300, "engaged"), ("1942-09-10T12:00", 48.580, 44.450, "engaged"), ("1942-11-20T12:00", 48.300, 44.300, "routed"),
            ("1942-11-26T12:00", 47.700, 43.200), ("1942-12-19T12:00", 48.000, 43.900, "engaged"), ("1942-12-29T12:00", 47.630, 43.150, "routed")]),
        ("lvii", "LVII Panzer Corps (Winter Storm)", "X", "corps", "Friedrich Kirchner", [
            ("1942-12-12T05:00", 47.630, 43.150, "engaged"), ("1942-12-15T12:00", 47.850, 43.550, "engaged"), ("1942-12-19T12:00", 48.000, 43.900, "engaged"),
            ("1942-12-24T12:00", 47.950, 43.750, "engaged"), ("1942-12-29T12:00", 47.630, 43.150, "routed")]),
        ("rom3", "Romanian 3rd Army", "X", "army", "Petre Dumitrescu", [
            ("1942-10-10T12:00", 49.500, 43.000), ("1942-11-19T07:20", 49.450, 43.000, "engaged"), ("1942-11-21T12:00", 49.200, 42.900, "routed"),
            ("1942-11-25T12:00", 49.150, 42.700, "surrounded"), ("1942-12-15T12:00", 49.300, 42.550, 0.3)]),
        ("rom4", "Romanian 4th Army", "X", "army", "Constantin Constantinescu", [
            ("1942-10-10T12:00", 48.150, 44.550), ("1942-11-20T10:00", 48.150, 44.500, "engaged"), ("1942-11-22T12:00", 47.900, 44.000, "routed"),
            ("1942-12-15T12:00", 47.700, 43.400, 0.3)]),
        ("xlviii", "XLVIII Panzer Corps", "X", "corps", "Ferdinand Heim", [
            ("1942-11-18T12:00", 49.250, 42.750), ("1942-11-20T12:00", 49.350, 42.900, "engaged"), ("1942-11-23T12:00", 49.150, 42.650, "routed"),
            ("1942-12-10T12:00", 48.900, 42.600, 0.4)]),
        ("a62", "62nd Army", "A", "army", "Vasily Chuikov", [
            ("1942-08-23T06:00", 48.750, 43.900, "engaged"), ("1942-09-13T06:00", 48.735, 44.470, "engaged"), ("1942-10-14T06:00", 48.760, 44.560, "engaged"),
            ("1942-11-11T06:30", 48.755, 44.570, "engaged"), ("1942-12-20T12:00", 48.750, 44.555, "engaged"), ("1943-02-02T12:00", 48.780, 44.570, 0.3)]),
        ("gds13", "13th Guards Rifle Division", "A", "division", "Alexander Rodimtsev", [
            ("1942-09-14T20:00", 48.705, 44.540), ("1942-09-15T03:00", 48.708, 44.525, "engaged"), ("1942-09-16T12:00", 48.742, 44.537, "engaged"),
            ("1942-09-22T12:00", 48.712, 44.520, "engaged"), ("1942-11-20T12:00", 48.715, 44.525, 0.15), ("1943-01-26T09:00", 48.735, 44.530, "engaged")]),
        ("a64", "64th Army", "A", "army", "Mikhail Shumilov", [
            ("1942-08-23T06:00", 48.250, 44.250, "engaged"), ("1942-09-13T06:00", 48.590, 44.500, "engaged"), ("1942-11-20T12:00", 48.580, 44.450, "engaged"),
            ("1943-01-10T08:05", 48.600, 44.350, "engaged"), ("1943-01-31T07:00", 48.700, 44.500, "engaged")]),
        ("a5t", "5th Tank Army", "A", "army", "Prokofy Romanenko", [
            ("1942-11-18T12:00", 49.580, 42.730), ("1942-11-19T07:20", 49.500, 42.800, "engaged"), ("1942-11-20T12:00", 49.250, 42.950, "engaged"),
            ("1942-11-22T12:00", 48.900, 43.300, "engaged"), ("1942-11-23T16:00", 48.680, 43.530, "engaged"), ("1942-12-10T12:00", 48.800, 42.700, "engaged")]),
        ("a21", "21st Army", "A", "army", "Ivan Chistyakov", [
            ("1942-11-18T12:00", 49.310, 43.070), ("1942-11-19T07:20", 49.300, 43.100, "engaged"), ("1942-11-22T12:00", 48.950, 43.500, "engaged"),
            ("1943-01-10T08:05", 48.700, 43.850, "engaged"), ("1943-01-26T09:00", 48.745, 44.520, "engaged")]),
        ("tc4", "4th Tank Corps", "A", "corps", "Andrei Kravchenko", [
            ("1942-11-19T12:00", 49.300, 43.100, "engaged"), ("1942-11-21T12:00", 49.000, 43.450, "engaged"), ("1942-11-22T18:00", 48.750, 43.550),
            ("1942-11-23T16:00", 48.620, 43.600, "engaged")]),
        ("tc26", "26th Tank Corps", "A", "corps", "Alexei Rodin", [
            ("1942-11-19T12:00", 49.500, 42.850, "engaged"), ("1942-11-21T12:00", 49.050, 43.250), ("1942-11-22T06:00", 48.690, 43.530, "engaged"),
            ("1942-11-23T16:00", 48.650, 43.550)]),
        ("mc4", "4th Mechanised Corps", "A", "corps", "Vasily Volsky", [
            ("1942-11-20T10:00", 48.150, 44.400, "engaged"), ("1942-11-21T12:00", 48.250, 44.000, "engaged"), ("1942-11-22T12:00", 48.450, 43.750),
            ("1942-11-23T16:00", 48.620, 43.600, "engaged")]),
        ("a51", "51st Army", "A", "army", "Nikolai Trufanov", [
            ("1942-11-19T12:00", 48.000, 44.650), ("1942-11-20T10:00", 47.950, 44.550, "engaged"), ("1942-11-25T12:00", 47.800, 43.900, "engaged"),
            ("1942-12-15T12:00", 47.850, 43.600, "engaged"), ("1942-12-29T12:00", 47.630, 43.150, "engaged")]),
        ("a57", "57th Army", "A", "army", "Fyodor Tolbukhin", [
            ("1942-11-19T12:00", 48.300, 44.550), ("1942-11-20T10:00", 48.250, 44.450, "engaged"), ("1942-11-25T12:00", 48.400, 44.000, "engaged"),
            ("1943-01-10T08:05", 48.550, 44.150, "engaged"), ("1943-01-31T07:00", 48.680, 44.480, "engaged")]),
        ("gds2", "2nd Guards Army", "A", "army", "Rodion Malinovsky", [
            ("1942-12-14T12:00", 48.500, 43.700), ("1942-12-19T12:00", 48.050, 43.900, "engaged"), ("1942-12-24T06:00", 47.950, 43.750, "engaged"),
            ("1942-12-29T12:00", 47.630, 43.150, "engaged")]),
        ("a65", "65th Army", "A", "army", "Pavel Batov", [
            ("1942-11-19T07:20", 49.250, 43.300, "engaged"), ("1942-11-25T12:00", 49.000, 43.700, "engaged"), ("1943-01-10T08:05", 48.800, 43.950, "engaged"),
            ("1943-01-22T12:00", 48.800, 44.350, "engaged"), ("1943-02-02T12:00", 48.800, 44.550, "engaged")]),
    ],
    lines=[
        ("1942-09-13T06:00", "A", [(44.56, 48.86), (44.45, 48.80), (44.43, 48.75), (44.42, 48.70), (44.45, 48.62), (44.48, 48.57)]),
        ("1942-10-14T06:00", "A", [(44.56, 48.86), (44.56, 48.80), (44.545, 48.76), (44.53, 48.74), (44.525, 48.72)]),
        ("1942-11-18T12:00", "A", [(44.575, 48.795), (44.575, 48.770), (44.555, 48.750), (44.540, 48.740), (44.530, 48.720)]),
        ("1942-11-18T12:00", "X", [(42.55, 49.58), (42.75, 49.55), (43.07, 49.35), (43.40, 49.30), (43.80, 49.10), (44.25, 48.95), (44.56, 48.86)]),
        ("1942-11-23T16:00", "X", [(43.95, 48.92), (43.60, 48.85), (43.50, 48.70), (43.75, 48.55), (44.15, 48.55), (44.45, 48.60), (44.55, 48.75), (44.56, 48.86), (44.30, 48.95), (43.95, 48.92)]),
        ("1943-01-10T08:00", "X", [(44.00, 48.85), (43.90, 48.75), (44.05, 48.58), (44.40, 48.60), (44.55, 48.75), (44.56, 48.86), (44.30, 48.92), (44.00, 48.85)]),
        ("1943-01-24T12:00", "X", [(44.35, 48.82), (44.38, 48.72), (44.45, 48.66), (44.52, 48.69), (44.57, 48.78), (44.56, 48.85), (44.45, 48.85), (44.35, 48.82)]),
    ],
    places=[
        ("Stalingrad central station", 48.708, 44.517), ("Mamayev Kurgan", 48.742, 44.537), ("Grain elevator", 48.692, 44.506),
        ("Pavlov's House", 48.716, 44.531), ("Tractor Factory", 48.800, 44.580), ("Barrikady factory", 48.775, 44.565), ("Red October factory", 48.755, 44.550),
        ("Univermag (Paulus HQ)", 48.708, 44.515), ("Rynok", 48.860, 44.560), ("Beketovka", 48.590, 44.510), ("Pitomnik airfield", 48.700, 44.260),
        ("Gumrak airfield", 48.790, 44.370), ("Kalach-on-Don bridge", 48.690, 43.530), ("Sovetsky", 48.620, 43.610), ("Vertyachy", 48.950, 43.700),
        ("Serafimovich", 49.578, 42.733), ("Kletskaya", 49.313, 43.065), ("Abganerovo", 48.130, 44.320), ("Lake Sarpa", 48.100, 44.600),
        ("Kotelnikovo", 47.633, 43.150), ("Myshkova River (Vasilyevka)", 48.000, 43.900), ("Karpovka", 48.700, 44.080),
    ],
)

KURSK = dict(
    id="battle-of-kursk", n="Battle of Kursk (Operation Citadel)",
    box=[35.40, 50.40, 37.30, 53.10], start="1943-07-04T16:00", end="1943-07-23T23:59",
    src="Glantz & House, The Battle of Kursk (1999); Zamulin, Demolishing the Myth (2011); Frieser et al., Germany and the Second World War vol. VIII (2007); Clark, Kursk (2011)",
    phases=[
        ("1943-07-04T16:00", "Preliminaries", "After months of delay while Hitler waited for Panthers and Ferdinands, Army Group South probes the Soviet outpost line near Butovo and Gertsovka. The Soviets, warned by intelligence of the start date, have built eight defensive belts up to 300 km deep, with over 1.3 million men, 3,400 tanks and 500,000 mines along the salient."),
        ("1943-07-05T02:20", "Soviet spoiling barrage", "Warned by prisoners of the exact hour, the Central and Voronezh Fronts fire a pre-emptive counter-barrage against German assembly areas. Soviet air raids on German airfields are detected and broken up. At dawn Model's 9th Army attacks the northern face and Hoth's 4th Panzer Army and Army Detachment Kempf the southern face."),
        ("1943-07-06T12:00", "North: Ponyri and Olkhovatka", "Model's XLVII and XLI Panzer Corps, with Tigers and the new Ferdinand tank destroyers, gain only about 8–12 km against Pukhov's 13th Army. Rokossovsky commits Rodin's 2nd Tank Army. The railway station at Ponyri, the 'Stalingrad of Kursk', changes hands repeatedly, and the ridge at Olkhovatka, the key to Kursk from the north, holds."),
        ("1943-07-07T12:00", "South: breaking the first belts", "On the southern face, the II SS Panzer Corps (Leibstandarte, Das Reich, Totenkopf) breaks the first two lines of Chistyakov's 6th Guards Army and advances up the Oboyan road. The XLVIII Panzer Corps with Grossdeutschland and the new Panthers, which suffer breakdowns and mine losses, battles through Cherkasskoye toward Syrtsevo."),
        ("1943-07-09T12:00", "Toward Oboyan and the Psel", "Katukov's 1st Tank Army, dug in on the Oboyan road, halts the XLVIII Panzer Corps near Verkhopenye. Hausser's SS corps turns north-east toward Prokhorovka. Kempf's III Panzer Corps, slowed east of the Donets by Shumilov's 7th Guards Army, falls days behind schedule and cannot protect the SS corps' right flank."),
        ("1943-07-10T12:00", "North stalls", "Model's offensive has bogged down. The 9th Army has lost some 20,000 men and hundreds of armoured vehicles and gained only around 12 km. On 10 July the Western Allies land in Sicily, and Hitler begins to look for forces to send south."),
        ("1943-07-11T12:00", "Psel bridgehead", "Totenkopf establishes a bridgehead over the Psel near Krasny Oktyabr, and Leibstandarte takes the Komsomolets state farm and the approach to Prokhorovka. Vatutin brings up Rotmistrov's 5th Guards Tank Army and Zhadov's 5th Guards Army from the Steppe Front reserve for a counterstroke the next morning."),
        ("1943-07-12T08:30", "Prokhorovka", "Rotmistrov's tank corps attack Leibstandarte head-on across a narrow corridor between the Psel and the railway embankment. Soviet T-34s and T-70s charge into massed fire; the 29th Tank Corps loses most of its tanks, many in a Soviet anti-tank ditch. The SS loses relatively few tanks, but its advance is halted. Further north the Bryansk and Western Fronts launch Operation Kutuzov against Orel."),
        ("1943-07-13T12:00", "Hitler calls off Citadel", "Meeting Kluge and Manstein at Rastenburg, Hitler orders Citadel stopped because of Sicily and the Orel crisis. Model's 9th Army must turn north to save its rear. Manstein is allowed to continue briefly in the south in Operation Roland to destroy Soviet forces between the SS corps and III Panzer Corps."),
        ("1943-07-16T12:00", "Southern withdrawal", "Operation Roland gains little. On 16 July the II SS Panzer Corps is ordered to pull back to its start lines, and Leibstandarte is ordered to Italy, leaving its tanks behind. The Voronezh Front follows up, but its armour is badly depleted after Prokhorovka."),
        ("1943-07-23T12:00", "Back to the start", "By 23 July the Germans in the south are back on their 5 July start line. The northern face falls back as Model fights Operation Kutuzov. On 3 August the Soviet Rumyantsev offensive will strike Belgorod and Kharkov. The Wehrmacht never again launches a strategic offensive in the East."),
    ],
    units=[
        ("x9", "9th Army", "X", "army", "Walter Model", [
            ("1943-07-04T16:00", 52.550, 36.300), ("1943-07-05T05:00", 52.450, 36.300, "engaged"), ("1943-07-10T12:00", 52.400, 36.300, "engaged"),
            ("1943-07-15T12:00", 52.550, 36.250), ("1943-07-23T12:00", 52.800, 36.200, "engaged")]),
        ("xlvii", "XLVII Panzer Corps", "X", "corps", "Joachim Lemelsen", [
            ("1943-07-04T16:00", 52.430, 36.150), ("1943-07-06T12:00", 52.320, 36.180, "engaged"), ("1943-07-08T12:00", 52.290, 36.230, "engaged"),
            ("1943-07-12T12:00", 52.300, 36.200, "engaged"), ("1943-07-18T12:00", 52.450, 36.150)]),
        ("xli", "XLI Panzer Corps", "X", "corps", "Josef Harpe", [
            ("1943-07-04T16:00", 52.430, 36.400), ("1943-07-06T12:00", 52.340, 36.330, "engaged"), ("1943-07-09T12:00", 52.310, 36.300, "engaged"),
            ("1943-07-12T12:00", 52.320, 36.310, "engaged"), ("1943-07-18T12:00", 52.450, 36.350)]),
        ("lah", "1st SS Panzer Division Leibstandarte", "X", "division", "Theodor Wisch", [
            ("1943-07-04T16:00", 50.770, 36.300), ("1943-07-06T12:00", 50.880, 36.430, "engaged"), ("1943-07-09T12:00", 50.980, 36.550, "engaged"),
            ("1943-07-11T12:00", 51.020, 36.660, "engaged"), ("1943-07-12T12:00", 51.020, 36.670, "engaged"), ("1943-07-17T12:00", 50.880, 36.430)]),
        ("dasreich", "2nd SS Panzer Division Das Reich", "X", "division", "Walter Krüger", [
            ("1943-07-04T16:00", 50.740, 36.400), ("1943-07-06T12:00", 50.860, 36.480, "engaged"), ("1943-07-10T12:00", 50.950, 36.620, "engaged"),
            ("1943-07-12T12:00", 50.980, 36.700, "engaged"), ("1943-07-15T12:00", 50.950, 36.750, "engaged"), ("1943-07-18T12:00", 50.840, 36.500)]),
        ("totenkopf", "3rd SS Panzer Division Totenkopf", "X", "division", "Hermann Priess", [
            ("1943-07-04T16:00", 50.760, 36.450), ("1943-07-07T12:00", 50.880, 36.500, "engaged"), ("1943-07-10T12:00", 51.030, 36.560, "engaged"),
            ("1943-07-12T12:00", 51.070, 36.640, "engaged"), ("1943-07-16T12:00", 50.950, 36.530), ("1943-07-20T12:00", 50.780, 36.420)]),
        ("gd", "Grossdeutschland Panzergrenadier Division", "X", "division", "Walter Hörnlein", [
            ("1943-07-04T16:00", 50.780, 36.100, "engaged"), ("1943-07-05T12:00", 50.850, 36.050, "engaged"), ("1943-07-08T12:00", 50.950, 36.200, "engaged"),
            ("1943-07-10T12:00", 51.030, 36.180, "engaged"), ("1943-07-14T12:00", 50.990, 36.080, "engaged"), ("1943-07-18T12:00", 50.800, 36.100)]),
        ("xlviii", "XLVIII Panzer Corps", "X", "corps", "Otto von Knobelsdorff", [
            ("1943-07-04T16:00", 50.760, 36.130), ("1943-07-07T12:00", 50.900, 36.150, "engaged"), ("1943-07-10T12:00", 51.000, 36.200, "engaged"),
            ("1943-07-14T12:00", 51.000, 36.150, "engaged"), ("1943-07-20T12:00", 50.780, 36.150)]),
        ("iiipz", "III Panzer Corps (Army Detachment Kempf)", "X", "corps", "Hermann Breith", [
            ("1943-07-04T16:00", 50.580, 36.620), ("1943-07-05T05:00", 50.600, 36.650, "engaged"), ("1943-07-08T12:00", 50.720, 36.780, "engaged"),
            ("1943-07-12T12:00", 50.930, 36.840, "engaged"), ("1943-07-15T12:00", 50.950, 36.780, "engaged"), ("1943-07-20T12:00", 50.650, 36.700)]),
        ("a13", "13th Army", "A", "army", "Nikolai Pukhov", [
            ("1943-07-04T16:00", 52.380, 36.320), ("1943-07-05T05:00", 52.400, 36.320, "engaged"), ("1943-07-08T12:00", 52.300, 36.300, "engaged"),
            ("1943-07-15T12:00", 52.380, 36.320, "engaged"), ("1943-07-23T12:00", 52.500, 36.300, "engaged")]),
        ("ta2", "2nd Tank Army", "A", "army", "Alexei Rodin", [
            ("1943-07-04T16:00", 52.100, 36.200), ("1943-07-06T12:00", 52.270, 36.250, "engaged"), ("1943-07-09T12:00", 52.270, 36.240, "engaged"),
            ("1943-07-15T12:00", 52.350, 36.250, "engaged"), ("1943-07-23T12:00", 52.500, 36.250, "engaged")]),
        ("a70", "70th Army", "A", "army", "Ivan Galanin", [
            ("1943-07-04T16:00", 52.350, 36.050), ("1943-07-06T12:00", 52.300, 36.100, "engaged"), ("1943-07-12T12:00", 52.300, 36.080, "engaged"),
            ("1943-07-23T12:00", 52.450, 36.050, "engaged")]),
        ("gds6", "6th Guards Army", "A", "army", "Ivan Chistyakov", [
            ("1943-07-04T16:00", 50.820, 36.250), ("1943-07-05T05:00", 50.800, 36.250, "engaged"), ("1943-07-07T12:00", 50.930, 36.300, "engaged"),
            ("1943-07-12T12:00", 51.050, 36.300, "engaged"), ("1943-07-23T12:00", 50.800, 36.250, "engaged")]),
        ("gds7", "7th Guards Army", "A", "army", "Mikhail Shumilov", [
            ("1943-07-04T16:00", 50.600, 36.750), ("1943-07-05T05:00", 50.620, 36.700, "engaged"), ("1943-07-09T12:00", 50.720, 36.850, "engaged"),
            ("1943-07-15T12:00", 50.800, 36.880, "engaged"), ("1943-07-23T12:00", 50.630, 36.700, "engaged")]),
        ("ta1", "1st Tank Army", "A", "army", "Mikhail Katukov", [
            ("1943-07-04T16:00", 51.050, 36.300), ("1943-07-06T12:00", 50.960, 36.300, "engaged"), ("1943-07-09T12:00", 51.030, 36.220, "engaged"),
            ("1943-07-12T12:00", 51.020, 36.180, "engaged"), ("1943-07-18T12:00", 50.900, 36.250, 0.5)]),
        ("gta5", "5th Guards Tank Army", "A", "army", "Pavel Rotmistrov", [
            ("1943-07-08T12:00", 51.300, 37.250), ("1943-07-11T12:00", 51.060, 36.800), ("1943-07-12T08:30", 51.040, 36.720, "engaged"),
            ("1943-07-13T12:00", 51.050, 36.760, 0.5), ("1943-07-18T12:00", 50.950, 36.700, "engaged"), ("1943-07-23T12:00", 50.800, 36.550)]),
        ("gds5", "5th Guards Army", "A", "army", "Alexei Zhadov", [
            ("1943-07-08T12:00", 51.250, 37.100), ("1943-07-11T12:00", 51.100, 36.650, "engaged"), ("1943-07-12T08:30", 51.080, 36.620, "engaged"),
            ("1943-07-16T12:00", 51.050, 36.580, "engaged"), ("1943-07-23T12:00", 50.850, 36.450, "engaged")]),
        ("a69", "69th Army", "A", "army", "Vasily Kryuchenkin", [
            ("1943-07-04T16:00", 50.900, 36.900), ("1943-07-10T12:00", 50.950, 36.850, "engaged"), ("1943-07-15T12:00", 50.950, 36.800, "surrounded"),
            ("1943-07-23T12:00", 50.700, 36.750)]),
    ],
    lines=[
        ("1943-07-05T00:00", "A", [(36.00, 52.50), (36.20, 52.45), (36.45, 52.42), (36.60, 52.35)]),
        ("1943-07-10T12:00", "A", [(36.00, 52.40), (36.20, 52.28), (36.30, 52.28), (36.45, 52.34), (36.60, 52.35)]),
        ("1943-07-23T12:00", "A", [(36.00, 52.55), (36.25, 52.55), (36.45, 52.50), (36.60, 52.45)]),
        ("1943-07-05T00:00", "A", [(35.90, 50.75), (36.15, 50.78), (36.35, 50.73), (36.55, 50.62), (36.62, 50.55), (36.75, 50.50)]),
        ("1943-07-09T12:00", "A", [(35.90, 50.80), (36.10, 50.95), (36.20, 51.05), (36.40, 51.00), (36.60, 50.97), (36.70, 50.85), (36.75, 50.70), (36.80, 50.55)]),
        ("1943-07-12T12:00", "A", [(35.90, 50.80), (36.10, 50.97), (36.20, 51.06), (36.45, 51.03), (36.62, 51.08), (36.70, 51.03), (36.80, 50.95), (36.85, 50.90), (36.85, 50.70), (36.80, 50.55)]),
        ("1943-07-23T12:00", "A", [(35.90, 50.75), (36.15, 50.78), (36.35, 50.75), (36.55, 50.65), (36.62, 50.57), (36.75, 50.52)]),
    ],
    places=[
        ("Kursk", 51.730, 36.193), ("Orel", 52.967, 36.069), ("Ponyri station", 52.305, 36.300), ("Olkhovatka", 52.270, 36.250),
        ("Maloarkhangelsk", 52.400, 36.500), ("Teploye", 52.240, 36.170), ("Belgorod", 50.597, 36.588), ("Oboyan", 51.213, 36.276),
        ("Prokhorovka", 51.040, 36.737), ("Komsomolets state farm", 51.010, 36.650), ("Oktyabrsky state farm", 51.030, 36.700),
        ("Psel River (Krasny Oktyabr)", 51.060, 36.620), ("Yakovlevo", 50.860, 36.450), ("Cherkasskoye", 50.860, 36.120),
        ("Butovo", 50.770, 36.100), ("Verkhopenye", 51.020, 36.180), ("Syrtsevo", 50.950, 36.180), ("Rzhavets", 50.930, 36.840),
        ("Teterevino", 50.950, 36.580), ("Shebekino", 50.410, 36.890),
    ],
)

ALAMEIN = dict(
    id="second-battle-of-el-alamein", n="Second Battle of El Alamein",
    box=[28.30, 30.40, 29.10, 31.02], start="1942-10-23T21:40", end="1942-11-05T12:00",
    src="Playfair, The Mediterranean and Middle East vol. IV (1966); Barr, Pendulum of War (2004); Maughan, Tobruk and El Alamein (Australian official history, 1966); Latimer, Alamein (2002)",
    phases=[
        ("1942-10-23T21:40", "Lightfoot barrage", "Under a full moon, 882 guns of the Eighth Army open fire on the Axis line between the coast and the Qattara Depression. Twenty minutes later the infantry of XXX Corps, the 9th Australian, 51st Highland, 2nd New Zealand and 1st South African Divisions, advance through deep minefields the Germans call the 'Devil's Gardens'. Rommel is in Germany on sick leave."),
        ("1942-10-24T03:00", "Corridors through the minefields", "Sappers with mine detectors clear two corridors, northern and southern, for the tanks of X Corps. By dawn the infantry hold much of the Oxalic line on Miteiriya Ridge, but the armour is jammed in the lanes. Stumme, commanding in Rommel's absence, dies of a heart attack under fire; Rommel is ordered back."),
        ("1942-10-24T10:00", "South: XIII Corps diversion", "In the south, Horrocks's XIII Corps with the 7th Armoured and 44th Divisions and the Free French attacks at Himeimat and through the January and February minefields to pin the 21st Panzer and Ariete Divisions. Montgomery's deception, Operation Bertram, with dummy tanks and a fake pipeline, has convinced the Axis that the main blow might come there."),
        ("1942-10-26T12:00", "Crumbling and Kidney Ridge", "Montgomery changes his plan to 'crumbling' the defenders. The 9th Australian Division strikes north toward the coast from Tel el Eisa, taking Point 29. Rommel, back on the 25th, counterattacks with 15th Panzer and Littorio and brings 21st Panzer north, giving up his reserve in the south."),
        ("1942-10-27T06:00", "Outpost Snipe", "The 2nd Battalion, Rifle Brigade, with 19 six-pounder anti-tank guns, holds the 'Snipe' position near Kidney Ridge all day against repeated attacks by German and Italian armour, destroying or disabling some 50 tanks and self-propelled guns. Lt-Col Victor Turner wins the Victoria Cross. Rommel's counterattacks are broken by artillery and the RAF."),
        ("1942-10-28T22:00", "Australians drive north", "The 9th Australian Division attacks north toward the coast road and the railway, creating a salient called the 'Saucer' around Thompson's Post. Rommel shifts the 90th Light and 21st Panzer to meet it, convinced the decisive blow will come along the coast. Australian battalions suffer heavy losses holding the ground through repeated counterattacks."),
        ("1942-11-02T01:05", "Operation Supercharge", "Behind a barrage of 360 guns, two British infantry brigades under New Zealand command advance 4,000 yards west of Kidney Ridge. At dawn the 9th Armoured Brigade charges the Axis gun screen at Tel el Aqqaqir and loses 75 of its 94 tanks, but holds open the breach. The 1st Armoured Division passes through to fight the largest tank battle of the campaign."),
        ("1942-11-02T20:00", "Rommel's armour crippled", "By evening the Afrika Korps is down to about 35 serviceable tanks. Rommel decides to withdraw to Fuka and begins thinning his line. The next day Hitler signals 'victory or death', ordering him to stand fast. Rommel complies reluctantly, delaying the retreat for a crucial day."),
        ("1942-11-04T06:00", "Breakthrough", "The 51st Highland and 4th Indian Divisions break through south of Tel el Aqqaqir before dawn. The Italian XX Corps, with Ariete, Littorio and Trieste, is destroyed fighting to the last. General Ritter von Thoma, commander of the Afrika Korps, is captured by a tank of the 10th Hussars near Tel el Mampsra. Rommel orders a general retreat without waiting for Hitler's assent."),
        ("1942-11-05T06:00", "Pursuit", "Axis forces stream west along the coast road toward Fuka and Mersa Matruh. The unmotorised Italian infantry in the south, including the Folgore paratroopers, are abandoned and surrender. Some 30,000 prisoners are taken. Rain and cautious handling slow the British pursuit; on 8 November Anglo-American forces land in French North Africa."),
    ],
    units=[
        ("aus9", "9th Australian Division", "A", "division", "Leslie Morshead", [
            ("1942-10-23T21:40", 30.890, 28.880, "engaged"), ("1942-10-24T06:00", 30.880, 28.830, "engaged"), ("1942-10-26T12:00", 30.900, 28.800, "engaged"),
            ("1942-10-29T12:00", 30.925, 28.795, "engaged"), ("1942-11-02T12:00", 30.920, 28.800, 0.6), ("1942-11-05T12:00", 30.930, 28.780, 0.6)]),
        ("hd51", "51st (Highland) Division", "A", "division", "Douglas Wimberley", [
            ("1942-10-23T21:40", 30.860, 28.870, "engaged"), ("1942-10-24T06:00", 30.850, 28.800, "engaged"), ("1942-10-28T12:00", 30.845, 28.780, "engaged"),
            ("1942-11-04T04:00", 30.820, 28.700, "engaged"), ("1942-11-05T12:00", 30.850, 28.600)]),
        ("nz2", "2nd New Zealand Division", "A", "division", "Bernard Freyberg", [
            ("1942-10-23T21:40", 30.830, 28.880, "engaged"), ("1942-10-24T06:00", 30.820, 28.790, "engaged"), ("1942-11-02T01:05", 30.840, 28.730, "engaged"),
            ("1942-11-02T08:00", 30.845, 28.690, "engaged"), ("1942-11-05T06:00", 30.900, 28.550)]),
        ("sa1", "1st South African Division", "A", "division", "Dan Pienaar", [
            ("1942-10-23T21:40", 30.810, 28.890, "engaged"), ("1942-10-24T06:00", 30.800, 28.820, "engaged"), ("1942-10-28T12:00", 30.800, 28.810),
            ("1942-11-04T12:00", 30.790, 28.790)]),
        ("ind4", "4th Indian Division", "A", "division", "Francis Tuker", [
            ("1942-10-23T21:40", 30.770, 28.950, "engaged"), ("1942-10-28T12:00", 30.770, 28.940), ("1942-11-03T22:00", 30.810, 28.720),
            ("1942-11-04T04:00", 30.810, 28.680, "engaged")]),
        ("ad1", "1st Armoured Division", "A", "division", "Raymond Briggs", [
            ("1942-10-23T21:40", 30.860, 28.940), ("1942-10-24T06:00", 30.855, 28.800, "engaged"), ("1942-10-27T12:00", 30.850, 28.740, "engaged"),
            ("1942-11-02T08:00", 30.845, 28.690, "engaged"), ("1942-11-04T12:00", 30.850, 28.620, "engaged"), ("1942-11-05T12:00", 30.950, 28.450)]),
        ("ad10", "10th Armoured Division", "A", "division", "Alexander Gatehouse", [
            ("1942-10-23T21:40", 30.830, 28.940), ("1942-10-24T06:00", 30.820, 28.800, "engaged"), ("1942-10-26T12:00", 30.830, 28.790, 0.7),
            ("1942-11-03T12:00", 30.840, 28.700, "engaged"), ("1942-11-05T12:00", 30.900, 28.450)]),
        ("arm9", "9th Armoured Brigade", "A", "brigade", "John Currie", [
            ("1942-10-23T21:40", 30.820, 28.900), ("1942-10-24T06:00", 30.815, 28.790, "engaged"), ("1942-11-02T05:00", 30.845, 28.700, "engaged"),
            ("1942-11-02T08:00", 30.845, 28.670, 0.2), ("1942-11-04T12:00", 30.840, 28.700, 0.25)]),
        ("rb2", "2nd Bn, Rifle Brigade (Snipe)", "A", "battalion", "Victor Turner", [
            ("1942-10-26T23:00", 30.850, 28.760), ("1942-10-27T06:00", 30.855, 28.715, "engaged"), ("1942-10-27T18:00", 30.855, 28.715, "engaged"),
            ("1942-10-28T02:00", 30.850, 28.760, 0.6)]),
        ("ad7", "7th Armoured Division", "A", "division", "John Harding", [
            ("1942-10-23T21:40", 30.540, 28.850, "engaged"), ("1942-10-24T10:00", 30.550, 28.800, "engaged"), ("1942-10-30T12:00", 30.700, 28.900),
            ("1942-11-04T12:00", 30.820, 28.650, "engaged"), ("1942-11-05T12:00", 30.900, 28.400)]),
        ("ff1", "1st Free French Brigade", "A", "brigade", "Marie-Pierre Koenig", [
            ("1942-10-23T21:40", 30.480, 28.740, "engaged"), ("1942-10-24T06:00", 30.470, 28.700, "engaged"), ("1942-10-25T12:00", 30.480, 28.760, 0.7),
            ("1942-11-04T12:00", 30.480, 28.760)]),
        ("pz15", "15th Panzer Division", "X", "division", "Gustav von Vaerst", [
            ("1942-10-23T21:40", 30.860, 28.720), ("1942-10-24T12:00", 30.850, 28.760, "engaged"), ("1942-10-27T12:00", 30.860, 28.720, "engaged"),
            ("1942-11-02T12:00", 30.850, 28.670, "engaged"), ("1942-11-04T12:00", 30.880, 28.600, 0.1), ("1942-11-05T12:00", 31.000, 28.400, "routed")]),
        ("pz21", "21st Panzer Division", "X", "division", "Heinz von Randow", [
            ("1942-10-23T21:40", 30.580, 28.700), ("1942-10-24T12:00", 30.560, 28.780, "engaged"), ("1942-10-27T06:00", 30.840, 28.700, "engaged"),
            ("1942-10-30T12:00", 30.920, 28.760, "engaged"), ("1942-11-02T12:00", 30.850, 28.660, "engaged"), ("1942-11-05T12:00", 31.000, 28.380, "routed")]),
        ("l90", "90th Light Division", "X", "division", "Theodor von Sponeck", [
            ("1942-10-23T21:40", 30.950, 28.650), ("1942-10-26T12:00", 30.920, 28.760, "engaged"), ("1942-10-31T12:00", 30.930, 28.780, "engaged"),
            ("1942-11-04T12:00", 30.950, 28.650, "engaged"), ("1942-11-05T12:00", 31.010, 28.350)]),
        ("l164", "164th Light Division", "X", "division", "Carl-Hans Lungershausen", [
            ("1942-10-23T21:40", 30.880, 28.820, "engaged"), ("1942-10-25T12:00", 30.890, 28.780, "engaged"), ("1942-10-30T12:00", 30.930, 28.790, "engaged"),
            ("1942-11-04T12:00", 30.930, 28.700, "engaged"), ("1942-11-05T12:00", 31.000, 28.420, "routed")]),
        ("ariete", "132nd Armoured Division Ariete", "X", "division", "Francesco Arena", [
            ("1942-10-23T21:40", 30.600, 28.680), ("1942-10-30T12:00", 30.700, 28.680), ("1942-11-03T12:00", 30.820, 28.650, "engaged"),
            ("1942-11-04T12:00", 30.820, 28.620, "routed")]),
        ("littorio", "133rd Armoured Division Littorio", "X", "division", "Gervasio Bitossi", [
            ("1942-10-23T21:40", 30.850, 28.700), ("1942-10-25T12:00", 30.850, 28.750, "engaged"), ("1942-11-02T12:00", 30.840, 28.660, "engaged"),
            ("1942-11-04T12:00", 30.840, 28.630, "routed")]),
        ("trento", "102nd Motorised Division Trento", "X", "division", "Giorgio Masina", [
            ("1942-10-23T21:40", 30.850, 28.820, "engaged"), ("1942-10-24T06:00", 30.840, 28.780, "routed"), ("1942-10-30T12:00", 30.850, 28.740, 0.3),
            ("1942-11-04T12:00", 30.850, 28.700, "routed")]),
        ("folgore", "185th Parachute Division Folgore", "X", "division", "Enrico Frattini", [
            ("1942-10-23T21:40", 30.500, 28.740, "engaged"), ("1942-10-24T06:00", 30.490, 28.720, "engaged"), ("1942-11-02T12:00", 30.520, 28.740),
            ("1942-11-04T12:00", 30.530, 28.650), ("1942-11-05T12:00", 30.550, 28.500, "surrounded")]),
        ("ramcke", "Ramcke Parachute Brigade", "X", "brigade", "Hermann-Bernhard Ramcke", [
            ("1942-10-23T21:40", 30.700, 28.880), ("1942-10-30T12:00", 30.720, 28.850), ("1942-11-03T12:00", 30.700, 28.750),
            ("1942-11-05T12:00", 30.650, 28.450)]),
    ],
    lines=[
        ("1942-10-23T21:00", "X", [(28.88, 30.97), (28.86, 30.88), (28.86, 30.82), (28.88, 30.75), (28.90, 30.65), (28.82, 30.55), (28.75, 30.48), (28.72, 30.42)]),
        ("1942-10-25T12:00", "X", [(28.83, 30.97), (28.81, 30.89), (28.77, 30.85), (28.76, 30.82), (28.83, 30.78), (28.90, 30.65), (28.80, 30.55), (28.72, 30.48), (28.71, 30.42)]),
        ("1942-10-31T12:00", "X", [(28.78, 30.97), (28.79, 30.93), (28.80, 30.90), (28.74, 30.86), (28.73, 30.84), (28.76, 30.80), (28.85, 30.70), (28.80, 30.55), (28.72, 30.48), (28.71, 30.42)]),
        ("1942-11-02T12:00", "X", [(28.78, 30.97), (28.79, 30.93), (28.74, 30.88), (28.67, 30.86), (28.66, 30.84), (28.72, 30.80), (28.83, 30.70), (28.80, 30.55), (28.72, 30.42)]),
        ("1942-11-04T12:00", "X", [(28.70, 30.98), (28.62, 30.90), (28.58, 30.82), (28.60, 30.70), (28.65, 30.55), (28.68, 30.42)]),
    ],
    places=[
        ("El Alamein station", 30.832, 28.955), ("Tel el Eisa", 30.890, 28.830), ("Thompson's Post", 30.925, 28.795), ("Point 29", 30.895, 28.770),
        ("Kidney Ridge", 30.850, 28.740), ("Outpost Snipe", 30.855, 28.715), ("Miteiriya Ridge", 30.825, 28.800), ("Tel el Aqqaqir", 30.840, 28.660),
        ("Rahman track", 30.900, 28.660), ("Sidi Abd el Rahman", 30.960, 28.700), ("Ruweisat Ridge", 30.775, 28.900), ("Deir el Shein", 30.760, 28.820),
        ("Alam Halfa ridge", 30.700, 28.980), ("Munassib depression", 30.600, 28.800), ("Qaret el Himeimat", 30.480, 28.720), ("Tel el Mampsra", 30.870, 28.620),
        ("Ghazal station", 30.985, 28.560), ("El Daba", 31.000, 28.450), ("Qattara Depression edge", 30.420, 28.700),
    ],
)

BATTLES = [STALINGRAD, KURSK, ALAMEIN]
