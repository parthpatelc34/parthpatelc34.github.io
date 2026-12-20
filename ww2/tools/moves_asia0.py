"""Shared helpers + validation for Asia/Pacific troop-movement data (moves_asia1..4)."""
import re, importlib

def F(id, n, side, c, kind, cmd, src, st, parent=None):
    f = {"id": id, "n": n, "side": side, "c": c, "kind": kind,
         "cmd": [{"n": a, "a": b, "b": e} for a, b, e in cmd],
         "src": src,
         "st": [dict({"d": s[0], "la": s[1], "lo": s[2]}, **({"note": s[3]} if len(s) > 3 and s[3] else {})) for s in st]}
    if parent:
        f["parent"] = parent
    return f

MODS = ["moves_asia1", "moves_asia2", "moves_asia3", "moves_asia4"]
KINDS = {"army group", "front", "army", "corps", "fleet", "task force", "air fleet"}

def all_forces():
    out = []
    for m in MODS:
        try:
            out += importlib.import_module(m).FORCES
        except ModuleNotFoundError:
            pass
    return out

def validate(forces=None):
    forces = forces if forces is not None else all_forces()
    errs, ids = [], set()
    for f in forces:
        i = f["id"]
        if i in ids: errs.append("dup id " + i)
        ids.add(i)
        if not re.fullmatch(r"[a-z0-9-]+", i): errs.append("bad id " + i)
        if f["side"] not in ("A", "X"): errs.append(i + " side")
        if f["kind"] not in KINDS: errs.append(i + " kind " + f["kind"])
        if not f["src"]: errs.append(i + " no src")
        st = f["st"]
        if len(st) < 3: errs.append(i + " only %d stops" % len(st))
        ds = [s["d"] for s in st]
        if ds != sorted(ds): errs.append(i + " dates unsorted")
        for s in st:
            if not re.fullmatch(r"19(3[6-9]|4[0-5])-\d\d-\d\d", s["d"]): errs.append(i + " bad date " + s["d"])
            la, lo = s["la"], s["lo"]
            # Asia-Pacific box: lat -45..62, lon 35..180 or -180..-150 (Hawaii/Midway/Aleutians)
            if not (-45 <= la <= 62 and (35 <= lo <= 180 or -180 <= lo <= -150)):
                errs.append("%s implausible %s %s,%s" % (i, s["d"], la, lo))
        for c in f["cmd"]:
            if c["a"] and c["b"] and c["a"] > c["b"]: errs.append(i + " cmd dates " + c["n"])
    for f in forces:
        if f.get("parent") and f["parent"] not in ids:
            errs.append(f["id"] + " parent missing " + f["parent"])
    return errs

if __name__ == "__main__":
    fs = all_forces()
    e = validate(fs)
    print("forces:", len(fs), "stops:", sum(len(f["st"]) for f in fs))
    for k in sorted({f["kind"] for f in fs}):
        print(" ", k, sum(1 for f in fs if f["kind"] == k))
    print("\n".join(e) if e else "OK")
