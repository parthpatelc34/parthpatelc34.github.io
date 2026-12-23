# STRUCTURE_DESIGN — a structural data model for Dyer (1908) and OR vol. 1

Status: proposal. No existing data or scripts were changed. All numbers come from `master/csv` (loaded into SQLite for analysis) and from `OR_S1V1.sqlite`. The analysis DB is at `/private/tmp/claude-501/s/106972701857/scratchpad/structure/d.db`.

---

## 0. What the data holds today, and what it cannot express

| Table | Rows | Structural content | Gap |
|---|---|---|---|
| commands | 4,565 (all `side=USA`) | 2,621 brigades, 720 divisions, 90 corps, 27 armies, 70 departments, 254 districts, 513 `other` | **No parent foreign key.** There is only `parent_raw` text (4,438 rows). It matches another command's `name` exactly in just **2,463** rows. `created` is set on 326 rows, `discontinued` on 231, `merged_into` on 83, and a non-empty `lifecycle` on 630. Lineage ("Formerly 30-Brig. 9-Div. 3-Corps Ohio") survives only in free-text `notes` (39 rows). |
| command_troops | 14,825 | unit→command membership; `date_in` set on 14,813 rows and `date_out` on 14,768, at month precision (`YYYY-MM`) | `to_outcome` is captured (12,945 `transfer`), but the **"From X" and "To Y" commands printed on each line are dropped**, although they are the lineage edges. 2,307 of 4,565 commands (51%) have no troop rows, mostly divisions, corps and armies, which hold brigades rather than regiments. **1,196** pairs show one non-detachment unit in two commands during overlapping months. |
| command_commanders | 10,475 | person→command | `rank` set on 6,603 rows, `date_from` on 6,828 (5,756 at day precision). 1,118 rows are `inferred`. **1,219** (command, person) pairs are duplicated. 56 pairs of day-precise tenures overlap by more than 7 days, and some of these are OCR damage: e.g. "C. W: Sterl" 1864-01-13..1865-02-02 on 1st Brig/3rd Div/XXIII Corps overlaps Reilly and Doolittle. Brief overlaps such as Schurz commanding XI Corps on 1863-07-01 inside Howard's tenure are real acting commands, and the data cannot tell them apart. |
| unit_attachments | 40,244, covering 2,750 units | regiment→(brigade, division, corps, army, department) per month window; dates on 38,908 rows | **Every echelon is a string, with no command_id.** There are 860 distinct brigade strings, 602 division strings and 298 corps strings, and brigade values are relative ("2nd Brigade") with no qualifier. 1,420 of 4,170 units have no attachment rows. 341 rows in `xcheck_attachment_disagreements` show Part I and Part III disagreeing about a unit's corps in a given month. |
| persons | 2,263 (2,140 USA, 118 CSA) | name, variants, roles JSON | `ranks` is empty on all 2,263 rows. 335 USA surnames are shared by several person rows; most are distinct people (A.J. vs A.T. Smith), but there is no dedupe evidence model. |
| events | 14,937 | `category`: 67 campaign, 3,464 operation, 2,394 combat, 8,488 minor_combat | Hierarchy is flat. Campaigns exist twice, as 67 `category=campaign` events and in `campaigns.csv` (117 rows). Only 6 campaigns have a `parent_id`. Same-state day-long combats that fall inside a multi-day combat: **2,077** candidate pairs. No phase or day level. |
| campaign_events | 4,661 | campaign→event, with `role` (3,852 combat, 487 operation…) | No event belongs to more than one campaign, which is suspicious for overlapping operations, and roles are attached to campaign membership, not to participation. |
| event_participants | 73,117 | unit→event, side, detachment (5,387) | There is no participation role (engaged, reserve, garrison) and no command echelon (was the unit there as part of XIV Corps?). 1,702 combat or minor_combat events have no participants. |
| unit_service | 115,081 | itinerary rows; `event_id` set on 74,331 | Well linked: only 17 linked rows lack a matching participant row. `commander_mentioned` is free text (5,525 rows). |
| loss_records | 4,937 | 2,065 `event_losses` (2,063 linked), 1,827 unit totals | Losses sit at whatever event Dyer printed them under. Nothing stops a campaign total and its battles from being summed together. |
| vessels | 308 (286 USA, 20 CSA) | name, side, `vessel_type` (151 gunboat, 29 blank) | No guns, tonnage, commanders, squadron or dates. No squadron or flotilla entity exists at all. |
| naval_events | 222 | all linked to `events` | Vessels are a `;` list. No role per vessel and no opposing vessels. |
| opposing_forces | 390 | 125 `commander`, 122 `force`, 45 guerrilla bands, 34 Indian nations, 15 `unit`, 14 `army` | Surname-only strings: "Johnston" (65 events) merges J.E. and A.S. Johnston, and "Jackson" (24) merges T.J. Jackson, W.H. Jackson and others. Only 352 events have `opp_units_raw`, and `opp_aggregate` is never filled. |
| units | 4,170 | 6 CSA | Effectively Union-only. |

OR vol. 1 (`OR_S1V1.sqlite`) already contains a **parented Confederate order of battle**: 246 rows, 235 with `parent_unit_id`. It also has 522 commander records on CSA or state units, 242 links from events to opposing commanders, 149 vessels with 40 commander links, 103 naval events and 587 `event_phases`. It covers 1860–61 only.

### Source structure we are not exploiting (DYER1 p.1223–1224, Army of the Cumberland)
```
Right Wing, Fourteenth Army Corps---Army of the Cumberland
COMMANDER.  A. McD. McCook  Major General Oct. 24, 1862, to Jan. 9, 1863.
1st DIVISION (Formerly 9-Div. 3-Corps Ohio).-COMMANDERS.
R. B. Mitchell Brigadier General Oct. 24, 1862, to Nov. 5, 1862.
1st BRIGADE (Formerly 30-Brig. 9-Div. 3-Corps Ohio).-
59th Illinois Infy  Nov., 1862  From 30-Brig. 9-Div. 3-Corps Ohio  To 1-Brig. 1-Div. 20-Corps Cumb'd Jan., 1863
```
Each troop line carries a **from-edge and a to-edge** between commands. The page header encodes the department lifecycle: "designations were changed into 14th, 20th and 21st Army Corps Jan. 9, 1863". This is enough to build a lineage graph. Part II (DYER2 p.455–456) lists units for "Battle of Chickamauga" by state, and the site has them as 195 participant rows. Dyer does not say which brigade each unit fought in, but that can be derived by joining on the date.

---

## 1. Army structure: a time-versioned hierarchy

### 1.1 Identity
- **`org_node`**: one row per *formation identity*, i.e. a command or unit that persists across renamings. Example: "Right Wing, XIV Corps" → "XIV Corps" (designated 1863-01-09) is a **new node** linked by a `succeeds` edge, because Dyer treats it as a re-designation with new numbering. "1st Brig, 1st Div, Right Wing" and "1st Brig, 1st Div, XX Corps" are also distinct nodes, connected by a lineage edge.
- Rule: a new node is created when the *number or echelon path* changes. The same node is kept when only the *parent* changes (a brigade transferred intact keeps its node, and its parent edge changes). Dyer marks intact transfers with "Formerly …" plus most troop lines sharing the same From/To pair. That gives a measurable heuristic: if ≥ 60% of a brigade's units have the same `to` target in the same month, the transfer is intact (`lineage_type=redesignated`). Otherwise the node is `discontinued` and units are `dispersed`.
- `org_node.kind ∈ {command, unit}`. Regiments, batteries and companies become nodes too (they come from `units`), so the tree is uniform.

### 1.2 Tables
```
org_node(node_id PK, kind, echelon[military_division|department|army|wing|corps|division|brigade|
         regiment|battalion|battery|company|district|post|...], side, number, canonical_name,
         short_name, valid_from, valid_to, date_precision, legacy_command_id, legacy_unit_id,
         theater, sources)
org_node_name(node_id, name, name_kind[official|abbrev|informal|"Formerly"], valid_from, valid_to, sources)
org_edge(edge_id PK, child_id, parent_id, valid_from, valid_to, precision,
         basis[part1_header|part1_troop_line|part3_history|part1_index|troop_table|OR|curated],
         confidence, detachment, sources, superseded_by)
org_lineage(from_node, to_node, date, lineage_type[redesignated|merged|split|consolidated|
            discontinued|dispersed], raw, sources)
org_edge_conflict(conflict_id, child_id, month, candidate_parents JSON, chosen_parent, rule, curator_note)
```
`org_edge` replaces both `command_troops` and the string paths in `unit_attachments`, and gains command→command edges that do not exist today.

### 1.3 Derivation
1. **Command→command edges from Part I headers.** Re-parse `parent_raw` with an echelon grammar. Tokens are ordinal plus echelon in long form ("Second, Ninth, Tennessee"), in abbreviated form ("2-Div. 16-Corps"), or a named HQ. Resolve against an index keyed by `(side, echelon, number, parent-chain signature)`, not by the full name. Today only 2,463 of 4,438 parent strings resolve by exact name. Target ≥ 95%, with the rest sent to curation.
2. **Validity of a command node.** Use `created`/`discontinued`/`lifecycle` where present (≈ 630 rows). Otherwise take min(`date_in`) to max(`date_out`) over its troop and commander rows (inferred, `precision=month`, `basis=derived`).
3. **Unit→command edges.** Each `command_troops` row becomes an edge (month precision, as today). **Re-extract the From/To columns** (see §6.3) into `org_lineage` and into "previous parent" evidence.
4. **unit_attachments as corroborating evidence.** Resolve each string path to a node. The path is relative ("2nd Brigade" + "2nd Division" + "XIV Corps"), so resolve top-down: corps node on the date, then a child division numbered 2 valid on the date, then a child brigade numbered 2. Every resolved row either confirms a Part I edge (raising confidence) or proposes a new edge for units with no command_troops row (1,420 units have no attachments at all, and some have only Part III data).
5. **Reconciliation priority:** curated, then Part I troop line, then Part I header, then troop_table, then Part III history, then Part I index, then OR. Within a month, if two non-detachment edges overlap for the same child, keep the higher-priority one and log the other to `org_edge_conflict`. The 1,196 overlapping pairs today, plus the 341 Part I/III disagreements, form the initial conflict queue. One-month overlaps at transfer boundaries (out in month M, in at M) are not conflicts, so close the old edge at M and open the new one at M with `precision=month`.

### 1.4 Questions it answers
- **Order of battle on date D:** walk `org_edge` where `valid_from ≤ D < valid_to` from an army root, and join `command_assignment` for commanders on D.
- **A brigade's composition over time:** a Gantt chart of child edges.
- **Lineage:** "where did 1st Brig/1st Div/XX Corps come from?" follows `org_lineage` back to 30th Brig/9th Div/III Corps, Army of the Ohio.
- **A regiment's chain of command over its whole service.**
- **Event OOB:** units in event E mapped to their brigade, division and corps on E's date (§3.4).

---

## 2. Command structure (commanders)
```
person(person_id, side, surname, given, initials, suffix, display_name, birth, death,
       wikidata_qid, branch, sources)
person_alias(person_id, alias, alias_kind[raw|initials|full|ocr_variant], sources)
command_assignment(assign_id, person_id, node_id, role[commanding|temporary|acting|chief_of_staff|
       chief_of_artillery], rank_raw, rank_norm, rank_kind[regular|volunteer|brevet|state],
       valid_from, valid_to, precision, inferred, sources, conflict_flag)
rank_held(person_id, rank_norm, rank_kind, date_from, sources)   -- derived from assignment rank_raw
succession(node_id, seq, assign_id)                               -- materialized ordering
```
- **Rank.** `rank` exists on 6,603 of 10,475 rows, but `persons.ranks` is empty on all 2,263 rows. Populate `rank_held` from assignment ranks, plus Part I lines such as "Col. 59th Illinois Infy" (which also gives a person→regiment link).
- **Overlap rule.** If one tenure is ≤ 7 days and nests inside another, mark it `role=temporary`, so Schurz commanding XI Corps on 1863-07-01 becomes temporary inside Howard's tenure. Remaining overlaps (56 day-precise pairs over 7 days, e.g. "C. W: Sterl") go to curation as probable OCR or date errors.
- **Dedupe** the 1,219 duplicate (command, person) rows: merge rows whose intervals touch or overlap, and union their sources.
- **Person dedupe** runs in a blocking pass on surname, scoring initials compatibility, side, overlapping service dates and command geography (same department). Merges go to `person_merge.csv` for review. Never auto-merge on surname alone: 335 surnames are shared, and Smith alone has A.A., A.J., A.T., B.F., C.C. and others.
- **Confederates.** Seed persons from OR `persons` (CSA plus state rows ≈ 450) and from OR `unit_commanders` (522 CSA or state rows). Resolve the 125 `opposing_forces.kind=commander` surnames per event, using date and theater plus a small curated table (`csa_commander_disambig.csv`: e.g. Johnston + Western 1862-04 → A.S. Johnston; Johnston + 1864 Georgia → J.E. Johnston).

---

## 3. Event structure
```
event(event_id, name, level[campaign|operation|battle|day|phase|engagement|skirmish|garrison_action],
      event_type, date_start, date_end, precision, theater, state, location_ids, sources)
event_part_of(child_id, parent_id, relation[phase_of|day_of|component_of|in_campaign|in_operation],
      basis[campaign_list|date_containment|name|curated|OR_phase], confidence)
event_participation(event_id, node_id, side, role[engaged|reserve|support|detachment|garrison|
      pursuit|demonstration|unknown], echelon_at_event_node_id, detachment, basis, sources, corroboration)
event_casualties(event_id, side, scope[event_total|unit], node_id NULL, killed, wounded,
      captured_missing, aggregate, inclusive_of_children BOOL, source_kind, sources)
```
- **Unify campaigns.** The 117 `campaigns` rows and the 67 `category=campaign` events become one `event` row each with `level=campaign`. `campaign_events` becomes `event_part_of(relation=in_campaign)`.
- **Battle ⊃ day/phase ⊃ engagement.** Candidate `component_of` edges come from date containment in the same state or vicinity (2,077 candidate pairs; use location distance ≤ 25 km once geocoded) and from name patterns ("Battle of X" ⊃ "Skirmish at X Creek" on a day inside it, e.g. *Skirmish at Chickamauga Creek 1863-09-17*, which has 0 participants). All are kept as candidates with confidence. Only curated or high-confidence edges drive aggregation. OR `event_phases` (587) maps directly to `level=phase`.
- **Allow several parents.** An event may sit in an operation and in a campaign. That the current one-campaign-per-event (0 multi-membership) is a constraint, not a fact.
- **Participation role.** Default `unknown`. Derive `engaged` when the event has unit losses (loss_records) or Part III says "Battle of …". Derive `reserve` or `support` from unit_service text ("in reserve", "supporting"). Derive `garrison` for `occupation` and `siege` defence. Derive `detachment` when `detachment` is non-empty (5,387 rows).
- **Casualties without double counting.** Every casualty row says whether it is an `event_total` and whether it is `inclusive_of_children`. Rollup rule: for a node, take its own event_total if present. Otherwise sum children that have no inclusive ancestor below this node. Unit-level rows (`unit_total_losses` and `regiments_50_killed`) are never added to event totals; they are only reconciled against them (validation V12). Example: Chickamauga has 16,179 aggregate on the battle, and the campaign event must not add it again.
- **Linking Part II to unit_service.** This is already strong: 74,331 itinerary rows are linked, and only 17 are missing from participants. Add the echelon join `echelon_at_event_node_id` = the unit's brigade on `date_start`, from `org_edge`. That yields an event OOB: Chickamauga's 195 units folded into corps → division → brigade.

---

## 4. Navy
```
naval_org(node_id, kind[squadron|flotilla|division|station], name, side, valid_from, valid_to, sources)
   -- e.g. North Atlantic Blockading Sqdn (split from Atlantic 1861), Mississippi Flotilla, West Gulf
vessel(vessel_id, name, side, service[USN|USRMS|Army|CSN|state|privateer|merchant], vessel_type_norm
       [ironclad|monitor|ram|gunboat_tinclad|gunboat_timberclad|sloop|frigate|transport|tug|...],
       type_raw, guns, tonnage, commissioned, fate, fate_date, sources)
vessel_name(vessel_id, name, valid_from, valid_to)        -- e.g. Merrimack→CSS Virginia
vessel_assignment(vessel_id, naval_org_id, valid_from, valid_to, sources)
vessel_command(vessel_id, person_id, rank, valid_from, valid_to, sources)
naval_participation(event_id, vessel_id, side, role[engaged|captured|destroyed|support|transport], sources)
```
- Normalize `vessel_type`: 29 values today, plus 29 blank. Map them through a curated `vessel_type_map.csv`.
- Split `naval_events.vessel_ids` into `naval_participation`. Add CSA opponents from naval_event summaries: "Albemarle" and "Arkansas" are already among the 20 CSA vessels.
- **Dyer coverage is thin.** It is an army compendium, so vessels appear mainly as transports or in combined operations. Squadrons, guns and commanders come from OR vol. 1 (149 vessels, 40 commander links, 103 naval events, 1861) and ultimately need ORN (Official Records of the Navies). Ship-to-squadron assignment cannot be derived from Dyer and requires a curated seed list (≈ 10 squadrons/flotillas with dates).
- Army transports: `movements` rows with `vessel_id` link vessel → carried units, i.e. army-navy interaction.

---

## 5. Confederate and opposing forces as first-class entities
- Use the same `org_node`, `org_edge`, `person` and `command_assignment` tables with `side=CSA` (also `STATE-xx`, `INDIAN-NATION`, `GUERRILLA`). Do not keep a separate table.
- **Extractable now:**
  - (a) OR vol. 1: 246-row CSA OOB with 235 parent links, plus 1860–61 state troops (SC 72 units, TX 47), loaded straight into org_node/org_edge with basis `OR`;
  - (b) Dyer `opposing_forces`: the 14 `army` (e.g. "Hood's Army (Army of Tennessee)"), the 15 `unit` and the 45 guerrilla bands become nodes; the 125 `commander` strings become disambiguated persons;
  - (c) `events.opp_units_raw` (352 events) becomes `event_participation` for CSA nodes with `role=engaged`, `basis=dyer_opp_text`.
- **Not extractable without more volumes.** Confederate brigade/division composition after 1861, CSA commander tenures, and CSA casualties (`opp_aggregate` is 0/14,937). These need OR Series I vols. 2–53 (OOB appendices per campaign) or a curated import of standard published OOBs.
- Represent uncertainty: the `opposing_ref` mention row keeps the raw text and links to `node_id`/`person_id` with a confidence. Unresolved mentions stay visible as raw text.

---

## 6. Concrete artifacts

### 6.1 New or changed tables (summary)
New: `org_node`, `org_node_name`, `org_edge`, `org_lineage`, `org_edge_conflict`, `person_alias`, `command_assignment`, `rank_held`, `succession`, `event_part_of`, `event_participation` (replaces `event_participants`, adding `role` and `echelon_at_event_node_id`), `event_casualties` (normalized from events and loss_records), `naval_org`, `vessel_name`, `vessel_assignment`, `vessel_command`, `naval_participation`, `opposing_ref`.
Changed: `events` gains `level`. `campaigns` is folded into events, and a compatibility view is kept. `commands` and `units` become views over `org_node` so the site keeps working.

### 6.2 Algorithms (new script `structure.py`, run after `clean.py` and before `build_master.py`)
1. `parse_echelon_path(raw)` → list[(echelon, number|name)], one grammar covering long form, abbreviated form ("30-Brig. 9-Div. 3-Corps Ohio") and named HQs.
2. `resolve_path(path, date)`: top-down child lookup over nodes valid on the date.
3. `build_edges()`: Part I headers, then troop lines (with From/To), then unit_attachments, with confidence and priority.
4. `infer_lineage()`: intact-transfer rule (≥ 60% shared target) plus "Formerly", "designated" and "consolidated" lifecycle phrases.
5. `reconcile()`: priority and interval clipping, writing `org_edge_conflict`.
6. `assign_commanders()`: interval merge, temporary detection, person-resolution scoring.
7. `event_tree()`: campaign membership, date and location containment, name rules, OR phases.
8. `casualty_rollup()`: inclusive-flag rollup.

### 6.3 Re-extraction and curation files
- **Re-extraction (targeted, Part I only):** capture `from_raw`/`to_raw` on troop lines and the "(Formerly …)" header qualifiers. About 14.8k lines, deterministic regex plus an LLM fallback for wrapped lines (lines wrap mid-token, as in "To 1-Brig. 1-Div. 20-\nCorps Cumb'd").
- `curation/org_node_merge.csv` (node_a, node_b, reason)
- `curation/org_edge_override.csv` (child, parent, from, to, action[add|drop|clip], source_page, match_from)
  - `match_from` (optional, YYYY-MM, round 23): an edge's *current* `valid_from` (before this row is applied). When set, `drop` and `clip` touch only the child->parent edge whose `valid_from` equals it, so a pair with several dated edges can be fixed one edge at a time. Blank keeps the old behaviour (every edge of the pair). Ignored by `add`. Rows apply in file order, so a later row must match the `valid_from` left by any earlier clip. Dedupe key for the file: (child, parent, action, match_from).
- `curation/person_merge.csv` and `person_split.csv`
- `curation/csa_commander_disambig.csv` (surname, theater, date range, person_id)
- `curation/event_part_of.csv` (child, parent, relation)
- `curation/naval_squadrons.csv` and `vessel_assignment_seed.csv`
- `curation/vessel_type_map.csv`

### 6.4 Validation checks (`validate_structure.py`, fails build on errors)
| # | Check |
|---|---|
| V1 | `org_edge` is acyclic on every date (DFS over a monthly snapshot). |
| V2 | The child echelon is strictly below the parent echelon (regiment < brigade < division < corps < army ≤ department), allowing named exceptions (`separate_brigade` under department). |
| V3 | The edge interval lies inside both nodes' validity intervals. |
| V4 | A non-detachment child has at most one parent per month (conflicts must be resolved or whitelisted). |
| V5 | Every regiment or battery has a parent on each month between muster-in and muster-out (report coverage %; target ≥ 90%). |
| V6 | Each node has at most one `commanding` assignment at a time, excluding `temporary`. |
| V7 | A commander tenure lies inside the node's validity, ± 1 month. |
| V8 | Lineage targets begin within 1 month of the source's end. |
| V9 | `event_part_of` is acyclic; a child's dates lie inside the parent's (± 1 day). |
| V10 | No casualty double counting: the sum of non-inclusive children is ≤ the parent total × 1.1 where both exist. |
| V11 | Each participation unit had a valid parent edge on the event date (echelon join coverage). |
| V12 | Unit-level losses at an event are ≤ the event total. |
| V13 | A vessel has at most one squadron at a time; a vessel command lies inside the vessel's service life. |
| V14 | Every `opposing_ref` is either resolved or explicitly marked raw. |

### 6.5 New site views
- **Order-of-battle explorer:** pick a date (reusing the date-jump control), choose an army or department, and see a collapsible tree with commander chips and unit counts. Confederate OOB appears side by side where data exists (1861 now).
- **Command tree / formation page:** a lineage diagram ("Formerly / became"), a composition Gantt (child edges over time), and a succession timeline of commanders.
- **Unit chain-of-command strip:** on a regiment page, a horizontal band of brigade, division and corps over its service, colored by corps.
- **Campaign drill-down:** campaign → operations → battles → days/phases, with casualties rolled up correctly and an event OOB (participants folded into brigades and corps).
- **Person page:** assignments timeline, ranks, and commands on a map.
- **Fleet view:** squadrons over time, with vessels per squadron, vessel pages (type, guns, commanders, events), and army transport movements.
- **Opponents view:** CSA commanders and forces with the Union events they faced.

---

## 7. Phased plan
| Phase | Scope | Effort | Risk |
|---|---|---|---|
| P1: Command hierarchy | Path grammar; resolve `parent_raw` (2,463 → ≥ 95%); `org_node`, `org_edge` (command→command plus command_troops); V1–V4; compatibility views | 3–4 days | Medium: abbreviations and named HQs; mitigated by the curation file |
| P2: Lineage re-extraction | Re-parse Part I troop lines for From/To and "Formerly"; `org_lineage`; intact-transfer rule; V8 | 3–5 days (with LLM pass on wrapped lines) | Medium–high: OCR wrapping; must spot-check ≈ 200 lines against PDF pages |
| P3: Attachment reconciliation | Resolve 40,244 unit_attachments rows into edges; conflict queue (1,196 overlaps plus 341 Part I/III disagreements); V5 coverage | 3 days, plus curation time | Medium: relative brigade strings are ambiguous |
| P4: Commanders and persons | `command_assignment` with interval merge (1,219 dups), temporary detection, rank_held, person dedupe review; V6–V7 | 2–3 days | Low–medium: person merges need human review |
| P5: Event hierarchy and casualties | Unify campaigns; `event_part_of` candidates (2,077) plus curation of top battles; participation roles; casualty rollup; echelon join; V9–V12 | 4–5 days | Medium: containment heuristics overlink; only curated edges drive totals |
| P6: Site views | OOB explorer, formation page, unit strip, campaign drill-down | 4–6 days | Low: data is ready by then; the performance budget needs precomputed monthly snapshots |
| P7: Confederates (OR vol. 1) and opposing refs | Load OR CSA OOB and commanders; disambiguate 125 commander strings; opp_units_raw participation; V14 | 3 days | Medium: surname ambiguity; 1861-only depth |
| P8: Navy | `naval_org` seed, vessel type map, naval_participation, OR vessels and commanders; fleet view; V13 | 3–4 days | High for completeness: Dyer lacks squadron data, so ORN is required for anything beyond seeds |
| P9 (future) | Additional OR volumes for Confederate OOB and casualties after 1861 | Weeks | High: new extraction pipeline |

Ordering rationale: P1 to P3 give the org tree that every later view joins against. P5's event OOB depends on P3. P7 and P8 are independent and can run in parallel after P1.
