# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 4,458 |
| campaign_units | 13,607 |
| campaigns | 117 |
| citations | 255,629 |
| command_commanders | 10,084 |
| command_troops | 14,825 |
| commands | 4,269 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 304 |
| event_participants | 71,830 |
| events | 14,023 |
| issues | 4,269 |
| locations | 11,714 |
| loss_records | 4,860 |
| movements | 17,400 |
| naval_events | 219 |
| opposing_forces | 389 |
| persons | 2,236 |
| sources | 3 |
| statistics | 10,428 |
| unit_attachments | 40,208 |
| unit_service | 111,035 |
| units | 3,967 |
| vessels | 306 |

## Double-extraction agreement (chunks reporting agreement_stats)

| table | both | only A | only B | dropped by reconciler | agreement |
|---|---|---|---|---|---|
| command_commanders | 12,593 | 592 | 819 | 16 | 89.9% |
| command_troops | 14,808 | 5 | 18 | 1 | 99.8% |
| commands | 5,564 | 47 | 59 | 10 | 98.1% |
| documents | 2 | 0 | 3 | 0 | 40.0% |
| events | 65,456 | 1,867 | 1,759 | 1,412 | 94.8% |
| issues | 1,094 | 1,459 | 1,348 | 47 | 28.0% |
| locations | 40,066 | 9,837 | 9,675 | 3,239 | 67.2% |
| loss_records | 6,636 | 21 | 111 | 2 | 98.0% |
| movements | 11,182 | 3,202 | 3,499 | 161 | 62.5% |
| naval_events | 186 | 31 | 53 | 1 | 68.9% |
| opposing_forces | 831 | 206 | 198 | 46 | 67.3% |
| persons | 8,214 | 373 | 431 | 17 | 91.1% |
| sections | 1,002 | 589 | 901 | 109 | 40.2% |
| statistics | 8,991 | 135 | 1,709 | 1 | 83.0% |
| unit_attachments | 44,401 | 460 | 530 | 158 | 97.8% |
| unit_service | 116,736 | 17,438 | 22,279 | 800 | 74.6% |
| units | 28,128 | 356 | 352 | 150 | 97.5% |
| vessels | 445 | 26 | 15 | 5 | 91.6% |

## Foreign keys

| child.column | parent | non-empty | missing | unlinked (empty) |
|---|---|---|---|---|
| event_participants.event_id | events | 71,830 | 0 | 0 |
| event_participants.unit_id | units | 71,830 | 0 | 0 |
| unit_service.unit_id | units | 111,035 | 0 | 0 |
| unit_service.event_id | events | 73,378 | 0 | 37,657 |
| unit_attachments.unit_id | units | 40,208 | 0 | 0 |
| command_commanders.command_id | commands | 9,239 | 0 | 845 |
| command_commanders.person_id | persons | 10,033 | 0 | 51 |
| command_troops.command_id | commands | 14,825 | 0 | 0 |
| command_troops.unit_id | units | 14,820 | 0 | 5 |
| loss_records.event_id | events | 2,006 | 0 | 2,854 |
| loss_records.unit_id | units | 2,739 | 0 | 2,121 |
| events.locations | locations | 22,034 | 0 | |
| unit_service.location_ids | locations | 122,036 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 23,264
- agreeing: 22,933 (98.6%)  ·  disagreeing: 331

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 71,830; supported by Part II: 52,328; by Part III: 61,055; by both: 41,604
- events found in both Part II and Part III: 7,618 of 14,023

## Geocoding

- nominatim: 4,985
- not_found: 3,457
- no_state: 2,939
- pending: 215
- curated: 92
- curated_none: 26
- events with ≥1 geocoded location: 10,529 of 14,023

## Event classes and campaigns

- combat: 10,325 · operation: 3,049 · movement: 485 · administrative: 85 · campaign: 79
- dropped as not events (fragments, unit names, OCR junk): 304 (dropped_events.csv)
- campaigns: 117; combat events assigned to a campaign: 3,705 of 10,325
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 33

## Independent spot check against the page text

- 240 random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them
- correct 219 (91.2%) · minor error 19 (7.9%) · wrong 2 (0.8%) · not found 0
  - wrong: attachment — Cited page gives 1 Brig., 3 Div., 21 Corps, not the Left Wing of the 14th Corps. The page records a transfer (Nov 1862 from 11 Brig. 5 Div. 2 Corps Ohio, to Jan 1863), not an attachment over that span
  - wrong: event — The 5/36/60/101 losses belong to the Buzzard's Roost Gap combat of Oct. 13-14. The Block House skirmish lists no losses. The claim also merges in the Gap's unit entry.
- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.

## Known limitations

- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.
- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.
- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit's service record; remaining ones are left ungeocoded (geocode_method=no_state).
- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.

## ID stability vs previous build

- canonical ids that changed (merged into or split from another record): 357 — see id_changes.csv
