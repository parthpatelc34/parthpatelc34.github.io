#!/usr/bin/env python3
"""Validate convoy data (convoys_*.py) and write ../data/convoys.json."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convoys_atlantic, convoys_arctic, convoys_med_pacific

REQ = ["id", "n", "route", "d", "e", "side", "attackers", "pts", "txt", "wiki", "src"]
NUM = ["ships", "esc", "sunk", "grt_sunk", "lost_esc"]
FLAG = ["v"]
ORDER = REQ[:6] + NUM + REQ[6:] + FLAG
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def validate(c, errs):
    w = lambda m: errs.append(f"{c.get('id')}: {m}")
    for k in REQ:
        if k not in c: w(f"missing {k}")
    for k in c:
        if k not in REQ and k not in NUM and k not in FLAG: w(f"unknown key {k}")
    d, e = c.get("d", ""), c.get("e", "")
    if not (ISO.match(d) and ISO.match(e)): w("bad date format")
    elif not ("1939-09-01" <= d <= e <= "1945-08-31"): w(f"date order/range {d}..{e}")
    if c.get("side") not in ("A", "X"): w("side")
    pts = c.get("pts", [])
    if len(pts) < 3: w("fewer than 3 points")
    for p in pts:
        if not (len(p) == 2 and -180 <= p[0] <= 180 and -60 <= p[1] <= 80): w(f"bad point {p}")
    for a, b in zip(pts, pts[1:]):
        if abs(a[0] - b[0]) > 40 or abs(a[1] - b[1]) > 25: w(f"jump {a}->{b}")
    for k in NUM:
        if k in c and not (isinstance(c[k], int) and c[k] >= 0): w(f"bad {k}")
    if "ships" in c and "sunk" in c and c["sunk"] > c["ships"]: w("sunk > ships")
    if not c.get("wiki", "").startswith("https://en.wikipedia.org/wiki/"): w("wiki url")
    if not c.get("txt") or not c.get("src"): w("txt/src empty")

def main():
    allc = convoys_atlantic.CONVOYS + convoys_arctic.CONVOYS + convoys_med_pacific.CONVOYS
    errs = []
    ids = collections.Counter(c["id"] for c in allc)
    errs += [f"duplicate id {i}" for i, n in ids.items() if n > 1]
    for c in allc: validate(c, errs)
    if errs:
        print("\n".join(errs)); sys.exit(1)
    allc.sort(key=lambda c: (c["d"], c["id"]))
    out = [{k: c[k] for k in ORDER if k in c} for c in allc]
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "convoys.json")
    with open(path, "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {len(out)} convoys -> {os.path.normpath(path)}")
    print("by file: atlantic", len(convoys_atlantic.CONVOYS), "arctic", len(convoys_arctic.CONVOYS), "med/pacific", len(convoys_med_pacific.CONVOYS))
    print("sunk total:", sum(c.get("sunk", 0) for c in out))

if __name__ == "__main__":
    main()
