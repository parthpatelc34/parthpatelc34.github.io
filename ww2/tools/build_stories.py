"""Build and validate data/stories.json from story modules + guided tour."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from ww2lib import check_box, check_date, check_slug, words, write
import stories_europe, stories_europe2, stories_asia

ORDER = ["blitzkrieg", "britain-blitz", "barbarossa", "atlantic", "north-africa", "pearl-harbor",
         "midway-guadalcanal", "stalingrad", "china", "kursk-bagration", "italy", "holocaust",
         "dday-rhine", "island-hopping", "berlin"]

def T(d, box, mark, txt):
    return dict(d=d, box=box, mark=mark, txt=txt) if mark else dict(d=d, box=box, txt=txt)

TOUR = [
 T("1937-07-07", [113.0, 36.0, 120.0, 42.0], ["marco-polo-bridge-incident"], "A skirmish at the Marco Polo Bridge near Beijing escalates into full-scale war between Japan and China. For China, World War II begins here, more than two years before it does in Europe."),
 T("1937-12-13", [117.0, 30.0, 122.5, 33.0], ["battle-of-shanghai", "nanjing-massacre"], "After three months of fighting at Shanghai, Japanese troops capture the Chinese capital, Nanjing. Weeks of mass killing and rape follow, with victims commonly estimated in the hundreds of thousands."),
 T("1938-09-30", [5.0, 46.0, 24.0, 55.0], [], "At Munich, Britain and France agree to let Germany annex the Sudetenland from Czechoslovakia. Germany had already absorbed Austria in March; in March 1939 it occupies the rest of the Czech lands."),
 T("1939-09-01", [13.5, 48.8, 24.5, 55.0], ["invasion-of-poland"], "Germany invades Poland; Britain and France declare war two days later. The Soviet Union invades from the east on 17 September under its secret pact with Hitler, and Poland is partitioned within five weeks."),
 T("1940-05-10", [-5.0, 42.5, 8.5, 53.5], ["battle-of-france", "dunkirk-evacuation"], "Germany attacks in the West. Panzers break through the Ardennes and reach the Channel in ten days; about 338,000 Allied troops are evacuated from Dunkirk, and France signs an armistice on 22 June."),
 T("1940-09-15", [-6.0, 49.5, 3.0, 55.0], ["battle-of-britain", "the-blitz"], "RAF Fighter Command defeats the Luftwaffe's daylight offensive over southern England, and Hitler postpones his invasion of Britain. The night Blitz on British cities goes on until May 1941, killing about 43,000 civilians."),
 T("1941-02-07", [19.0, 29.5, 30.0, 33.0], ["operation-compass", "battle-of-beda-fomm"], "In Operation Compass a small British and Commonwealth force destroys Italy's Tenth Army in Libya, taking about 130,000 prisoners. Within days, Rommel arrives with German reinforcements and the desert war begins in earnest."),
 T("1941-06-22", [18.0, 44.0, 40.0, 61.0], ["operation-barbarossa"], "Germany and its allies invade the Soviet Union with about 3.8 million troops. Vast encirclements capture millions of Soviet soldiers, and behind the front mobile killing squads begin murdering Jews en masse."),
 T("1941-12-07", [-160.0, 18.0, -155.0, 23.0], ["attack-on-pearl-harbor"], "Japanese carrier aircraft attack the US Pacific Fleet at Pearl Harbor, killing 2,403 Americans. Japan strikes Malaya, Hong Kong and the Philippines the same day, and the war becomes truly global."),
 T("1941-12-05", [32.0, 53.0, 40.0, 58.0], ["battle-of-moscow"], "The Red Army counter-attacks in the snow before Moscow and drives the exhausted Germans back up to 250 km. Hitler's plan to defeat the USSR in a single campaign has failed."),
 T("1942-02-15", [99.0, -10.0, 120.0, 8.0], ["battle-of-singapore", "battle-of-the-java-sea"], "Singapore surrenders with about 80,000 British, Indian and Australian troops. Within weeks Japan controls the Dutch East Indies, the Philippines and Burma, an empire from India's border to the central Pacific."),
 T("1942-06-04", [-180.0, 25.0, -170.0, 35.0], ["battle-of-midway"], "At Midway, American dive bombers sink four Japanese fleet carriers in a single day. Codebreaking let the US Navy set the ambush, and Japan's offensive power at sea never recovers."),
 T("1942-08-07", [155.0, -12.0, 164.0, -6.0], ["guadalcanal-campaign"], "US Marines land on Guadalcanal in the Solomon Islands. Six months of jungle and night naval fighting follow before Japan withdraws in February 1943."),
 T("1942-11-04", [27.0, 29.5, 31.0, 32.0], ["second-battle-of-el-alamein", "operation-torch"], "Montgomery's Eighth Army breaks Rommel's line at El Alamein. Four days later Anglo-American forces land in Morocco and Algeria, and by May 1943 about 250,000 Axis troops surrender in Tunisia."),
 T("1943-02-02", [42.0, 47.5, 46.0, 50.0], ["battle-of-stalingrad", "operation-uranus"], "The last German troops in Stalingrad surrender. Encircled since November, Sixth Army has been destroyed; about 91,000 prisoners march into captivity and few will return."),
 T("1943-05-24", [-50.0, 40.0, -10.0, 62.0], ["battle-of-the-atlantic"], "After losing 41 U-boats in 'Black May', Admiral Dönitz withdraws his wolf packs from the North Atlantic. Long-range aircraft, radar, escort carriers and codebreaking have turned the Battle of the Atlantic."),
 T("1943-07-12", [35.0, 50.0, 38.5, 53.5], ["battle-of-kursk", "battle-of-prokhorovka"], "Germany's last great offensive in the east breaks on Soviet defences at Kursk, culminating in the tank clash at Prokhorovka. From here the Red Army holds the initiative to the end of the war."),
 T("1943-09-08", [8.0, 36.5, 18.5, 46.5], ["allied-invasion-of-sicily", "allied-invasion-of-italy"], "Italy's surrender is announced, weeks after Mussolini's fall. Germany occupies the country and the Allies face a long, costly fight up the peninsula; Rome falls only on 4 June 1944."),
 T("1944-06-06", [-2.0, 48.8, 0.6, 49.8], ["normandy-landings", "operation-overlord"], "On D-Day about 156,000 Allied troops land in Normandy from the sea and air. After ten weeks of hard fighting, the German armies in France are shattered at Falaise and Paris is liberated on 25 August."),
 T("1944-06-22", [22.0, 51.5, 33.0, 57.0], ["operation-bagration"], "The Soviets launch Operation Bagration in Belarus and destroy Germany's Army Group Centre in weeks. It is the Wehrmacht's worst defeat of the war and carries the Red Army to the gates of Warsaw."),
 T("1944-10-23", [118.0, 8.0, 128.0, 16.0], ["battle-of-leyte-gulf"], "The largest naval battle in history is fought off the Philippines. The Japanese navy is effectively destroyed as a fighting force, and the first organised kamikaze attacks appear."),
 T("1944-12-16", [4.0, 49.3, 7.0, 51.0], ["battle-of-the-bulge"], "Hitler's surprise offensive through the Ardennes creates the 'Bulge' in the American line. Bastogne holds, and by January the attack has failed, spending Germany's last reserves."),
 T("1945-01-27", [18.5, 49.7, 19.5, 50.3], ["vistula-oder-offensive"], "Soviet troops liberate Auschwitz, where at least 1.1 million people were murdered. In all, about six million Jews were killed in the Holocaust."),
 T("1945-05-08", [12.5, 52.2, 14.0, 52.8], ["battle-of-berlin", "german-instrument-of-surrender"], "Berlin has fallen and Hitler is dead. Germany surrenders unconditionally, ending the war in Europe; victory is celebrated on 8 May in the West and 9 May in the Soviet Union."),
 T("1945-09-02", [127.0, 24.0, 142.0, 38.0], ["battle-of-okinawa", "atomic-bombings-of-hiroshima-and-nagasaki", "surrender-of-japan"], "After Okinawa, the atomic bombings of Hiroshima and Nagasaki and the Soviet invasion of Manchuria, Japan surrenders aboard USS Missouri in Tokyo Bay. World War II, which killed some 70–85 million people, is over."),
]
TOUR.sort(key=lambda t: t["d"])

def main():
    allst = {s["id"]: s for m in (stories_europe, stories_europe2, stories_asia) for s in m.STORIES}
    assert set(allst) == set(ORDER), set(allst) ^ set(ORDER)
    stories = [allst[i] for i in ORDER]
    warn = 0
    for s in stories:
        check_slug(s["id"], s["id"])
        assert 6 <= len(s["ch"]) <= 10, (s["id"], len(s["ch"]))
        for i, c in enumerate(s["ch"]):
            w = f'{s["id"]}#{i}'
            check_date(c["a"], w); check_date(c["b"], w)
            assert c["a"] <= c["b"], w
            check_box(c["box"], w)
            for m in c["mark"]:
                check_slug(m, w)
            n = words(c["txt"])
            if not 80 <= n <= 140:
                print("WORDS", w, n); warn += 1
    assert len(TOUR) == 25, len(TOUR)
    for i, t in enumerate(TOUR):
        w = f"tour#{i}"
        check_date(t["d"], w); check_box(t["box"], w)
        assert "1937-01-01" <= t["d"] <= "1945-12-31"
        for m in t.get("mark", []):
            check_slug(m, w)
    write("stories.json", {"stories": stories, "tour": TOUR})
    print(len(stories), "stories,", sum(len(s["ch"]) for s in stories), "chapters,", len(TOUR), "tour stops,", warn, "word warnings")

if __name__ == "__main__":
    main()
