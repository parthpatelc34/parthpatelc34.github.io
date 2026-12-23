# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 4,512 |
| campaign_units | 13,799 |
| campaigns | 117 |
| citations | 255,383 |
| command_commanders | 9,582 |
| command_troops | 14,825 |
| commands | 4,065 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 304 |
| event_participants | 71,584 |
| events | 13,698 |
| issues | 4,269 |
| locations | 11,688 |
| loss_records | 4,856 |
| movements | 17,400 |
| naval_events | 219 |
| opposing_forces | 389 |
| persons | 2,223 |
| sources | 3 |
| statistics | 10,428 |
| unit_attachments | 40,169 |
| unit_service | 110,857 |
| units | 3,966 |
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
| event_participants.event_id | events | 71,584 | 0 | 0 |
| event_participants.unit_id | units | 71,584 | 0 | 0 |
| unit_service.unit_id | units | 110,857 | 0 | 0 |
| unit_service.event_id | events | 73,207 | 0 | 37,650 |
| unit_attachments.unit_id | units | 40,169 | 0 | 0 |
| command_commanders.command_id | commands | 8,766 | 0 | 816 |
| command_commanders.person_id | persons | 9,580 | 0 | 2 |
| command_troops.command_id | commands | 14,825 | 0 | 0 |
| command_troops.unit_id | units | 14,820 | 0 | 5 |
| loss_records.event_id | events | 2,002 | 0 | 2,854 |
| loss_records.unit_id | units | 2,739 | 0 | 2,117 |
| events.locations | locations | 21,060 | 0 | |
| unit_service.location_ids | locations | 121,593 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 23,264
- agreeing: 22,933 (98.6%)  ·  disagreeing: 331

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 71,584; supported by Part II: 52,343; by Part III: 60,838; by both: 41,648
- events found in both Part II and Part III: 7,606 of 13,698

## Geocoding

- nominatim: 4,974
- curated: 3,911
- not_found: 1,143
- no_state: 757
- pending: 666
- curated_none: 237
- events with ≥1 geocoded location: 12,467 of 13,698

## Event classes and campaigns

- combat: 9,997 · operation: 3,049 · movement: 488 · administrative: 85 · campaign: 79
- dropped as not events (fragments, unit names, OCR junk): 304 (dropped_events.csv)
- campaigns: 117; combat events assigned to a campaign: 3,738 of 9,997
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 33

## Independent spot check against the page text

- 240 random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them
- correct 214 (89.2%) · minor error 24 (10.0%) · wrong 2 (0.8%) · not found 0
  - wrong: participation — 3rd Wisconsin is not in the Vining's Station troops list, and its service record has Ruff's Station on July 4, not Vining Station
  - wrong: commander — N.M. Curtis's entries are brigade/division commands in Va. and N.C.; the Missouri line goes with S.R. Curtis
- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.

## Known limitations

- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.
- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.
- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit's service record; remaining ones are left ungeocoded (geocode_method=no_state).
- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.

## ID stability vs previous build

- canonical ids that changed (merged into or split from another record): 52 — see id_changes.csv
