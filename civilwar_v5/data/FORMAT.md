# civilwar_v5 published data format

These files are the **build output** that the site loads. They're generated from the private data repo after each volume is read, reconciled and audited. Never edit them by hand.

## manifest.json
```json
{"schema": "v5.0", "built": "2027-01-15",
 "counts": {"volumes": 1, "pages": 652, "assertions": 0, "events": 0, "...": 0},
 "index": {"events": "index/events.json", "...": "..."},
 "detail": "detail/{kind}/{shard}.json"}
```

## index/{name}.json: list rows
```json
{"cols": ["id", "name", "..."], "rows": [["E-3f9a01c2be", "Battle of …", "..."]]}
```
- Rows are arrays in the order of `cols`. Columns may be added without breaking the site.
- Dates are ISO strings at their known precision (`1862`, `1862-09`, `1862-09-17`). A trailing `~` means approximate and `?` means inferred.
- `variants` holds every name variant, joined with `;`, so search finds them all.
- `side` / `sides`: `USA`, `CSA`, … joined with `;`.
- `events.cls`: `fighting` | `operation` | `movement` | `administrative` | `political`. `events.domain`: `land` | `naval` | `riverine` | `joint` | `administrative`.
- `formations.service = navy` marks squadrons and flotillas.
- `places.geo_precision` / `tracks.prec`: `exact` | `building` | `town` | `county` | `approximate` | `none`. The map hides `county`, `approximate` and `none` unless the user asks for them.
- `tracks.json` holds one row per station of a unit or vessel (where it was from `d0` to `d1`). It drives the day-by-day map.

| file | cols |
|---|---|
| volumes | id, title, short, year, pages, status, completed |
| events | id, name, variants, type, cls, domain, d0, d1, state, place, lat, lon, geo_precision, sides, units_n, usa_loss, csa_loss, campaigns |
| campaigns | id, name, variants, kind, side, theater, d0, d1, events_n |
| movements | id, mover, mover_name, side, kind, from, from_name, to, to_name, d0, d1 |
| units | id, name, variants, side, state, arm, echelon, d0, d1, events_n |
| formations | id, name, variants, echelon, side, service, parent, parent_name, d0, d1, commanders_n |
| areas | id, name, variants, kind, side, d0, d1 |
| orgs | id, name, variants, kind, side, state |
| persons | id, name, variants, side, branch, rank, fate, commands_n |
| vessels | id, name, variants, side, service, vessel_type, fate, events_n |
| places | id, name, variants, kind, state, county, lat, lon, geo_precision, osm, events_n |
| tracks | unit, unit_name, side, d0, d1, place, lat, lon, prec |

## detail/{kind}/{shard}.json: full records
- `kind` is one of `events`, `campaigns`, `movements`, `units` (vessels too), `formations` (squadrons too), `areas`, `orgs`, `persons`, `places` or `volumes`.
- `shard` is the first two hex characters after the ID prefix (`E-3f9a01c2be` → `events/3f.json`).
- Each file is an object keyed by ID:

```json
{"E-3f9a01c2be": {
  "id": "E-3f9a01c2be", "name": "Battle of …", "kind": "Battle",
  "summary": [
    ["Date",   {"v": "1862-09-17", "c": [["VOL-001", "245"]]}],
    ["Place",  {"v": {"ref": "L-0a1b2c3d4e", "t": "Sharpsburg, Md."}, "c": [["VOL-001", "245"]]}],
    ["Result", {"v": "…", "c": [["VOL-001", "246"]], "flag": "sources disagree, see Conflicts"}]
  ],
  "sections": [
    {"title": "Union forces", "cols": ["Unit", "Role", "Killed", "Wounded", "Missing"],
     "rows": [[{"ref": "U-…", "t": "24th Massachusetts Infantry"}, "engaged", 7, 31, 0, [["VOL-001", "245"]]]]}
  ],
  "cites": [["VOL-001", "245"], ["VOL-001", "246"]],
  "merged_into": null
}}
```
- **Citations** are always `[volume id, book page]`. The page is a string (`"245"`, `"xii"`, `"facing 245"`, `"II:45"`). The site shows the volume's short title and the page, with the full title on hover.
- A cell is a plain value, `{"ref", "t"}` (a link to an entity), or `{"v", "c", "flag"?}` (a value with citations).
- A section row may carry one extra trailing element: its citations.
- A record with `merged_into` redirects to the surviving record.
