#!/usr/bin/env python3
"""Generate reports/data_dictionary.md from build_manifest.json + descriptions below."""
import json, sqlite3
BASE = '/Users/parthp/Downloads/OR_S1V1'
man = json.load(open(BASE + '/work/build/build_manifest.json'))
con = sqlite3.connect(BASE + '/OR_S1V1.sqlite')
TD = {
 'documents': 'Every document (report, letter, telegram, order, return, proclamation...) printed in OR Series I Vol. 1, de-duplicated across chunk overlaps.',
 'persons': 'Canonical persons (Union, Confederate, state, civilian, Native nations) after cross-chunk entity resolution.',
 'person_service': 'Every rank/position held by a person as reported in the text (one row per rank/role/unit observation), with numeric rank grade.',
 'defections': 'Officers/officials who resigned U.S. service or changed sides, with dates and new positions.',
 'assignments': 'Person-to-unit assignments (commanding, staff, adjutant, surgeon, etc.) consolidated from all chunks.',
 'units': 'Canonical military/civil organizations (armies, departments, districts, posts, regiments, companies, batteries, detachments, state forces) with parent hierarchy.',
 'unit_commanders': 'Commanders of units over time.',
 'strength_returns': 'Strength figures from returns, tables and narrative (officers, enlisted, present for duty, aggregate, guns).',
 'locations': 'Canonical places with geocodes (Nominatim/curated), 1861 and modern state, parent location.',
 'events': 'Military events (operations, bombardments, seizures, surrenders, skirmishes, etc.). Multi-day actions are ONE row with date_start/date_end; operations are parents of child events via parent_event_id.',
 'event_phases': 'Day-by-day / step-by-step phases inside a (multi-day) event.',
 'event_participants': 'Persons and units participating in events, with side, role and strength.',
 'materiel': 'Guns, small arms, ammunition, stores, specie, vessels etc. captured, lost, surrendered or transferred.',
 'named_casualties': 'Individually named killed, wounded, captured or accident casualties.',
 'negotiations': 'Demands, ultimatums, truces, commissions, surrender terms and diplomatic correspondence.',
 'orders': 'General/special orders and directives with issuer, recipient and execution status.',
 'movements': 'Movements of units, persons, detachments and vessels with geocoded origin/destination and distances.',
 'unit_station_timeline': 'Derived chronological sequence of stations (locations) for each unit, built from movements and returns.',
 'vessels': 'Ships and vessels (USN, Revenue, Army-chartered, merchant, state navies, CSA).',
 'naval_events': 'Naval/maritime actions: firing on vessels, seizures, landings, reliefs, blockade, scuttling.',
 'vessel_movements': 'Voyages of vessels with cargo/troops carried.',
 'naval_facilities': 'Actions affecting navy yards, lighthouses, lightships, buoys, obstructions, wharves.',
 'conflicts': 'Cross-check conflicts between double-extraction passes / chunks and how each was resolved.',
 'merge_log': 'Combined entity-resolution log: which chunk-local ids were merged into each canonical id and why.',
 'officers_by_hierarchy': 'VIEW: every service record arranged side > department/army > unit hierarchy > person, sorted by rank_grade_order (desc).',
 'union_order_of_battle': 'VIEW: Union (USA) unit tree in depth-first order with commanders and latest strength.',
 'confederate_order_of_battle': 'VIEW: Confederate and seceded-state (CSA, STATE-XX) unit tree in depth-first order with commanders and latest strength.',
 'event_timeline': 'VIEW: events + naval_events in chronological order with representative lat/lon.',
}
CD = {
 'src_pdf_pages': 'Semicolon list of PDF page numbers supporting the row.', 'src_or_pages': 'Semicolon list of printed OR page numbers supporting the row.',
 'src_doc_ids': 'Semicolon list of canonical document ids (documents.doc_id) cited as sources.', 'src_note': 'Free-text source note when a structured citation was not available.',
 'confidence': 'Extraction confidence: high | medium | low.', 'verification': 'Double-extraction status: both = found by both passes; A/B = single pass verified against text.',
 'side': 'USA | CSA | STATE-XX (seceded state before CSA control) | CIVILIAN | OTHER:<name> | UNKNOWN.', 'notes': 'Free-text notes (may cite chunk-local ids as provenance).',
 'local_ids': 'Provenance: chunk-local ids (cNN-Xn) merged into this row.', 'merged_local_ids': 'Provenance: chunk-local ids merged into this row.',
 'member_local_ids': 'Provenance: chunk-local unit ids merged into this unit.', 'local_id': 'Provenance: chunk-local id of the source record.',
 'local_unit': 'Provenance: chunk-local unit id of the source record.', 'doc_local_id': 'Provenance: chunk-local document id.', 'chunk': 'Source chunk (cNN) the row was extracted from.',
 'chunks': 'Chunks in which the entity appears.', 'source_chunks': 'Chunks reporting the event.', 'source_count': 'Number of chunk-level records merged.',
 'date_precision': 'day | month | approx.', 'date_start': 'ISO start date.', 'date_end': 'ISO end date (same as start for single-day).', 'date_from': 'ISO date from.', 'date_to': 'ISO date to.',
 'date': 'ISO date.', 'lat': 'Latitude (WGS84).', 'lon': 'Longitude (WGS84).', 'name_normalized': 'Standardized name.', 'name_variants': 'Semicolon list of spellings seen.',
 'variants': 'Semicolon list of spellings/designations seen.', 'person_id': 'FK persons.person_id.', 'unit_id': 'FK units.unit_id.', 'loc_id': 'FK locations.loc_id.',
 'event_id': 'FK events.event_id.', 'vessel_id': 'FK vessels.vessel_id.', 'doc_id': 'FK documents.doc_id.', 'rank': 'Rank as written/normalized (e.g. Brevet Major).',
 'rank_grade_order': 'Numeric grade: -1 civil, 0 enlisted, 1 2nd Lt ... 7 Brig Gen/Flag Officer, 8 Maj Gen, 9 Lt Gen/General-in-Chief.', 'rank_grade_label': 'Label of rank_grade_order.',
 'brevet': 'True if brevet rank.', 'role': 'Role (commanding, adjutant, engineer, quartermaster, commissary, surgeon, aide, staff, governor, commissioner, ...).',
 'branch': 'army | navy | marines | revenue | militia | volunteers | civil | other (persons); infantry|artillery|cavalry|... (units).', 'state': 'State postal code.',
 'summary': 'Narrative summary.', 'basis': 'How the row was derived (source structure / rule).', 'type': 'Type/category of the row.', 'name': 'Name.',
 'seq': 'Sequence number within the view.', 'id': 'Canonical id of the event or naval event.', 'title': 'Title.', 'description': 'Description.', 'outcome': 'Outcome.',
 'guns': 'Number of guns.', 'strength': 'Strength reported.', 'casualties': 'Casualties reported.', 'qa_flags': 'Automated QA flags (e.g. arrive_before_depart, departure_from_unexpected_location, implausible_speed).',
 'rationale': 'Reason for the resolution/merge.', 'resolution': 'Value chosen.', 'value_a': 'Value from source A.', 'value_b': 'Value from source B.', 'source_a': 'Provenance of value A.', 'source_b': 'Provenance of value B.',
 'entity_type': 'Entity type (person, unit, location, vessel, naval_event, vessel_movement, event, document).', 'entity_id': 'Canonical id of the entity.', 'field': 'Field in conflict.',
 'canonical_id': 'Canonical id rows were merged into.', 'canonical_name': 'Canonical name.', 'echelon': 'army | department | district | post | brigade | regiment | battalion | company | battery | detachment | ship_crew | staff | other.',
 'parent_unit_id': 'FK units.unit_id of parent organization.', 'parent_loc_id': 'FK locations.loc_id of containing place.', 'parent_event_id': 'FK events.event_id of parent operation/campaign.',
}
def desc(t, c):
    if c in CD: return CD[c]
    if c.endswith('_ids'): return f'Semicolon list of canonical ids ({c[:-4].replace("_", " ")}); also normalized in junction table {t}__{c}.'
    if c.endswith('_person_id'): return f'FK persons.person_id ({c[:-10].replace("_", " ")}).'
    if c.endswith('_loc_id'): return f'FK locations.loc_id ({c[:-7].replace("_", " ")}).'
    if c.endswith('_doc_id'): return f'FK documents.doc_id ({c[:-7].replace("_", " ")}).'
    if c.endswith('_unit_id'): return 'FK units.unit_id.'
    if c.endswith('_vessel_id'): return 'FK vessels.vessel_id.'
    if c.endswith('_raw'): return 'Verbatim text from the volume.'
    if c.endswith('_id'): return 'Primary/identifier key.'
    if c.startswith('usa_'): return f'Union {c[4:].replace("_", " ")}.'
    if c.startswith('opp_'): return f'Opposing (Confederate/state) {c[4:].replace("_", " ")}.'
    if c.startswith('date_'): return f'ISO date: {c[5:].replace("_", " ")}.'
    if c.startswith('n_'): return f'Count of {c[2:].replace("_", " ")}.'
    if c.endswith('_km'): return 'Distance in kilometres (great-circle / route).'
    return c.replace('_', ' ').capitalize() + '.'
out = ['# OR Series I, Volume 1 — Data dictionary', '',
       'Files: `csv/<table>.csv` (UTF-8, ISO dates, lists semicolon-separated), `OR_S1V1.sqlite` (same tables, PK/FK constraints; multi-valued id lists also as junction tables `<table>__<col>`), `OR_S1V1.xlsx` (one sheet per table).', '',
       'ID prefixes: PER persons, UNT units, LOC locations, EVT events, DOC documents, SHP vessels, NEV naval events, MOV movements, NEG negotiations, MAT materiel. Chunk-local ids (`cNN-Xn`) appear only in provenance columns and free text.',
       'Unresolvable references are listed in `reports/unresolved_refs.csv` and nulled in FK columns.', '']
for t, cols in man['columns'].items():
    out += [f'## {t}', '', TD.get(t, ''), '', f'Rows: {man["counts"][t]}', '', '| column | sqlite type | description |', '|---|---|---|']
    types = {r[1]: r[2] for r in con.execute(f'PRAGMA table_info("{t}")')}
    for c in cols: out.append(f'| {c} | {types.get(c, "")} | {desc(t, c)} |')
    out.append('')
out += ['## reports/unresolved_refs.csv', '', 'table, row_id, field, local_id (unresolved value), ref_kind (target), reason.', '']
open(BASE + '/reports/data_dictionary.md', 'w', encoding='utf-8').write('\n'.join(out)); print('ok')
