# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 4,658 |
| campaign_units | 13,701 |
| campaigns | 117 |
| citations | 256,191 |
| command_commanders | 10,475 |
| command_troops | 14,825 |
| commands | 4,565 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 283 |
| event_participants | 73,330 |
| events | 14,916 |
| issues | 4,269 |
| locations | 12,052 |
| loss_records | 4,923 |
| movements | 17,400 |
| naval_events | 222 |
| opposing_forces | 390 |
| persons | 2,262 |
| sources | 3 |
| statistics | 10,428 |
| unit_attachments | 40,245 |
| unit_service | 115,156 |
| units | 4,170 |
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
| event_participants.event_id | events | 73,330 | 0 | 0 |
| event_participants.unit_id | units | 73,330 | 0 | 0 |
| unit_service.unit_id | units | 115,156 | 0 | 0 |
| unit_service.event_id | events | 74,405 | 0 | 40,751 |
| unit_attachments.unit_id | units | 40,245 | 0 | 0 |
| command_commanders.command_id | commands | 9,616 | 0 | 859 |
| command_commanders.person_id | persons | 10,424 | 0 | 51 |
| command_troops.command_id | commands | 14,825 | 0 | 0 |
| command_troops.unit_id | units | 14,822 | 0 | 3 |
| loss_records.event_id | events | 2,069 | 0 | 2,854 |
| loss_records.unit_id | units | 2,746 | 0 | 2,177 |
| events.locations | locations | 22,819 | 0 | |
| unit_service.location_ids | locations | 123,584 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 23,124
- agreeing: 22,784 (98.5%)  ·  disagreeing: 340

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 73,330; supported by Part II: 52,425; by Part III: 61,450; by both: 40,621
- events found in both Part II and Part III: 7,522 of 14,916

## Geocoding

- nominatim: 5,186
- not_found: 3,724
- no_state: 2,940
- pending: 202
- events with ≥1 geocoded location: 10,956 of 14,916

## Event classes and campaigns

- combat: 10,971 · operation: 3,237 · movement: 521 · administrative: 107 · campaign: 80
- dropped as not events (fragments, unit names, OCR junk): 283 (dropped_events.csv)
- campaigns: 117; combat events assigned to a campaign: 3,859 of 10,971
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 47

## Independent spot check against the page text

- 240 random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them
- correct 222 (92.5%) · minor error 14 (5.8%) · wrong 4 (1.7%) · not found 0
  - wrong: event — Part II date April 7 only (not to Apr 10); troops are 4th Del, 2d Mass Cav det, 6th NY Cav det, 169th Pa; 101st/103rd Pa, 3d/5th/8th Mass militia etc. not supported
  - wrong: participation — Cited text belongs to 1st New York Veteran Cavalry, not 1st New York Cavalry
  - wrong: event — The page's columns are misaligned. Nov. 20, 1863 is the action at Paint Rock, not Pond Springs. The index lists no Pond Springs event on Nov. 20, 1863; the Pond Springs action was May 27, 1864.
  - wrong: unit_service — garbled OCR merge; Kelly's Ford was Nov 7, 1863; May 4-June 12 belongs to Rapidan campaign
- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.

## Known limitations

- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.
- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.
- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit's service record; remaining ones are left ungeocoded (geocode_method=no_state).
- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.

## ID stability vs previous build

- canonical ids that changed (merged into or split from another record): 8,394 — see id_changes.csv
