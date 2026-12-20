# WW2 explorer: round 3 spec (shared rules for every agent)

Site: /Users/parthp/parthpatelc34.github.io/ww2 — a single page built by `python3 tools/build.py` from `src/index.tpl.html` + `src/style.css` + the JS files listed in tools/build.py. Hash routing: `VIEWS.name = async (M, arg) => {...}` renders into M for `#name/arg`.

Read first: `src/raids.js` (a complete model view), `src/core.js` (helpers: $, $$, esc, fmt, fmtM, mid, d2t, dstr, dRange, slug, sum, debounce, getJSON, cName(code), cLink), `src/charts.js` (bars/wireBars, colChart, legend, sortable, section, figs, cites), `src/style.css` classes (hero, wrap, kick, two, note, mt-m, mt-l, ctl, mapbox). Country codes are ISO-3 as in data/countries.json; side "A" Allied / "X" Axis. Colours: var(--a) Allied, var(--x) Axis, var(--inc), var(--cat1..), var(--land), var(--sea), var(--line), var(--ink). Gotcha: `d3.scaleLinear(x)` with one arg sets the RANGE; use `.domain()`.

## Rules
- Real, standard figures only. Prefer FETCHING from Wikipedia/Wikidata (curl with `-A 'ww2-explorer/0.1'`; Wikipedia API `https://en.wikipedia.org/w/api.php?action=parse&page=...&prop=wikitext&format=json`, Wikidata SPARQL `https://query.wikidata.org/sparql`) over memory. Use ranges where sources disagree; omit unknowns. Every record has `src`. Set a flag `v:1` on records you checked against a fetched source, `v:0` for memory.
- Put fetched raw files in /private/tmp/claude-501/s/970517614885/scratchpad/raw3/<yourname>/. Write data as Python in your own `tools/` modules plus a `tools/build_<name>.py` that validates and writes compact JSON (`separators=(',',':')`) to `data/`.
- Write your view in your OWN new file `src/<name>.js`. Do NOT edit any other src file, build.py, index.tpl.html or style.css — the integrator adds your file to build.py, the nav, search and the library. If you need CSS, put it in `src/<name>.css` (integrator appends it). To preview, you may make a private copy of build.py in the scratchpad that adds your file, writing to a scratch html — never overwrite index.html. Local server: http://localhost:8799/ww2/ serves the repo (copy your test html into ww2/ under a name like `_test_<name>.html` and delete it after).
- Do not git commit. Never send personal details anywhere.
- Finish with a short report: files written, record counts, which records are verified vs memory, hash routes your view handles, any helper functions other views could call (e.g. for linking from battle/person pages), and known weaknesses.
- Write in plain, clear English in the page copy, matching the tone of raids.js.
