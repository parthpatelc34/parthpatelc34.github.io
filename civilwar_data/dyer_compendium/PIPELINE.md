# Civil War dataset: how to add a new source

This folder is a single, de-duplicated dataset built from source books, starting with Frederick H. Dyer, *A Compendium of the War of the Rebellion* (1908). These instructions are written for Claude Code (or a person). They cover extracting a new PDF (an *Official Records* volume, a regimental history, another compendium), cross-checking it, merging it into the master tables without duplicates, and rebuilding the map at `/civilwar_v3`.

> To Claude: when the user says "add this PDF to the Civil War dataset", follow these steps in order. Ask before pushing to GitHub. Don't publish the raw page text of a source (`text/` and `chunks/`) — only the structured data, which carries page citations.

## Layout

```
civilwar_data/
  PIPELINE.md                 ← this file
  pipeline/                   ← every script and the extraction spec
    SPEC.md                   ← JSON format each chunk is extracted into (v2 + v2.1 rules)
    chunk.py                  ← PDF → page-marked text chunks (~90 KB, cut at headings)
    extract_workflow.js       ← Workflow script: 2 blind extractors + 1 reconciler per chunk
    resolve.py                ← global entity resolution / de-duplication → resolved/*.csv
    geocode.py                ← Nominatim geocoder (cached, state-checked, 1 req/1.1 s)
    build_master.py           ← master CSV + SQLite + QA report + cross-checks
    prep_site.py              ← master → civilwar_v3 data files
    spot_sample.py / spot_workflow.js ← independent spot check against the page text
    sources.json              ← one row per source volume (edit when adding one)
    geocache.json             ← cache of every Nominatim answer (reuse it; never refetch)
  dyer_compendium/            ← THE MASTER DATASET (currently all sources merged)
    csv/  dyer.sqlite.gz  reports/qa_report.md  reports/data_dictionary.md
    merged/                   ← reconciled per-chunk JSON (gzip), the input to resolve.py
  official_records_s1v1/      ← earlier, separate dataset (OR Series I Vol. 1), its own schema
```

The `merged/` folders are the durable inputs: the master is always rebuilt from all of them, so adding a source never edits the master by hand.

## Steps to add a source

Work in a local folder, e.g. `~/Downloads/<SRC>/work/`, with `pipeline/` copied into it.

1. **Name the source.** Pick a short id with no underscores, e.g. `OR1V2` or `DYER4`. Chunk ids become `<SRC>_001…`, and every local id is prefixed with the chunk id, so ids never collide across sources. Add a row to `pipeline/sources.json`.

2. **Chunk.** `python3 -I pipeline/chunk.py <file.pdf> <SRC> <work>/chunks 90000`. This writes `chunks/<SRC>_NNN.txt`, each with `===== <SRC> PDF PAGE n =====` markers. Skim the first and last chunks, and any with OCR noise.

3. **Pilot.** Run `extract_workflow.js` on 2–3 representative chunks, read the outputs, and add any source-specific rules to the end of `SPEC.md` as a new "v2.x rules" section. A new genre may need a new table: add it to SPEC and to `resolve.py`/`build_master.py`, as `loss_records`, `statistics` and `opposing_forces` were added for Dyer. Keep the existing table and field names so the merge works.

4. **Double extraction.** Run the Workflow tool with `scriptPath: pipeline/extract_workflow.js` and `args: {work: "<abs work dir>", chunks: [...all chunk ids...], context: {"<chunk>": "<last heading of the previous chunk>"}}`. Each chunk gets two blind extractors (A, B) and a reconciler that writes `merged/<chunk>.json` with `conflicts` and `agreement_stats`. Big runs can be split across 2–3 workflows. Afterwards, check that every `merged/*.json` exists and parses; resume failed chunks with `resumeFromRunId`.

5. **Resolve against everything already in the master.**
   `python3 -I pipeline/resolve.py <work> <repo>/civilwar_data/dyer_compendium/merged`
   This loads the new chunks plus every chunk already in the dataset and de-duplicates globally:
   - **Units** match on side + state + number + battery/company letter + type tokens (infantry/cavalry/heavy artillery/militia/colored…), with service terms (3 months / 3 years / 100 days) kept apart and distinctive name words (e.g. "Potomac Home Brigade") preserved. A bare "3rd Ohio Infantry" folds into a unique "(3 years)" twin.
   - **Places** match on cleaned name + state. Dates, "near" and event words are stripped, and a trailing ", Va." becomes the state. A place with no state takes it from the engagements at it, or per mention from the neighbouring entries of the same unit's service record.
   - **Engagements**: first pass on start date + first place; second pass union-finds records with the same core name (type words and states removed) or the same place. A merge needs a compatible state and dates: battles must share a start day (or start within a day and share an end day); campaigns, sieges and expeditions must start within 21 days and end within 31. Start and end dates are the most common values across records, with chronology-type sources weighted ×5. Compound names ("South Mountain and Antietam") never bridge two events.
   - **Commanders, commands, ships** match on normalized names (surname + initials; command type + name).
   - `crosswalk.csv` maps every chunk-local id to its canonical id.

6. **Geocode** the new places (most-referenced first; cache reused):
   `python3 -I pipeline/geocode.py <work>/resolved pipeline/geocache.json`
   Only "<place>, <State>, USA" is sent, with a generic User-Agent. A match is accepted only if its address is in that state (Virginia↔West Virginia and Dakota/Indian Territory equivalents are allowed). This runs at about one place per second; a few thousand places is an hour or two.

7. **Build and QA the master:**
   `python3 -I pipeline/build_master.py <work> <repo>/civilwar_data/dyer_compendium pipeline/sources.json`
   It writes CSVs, SQLite and `reports/qa_report.md`:
   - A/B agreement per table;
   - foreign-key integrity;
   - cross-checks between sources (e.g. corps assignment by unit-month between two sources, unit-event links attested by two sources);
   - geocode coverage;
   - `id_changes.csv`, listing canonical ids that merged or split compared with the previous build.

   **Then run an independent spot check:** `python3 -I pipeline/spot_sample.py <master>/csv <work> <SRC>` samples ~240 rows citing the new source. Run the Workflow tool with `scriptPath: pipeline/spot_workflow.js, args: {work: "<work>"}`; 8 agents verify each claim against the cited page. Save the returned array as `<work>/spot/results.json` and rebuild, so the report includes it. Fix systematic errors in `resolve.py` (merge rules) or `SPEC.md` (extraction) and repeat from step 5. Aim for ≥95% correct-or-minor.

8. **Rebuild the site:** `python3 -I pipeline/prep_site.py <repo>/civilwar_data/dyer_compendium/csv <repo>/civilwar_v3`. Open it locally (`python3 -m http.server`) and check the map, an event, a unit and the tables.

9. **Publish:**
   - Gzip the new `merged/*.json` into `civilwar_data/dyer_compendium/merged/`.
   - Gzip the SQLite database.
   - Copy any changed `pipeline/` files and the updated `geocache.json`.
   - Commit and push (ask the user first).

## Conventions

- **Sides:** `USA`, `CSA`, `STATE-<XX>` for state forces before Confederate transfer, `US` as the state code for Regulars, `''` for USCT/national units.
- **Dates:** ISO `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; precision is in `date_precision`.
- **Citations:** every record has `sources` = `SRC:p<pdf_page>;…`, and `citations.csv` has one row per record-page.
- **Confederate data:** Dyer has no Confederate order of battle; Confederate units and commanders appear in `opposing_forces` and in events' `opp_*` fields. A Confederate-side source (e.g. *Official Records* volumes) fills `units`/`commands` with `side=CSA` through the same steps.
