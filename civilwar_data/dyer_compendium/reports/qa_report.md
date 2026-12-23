# QA report: Dyer's Compendium master dataset

## Row counts

| table | rows |
|---|---|
| campaign_events | 5,139 |
| campaign_units | 13,048 |
| campaigns | 112 |
| citations | 260,135 |
| command_commanders | 14,002 |
| command_troops | 14,830 |
| commands | 6,380 |
| conflicts | 26,521 |
| crosswalk | 169,015 |
| dropped_events | 0 |
| event_participants | 77,951 |
| events | 16,538 |
| issues | 4,269 |
| locations | 16,046 |
| loss_records | 6,769 |
| movements | 17,816 |
| naval_events | 272 |
| opposing_forces | 594 |
| persons | 2,722 |
| sources | 3 |
| statistics | 10,835 |
| unit_attachments | 45,352 |
| unit_service | 156,074 |
| units | 4,716 |
| vessels | 323 |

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
| event_participants.event_id | events | 77,951 | 315 | 0 |
| event_participants.unit_id | units | 77,951 | 0 | 0 |
| unit_service.unit_id | units | 156,074 | 0 | 0 |
| unit_service.event_id | events | 114,381 | 376 | 41,693 |
| unit_attachments.unit_id | units | 45,352 | 0 | 0 |
| command_commanders.command_id | commands | 11,964 | 0 | 2,038 |
| command_commanders.person_id | persons | 13,911 | 0 | 91 |
| command_troops.command_id | commands | 14,830 | 0 | 0 |
| command_troops.unit_id | units | 14,827 | 0 | 3 |
| loss_records.event_id | events | 3,885 | 4 | 2,884 |
| loss_records.unit_id | units | 2,855 | 0 | 3,914 |
| events.locations | locations | 29,263 | 0 | |
| unit_service.location_ids | locations | 156,772 | 0 | |

## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month

- unit-months with a corps in both parts: 34,103
- agreeing: 33,782 (99.1%)  ·  disagreeing: 321

## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links

- links: 77,951; supported by Part II: 52,528; by Part III: 62,096; by both: 36,750
- events found in both Part II and Part III: 7,319 of 16,538

## Geocoding

- pending: 8,086
- no_state: 3,534
- nominatim: 3,136
- not_found: 1,290
- events with ≥1 geocoded location: 10,782 of 16,538

## Event classes and campaigns

- combat: 11,919 · operation: 3,377 · movement: 619 · campaign: 455 · administrative: 168
- dropped as not events (fragments, unit names, OCR junk): 0 (dropped_events.csv)
- campaigns: 112; combat events assigned to a campaign: 3,887 of 11,919
- events classified by keyword rule only (new or re-merged ids awaiting agent review): 38

## Independent spot check against the page text

- 240 random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them
- correct 222 (92.5%) · minor error 15 (6.2%) · wrong 3 (1.2%) · not found 0
  - wrong: attachment — the text gives this attachment for the 1st Potomac Home Brigade Infantry, not the 1st Maryland Infantry
  - wrong: participation — Unit is a placeholder ('Unidentified'). The cited pages are N.Y. infantry records such as the 93rd Infantry, not the 13th Cavalry.
  - wrong: unit_service — The 1st Louisiana Infantry was mustered out July 12, 1865. The May 1866 date belongs to the 1st New Orleans Infantry.
- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.

## Known limitations

- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.
- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.
- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit's service record; remaining ones are left ungeocoded (geocode_method=no_state).
- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.

## ID stability vs previous build

- canonical ids that changed (merged into or split from another record): 7,360 — see id_changes.csv
