# Civil War site — handoff notes

This file is for the next agent (or person) picking up this project. Update it after every round.

Last updated: 2026-12-23, after round 28 (undated service rows) and the v4design launch.

## What exists

| Path (repo) | What it is |
|---|---|
| `civilwar_v3/` | Live site, classic design. **Data changes go here first.** |
| `civilwar_v4design/` | Same site and data, restyled with a system-font, neutral palette, frosted-nav design. The data is copied from v3. |
| `civilwar_data/dyer_compendium/csv/` | Master dataset (units, unit_service, events, event_participants, unit_attachments, unit_companies, locations, commands, …). `dyer.sqlite.gz` holds the same data. |
| `civilwar_data/curation/` | All hand and agent curation CSVs. The pipeline applies them on every rebuild, so this folder is the source of truth for fixes. |
| `civilwar_data/pipeline/` | Python pipeline, prep scripts for the site, and workflow scripts. See `PIPELINE.md`, `SPEC.md`, `STRUCTURE_DESIGN.md`, `DETAIL_DATA.md`, `data_dictionary.md`. |
| `civilwar_data/site_src/v3/`, `site_src/v4design/` | Front-end **source** for the two sites (head.html, body.html, app.js, modules/). `make.sh` assembles index.html. |
| `civilwar_data/official_records_s1v1/` | Separate extraction of Official Records Series I Vol 1 (older work). |

### Not in the repo, on purpose

- **Raw Dyer page text (`text/`, `chunks/`).** It is not published; only structured data with citations is. Verification steps need it, so rebuild it from the Dyer PDFs (`pipeline/chunk.py`).
- **Large extraction intermediates (`extract/` 575 MB, `merged/` 338 MB, `clean/round2` 90 MB).** They are too big for a Pages repo, and every fix they produced is already folded into `curation/`.
- **`geocache.json`.** Nominatim cache. A copy sits in `pipeline/geocache.json`.

## Working layout and rebuild

Outside the repo, the pipeline expects a work directory (`<WORK>`) containing `pipeline/`, `curation/`, `text/`, `resolved/` and `clean/`. Copy `civilwar_data/pipeline` and `civilwar_data/curation` into it.

```sh
cd <WORK>
python3 -I pipeline/resolve.py . && python3 -I pipeline/classify.py . curation && \
python3 -I pipeline/clean.py . curation && python3 -I pipeline/structure.py && \
python3 -I pipeline/build_master.py . <MASTER> pipeline/sources.json
bash pipeline/publish.sh <WORK> <REPO>      # writes civilwar_v3 data + civilwar_data/
cd <REPO>/civilwar_data/site_src/v3 && bash make.sh --site   # see note below on paths
bash ../v4design/sync_data.sh                # copy v3 data -> civilwar_v4design
```

- **make.sh paths.** `make.sh` copies to `../site/civilwar_v3` (v4: `../site/civilwar_v4design`), measured from the build folder's parent. Change `SP` in make.sh if your layout differs.
- **Rounds.** Fixes go in `clean/roundN/<kind>_*.csv`. The file name **must start with the curation kind**, or the file is skipped. Then run `pipeline/verify_sample.py`, then the `verify_round_workflow.js` workflow, then `pipeline/apply_round.py . clean/roundN <verify.json>`.
- **Structure overrides.** These go in `curation/structure/org_edge_override.csv`. The file has CRLF line endings. Rows apply in order, so append at the end and remove older rows with the same key. `valid_to` is exclusive. Every structure proposal gets an independent per-row verification before it is applied.
- **Spot check.** `SPOT_SEED=n python3 -I pipeline/spot_sample.py <MASTER>/csv . DYER`, then run `spot_workflow.js`.
- **Geocoding.** Nominatim with User-Agent `historical-geocoder/1.0`, place names only, at most 1 request per second.

## Done (recent rounds, newest first)

- **Round 28: undated service rows.** 4,109 → 1,160 undated.
  - 708 now have a real date, 950 were merged or dropped, and 1,291 have an estimated date (`date_precision='inferred'`).
  - This is step "U" in clean.py, plus `curation/service_fixes.csv`.
  - Verification against the source: 58 of 60 correct.
- **Scroll flicker.** html now has a background, `content-visibility` is gone from table rows, and the blur is gone from sticky layers in v4.
- **"Undated" label CSS.** The year column label no longer runs into the timeline dot.
- **Round 27: locations.** 60 misgeocoded places fixed, including Seven Pines (it was in WV), Oak Grove, Rich Mountain and Brice's Cross Roads. They are in `curation/location_fixes.csv`, method `curated`.
- **Map.**
  - The theater views are Whole war, Eastern, Western, Trans-Mississippi, Lower Seaboard & Gulf, and Pacific & Far West.
  - Choosing a view always reframes the map. The map fills the window. The theater dropdown shows the current theater.
  - Bare URL → `#home`.
- **Companies.** `pipeline/companies.py` writes `unit_companies.csv`, with 17,567 entries across 1,362 units.
  - It handles quoted lists (`"A," "F"`), ranges, ordinals, wings and recruits, and excludes companies that belong to other units.
  - Hand audit: 93% correct.
- **Attachments as printed.** Condensed by `pipeline/attach_condense.py`, from 40,138 raw rows to 20,073 entries.
  - Verified against the source: about 1% lost, about 6% wrong merges, about 13% duplicates remaining.
- **A–Z bars** filter rather than jump. For units, the letter filters by state.
- **Service splitting (step S).** Multi-event rows are split, for example "Moved to Savannah, June 1, thence to Georgetown, June 15".
- **Round 26.** Spot check seed 3141 found 218/240 correct; 17 of the errors fixed. Cavalry Division, Gulf commanders re-pointed.
- **v4design** created (design spec: `site_src/v4design/DESIGN_V4.md`).

## Open / known issues

1. **Attachments condensation.**
   - About 13% of entries are still duplicates: named versus numbered brigades ("Martindale's Brigade" vs "2nd Brigade, Porter's Division"), and commander spellings (Pleasanton/Pleasonton).
   - About 6% are wrong merges, mostly dates widened by one long or misprinted row.
   - Example: 47th USCT, two District of Vicksburg periods merged across a XVI Corps stint.
   - The 83rd and 88th USCT (Old) carry 1865 rows that probably belong to the "New" regiments.
2. **Companies parsing, still missed:**
   - lists that run across sentences;
   - spelled-out ordinals ("Seventeenth Company");
   - "4 Companies ordered to…" with no letters;
   - "transferred to Ship 'Monticello'", which is treated as another unit.
3. **Event IDs are not fully deterministic.** About 50 event IDs change between builds (`id_changes.csv`), and links to them can break. The cause is ordering in resolve/clean.
4. **Locations not fixed (uncertain):** Chimneys, Va.; Webster, Mo.; Clover Hill, Va. Some curated coordinates are approximate: Mallory's Cross Roads, Sterling's, Porter's and David's Ferry plantations, Dog Walk, Hillsborough Ga., Sevier's Ford.
5. **Structure.** 1,352 child-months still have more than one parent (V4 check).
6. **service_fixes cannot change service_type.** Example: Elizabethtown, Ky. capture is still typed skirmish.
7. **v4 at 1280px.** The map control selects show truncated labels.
8. **Flicker** could not be reproduced headless. If it persists, get the user's browser and device.

## In progress at time of writing

- Two rounds of UI polish and data cleanup. Each round appends to the log below.

## Round log

<!-- Append one entry per round: date, what was done, counts, verification, what is left. -->

### 2026-12-23: estimated dates and post-muster-out rows
- **Estimated dates.** Inferred dates now show as "c. Mon YYYY", with the tooltip "Estimated from neighbouring entries". The flag is element [8] of the service row (prep_detail.py) and is rendered by detail.js. 1,371 entries across 960 units carry it. Map tracks already treat inferred points as guessed (the tracks.json flag).
- **Post-muster-out rows.** Step U gives "transferred to / consolidated with / Recruits transferred" rows the unit's muster-out date, marked inferred. 87 rows. Verification: 14 of 15 correct.
- **Undated rows** now total 1,068.
- **Left:**
  - Row 4af4419de39e (U90313677e0): its muster-out row took the July 10, 1865 discharge date, but the regiment was mustered out June 26, 1863. Needs a curation fix.
  - The unit mini-map track (`trk`) has no guessed flag.

### 2026-12-23: round 29 (spot check seed 777 + open items)
- **Spot check seed 777.** 222/240 correct, 16 minor, 2 wrong (results: `work/clean/round29/spot777_results.json`). Fixed 16 of 18 against the page text (`work/clean/round29/*_spot777.csv`):
  - Event names and types corrected to the Part II wording: Action at McMinnville, Actions at Murfreesboro, Action at Alexander's Bridge, Action at Lee's Mills, Affair at Rappahannock Station, Scout to Pickens County, Scout from Memphis / Cape Girardeau, Skirmish near Corinth, and the Vicksburg to Gaines' Landing and Bayou Macon expedition.
  - Lee's Mills losses: 13 was the total, not captured.
  - Four wrong unit links dropped and their service rows unlinked: 5th Maine Battery at Franklin's Crossing, 11th Illinois at Bayou Macon, 4th Tennessee at McMinnville, 2nd New Jersey Cavalry at Waterford.
  - Stock Creek row moved to the 2nd Tennessee Mounted Infantry. 1st Battalion Nebraska Cavalry row redated to 1864.
  - Places: Hatcher's Run row; "Assaults on Port Hudson" merged into Port Hudson; Daley's Ferry moved AZ to CA.
  - **Same pattern, systematic:** 88 generated "Scout/Raid/Reconnaissance at|of X" names whose source title is "... from X" renamed (`event_fixes_r29_from_names.csv`).
  - Not changed: #77 (70th Ohio at Vicksburg "from June 12" is a real partial participation) and #43 (the June 14 / May 27 split already exists).
- **Muster-out vs discharge.** Row 07ed101038b1 dropped. Step U now dates 4af4419de39e from the June 26, 1863 muster-out. The same pattern was fixed in 4 more units: 189f7d3ee3de-2, dcc7430a2fab-2 and 0f39ea17c6cc dropped; 75fbe6eeff65 redated to 1865-09-30.
- **83rd/88th USCT (Old).** Three 1865 attachment rows from the DYER1 Part I tables (p1484, p1672, p1685) belong to the New regiments, which already carry them. They were dropped from the Old units.
- **attach_condense.py** (prep_detail.py now calls `load_commanders(M)`):
  - Unassigned is treated the same as Unattached.
  - Commander spellings are unified: Pleasanton/Pleasonton, Stephenson/Stevenson, Averill/Averell.
  - A named group and a numbered group are joined only when all of these hold: they share the same dates (within a month); a dated command_commanders record shows the commander led that numbered brigade or division in that period; and no other level conflicts. About 143 joins, all spot-checked as correct.
  - Consecutive printings never join across a different command between them (fixes the 47th USCT Vicksburg / XVI Corps / Vicksburg case). A row that spans another group's period is marked `_wide` and does not widen the dates shown. This produced about 95 splits, mostly VI Corps periods before and after the Shenandoah stint.
  - Result: 40,137 rows condense to 20,023 entries (was 20,073).
- **Locations:**
  - Chimneys: coordinates moved to Fort Sedgwick, Petersburg ("before Fort Hell", approximate).
  - Clover Hill, Va.: merged into Clover Hill (Appomattox C.H.).
  - Webster, Mo.: coordinates moved to Washington Co. (approximate).
- **Still open:**
  - The 83rd/88th USCT (Old) still have the same three 1865 rows in `command_troops`. There is no troop-fix curation kind.
  - Gaps left by the spot fixes: no event exists for the separate Dec. 13 skirmish near Murfreesboro, the Oct. 3-4 McMinnville skirmishes, or Fitzhugh's Crossing.
  - Row 75fbe6eeff65 keeps date_end 1865-10-23 (the discharge date).
  - Commander spelling variants beyond the three listed (e.g. Guppey/Guppy) are not handled.
  - Named-vs-numbered duplicates that the commander tables don't cover remain.

### 2026-12-23 — UI polish round 1 (both sites)
Fixed (15):
- **v4 map controls.** One row from 1024 up; the selects size to their value with `field-sizing`, which Safari ignores.
- **Map wording.** "All campaigns" label. The note now reads "N engagements in the last 7 days".
- **Battle card.** Opens at the top of the side panel.
- **Mobile.**
  - The menu closes on navigation.
  - Search results span the full width.
  - v4 header search is an icon that expands.
  - Detail stat tiles wrap.
- **Table headers.** No longer truncated.
- **Text cleanup.**
  - Raw IDs on missing formations now show "Formation not found".
  - Person rank and branch separators fixed.
  - Battle card "Part II, Part III".
  - Vessel service labels.
- **Navy A–Z strip.** Wrapping fixed.
- **OOB tree.** Bigger touch targets.

Open UI:
- The followed-regiment map label overlaps battle labels, and long labels are clipped at the start.
- v3 map controls wrap to two rows at 1280.
- v3 table cells are truncated: "Lower Seaboard & Gulf", "Military Division of the West Mississippi".
- The Statistics page is left-heavy at 1440.
- Odd gap on the Data page after the Official Records link.
- Search throws an error (`D.camps` undefined) if the data fails to load; needs a guard.

Open data, found by UI:
- The battle card Union box shows raw loss text, e.g. "July 1-3 -- Gettysburg 3070 14497 5434 23001".
- The Browse → Units Deaths column is mostly empty.
- Vessel types are lowercase.

Source for both sites: `civilwar_data/site_src/`. The audit harness was pol3/audit.mjs (in scratchpad, not in the repo).

## UI polish round 2 (v4design only): HIG-style restyle, 2026-12-24
- Tokens and type scale, segmented controls, switches, frosted top bar, labels outside selects, `appearance: base-select` menus (Chrome; others keep native). Per-area overrides in modules/apple.css, apple-map.css, apple-tables.css, apple-detail.css (loaded last per manifest v4-6). Rules in DESIGN_V4.md (tabular figures, no layout shift).
- Footer removed; credit and v2/v1 links moved to the Data page note.
- Map fits the window at >=1280x800; toolbar slots fixed width (no jitter); 3-month speed; legend switches; troop movements get their own grey (--inc).
- Order of battle is a top-level tab; default root "All Union forces". Owner rule: only Dyer data in the site, so the OOB tab no longer offers the csa shard (Official Records-derived) as a root, and orgShard refuses it.
- Still from the Official Records and NOT yet removed (pre-existing, owner to decide): x/csa detail pages (#csa/<id>), OR-cited persons in Browse, OR chips in fleet.js, the csa org shard file itself.

## Data round 30: naval events dated from Dyer (v3 + v4design), 2026-12-24
- Owner rule: only Dyer events on the site. The 39 undated naval events were all Official Records (OR S1V1) events, never in Dyer's event list.
- 12 are incidents Dyer also records: curation/or_naval_event_map.csv maps each OR event to its Dyer event. The ship names, roles and OR citations are kept; name and date are Dyer's. The other 27 are dropped (59 ship entries).
- Applied by pipeline/or_naval_dyer.py (idempotent) to structure/naval_participation.csv and both sites' x/s/navy.json; structure_navy.py applies the same map on a re-run (conflict 'or_naval_event_not_in_dyer' for dropped ones).
- Result: 146 naval events, 0 undated. Left for the owner: 22 OR-only ships now have no events but are still in the Ships list (e.g. USS Mohawk, Alvarado, Sky Lark; some have OR fate dates).

## Data round 31: OR-only ships without events removed (v3 + v4design), 2026-12-25
- Owner approved dropping the 22 Official Records-only ships whose only events were the OR naval events removed in round 30 (curation/or_vessel_drop.csv).
- or_naval_dyer.py now also strips them from structure vessel, vessel_name, vessel_assignment (1), vessel_command (7) and both sites' x/s/navy.json (ve, as); structure_navy.py drops them on a re-run.
- New pipeline/browse_vessels.py rebuilds only x/b/vessels with prep_browse.py's own helpers (verified byte-identical to the old output on the old input). Vessels 402 -> 380; event counts in Browse now reflect round 30.
- Still open: 45 more OR-only ships that never had any event (basis OR in vessel.csv, no naval_participation row). Not removed; owner to decide.

## Data round 32: remaining OR-only ships removed (v3 + v4design), 2026-12-25
- Owner approved dropping the other 45 Official Records-only ships (basis OR, never in any naval participation); appended to curation/or_vessel_drop.csv and applied with or_naval_dyer.py + browse_vessels.py.
- Vessels 380 -> 335. Every ship left is from Dyer (basis dyer or dyer+OR).

## UI polish round 3 (v4design): one size system
- Type scale collapsed to five steps in head.html (--t-cap 12, --t-foot 13, --t-body 15, --t-t3 20, --t-t1 28); old --fs-* names are aliases. Only --fs-hero (home headline) sits outside.
- Controls: small 28, regular 32, large 44 (--ctl-h-l, home hero only); all control text 13. Segmented controls are round like every other control.
- Levels: page title 28/700 on every view and detail sheet, same offset below the nav and 16px to the next element; section titles 20/600; group headings 13/600; table cells (dates included) 15.
- Overrides live at the end of modules/apple-detail.css ("One size system"). Audit script: tools/audit.js.
- Map page no longer widens the top bar/sub-tabs (removed the 1800px on-map overrides in head.html and nav.css); top bar, sub-tabs and content share one 1500px container with a 20px inset (12px on phones, where the map is now inset like other content). Map date uses the page-title size at all widths; tablet (761–1100px) map pop-ups drop to a second row.
