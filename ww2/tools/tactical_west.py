"""Tactical (unit-by-unit) data: Normandy landings, Battle of the Bulge, Market Garden, Battle of Berlin.
Coordinates are approximate (to ~0.5-1 km) and drawn from standard histories and period maps."""

NORMANDY = dict(
    id="normandy-landings", n="Normandy landings (D-Day)",
    box=[-1.45, 49.12, -0.12, 49.56], start="1944-06-05T22:00", end="1944-06-07T23:59",
    src="Harrison, Cross-Channel Attack (US Army Green Book, 1951); Stacey, The Victory Campaign (1960); Ellis, Victory in the West vol. I (1962); Beevor, D-Day (2009)",
    phases=[
        ("1944-06-05T22:00", "The armada sails", "Nearly 7,000 vessels converge on 'Piccadilly Circus' south of the Isle of Wight and turn down swept channels toward the Bay of the Seine. Eisenhower has committed to 6 June after Group Captain Stagg forecast a brief lull in the storm. German commanders, convinced the weather rules out an invasion, are away; Rommel is in Germany for his wife's birthday."),
        ("1944-06-06T00:16", "Pegasus Bridge", "Six Horsa gliders of the Ox and Bucks Light Infantry under Major John Howard land beside the Caen Canal and Orne bridges at Bénouville and Ranville. Within ten minutes both bridges are taken intact. Shortly afterward the British 6th Airborne Division drops east of the Orne to seize the high ground and destroy bridges over the Dives, guarding the invasion's left flank."),
        ("1944-06-06T01:30", "American airborne drops", "Some 13,000 paratroopers of the US 82nd and 101st Airborne Divisions jump over the Cotentin. Cloud and flak scatter the C-47 formations; many men land miles from their drop zones or drown in the flooded Merderet and Douve valleys. Small mixed groups improvise, cutting phone lines and ambushing patrols, and the confusion leaves German commanders unable to judge the scale of the landings."),
        ("1944-06-06T04:30", "Ste-Mère-Église and Merville", "The 3rd Battalion, 505th Parachute Infantry, takes Ste-Mère-Église, the first French town liberated, cutting the N13 Cherbourg road. East of the Orne, 150 men of the 9th Parachute Battalion under Lt-Col Terence Otway storm the Merville battery. Generalleutnant Falley of the 91st Air Landing Division is killed by paratroopers while returning to his headquarters near Picauville."),
        ("1944-06-06T05:50", "Naval bombardment", "Battleships, cruisers and destroyers open fire on the coastal defences as dawn breaks. USS Nevada and HMS Erebus hit batteries behind Utah, USS Texas shells Pointe du Hoc, and HMS Warspite and Ramillies engage guns at Villerville and Benerville east of Sword. Over 1,000 RAF bombers have struck coastal batteries overnight, but cloud makes the American heavy-bomber strike on Omaha fall harmlessly inland."),
        ("1944-06-06T06:30", "H-Hour: Utah and Omaha", "The US 4th Infantry Division lands at Utah, pushed by current about 2,000 yards south of its intended beach onto a lightly defended stretch; Brigadier General Theodore Roosevelt Jr. decides to 'start the war from right here'. At Omaha, the 1st and 29th Divisions land into intact defences of the 352nd Division. Most amphibious tanks founder, and assault companies are cut down at the shingle."),
        ("1944-06-06T07:10", "Pointe du Hoc", "Three companies of the US 2nd Ranger Battalion under Lt-Col James Rudder scale the 30-metre cliffs at Pointe du Hoc with rocket-fired grapnels and ladders. The casemates are empty; patrols find five of the 155 mm guns hidden in an orchard inland and destroy them with thermite grenades. The Rangers hold the point against counterattacks for two days."),
        ("1944-06-06T07:35", "Gold, Juno and Sword", "Rising tide delays the British and Canadian assaults by up to an hour. The 50th Division lands on Gold at Le Hamel and La Rivière, the Canadian 3rd Division at Courseulles, Bernières and St-Aubin on Juno, and the British 3rd Division at La Brèche on Sword. Specialised armour of the 79th Armoured Division clears obstacles and minefields, and the beaches are mostly cleared within hours."),
        ("1944-06-06T09:00", "Crisis at Omaha", "With troops pinned on the Omaha shingle, Bradley considers diverting follow-up waves elsewhere. Destroyers close to within 1,000 yards of shore to fire point-blank into strongpoints. Small groups led by officers such as Colonel George Taylor ('two kinds of people are staying on this beach…') and Brigadier General Norman Cota climb the bluffs between the draws and begin to work behind the defences."),
        ("1944-06-06T13:00", "Linking up at the Orne", "Lord Lovat's 1st Special Service Brigade, led by piper Bill Millin, marches from Sword and reaches Howard's men at the Bénouville bridge around 13:00, reinforcing 6th Airborne. The British 3rd Division pushes inland toward Caen but is slowed by the Hillman strongpoint near Colleville. On Gold, 47 Royal Marine Commando swings west toward Port-en-Bessin to link with the Americans."),
        ("1944-06-06T16:00", "21st Panzer counterattacks", "The 21st Panzer Division, held back by command confusion until late morning, finally attacks north between Sword and Juno. British anti-tank guns on the Périers ridge knock out its leading tanks near Biéville, but a battlegroup of the 192nd Panzergrenadier Regiment reaches the coast at Lion-sur-Mer around 20:00, the only German force to touch the sea on D-Day."),
        ("1944-06-06T21:00", "Night of D-Day", "Gliders of Operation Mallard land 6th Airlanding Brigade at Ranville; seeing them, the panzers near Lion-sur-Mer pull back to avoid being cut off. By midnight 156,000 Allied troops are ashore. Caen, Bayeux and Carentan remain in German hands, but the beachheads are secure except Omaha, which holds only a shallow strip a mile deep around Vierville, St-Laurent and Colleville."),
        ("1944-06-07T08:00", "Bayeux and the Authie battles", "On 7 June the 50th Division enters Bayeux, the first sizable French town liberated, finding it undamaged. The 12th SS Panzer Division 'Hitlerjugend' arrives northwest of Caen and its 25th Panzergrenadier Regiment under Kurt Meyer strikes the Canadian 9th Brigade at Authie and Buron, driving it back from Carpiquet airfield; Canadian prisoners are later murdered at the Abbaye d'Ardenne."),
        ("1944-06-07T20:00", "Joining the beachheads", "Gold and Juno are now joined, and Juno links with Sword in the following days. Port-en-Bessin falls to 47 Commando on the night of 7–8 June. At Utah, the 4th Division has joined up with the 82nd Airborne at Ste-Mère-Église and repels German attacks from the north; the 101st prepares to attack Carentan to unite Utah with Omaha."),
    ],
    units=[
        ("us4id", "US 4th Infantry Division", "A", "division", "Raymond Barton", [
            ("1944-06-06T06:30", 49.414, -1.172, "engaged"), ("1944-06-06T10:00", 49.405, -1.205), ("1944-06-06T18:00", 49.400, -1.250, 0.95),
            ("1944-06-07T12:00", 49.420, -1.290, 0.92), ("1944-06-07T23:59", 49.440, -1.300, 0.9)]),
        ("us82", "US 82nd Airborne Division", "A", "division", "Matthew Ridgway", [
            ("1944-06-06T01:30", 49.400, -1.340, "engaged"), ("1944-06-06T04:30", 49.408, -1.316, 0.6), ("1944-06-06T18:00", 49.405, -1.330, 0.6),
            ("1944-06-07T12:00", 49.412, -1.320, 0.65), ("1944-06-07T23:59", 49.410, -1.340, 0.65)]),
        ("us101", "US 101st Airborne Division", "A", "division", "Maxwell Taylor", [
            ("1944-06-06T01:30", 49.375, -1.270, "engaged"), ("1944-06-06T07:00", 49.390, -1.225, 0.55), ("1944-06-06T18:00", 49.350, -1.240, 0.6),
            ("1944-06-07T12:00", 49.330, -1.250, 0.65), ("1944-06-07T23:59", 49.320, -1.245, 0.65)]),
        ("us1id", "US 1st Infantry Division", "A", "division", "Clarence Huebner", [
            ("1944-06-06T06:30", 49.362, -0.860, "engaged"), ("1944-06-06T09:00", 49.358, -0.855, 0.6), ("1944-06-06T18:00", 49.345, -0.850, 0.7),
            ("1944-06-07T12:00", 49.325, -0.840, 0.75), ("1944-06-07T23:59", 49.310, -0.830, 0.75)]),
        ("us29id", "US 29th Infantry Division", "A", "division", "Charles Gerhardt", [
            ("1944-06-06T06:30", 49.375, -0.890, "engaged"), ("1944-06-06T09:00", 49.372, -0.885, 0.6), ("1944-06-06T18:00", 49.365, -0.880, 0.7),
            ("1944-06-07T12:00", 49.360, -0.920, 0.75), ("1944-06-07T23:59", 49.350, -0.960, 0.75)]),
        ("rangers", "US 2nd Ranger Battalion", "A", "battalion", "James Rudder", [
            ("1944-06-06T07:10", 49.396, -0.989, "engaged"), ("1944-06-06T09:00", 49.392, -0.988, 0.7), ("1944-06-06T23:00", 49.393, -0.987, 0.5),
            ("1944-06-07T12:00", 49.394, -0.988, 0.35), ("1944-06-07T23:59", 49.394, -0.988, 0.35)]),
        ("br50", "British 50th (Northumbrian) Division", "A", "division", "Douglas Graham", [
            ("1944-06-06T07:25", 49.336, -0.560, "engaged"), ("1944-06-06T12:00", 49.320, -0.580, 0.9), ("1944-06-06T23:00", 49.295, -0.630, 0.9),
            ("1944-06-07T08:00", 49.276, -0.703, 0.9), ("1944-06-07T23:59", 49.260, -0.680, 0.9)]),
        ("cmdo47", "No. 47 (Royal Marine) Commando", "A", "battalion", "C. F. Phillips", [
            ("1944-06-06T09:50", 49.338, -0.590, "engaged"), ("1944-06-06T18:00", 49.320, -0.680, 0.7), ("1944-06-07T12:00", 49.335, -0.740, 0.65),
            ("1944-06-07T23:59", 49.344, -0.755, "engaged")]),
        ("can3", "Canadian 3rd Infantry Division", "A", "division", "Rod Keller", [
            ("1944-06-06T07:45", 49.334, -0.430, "engaged"), ("1944-06-06T12:00", 49.310, -0.440, 0.9), ("1944-06-06T23:00", 49.270, -0.460, 0.9),
            ("1944-06-07T08:00", 49.230, -0.440, "engaged"), ("1944-06-07T23:59", 49.250, -0.450, 0.8)]),
        ("br3", "British 3rd Infantry Division", "A", "division", "Tom Rennie", [
            ("1944-06-06T07:25", 49.293, -0.300, "engaged"), ("1944-06-06T12:00", 49.275, -0.305, 0.9), ("1944-06-06T18:00", 49.240, -0.330, 0.85),
            ("1944-06-07T12:00", 49.240, -0.335, 0.85), ("1944-06-07T23:59", 49.235, -0.335, 0.85)]),
        ("ssbde", "1st Special Service Brigade", "A", "brigade", "Lord Lovat", [
            ("1944-06-06T07:40", 49.295, -0.290, "engaged"), ("1944-06-06T13:00", 49.242, -0.274, 0.85), ("1944-06-06T20:00", 49.230, -0.235, 0.8),
            ("1944-06-07T23:59", 49.225, -0.225, "engaged")]),
        ("br6ab", "British 6th Airborne Division", "A", "division", "Richard Gale", [
            ("1944-06-06T00:16", 49.242, -0.274, "engaged"), ("1944-06-06T04:30", 49.230, -0.250, 0.6), ("1944-06-06T21:00", 49.225, -0.245, 0.75),
            ("1944-06-07T23:59", 49.220, -0.240, 0.75)]),
        ("texas", "USS Texas", "A", "battleship", "Charles Baker", [
            ("1944-06-06T05:50", 49.420, -0.990), ("1944-06-06T12:00", 49.410, -0.950), ("1944-06-06T23:00", 49.420, -0.930), ("1944-06-07T23:59", 49.420, -0.960)]),
        ("nevada", "USS Nevada", "A", "battleship", "Powell Rhea", [
            ("1944-06-06T05:50", 49.470, -1.170), ("1944-06-06T12:00", 49.460, -1.160), ("1944-06-06T23:00", 49.470, -1.170), ("1944-06-07T23:59", 49.480, -1.180)]),
        ("warspite", "HMS Warspite", "A", "battleship", "M. H. A. Kelsey", [
            ("1944-06-06T05:00", 49.400, -0.200), ("1944-06-06T12:00", 49.390, -0.210), ("1944-06-06T23:00", 49.410, -0.220), ("1944-06-07T12:00", 49.420, -0.240)]),
        ("x352", "352nd Infantry Division", "X", "division", "Dietrich Kraiss", [
            ("1944-06-06T00:00", 49.330, -0.860), ("1944-06-06T06:30", 49.355, -0.870, "engaged"), ("1944-06-06T18:00", 49.320, -0.860, 0.5),
            ("1944-06-07T12:00", 49.300, -0.880, 0.4), ("1944-06-07T23:59", 49.280, -0.900, 0.35)]),
        ("kgmeyer", "Kampfgruppe Meyer (Grenadier Regiment 915)", "X", "regiment", "Ernst Meyer", [
            ("1944-06-06T04:00", 49.270, -0.780), ("1944-06-06T08:00", 49.270, -0.960), ("1944-06-06T14:00", 49.290, -0.640),
            ("1944-06-06T19:00", 49.310, -0.600, "routed"), ("1944-06-07T12:00", 49.280, -0.720, 0.3)]),
        ("x716", "716th Static Infantry Division", "X", "division", "Wilhelm Richter", [
            ("1944-06-06T00:00", 49.300, -0.420), ("1944-06-06T07:30", 49.320, -0.420, "engaged"), ("1944-06-06T18:00", 49.270, -0.400, "routed"),
            ("1944-06-07T23:59", 49.220, -0.400, 0.2)]),
        ("x709", "709th Static Infantry Division", "X", "division", "Karl-Wilhelm von Schlieben", [
            ("1944-06-06T00:00", 49.480, -1.300), ("1944-06-06T06:30", 49.430, -1.200, "engaged"), ("1944-06-06T18:00", 49.450, -1.280, 0.6),
            ("1944-06-07T23:59", 49.460, -1.300, 0.55)]),
        ("x91", "91st Air Landing Division", "X", "division", "Wilhelm Falley", [
            ("1944-06-06T00:00", 49.380, -1.390), ("1944-06-06T04:00", 49.385, -1.380, "engaged"), ("1944-06-06T18:00", 49.400, -1.370, 0.7),
            ("1944-06-07T23:59", 49.420, -1.360, 0.65)]),
        ("fj6", "6th Parachute Regiment", "X", "regiment", "Friedrich von der Heydte", [
            ("1944-06-06T00:00", 49.300, -1.250), ("1944-06-06T10:00", 49.340, -1.250, "engaged"), ("1944-06-06T20:00", 49.330, -1.255, 0.6),
            ("1944-06-07T23:59", 49.310, -1.250, 0.55)]),
        ("x21pz", "21st Panzer Division", "X", "division", "Edgar Feuchtinger", [
            ("1944-06-06T00:00", 49.130, -0.330), ("1944-06-06T12:00", 49.160, -0.360), ("1944-06-06T16:00", 49.230, -0.340, "engaged"),
            ("1944-06-06T20:00", 49.300, -0.350, "engaged"), ("1944-06-07T06:00", 49.215, -0.350, 0.7), ("1944-06-07T23:59", 49.210, -0.340, 0.7)]),
        ("x12ss", "12th SS Panzer Division Hitlerjugend", "X", "division", "Fritz Witt", [
            ("1944-06-07T00:00", 49.130, -0.200), ("1944-06-07T08:00", 49.170, -0.380), ("1944-06-07T14:00", 49.210, -0.430, "engaged"),
            ("1944-06-07T23:59", 49.200, -0.420, 0.9)]),
    ],
    lines=[
        ("1944-06-06T12:00", "A", [(-1.18, 49.43), (-1.21, 49.40), (-1.19, 49.38)]),
        ("1944-06-06T12:00", "A", [(-0.91, 49.38), (-0.88, 49.37), (-0.85, 49.36), (-0.83, 49.355)]),
        ("1944-06-06T12:00", "A", [(-0.60, 49.34), (-0.57, 49.31), (-0.50, 49.31), (-0.44, 49.31), (-0.39, 49.32)]),
        ("1944-06-06T12:00", "A", [(-0.33, 49.30), (-0.31, 49.27), (-0.27, 49.26)]),
        ("1944-06-06T23:59", "A", [(-1.20, 49.46), (-1.30, 49.42), (-1.33, 49.40), (-1.27, 49.35), (-1.22, 49.36), (-1.18, 49.38)]),
        ("1944-06-06T23:59", "A", [(-0.92, 49.38), (-0.90, 49.36), (-0.85, 49.345), (-0.82, 49.35)]),
        ("1944-06-06T23:59", "A", [(-0.66, 49.33), (-0.67, 49.29), (-0.58, 49.27), (-0.48, 49.26), (-0.42, 49.28), (-0.38, 49.31)]),
        ("1944-06-06T23:59", "A", [(-0.34, 49.30), (-0.34, 49.24), (-0.28, 49.23), (-0.22, 49.20), (-0.20, 49.25), (-0.21, 49.28)]),
        ("1944-06-07T23:59", "A", [(-1.21, 49.47), (-1.32, 49.44), (-1.35, 49.40), (-1.27, 49.33), (-1.20, 49.34), (-1.17, 49.38)]),
        ("1944-06-07T23:59", "A", [(-0.95, 49.38), (-0.93, 49.33), (-0.85, 49.31), (-0.80, 49.34)]),
        ("1944-06-07T23:59", "A", [(-0.75, 49.34), (-0.72, 49.27), (-0.60, 49.24), (-0.48, 49.24), (-0.43, 49.26), (-0.40, 49.30)]),
        ("1944-06-07T23:59", "A", [(-0.35, 49.30), (-0.34, 49.24), (-0.28, 49.22), (-0.21, 49.20), (-0.19, 49.26), (-0.21, 49.28)]),
    ],
    places=[
        ("Utah Beach (La Madeleine)", 49.415, -1.175), ("Ste-Mère-Église", 49.408, -1.316), ("Ste-Marie-du-Mont", 49.380, -1.226),
        ("Carentan", 49.303, -1.248), ("Pointe du Hoc", 49.396, -0.989), ("Vierville-sur-Mer (Omaha Dog)", 49.378, -0.903),
        ("Colleville-sur-Mer (Omaha Easy/Fox)", 49.348, -0.850), ("Port-en-Bessin", 49.346, -0.756), ("Arromanches", 49.340, -0.622),
        ("Le Hamel (Gold)", 49.337, -0.585), ("La Rivière (Gold)", 49.333, -0.525), ("Bayeux", 49.276, -0.703),
        ("Courseulles-sur-Mer (Juno)", 49.333, -0.457), ("Bernières-sur-Mer (Juno)", 49.333, -0.422), ("St-Aubin-sur-Mer (Juno)", 49.331, -0.392),
        ("Lion-sur-Mer", 49.302, -0.320), ("La Brèche d'Hermanville (Sword)", 49.293, -0.305), ("Ouistreham", 49.283, -0.249),
        ("Pegasus Bridge (Bénouville)", 49.242, -0.274), ("Ranville", 49.231, -0.257), ("Merville battery", 49.270, -0.196),
        ("Carpiquet airfield", 49.183, -0.455), ("Authie", 49.205, -0.432), ("Caen", 49.183, -0.370), ("Picauville", 49.379, -1.401),
    ],
)

BULGE = dict(
    id="battle-of-the-bulge", n="Battle of the Bulge (Ardennes offensive)",
    box=[4.80, 49.72, 6.65, 50.62], start="1944-12-16T05:30", end="1945-01-25T23:59",
    src="Cole, The Ardennes: Battle of the Bulge (US Army Green Book, 1965); MacDonald, A Time for Trumpets (1985); Parker, Battle of the Bulge (1991); Beevor, Ardennes 1944 (2015)",
    phases=[
        ("1944-12-16T05:30", "Wacht am Rhein", "At 05:30 a heavy barrage opens along 130 km of the thinly held Ardennes front. Three German armies, the 6th Panzer, 5th Panzer and 7th, attack four American divisions, two of them green and two exhausted from the Hürtgen Forest. Fog and low cloud ground Allied air power. Hitler's goal is Antwerp, to split the British and American armies."),
        ("1944-12-17T08:00", "Peiper breaks through", "Kampfgruppe Peiper of the 1st SS Panzer Division pushes through the Losheim Gap, through Honsfeld and Büllingen, and toward Stavelot. At the Baugnez crossroads near Malmedy, its men shoot some 84 captured Americans of Battery B, 285th Field Artillery Observation Battalion. Further north the 99th and 2nd Divisions hold the twin villages of Krinkelt-Rocherath against the 12th SS Panzer Division."),
        ("1944-12-19T09:00", "Schnee Eifel surrender", "Encircled on the Schnee Eifel ridge by the 18th Volksgrenadier Division, two regiments of the inexperienced US 106th Division, the 422nd and 423rd, surrender after failed breakout attempts: about 7,000 men, the largest American surrender in Europe since Bataan. The 7th Armored Division, rushed from the Netherlands, forms a horseshoe defence around the road hub of St. Vith."),
        ("1944-12-20T12:00", "Bastogne surrounded", "The 28th Division's delaying stand at Clervaux and Wiltz and the improvised roadblocks of the 10th Armored buy time for the 101st Airborne to reach Bastogne by truck on 19 December. By 20–21 December the 2nd Panzer, Panzer Lehr and 26th Volksgrenadier Divisions have encircled the town. Elsenborn Ridge holds, blocking 6th Panzer Army's northern route."),
        ("1944-12-22T11:30", "'Nuts!'", "German envoys deliver a surrender demand to Bastogne. Brigadier General Anthony McAuliffe replies with one word: 'Nuts!'. Patton, having promised Eisenhower at Verdun on the 19th that he could attack in 48 hours, turns the 4th Armored Division north from Arlon. Peiper is trapped at La Gleize and Stoumont after the 30th Division retakes Stavelot and engineers blow bridges ahead of him."),
        ("1944-12-23T10:00", "Skies clear", "A high-pressure front brings clear, frozen weather. Allied fighter-bombers swarm over the German columns and C-47s drop supplies to Bastogne. The 7th Armored Division withdraws from St. Vith across the Salm, having delayed the 5th Panzer Army for nearly a week. The 82nd Airborne holds the Salm–Amblève line against the 1st SS and 9th SS Panzer Divisions."),
        ("1944-12-24T18:00", "High-water mark at Celles", "The spearhead of the 2nd Panzer Division, out of fuel, halts at Foy-Notre-Dame near Celles, a few kilometres short of the Meuse at Dinant, where British tanks of the 29th Armoured Brigade guard the bridges. Peiper's men abandon their vehicles at La Gleize and walk out on foot, leaving behind 135 armoured vehicles and other equipment."),
        ("1944-12-25T08:00", "Celles and Bastogne on Christmas", "The US 2nd Armored Division, with British support, destroys the 2nd Panzer Division's stranded battlegroups around Celles. At Bastogne, a Christmas morning attack by the 15th Panzergrenadier Division breaks into the perimeter near Champs and Hemroulle but is destroyed by the paratroopers and tank destroyers."),
        ("1944-12-26T16:50", "Bastogne relieved", "At 16:50 tanks of the 37th Tank Battalion, 4th Armored Division, under Lt-Col Creighton Abrams, break through at Assenois and link up with the 326th Airborne Engineers on the southern edge of the perimeter. A narrow corridor opens. Fighting around Bastogne will grow even fiercer in the coming days as both sides reinforce."),
        ("1945-01-01T09:00", "Bodenplatte and Nordwind", "The Luftwaffe launches Operation Bodenplatte against Allied airfields in the Low Countries, destroying hundreds of aircraft but losing irreplaceable pilots. Further south Operation Nordwind strikes in Alsace. Around Bastogne the Germans throw new divisions against the corridor while Patton's III and VIII Corps attack from the south and west in bitter cold."),
        ("1945-01-03T08:00", "Allied counteroffensive", "First Army's VII Corps under J. Lawton Collins attacks south from the northern shoulder toward Houffalize, while Third Army pushes north from Bastogne. Deep snow, fog and mines slow the advance to a crawl. On 8 January Hitler authorises withdrawal from the tip of the bulge; the British XXX Corps clears the western end around Laroche and St-Hubert."),
        ("1945-01-16T10:00", "Linkup at Houffalize", "Patrols of the US 2nd Armored Division from the north and the 11th Armored Division from the south meet at Houffalize, pinching off the bulge. First Army returns to Bradley's command the next day. The Germans retreat east toward the Our under constant air attack, having lost much of their last armoured reserve in the west."),
        ("1945-01-23T12:00", "St. Vith retaken", "The 7th Armored Division retakes St. Vith on 23 January, the town it had defended a month before. By 25 January the line is back roughly where it stood on 16 December. American losses total about 89,000 casualties, including 19,000 killed; German losses are estimated at 67,000 to 100,000."),
    ],
    units=[
        ("kgpeiper", "Kampfgruppe Peiper (1st SS Panzer Division)", "X", "regiment", "Joachim Peiper", [
            ("1944-12-16T16:00", 50.335, 6.300, "engaged"), ("1944-12-17T08:00", 50.395, 6.270), ("1944-12-17T13:00", 50.410, 6.080, "engaged"),
            ("1944-12-18T08:00", 50.395, 5.930, "engaged"), ("1944-12-19T12:00", 50.410, 5.810, "engaged"), ("1944-12-22T12:00", 50.410, 5.850, "surrounded"),
            ("1944-12-24T06:00", 50.390, 5.820, "routed")]),
        ("ss12", "12th SS Panzer Division Hitlerjugend", "X", "division", "Hugo Kraas", [
            ("1944-12-16T05:30", 50.420, 6.420), ("1944-12-18T12:00", 50.400, 6.320, "engaged"), ("1944-12-21T12:00", 50.410, 6.230, "engaged"),
            ("1944-12-26T12:00", 50.300, 5.700, 0.5), ("1945-01-03T12:00", 50.040, 5.800, "engaged"), ("1945-01-20T12:00", 50.250, 6.250, 0.3)]),
        ("pz2", "2nd Panzer Division", "X", "division", "Meinrad von Lauchert", [
            ("1944-12-16T05:30", 50.060, 6.110), ("1944-12-17T18:00", 50.053, 6.030, "engaged"), ("1944-12-19T12:00", 50.060, 5.750, "engaged"),
            ("1944-12-22T12:00", 50.200, 5.350), ("1944-12-24T12:00", 50.230, 5.020, "engaged"), ("1944-12-26T12:00", 50.220, 5.200, "routed"),
            ("1945-01-15T12:00", 50.150, 5.850, 0.3)]),
        ("lehr", "Panzer Lehr Division", "X", "division", "Fritz Bayerlein", [
            ("1944-12-16T05:30", 49.980, 6.150), ("1944-12-18T20:00", 50.000, 5.830, "engaged"), ("1944-12-20T12:00", 50.000, 5.760, "engaged"),
            ("1944-12-23T12:00", 50.160, 5.220, "engaged"), ("1944-12-28T12:00", 50.020, 5.400, 0.5), ("1945-01-15T12:00", 50.100, 5.900, 0.3)]),
        ("vgd26", "26th Volksgrenadier Division", "X", "division", "Heinz Kokott", [
            ("1944-12-16T05:30", 49.990, 6.130), ("1944-12-19T12:00", 49.980, 5.830), ("1944-12-21T12:00", 50.000, 5.680, "engaged"),
            ("1944-12-25T08:00", 50.030, 5.660, "engaged"), ("1945-01-10T12:00", 50.030, 5.740, 0.35), ("1945-01-20T12:00", 50.050, 5.950, 0.25)]),
        ("vgd18", "18th Volksgrenadier Division", "X", "division", "Günther Hoffmann-Schönborn", [
            ("1944-12-16T05:30", 50.300, 6.420, "engaged"), ("1944-12-19T09:00", 50.250, 6.360, "engaged"), ("1944-12-21T18:00", 50.280, 6.130, "engaged"),
            ("1945-01-10T12:00", 50.300, 6.050), ("1945-01-23T12:00", 50.300, 6.200, 0.4)]),
        ("pz116", "116th Panzer Division", "X", "division", "Siegfried von Waldenburg", [
            ("1944-12-16T05:30", 50.120, 6.130), ("1944-12-19T12:00", 50.130, 5.790), ("1944-12-22T12:00", 50.270, 5.450, "engaged"),
            ("1944-12-26T12:00", 50.250, 5.430, "engaged"), ("1945-01-10T12:00", 50.170, 5.700, 0.4), ("1945-01-20T12:00", 50.150, 6.050, 0.3)]),
        ("fj5", "5th Parachute Division", "X", "division", "Ludwig Heilmann", [
            ("1944-12-16T05:30", 49.950, 6.180), ("1944-12-19T12:00", 49.967, 5.930, "engaged"), ("1944-12-22T12:00", 49.860, 5.740, "engaged"),
            ("1944-12-26T12:00", 49.950, 5.730, "routed"), ("1945-01-15T12:00", 49.950, 5.900, 0.3)]),
        ("us99", "US 99th Infantry Division", "A", "division", "Walter Lauer", [
            ("1944-12-16T05:30", 50.410, 6.370, "engaged"), ("1944-12-17T12:00", 50.405, 6.320, "engaged"), ("1944-12-19T12:00", 50.450, 6.230, 0.6),
            ("1945-01-10T12:00", 50.450, 6.220, 0.65), ("1945-01-25T12:00", 50.430, 6.300, 0.7)]),
        ("us2", "US 2nd Infantry Division", "A", "division", "Walter Robertson", [
            ("1944-12-16T05:30", 50.470, 6.380), ("1944-12-18T12:00", 50.400, 6.320, "engaged"), ("1944-12-19T23:00", 50.450, 6.220, 0.75),
            ("1945-01-10T12:00", 50.450, 6.230, 0.75), ("1945-01-25T12:00", 50.420, 6.320, 0.8)]),
        ("us106", "US 106th Infantry Division", "A", "division", "Alan Jones", [
            ("1944-12-16T05:30", 50.260, 6.390, "engaged"), ("1944-12-18T12:00", 50.250, 6.360, "surrounded"), ("1944-12-19T16:00", 50.250, 6.350, "routed"),
            ("1944-12-23T12:00", 50.280, 5.900, 0.2), ("1945-01-15T12:00", 50.300, 5.800, 0.25)]),
        ("us7ad", "US 7th Armored Division", "A", "division", "Robert Hasbrouck", [
            ("1944-12-17T16:00", 50.330, 6.020), ("1944-12-18T12:00", 50.280, 6.130, "engaged"), ("1944-12-21T18:00", 50.280, 6.110, "engaged"),
            ("1944-12-23T20:00", 50.320, 5.870, 0.6), ("1944-12-27T12:00", 50.300, 5.680, "engaged"), ("1945-01-23T12:00", 50.280, 6.120, "engaged")]),
        ("us28", "US 28th Infantry Division", "A", "division", "Norman Cota", [
            ("1944-12-16T05:30", 50.050, 6.050, "engaged"), ("1944-12-17T18:00", 50.053, 6.030, "engaged"), ("1944-12-19T12:00", 49.967, 5.930, "engaged"),
            ("1944-12-21T12:00", 49.900, 5.600, 0.3), ("1945-01-10T12:00", 49.800, 5.450, 0.35)]),
        ("us101", "US 101st Airborne Division", "A", "division", "Anthony McAuliffe", [
            ("1944-12-19T06:00", 50.000, 5.720), ("1944-12-20T12:00", 50.000, 5.715, "surrounded"), ("1944-12-25T08:00", 50.010, 5.690, "surrounded"),
            ("1944-12-26T17:00", 50.000, 5.715, "engaged"), ("1945-01-10T12:00", 50.040, 5.730, "engaged"), ("1945-01-17T12:00", 50.030, 5.720, 0.6)]),
        ("us4ad", "US 4th Armored Division", "A", "division", "Hugh Gaffey", [
            ("1944-12-22T06:00", 49.730, 5.800), ("1944-12-24T12:00", 49.860, 5.740, "engaged"), ("1944-12-26T16:50", 49.975, 5.730, "engaged"),
            ("1945-01-05T12:00", 49.990, 5.760, "engaged"), ("1945-01-15T12:00", 50.020, 5.820, 0.6)]),
        ("us82", "US 82nd Airborne Division", "A", "division", "James Gavin", [
            ("1944-12-19T08:00", 50.380, 5.680), ("1944-12-21T12:00", 50.400, 5.780, "engaged"), ("1944-12-23T12:00", 50.330, 5.800, "engaged"),
            ("1944-12-25T12:00", 50.320, 5.700, 0.8), ("1945-01-10T12:00", 50.330, 5.880, "engaged"), ("1945-01-25T12:00", 50.300, 6.100, 0.7)]),
        ("us30", "US 30th Infantry Division", "A", "division", "Leland Hobbs", [
            ("1944-12-17T20:00", 50.430, 6.020), ("1944-12-18T12:00", 50.395, 5.930, "engaged"), ("1944-12-20T12:00", 50.410, 5.830, "engaged"),
            ("1944-12-24T12:00", 50.410, 5.850, "engaged"), ("1945-01-15T12:00", 50.380, 5.990, "engaged"), ("1945-01-25T12:00", 50.330, 6.050, 0.75)]),
        ("us2ad", "US 2nd Armored Division", "A", "division", "Ernest Harmon", [
            ("1944-12-22T12:00", 50.280, 5.200), ("1944-12-24T12:00", 50.250, 5.100), ("1944-12-25T12:00", 50.230, 5.020, "engaged"),
            ("1945-01-05T12:00", 50.230, 5.600, "engaged"), ("1945-01-16T10:00", 50.130, 5.790, "engaged")]),
        ("br29", "British 29th Armoured Brigade", "A", "brigade", "Roscoe Harvey", [
            ("1944-12-21T12:00", 50.260, 4.910), ("1944-12-24T12:00", 50.250, 4.950, "engaged"), ("1944-12-26T12:00", 50.230, 5.010, "engaged"),
            ("1945-01-05T12:00", 50.180, 5.300)]),
    ],
    lines=[
        ("1944-12-16T05:30", "A", [(6.24, 50.56), (6.33, 50.45), (6.32, 50.36), (6.40, 50.30), (6.38, 50.22), (6.14, 50.12), (6.10, 50.00), (6.16, 49.92), (6.30, 49.85), (6.45, 49.80)]),
        ("1944-12-20T12:00", "A", [(6.24, 50.56), (6.22, 50.45), (6.03, 50.43), (5.90, 50.40), (6.00, 50.33), (6.13, 50.30), (6.05, 50.22), (5.85, 50.15), (5.75, 50.10), (5.68, 49.95), (5.75, 49.85), (6.00, 49.80), (6.30, 49.80)]),
        ("1944-12-25T12:00", "A", [(6.24, 50.56), (6.22, 50.45), (6.03, 50.43), (5.85, 50.39), (5.70, 50.32), (5.45, 50.29), (5.20, 50.26), (5.02, 50.24), (5.10, 50.18), (5.25, 50.12), (5.50, 50.02), (5.65, 49.90), (5.80, 49.85), (6.10, 49.80), (6.35, 49.80)]),
        ("1945-01-03T12:00", "A", [(6.24, 50.56), (6.22, 50.45), (6.03, 50.43), (5.85, 50.37), (5.65, 50.30), (5.45, 50.25), (5.30, 50.15), (5.45, 50.05), (5.65, 49.98), (5.85, 49.92), (6.10, 49.82), (6.35, 49.80)]),
        ("1945-01-16T12:00", "A", [(6.24, 50.56), (6.25, 50.45), (6.05, 50.38), (5.92, 50.30), (5.80, 50.14), (5.85, 50.05), (6.00, 49.93), (6.15, 49.85), (6.35, 49.80)]),
        ("1945-01-25T12:00", "A", [(6.24, 50.56), (6.33, 50.45), (6.30, 50.36), (6.20, 50.28), (6.12, 50.15), (6.07, 50.02), (6.15, 49.92), (6.30, 49.84), (6.45, 49.80)]),
    ],
    places=[
        ("Bastogne", 50.000, 5.716), ("St. Vith", 50.283, 6.127), ("Elsenborn Ridge", 50.452, 6.215), ("Krinkelt-Rocherath", 50.405, 6.320),
        ("Losheim Gap", 50.335, 6.300), ("Malmedy", 50.426, 6.028), ("Baugnez crossroads", 50.410, 6.069), ("Stavelot", 50.395, 5.931),
        ("La Gleize", 50.411, 5.850), ("Stoumont", 50.408, 5.809), ("Schnee Eifel", 50.250, 6.380), ("Clervaux", 50.054, 6.031),
        ("Wiltz", 49.966, 5.932), ("Houffalize", 50.132, 5.790), ("Celles", 50.232, 5.007), ("Dinant (Meuse)", 50.261, 4.912),
        ("Marche-en-Famenne", 50.227, 5.345), ("Hotton", 50.268, 5.446), ("Manhay", 50.293, 5.672), ("Werbomont", 50.380, 5.683),
        ("Assenois", 49.971, 5.723), ("Monschau", 50.555, 6.241), ("Echternach", 49.812, 6.421), ("Arlon", 49.683, 5.816),
    ],
)

MARKET_GARDEN = dict(
    id="operation-market-garden", n="Operation Market Garden",
    box=[5.25, 51.18, 6.00, 52.03], start="1944-09-17T10:00", end="1944-09-26T06:00",
    src="MacDonald, The Siegfried Line Campaign (US Army Green Book, 1963); Ryan, A Bridge Too Far (1974); Middlebrook, Arnhem 1944 (1994); Buckingham, Arnhem 1944 (2002)",
    phases=[
        ("1944-09-17T10:00", "Largest airborne lift", "Over 1,500 transports and 470 gliders take off from English airfields in daylight. Montgomery's plan: three airborne divisions seize bridges over the canals and the Maas, Waal and Lower Rhine along a 100 km corridor, and XXX Corps drives up a single road to Arnhem, outflanking the Siegfried Line and opening the way into the Ruhr."),
        ("1944-09-17T13:30", "Drops and landings", "The US 101st Airborne lands between Son and Veghel, the US 82nd near Grave and the Groesbeek heights, and the British 1st Airborne on heaths at Wolfheze and Ginkel, some 10 km west of Arnhem bridge. Lift shortages mean each division arrives over several days. Field Marshal Model, at Oosterbeek, flees his headquarters as gliders land nearby."),
        ("1944-09-17T14:35", "XXX Corps attacks", "After a heavy barrage, the Irish Guards lead the Guards Armoured Division out of the bridgehead over the Meuse–Escaut canal at 'Joe's Bridge'. Hidden anti-tank guns knock out nine tanks in minutes; Typhoons and infantry clear the road, but by nightfall the column has reached only Valkenswaard. The 101st takes Veghel and most bridges, but the Son bridge is blown."),
        ("1944-09-17T20:00", "Frost reaches Arnhem bridge", "Lt-Col John Frost's 2nd Parachute Battalion, moving along the river road, reaches the north end of Arnhem road bridge; an attack across the span fails. The other battalions are stopped by SS Kampfgruppe Spindler and Sperrverband Krafft near Oosterbeek. The 9th SS Panzer Division, refitting near Arnhem, reacts quickly; Bittrich sends the 10th SS to hold Nijmegen."),
        ("1944-09-18T19:00", "Eindhoven and Son", "XXX Corps enters Eindhoven, linking with the 101st. Engineers work through the night to build a Bailey bridge at Son. At Arnhem, Frost's men destroy the reconnaissance battalion of the 9th SS as it tries to cross the bridge from the south. The second lift arrives hours late because of fog in England, landing amid German fire."),
        ("1944-09-19T08:00", "Grave reached", "The Guards cross the new Son bridge at dawn and race to the Grave bridge, held by the 82nd, arriving by 08:20. Attempts to seize the Nijmegen road bridge fail against SS troops. In Arnhem the 1st and 3rd Parachute Battalions and the 11th Battalion are shattered trying to break through to Frost, and the division falls back into a perimeter at Oosterbeek."),
        ("1944-09-20T15:00", "Crossing the Waal", "Major Julian Cook's 3rd Battalion, 504th Parachute Infantry, paddles 26 canvas boats across the 400-metre-wide Waal in daylight under heavy fire west of the bridges. Half the boats are hit but the paratroopers storm the north bank and the north end of the railway bridge. At 19:10 Grenadier Guards tanks cross the Nijmegen road bridge, which the Germans fail to demolish."),
        ("1944-09-21T05:00", "Frost overwhelmed", "After almost four days, out of ammunition and with the wounded crowding burning buildings, the survivors at the Arnhem road bridge are overrun on the morning of 21 September. Frost is wounded and captured. XXX Corps, halted on the 'island' between the Waal and Lower Rhine, cannot advance across open polder along the raised road at Elst."),
        ("1944-09-21T17:00", "Polish drop at Driel", "Delayed by weather, 1st Polish Independent Parachute Brigade under Sosabowski drops at Driel on the south bank of the Lower Rhine. The Heveadorp ferry has been lost and only small groups get across to the Oosterbeek perimeter. Further south, German attacks from both sides strike 'Hell's Highway' near Veghel and Uden."),
        ("1944-09-22T12:00", "Highway cut", "German battlegroups including the 107th Panzer Brigade and Kampfgruppe Huber cut the corridor between Veghel and Uden, halting traffic for 24 hours. A Household Cavalry patrol and then the 43rd Wessex Division link up with the Poles at Driel. Inside the Oosterbeek cauldron, Urquhart's men endure shelling, sniping and dwindling water."),
        ("1944-09-24T00:00", "Corridor cut again", "German forces cut the highway again at Koevering south of Veghel, this time for nearly two days. The 4th Dorsets cross the Lower Rhine on the night of 24–25 September in a costly attempt to reinforce the perimeter; most are killed or captured. The 1st Airborne has been reduced to under 3,000 effectives."),
        ("1944-09-25T21:40", "Operation Berlin: withdrawal", "Under cover of rain and an artillery barrage, about 2,400 men of the 1st Airborne are ferried back across the Lower Rhine in boats manned by British and Canadian engineers. Some 6,500 are captured, including many wounded left behind with medical staff. Of about 10,000 who went to Arnhem, fewer than a quarter return. The Allies hold the Nijmegen salient."),
    ],
    units=[
        ("guards", "Guards Armoured Division (XXX Corps)", "A", "division", "Allan Adair", [
            ("1944-09-17T14:35", 51.212, 5.360, "engaged"), ("1944-09-17T22:00", 51.350, 5.460), ("1944-09-18T19:00", 51.440, 5.480),
            ("1944-09-19T08:20", 51.760, 5.740), ("1944-09-20T19:10", 51.850, 5.865, "engaged"), ("1944-09-21T14:00", 51.890, 5.850, "engaged"),
            ("1944-09-25T12:00", 51.880, 5.860)]),
        ("wessex43", "43rd (Wessex) Infantry Division", "A", "division", "Ivor Thomas", [
            ("1944-09-17T14:35", 51.190, 5.360), ("1944-09-20T12:00", 51.620, 5.550), ("1944-09-22T12:00", 51.880, 5.830, "engaged"),
            ("1944-09-22T20:00", 51.960, 5.810), ("1944-09-24T23:00", 51.975, 5.800, "engaged"), ("1944-09-26T06:00", 51.950, 5.810, 0.8)]),
        ("us101", "US 101st Airborne Division", "A", "division", "Maxwell Taylor", [
            ("1944-09-17T13:30", 51.520, 5.500, "engaged"), ("1944-09-18T12:00", 51.510, 5.400, "engaged"), ("1944-09-19T12:00", 51.540, 5.480, "engaged"),
            ("1944-09-22T12:00", 51.630, 5.560, "engaged"), ("1944-09-24T12:00", 51.600, 5.530, "engaged"), ("1944-09-26T06:00", 51.620, 5.550, 0.75)]),
        ("us82", "US 82nd Airborne Division", "A", "division", "James Gavin", [
            ("1944-09-17T13:30", 51.780, 5.920, "engaged"), ("1944-09-17T18:00", 51.770, 5.760), ("1944-09-18T14:00", 51.790, 5.930, "engaged"),
            ("1944-09-20T12:00", 51.780, 5.900, "engaged"), ("1944-09-24T12:00", 51.790, 5.920), ("1944-09-26T06:00", 51.790, 5.920, 0.75)]),
        ("pir504", "3rd Bn, 504th Parachute Infantry Regiment", "A", "battalion", "Julian Cook", [
            ("1944-09-17T13:30", 51.760, 5.740), ("1944-09-20T14:00", 51.845, 5.830), ("1944-09-20T15:00", 51.850, 5.845, "engaged"),
            ("1944-09-20T19:00", 51.855, 5.865, 0.55), ("1944-09-22T12:00", 51.860, 5.860, 0.55)]),
        ("br1ab", "British 1st Airborne Division", "A", "division", "Roy Urquhart", [
            ("1944-09-17T13:30", 52.000, 5.780), ("1944-09-18T12:00", 51.990, 5.860, "engaged"), ("1944-09-19T12:00", 51.985, 5.880, "engaged"),
            ("1944-09-20T12:00", 51.990, 5.835, "surrounded"), ("1944-09-24T12:00", 51.990, 5.835, "surrounded"), ("1944-09-26T03:00", 51.965, 5.830, 0.25)]),
        ("frost", "2nd Parachute Battalion (Frost)", "A", "battalion", "John Frost", [
            ("1944-09-17T13:30", 51.990, 5.790), ("1944-09-17T20:00", 51.979, 5.912, "engaged"), ("1944-09-19T12:00", 51.979, 5.912, "surrounded"),
            ("1944-09-21T05:00", 51.979, 5.912, "routed")]),
        ("polish", "1st Polish Independent Parachute Brigade", "A", "brigade", "Stanisław Sosabowski", [
            ("1944-09-21T17:00", 51.955, 5.805, "engaged"), ("1944-09-22T12:00", 51.960, 5.810), ("1944-09-23T02:00", 51.970, 5.820, "engaged"),
            ("1944-09-26T06:00", 51.940, 5.820, 0.75)]),
        ("ss9", "9th SS Panzer Division Hohenstaufen", "X", "division", "Walter Harzer", [
            ("1944-09-17T13:00", 52.020, 5.950), ("1944-09-18T09:30", 51.975, 5.913, "engaged"), ("1944-09-19T12:00", 51.985, 5.880, "engaged"),
            ("1944-09-21T12:00", 51.995, 5.850, "engaged"), ("1944-09-25T12:00", 51.990, 5.845, "engaged")]),
        ("ss10", "10th SS Panzer Division Frundsberg", "X", "division", "Heinz Harmel", [
            ("1944-09-17T14:00", 52.020, 5.980), ("1944-09-18T12:00", 51.940, 5.900), ("1944-09-19T12:00", 51.845, 5.865, "engaged"),
            ("1944-09-20T20:00", 51.900, 5.860, "engaged"), ("1944-09-22T12:00", 51.920, 5.850, "engaged"), ("1944-09-25T12:00", 51.930, 5.850)]),
        ("spindler", "Kampfgruppe Spindler", "X", "regiment", "Ludwig Spindler", [
            ("1944-09-17T18:00", 51.985, 5.890), ("1944-09-18T12:00", 51.988, 5.870, "engaged"), ("1944-09-20T12:00", 51.990, 5.850, "engaged"),
            ("1944-09-24T12:00", 51.988, 5.845, "engaged")]),
        ("krafft", "SS Panzergrenadier Training Bn 16 (Krafft)", "X", "battalion", "Sepp Krafft", [
            ("1944-09-17T13:30", 52.000, 5.800, "engaged"), ("1944-09-17T22:00", 51.995, 5.830), ("1944-09-19T12:00", 52.000, 5.820, "engaged"),
            ("1944-09-24T12:00", 52.000, 5.825, "engaged")]),
        ("walther", "Kampfgruppe Walther", "X", "brigade", "Erich Walther", [
            ("1944-09-17T14:00", 51.240, 5.380, "engaged"), ("1944-09-18T12:00", 51.400, 5.380, 0.5), ("1944-09-22T12:00", 51.620, 5.450, "engaged"),
            ("1944-09-24T12:00", 51.590, 5.520, "engaged")]),
        ("x59", "59th Infantry Division", "X", "division", "Walter Poppe", [
            ("1944-09-17T18:00", 51.550, 5.250), ("1944-09-18T12:00", 51.510, 5.390, "engaged"), ("1944-09-20T12:00", 51.510, 5.380, "routed"),
            ("1944-09-24T12:00", 51.580, 5.300, 0.4)]),
        ("pzb107", "107th Panzer Brigade", "X", "brigade", "Berndt-Joachim von Maltzahn", [
            ("1944-09-19T12:00", 51.500, 5.700), ("1944-09-19T20:00", 51.505, 5.520, "engaged"), ("1944-09-22T12:00", 51.640, 5.590, "engaged"),
            ("1944-09-24T12:00", 51.620, 5.680)]),
        ("huber", "Kampfgruppe Huber", "X", "regiment", "Huber", [
            ("1944-09-21T12:00", 51.580, 5.300), ("1944-09-22T12:00", 51.610, 5.500, "engaged"), ("1944-09-24T00:00", 51.590, 5.530, "engaged"),
            ("1944-09-25T18:00", 51.590, 5.480, "routed")]),
        ("tiger506", "Heavy Panzer Battalion 506 (Tigers)", "X", "battalion", "Eberhard Lange", [
            ("1944-09-23T12:00", 52.010, 5.950), ("1944-09-24T12:00", 51.920, 5.860, "engaged"), ("1944-09-25T12:00", 51.990, 5.845, "engaged"),
            ("1944-09-26T06:00", 51.920, 5.860)]),
        ("stug280", "Sturmgeschütz Brigade 280", "X", "brigade", None, [
            ("1944-09-18T06:00", 52.010, 5.920), ("1944-09-18T14:00", 51.985, 5.880, "engaged"), ("1944-09-21T12:00", 51.990, 5.850, "engaged"),
            ("1944-09-25T12:00", 51.990, 5.840, "engaged")]),
    ],
    lines=[
        ("1944-09-17T22:00", "A", [(5.40, 51.33), (5.46, 51.35), (5.52, 51.33)]),
        ("1944-09-17T22:00", "A", [(5.47, 51.50), (5.50, 51.53), (5.55, 51.62), (5.52, 51.63)]),
        ("1944-09-17T22:00", "A", [(5.73, 51.76), (5.85, 51.80), (5.95, 51.78), (5.90, 51.74)]),
        ("1944-09-20T20:00", "A", [(5.83, 51.86), (5.87, 51.87), (5.90, 51.85)]),
        ("1944-09-20T20:00", "A", [(5.81, 51.985), (5.82, 52.00), (5.85, 52.00), (5.855, 51.985), (5.84, 51.975)]),
        ("1944-09-22T12:00", "A", [(5.80, 51.97), (5.81, 51.95), (5.84, 51.92), (5.88, 51.90)]),
        ("1944-09-25T12:00", "A", [(5.815, 51.983), (5.825, 51.995), (5.845, 51.995), (5.85, 51.982), (5.835, 51.975)]),
    ],
    places=[
        ("Joe's Bridge (Meuse–Escaut canal)", 51.212, 5.360), ("Valkenswaard", 51.351, 5.460), ("Eindhoven", 51.441, 5.478),
        ("Son (Wilhelmina canal bridge)", 51.515, 5.494), ("Best", 51.508, 5.390), ("St-Oedenrode", 51.567, 5.459),
        ("Veghel", 51.617, 5.549), ("Koevering", 51.596, 5.520), ("Uden", 51.660, 5.618), ("Grave bridge (Maas)", 51.765, 5.740),
        ("Heumen lock bridge", 51.770, 5.830), ("Groesbeek heights", 51.775, 5.930), ("Nijmegen road bridge (Waal)", 51.850, 5.866),
        ("Nijmegen rail bridge", 51.852, 5.848), ("Elst", 51.920, 5.849), ("Driel", 51.958, 5.808), ("Heveadorp ferry", 51.972, 5.818),
        ("Oosterbeek", 51.987, 5.845), ("Hartenstein Hotel (1st Airborne HQ)", 51.990, 5.837), ("Wolfheze landing zones", 52.000, 5.785),
        ("Arnhem road bridge", 51.979, 5.912), ("Arnhem", 51.985, 5.900),
    ],
)

BERLIN = dict(
    id="battle-of-berlin", n="Battle of Berlin",
    box=[12.70, 51.50, 14.80, 52.90], start="1945-04-16T03:00", end="1945-05-02T15:00",
    src="Ziemke, Battle for Berlin (1968); Le Tissier, Race for the Reichstag (1999) and Zhukov at the Oder (1996); Beevor, Berlin: The Downfall 1945 (2002); Glantz & House, When Titans Clashed (1995)",
    phases=[
        ("1945-04-16T03:00", "Barrage on the Oder", "At 03:00 Moscow time some 9,000 guns and Katyusha launchers of Zhukov's 1st Belorussian Front open fire from the Küstrin bridgehead. Searchlights intended to blind defenders instead silhouette the attackers in smoke. Heinrici has pulled his men back to the Seelow Heights, so much of the barrage falls on empty forward positions. To the south Konev's 1st Ukrainian Front crosses the Neisse."),
        ("1945-04-17T12:00", "Seelow Heights", "Chuikov's 8th Guards Army and Katukov's 1st Guards Tank Army, sent in prematurely by an impatient Zhukov, jam the roads below the heights and are stopped by the 9th Army's LVI Panzer Corps. Konev's tank armies, meanwhile, break through on the Neisse; Stalin permits him to turn north toward Berlin, turning the attack into a race between the two marshals."),
        ("1945-04-19T12:00", "Breakthrough", "After three days and some 30,000 Soviet dead, the Seelow line cracks; Müncheberg falls. The 9th Army is split and its northern elements fall back on Berlin. Konev's 3rd and 4th Guards Tank Armies race north-west through Cottbus and Spremberg, while Rokossovsky's 2nd Belorussian Front attacks across the lower Oder to the north."),
        ("1945-04-20T11:00", "Shelling of Berlin", "On Hitler's 56th birthday, long-range artillery of the 3rd Shock Army begins shelling central Berlin. Rybalko's 3rd Guards Tank Army overruns the army high command complex at Zossen the next day. Hitler orders Army Detachment Steiner to attack from the north to close the gap; the attack never materialises in strength."),
        ("1945-04-22T16:00", "Hitler stays", "At the afternoon conference in the Führerbunker, told Steiner has not attacked, Hitler collapses into a tirade, declares the war lost and says he will remain in Berlin to die. Keitel and Jodl propose turning Wenck's 12th Army, facing the Americans on the Elbe, east to relieve the capital. Soviet troops enter the outer suburbs from the north and east."),
        ("1945-04-24T12:00", "Encirclement closes", "Chuikov's 8th Guards Army meets Rybalko's tanks near Schönefeld airfield, encircling the 9th Army in the forests south-east of Berlin. On 25 April Lelyushenko's 4th Guards Tank Army links with the 47th Army at Ketzin west of the city, completing the ring around Berlin. The same day US 69th Infantry Division troops meet Soviet 58th Guards Division men at Torgau on the Elbe."),
        ("1945-04-26T06:00", "Storming the city", "Some 1.5 million Soviet troops attack inward ring by ring against about 45,000 Wehrmacht and SS troops, Volkssturm and Hitler Youth under General Helmuth Weidling, appointed city commandant on the 23rd. Chuikov crosses the Teltow Canal and takes Tempelhof airport; Berzarin's 5th Shock Army fights toward Alexanderplatz; the SS Nordland Division defends the government quarter."),
        ("1945-04-28T12:00", "Halbe and Wenck", "The trapped 9th Army under Busse breaks west through the forest around Halbe, suffering terrible losses in a Soviet kill zone; some 30,000 Germans die there. Wenck's 12th Army reaches the Schwielowsee near Potsdam and Beelitz but can go no further. It holds open an escape corridor through which some 25,000 of Busse's men eventually reach the Elbe."),
        ("1945-04-30T15:30", "Reichstag and the bunker", "The 3rd Shock Army's 150th and 171st Rifle Divisions cross the Moltke Bridge and storm the Reichstag through the afternoon. In the Führerbunker, around 15:30, Hitler shoots himself; Eva Braun takes poison. A Soviet flag is raised on the Reichstag roof that night, the famous photograph restaged on 2 May. Fighting in the building continues until 2 May."),
        ("1945-05-01T18:00", "Goebbels and breakout attempts", "Chief of the General Staff Krebs negotiates with Chuikov but is refused anything short of unconditional surrender. Goebbels and his wife kill their six children and then themselves. That night groups from the Reich Chancellery, including Bormann, try to break out north across the Weidendammer Bridge; most are killed or captured."),
        ("1945-05-02T06:00", "Capitulation", "Weidling surrenders to Chuikov at his headquarters in Tempelhof and orders the garrison to lay down arms. By 15:00 the fighting in the city is over. Soviet losses for the operation are about 81,000 killed or missing and 280,000 wounded; German military dead are estimated at 92,000–100,000, and some 22,000 civilians die in Berlin."),
    ],
    units=[
        ("gds8", "8th Guards Army", "A", "army", "Vasily Chuikov", [
            ("1945-04-16T03:00", 52.590, 14.580, "engaged"), ("1945-04-17T12:00", 52.540, 14.400, "engaged"), ("1945-04-19T12:00", 52.500, 14.150, "engaged"),
            ("1945-04-22T12:00", 52.450, 13.700), ("1945-04-24T12:00", 52.390, 13.520, "engaged"), ("1945-04-27T12:00", 52.475, 13.400, "engaged"),
            ("1945-05-02T06:00", 52.505, 13.370)]),
        ("gta1", "1st Guards Tank Army", "A", "army", "Mikhail Katukov", [
            ("1945-04-16T12:00", 52.580, 14.560), ("1945-04-17T12:00", 52.540, 14.380, "engaged"), ("1945-04-20T12:00", 52.470, 14.000),
            ("1945-04-24T12:00", 52.420, 13.560, "engaged"), ("1945-04-28T12:00", 52.490, 13.380, "engaged"), ("1945-05-02T06:00", 52.500, 13.360)]),
        ("shock5", "5th Shock Army", "A", "army", "Nikolai Berzarin", [
            ("1945-04-16T03:00", 52.640, 14.500, "engaged"), ("1945-04-19T12:00", 52.580, 14.150), ("1945-04-22T12:00", 52.530, 13.620, "engaged"),
            ("1945-04-26T12:00", 52.515, 13.450, "engaged"), ("1945-05-02T06:00", 52.520, 13.400)]),
        ("shock3", "3rd Shock Army", "A", "army", "Vasily Kuznetsov", [
            ("1945-04-16T03:00", 52.680, 14.430, "engaged"), ("1945-04-19T12:00", 52.640, 14.000), ("1945-04-21T12:00", 52.630, 13.550),
            ("1945-04-25T12:00", 52.560, 13.380, "engaged"), ("1945-04-30T15:00", 52.518, 13.376, "engaged"), ("1945-05-02T06:00", 52.518, 13.376)]),
        ("gta2", "2nd Guards Tank Army", "A", "army", "Semyon Bogdanov", [
            ("1945-04-16T12:00", 52.660, 14.450), ("1945-04-19T12:00", 52.640, 14.050), ("1945-04-21T12:00", 52.700, 13.500),
            ("1945-04-24T12:00", 52.570, 13.250, "engaged"), ("1945-04-29T12:00", 52.515, 13.300, "engaged"), ("1945-05-02T06:00", 52.515, 13.320)]),
        ("a47", "47th Army", "A", "army", "Frants Perkhorovich", [
            ("1945-04-16T03:00", 52.720, 14.350, "engaged"), ("1945-04-20T12:00", 52.700, 13.750), ("1945-04-22T12:00", 52.700, 13.250),
            ("1945-04-25T12:00", 52.480, 12.860, "engaged"), ("1945-05-02T06:00", 52.400, 13.050)]),
        ("pol1", "Polish 1st Army", "A", "army", "Stanisław Popławski", [
            ("1945-04-16T03:00", 52.780, 14.250, "engaged"), ("1945-04-20T12:00", 52.780, 13.900), ("1945-04-25T12:00", 52.770, 13.300),
            ("1945-05-02T06:00", 52.800, 12.900)]),
        ("gta3", "3rd Guards Tank Army", "A", "army", "Pavel Rybalko", [
            ("1945-04-16T12:00", 51.620, 14.700, "engaged"), ("1945-04-18T12:00", 51.650, 14.380), ("1945-04-20T12:00", 52.000, 13.700),
            ("1945-04-21T12:00", 52.220, 13.450), ("1945-04-24T12:00", 52.390, 13.500, "engaged"), ("1945-04-27T12:00", 52.460, 13.300, "engaged"),
            ("1945-05-02T06:00", 52.490, 13.300)]),
        ("gta4", "4th Guards Tank Army", "A", "army", "Dmitry Lelyushenko", [
            ("1945-04-16T12:00", 51.560, 14.700, "engaged"), ("1945-04-18T12:00", 51.650, 14.200), ("1945-04-21T12:00", 52.000, 13.250),
            ("1945-04-25T12:00", 52.470, 12.870, "engaged"), ("1945-04-28T12:00", 52.250, 12.950, "engaged"), ("1945-05-02T06:00", 52.380, 13.060)]),
        ("gds5", "5th Guards Army", "A", "army", "Alexei Zhadov", [
            ("1945-04-16T03:00", 51.550, 14.720, "engaged"), ("1945-04-20T12:00", 51.580, 13.900), ("1945-04-25T12:00", 51.560, 13.010, "engaged"),
            ("1945-05-02T06:00", 51.560, 13.050)]),
        ("gds3", "3rd Guards Army", "A", "army", "Vasily Gordov", [
            ("1945-04-16T03:00", 51.720, 14.700, "engaged"), ("1945-04-20T12:00", 51.850, 14.200), ("1945-04-24T12:00", 52.050, 13.850, "engaged"),
            ("1945-04-28T12:00", 52.110, 13.700, "engaged"), ("1945-05-02T06:00", 52.150, 13.600)]),
        ("us69", "US 69th Infantry Division", "A", "division", "Emil Reinhardt", [
            ("1945-04-18T12:00", 51.540, 12.720), ("1945-04-22T12:00", 51.550, 12.750), ("1945-04-25T13:30", 51.560, 13.000, "engaged"),
            ("1945-05-02T06:00", 51.560, 12.950)]),
        ("x9", "9th Army", "X", "army", "Theodor Busse", [
            ("1945-04-16T03:00", 52.530, 14.380, "engaged"), ("1945-04-19T12:00", 52.400, 14.250, "engaged"), ("1945-04-24T12:00", 52.200, 13.900, "surrounded"),
            ("1945-04-28T12:00", 52.110, 13.700, "surrounded"), ("1945-05-01T12:00", 52.240, 12.970, "routed")]),
        ("lvi", "LVI Panzer Corps", "X", "corps", "Helmuth Weidling", [
            ("1945-04-16T03:00", 52.535, 14.380, "engaged"), ("1945-04-19T12:00", 52.500, 14.140, "engaged"), ("1945-04-22T12:00", 52.490, 13.650, 0.4),
            ("1945-04-26T12:00", 52.500, 13.420, "surrounded"), ("1945-05-02T06:00", 52.510, 13.380, "routed")]),
        ("nordland", "11th SS Panzergrenadier Division Nordland", "X", "division", "Gustav Krukenberg", [
            ("1945-04-16T12:00", 52.580, 14.250), ("1945-04-19T12:00", 52.520, 14.050, "engaged"), ("1945-04-25T12:00", 52.480, 13.450, "engaged"),
            ("1945-04-29T12:00", 52.505, 13.385, "surrounded"), ("1945-05-02T06:00", 52.520, 13.390, "routed")]),
        ("x12", "12th Army", "X", "army", "Walther Wenck", [
            ("1945-04-20T12:00", 52.250, 12.750), ("1945-04-24T12:00", 52.200, 12.800), ("1945-04-28T12:00", 52.240, 12.970, "engaged"),
            ("1945-04-30T12:00", 52.340, 12.950, "engaged"), ("1945-05-02T12:00", 52.300, 12.750)]),
        ("steiner", "Army Detachment Steiner", "X", "corps", "Felix Steiner", [
            ("1945-04-21T12:00", 52.830, 13.800), ("1945-04-23T12:00", 52.780, 13.400, "engaged"), ("1945-04-26T12:00", 52.800, 13.250),
            ("1945-05-02T06:00", 52.880, 12.900)]),
        ("pz4", "4th Panzer Army", "X", "army", "Fritz-Hubert Gräser", [
            ("1945-04-16T03:00", 51.650, 14.680, "engaged"), ("1945-04-18T12:00", 51.570, 14.370, "routed"), ("1945-04-22T12:00", 51.520, 14.100, "engaged"),
            ("1945-05-02T06:00", 51.520, 14.000)]),
    ],
    lines=[
        ("1945-04-16T03:00", "X", [(14.27, 52.88), (14.38, 52.74), (14.50, 52.66), (14.62, 52.58), (14.58, 52.45), (14.56, 52.30), (14.70, 52.10), (14.73, 51.90), (14.65, 51.70), (14.75, 51.52)]),
        ("1945-04-20T12:00", "X", [(14.10, 52.88), (13.90, 52.72), (14.10, 52.55), (14.10, 52.40), (14.20, 52.25), (13.90, 52.05), (13.60, 51.95), (13.40, 51.75)]),
        ("1945-04-25T12:00", "X", [(13.30, 52.70), (13.15, 52.60), (13.10, 52.52), (13.15, 52.43), (13.30, 52.40), (13.45, 52.42), (13.55, 52.48), (13.55, 52.56), (13.45, 52.64), (13.30, 52.70)]),
        ("1945-04-28T12:00", "X", [(13.25, 52.56), (13.18, 52.52), (13.25, 52.47), (13.38, 52.47), (13.47, 52.50), (13.45, 52.55), (13.35, 52.57), (13.25, 52.56)]),
        ("1945-05-01T12:00", "X", [(13.30, 52.525), (13.33, 52.505), (13.38, 52.500), (13.41, 52.515), (13.38, 52.530), (13.33, 52.532), (13.30, 52.525)]),
    ],
    places=[
        ("Küstrin", 52.583, 14.643), ("Seelow Heights", 52.533, 14.383), ("Müncheberg", 52.506, 14.138), ("Kienitz", 52.680, 14.430),
        ("Frankfurt (Oder)", 52.347, 14.551), ("Cottbus", 51.756, 14.333), ("Spremberg", 51.570, 14.373), ("Forst (Neisse)", 51.734, 14.637),
        ("Zossen", 52.217, 13.448), ("Halbe", 52.112, 13.700), ("Beelitz", 52.237, 12.970), ("Potsdam", 52.396, 13.058),
        ("Ketzin", 52.477, 12.846), ("Torgau (Elbe)", 51.560, 13.007), ("Bernau", 52.680, 13.590), ("Oranienburg", 52.755, 13.237),
        ("Tempelhof airport", 52.473, 13.403), ("Schönefeld", 52.390, 13.510), ("Alexanderplatz", 52.522, 13.413), ("Reichstag", 52.519, 13.376),
        ("Führerbunker / Reich Chancellery", 52.512, 13.381), ("Tiergarten", 52.514, 13.350), ("Seelow", 52.533, 14.383), ("Eberswalde", 52.833, 13.820),
    ],
)

BATTLES = [NORMANDY, BULGE, MARKET_GARDEN, BERLIN]
