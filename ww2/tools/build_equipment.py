#!/usr/bin/env python3
"""Build data/equipment.json from equip_*.py (see SPEC2.md). Validates and writes JSON."""
import json, os, re, sys, unicodedata
from collections import Counter
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from equip_land import LAND
from equip_air import AIR
from equip_sea import SEA

CATS = {"tank", "assault gun/SPG", "armoured car/APC", "fighter", "bomber", "attack/dive bomber",
        "transport/recon aircraft", "naval aircraft", "carrier", "battleship", "cruiser", "destroyer",
        "submarine", "escort/other ship", "rifle/small arm", "machine gun", "artillery", "anti-tank gun",
        "anti-aircraft gun", "rocket/missile", "vehicle"}
SPECS = ("crew", "weight_t", "speed_kmh", "range_km", "armour_mm")
SRC = {
    "land": ["Wikipedia article (infobox production figures)", "Zaloga & Grandsen, Soviet Tanks and Combat Vehicles of WWII, 1984",
             "Chamberlain & Doyle, Encyclopedia of German Tanks of World War Two, 1999", "Ellis, World War II: A Statistical Survey, 1993"],
    "air": ["Wikipedia article (infobox production figures)", "Bishop (ed.), Encyclopedia of Weapons of World War II, 1998",
            "Ellis, World War II: A Statistical Survey, 1993"],
    "sea": ["Wikipedia article", "Conway's All the World's Fighting Ships 1922–1946, 1980"],
}


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    out, errs = [], []
    for group, rows in (("land", LAND), ("air", AIR), ("sea", SEA)):
        for r in rows:
            n, c, cat, first, built, specs, arm, note, wt = r
            if cat not in CATS:
                errs.append(f"{n}: bad cat {cat}")
            if not (1890 <= first <= 1945):
                errs.append(f"{n}: bad year {first}")
            if isinstance(built, list) and not (len(built) == 2 and built[0] <= built[1]):
                errs.append(f"{n}: bad range {built}")
            for k in specs:
                if k not in SPECS:
                    errs.append(f"{n}: bad spec {k}")
            d = {"id": slug(n), "n": n, "c": c, "cat": cat, "first": first}
            if built is not None:
                if isinstance(built, list) and built[0] == built[1]:
                    built = built[0]
                d["built"] = built
            d.update({k: specs[k] for k in SPECS if k in specs})
            d.update({"armament": arm, "note": note,
                      "wiki": "https://en.wikipedia.org/wiki/" + quote(wt.replace(" ", "_"), safe="()_,'"),
                      "src": SRC[group]})
            out.append(d)
    ids = Counter(d["id"] for d in out)
    errs += [f"duplicate id {i}" for i, k in ids.items() if k > 1]
    if errs:
        print("\n".join(errs)); sys.exit(1)
    path = os.path.join(HERE, "..", "data", "equipment.json")
    with open(path, "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(len(out), "items")
    print(Counter(d["cat"] for d in out).most_common())
    print(Counter(d["c"] for d in out).most_common())


if __name__ == "__main__":
    main()
