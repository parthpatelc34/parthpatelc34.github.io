"""Validate occupation_data.py / pows_data.py and write data/occupation.json and data/pows.json.
Optional: OCC_SUM=<dir of Wikipedia REST summaries named <Title>.json> marks records v:1 when a figure is confirmed."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import occupation_data as O, pows_data as P  # noqa
W = "https://en.wikipedia.org/wiki/"
SUM = os.environ.get("OCC_SUM", "/private/tmp/claude-501/s/970517614885/scratchpad/raw3/occupation/sum")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
errs, stats = [], {"v1": 0, "v0": 0, "coord": 0}


def summ(title):
    f = os.path.join(SUM, re.sub(r"[/()]", "_", title) + ".json")
    try:
        return json.load(open(f))
    except Exception:
        return None


def nums(v):
    return [] if v is None else [x for x in (v if isinstance(v, list) else [v]) if x is not None]


def verify(r, title, figs):
    s = summ(title); r["v"] = 0
    if s:
        txt = (s.get("extract") or "").replace("\u00a0", " ")
        if any(re.search(r"(?<![\d,])" + re.escape(f"{n:,}") + r"(?![\d])", txt) for n in figs):
            r["v"] = 1
        c = s.get("coordinates")
        if c and "la" in r and abs(c["lat"] - r["la"]) < 1 and abs(c["lon"] - r["lo"]) < 1:
            r["la"], r["lo"] = round(c["lat"], 4), round(c["lon"], 4); stats["coord"] += 1
        elif c and "la" in r:
            errs.append(f"{title}: coords differ from Wikipedia {c}")
    stats["v1" if r["v"] else "v0"] += 1
    return r


def chk(r, *dk):
    for k in dk:
        v = r.get(k)
        if v is not None and not (DATE.match(v) and "1932" <= v[:4] <= "1950"):
            errs.append(f"{r.get('n')}: bad date {k}={v}")
    if r.get("d0") and r.get("d1") and r["d1"] < r["d0"]:
        errs.append(f"{r.get('n')}: end before start")
    for k in ("c", "by", "captor", "captive"):
        v = r.get(k)
        if v is not None and not re.match(r"^[A-Z]{3}$", v):
            errs.append(f"{r.get('n')}: bad {k}")
    return {k: v for k, v in r.items() if v is not None}


CJ = json.load(open(os.path.join(HERE, "../data/camps.json")))
ALT = {"Majdanek": "Lublin-Majdanek", "Theresienstadt": "Theresienstadt Ghetto"}
camps = {n: next((c["q"] for c in CJ if c["n"].startswith(ALT.get(n, n) + " ")), None) for n, _, _ in O.LIBERATION}
occ = {
    "victims": [chk(dict(n=n, c=c, pre=p, dead=d, pct=round(100 * d / p, 1), v=0, src=O.DAW)) for n, c, p, d in O.VICTIMS],
    "massacres": [chk(verify(dict(n=n, d0=a, d1=b, place=pl, c=c, la=la, lo=lo, dead=dd, unit=by, txt=t, w=W + w, src="Wikipedia: " + w.replace("_", " ")), w, nums(dd)), "d0", "d1")
                  for n, a, b, pl, c, la, lo, dd, by, w, t in O.MASSACRES],
    "transports": [chk(verify(dict(n=n, frm=f, c=c, d0=a, d1=b, dep=dp, surv=s, trains=tr, to=to, w=W + w, src="Wikipedia: " + w.replace("_", " ") + "; Hilberg (2003)"), w, nums(dp)), "d0", "d1")
                   for n, f, c, a, b, dp, s, tr, to, w in O.TRANSPORTS],
    "reinhard": {"camps": [{"n": n, "v": v} for n, v in O.REINHARD], "total": sum(v for _, v in O.REINHARD), "d": "1942-12-31",
                 "src": "Höfle telegram, 11 January 1943 (Witte & Tyas 2001); Wikipedia 'Höfle Telegram'"},
    "liberation": [chk(dict(n=n, q=camps.get(n), d=d, by=by, src="USHMM Holocaust Encyclopedia"), "d") for n, d, by in O.LIBERATION],
    "regimes": [chk(dict(c=c, n=n, k=k, by=by, d0=a, d1=b, w=W + w, src="Wikipedia: " + w.replace("_", " ")), "d0", "d1") for c, n, k, by, a, b, w in O.REGIMES],
    "resistance": [chk(verify(dict(n=n, c=c, peak=pk, py=py, d0=a, d1=b, txt=t, w=W + w, src="Wikipedia: " + w.replace("_", " ")), w, nums(pk)), "d0")
                   for n, c, pk, py, a, b, w, t in O.RESISTANCE],
    "reprisals": [chk(verify(dict(n=n, d0=a, d1=b, place=pl, c=c, la=la, lo=lo, dead=dd, unit=by, why=why, w=W + w, src="Wikipedia: " + w.replace("_", " ")), w, nums(dd)), "d0", "d1")
                  for n, a, b, pl, c, la, lo, dd, by, why, w in O.REPRISALS],
}
for x in occ["liberation"]:
    if not x.get("q"):
        print("note: no camps.json match for", x["n"])
pows = {
    "totals": [chk(dict(captor=a, captive=b, taken=t, died=d, v=0, src=s)) for a, b, t, d, s in P.TOTALS],
    "camps": [chk(verify(dict(n=n, c=c, by=by, who=who, la=la, lo=lo, held=h, d0=a, d1=b, txt=t, w=W + w, src="Wikipedia: " + w.replace("_", " ")), w, nums(h)), "d0", "d1")
              for n, c, by, who, la, lo, h, a, b, w, t in P.CAMPS],
    "marches": [chk(verify(dict(n=n, d=a, e=b, frm=f, to=to, la0=la0, lo0=lo0, la1=la1, lo1=lo1, who=who, dead=dd, txt=t, w=W + w, src="Wikipedia: " + w.replace("_", " ")), w, nums(dd)), "d", "e")
                for n, a, b, f, to, la0, lo0, la1, lo1, who, dd, w, t in P.MARCHES],
}
for e in errs:
    print("WARN", e)
for name, obj in (("occupation", occ), ("pows", pows)):
    with open(os.path.join(HERE, f"../data/{name}.json"), "w") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in occ.items()}, {k: len(v) for k, v in pows.items()}, stats)
