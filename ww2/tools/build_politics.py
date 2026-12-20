"""Build and validate data/politics.json from tools/politics_*.py.
Record tuples: (date or "start/end", kind, "C1 C2", lat, lon, title, txt, wiki)
wiki: "=" -> same as title, None -> omitted, else Wikipedia article title."""
import sys, os, re, json, glob, importlib, unicodedata, datetime
sys.path.insert(0, os.path.dirname(__file__))
KINDS = set("DPHRGSC")
def slug(t):
    a = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", a).strip("-")
def chk(d, n):
    datetime.date.fromisoformat(d)
    assert "1933-01-01" <= d <= "1946-12-31", (n, d)
def main():
    out, seen = [], set()
    files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "politics_*.py")))
    for f in files:
        mod = importlib.import_module(os.path.basename(f)[:-3])
        for r in mod.RECS:
            assert len(r) == 8, r
            d, k, c, la, lo, n, txt, w = r
            ds = d.split("/"); [chk(x, n) for x in ds]
            assert k in KINDS, (n, k)
            assert -90 <= la <= 90 and -180 <= lo <= 180, n
            cs = c.split(); assert cs and all(re.fullmatch(r"[A-Z]{3}", x) for x in cs), n
            assert txt.strip().endswith((".", "!", "?", ")", '"')), n
            pid = slug(n)
            if pid in seen: pid = slug(n + " " + ds[0][:4])
            assert pid not in seen, pid; seen.add(pid)
            rec = dict(id=pid, n=n, d=ds[0])
            if len(ds) > 1:
                assert ds[1] >= ds[0], n; rec["e"] = ds[1]
            rec.update(la=round(la, 2), lo=round(lo, 2), k=k, c=cs, txt=txt)
            src = ["Dear & Foot, The Oxford Companion to World War II, 1995"]
            if w:
                wt = n if w == "=" else w
                rec["wiki"] = "https://en.wikipedia.org/wiki/" + wt.replace(" ", "_")
                src.insert(0, "English Wikipedia: " + wt)
            if k == "G": src.append("USHMM Holocaust Encyclopedia")
            rec["src"] = src
            out.append(rec)
    out.sort(key=lambda r: r["d"])
    p = os.path.join(os.path.dirname(__file__), "..", "data", "politics.json")
    with open(p, "w") as fh: json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    by = {}; cc = set()
    for r in out:
        by[r["k"]] = by.get(r["k"], 0) + 1; cc.update(r["c"])
    print(len(out), "records", by, len(cc), "countries")
if __name__ == "__main__":
    main()
