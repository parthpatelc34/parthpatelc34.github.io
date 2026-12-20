"""Shared helper for raids_*.py data files."""
W = "https://en.wikipedia.org/wiki/"


def r(id, n, d, city, c, la, lo, by, force, txt, wiki, **kw):
    """Build one raid record. wiki may be a bare article title."""
    if not wiki.startswith("http"):
        wiki = W + wiki.replace(" ", "_")
    o = dict(id=id, n=n, d=d, city=city, c=c, la=la, lo=lo, by=by,
             force=force, txt=txt, wiki=wiki)
    o.update(kw)
    return o
