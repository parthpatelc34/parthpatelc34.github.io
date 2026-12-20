"""Shared validation helpers for curated WW2 data."""
import json, re, os
SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
DATA = os.path.join(os.path.dirname(__file__), '..', 'data')

def check_box(b, where):
    assert len(b) == 4, where
    w, s, e, n = b
    assert -180 <= w < e <= 180 and -90 <= s < n <= 90, f"bad box {b} at {where}"

def check_date(d, where):
    assert DATE.match(d), f"bad date {d} at {where}"

def check_slug(x, where):
    assert SLUG.match(x), f"bad slug {x!r} at {where}"

def words(t):
    return len(t.split())

def write(name, obj):
    p = os.path.join(DATA, name)
    with open(p, 'w') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    print('wrote', os.path.abspath(p))
