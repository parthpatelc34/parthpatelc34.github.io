"""Validate raids_*.py data and write ../data/raids.json."""
import json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import raids_asia, raids_axis_europe, raids_germany, raids_med_occupied, raids_japan  # noqa

MODS = {"asia": raids_asia, "axis_europe": raids_axis_europe, "germany": raids_germany,
        "med_occupied": raids_med_occupied, "japan": raids_japan}
REQ = ["id", "n", "d", "la", "lo", "city", "c", "by", "force", "txt", "wiki"]
NUM = ["ac", "tons", "dead", "lost"]
ORDER = REQ[:3] + ["e"] + REQ[3:] + NUM + ["src", "v"]
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check(x, errs):
    i = x.get("id", "?")
    for k in REQ:
        if x.get(k) in (None, ""):
            errs.append(f"{i}: missing {k}")
    for k in ("d", "e"):
        v = x.get(k)
        if v is None:
            continue
        if not DATE.match(v) or not ("1937-07-01" <= v <= "1945-08-31"):
            errs.append(f"{i}: bad {k} {v}")
    if x.get("e") and x["e"] < x["d"]:
        errs.append(f"{i}: end before start")
    if not (-45 <= x.get("la", 99) <= 72 and -170 <= x.get("lo", 999) <= 180):
        errs.append(f"{i}: bad coords")
    for k in ("c", "by"):
        if not re.match(r"^[A-Z]{3}$", x.get(k, "")):
            errs.append(f"{i}: bad {k}")
    if not x.get("wiki", "").startswith("https://en.wikipedia.org/wiki/"):
        errs.append(f"{i}: bad wiki")
    for k in NUM:
        v = x.get(k)
        if v is None:
            continue
        if isinstance(v, list):
            if len(v) != 2 or v[0] > v[1]:
                errs.append(f"{i}: bad range {k}")
            elif v[0] == v[1]:
                x[k] = v[0]
        elif not isinstance(v, (int, float)) or v < 0:
            errs.append(f"{i}: bad {k}")


def main():
    out, errs, seen, theater = [], [], set(), Counter()
    for t, m in MODS.items():
        for x in m.RAIDS:
            x = dict(x)
            check(x, errs)
            if x["id"] in seen:
                errs.append(f"dup id {x['id']}")
            seen.add(x["id"])
            theater[t] += 1
            out.append({k: x[k] for k in ORDER if k in x})
    if errs:
        print("\n".join(errs)); sys.exit(1)
    out.sort(key=lambda x: (x["d"], x["id"]))
    p = os.path.join(HERE, "..", "data", "raids.json")
    with open(p, "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {len(out)} raids -> {os.path.normpath(p)}")
    print("by theater file:", dict(theater))
    print("by attacker:", dict(Counter(x["by"] for x in out).most_common()))


if __name__ == "__main__":
    main()
