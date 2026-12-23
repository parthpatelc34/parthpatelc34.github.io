export const meta = {
  name: 'dyer-verify-round',
  description: 'Adversarially verify a sample of curation decisions against the source',
  phases: [{ title: 'Verify' }],
}
const W = args.work, RD = args.round
const SCH = {type:'object',properties:{results:{type:'array',items:{type:'object',properties:{id:{type:'integer'},verdict:{type:'string',enum:['correct','wrong','unsure']},why:{type:'string'}},required:['id','verdict']}}},required:['results']}
const r = await parallel([0,1,2,3,4,5].map(b => () => agent(`Try to REFUTE curation decisions made by other agents on a dataset extracted from Dyer's Compendium of the War of the Rebellion (Part I organization, Part II engagements chronology/index/losses, Part III regimental histories).
Read ${RD}/verify/v_${b}.json: items {id, file, row (the decision), records (current records it refers to; 'row' = targeted service/loss row, 'new_event' = relink target, 'into' = merge target, 'new_locations' = the location list to set)}. Kinds: event_merges (same historical event), event_fixes_* (set field=value; drop=1 = not an event; campaign_id '' = remove from campaign; locations = keep exactly these places), location_fixes (merge = same place; state; rename; drop = not a place), unit/person/command/vessel/opp merges (same entity), service_fixes, loss_fixes (row-level relink/fix/drop), naval_fixes (drop/merge duplicate naval record), campaigns edits.
Source text: ${W}/chunks/<SRC>_NNN.txt with "===== <SRC> PDF PAGE n =====" markers; sources cite e.g. DYER3:p1234 (grep -l "PDF PAGE 1234 =====" ${W}/chunks/DYER3_*.txt). Tables: <DYER_ROOT>/master/csv; campaigns: ${W}/curation/campaigns.json and ${RD}/campaigns.json if present.
Judge each: correct, wrong (makes the data worse), or unsure. Check the source whenever not obvious. One verdict per id with a short reason. Do not modify files.`, {label: `verify ${b}`, phase: 'Verify', schema: SCH})))
return r.filter(Boolean).flatMap(x => x.results)