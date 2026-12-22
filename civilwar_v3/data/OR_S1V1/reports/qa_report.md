# QA Report: OR Series I, Volume I extraction (OR_S1V1)

QA date: 2026-12-22. Checked: `csv/*.csv` (28 tables), `OR_S1V1.sqlite`, and `OR_S1V1.xlsx`, against the page text in `work/pages/pNNNN.txt` (747 PDF pages) and the chunks in `work/chunks/`.

## 0. How the fixes are applied (pipeline)

`build.py` rebuilds the CSVs from `work/resolved/*.json`, so running it again would undo the CSV-level fixes. Run the full pipeline in this order:

1. `python3 work/build/build.py` (only if the resolved JSON changes)
2. `python3 work/build/qa_fixes.py`: applies every QA fix below to the CSVs. It is idempotent and logs each change to `reports/qa_fixes_log.csv`.
3. `python3 work/build/rebuild_from_csv.py`: regenerates `OR_S1V1.sqlite` from the CSVs, reusing the original DDL (PKs, FKs, junction tables).
4. `<venv>/bin/python work/build/build_xlsx.py`: regenerates `OR_S1V1.xlsx` (29 sheets).

After QA, the SQLite file has **0 foreign-key violations**. Before QA it had 643. Those came from a pre-existing bug: the junction tables `negotiations__party_person_ids` and `vessel_movements__*` were keyed on the wrong column (`local_id` / `vessel_id` instead of the PK). `rebuild_from_csv.py` corrects this.

The pre-QA CSVs, SQLite and XLSX are backed up in the session scratchpad. They are not part of the deliverables.

## 1. Coverage

| Check | Result |
|---|---|
| PDF pages with text | 744 of 747 (p1 is the title page; p2 and p747 are blank) |
| Pages covered by some `documents` page range | All pages 3–746 (100%) |
| Pages cited by at least one row in any table | All pages 3–746 (100%) |
| Numbered report headings in the body ("Numbers N. Report(s) of …") | 154 regex hits. 26 were false positives (TOC list lines on pdf 543–544, numbered table rows on pdf 126/236, one letter line on pdf 221). All 128 real headings map to a `documents` row with a matching `report_number` on the same or an adjacent page. The 2 apparent misses (pdf 9 No. 3, pdf 362 No. 2) were headings at the foot of the page before the document; their documents are DOC-0007…0010 and DOC-0583. |
| Correspondence density test (datelines per page vs. document starts/ends) | 1 flagged page (pdf 231). It is a list of officers' dated opinions inside one document (DOC-0298 Inclosure D), not missed letters. |
| Chapters | All 8 chapters in the CONTENTS (p. V) are present after the fix (see F1) |

**Gaps:** none in page coverage. The 41 `reports/unresolved_refs.csv` rows from the build are unchanged.

## 2. Consistency

| Check | Finding | Action |
|---|---|---|
| `documents.chapter` vs. CONTENTS OR-page ranges | 41 documents were mislabelled. Chapter III (Ala./Miss., OR 326–330) docs were tagged II or IV. Chapter VI (Louisiana, OR 489–501) docs were tagged V or VII. Two Florida letters (DOC-0862/0863, OR 473) were tagged V, and DOC-1167 was tagged VIII. | **Fixed (F1).** Chapters III and VI now hold 9 and 29 documents. |
| Event `date_start <= date_end` | 0 violations (239 events) | none |
| Multi-day events duplicated | Pairwise test (date overlap ±1 day AND name similarity >0.6 or same location+type), 35 candidate pairs. All are distinct events: different forts seized the same day, a parent operation with its sub-phases, or demand→bombardment→surrender→salute accident as separate stages. **No true duplicates.** 123 events span more than one day and each is stored as one row. | none |
| Unit in two places on the same date (`unit_station_timeline`) | 0 overlapping fully dated stations at different locations | none |
| Movement date inversions | 1 (MOV-0009). The arrival is month precision only ("1860-11"), so this is not a real inversion. | flagged |
| Movement plausibility (speed >150 km/day overland) | MOV-0249 and MOV-0358 had a departure date that is really the arrival date (text gives arrival only). MOV-0320: "Fort Mason garrison" was already at Green Lake camp. The rest are dispatch riders/officers whose route (rail/steamer) is not stated, so they are plausible. | **Fixed** dates (F6). Flagged MOV-0320, MOV-0123, MOV-0302. |
| `from_loc == to_loc` | MOV-0123 (San Antonio→New Orleans→San Antonio round trip) and MOV-0302 (redirected within Jefferson Barracks) | flagged in `qa_flags` |
| Rank never decreasing | 180 apparent decreases. All inspected cases come from (a) brevet vs. regular rank where the `brevet` flag is missing (e.g. Bvt Col Harvey Brown / Major 2nd Art.), (b) State-militia vs. C.S. rank (e.g. De Saussure, Col. SC militia → Lt. Col. SC Army), (c) naval courtesy titles ("Captain" Craven vs. Lieutenant Commanding), (d) loose mentions ("Lieutenant" vs "First Lieutenant"). None is a real demotion. | residual: the `brevet` flag is under-populated |
| Casualty totals vs. named casualties | The Fort Sumter salute-explosion casualties (Apr 14) were attached to the bombardment (EVT-0166) and the surrender (EVT-0170) instead of EVT-0175. EVT-0170 also double-counted 5 wounded. EVT-0166 `usa_wounded`=1 understated Foster's journal (a sergeant and three men, pdf 27). | **Fixed (F2, F3)** |
| Reeve surrender (EVT-0214) | `usa_missing_captured`=320 vs. Van Dorn's "ten officers and 337 men (incl. 30 captured earlier)" (pdf 620/689). Both figures are in `casualty_notes`. | residual (source conflict, kept) |
| Geocodes inside their state | 471/474 locations geocoded. 5 fell outside their state's bounding box. One is the Frying Pan Shoals lightship (offshore, correct). Four are Arizona sites (Fort Buchanan, Fort Breckinridge, Tucson, "Arizona") with `state_modern`=New Mexico. | **Fixed** `state_modern`→Arizona (F4) |
| Famous sites (35 checked against reference coordinates) | All within 8 km. Fort Sumter 0.0 km, Pickens 1.0, Moultrie 0.1, Pulaski 0.1, Morgan 0.0, Macon 0.1, Jefferson 0.1, Fort Smith 2.6, Little Rock 0.1, San Antonio 0.1, Fort Bliss 2.9, Arbuckle 7.3 (historic vs. modern site). | none |
| Duplicate locations | Fort Washita, Fort Arbuckle and Fort Cobb (Indian Territory) each existed twice (LOC-0374/0415, 0373/0416, 0372/0417) with identical coordinates | **Merged (F4)**: references rewritten in all tables, 3 `merge_log` rows added |
| Event state codes | One event used `OK` while the others use the 1861 code `IT` | **Fixed** → `IT` |
| Sub-sites sharing parent coordinates | 118 locations use `geocode_method=parent` (e.g. Charleston hotels and wharves at city coordinates) | residual, by design (precision column says so) |

## 3. Both sides (Union vs. Confederate/State)

| Table | Union | Confederate/State | Other/Civ |
|---|---|---|---|
| persons | 332 | 473 | 158 |
| person_service | 1,422 | 1,533 | 46 |
| units | 184 | 246 | 6 |
| unit_commanders | 457 | 522 | 4 |
| event_participants | 482 | 489 | 2 |
| strength_returns | 303 | 202 | 9 |
| movements | 327 | 174 | 44 |
| naval_events (acting side) | 47 | 51 | 5 |
| vessels | 67 | 25 | 57 |
| documents (author) | 755 | 471 | 64 |

The volume's documents are about 59% Union, and the extraction tracks that ratio. Confederate/State coverage is **equal or higher** for persons, units, commanders and participants. Union movements and strength returns outnumber Confederate ones because the Union garrisons filed returns and itineraries, which the Confederate documents in this volume largely do not.

**Missed-officer scan:** every "rank + surname" pattern in all 744 pages was compared with the surnames and name variants in `persons`. Apart from possessive forms ("Anderson's", "Maclin's", "Kampman's") and common words, the only unmatched surname was "Rusk". That is the Texas steamer *General Rusk* (in `vessels` as SHP-0127), not an officer. Its side was wrong ("other/merchant") and is now set to CSA/state with service STATE-TX_chartered (F5). Spot searches for key Confederate/State commanders (Beauregard, Bragg, Van Dorn, Ben and H. E. McCulloch, Ford, Chase, Lee, Whiting) found movements, commands and participations for each.

## 4. Spot checks (every 20th row, deterministic)

Method: an automated token check looks for the name, surname, unit, location and date tokens on the cited page ±1. Every row that failed was then read manually against the page text.

| Table | Sampled | Verified | Accuracy | Notes |
|---|---|---|---|---|
| events | 12 | 11 + 1 n/a | 100% | EVT-0001 is a synthetic operation-level grouping with no source page |
| persons | 49 | 49 | 100% | |
| person_service | 151 | 148 | 98.0% | Auto-fails were mostly abbreviations ("Surg.", "member"). Real issues: Barry's "Captain" was inferred and is not on the page (PSV-0141). Mechling's "Captain" is not stated on pdf 624 (PSV-1781). Snyder is cited to pdf 182 but named on 184 (PSV-2401). |
| units | 21 | 21 | 100% | UNT-0312 confirmed ("Companies F, K, and L, First Artillery", pdf 638) |
| movements | 28 | 28 | 100% | MOV-0361 and MOV-0521 confirmed by reading |
| documents | 65 | 65 | 100% | |
| naval_events | 6 | 5 | 83% | NEV-0021: date_start Jan 22 is inferred. The letter of Jan 23 says the vessels "returned this morning". |
| vessels | 8 | 8 | 100% | |
| locations | 24 | 24 | 100% | |
| unit_commanders | 50 | 49 | 98% | UCM-0541 (Lt. Paul) is cited to pdf 650 but named on pdf 620 |
| strength_returns | 26 | 26 | 100% | |
| orders | 14 | 14 | 100% | |
| event_participants | 49 | 43 before fix, 48 after | 88% → 98% | Participants had inherited event-level page citations (see F7). EPT-0581 (Capt. Gray) is still cited to 429; he is named on 424/435. |
| **Overall** | **503** | **497** | **98.8%** (before fixes: 97.8%) | |

## 5. Fixes applied (168 cell-level changes; full list in `reports/qa_fixes_log.csv`)

- **F1:** `documents.chapter` re-derived from OR page vs. CONTENTS ranges (41 rows).
- **F2:** `events`: EVT-0166 `usa_wounded` 1→4 (Foster, pdf 27). EVT-0170 `usa_wounded` 5→0 (salute casualties belong to EVT-0175). One event state `OK`→`IT` (also changed in `event_timeline`).
- **F3:** `named_casualties` CAS-0006/0007/0008/0010 (salute explosion and Pvt. Hough) re-linked to EVT-0175.
- **F4:** `locations`: 4 Arizona sites `state_modern`→Arizona. 3 duplicate Indian Territory forts merged (474 locations remain). All references rewritten across every CSV, and `merge_log` updated.
- **F5:** `vessels` SHP-0127 *General Rusk* side→CSA/state, service→STATE-TX_chartered.
- **F6:** `movements`: MOV-0249 and MOV-0358 `date_depart` cleared (the text gives arrival only). `qa_flags` set on MOV-0009, MOV-0123, MOV-0302 and MOV-0320.
- **F7:** `event_participants`: 105 rows whose person or unit is not named on the cited page(s) were re-cited to the subset of the event's own source pages where they are named. `src_or_pages` was recomputed. The 105 re-citations are listed in `work/build/qa_ept_recite.json`.
- **SQLite:** junction-table FK bug corrected (643 → 0 violations).

## 6. Residual issues (not fixed; not confident enough or needs re-extraction)

1. **event_participants citations:** after F7, 49 of 973 participant rows still have a person or unit that does not appear by name on the cited pages or anywhere in the event's own source pages. Most are probably unit nicknames or garrison descriptions (e.g. "Alamo City Guards" is named on pdf 564, not 590–591). These need manual re-citation.
2. **`brevet` flag** is under-populated in `person_service`. This causes 180 apparent rank decreases. Brevet and regular ranks should be separated (for example, add a `rank_type` column: regular, brevet, militia, naval courtesy).
3. **Small page-citation drift** (1–3 pages) in some person_service and unit_commanders rows (about 2% of samples).
4. **Movements imbalance:** Confederate unit movements (174) are fewer than Union (327). This mostly reflects the source, but Texas State Troops' concentration movements in Feb–May 1861 (chapter VII) could be extracted more thoroughly.
5. **`materiel.side_losing`** is blank in 242 of 504 rows.
6. **Reeve surrender counts:** 320 vs. 337+10 (source conflict, documented in notes).
7. Derived tables (`unit_station_timeline`, `officers_by_hierarchy`, the orders of battle, `event_timeline`) were not regenerated from scratch. Only the overlapping fields were patched. Running `build.py` again would also require running `qa_fixes.py` again.
