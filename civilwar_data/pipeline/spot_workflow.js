export const meta = {
  name: 'dyer-spot-check',
  description: 'Independent spot-check of 240 sampled master-dataset records against Dyer source page text',
  phases: [{ title: 'Verify' }],
}
const SCHEMA = {type:'object',properties:{results:{type:'array',items:{type:'object',properties:{
  id:{type:'integer'},verdict:{type:'string',enum:['correct','minor_error','wrong','not_found']},
  field_errors:{type:'string'},evidence:{type:'string'}},required:['id','verdict']}}},required:['results']}
const W = args.work
const out = await parallel([0,1,2,3,4,5,6,7].map(b => () => agent(
`You are auditing a structured dataset extracted from Civil War source books (e.g. Dyer's Compendium, the Official Records).
Read ${W}/spot/batch_${b}.json: ~30 claims, each with a "src" list like "DYER3:p646" (source + PDF page).
The source text is in ${W}/chunks/<SOURCE>_NNN.txt with page markers "===== <SOURCE> PDF PAGE n =====". Find the page with grep -l "PDF PAGE n =====" ${W}/chunks/<SOURCE>_*.txt and read that page (plus the neighbouring page if the entry may continue).
For each claim decide, strictly from the page text:
- correct: every stated fact (unit, dates, places, numbers, command path, names) matches the text; normalizing abbreviations or ordinal style is fine; null/blank fields are fine.
- minor_error: substantively right but one field slightly off (e.g. day off by one, a place truncated, wrong event_type label, a missing state).
- wrong: the core fact is not supported (wrong unit, wrong event, wrong numbers, wrong commander/command).
- not_found: you could not locate the entry on the cited page(s) or neighbours.
For 'participation' claims, the unit must appear in that event's troops list (Part II) or in the unit's service record (Part III) at that event.
Give field_errors (what is off) and a short evidence quote. Do not modify any files. Return every id.`,
  {label:`spot:${b}`, phase:'Verify', schema:SCHEMA})))
return out.filter(Boolean).flatMap(r => r.results)  // save as <work>/spot/results.json, then rerun build_master.py