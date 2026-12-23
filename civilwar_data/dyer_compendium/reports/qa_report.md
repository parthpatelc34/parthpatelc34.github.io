# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 4,429 |
| campaign_units | 13,606 |
| campaigns | 117 |
| citations | 255,432 |
| command_commanders | 9,589 |
| command_troops | 14,825 |
| commands | 4,065 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 304 |
| event_participants | 71,684 |
| events | 13,856 |
| issues | 4,269 |
| locations | 11,711 |
| loss_records | 4,859 |
| movements | 17,400 |
| naval_events | 219 |
| opposing_forces | 389 |
| persons | 2,225 |
| sources | 3 |
| statistics | 10,428 |
| unit_attachments | 40,208 |
| unit_service | 110,922 |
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
| event_participants.event_id | events | 71,684 | 0 | 0 |
| event_participants.unit_id | units | 71,684 | 0 | 0 |
| unit_service.unit_id | units | 110,922 | 0 | 0 |
| unit_service.event_id | events | 73,273 | 0 | 37,649 |
| unit_attachments.unit_id | units | 40,208 | 0 | 0 |
| command_commanders.command_id | commands | 8,769 | 0 | 820 |
| command_commanders.person_id | persons | 9,587 | 0 | 2 |
| command_troops.command_id | commands | 14,825 | 0 | 0 |
| command_troops.unit_id | units | 14,820 | 0 | 5 |
| loss_records.event_id | events | 2,005 | 0 | 2,854 |
| loss_records.unit_id | units | 2,739 | 0 | 2,120 |
| events.locations | locations | 21,867 | 0 | |
| unit_service.location_ids | locations | 121,760 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 23,264
- agreeing: 22,933 (98.6%)  ·  disagreeing: 331

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 71,684; supported by Part II: 52,377; by Part III: 60,871; by both: 41,615
- events found in both Part II and Part III: 7,623 of 13,856

## Geocoding

- nominatim: 4,974
- curated: 2,498
- not_found: 2,021
- no_state: 1,806
- pending: 220
- curated_none: 192
- events with ≥1 geocoded location: 12,159 of 13,856

## Event classes and campaigns

- combat: 10,156 · operation: 3,049 · movement: 487 · administrative: 85 · campaign: 79
- dropped as not events (fragments, unit names, OCR junk): 304 (dropped_events.csv)
- campaigns: 117; combat events assigned to a campaign: 3,675 of 10,156
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 39

## Independent spot check against the page text

- 240 random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them
- correct 225 (93.8%) · minor error 12 (5.0%) · wrong 3 (1.2%) · not found 0
  - wrong: commander — King commanded brigades/1st Division, XIV Corps, Army of the Cumberland, not the Army of the Cumberland itself
  - wrong: event — union units 'Confederate Reports' is a source note, not a unit; no Union units listed
  - wrong: commander — page has no commander record for Dix; only 10th Maine 'Attached to Dix's Division to November, 1861'
- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.

## Known limitations

- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.
- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.
- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit's service record; remaining ones are left ungeocoded (geocode_method=no_state).
- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.

## ID stability vs previous build

- canonical ids that changed (merged into or split from another record): 66 — see id_changes.csv
