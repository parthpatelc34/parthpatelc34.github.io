# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 4,534 |
| campaign_units | 13,608 |
| campaigns | 117 |
| citations | 255,772 |
| command_commanders | 10,475 |
| command_troops | 14,825 |
| commands | 4,565 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 301 |
| event_participants | 72,032 |
| events | 14,327 |
| issues | 4,269 |
| locations | 12,051 |
| loss_records | 4,904 |
| movements | 17,400 |
| naval_events | 222 |
| opposing_forces | 390 |
| persons | 2,262 |
| sources | 3 |
| statistics | 10,428 |
| unit_attachments | 40,208 |
| unit_service | 111,222 |
| units | 3,967 |
| vessels | 308 |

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
| event_participants.event_id | events | 72,032 | 0 | 0 |
| event_participants.unit_id | units | 72,032 | 0 | 0 |
| unit_service.unit_id | units | 111,222 | 0 | 0 |
| unit_service.event_id | events | 73,568 | 0 | 37,654 |
| unit_attachments.unit_id | units | 40,208 | 0 | 0 |
| command_commanders.command_id | commands | 9,616 | 0 | 859 |
| command_commanders.person_id | persons | 10,424 | 0 | 51 |
| command_troops.command_id | commands | 14,825 | 0 | 0 |
| command_troops.unit_id | units | 14,820 | 0 | 5 |
| loss_records.event_id | events | 2,048 | 0 | 2,856 |
| loss_records.unit_id | units | 2,746 | 0 | 2,158 |
| events.locations | locations | 22,419 | 0 | |
| unit_service.location_ids | locations | 122,435 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 23,264
- agreeing: 22,933 (98.6%)  ·  disagreeing: 331

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 72,032; supported by Part II: 52,340; by Part III: 61,049; by both: 41,415
- events found in both Part II and Part III: 7,593 of 14,327

## Geocoding

- nominatim: 5,186
- not_found: 3,724
- no_state: 2,941
- pending: 200
- events with ≥1 geocoded location: 10,658 of 14,327

## Event classes and campaigns

- combat: 10,526 · operation: 3,131 · movement: 501 · administrative: 89 · campaign: 80
- dropped as not events (fragments, unit names, OCR junk): 301 (dropped_events.csv)
- campaigns: 117; combat events assigned to a campaign: 3,751 of 10,526
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 39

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

- canonical ids that changed (merged into or split from another record): 933 — see id_changes.csv
