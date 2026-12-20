"""Build and validate data/people.json."""
import sys, os, re, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from ww2lib import check_date, check_slug, write
from people_data import PEOPLE
from people_extra import EXTRA

def slug(title):
    a = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", a).strip("-")

def main():
    out, seen = [], set()
    for x in PEOPLE:
        t = x["t"]
        bio = x["bio"] + (" " + EXTRA.pop(t) if t in EXTRA else "")
        nsent = len(re.findall(r"[.!?](?:\s|$)", bio))
        assert 2 <= nsent <= 4, (t, nsent)
        pid = slug(t); check_slug(pid, t)
        assert pid not in seen, pid; seen.add(pid)
        check_date(x["born"], t); check_date(x["died"], t)
        assert x["born"] < x["died"], t
        assert x["side"] in "AXN" and len(x["c"]) == 3, t
        for b in x["battles"]:
            check_slug(b, t)
        rec = dict(id=pid, n=re.sub(r"\s*\(.*\)$", "", t), wiki="https://en.wikipedia.org/wiki/" + t.replace(" ", "_"),
                   c=x["c"], side=x["side"], role=x["role"], born=x["born"], died=x["died"],
                   battles=x["battles"], bio=bio)
        if x["fate"]:
            rec["fate"] = x["fate"]
        rec["src"] = ["English Wikipedia biography", "Dear & Foot, The Oxford Companion to World War II, 1995"]
        out.append(rec)
    assert not EXTRA, f"unused extras: {list(EXTRA)}"
    write("people.json", out)
    by = {}
    for r in out: by[r["c"]] = by.get(r["c"], 0) + 1
    print(len(out), "people", by)

if __name__ == "__main__":
    main()
