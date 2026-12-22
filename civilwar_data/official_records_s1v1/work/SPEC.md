# Extraction spec — Official Records, Series I, Vol. 1

Source: chunks in /Users/parthp/Downloads/OR_S1V1/work/chunks/cNN.txt. Each PDF page starts with `===== PDF PAGE n =====`. Printed OR page numbers appear inline as `PageN` / `PAGE N` (record as `or_page`). Running heads give the chapter (e.g. "[CHAP. I.").

Cover BOTH SIDES with equal detail: Union (USA: Regular Army, USN, Revenue Service, U.S. civil officials) and Confederate/secessionist (CSA, state armies/militia/volunteers e.g. "SC", "GA", "TX" state forces, state navies, state civil officials). Use `side` values: `USA`, `CSA`, `STATE-XX` (seceded state before CSA control, XX = postal code), `CIVILIAN`, `UNKNOWN`. Texas/Arkansas/Missouri militia, Indian nations, etc. use STATE-XX or `OTHER:<name>`.

## Output
Write ONE JSON file (path given in your prompt) with this top-level shape. Every array may be empty but must exist. Every row MUST have `src` = list of `{pdf_page, or_page, doc_local_id}` and `confidence` (high|medium|low). Keep `*_raw` exactly as written in the text. Dates ISO `YYYY-MM-DD`; if partial use `date_precision` (day|month|approx) and best guess. Use local ids (e.g. `P1`, `U3`) unique within your file; later stages resolve across files.

```
{
 "chunk": "cNN",
 "documents": [{doc_local_id, doc_type (report|letter|telegram|general_order|special_order|circular|proclamation|return|resolution|ordinance|inventory|endorsement|journal|summary|other), report_number (e.g. "Numbers 6"), title_or_heading, date_written, date_precision, place_written_raw, author_raw, author_local_id, recipient_raw, recipient_local_id, author_side, enclosure_of (doc_local_id|null), pdf_page_start, pdf_page_end, or_page_start, or_page_end, subject_summary, related_event_local_ids[]}],
 "persons": [{local_id, name_raw[], name_normalized ("Last, First Middle"), side, branch (army|navy|marines|revenue|militia|volunteers|civil|other), ranks_seen[{rank, brevet(bool), date, unit_raw, role, src}], civil_office, resigned_us_service (date|null|"mentioned"), joined_side_service, notes, src, confidence}],
 "units": [{local_id, designation_raw, designation_normalized (e.g. "Company E, 1st U.S. Artillery"), side, branch (infantry|artillery|cavalry|dragoons|mounted_rifles|engineers|ordnance|marines|navy|militia|volunteers|staff|department|district|post|other), echelon (department|district|post|brigade|regiment|battalion|company|battery|detachment|ship_crew|other), parent_raw, parent_local_id, state, regular_or_militia (regular|militia|volunteer|provisional|unknown), commanders[{person_local_id, from, to, src}], strength_mentions[{date, present, aggregate, officers, enlisted, loc_raw, src}], src, confidence}],
 "locations": [{local_id, name_raw, name_normalized, loc_type (fort|arsenal|battery|barracks|navy_yard|mint|customs_house|city|town|island|harbor|river|bay|point|lighthouse|county|state|other), parent_raw, state, notes, src}],
 "events": [{local_id, name_normalized (e.g. "Bombardment of Fort Sumter"), name_variants[], event_type (bombardment|engagement|skirmish|siege|seizure|surrender|evacuation|occupation|firing_on_vessel|relief_expedition|reinforcement|demand_for_surrender|truce|capture_of_vessel|blockade|mutiny|other), category (combat|bloodless_seizure|capitulation|negotiation|logistical|political), date_start, date_end, date_precision, time_notes, location_local_ids[], state, usa_commanders[local_id], opp_commanders[local_id], usa_units[local_id], opp_units[local_id], usa_strength, usa_strength_basis, opp_strength, opp_strength_basis, casualties{usa_killed, usa_wounded, usa_missing_captured, opp_killed, opp_wounded, opp_missing_captured, notes}, result, outcome_side, terms_of_surrender, phases[{date, time, description, src}], summary, src (cite ALL reports describing it, both sides), confidence}],
 "materiel": [{event_local_id|null, location_local_id, side_losing, side_gaining, item_type (cannon|small_arms|ammunition|powder|stores|specie|equipment|horses|vessel|other), description_raw, model_caliber, quantity, unit_of_measure, value_usd, src}],
 "named_casualties": [{person_local_id, name_raw, event_local_id, type (killed|wounded|died_of_wounds|captured|accident), circumstances, src}],
 "movements": [{local_id, mover_type (unit|person|detachment|vessel), unit_local_id, person_local_id, vessel_local_id, date_depart, date_arrive, date_precision, from_local_id, to_local_id, waypoints_local_ids[], mode (march|steamer|sailing|rail|boat|wagon|other), carried_by_vessel_local_id, strength_moving, purpose, ordered_by_local_id, order_doc_local_id, src, confidence}],
 "strength_returns": [{unit_local_id, date, loc_local_id, officers_present, enlisted_present, present_for_duty, aggregate_present, aggregate_present_absent, guns, notes, src}],
 "vessels": [{local_id, name_raw, name_normalized, vessel_type (steamer|sloop_of_war|frigate|revenue_cutter|schooner|brig|transport|tug|steamship|gunboat|other), service (USN|US_Revenue|US_Army_chartered|merchant|STATE-XX_navy|CSA_navy|other), guns, tonnage, commanders[{person_local_id, from, to}], fate, src}],
 "naval_events": [{local_id, name_normalized, action_type (fired_upon|seized|captured|blockade|landing|relief|transport|reconnaissance|scuttled|other), date_start, date_end, vessel_local_ids[], location_local_ids[], side_acting, shots, damage, casualties, linked_event_local_id, summary, src, confidence}],
 "vessel_movements": [{vessel_local_id, date_depart, date_arrive, from_local_id, to_local_id, cargo_or_troops, unit_local_ids[], orders_doc_local_id, src}],
 "naval_facilities": [{location_local_id, facility_type (navy_yard|lighthouse|lightship|buoy|obstruction|wharf|other), action (seized|removed|sunk|extinguished|built|other), date, side, src}],
 "negotiations": [{local_id, title, date_start, date_end, parties_local_ids[], sides[], type (demand|ultimatum|truce|armistice|commission|terms|correspondence), terms, outcome, src}],
 "orders": [{doc_local_id, issued_by_local_id, issued_to_local_id, date_issued, date_received, directive_summary, executed (yes|no|partial|unknown), src}],
 "assignments": [{person_local_id, rank, unit_local_id, role (commanding|adjutant|engineer|quartermaster|commissary|ordnance|surgeon|aide|staff|governor|secretary|commissioner|other), date_from, date_to, src}],
 "defections": [{person_local_id, from_side, to_side, resignation_date, new_position, src}],
 "issues": [{description, pdf_page, kind (ocr_error|ambiguous|conflict_in_text|unreadable|other)}]
}
```

Rules
- Extract EVERYTHING in your chunk: every named person (incl. junior officers, enlisted men, surgeons, civilians acting officially), every unit, every place, every dated military action. Read reports, letters, telegrams, orders, returns AND tables.
- One event per real-world event within your chunk. Multi-day actions = ONE event with date_start/date_end and `phases`. Don't split a bombardment by day.
- Never invent facts; anything inferred → confidence medium/low and say why in notes.
- Fix obvious OCR errors in normalized fields (e.g. "First Johnson" → Fort Johnson) but keep raw.
- Be exhaustive over concise. Large output is expected.
