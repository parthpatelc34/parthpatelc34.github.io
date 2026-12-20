'use strict';
/* ---------- helpers ---------- */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fmt = n => n == null || n === '' || Number.isNaN(n) ? '—' : Array.isArray(n) ? (n[0] === n[1] ? fmt(n[0]) : fmt(n[0]) + '–' + fmt(n[1])) : typeof n === 'number' ? Math.round(n).toLocaleString('en-US') : esc(n);
const fmtM = n => n == null ? '—' : n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace(/\.0$/, '') + ' million' : fmt(n);
const mid = v => v == null ? null : Array.isArray(v) ? (v[0] != null && v[1] != null ? (v[0] + v[1]) / 2 : v[0] ?? v[1]) : +v;
const hi = v => v == null ? null : Array.isArray(v) ? (v[1] ?? v[0]) : +v;
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const MON3 = MONTHS.map(m => m.slice(0, 3));
const T0 = Date.UTC(1937, 6, 7);                 // Marco Polo Bridge: day 0
const TEND = Math.round((Date.UTC(1945, 8, 2) - T0) / 864e5); // Japan signs the surrender
const d2t = iso => { if (!iso) return null; const m = /^(-?\d{4})-(\d\d)-(\d\d)/.exec(iso); if (!m) return null; return Math.round((Date.UTC(+m[1], +m[2] - 1, +m[3] || 1) - T0) / 864e5); };
const tDate = t => new Date(T0 + t * 864e5);
const tISO = t => tDate(t).toISOString().slice(0, 10);
const dstr = (t, o = {}) => { if (t == null) return '—'; const d = tDate(t); return (o.month ? '' : d.getUTCDate() + ' ') + (o.short ? MON3 : MONTHS)[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); };
const dshort = t => { const d = tDate(t); return d.getUTCDate() + ' ' + MON3[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); };
const dyr = t => tDate(t).getUTCFullYear();
const dRange = (a, b, o = {}) => { if (a == null) return '—'; if (b == null || b === a) return dstr(a, o); const A = tDate(a), B = tDate(b);
  if (A.getUTCFullYear() === B.getUTCFullYear()) { if (A.getUTCMonth() === B.getUTCMonth() && !o.month) return A.getUTCDate() + '–' + dstr(b); return (o.month ? '' : A.getUTCDate() + ' ') + MONTHS[A.getUTCMonth()] + ' – ' + dstr(b, o); }
  return dstr(a, o) + ' – ' + dstr(b, o); };
const slug = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const wikiSlug = u => u ? slug(decodeURIComponent(String(u).split('/wiki/')[1] || u).replace(/_/g, ' ')) : null;
const wlink = (u, t = 'Wikipedia') => u ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>` : '';
const pc = (a, b, d = 0) => b ? (100 * a / b).toFixed(d) + '%' : '—';
const sum = (a, f = x => x) => a.reduce((s, x) => s + (+f(x) || 0), 0);
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const debounce = (f, ms = 150) => { let h; return (...a) => { clearTimeout(h); h = setTimeout(() => f(...a), ms); }; };

/* ---------- codes ---------- */
const TH = {W: 'Western Europe', E: 'Eastern Front', M: 'Mediterranean and North Africa', A: 'Atlantic and Arctic', G: 'Air war over Europe', P: 'Pacific', C: 'China', B: 'Burma, India and Southeast Asia', H: 'Elsewhere'};
const THS = {W: 'West', E: 'East', M: 'Mediterranean', A: 'Atlantic', G: 'Air war', P: 'Pacific', C: 'China', B: 'Burma–India', H: 'Elsewhere'};
const KIND = {B: 'Battle', O: 'Operation or offensive', N: 'Naval battle', S: 'Siege', A: 'Air raid or bombing', M: 'Massacre or atrocity', U: 'Uprising or resistance', X: 'Other event'};
const KINDP = {B: 'Battles', O: 'Operations and offensives', N: 'Naval battles', S: 'Sieges', A: 'Air raids and bombing', M: 'Massacres and atrocities', U: 'Uprisings and resistance', X: 'Other events'};
const CAUSE = {T: 'Torpedoed', M: 'Mine', B: 'Bombed or air attack', G: 'Gunfire', S: 'Scuttled', W: 'Wrecked, grounded or collision', K: 'Kamikaze', F: 'Fire or explosion', C: 'Captured', O: 'Other or unknown'};
const CAMPK = {E: 'Extermination camp', C: 'Concentration camp', G: 'Ghetto', P: 'Prisoner-of-war camp', I: 'Transit, labour or internment camp'};
const WIN = {A: 'Allied victory', X: 'Axis victory', I: 'Inconclusive'};
const SIDE = {A: 'Allies', X: 'Axis', N: 'Neutral'};
const winCol = w => w === 'A' ? 'var(--a)' : w === 'X' ? 'var(--x)' : 'var(--inc)';
const KCOLV = {B: '--red', O: '--red', N: '--ship', S: '--red', A: '--sk', M: '--camp', U: '--cat4', X: '--ex'};
const badge = w => `<span class="badge" style="background:${winCol(w)}">${esc(WIN[w] || 'Result unclear')}</span>`;

/* ---------- data ---------- */
const D = {};
const GOT = {};
function getJSON(u) { return GOT[u] ??= fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); }); }
async function loadCore() {
  const [ev, bt, ct, ctl, wl] = await Promise.all([getJSON('data/events.json'), getJSON('data/battles.json'), getJSON('data/countries.json'), getJSON('data/control.json').catch(() => ({countries: [], fronts: {}})), getJSON('https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json')]);
  D.world = wl; D.countries = ct; D.control = ctl;
  D.C = Object.fromEntries(ct.map(c => [c.c, c]));
  // principal battles
  const b2 = await getJSON('data/battles2.json').catch(() => []); const seen = new Set(bt.map(b => b.id));
  D.B = [...bt.map(b => ({...b, P: 1})), ...b2.filter(b => !seen.has(b.id)).map(b => ({...b, P: 0}))].map(b => ({...b, t0: d2t(b.s), t1: d2t(b.e) ?? d2t(b.s)}));
  D.BI = Object.fromEntries(D.B.map(b => [b.id, b])); D.BK = Object.fromEntries(D.B.map(b => [dk(b.id), b]));
  // events: wikidata rows; link those whose article is a principal battle
  const cols = ev.cols; const ix = Object.fromEntries(cols.map((c, i) => [c, i]));
  D.E = ev.rows.map(r => { const e = {}; for (const c of cols) e[c] = r[ix[c]]; e.t0 = d2t(e.s); e.t1 = d2t(e.e) ?? e.t0; e.ws = wikiSlug(e.wiki); return e; });
  const bySlug = {}; for (const e of D.E) if (e.ws) bySlug[dk(e.ws)] = e;
  for (const b of D.B) { const e = bySlug[dk(b.id)] || bySlug[dk(wikiSlug(b.wiki) || '')]; if (e && !e.b) { e.b = b; b.ev = e; } }
  D.EK = bySlug;
  // principal battles with no matching wikidata event become events too
  for (const b of D.B) if (!b.ev && b.la != null) { const e = {q: 'b:' + b.id, n: b.n, s: b.s, e: b.e, la: b.la, lo: b.lo, k: kindOf(b), th: b.th, wiki: b.wiki, t0: b.t0, t1: b.t1, b, ws: b.id}; D.E.push(e); b.ev = e; }
  for (const e of D.E) { if (e.b) { e.th = e.b.th || e.th; e.dead = e.dead ?? null; } e.y = e.t0 != null ? dyr(e.t0) : null; }
  D.E.sort((a, b) => a.t0 - b.t0);
  D.EI = Object.fromEntries(D.E.map(e => [e.q, e]));
}
/* stories and people name battles by Wikipedia slug: find the principal battle, or else the event */
const dk = id => String(id || '').replace(/-/g, '');
const ALIAS = {'korsun-cherkassy-pocket': 'battle-of-the-korsuncherkassy-pocket', 'defense-of-hengyang': 'battle-of-hengyang', 'battle-of-normandy': 'operation-overlord', 'american-airborne-landings-in-normandy': 'normandy-landings', 'operation-tonga': 'normandy-landings', 'battle-of-the-kasserine-pass': 'battle-of-kasserine-pass', 'battle-of-bialystok-minsk': 'battle-of-biaystokminsk', 'minsk-offensive': 'operation-bagration', 'japanese-conquest-of-burma': 'burma-campaign-1942', 'fourth-battle-of-kharkov': 'belgorodkharkov-offensive-operation', 'operation-drumbeat': 'battle-of-the-atlantic', 'convoy-ons-154': 'battle-of-the-atlantic', 'sinking-of-ss-athenia': 'battle-of-the-atlantic', 'operation-achse': 'allied-invasion-of-italy', 'armistice-of-cassibile': 'allied-invasion-of-italy', 'operation-ring': 'battle-of-stalingrad', 'bataan-death-march': 'battle-of-bataan'};
function markOf(id) { id = ALIAS[id] || id; const k = dk(id); const b = D.BK?.[k]; if (b) return {b, h: '#battle/' + b.id, n: b.n, key: b.id}; const e = D.EK?.[k]; if (e) return {e, h: e.b ? '#battle/' + e.b.id : '#event/' + e.q, n: e.n, key: e.b ? e.b.id : e.q}; return null; }
const markKeys = ids => new Set((ids || []).map(markOf).filter(Boolean).map(m => m.key));
const kindOf = b => ({naval: 'N', siege: 'S', air: 'A', bombing: 'A', uprising: 'U', operation: 'O', amphibious: 'O'})[b.kind] || 'B';
async function loadShips() { if (D.S) return D.S; const s = await getJSON('data/ships.json'); const ix = Object.fromEntries(s.cols.map((c, i) => [c, i]));
  D.S = s.rows.map((r, i) => { const o = {i}; for (const c of s.cols) o[c] = r[ix[c]]; o.t0 = d2t(o.d); return o; }).filter(s => s.t0 != null); D.S.sort((a, b) => a.t0 - b.t0); D.S.forEach((s, i) => s.i = i); return D.S; }
async function loadCamps() { return D.camps ??= (await getJSON('data/camps.json')).map(c => ({...c, t0: d2t(c.a), t1: d2t(c.b)})); }
async function loadChron() { return D.chron ??= (await getJSON('data/chron.json')).map(([d, x, th]) => ({t: d2t(d), x, th})).filter(c => c.t != null).sort((a, b) => a.t - b.t); }
async function loadPeople() { if (D.P) return D.P; const [cur, wp] = await Promise.all([getJSON('data/people.json').catch(() => []), getJSON('data/wpeople.json').catch(() => [])]);
  const seen = new Set(cur.map(p => p.id)); D.P = cur.map(p => ({...p, cur: 1}));
  for (const w of wp) { const id = wikiSlug(w.wiki) || 'q' + w.q; if (seen.has(id)) { const p = D.P.find(p => p.id === id); if (p) { p.img ??= w.img; p.sl = w.sl; p.desc ??= w.desc; p.rank = w.rank; p.br = w.br; p.war = w.war; } continue; } seen.add(id); D.P.push({id, n: w.n, wiki: w.wiki, born: w.born, died: w.died, cn: w.c, img: w.img, sl: w.sl, desc: w.desc, rank: w.rank, br: w.br, war: w.war}); }
  D.PI = Object.fromEntries(D.P.map(p => [p.id, p])); return D.P; }
async function loadSeries() { return D.ser ??= await getJSON('data/series.json'); }
async function loadStories() { return D.st ??= await getJSON('data/stories.json').catch(() => ({stories: [], tour: []})); }
async function loadSites() { return D.sites ??= await getJSON('data/sites.json').catch(() => []); }

/* ---------- global state and filters ---------- */
const S = {t: 0, th: '', yr: '', layers: {terr: 1, front: 1, ev: 1, atr: 1, ship: 1, camp: 1, move: 1, sure: 0}};
const evOK = e => (!S.th || e.th === S.th) && (!S.yr || (e.t0 != null && dyr(e.t0) <= +S.yr && dyr(e.t1 ?? e.t0) >= +S.yr));
const bOK = b => (!S.th || b.th === S.th) && (!S.yr || (dyr(b.t0) <= +S.yr && dyr(b.t1) >= +S.yr));
const yrOK = t => !S.yr || dyr(t) === +S.yr;
function filterNote() { const p = []; if (S.th) p.push(TH[S.th]); if (S.yr) p.push(S.yr); $('#gnote').textContent = p.length ? 'Showing ' + p.join(', ') : ''; $('#gclr').hidden = !p.length; }
function initFilters() {
  const th = $('#gth'); for (const [k, v] of Object.entries(TH)) th.add(new Option(v, k));
  th.onchange = () => { S.th = th.value; filterNote(); rerender(); };
  $('#gyr').onchange = e => { S.yr = e.target.value; filterNote(); if (S.yr && curView === 'war') warSetT(d2t(S.yr + '-01-01') < 0 ? 0 : d2t(S.yr + '-01-01')); rerender(); };
  $('#gclr').onclick = () => { S.th = S.yr = ''; th.value = $('#gyr').value = ''; filterNote(); rerender(); };
  for (const k of Object.keys(S.layers)) { const el = $('#ly' + k); if (!el) continue; el.checked = !!S.layers[k]; el.onchange = () => { S.layers[k] = el.checked ? 1 : 0; document.dispatchEvent(new Event('layers')); }; }
  const tm = $('#theme'); try { tm.value = localStorage.getItem('site-theme') || ''; } catch (e) {}
  tm.onchange = () => { if (tm.value) document.documentElement.dataset.theme = tm.value; else delete document.documentElement.dataset.theme; try { localStorage.setItem('site-theme', tm.value); } catch (e) {} document.dispatchEvent(new Event('theme')); };
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => document.dispatchEvent(new Event('theme')));
  $('#share').onclick = async () => { let h = location.href; if (curView === 'war') h = location.href.split('#')[0] + '#war/' + tISO(S.t); try { await navigator.clipboard.writeText(h); $('#share').textContent = 'Link copied'; } catch (e) { prompt('Copy this link', h); } setTimeout(() => $('#share').textContent = 'Copy a link to this view', 1800); };
  $('#menub').onclick = () => { const o = !document.body.classList.contains('menu'); document.body.classList.toggle('menu', o); $('#scrim').hidden = !o; $('#menub').setAttribute('aria-expanded', o); };
  $('#scrim').onclick = () => $('#menub').click();
  $('#skip').onclick = () => $('#main').focus();
}

/* ---------- router ---------- */
const VIEWS = {};
let curView = null, curArg = null, cleanup = [];
function go(h) { location.hash = '#' + h; }
function rerender() { if (VIEWS[curView]?.refilter) VIEWS[curView].refilter(); else route(true); }
async function route(keep) {
  const h = decodeURIComponent(location.hash.slice(1)) || 'war';
  const [v, ...rest] = h.split('/'); const arg = rest.join('/');
  const view = VIEWS[v] ? v : 'notfound';
  if (keep !== true && view === curView && view === 'war' && VIEWS.war.update) { VIEWS.war.update(arg); return; }
  cleanup.forEach(f => f()); cleanup = [];
  curView = view; curArg = arg;
  $$('#side nav a').forEach(a => a.toggleAttribute('aria-current', a.getAttribute('href') === '#' + v) || a.getAttribute('href') === '#' + v && a.setAttribute('aria-current', 'page'));
  $$('#side nav a').forEach(a => a.getAttribute('href') === '#' + v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  document.body.classList.remove('story', 'menu'); $('#scrim').hidden = true;
  const M = $('#main');
  try { await VIEWS[view](M, arg); } catch (err) { console.error(err); M.innerHTML = `<section class="band"><h2>Something went wrong</h2><p>${esc(err.message)}</p></section>`; }
  if (keep !== true) { if (!/^(war)$/.test(view)) window.scrollTo(0, 0); }
}
VIEWS.notfound = M => { M.innerHTML = `<section class="band"><div class="wrap"><h2>Not found</h2><p>There is no page at this address. <a href="#war">Back to the map</a>.</p></div></section>`; };

/* ---------- search ---------- */
let SIX = null;
async function buildIndex() {
  const ppl = await loadPeople().catch(() => []); const ships = await loadShips().catch(() => []); const camps = await loadCamps().catch(() => []);
  SIX = [];
  for (const b of D.B) SIX.push([b.n, (b.P ? 'Principal battle, ' : 'Battle, ') + dyr(b.t0), '#battle/' + b.id, 3]);
  for (const e of D.E) if (!e.b) SIX.push([e.n, (KIND[e.k] || 'Event') + (e.t0 != null ? ', ' + dyr(e.t0) : ''), '#event/' + e.q, 1]);
  for (const c of D.countries) SIX.push([c.n, 'Country', '#country/' + c.c, 3]);
  for (const p of ppl) SIX.push([p.n, p.role || p.desc || 'Person', '#person/' + p.id, p.cur ? 2.5 : 1.5]);
  for (const s of ships) SIX.push([s.n, 'Ship lost ' + dshort(s.t0), '#ship/' + s.i, .5]);
  for (const c of camps) SIX.push([c.n, CAMPK[c.k] || 'Camp', '#camp/' + c.q, 1.5]);
  const st = await loadStories(); for (const s of st.stories) SIX.push([s.t, 'Story', '#story/' + s.id, 4]);
  const camp = [...new Set(D.B.map(b => b.camp).filter(Boolean))]; for (const c of camp) SIX.push([c, 'Campaign', '#campaign/' + encodeURIComponent(c), 2.5]);
  const [U, F, EQ, POL, TX] = await Promise.all([loadUnits(), loadMoves(), loadEquip(), loadPolitics(), loadTacIndex()]);
  for (const u of U) SIX.push([u.n, (u.ech || 'Unit') + ((u.c || [])[0] ? ', ' + u.c[0] : ''), '#unit/' + u.id, 1.2]);
  for (const f of F) SIX.push([f.n, 'Troop movements: ' + f.kind, '#force/' + f.id, 2]);
  for (const e of EQ) SIX.push([e.n, 'Weapon: ' + (EQC[e.cat] || e.cat) + ', ' + e.c, '#equipment/' + encodeURIComponent(e.cat), 1.8]);
  for (const p of POL) SIX.push([p.n, (PK[p.k]?.[0] || 'Politics') + ', ' + p.d.slice(0, 4), '#war/' + (p.d < '1937-07-07' ? '1937-07-07' : p.d), 1.6]);
  for (const x of TX) SIX.push([x.n, 'Battle map, hour by hour', '#tactical/' + x.id, 3.5]);
  const FL = await loadFleet(); for (const v of FL) SIX.push([v.n, v.r + ', ' + (v.nv || ''), '#vessel/' + v.id, .9]);
  for (const r of await loadRaids()) SIX.push([r.n, 'Bombing raid, ' + r.d.slice(0, 4), '#raids/' + r.id, 2]);
  for (const c of await loadConvoys()) SIX.push([c.n, 'Convoy, ' + c.d.slice(0, 4), '#convoys/' + c.id, 2]);
  const opt = async f => { try { await f(); } catch (e) { console.warn(e); } };
  await opt(async () => { const S = await loadSubs(); for (const b of S.boats) SIX.push([b.n, 'Submarine, ' + cName(b.c), '#subs/' + b.id, b.sunk ? 1.4 : .8]); });
  await opt(async () => { const A = await loadAces(); for (const a of (A.aces || A)) SIX.push([a.n, 'Air ace, ' + a.kills + ' victories', '#aces/' + a.c, .9]); });
  await opt(async () => { const I = await loadIntel(); for (const x of (I.items || I)) SIX.push([x.n, 'Intelligence: ' + x.k, '#intel/' + x.id, 2]); });
  await opt(async () => { const Dc = await loadDocs(); for (const x of (Dc.docs || [])) SIX.push([x.n, 'Document, ' + String(x.d || '').slice(0, 4), '#documents/' + x.id, 2.2]); });
  for (const [n, d, h] of [['Front lines over time', 'Map', '#fronts'], ['The war economy and production', 'Data', '#economy'], ['Lend-Lease', 'The war economy', '#economy'], ['Gallantry awards: Medal of Honor, Victoria Cross, Knight\'s Cross', 'Data', '#awards'], ['Submarine war and U-boats', 'Data', '#subs'], ['Casualties over time', 'Data', '#casualties'], ['Air aces', 'Data', '#aces'], ['Home fronts: rationing, mobilisation, internment', 'Data', '#homefront'], ['Codebreaking, spies and deception', 'Data', '#intel'], ['Documents, speeches and photographs', 'Data', '#documents'], ['Occupation and resistance', 'Data', '#occupation'], ['Prisoners of war', 'Data', '#pows'], ['Compare two battles or countries', 'Tool', '#compare'], ['Follow a force through the war', 'Tool', '#journey']]) SIX.push([n, d, h, 3]);
  for (const f of F) SIX.push([f.n + ': its whole war', 'Follow a force', '#journey/' + f.id, .6]);
  for (const r of SIX) r[4] = snorm(r[0]);
  $('#hcount').textContent = (D.E.length + ships.length).toLocaleString('en-US');
}
const snorm = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/^(the )?(battle|siege|operation|attack|bombing|invasion) (of|on|at) /, '');
function initSearch() {
  const q = $('#gq'), R = $('#gres'); let sel = -1, items = [];
  const show = () => { const v = snorm(q.value.trim()); if (v.length < 2) { R.hidden = true; q.setAttribute('aria-expanded', 'false'); return; }
    if (!SIX) { buildIndex().then(show); return; }
    const toks = v.split(/\s+/);
    items = SIX.map(r => { const n = r[4]; if (!toks.every(t => n.includes(t))) return null; let sc = r[3]; if (n.startsWith(v)) sc += 3; if (n === v) sc += 5; return [sc, r]; }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 30).map(x => x[1]);
    R.innerHTML = items.length ? items.map((r, i) => `<li role="option" id="gr${i}" data-h="${esc(r[2])}">${esc(r[0])}<span>${esc(r[1])}</span></li>`).join('') : '<li class="h">Nothing found</li>';
    R.hidden = false; q.setAttribute('aria-expanded', 'true'); sel = -1; };
  q.addEventListener('input', debounce(show, 120));
  q.addEventListener('focus', () => { if (!SIX) buildIndex(); });
  q.addEventListener('keydown', e => { const li = $$('li[data-h]', R); if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(li.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); li.forEach((l, i) => l.setAttribute('aria-selected', i === sel)); li[sel]?.scrollIntoView({block: 'nearest'}); }
    else if (e.key === 'Enter') { const l = li[Math.max(0, sel)]; if (l) { location.hash = l.dataset.h; R.hidden = true; q.blur(); } } else if (e.key === 'Escape') R.hidden = true; });
  R.addEventListener('click', e => { const l = e.target.closest('li[data-h]'); if (l) { location.hash = l.dataset.h; R.hidden = true; q.value = ''; } });
  document.addEventListener('click', e => { if (!e.target.closest('.gs')) R.hidden = true; });
}

/* ---------- small html builders ---------- */
function sortable(el, rows, cols, opt = {}) {
  // cols: [{k, t, n (numeric), f (value fn), h (html fn)}]
  let sk = opt.sort ?? 0, dir = opt.dir ?? -1, page = 0; const per = opt.per || 100;
  const val = (r, c) => c.f ? c.f(r) : r[c.k];
  const draw = () => {
    const c = cols[sk]; const rs = rows.slice().sort((a, b) => { const x = val(a, c), y = val(b, c); if (x == null && y == null) return 0; if (x == null) return 1; if (y == null) return -1; return (x < y ? -1 : x > y ? 1 : 0) * dir; });
    const n = Math.ceil(rs.length / per); page = Math.min(page, Math.max(0, n - 1));
    el.innerHTML = `<div class="scroll"><table class="data stack"><thead><tr>${cols.map((c, i) => `<th class="${c.n ? 'n' : ''}" data-i="${i}" aria-sort="${i === sk ? (dir > 0 ? 'ascending' : 'descending') : 'none'}">${esc(c.t)}${i === sk ? (dir > 0 ? ' ▲' : ' ▼') : ''}</th>`).join('')}</tr></thead><tbody>${rs.slice(page * per, page * per + per).map(r => `<tr${opt.href ? ` data-h="${esc(opt.href(r))}"` : ''}>${cols.map(c => `<td class="${c.n ? 'n' : ''}" data-l="${esc(c.t)}">${c.h ? c.h(r) : c.n ? fmt(val(r, c)) : esc(val(r, c))}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
      ${n > 1 ? `<div class="pager"><button data-p="-1" ${page ? '' : 'disabled'}>Previous</button><span>Page ${page + 1} of ${n} · ${rs.length.toLocaleString()} rows</span><button data-p="1" ${page < n - 1 ? '' : 'disabled'}>Next</button>${opt.csv ? '' : ''}</div>` : `<p class="note mt-s">${rs.length.toLocaleString()} rows</p>`}`;
    $$('th', el).forEach(th => th.onclick = () => { const i = +th.dataset.i; if (i === sk) dir = -dir; else { sk = i; dir = cols[i].n ? -1 : 1; } draw(); });
    $$('[data-p]', el).forEach(b => b.onclick = () => { page += +b.dataset.p; draw(); el.scrollIntoView({block: 'start'}); });
    if (opt.href) $$('tr[data-h]', el).forEach(tr => tr.onclick = e => { if (!e.target.closest('a')) location.hash = tr.dataset.h; });
  };
  draw();
  if (opt.csv) { const b = document.createElement('button'); b.className = 'lnkb csvb'; b.textContent = 'Download these rows as CSV'; b.onclick = () => csvDown(opt.csv, cols.map(c => c.t), rows.map(r => cols.map(c => { const v = val(r, c); return Array.isArray(v) ? v.join('–') : v; }))); el.after(b); cleanup.push(() => b.remove()); }
}
function csvDown(name, head, rows) { const q = v => v == null ? '' : /[",\n]/.test(String(v)) ? '"' + String(v).replace(/"/g, '""') + '"' : String(v);
  const blob = new Blob([[head, ...rows].map(r => r.map(q).join(',')).join('\n')], {type: 'text/csv'}); const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name + '.csv'; a.click(); }
function bars(items, opt = {}) {
  // items: [{n, v, h?, c?, segs?:[[v,color]]}]
  const mx = opt.max || Math.max(1, ...items.map(i => i.v || 0));
  return `<div class="bars">${items.map(i => `<div class="bar"${i.h ? ` data-h="${esc(i.h)}"` : ''} title="${esc(i.n)}: ${esc(i.vt ?? fmt(i.v))}"><span class="nm">${i.html || esc(i.n)}</span><span class="tr">${i.segs ? i.segs.map(([v, c]) => `<i style="width:${100 * v / mx}%;background:${c}"></i>`).join('') : `<i style="width:${100 * (i.v || 0) / mx}%;background:${i.c || 'var(--neu)'}"></i>`}</span><span class="v">${esc(i.vt ?? (opt.f ? opt.f(i.v) : fmt(i.v)))}</span></div>`).join('')}</div>`;
}
function wireBars(el) { $$('.bar[data-h]', el).forEach(b => b.onclick = () => location.hash = b.dataset.h); }
const evLink = e => `<a href="#${e.b ? 'battle/' + e.b.id : 'event/' + e.q}">${esc(e.n)}</a>`;
const bLink = b => `<a href="#battle/${b.id}">${esc(b.n)}</a>`;
const cName = c => D.C[c]?.n || c;
const cLink = c => D.C[c] ? `<a href="#country/${c}">${esc(D.C[c].n)}</a>` : esc(c);
function cites(list) { return list && list.length ? `<div class="cite"><h4>Sources</h4>${list.map(s => `<p>${/^https?:/.test(s) ? `<a href="${esc(s)}" target="_blank" rel="noopener">${esc(s.replace(/^https?:\/\/(www\.)?/, ''))}</a>` : esc(s)}</p>`).join('')}</div>` : ''; }
function section(id, inner, cls = '') { return `<section class="band ${cls}" id="${id}"><div class="wrap">${inner}</div></section>`; }
function figs(list, cls = 'figs2') { return `<div class="${cls}">${list.map(([v, l, hot]) => `<div class="${cls === 'figs' ? 'fig' : 'fig2'}${hot ? ' hot' : ''}"><b>${v}</b><span>${l}</span></div>`).join('')}</div>`; }
