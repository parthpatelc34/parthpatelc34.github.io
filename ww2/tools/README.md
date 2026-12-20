# How the WW2 explorer is built

`index.html` is generated: edit `src/` and run `python3 tools/build.py`, which inlines `src/style.css` and the JS modules into `src/index.tpl.html` (one self-contained page, like the Civil War explorer).

## Data (`data/`)

| File | Made by | From |
|---|---|---|
| events.json, ships.json, camps.json, chron.json, wpeople.json, sites.json | `build_wiki.py RAW` | Wikidata + Wikipedia downloads in RAW (below) |
| battles.json | `build_battles.py` (data in `bdata*.py`) | compiled from the standard histories; each record cites sources |
| countries.json, series.json | `build_countries.py`, `build_series.py` | Wikipedia "World War II casualties", Harrison, Ellis, Roskill, USSBS, Krivosheev, Hilberg |
| control.json | `build_control.py` | hand-digitised fronts and occupation timelines |
| stories.json, people.json | `build_stories.py`, `build_people.py` | written for the site |

## Refreshing the Wikidata / Wikipedia inputs

```sh
RAW=/some/scratch/dir; mkdir -p $RAW/wk
for q in ev ev2 camps people; do tools/sparql.sh tools/queries/$q.rq $RAW/$q.json; done
# group ev.json into items.json (see build history), then:
(cd $RAW && python3 /path/to/ww2/tools/fetch_details.py)   # per-item properties -> evx.json
(cd $RAW/.. && python3 /path/to/ww2/tools/fetch_wiki.py)    # shipwreck lists + timelines -> wk/*.txt (slow; Wikipedia rate-limits)
python3 tools/fetch_extracts.py $RAW                        # lead paragraphs -> extracts.json
python3 tools/build_wiki.py $RAW
python3 tools/build.py
```
