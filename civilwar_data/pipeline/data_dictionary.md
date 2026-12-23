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

## Additions from cleanup round 8u

- **unit_fixes.csv** accepts any `units` column except `unit_id`, `sources`, `chunks` (e.g. `term`, `organized_place`, `organized_date`, `mustered_in`, `mustered_out`, `mustered_out_place`, `fate`, `side`, `echelon`), plus `drop`. Aliases: `organized` → `organized_date`, `muster_out_date` / `mustered_out_date` → `mustered_out`, `mustered_in_date` → `mustered_in`, `branch` → `arm`. Date columns take ISO `18YY[-MM[-DD]]` or `''`; JSON columns must parse. A curated `fate` / `mustered_out` is not replaced by the Part III muster-out rule (R6e).
- **service_fixes.csv** field `unit_id` (canonical unit id; merged ids are followed) moves the service row to another unit after merges and splits. event_participants is kept consistent: the new unit gets the `(event, unit)` link if missing (`basis` = `curated_move`), and the old unit's link is removed only when no other service row of that unit points at the event. A `loss_fixes` `unit_id` change also adds the missing link but never removes one.
- **loss_fixes.csv** `row_id` may be written `raw|<raw text>` (the loss row's `raw`, trimmed) instead of the hash. Use it when a record_split changes the row's unit, which changes the hash-based row_id.
- **Part I / Part III organizing and muster-out twins:** a Part I-only `unit_service` row of type `organizing` / `organized` / `mustered_in` / `mustered_out` / `muster_out` folds into the unit's single Part III row of the same type with the same `date_start` (or, when a date is missing, the same normalized text). Sources are merged and the Part III text is kept (log `R8u.unit_service.org_mo_twin_folded`).
- **units.term, organized_*, mustered_*** come from resolve.py (first non-empty value among the unit's local records). After a `record_splits` row, the next resolve.py run fills them from the remaining records only.

## Structure tables (`<master>/structure/`, built by `structure.py`; design in `STRUCTURE_DESIGN.md`)

Ids: commands keep their legacy `C…` id and units their `U…` id as `node_id`; other new nodes are `N…` (sha1 of a source key, `structure_common.node_id_for_key`). Duplicate command rows of one formation are not merged: `org_node.rep_node_id` names the representative, so map through it when grouping. Edge ids `G…`, assignment ids `A…`, conflict ids `X…`/`I…`, mention ids `R…`; persons keep master `person_id` (OR-only persons `P…`). Dates are ISO `YYYY[-MM[-DD]]`; in `org_edge` `valid_to` is the boundary month (out at M and in at M is a transfer, not an overlap).

- **org_node** — one row per command, unit (all master units) and CSA/OR node: `kind` (command/unit), `echelon`, `side`, `number`, `canonical_name`, `short_name`, `valid_from`/`valid_to` (`validity_basis`: lifecycle, derived from troop/commander rows, unit_muster), `legacy_command_id`, `legacy_unit_id`, `rep_node_id`, `origin` (army/csa/units).
- **org_node_name** — official, abbreviated and "Formerly" names per node.
- **org_edge** — child→parent with `valid_from`/`valid_to`, `precision`, `basis` (part1_header, part1_troop_line, troop_table, part3_history, part1_index, OR), `confidence`, `detachment`, `origin` (army = P1 headers + command_troops; attach = P3 edges proposed from unit_attachments only where Part I has no edge; csa = OR vol. 1). Edges violating echelon order or closing a cycle are removed to `integration_conflicts.csv`.
- **org_edge_conflict** — curation queue: unresolved `parent_raw` strings, overlapping Part I memberships (`overlap_*`), unit_attachments that disagree with Part I (`priority_part1_over_*`: Part I kept), Part I vs Part III corps disagreements.
- **org_lineage** — `from_node`→`to_node` on `date`, `lineage_type` redesignated (≥60% of a brigade's units share the To target, or a "Formerly" header) or dispersed; `n_units`, `share`, `raw`.
- **lineage_troop_lines** — each Part I troop line with its From/To text and resolved command.
- **attach_resolved** — each unit_attachments row with `status` (resolved, path_unresolved, ambiguous_*, corps_unparsed, not_corps_rooted…), resolved `node_id`/`depth`, and `reconcile` vs Part I (confirms, confirms_ancestor, confirms_signature, disagrees_part1, new, detachment_skip).
- **person_all / person_alias_all** — Union (master) plus OR-only Confederate persons; aliases are raw, initials, full, ocr_variant.
- **command_assignment_all** — person→node tenures (`role` commanding/temporary, `rank_raw`/`rank_norm`/`rank_kind`, `inferred`, `conflict_flag`); **succession** orders a node's dated assignments; **rank_held** ranks by date.
- **event** — events plus unified campaigns with `level` (campaign, operation, battle, engagement, skirmish, garrison_action); **event_part_of** (child, parent, `relation`, `basis`, `confidence` high/medium/low/curated: only high/curated drive aggregation).
- **event_participation_all** — unit/node in event with `role`, `echelon_at_event_node_id` (the unit's brigade on the event date), `basis`.
- **event_casualties** (event totals with `inclusive_of_children`, plus unit rows) and **event_casualty_rollup** (per event and side, `basis` own_total / children_sum — never adds a total to its children).
- **csa_*** — OR vol. 1 Confederate order of battle, bands, Indian nations, opposing units; **opposing_ref** — each Dyer opposing-force mention with `status` resolved/raw/ambiguous.
- **naval_org, vessel, vessel_name, vessel_assignment, vessel_command, naval_participation** — navy (squadron seed list is curated, not from the sources).
- **\*_conflicts.csv** — per-part review queues; **validation.json** — V1–V14 results, row counts and queue sizes.
