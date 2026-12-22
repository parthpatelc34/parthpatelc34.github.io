# OR Series I, Volume 1 — Data dictionary

Files: `csv/<table>.csv` (UTF-8, ISO dates, lists semicolon-separated), `OR_S1V1.sqlite` (same tables, PK/FK constraints; multi-valued id lists also as junction tables `<table>__<col>`), `OR_S1V1.xlsx` (one sheet per table).

ID prefixes: PER persons, UNT units, LOC locations, EVT events, DOC documents, SHP vessels, NEV naval events, MOV movements, NEG negotiations, MAT materiel. Chunk-local ids (`cNN-Xn`) appear only in provenance columns and free text.
Unresolvable references are listed in `reports/unresolved_refs.csv` and nulled in FK columns.

## documents

Every document (report, letter, telegram, order, return, proclamation...) printed in OR Series I Vol. 1, de-duplicated across chunk overlaps.

Rows: 1290

| column | sqlite type | description |
|---|---|---|
| doc_id | TEXT | FK documents.doc_id. |
| doc_local_id | TEXT | Provenance: chunk-local document id. |
| doc_type | TEXT | Doc type. |
| report_number | TEXT | Report number. |
| title_or_heading | TEXT | Title or heading. |
| date_written | TEXT | ISO date: written. |
| date_precision | TEXT | day | month | approx. |
| place_written_raw | TEXT | Verbatim text from the volume. |
| author_raw | TEXT | Verbatim text from the volume. |
| recipient_raw | TEXT | Verbatim text from the volume. |
| author_side | TEXT | Author side. |
| pdf_page_start | INTEGER | Pdf page start. |
| pdf_page_end | INTEGER | Pdf page end. |
| or_page_start | TEXT | Or page start. |
| or_page_end | TEXT | Or page end. |
| subject_summary | TEXT | Subject summary. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| author_person_id | TEXT | FK persons.person_id (author). |
| recipient_person_id | TEXT | FK persons.person_id (recipient). |
| chunk | TEXT | Source chunk (cNN) the row was extracted from. |
| chapter | TEXT | Chapter. |
| related_event_ids | TEXT | Semicolon list of canonical ids (related event); also normalized in junction table documents__related_event_ids. |
| merged_local_ids | TEXT | Provenance: chunk-local ids merged into this row. |
| enclosure_of_doc_id | TEXT | FK documents.doc_id (enclosure of). |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| merge_note | TEXT | Merge note. |
| co_author_person_ids | TEXT | Semicolon list of canonical ids (co author person); also normalized in junction table documents__co_author_person_ids. |
| co_recipient_person_ids | TEXT | Semicolon list of canonical ids (co recipient person); also normalized in junction table documents__co_recipient_person_ids. |

## persons

Canonical persons (Union, Confederate, state, civilian, Native nations) after cross-chunk entity resolution.

Rows: 963

| column | sqlite type | description |
|---|---|---|
| person_id | TEXT | FK persons.person_id. |
| name_normalized | TEXT | Standardized name. |
| name_variants | TEXT | Semicolon list of spellings seen. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| sides_over_time | TEXT | Sides over time. |
| branch | TEXT | army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units). |
| branches_seen | TEXT | Branches seen. |
| highest_rank_in_volume | TEXT | Highest rank in volume. |
| highest_rank_grade | INTEGER | Highest rank grade. |
| west_point_or_background | TEXT | West point or background. |
| civil_office | TEXT | Civil office. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| n_chunk_records | INTEGER | Count of chunk records. |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |

## person_service

Every rank/position held by a person as reported in the text (one row per rank/role/unit observation), with numeric rank grade.

Rows: 3001

| column | sqlite type | description |
|---|---|---|
| service_id | TEXT | Primary/identifier key. |
| person_id | TEXT | FK persons.person_id. |
| rank | TEXT | Rank as written/normalized (e.g. Brevet Major). |
| rank_grade_order | INTEGER | Numeric grade: -1 civil, 0 enlisted, 1 2nd Lt ... 7 Brig Gen/Flag Officer, 8 Maj Gen, 9 Lt Gen/General-in-Chief. |
| rank_grade_label | TEXT | Label of rank_grade_order. |
| brevet | INTEGER | True if brevet rank. |
| unit_text | TEXT | Unit text. |
| role | TEXT | Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...). |
| side_at_time | TEXT | Side at time. |
| date_from | TEXT | ISO date from. |
| date_to | TEXT | ISO date to. |
| basis | TEXT | How the row was derived (source structure / rule). |
| local_id | TEXT | Provenance: chunk-local id of the source record. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| unit_id | TEXT | FK units.unit_id. |

## defections

Officers/officials who resigned U.S. service or changed sides, with dates and new positions.

Rows: 47

| column | sqlite type | description |
|---|---|---|
| defection_id | TEXT | Primary/identifier key. |
| person_id | TEXT | FK persons.person_id. |
| name | TEXT | Name. |
| from_side | TEXT | From side. |
| to_side | TEXT | To side. |
| resignation_date | TEXT | Resignation date. |
| new_position | TEXT | New position. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| basis | TEXT | How the row was derived (source structure / rule). |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| defection_type | TEXT | Defection type. |

## assignments

Person-to-unit assignments (commanding, staff, adjutant, surgeon, etc.) consolidated from all chunks.

Rows: 867

| column | sqlite type | description |
|---|---|---|
| assignment_id | TEXT | Primary/identifier key. |
| person_id | TEXT | FK persons.person_id. |
| rank | TEXT | Rank as written/normalized (e.g. Brevet Major). |
| unit_id | TEXT | FK units.unit_id. |
| role | TEXT | Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...). |
| date_from | TEXT | ISO date from. |
| date_to | TEXT | ISO date to. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |

## units

Canonical military/civil organizations (armies, departments, districts, posts, regiments, companies, batteries, detachments, state forces) with parent hierarchy.

Rows: 436

| column | sqlite type | description |
|---|---|---|
| unit_id | TEXT | FK units.unit_id. |
| designation_normalized | TEXT | Designation normalized. |
| variants | TEXT | Semicolon list of spellings/designations seen. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| branch | TEXT | army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units). |
| echelon | TEXT | army | department | district | post | brigade | regiment | battalion | company | battery | detachment | ship_crew | staff | other. |
| parent_unit_id | TEXT | FK units.unit_id of parent organization. |
| state | TEXT | State postal code. |
| regular_or_militia | TEXT | Regular or militia. |
| date_first_seen | TEXT | ISO date: first seen. |
| date_last_seen | TEXT | ISO date: last seen. |
| fate | TEXT | Fate. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| member_local_ids | TEXT | Provenance: chunk-local unit ids merged into this unit. |

## unit_commanders

Commanders of units over time.

Rows: 983

| column | sqlite type | description |
|---|---|---|
| unit_commander_id | TEXT | Primary/identifier key. |
| unit_id | TEXT | FK units.unit_id. |
| from | TEXT | From. |
| to | TEXT | To. |
| role | TEXT | Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...). |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| basis | TEXT | How the row was derived (source structure / rule). |
| local_unit | TEXT | Provenance: chunk-local unit id of the source record. |
| person_id | TEXT | FK persons.person_id. |
| rank | TEXT | Rank as written/normalized (e.g. Brevet Major). |

## strength_returns

Strength figures from returns, tables and narrative (officers, enlisted, present for duty, aggregate, guns).

Rows: 514

| column | sqlite type | description |
|---|---|---|
| strength_return_id | TEXT | Primary/identifier key. |
| date | TEXT | ISO date. |
| officers_present | INTEGER | Officers present. |
| enlisted_present | INTEGER | Enlisted present. |
| present_for_duty | INTEGER | Present for duty. |
| aggregate_present | INTEGER | Aggregate present. |
| aggregate_present_absent | INTEGER | Aggregate present absent. |
| guns | INTEGER | Number of guns. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| unit_id | TEXT | FK units.unit_id. |
| basis | TEXT | How the row was derived (source structure / rule). |
| loc_id | TEXT | FK locations.loc_id. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| merge_note | TEXT | Merge note. |
| single_pass | TEXT | Single pass. |
| present | TEXT | Present. |
| aggregate | TEXT | Aggregate. |
| officers | INTEGER | Officers. |
| enlisted | TEXT | Enlisted. |
| loc_raw | TEXT | Verbatim text from the volume. |

## locations

Canonical places with geocodes (Nominatim/curated), 1861 and modern state, parent location.

Rows: 477

| column | sqlite type | description |
|---|---|---|
| loc_id | TEXT | FK locations.loc_id. |
| name_normalized | TEXT | Standardized name. |
| name_modern | TEXT | Name modern. |
| variants | TEXT | Semicolon list of spellings/designations seen. |
| loc_type | TEXT | Loc type. |
| parent_loc_id | TEXT | FK locations.loc_id of containing place. |
| county | TEXT | County. |
| state_1861 | TEXT | State 1861. |
| state_modern | TEXT | State modern. |
| lat | REAL | Latitude (WGS84). |
| lon | REAL | Longitude (WGS84). |
| geocode_method | TEXT | Geocode method. |
| geocode_precision | TEXT | Geocode precision. |
| nominatim_display_name | TEXT | Nominatim display name. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |

## events

Military events (operations, bombardments, seizures, surrenders, skirmishes, etc.). Multi-day actions are ONE row with date_start/date_end; operations are parents of child events via parent_event_id.

Rows: 239

| column | sqlite type | description |
|---|---|---|
| event_id | TEXT | FK events.event_id. |
| name_normalized | TEXT | Standardized name. |
| name_variants | TEXT | Semicolon list of spellings seen. |
| event_type | TEXT | Event type. |
| category | TEXT | Category. |
| chapter | TEXT | Chapter. |
| chapter_title | TEXT | Chapter title. |
| campaign | TEXT | Campaign. |
| parent_event_id | TEXT | FK events.event_id of parent operation/campaign. |
| date_start | TEXT | ISO start date. |
| date_end | TEXT | ISO end date (same as start for single-day). |
| duration_days | INTEGER | Duration days. |
| date_precision | TEXT | day | month | approx. |
| time_notes | TEXT | Time notes. |
| primary_loc_id | TEXT | FK locations.loc_id (primary). |
| location_ids | TEXT | Semicolon list of canonical ids (location); also normalized in junction table events__location_ids. |
| state | TEXT | State postal code. |
| usa_commander_ids | TEXT | Semicolon list of canonical ids (usa commander); also normalized in junction table events__usa_commander_ids. |
| opp_commander_ids | TEXT | Semicolon list of canonical ids (opp commander); also normalized in junction table events__opp_commander_ids. |
| opp_side | TEXT | Opposing (Confederate/state) side. |
| usa_strength | TEXT | Union strength. |
| usa_strength_basis | TEXT | Union strength basis. |
| opp_strength | TEXT | Opposing (Confederate/state) strength. |
| opp_strength_basis | TEXT | Opposing (Confederate/state) strength basis. |
| usa_killed | INTEGER | Union killed. |
| usa_wounded | INTEGER | Union wounded. |
| usa_missing_captured | TEXT | Union missing captured. |
| opp_killed | INTEGER | Opposing (Confederate/state) killed. |
| opp_wounded | INTEGER | Opposing (Confederate/state) wounded. |
| opp_missing_captured | INTEGER | Opposing (Confederate/state) missing captured. |
| casualty_notes | TEXT | Casualty notes. |
| result | TEXT | Result. |
| outcome_side | TEXT | Outcome side. |
| terms_of_surrender | TEXT | Terms of surrender. |
| summary | TEXT | Narrative summary. |
| source_count | INTEGER | Number of chunk-level records merged. |
| source_chunks | TEXT | Chunks reporting the event. |
| merged_local_ids | TEXT | Provenance: chunk-local ids merged into this row. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| n_child_events | INTEGER | Count of child events. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |

## event_phases

Day-by-day / step-by-step phases inside a (multi-day) event.

Rows: 587

| column | sqlite type | description |
|---|---|---|
| phase_id | TEXT | Primary/identifier key. |
| event_id | TEXT | FK events.event_id. |
| phase_no | INTEGER | Phase no. |
| date | TEXT | ISO date. |
| time | TEXT | Time. |
| description | TEXT | Description. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |

## event_participants

Persons and units participating in events, with side, role and strength.

Rows: 973

| column | sqlite type | description |
|---|---|---|
| participant_id | TEXT | Primary/identifier key. |
| event_id | TEXT | FK events.event_id. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| unit_id | TEXT | FK units.unit_id. |
| person_id | TEXT | FK persons.person_id. |
| role | TEXT | Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...). |
| strength | TEXT | Strength reported. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |

## materiel

Guns, small arms, ammunition, stores, specie, vessels etc. captured, lost, surrendered or transferred.

Rows: 504

| column | sqlite type | description |
|---|---|---|
| side_losing | TEXT | Side losing. |
| side_gaining | TEXT | Side gaining. |
| item_type | TEXT | Item type. |
| description_raw | TEXT | Verbatim text from the volume. |
| model_caliber | TEXT | Model caliber. |
| quantity | REAL | Quantity. |
| unit_of_measure | TEXT | Unit of measure. |
| value_usd | REAL | Value usd. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| event_id | TEXT | FK events.event_id. |
| loc_id | TEXT | FK locations.loc_id. |
| chunk | TEXT | Source chunk (cNN) the row was extracted from. |
| materiel_id | TEXT | Primary/identifier key. |
| merged_from | TEXT | Merged from. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| note | TEXT | Note. |
| merge_note | TEXT | Merge note. |
| single_pass | TEXT | Single pass. |

## named_casualties

Individually named killed, wounded, captured or accident casualties.

Rows: 51

| column | sqlite type | description |
|---|---|---|
| name_raw | TEXT | Verbatim text from the volume. |
| type | TEXT | Type/category of the row. |
| circumstances | TEXT | Circumstances. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| person_id | TEXT | FK persons.person_id. |
| event_id | TEXT | FK events.event_id. |
| chunk | TEXT | Source chunk (cNN) the row was extracted from. |
| casualty_id | TEXT | Primary/identifier key. |
| merge_note | TEXT | Merge note. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| merged_from | TEXT | Merged from. |

## negotiations

Demands, ultimatums, truces, commissions, surrender terms and diplomatic correspondence.

Rows: 85

| column | sqlite type | description |
|---|---|---|
| local_id | TEXT | Provenance: chunk-local id of the source record. |
| title | TEXT | Title. |
| date_start | TEXT | ISO start date. |
| date_end | TEXT | ISO end date (same as start for single-day). |
| sides | TEXT | Sides. |
| type | TEXT | Type/category of the row. |
| terms | TEXT | Terms. |
| outcome | TEXT | Outcome. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| name_variants_merge | TEXT | Name variants merge. |
| party_person_ids | TEXT | Semicolon list of canonical ids (party person); also normalized in junction table negotiations__party_person_ids. |
| chunk | TEXT | Source chunk (cNN) the row was extracted from. |
| merged_local_ids | TEXT | Provenance: chunk-local ids merged into this row. |
| negotiation_id | TEXT | Primary/identifier key. |
| related_event_id | TEXT | Primary/identifier key. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| merge_note | TEXT | Merge note. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |

## orders

General/special orders and directives with issuer, recipient and execution status.

Rows: 262

| column | sqlite type | description |
|---|---|---|
| order_id | TEXT | Primary/identifier key. |
| date_issued | TEXT | ISO date: issued. |
| date_received | TEXT | ISO date: received. |
| directive_summary | TEXT | Directive summary. |
| executed | TEXT | Executed. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| doc_id | TEXT | FK documents.doc_id. |
| issued_by_person_id | TEXT | FK persons.person_id (issued by). |
| issued_to_person_id | TEXT | FK persons.person_id (issued to). |
| chunk | TEXT | Source chunk (cNN) the row was extracted from. |
| doc_local_id | TEXT | Provenance: chunk-local document id. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| merged_from | TEXT | Merged from. |
| merge_note | TEXT | Merge note. |
| single_pass | TEXT | Single pass. |
| issued_to_unit_id | TEXT | FK units.unit_id. |

## movements

Movements of units, persons, detachments and vessels with geocoded origin/destination and distances.

Rows: 545

| column | sqlite type | description |
|---|---|---|
| movement_id | TEXT | Primary/identifier key. |
| mover_type | TEXT | Mover type. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| unit_id | TEXT | FK units.unit_id. |
| person_id | TEXT | FK persons.person_id. |
| vessel_id | TEXT | FK vessels.vessel_id. |
| carried_unit_ids | TEXT | Semicolon list of canonical ids (carried unit); also normalized in junction table movements__carried_unit_ids. |
| date_depart | TEXT | ISO date: depart. |
| date_arrive | TEXT | ISO date: arrive. |
| date_precision | TEXT | day | month | approx. |
| from_loc_id | TEXT | FK locations.loc_id (from). |
| from_lat | REAL | From lat. |
| from_lon | REAL | From lon. |
| to_loc_id | TEXT | FK locations.loc_id (to). |
| to_lat | REAL | To lat. |
| to_lon | REAL | To lon. |
| waypoint_loc_ids | TEXT | Semicolon list of canonical ids (waypoint loc); also normalized in junction table movements__waypoint_loc_ids. |
| mode | TEXT | Mode. |
| carried_by_vessel_id | TEXT | FK vessels.vessel_id. |
| strength_moving | TEXT | Strength moving. |
| purpose | TEXT | Purpose. |
| ordered_by_person_id | TEXT | FK persons.person_id (ordered by). |
| distance_km | REAL | Distance in kilometres (great-circle / route). |
| route_distance_km | REAL | Distance in kilometres (great-circle / route). |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |
| n_sources_merged | INTEGER | Count of sources merged. |
| origin | TEXT | Origin. |
| order_doc_ids | TEXT | Semicolon list of canonical ids (order doc); also normalized in junction table movements__order_doc_ids. |
| qa_flags | TEXT | Automated QA flags (e.g. arrive_before_depart, departure_from_unexpected_location, implausible_speed). |

## vessels

Ships and vessels (USN, Revenue, Army-chartered, merchant, state navies, CSA).

Rows: 149

| column | sqlite type | description |
|---|---|---|
| vessel_id | TEXT | FK vessels.vessel_id. |
| name_normalized | TEXT | Standardized name. |
| variants | TEXT | Semicolon list of spellings/designations seen. |
| vessel_type | TEXT | Vessel type. |
| vessel_types_reported | TEXT | Vessel types reported. |
| service | TEXT | Service. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| guns | TEXT | Number of guns. |
| tonnage | TEXT | Tonnage. |
| fate_in_volume | TEXT | Fate in volume. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| is_generic | INTEGER | Is generic. |
| chunks | TEXT | Chunks in which the entity appears. |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| commander_person_ids | TEXT | Semicolon list of canonical ids (commander person); also normalized in junction table vessels__commander_person_ids. |
| commander_spans | TEXT | Commander spans. |

## naval_events

Naval/maritime actions: firing on vessels, seizures, landings, reliefs, blockade, scuttling.

Rows: 103

| column | sqlite type | description |
|---|---|---|
| naval_event_id | TEXT | Primary/identifier key. |
| name_normalized | TEXT | Standardized name. |
| name_variants | TEXT | Semicolon list of spellings seen. |
| action_type | TEXT | Action type. |
| action_types_reported | TEXT | Action types reported. |
| date_start | TEXT | ISO start date. |
| date_end | TEXT | ISO end date (same as start for single-day). |
| multi_day | INTEGER | Multi day. |
| side_acting | TEXT | Side acting. |
| vessel_ids | TEXT | Semicolon list of canonical ids (vessel); also normalized in junction table naval_events__vessel_ids. |
| shots | TEXT | Shots. |
| damage | TEXT | Damage. |
| casualties | TEXT | Casualties reported. |
| summary | TEXT | Narrative summary. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| cross_checked_chunks | TEXT | Cross checked chunks. |
| date_conflict | INTEGER | ISO date: conflict. |
| local_ids | TEXT | Provenance: chunk-local ids (cNN-Xn) merged into this row. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| linked_event_ids | TEXT | Semicolon list of canonical ids (linked event); also normalized in junction table naval_events__linked_event_ids. |
| location_ids | TEXT | Semicolon list of canonical ids (location); also normalized in junction table naval_events__location_ids. |

## vessel_movements

Voyages of vessels with cargo/troops carried.

Rows: 130

| column | sqlite type | description |
|---|---|---|
| vessel_id | TEXT | FK vessels.vessel_id. |
| date_depart | TEXT | ISO date: depart. |
| date_arrive | TEXT | ISO date: arrive. |
| cargo_or_troops | TEXT | Cargo or troops. |
| cross_checked | INTEGER | Cross checked. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| vessel_movement_id | TEXT | Primary/identifier key. |
| from_loc_ids | TEXT | Semicolon list of canonical ids (from loc); also normalized in junction table vessel_movements__from_loc_ids. |
| to_loc_ids | TEXT | Semicolon list of canonical ids (to loc); also normalized in junction table vessel_movements__to_loc_ids. |
| unit_ids | TEXT | Semicolon list of canonical ids (unit); also normalized in junction table vessel_movements__unit_ids. |
| orders_doc_id | TEXT | FK documents.doc_id (orders). |

## naval_facilities

Actions affecting navy yards, lighthouses, lightships, buoys, obstructions, wharves.

Rows: 75

| column | sqlite type | description |
|---|---|---|
| naval_facility_event_id | TEXT | Primary/identifier key. |
| facility_type | TEXT | Facility type. |
| action | TEXT | Action. |
| date | TEXT | ISO date. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |
| loc_id | TEXT | FK locations.loc_id. |
| notes | TEXT | Free-text notes (may cite chunk-local ids as provenance). |
| verification | TEXT | Double-extraction status: both = found by both passes; A/B = single pass verified against text. |
| confidence | TEXT | Extraction confidence: high | medium | low. |
| note | TEXT | Note. |
| single_pass | TEXT | Single pass. |
| merge_note | TEXT | Merge note. |

## conflicts

Cross-check conflicts between double-extraction passes / chunks and how each was resolved.

Rows: 560

| column | sqlite type | description |
|---|---|---|
| conflict_id | TEXT | Primary/identifier key. |
| entity_type | TEXT | Entity type (person, unit, location, vessel, naval_event, vessel_movement, event, document). |
| entity_id | TEXT | Canonical id of the entity. |
| field | TEXT | Field in conflict. |
| value_a | TEXT | Value from source A. |
| source_a | TEXT | Provenance of value A. |
| value_b | TEXT | Value from source B. |
| source_b | TEXT | Provenance of value B. |
| resolution | TEXT | Value chosen. |
| rationale | TEXT | Reason for the resolution/merge. |

## unit_station_timeline

Derived chronological sequence of stations (locations) for each unit, built from movements and returns.

Rows: 432

| column | sqlite type | description |
|---|---|---|
| station_id | TEXT | Primary/identifier key. |
| unit_id | TEXT | FK units.unit_id. |
| designation | TEXT | Designation. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| seq | INTEGER | Sequence number within the view. |
| loc_id | TEXT | FK locations.loc_id. |
| loc_name | TEXT | Loc name. |
| lat | REAL | Latitude (WGS84). |
| lon | REAL | Longitude (WGS84). |
| date_from | TEXT | ISO date from. |
| date_to | TEXT | ISO date to. |
| basis | TEXT | How the row was derived (source structure / rule). |
| movement_refs | TEXT | Movement refs. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |
| src_or_pages | TEXT | Semicolon list of printed OR page numbers supporting the row. |
| src_doc_ids | TEXT | Semicolon list of canonical document ids (documents.doc_id) cited as sources. |

## merge_log

Combined entity-resolution log: which chunk-local ids were merged into each canonical id and why.

Rows: 709

| column | sqlite type | description |
|---|---|---|
| merge_id | TEXT | Primary/identifier key. |
| entity_type | TEXT | Entity type (person, unit, location, vessel, naval_event, vessel_movement, event, document). |
| canonical_id | TEXT | Canonical id rows were merged into. |
| canonical_name | TEXT | Canonical name. |
| merged_local_ids | TEXT | Provenance: chunk-local ids merged into this row. |
| basis | TEXT | How the row was derived (source structure / rule). |
| confidence | TEXT | Extraction confidence: high | medium | low. |

## officers_by_hierarchy

VIEW: every service record arranged side > department/army > unit hierarchy > person, sorted by rank_grade_order (desc).

Rows: 3001

| column | sqlite type | description |
|---|---|---|
| side_group | TEXT | Side group. |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| department_or_army_id | TEXT | Primary/identifier key. |
| department_or_army | TEXT | Department or army. |
| unit_hierarchy_path | TEXT | Unit hierarchy path. |
| unit_id | TEXT | FK units.unit_id. |
| unit | TEXT | Unit. |
| unit_echelon | TEXT | Unit echelon. |
| unit_text | TEXT | Unit text. |
| person_id | TEXT | FK persons.person_id. |
| name | TEXT | Name. |
| rank | TEXT | Rank as written/normalized (e.g. Brevet Major). |
| brevet | INTEGER | True if brevet rank. |
| rank_grade_order | INTEGER | Numeric grade: -1 civil, 0 enlisted, 1 2nd Lt ... 7 Brig Gen/Flag Officer, 8 Maj Gen, 9 Lt Gen/General-in-Chief. |
| rank_grade_label | TEXT | Label of rank_grade_order. |
| role | TEXT | Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...). |
| branch | TEXT | army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units). |
| date_from | TEXT | ISO date from. |
| date_to | TEXT | ISO date to. |
| highest_rank_in_volume | TEXT | Highest rank in volume. |
| src_pdf_pages | TEXT | Semicolon list of PDF page numbers supporting the row. |

## union_order_of_battle

VIEW: Union (USA) unit tree in depth-first order with commanders and latest strength.

Rows: 184

| column | sqlite type | description |
|---|---|---|
| seq | INTEGER | Sequence number within the view. |
| depth | INTEGER | Depth. |
| indented_designation | TEXT | Indented designation. |
| unit_id | TEXT | FK units.unit_id. |
| designation | TEXT | Designation. |
| echelon | TEXT | army | department | district | post | brigade | regiment | battalion | company | battery | detachment | ship_crew | staff | other. |
| branch | TEXT | army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units). |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| state | TEXT | State postal code. |
| regular_or_militia | TEXT | Regular or militia. |
| parent_unit_id | TEXT | FK units.unit_id of parent organization. |
| hierarchy_path | TEXT | Hierarchy path. |
| commanders | TEXT | Commanders. |
| n_commander_records | INTEGER | Count of commander records. |
| latest_strength_date | TEXT | Latest strength date. |
| latest_aggregate_present | INTEGER | Latest aggregate present. |
| latest_present_for_duty | TEXT | Latest present for duty. |
| n_strength_returns | INTEGER | Count of strength returns. |
| date_first_seen | TEXT | ISO date: first seen. |
| date_last_seen | TEXT | ISO date: last seen. |
| fate | TEXT | Fate. |

## confederate_order_of_battle

VIEW: Confederate and seceded-state (CSA, STATE-XX) unit tree in depth-first order with commanders and latest strength.

Rows: 246

| column | sqlite type | description |
|---|---|---|
| seq | INTEGER | Sequence number within the view. |
| depth | INTEGER | Depth. |
| indented_designation | TEXT | Indented designation. |
| unit_id | TEXT | FK units.unit_id. |
| designation | TEXT | Designation. |
| echelon | TEXT | army | department | district | post | brigade | regiment | battalion | company | battery | detachment | ship_crew | staff | other. |
| branch | TEXT | army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units). |
| side | TEXT | USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN. |
| state | TEXT | State postal code. |
| regular_or_militia | TEXT | Regular or militia. |
| parent_unit_id | TEXT | FK units.unit_id of parent organization. |
| hierarchy_path | TEXT | Hierarchy path. |
| commanders | TEXT | Commanders. |
| n_commander_records | INTEGER | Count of commander records. |
| latest_strength_date | TEXT | Latest strength date. |
| latest_aggregate_present | TEXT | Latest aggregate present. |
| latest_present_for_duty | TEXT | Latest present for duty. |
| n_strength_returns | INTEGER | Count of strength returns. |
| date_first_seen | TEXT | ISO date: first seen. |
| date_last_seen | TEXT | ISO date: last seen. |
| fate | TEXT | Fate. |

## event_timeline

VIEW: events + naval_events in chronological order with representative lat/lon.

Rows: 342

| column | sqlite type | description |
|---|---|---|
| source_table | TEXT | Source table. |
| id | TEXT | Canonical id of the event or naval event. |
| date_start | TEXT | ISO start date. |
| date_end | TEXT | ISO end date (same as start for single-day). |
| duration_days | INTEGER | Duration days. |
| name | TEXT | Name. |
| type | TEXT | Type/category of the row. |
| category | TEXT | Category. |
| parent_event_id | TEXT | FK events.event_id of parent operation/campaign. |
| side_acting | TEXT | Side acting. |
| opp_side | TEXT | Opposing (Confederate/state) side. |
| outcome_side | TEXT | Outcome side. |
| result | TEXT | Result. |
| loc_id | TEXT | FK locations.loc_id. |
| location | TEXT | Location. |
| state | TEXT | State postal code. |
| lat | REAL | Latitude (WGS84). |
| lon | REAL | Longitude (WGS84). |
| chapter | TEXT | Chapter. |
| summary | TEXT | Narrative summary. |
| seq | INTEGER | Sequence number within the view. |

## reports/unresolved_refs.csv

table, row_id, field, local_id (unresolved value), ref_kind (target), reason.
