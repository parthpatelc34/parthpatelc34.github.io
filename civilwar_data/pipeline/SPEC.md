# Civil War dataset — chunk extraction spec (v2, source-agnostic)

Used for every source PDF (Dyer's *Compendium*, *Official Records* volumes, and future sources).
A chunk file is plain text from one PDF. Each PDF page begins with a marker line
`===== <SOURCE> PDF PAGE <n> =====` (a marker ending in `(continued)` means the chunk starts mid-page).
Printed page numbers may also appear in running heads (e.g. `PageN`, `[CHAP. I.`); record them as `printed_page` when present.

## Principles
1. **Extract everything the text states**, for **every side**: Union (USA, U.S. Navy, Revenue service, U.S. civil officials), Confederate (CSA, C.S. Navy), seceded-state forces, Indian nations, civilians. Dyer is Union-centred; still capture every Confederate commander, unit, raid, force size, loss or vessel he names (e.g. "Forrest's attack on Fort Pillow", "Shelby's Raid", "Confederate loss 40 killed"), with `side` set accordingly.
2. **Never invent.** Inferred values get `confidence: "medium"|"low"` and a `notes` reason. Keep text exactly as written in `*_raw` fields; put cleaned values in normalized fields (fix obvious OCR/hyphenation breaks such as "Cass\nville" → "Cassville").
3. **Every row cites its source**: `src: [{"source": "<SOURCE>", "pdf_page": n, "printed_page": n|null}]` and has `confidence`.
4. **One real-world event = one row** within the chunk. A multi-day action (e.g. "Siege of Vicksburg May 18–July 4") is one event with `date_start`/`date_end` and optional `phases`.
5. Dates ISO `YYYY-MM-DD`. Partial dates: fill what is known, set `date_precision` = `day|month|year|approx`, keep `date_raw`. Dyer writes years once per paragraph — carry the year forward from context, and carry month forward in lists like "Cassville July 4. Near Elm Springs July 30".
6. **Scale**: dense lists (regimental service records, troop-assignment tables, event lists) MUST be parsed with code you write (Python, `python3 -I`), then **verified by reading**: check every irregular line, wrapped line, and parse failure by hand, and fix. Do not stop early; cover the whole chunk. Large output is expected.
7. Local ids (`P1`, `U1`, `E1`, `L1`, `C1`, `V1`, `M1`, `S1`) are unique within your file; later stages resolve them across the dataset.

## Output: one JSON file with these top-level arrays (all must exist, may be empty)

```
{
 "chunk": "<chunk id>", "source": "<SOURCE>",
 "sections":   [{local_id, heading_raw, section_type (organization_of_command|troop_assignment_table|commander_index|regimental_index|event_index|state_chronology|battle_losses_table|regimental_history|statistics_table|report|correspondence|order|return|other), pdf_page_start, pdf_page_end, summary}],

 "units": [{local_id, designation_raw, designation_normalized (e.g. "1st Arkansas Cavalry", "Battery E, 1st Illinois Light Artillery", "11th New York Infantry (Ellsworth's Zouaves)"), side, state, number, arm (infantry|cavalry|mounted_infantry|light_artillery|heavy_artillery|artillery|engineers|sharpshooters|pioneers|signal|marines|navy|militia|home_guard|colored_infantry|colored_cavalry|colored_artillery|veteran_reserve|other), regiment_type_detail (e.g. "African Descent", "3 months", "State Militia", "Veteran"), echelon (regiment|battalion|battery|company|independent_company|squadron|detachment|legion|other), parent_unit_raw, nicknames[], organized_place_raw, organized_date, mustered_in_date, mustered_out_date, mustered_out_place_raw, term_of_service, designation_changes[{date, new_designation_raw}], consolidated_with[{date, unit_raw}], fate_raw, losses{officers_killed, enlisted_killed, officers_disease, enlisted_disease, total, raw}, strength_mentions[{date, strength, raw}], src, confidence}],

 "unit_attachments": [{unit_local_id, command_path_raw (e.g. "1st Brigade, 3rd Division, Army of the Frontier, Dept. of Missouri"), brigade, division, corps, army, department, district_or_post, other_command, date_from, date_to, date_precision, basis (regimental_history|troop_table|regimental_index|report), from_command_raw, to_command_raw, src, confidence}],

 "unit_service": [{unit_local_id, seq, date_start, date_end, date_precision, date_raw, text_raw (the exact clause), service_type (battle|engagement|action|skirmish|affair|assault|siege|bombardment|capture|occupation|evacuation|expedition|raid|scout|reconnaissance|demonstration|campaign|operations|pursuit|march|moved|duty|garrison|guard|picket|organizing|mustered|veteranized|furlough|consolidated|mustered_out|other), event_name_normalized, place_raw, location_local_ids[], detachment_raw (e.g. "Cos. H and L", "1st Battalion"), commander_mentioned_raw, event_local_id, movement_local_id, src}],

 "events": [{local_id, name_normalized (e.g. "Battle of Prairie Grove, Ark."), name_variants[], nature_raw (Dyer's word: Battle, Engagement, Action, Combat, Skirmish, Affair, Expedition, Scout, Reconnaissance, Siege, Assault, Bombardment, Capture, Occupation, Evacuation, Raid, Operations, Campaign, Demonstration…), event_type (same vocabulary as unit_service.service_type), category (combat|minor_combat|operation|campaign|naval|occupation|seizure|surrender|other), date_start, date_end, date_precision, date_raw, state, location_local_ids[], campaign_raw, parent_event_local_id, union_units_raw (verbatim troops-engaged text), union_unit_local_ids[], union_commanders[local_id], union_vessels[local_id], opp_side (CSA|STATE-XX|OTHER:<name>), opp_units_raw, opp_unit_local_ids[], opp_commanders[local_id], opp_vessels[local_id], union_strength, opp_strength, union_killed, union_wounded, union_captured_missing, union_aggregate, opp_killed, opp_wounded, opp_captured_missing, opp_aggregate, losses_raw, result, notable_deaths[{person_local_id, name_raw, side, raw}], phases[{date, description, src}], summary, src, confidence}],

 "commands": [{local_id, name_raw, name_normalized (e.g. "3rd Division, XIV Corps, Army of the Cumberland"), command_type (military_division|department|army|wing|corps|division|brigade|district|sub_district|post|defenses|separate_brigade|cavalry_corps|artillery_reserve|other), side, number, parent_raw, parent_local_id, created_date, discontinued_date, boundaries_raw, merged_into_raw, src, confidence}],
 "command_commanders": [{command_local_id, person_local_id, name_raw, rank, date_from, date_to, src}],
 "command_troops": [{command_local_id, unit_local_id, unit_raw, date_in, from_raw, to_raw, date_out, note_raw, src}],

 "persons": [{local_id, name_raw[], name_normalized ("Last, First Middle"), side, branch (army|navy|marines|militia|volunteers|civil|other), ranks_seen[{rank, brevet, date, context}], roles[{role, command_or_unit_raw, date_from, date_to}], fate_raw (killed/mortally wounded/captured…), notes, src, confidence}],

 "locations": [{local_id, name_raw, name_normalized, loc_type (fort|town|city|county|river|creek|ford|ferry|gap|mountain|bridge|station|landing|island|bayou|plantation|church|crossroads|road|camp|state|territory|region|other), county, state (1861 state/territory abbreviation as written, e.g. "Ark.", "Ind. T.", "W. Va."), state_normalized (two-letter or territory code), parent_raw, notes, src}],

 "movements": [{local_id, unit_local_id, person_local_id, vessel_local_id, date_depart, date_arrive, date_precision, from_local_id, to_local_id, via_local_ids[], mode (march|rail|steamer|transport|boat|wagon|other|unknown), purpose_raw, text_raw, src, confidence}],

 "vessels": [{local_id, name_raw, name_normalized, side, service (USN|CSN|US_Army|US_Revenue|merchant|state|other), vessel_type, src}],
 "naval_events": [{local_id, name_normalized, date_start, date_end, vessel_local_ids[], location_local_ids[], action_type, union_losses_raw, opp_losses_raw, linked_event_local_id, summary, src, confidence}],

 "loss_records": [{record_kind (event_losses|unit_total_losses|state_summary|regiments_50_killed|other), event_local_id, unit_local_id, state, date_raw, location_raw, killed, wounded, captured_missing, aggregate, officers_killed, enlisted_killed, disease, other_deaths, raw, src}],

 "statistics": [{table_name, row_label, column_label, value_raw, value_num, unit_of_measure, src}],

 "opposing_forces": [{local_id, name_raw, kind (commander|unit|raid|army|force|guerrilla_band|indian_nation), side, linked_person_local_id, related_event_local_ids[], related_service_refs[{unit_local_id, seq}], raw, src}],

 "documents": [{local_id, doc_type, title_or_heading, date_written, author_raw, recipient_raw, author_side, pdf_page_start, pdf_page_end, printed_page_start, summary}],

 "issues": [{description, pdf_page, kind (ocr_error|ambiguous|conflict_in_text|unreadable|parse_failure|other)}]
}
```

### Source-specific notes
- **Dyer Part I (DYER1)**: commander index (name → commands held), regimental index (unit → successive attachments), organization of each division/department/army/corps/division/brigade with *COMMANDERS* lists and troop tables (`unit | date in | from | to | date out`). Map tables to `commands`, `command_commanders`, `command_troops`, and also emit `unit_attachments` with `basis: "troop_table"` / `"regimental_index"`. Statistical tables → `statistics` (and `loss_records` when they are losses).
- **Dyer Part II (DYER2)**: alphabetical event index (place — nature — date) → `events` with `src`; state chronologies (date | nature | location | troops engaged, Union loss) → `events` with full `union_units_raw`, each unit listed also as a `units` row; battle-loss tables (date, location, K, W, C, A) → `loss_records` linked to events. Campaign lists → events with `category: campaign` and children via `parent_event_local_id`.
- **Dyer Part III (DYER3)**: one regimental history per unit: heading, organization paragraph (→ `units`, `unit_attachments` "Attached to …" spans, basis `regimental_history`), `SERVICE.--` paragraph (→ `unit_service` clause by clause, `events` for each named action, `movements` for "Moved to/March to/thence"), closing losses sentence (→ `units.losses` and `loss_records`).
- **Official Records**: reports/letters → `documents`; actions → `events`; also all of the above where present.

## Rules added after the pilot (v2.1) — these override anything above
- **Extra fields now official**: `notes` (any row); `detachment_raw` on `unit_attachments`, `command_troops`, `unit_service`, `movements`; `rank_unit_raw` and `inferred` (bool) on `command_commanders`; `lifecycle[{date, action (created|discontinued|reorganized|merged|renamed|other), raw}]` and `notes_raw` on `commands`; `event_local_ids[]` on `loss_records` (combined figures covering several events); `union_command_local_ids[]` on `events` (troops given as a command, e.g. "Batteries 2d Corps Army Potomac"); `unit_local_ids[]` on `movements` (one row may move many units); `linked_unit_local_id` on `opposing_forces`; `designation_variants_raw[]` on `units`.
- **Troop-table outcomes**: `command_troops.to_outcome` = `transfer|mustered_out|no_change_to_muster_out|captured|prisoners_of_war|designation_changed|consolidated|reorganized|broken_up|discharged|other`. Mirror captures and fates into `units.fate_raw` / `designation_changes` / `consolidated_with` and a `unit_service` row.
- **Detachments** are NOT separate units: keep the parent unit and put "Cos. H and L", "1st Battn.", "Det." in `detachment_raw`.
- **Mounted service** ("11th Ky. Mtd. Infy") is the same unit as "11th Ky. Infy": put "Mounted" in `regiment_type_detail` and the variant in `designation_variants_raw`. Different numbering systems or arms are different units.
- **Regulars**: `state: "US"`; U.S. Colored Troops `state: "USCT"`; Veteran Reserve Corps `state: "VRC"`; generic Navy participation ("U.S. Navy", "Gunboats") → one unit `designation_normalized: "U.S. Navy (unspecified vessels)"`, `arm: navy`, plus named vessels in `vessels`.
- **Command transfers are not movements.** Emit `movements` only where the text names a place moved from/to ("Moved to X", "March to X", "thence to", "Expedition from X to Y", "Ordered to X"). In Part II emit movements only for expeditions/marches/scouts that name places, using `unit_local_ids[]`.
- **Spans**: "Duty at X till <date>" → `service_type: duty`, `date_end` = date, `date_start` = the end of the previous dated clause (confidence medium) or null. "Duty at X" without a date → dates null, keep order via `seq`.
- **Several dates in one clause** ("Hartsville November 28 and December 7"): split into separate `unit_service` rows (same `text_raw`) when the dates are not continuous; keep one row for a continuous range ("August 9-14").
- **Bare "Place Date"** in a Dyer service list = `service_type: skirmish`, `category: minor_combat`, `nature_raw: null`, confidence medium.
- **Part III and commands**: emit `unit_attachments` (with parsed brigade/division/corps/army/department fields) for every "Attached to … to <date>" span; do NOT create `commands` rows from Part III attachment strings (the resolver builds commands from Part I). Commanders inferred from possessives ("Clayton's Brigade") → `command_commanders` only with `inferred: true`.
- **Lost headings / text gaps**: create a unit `designation_normalized: "Unidentified (probably <best guess>)"`, confidence low, and an `issues` row.
- **State carry-over** for bare place names: only within the same unit history or the same Part II state chronology; otherwise leave `state` null.
- **Conflicting dates across regiments for one event**: event row uses the range most units give; put every variant in `phases` and `notes`.
- **Accidents** (Sultana explosion, ship lost in storm): `event_type: other`, `category: other`, `opp_side: null`.
- **Chunk context**: if a chunk starts mid-section, infer the section/unit from running heads and content (medium confidence); the previous chunk's last heading is given in your prompt when known.
