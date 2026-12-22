export const meta = {
  name: 'cw-extract-chunks',
  description: 'Blind double extraction (A/B) of source chunks plus a reconciler per chunk',
  whenToUse: 'Stage 1 of adding a new PDF to the Civil War dataset (see civilwar_data/PIPELINE.md)',
  phases: [{ title: 'Extract', detail: 'two blind extractors per chunk' }, { title: 'Reconcile', detail: 'compare A/B against the text, fix, add misses' }],
}
// args: { work: '/abs/work/dir', chunks: ['DYER1_001', ...], context: {chunk: 'previous heading'} }
const W = args.work
const CTX = args.context || {}
const DONE = {type: 'object', properties: {file: {type: 'string'}, counts: {type: 'object'}, notes: {type: 'string'}}, required: ['file', 'notes']}

const extract = (c, pass) => `You are extractor ${pass}, working BLIND (another agent extracts the same text independently; do not look at ${W}/extract/ files other than your own) on chunk ${c}.
Read ${W}/pipeline/SPEC.md fully (including the v2.1 rules at the end, which override earlier text) and follow it exactly.
Read the ENTIRE chunk ${W}/chunks/${c}.txt. ${CTX[c] ? `The previous chunk's last heading-like line was: "${CTX[c]}" (may be noise).` : ''}
Parse dense lists with Python you write (python3 -I; scripts in ${W}/scripts/${c}_${pass}/), then verify every irregular, wrapped or unparsed line by reading and fix it. Cover the whole chunk; capture every side.
Save to ${W}/extract/${c}_${pass}.json and validate that it parses. Return the path, row counts per table and short notes.`

const reconcile = (c) => `Reconcile two blind extractions of chunk ${c}. Read ${W}/pipeline/SPEC.md (v2.1 rules override). Inputs: ${W}/extract/${c}_A.json and ${W}/extract/${c}_B.json (if one is missing, use the other and verify it fully). Source text: ${W}/chunks/${c}.txt.
These files are large: compare them with Python (python3 -I; scripts in ${W}/scripts/${c}_R/), matching rows by content keys (unit designation; event date+place; unit_service unit+seq/date+place; attachment unit+dates; command name; person name).
Produce ONE merged file ${W}/merged/${c}.json in the SPEC format:
- Union of both; dedupe matching rows. Re-assign every local id with the prefix "${c}-" (e.g. "${c}-U12") and rewrite all references.
- Wherever A and B disagree on a field, check the source text yourself and keep the correct value. Rows found by only one extractor: verify against the text and keep them only if the text supports them (notes += "single-pass").
- Add top-level "conflicts": [{table, local_id, field, value_a, value_b, resolved_value, rationale, pdf_page}] for every disagreement you resolved (summarize mass-identical cases in one row with a count), and "agreement_stats": {table: {both, only_a, only_b, dropped}}.
- Make one last pass over the text for anything both missed (units, events, places, losses, Confederate mentions, numbers) and add it.
Check referential integrity (no dangling local ids) and that the JSON parses. Return path, counts and notes.`

phase('Extract')
const out = await pipeline(args.chunks,
  async (c) => { await parallel(['A', 'B'].map(p => () => agent(extract(c, p), {label: `${c} ${p}`, phase: 'Extract', schema: DONE}))); return c },
  (c) => agent(reconcile(c), {label: `${c} reconcile`, phase: 'Reconcile', schema: DONE}),
)
return out.map((r, i) => ({chunk: args.chunks[i], ok: !!r, counts: r && r.counts}))
