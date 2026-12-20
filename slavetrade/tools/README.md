# Building the data files

## Voyages (`data/voyages.json`, `data/voyages_text.json`, `data/lookup.json`)

Owners and first-cited sources go in `voyages_text.json`, which the site loads after the first page has drawn.

```
python build.py /path/to/tastdb-exp-2020.sav    # needs pyreadstat and pandas
```

Source: the Trans-Atlantic Slave Trade Database, 2020 SPSS release, from [SlaveVoyages](https://www.slavevoyages.org/). Region positions for the map are set by hand in `REGION_AT` in `build.py`.

## Slavery in the United States (`data/us_states.json`, `data/us_counties.json`)

Inputs: Lincoln Mullen's [slavery-map](https://github.com/lmullen/slavery-map) repository (NHGIS census tables 1790–1860 and `us.json` county boundaries), placed at `DIR/raw/mullen/`. Cite NHGIS (Manson et al., IPUMS NHGIS, University of Minnesota) and Mullen, *The Spread of U.S. Slavery, 1790–1860* (doi:10.5281/zenodo.9825).

```
python us/build.py DIR     # county tables -> intermediate county records
python us/geo.py DIR       # un-projects Mullen's pre-projected us.json; writes DIR/counties_<year>.geojson
python us/states.py DIR    # state totals per census, checked against official national totals
```

Then merge the eight years into one TopoJSON (shared arcs keep it small) and shorten the property names to `n` (name), `s` (state), `t` (total), `e` (enslaved), `f` (free Black) and `h` (1860 slaveholders):

```
geo2topo -q 1e5 c1790=DIR/counties_1790.geojson … c1860=DIR/counties_1860.geojson | toposimplify -p 0.0004 -f > us_counties.json
```

Known gaps: the 1790–1810 NHGIS files repeat Massachusetts and Virginia as whole-state rows, which are left out of the sums. Small independent cities have no county outline. State sums are within 0.3% of the official national totals in every year; the page uses the official totals for the national figures.

## Voyages within the Americas (`data/intra.json`)

From the SlaveVoyages Intra-American Slave Trade Database, version 1.0: download `I-Am1.0.csv` and `I-Am1.0.sav` from https://www.slavevoyages.org/blog/downloads-intra-american, then

```
python3 tools/intra.py /path/to/I-Am1.0.csv /path/to/I-Am1.0.sav
```

The .sav is read only for place names (needs `pyreadstat`). Region coordinates come from `REGION_AT` in `build.py`, plus four inland regions set in `intra.py`.

## Named in the records (`data/names.json`)

From the SlaveVoyages African Names Database, downloaded as `AfricanNamesDatabase.csv` from the SlaveVoyages downloads page (legacy.slavevoyages.org/resources/downloads):

    python -I tools/names.py path/to/AfricanNamesDatabase.csv

It groups the 67,459 people by voyage id, which links them to the trans-Atlantic voyages where the id matches (283 of 299 ships).
