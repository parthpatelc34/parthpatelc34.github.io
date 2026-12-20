from convoys_routes import *
WD = "Woodman, Arctic Convoys 1941–1945"
S = ("Wikipedia", WD, "convoyweb.org.uk")
LW = "Luftwaffe"; UB = "U-boats"
ROUTES = {
 "IA": ("Hvalfjörður → Archangel", PQ_A), "IM": ("Hvalfjörður → Murmansk", PQ_M),
 "EM": ("Loch Ewe → Kola Inlet", JW_K), "EA": ("Loch Ewe → Archangel", JW_A),
 "SA": ("Scapa Flow → Archangel", SCAPA + TO_ARCH),
 "AI": ("Archangel → Iceland", QP_A_ICE), "MI": ("Murmansk → Iceland", QP_M_ICE),
 "AU": ("Archangel → UK", QP_A_UK), "MU": ("Kola Inlet → UK", RA),
}
# id, rk, sailed, arrived, ships, sunk, lost_esc, attackers, text, own_article
ROWS = [
("Dervish", "IA", "1941-08-21", "1941-08-31", 6, 0, None, "", "Operation Dervish, the first Allied convoy to North Russia, delivered raw materials and Hurricane fighters without loss.", "Operation_Dervish_(1941)"),
("PQ 1", "IA", "1941-09-29", "1941-10-11", 11, 0, None, "", "First convoy of the numbered PQ series; arrived without loss.", 1),
("PQ 2", "SA", "1941-10-17", "1941-10-30", 6, 0, None, "", "Sailed from Scapa Flow and arrived without loss.", 1),
("PQ 3", "IA", "1941-11-09", "1941-11-22", 8, 0, None, "", "One ship turned back damaged by ice; the rest arrived safely.", 1),
("PQ 4", "IA", "1941-11-17", "1941-11-28", 8, 0, None, "", "Arrived at Archangel without loss.", 1),
("PQ 5", "IA", "1941-11-27", "1941-12-13", 7, 0, None, "", "Delayed by ice in the White Sea but suffered no losses.", 1),
("PQ 6", "IM", "1941-12-08", "1941-12-23", 8, 0, None, "", "Diverted to Murmansk as ice closed the White Sea.", 1),
("PQ 7a", "IM", "1941-12-26", "1942-01-12", 2, 1, None, UB, "A two-ship convoy; the straggling Waziristan was sunk by U-134, the first merchant ship lost on the Arctic route.", "Convoy_PQ_7"),
("PQ 7b", "IM", "1941-12-31", "1942-01-11", 9, 0, None, "", "Arrived at Murmansk without loss.", "Convoy_PQ_7"),
("PQ 8", "IM", "1942-01-08", "1942-01-17", 8, 0, 1, UB, "The destroyer HMS Matabele was torpedoed by U-454 with the loss of all but two of her crew; a merchant ship was damaged.", 1),
("PQ 11", "EM", "1942-02-14", "1942-02-22", 13, 0, None, "", "Sailed from Loch Ewe and reached Murmansk without loss.", 1),
("PQ 12", "IM", "1942-03-01", "1942-03-12", 16, 0, None, "Tirpitz (unsuccessful sortie)", "Tirpitz sortied against PQ 12 and QP 8 but missed both; carrier aircraft from Victorious attacked her unsuccessfully on 9 March.", 1),
("PQ 13", "IM", "1942-03-20", "1942-03-31", 19, 5, None, "U-boats; Luftwaffe; destroyers", "Scattered by a gale and attacked by aircraft, U-boats and destroyers; HMS Trinidad was hit by her own circling torpedo and Z26 was sunk.", 1),
("PQ 14", "IM", "1942-04-08", "1942-04-19", 24, 1, None, UB, "Sixteen ships turned back after running into pack ice; Empire Howard was sunk by U-403.", 1),
("PQ 15", "IM", "1942-04-26", "1942-05-05", 25, 3, None, "Luftwaffe torpedo bombers", "Three ships sunk by torpedo bombers; the Polish submarine Jastrząb was mistakenly sunk by escorts.", 1),
("PQ 16", "IM", "1942-05-21", "1942-05-30", 35, 7, None, "Luftwaffe; U-boats", "Sustained heavy air attack in near-continuous daylight but most ships got through; considered a qualified success.", 1),
("PQ 17", "IA", "1942-06-27", "1942-07-28", 35, 24, None, "Luftwaffe; U-boats", "Ordered to scatter on 4 July 1942 on fear of attack by Tirpitz; isolated merchants were picked off by aircraft and U-boats in the worst Arctic convoy disaster.", 1),
("PQ 18", "EA", "1942-09-02", "1942-09-21", 40, 13, None, "Luftwaffe; U-boats", "Accompanied by the escort carrier HMS Avenger; heavy losses to massed torpedo bombers, but the Luftwaffe lost some 40 aircraft and three U-boats were sunk.", 1),
("QP 1", "AU", "1941-09-28", "1941-10-09", 14, 0, None, "", "First return convoy from North Russia; no losses.", 1),
("QP 2", "AU", "1941-11-03", "1941-11-17", 12, 0, None, "", "Returned without loss.", 1),
("QP 3", "AU", "1941-11-27", "1941-12-07", 10, 0, None, "", "Returned without loss.", 1),
("QP 4", "AU", "1941-12-29", "1942-01-09", 13, 0, None, "", "Returned without loss.", 1),
("QP 5", "MI", "1942-01-13", "1942-01-24", 4, 0, None, "", "Returned without loss.", 1),
("QP 6", "MU", "1942-01-24", "1942-02-02", 6, 0, None, "", "Returned without loss.", 1),
("QP 7", "MI", "1942-02-12", "1942-02-22", 8, 0, None, "", "Returned without loss.", 1),
("QP 8", "MI", "1942-03-01", "1942-03-11", 15, 1, None, "Destroyers", "Sailed during Tirpitz's sortie; the straggler Ijora was sunk by German destroyers.", 1),
("QP 9", "MI", "1942-03-21", "1942-04-03", 18, 0, None, UB, "No losses; the minesweeper Sharpshooter rammed and sank U-655.", 1),
("QP 10", "MI", "1942-04-10", "1942-04-21", 16, 4, None, "Luftwaffe; U-boats", "Lost two ships to bombers and two to U-boats.", 1),
("QP 11", "MI", "1942-04-28", "1942-05-07", 13, 1, 1, "U-boats; destroyers", "The cruiser HMS Edinburgh, carrying Soviet gold, was torpedoed by U-456 and later scuttled after an action with German destroyers.", 1),
("QP 12", "MI", "1942-05-21", "1942-05-29", 15, 0, None, "", "Returned without loss.", 1),
("QP 13", "AI", "1942-06-26", "1942-07-07", 35, 5, 1, "(own minefield)", "Strayed into a British minefield off Iceland in poor visibility; HMS Niger and five merchant ships were sunk.", 1),
("QP 14", "AU", "1942-09-13", "1942-09-26", 17, 3, 2, UB, "Carried survivors of PQ 17; U-boats sank three merchants, HMS Leda, HMS Somali and the fleet oiler Gray Ranger.", 1),
("QP 15", "MU", "1942-11-17", "1942-11-30", 30, 2, None, UB, "Scattered by storms; two ships sunk by U-boats.", 1),
("JW 51A", "EM", "1942-12-15", "1942-12-25", 16, 0, None, "", "The first JW convoy, unmolested.", 1),
("JW 51B", "EM", "1942-12-22", "1943-01-04", 14, 0, 2, "Admiral Hipper; Lützow; destroyers", "Battle of the Barents Sea, 31 December 1942: Sherbrooke's destroyers held off Hipper and Lützow until Force R arrived. Achates and Bramble were lost; no merchant was lost, and Hitler's fury led to Raeder's resignation.", 1),
("RA 51", "MU", "1942-12-30", "1943-01-11", 14, 0, None, "", "Returned without loss.", 1),
("JW 52", "EM", "1943-01-17", "1943-01-27", 14, 0, None, LW, "Arrived without loss.", 1),
("RA 52", "MU", "1943-01-29", "1943-02-09", 11, 1, None, UB, "One ship sunk by U-255.", 1),
("JW 53", "EM", "1943-02-15", "1943-02-27", 28, 0, None, LW, "Battered by severe weather and air attack, but no ships sunk.", 1),
("RA 53", "MU", "1943-03-01", "1943-03-14", 30, 4, None, UB, "Lost three ships to U-boats and one to the weather; Arctic convoys were then suspended until November 1943.", 1),
("RA 54A", "MU", "1943-11-01", "1943-11-14", 13, 0, None, "", "First return convoy after the 1943 summer suspension.", 1),
("JW 54A", "EM", "1943-11-15", "1943-11-24", 18, 0, None, "", "Arrived without loss.", 1),
("JW 55A", "EM", "1943-12-12", "1943-12-22", 19, 0, None, "", "Arrived without loss.", 1),
("JW 55B", "EM", "1943-12-20", "1943-12-30", 19, 0, None, "Scharnhorst", "Target of Scharnhorst's sortie; at the Battle of the North Cape (26 December 1943) she was sunk by Fraser's Duke of York force.", 1),
("RA 55A", "MU", "1943-12-22", "1944-01-01", 22, 0, None, "", "Returned without loss during the North Cape battle.", 1),
("JW 56A", "EM", "1944-01-12", "1944-01-28", 20, 3, None, UB, "Storm-damaged ships put back; three merchants were sunk by U-boats.", 1),
("JW 56B", "EM", "1944-01-22", "1944-02-01", 16, 0, 1, UB, "HMS Hardy was sunk by an acoustic torpedo.", 1),
("JW 57", "EM", "1944-02-20", "1944-02-28", 42, 0, 1, UB, "HMS Mahratta was sunk with heavy loss of life; no merchants lost.", 1),
("RA 57", "MU", "1944-03-02", "1944-03-10", 31, 1, None, UB, "One ship lost; aircraft from HMS Chaser sank three U-boats.", 1),
("JW 58", "EM", "1944-03-27", "1944-04-04", 49, 0, None, UB, "Strongly escorted by two escort carriers and Walker's group; several U-boats were sunk and no merchants lost.", 1),
("RA 59", "MU", "1944-04-28", "1944-05-06", 45, 1, None, UB, "Carried Soviet crews to man ships lent by Britain; one merchant lost.", 1),
("JW 59", "EM", "1944-08-15", "1944-08-25", 33, 0, 1, UB, "HMS Kite was sunk by U-344.", 1),
("RA 60", "MU", "1944-09-28", "1944-10-05", 30, 2, None, UB, "Two ships sunk by U-310.", 1),
("JW 64", "EM", "1945-02-03", "1945-02-15", 26, 0, 1, "Luftwaffe; U-boats", "Survived heavy torpedo-bomber attacks; the corvette Denbigh Castle was torpedoed and lost.", 1),
("RA 64", "MU", "1945-02-17", "1945-02-28", 34, 2, 1, "Luftwaffe; U-boats", "Fought U-boats, torpedo bombers and violent storms; HMS Bluebell blew up with one survivor.", 1),
("JW 65", "EM", "1945-03-11", "1945-03-21", 24, 2, 1, UB, "Lost two merchants and HMS Lapwing to U-boats waiting off the Kola Inlet.", 1),
("RA 66", "MU", "1945-04-29", "1945-05-08", None, 0, 1, UB, "HMS Goodall was sunk off the Kola Inlet in the last naval action of the Arctic campaign.", 1),
]
# no Wikipedia article (checked Dec 2026): link the Arctic convoys list, whose table gave their dates
NO_ARTICLE = {"JW 52", "JW 53", "JW 59", "JW 64", "JW 65", "RA 51", "RA 52", "RA 53", "RA 54A", "RA 57", "RA 59", "RA 60", "RA 64", "RA 66"}
CONVOYS = []
for (cid, rk, d, e, ships, sunk, le, att, txt, art) in ROWS:
    route, pts = ROUTES[rk]
    name = ("Operation " if cid == "Dervish" else "Convoy ") + cid
    noart = cid in NO_ARTICLE
    wiki = W + ("Arctic_convoys_of_World_War_II" if noart else
                art if isinstance(art, str) else "Convoy_" + cid.replace(" ", "_"))
    CONVOYS.append(C(cid.replace(" ", ""), name, route, d, e, "A", pts, txt, att, wiki=wiki,
                     ships=ships, sunk=sunk, lost_esc=le, src=S, v=0 if noart else 1))
