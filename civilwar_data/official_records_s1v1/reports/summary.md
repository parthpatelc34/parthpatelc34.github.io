# OR Series I, Volume I: Extraction Summary

Deliverables are in `/Users/parthp/Downloads/OR_S1V1/`: 28 CSVs in `csv/`, plus `OR_S1V1.sqlite` and `OR_S1V1.xlsx`. They were regenerated after QA on 2026-12-22 (see `reports/qa_report.md`).

The volume covers 744 text pages (OR pp. 1–691 plus appendix/index) and 8 chapters, from Charleston Harbor (Dec 20, 1860) to Florida (Aug 31, 1861).

## Headline stats

- **1,290 documents.** By author: 755 Union, 471 Confederate/State, 64 other.
- **963 persons** and **3,001 service/rank records**, organized by side, department/army, unit and rank in `officers_by_hierarchy`.
- **436 units**. Union order of battle: 184 nodes. Confederate/State order of battle: 246 nodes. There are 983 unit-command spans and 514 strength returns.
- **239 military events.** Each multi-day event is one row; 123 events span more than one day. There are 587 dated phases and 973 participant rows. By chapter: I 76, VII 52, IV 48, VIII 25, III 11, VI 11, V 10, II 6. 82 events are seizures, surrenders, evacuations or vessel captures.
- **545 movements**, with geocoded start and end points and distances, plus 432 unit-station intervals.
- **474 locations**. 471 are geocoded: 201 via Nominatim, 148 from knowledge, 118 at parent coordinates, 4 at a state centroid. All are within their state, and the famous sites are within 8 km of reference coordinates.
- **Naval:** 149 vessels, 103 naval events, 130 vessel movements, 75 naval-facility events.
- **47 defections/resignations** to the secessionist side (from USA: 42 to CSA/State).
- **Spot-check accuracy** after QA fixes: **98.8%** (503 rows sampled, every 20th row of 13 tables).
- **0** foreign-key violations in SQLite.

## Counts per table per side

| table | rows | Union | Confederate/State | Other/Civilian | Unknown |
|---|---|---|---|---|---|
| documents (author_side) | 1290 | 755 | 471 | 64 | 0 |
| persons (side) | 963 | 332 | 473 | 158 | 0 |
| person_service (side_at_time) | 3001 | 1422 | 1533 | 46 | 0 |
| officers_by_hierarchy (side) | 3001 | 1422 | 1533 | 46 | 0 |
| units (side) | 436 | 184 | 246 | 6 | 0 |
| unit_commanders (by unit side) | 983 | 457 | 522 | 4 | 0 |
| strength_returns (by unit side) | 514 | 303 | 202 | 7 | 2 |
| event_participants (side) | 973 | 482 | 489 | 2 | 0 |
| movements (side) | 545 | 327 | 174 | 32 | 12 |
| vessels (side) | 149 | 67 | 25 | 57 | 0 |
| naval_events (side_acting) | 103 | 47 | 51 | 5 | 0 |
| defections (to_side) | 47 | 2 | 42 | 3 | 0 |
| assignments (by person side) | 867 | 360 | 502 | 5 | 0 |
| materiel (side_losing) | 504 | 198 | 60 | 4 | 242 |
| union_order_of_battle | 184 | | | | |
| confederate_order_of_battle | 246 | | | | |
| locations | 474 | | | | |
| events | 239 | | | | |
| event_phases | 587 | | | | |
| named_casualties | 51 | | | | |
| negotiations | 85 | | | | |
| orders | 262 | | | | |
| vessel_movements | 130 | | | | |
| naval_facilities | 75 | | | | |
| conflicts | 560 | | | | |
| unit_station_timeline | 432 | | | | |
| merge_log | 712 | | | | |
| event_timeline | 342 | | | | |

Side grouping: "Confederate/State" includes CSA and all seceded or seceding state forces (STATE-SC, -TX, -FL, -LA, -AL, -GA, -MS, -NC, -AR, -MO, -VA). For people who changed sides (e.g. "USA->CSA"), the final side is used.

## Event types

seizure 42, evacuation 20, surrender 12, demand for surrender 9, capture of vessel 8, blockade 8, occupation 7, relief expedition 7, reinforcement 6, firing on vessel 6, truce 4, skirmish 3, siege 1, bombardment 1, engagement 1, operation-level groupings 12, other (secession ordinances, command changes, construction, etc.) 92.

## Key events

| id | dates | event | state | type | result |
|---|---|---|---|---|---|
| EVT-0021 | 1860-12-20 | Secession of South Carolina | SC | other | Passed by SC Convention || SC Convention adopted ordinance dissolving  |
| EVT-0023 | 1860-12-26 – 1860-12-27 | Transfer of Anderson's garrison from Fort Moultrie to Fort Sumter | SC | evacuation | Garrison occupied Sumter; Moultrie guns spiked, flagstaff cut, carriag |
| EVT-0027 | 1860-12-27 – 1860-12-28 | Seizure of Fort Moultrie | SC | seizure | Occupied at night by State troops; ~1.5 months provisions, wood, coal, |
| EVT-0048 | 1861-01-09 | Firing on the Star of the West | SC | firing_on_vessel | Struck once (fore-chains) without serious damage; vessel turned back;  |
| EVT-0047 | 1861-01-08 – 1861-01-12 | Seizure of Pensacola Navy Yard, Barrancas Barracks, Forts Barrancas and McRee | FL | surrender | Forts at Pensacola (except Pickens) in possession of state forces by l |
| EVT-0061 | 1861-01-12 – 1861-01-19 | Demands for surrender of Fort Pickens | FL | demand_for_surrender | All demands refused |
| EVT-0096 | 1861-02-16 – 1861-02-18 | Seizure of San Antonio and surrender of the Department of Texas (Twiggs) | TX | surrender | Texas troops seized arsenal, storehouses, QM/commissary property and R |
| EVT-0148 | 1861-03-31 – 1861-04-23 | Fort Pickens relief expedition (Brown-Meigs-Porter) | FL | relief_expedition | Fort Pickens reinforced and held; Department of Florida HQ established |
| EVT-0163 | 1861-04-11 – 1861-04-12 | Demand for surrender (evacuation) of Fort Sumter | SC | demand_for_surrender | Refused; notice of fire given 3:20 a.m. Apr 12 || Anderson refused imm |
| EVT-0166 | 1861-04-12 – 1861-04-13 | Bombardment of Fort Sumter | SC | bombardment | Quarters burned, magazine closed; Anderson accepted terms after 34 hou |
| EVT-0170 | 1861-04-13 – 1861-04-15 | Surrender and evacuation of Fort Sumter | SC | surrender | Anderson agrees to evacuate on terms of Apr 11; salute to flag referre |
| EVT-0175 | 1861-04-14 | Accidental explosion during salute at Fort Sumter | SC | other |  |
| EVT-0182 | 1861-04-17 – 1861-04-18 | Seizure of the steamer Star of the West at Saluria/Indianola | TX | capture_of_vessel | Seized (mentioned) || Transport captured off Matagorda Bay before Sibl |
| EVT-0185 | 1861-04-17 – 1861-04-25 | Surrender of Sibley's command at Saluria / Indianola | TX | surrender | Command surrendered as POWs, paroled and permitted to sail to New York |
| EVT-0200 | 1861-04-23 – 1861-04-24 | Arrest of U.S. officers at San Antonio | TX | seizure | Officers made prisoners || Officers arrested as POWs; paroled 24 April |
| EVT-0202 | 1861-04-23 | Seizure of Fort Smith, Ark. | AR | seizure | Post evacuated by Sturgis 9 pm; Borland's force arrived ~2 hours later |
| EVT-0214 | 1861-05-03 – 1861-05-13 | Surrender of Reeve's command at San Lucas Spring | TX | surrender | Surrendered without bloodshed || 10 officers and 337 men retained as p |
| EVT-0178 | 1861-04-15 | Seizure of Fort Macon, N.C. | NC | seizure | Taken by NC State troops |
| EVT-0080 | 1861-01-28 – 1861-02-08 | Seizure of the U.S. Arsenal at Little Rock | AR | seizure | Arsenal delivered intact to Governor Rector at 12 m. Feb 8; garrison w |
| EVT-0056 | 1861-01-10 – 1861-01-13 | Seizure of U.S. Arsenal and Barracks at Baton Rouge, La. | LA | surrender | Surrendered to State of Louisiana; U.S. troops departed by river |
| EVT-0055 | 1861-01-10 – 1861-01-11 | Seizure of Forts Jackson and Saint Philip, La. | LA | seizure | Forts occupied by La. militia; pelican flag hoisted (ordered) |
| EVT-0042 | 1861-01-05 | Seizure of Fort Morgan | AL | seizure | Col. Todd, Alabama militia, superseded sergeant and receipted property |
| EVT-0038 | 1861-01-03 | Seizure of Fort Pulaski | GA | seizure | Fort occupied by GA troops under Col. Lawton by order of Gov. Brown |
| EVT-0213 | 1861-05-03 – 1861-05-09 | Abandonment of Forts Arbuckle and Cobb and occupation of Fort Arbuckle by Texas troops | IT | evacuation | Garrisons joined Emory's column |
| EVT-0196 | 1861-04-21 – 1861-05-09 | Mustering and arming of U.S. volunteers at St Louis | MO | other | Four+ regiments mustered |
