# Data dictionary: Civil War master dataset (Dyer's Compendium)

All tables are UTF-8 CSV, and the same tables are in `dyer.sqlite`.

- **IDs:** canonical IDs are a letter plus a 10-hex hash: `U` unit, `E` event, `L` location, `P` person, `C` command, `V` vessel, `O` opposing force, `M` movement, `N` naval event.
- **`sources`:** `SRC:p<pdf page>` entries separated by `;`. SRC is one of `DYER1`/`DYER2`/`DYER3` = Parts I/II/III (see `sources.csv`).
- **Dates:** ISO, at the precision given.

| table | one row per | key columns |
|---|---|---|
| **units** | Union regiment, battalion, battery, company (and named Confederate units where a source gives them) | `unit_id`, `designation`, `side`, `state` (US = Regulars, blank = USCT/national), `number`, `arm`, `echelon`, `type_detail`, `nicknames`, `organized_place/date`, `mustered_in`, `mustered_out`, `mustered_out_place`, `term`, `fate`, `designation_changes`, `consolidated_with`, `losses` (JSON from Part I/III loss statements), `strength`, `variants` (every spelling seen) |
| **unit_service** | entry in a unit's service record ("Battle of Gettysburg July 1-3", "Duty at Alexandria till March") | `unit_id`, `seq`, `date_start`, `date_end`, `date_precision`, `service_type` (battle, skirmish, march, duty, garrison, moved, siege, expedition, mustered_out…), `text`, `event_id`, `location_ids`, `detachment`, `commander_mentioned`, `chunk` |
| **unit_attachments** | period of a unit's assignment to a brigade / division / corps / army / department / post | `unit_id`, `brigade`, `division`, `corps`, `army`, `department`, `district_or_post`, `other_command`, `command_path_raw`, `date_from`, `date_to`, `basis`, `part` (DYER1 index vs DYER3 history), `detachment` |
| **events** | battle, engagement, action, skirmish, siege, expedition, scout, raid, campaign… (multi-day = one row) | `event_id`, `name`, `event_type` (battle, engagement, action, skirmish, siege, expedition, ...; `unspecified` = a Part III item the source names by place only, with no type word), `category`, `date_start`, `date_end` (most common dates across all records), `state`, `locations`, `campaign`, `result`, `union_killed/wounded/captured_missing/aggregate`, `opp_*`, `union_strength`, `opp_strength`, `union_units_raw` (troops engaged as listed), `opp_units_raw`, `union_commanders`, `opp_commanders`, `losses_raw`, `summary`, `name_variants`, `n_records` (source records merged), `parts`, `event_class` (combat / operation / movement / campaign / administrative), `class_confidence`, `class_basis`, `campaign_hint`, `campaign_id`, `state_inferred` (how `state` was obtained: `''` printed with the name or curated, `name` from a state token in the name, `location` from the linked locations, `context` from the records' surroundings or a merged record) |
| **event_participants** | (event, unit) link | `event_id`, `unit_id`, `side`, `detachment`, `basis` (which part and record type attest it), `corroboration` (II, III, II+III) |
| **commands** | army, department, district, corps, division, brigade | `command_id`, `name`, `command_type`, `side`, `number`, `parent_raw`, `created`, `discontinued`, `boundaries`, `merged_into`, `lifecycle` |
| **command_commanders** | command held by a person for a period | `command_id`, `person_id`, `name_raw`, `rank`, `date_from`, `date_to`, `inferred` |
| **command_troops** | unit in a command's roster (Part I organization lists) | `command_id`, `unit_id`, `unit_raw`, `date_in`, `date_out`, `to_outcome`, `detachment` |
| **persons** | commander named | `person_id`, `name`, `side`, `branch`, `ranks`, `roles`, `fate`, `variants` |
| **locations** | place | `location_id`, `name`, `state`, `county`, `loc_type`, `state_inferred` (False, True = only state seen for the name, from_events), `mentions`, `variants`, `lat`, `lon`, `geocode_method` (nominatim / not_found / no_state / pending), `geocode_confidence`, `geocode_query` |
| **movements** | explicit move between named places | `movement_id`, `unit_ids`, `vessel_id`, `date_depart`, `date_arrive`, `from_location_id`, `to_location_id`, `via_location_ids`, `mode`, `purpose` (`transfer_table` = a Part I corps transfer-table line, from/to are commands), `text` |
| **loss_records** | loss figure (event totals in Part II; regimental totals in Parts I/III; state tables) | `record_kind`, `event_id`, `unit_id`, `state`, `killed`, `wounded`, `captured_missing`, `aggregate`, `officers_killed`, `enlisted_killed`, `disease`, `other_deaths`, `died_as_prisoners`, `accident` (state table: killed + disease + prisoners + accident + other causes = aggregate), `raw`, `flag` (`sum_mismatch`, `editor_actual_total` = Dyer's '[Actual total--Ed.]' figure is the one stored), `row_id` |
| **statistics** | cell of a statistical table in Part I | `table_name`, `row_label`, `column_label`, `value_raw`, `value_num`, `unit_of_measure` |
| **opposing_forces** | Confederate / Indian / state force named against the Union | `opp_force_id`, `name`, `kind` (unit, commander, generic), `side`, `event_ids`, `mentions` |
| **vessels**, **naval_events** | ship named; naval action or cooperation | `vessel_id`, `name`, `side`, `service`, `vessel_type` / `naval_event_id`, `name`, `date_start`, `vessel_ids`, `location_ids`, `action_type`, `event_id`, `summary` |
| **citations** | (record, source page) | `table_name`, `record_id`, `source_id`, `pdf_page` |
| **crosswalk** | chunk-local id → canonical id | `local_id`, `canonical_id`, `table` |
| **xcheck_attachment_disagreements** | unit-month where Part I and Part III give different corps | `unit_id`, `unit`, `month`, `part1_corps`, `part3_corps` |
| **spot_check** | record checked against the page by an independent agent | `kind`, `claim`, `cited`, `verdict`, `field_errors`, `evidence` |
| **conflicts**, **issues** | A/B disagreements the reconciler resolved; extractor notes on unclear text | `chunk`, JSON |
| **id_changes** | (after an append) canonical id that merged or split | `table_name`, `old_id`, `new_id`, `local_rows` |
| **sources** | source volume | `source_id`, `title`, `part`, `pdf_pages`, `side_coverage` |

## Classes, campaigns and merges

| Table | What | Key columns |
|---|---|---|
| **campaigns** | 112 named campaigns (Dyer's campaign entries plus standard names) | `campaign_id`, `name`, `theater`, `kind`, `start`, `end`, `states`, `parent_id`, `aliases`, `n_events`, `n_combat`, `n_units`, `record_event_ids` |
| **campaign_events** | event → campaign | `campaign_id`, `event_id`, `role` (event class or `campaign_record`), `basis` (`hint` = named in the record; `units+dates` = most units in the campaign at that date; `curated`) |
| **campaign_units** | units that served in each campaign | `campaign_id`, `unit_id` |
| **dropped_events** | rows the classifiers judged not to be events (headings, notes) | as events |

Curation files in `civilwar_data/curation/`: `event_classes.csv` (agent classifications), `campaigns.json`, and `event_merges.csv` (agent-reviewed duplicate merges, applied by `classify.py`).

Cleanup curation applied by `pipeline/clean.py` (all optional, `<id>,field,value,reason` unless noted): `event_fixes.csv`, `location_fixes.csv`, `unit_merges.csv` / `person_merges.csv` / `command_merges.csv` / `vessel_merges.csv` / `opp_merges.csv` (`x_id,into_x_id,reason`), `naval_fixes.csv`, `service_fixes.csv` (by `unit_service.row_id`; fields `event_id`, `date_start`, `date_end`, `location_ids`, `drop`), `loss_fixes.csv` (by `loss_records.row_id`), `cc_fixes.csv`, and from round 5 `unit_fixes.csv` (fields `designation`, `state`, `arm`, `number`, `type_detail`, `drop`) and `event_splits.csv` (`event_id,into_event_ids,reason`: a composite event is dropped and its unit links copied to the listed events). Round 8 adds `event_fixes.csv` field `union_units_raw` (replaces the raw Union-units text, `''` clears it), `participant_fixes.csv` (`event_id,unit_id,field,value,reason`; key `event_id,unit_id,field`; field `drop`=1 removes the event_participants link, field `event_id` moves it to another event; event ids followed through merges, unit ids through unit merges) and `attachment_fixes.csv` (`unit_id,command_path_raw,date_from,date_to,field,value,reason`; the first four columns are the unit_attachments row's final values and, with `field`, the key; field `drop`=1 or any unit_attachments column except `unit_id`/`sources`/`chunk`; rows sharing a key are applied in file order, so a fix that changes `command_path_raw` goes last). Both are applied at the end of clean.py, after every merge and dedupe. See PIPELINE.md step 5d.

## Additions from cleanup rounds 6–7

- **loss_records.flags** may include `sub_period`: the record covers only part of a unit's service (for example one campaign), so it should not be summed with the unit's total.
- **row_id suffixes:** unit_service row_ids are `sha1(unit_id|chunk|date_raw|text)[:12]`. When two rows hash the same, later ones get `-2`, `-3`, … so every row_id is unique.
- **curation/record_splits.csv** (`local_id,table,new_key,reason`): read by resolve.py. It pulls a chunk-local unit or event record out of the canonical entity it was wrongly merged into. `new_key` is a unit designation, or `Name, St. | YYYY-MM-DD` for events. Curated rows that pointed at the split part must be re-targeted to its new id.
