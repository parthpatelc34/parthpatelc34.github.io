"""Build and validate data/tactical/<id>.json + index.json from tactical_*.py modules.

Module format (compact literals):
  B = dict(id, n, box=[w,s,e,n], start, end, src,
           phases=[(t, heading, txt)],
           units=[(id, name, side, kind, cmd, [(t, la, lo, s?), ...])],
           lines=[(t, side, [(lo, la), ...])],
           places=[(name, la, lo)])
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from ww2lib import DATA, words
import tactical_west, tactical_east, tactical_pacific, tactical_more

KINDS = {"division", "regiment", "brigade", "corps", "army", "carrier", "battleship", "cruiser",
         "destroyer group", "air group", "battalion", "task force", "fleet", "front", "army group", "submarine"}
STAT = {"engaged", "routed", "sunk", "surrounded"}
errs = []

def err(m):
    errs.append(m)

def inbox(box, la, lo, w, slack=0.02):
    W, S, E, N = box
    if not (W - slack <= lo <= E + slack and S - slack <= la <= N + slack):
        err(f"{w}: ({la},{lo}) outside box {box}")

def build(b, ids):
    i = b["id"]
    if i not in ids: err(f"{i}: not in battles.json/battles2.json")
    box, st, en = b["box"], b["start"], b["end"]
    W, S, E, N = box
    if not (W < E and S < N): err(f"{i}: bad box")
    if not (8 <= len(b["phases"]) <= 20): err(f"{i}: {len(b['phases'])} phases")
    if not (15 <= len(b["units"]) <= 40): err(f"{i}: {len(b['units'])} units")
    if not (10 <= len(b["places"]) <= 30): err(f"{i}: {len(b['places'])} places")
    def tchk(t, w):
        if len(t) != 16 or t[10] != "T": err(f"{w}: bad time {t}")
        if not (st <= t <= en): err(f"{w}: time {t} outside {st}..{en}")
    phases = []
    prev = ""
    for t, h, txt in b["phases"]:
        tchk(t, f"{i} phase {h}")
        if t < prev: err(f"{i}: phases out of order at {t}")
        prev = t
        n = words(txt)
        if not (35 <= n <= 100): err(f"{i} phase '{h}': {n} words")
        phases.append(dict(t=t, h=h, txt=txt))
    units, seen = [], set()
    for uid, n, side, kind, cmd, tr in b["units"]:
        w = f"{i}/{uid}"
        if uid in seen: err(f"{w}: dup id")
        seen.add(uid)
        if side not in ("A", "X"): err(f"{w}: side")
        if kind not in KINDS: err(f"{w}: kind {kind}")
        if len(tr) < 4: err(f"{w}: only {len(tr)} stops")
        track, prev = [], ""
        for p in tr:
            t, la, lo = p[:3]
            tchk(t, w)
            if t < prev: err(f"{w}: track out of order at {t}")
            prev = t
            inbox(box, la, lo, w)
            d = dict(t=t, la=la, lo=lo)
            if len(p) > 3:
                s = p[3]
                if not ((isinstance(s, (int, float)) and 0 <= s <= 1) or s in STAT): err(f"{w}: bad s {s}")
                d["s"] = s
            track.append(d)
        u = dict(id=uid, n=n, side=side, kind=kind, track=track)
        if cmd: u["cmd"] = cmd
        units.append(u)
    lines = []
    for t, side, pts in b.get("lines", []):
        tchk(t, f"{i} line")
        for lo, la in pts: inbox(box, la, lo, f"{i} line {t}", 0.05)
        lines.append(dict(t=t, side=side, pts=[[lo, la] for lo, la in pts]))
    places = []
    for n, la, lo in b["places"]:
        inbox(box, la, lo, f"{i} place {n}")
        places.append(dict(n=n, la=la, lo=lo))
    return dict(id=i, n=b["n"], box=box, start=st, end=en, phases=phases, units=units,
                lines=lines, places=places, src=b["src"])

def main():
    ids = set()
    for fn in ("battles.json", "battles2.json"):
        fp = os.path.join(DATA, fn)
        if os.path.exists(fp):
            ids |= {x["id"] for x in json.load(open(fp))}
    out = []
    for m in (tactical_west, tactical_east, tactical_pacific, tactical_more):
        for b in m.BATTLES:
            out.append(build(b, ids))
    if errs:
        print("\n".join(errs)); sys.exit(1)
    d = os.path.join(DATA, "tactical")
    os.makedirs(d, exist_ok=True)
    for o in out:
        with open(os.path.join(d, o["id"] + ".json"), "w") as f:
            json.dump(o, f, ensure_ascii=False, separators=(",", ":"))
        print("wrote", o["id"], len(o["phases"]), "phases", len(o["units"]), "units", len(o["places"]), "places")
    idx = [dict(id=o["id"], n=o["n"], start=o["start"], end=o["end"], box=o["box"]) for o in out]
    with open(os.path.join(d, "index.json"), "w") as f:
        json.dump(idx, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote index.json", len(idx))

if __name__ == "__main__":
    main()
