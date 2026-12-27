/* civilwar_v5 shell.
   Renders every section from the build files in data/ (format: data/FORMAT.md).
   With no volumes processed, every view shows its empty state. Nothing in this file holds historical data. */
(function () {
'use strict';

// ---------- config ----------
const DATA = 'data/';
const WAR0 = '1860-11-06', WAR1 = '1866-08-20';   // span of the time controls (UI bounds only)
const PAGE = 100;

// Entity types. `cols` lists the index columns shown in list views; rows in index files are arrays
// ordered by that file's own `cols` header, so columns can be added later without breaking the shell.
const TYPES = {
  events:     {label: 'Battles & engagements', one: 'Event', prefix: 'E', file: 'events',
               note: 'Fighting only: battles, engagements, actions, assaults, sieges, bombardments, skirmishes and affairs, on land and water.',
               filter: r => r.cls === 'fighting',
               show: ['name', 'type', 'd0', 'd1', 'state', 'sides', 'units_n', 'usa_loss', 'csa_loss'],
               facets: ['side', 'type', 'year', 'state', 'domain']},
  operations: {label: 'Expeditions & raids', one: 'Operation', prefix: 'E', file: 'events', detail: 'events',
               note: 'Expeditions, scouts, reconnaissances, raids, demonstrations and pursuits, whether or not they met resistance.',
               filter: r => r.cls === 'operation',
               show: ['name', 'type', 'd0', 'd1', 'state', 'sides', 'units_n'],
               facets: ['side', 'type', 'year', 'state']},
  proceedings: {label: 'Political & administrative events', one: 'Event', prefix: 'E', file: 'events', detail: 'events',
               note: 'Ordinances, conventions, demands, negotiations, orders, appointments, construction of works and other non-combat events.',
               filter: r => r.cls === 'administrative' || r.cls === 'political' || r.cls === 'movement',
               show: ['name', 'type', 'd0', 'd1', 'state', 'sides'],
               facets: ['side', 'type', 'year', 'state']},
  campaigns:  {label: 'Campaigns', one: 'Campaign', prefix: 'K', file: 'campaigns',
               note: 'Campaigns and major operations, each with its events and forces.',
               show: ['name', 'kind', 'side', 'theater', 'd0', 'd1', 'events_n'], facets: ['side', 'kind', 'theater']},
  movements:  {label: 'Troop movements', one: 'Movement', prefix: 'M', file: 'movements',
               note: 'Marches, rail and water transfers, retreats, pursuits, occupations and evacuations named in the sources.',
               show: ['mover_name', 'kind', 'from_name', 'to_name', 'd0', 'd1'], facets: ['side', 'kind', 'year']},
  units:      {label: 'Units', one: 'Unit', prefix: 'U', file: 'units',
               note: 'Regiments, battalions, batteries, companies and legions of both sides.',
               show: ['name', 'side', 'state', 'arm', 'echelon', 'd0', 'd1', 'events_n'], facets: ['side', 'state', 'arm', 'echelon']},
  formations: {label: 'Armies, corps, divisions & brigades', one: 'Formation', prefix: 'C', file: 'formations',
               note: 'Field formations of both sides with their commanders and composition by date. Naval squadrons are under Navy.',
               filter: r => r.service !== 'navy',
               show: ['name', 'echelon', 'side', 'parent_name', 'd0', 'd1', 'commanders_n'], facets: ['side', 'echelon']},
  areas:      {label: 'Departments & districts', one: 'Department or district', prefix: 'D', file: 'areas',
               note: 'Geographic commands (military divisions, departments, districts and posts) with their commanders and headquarters by date.',
               show: ['name', 'kind', 'side', 'd0', 'd1'], facets: ['side', 'kind']},
  orgs:       {label: 'Governments & offices', one: 'Government or office', prefix: 'O', file: 'orgs',
               note: 'Governments, departments, bureaus, conventions, legislatures, newspapers and other bodies named in the sources.',
               show: ['name', 'kind', 'side', 'state'], facets: ['side', 'kind', 'state']},
  persons:    {label: 'Commanders & officers', one: 'Person', prefix: 'P', file: 'persons',
               note: 'Officers and others named in the sources, with ranks, commands and incidents by date.',
               show: ['name', 'side', 'branch', 'rank', 'fate', 'commands_n'], facets: ['side', 'branch', 'fate']},
  vessels:    {label: 'Vessels', one: 'Vessel', prefix: 'U', file: 'vessels',
               show: ['name', 'side', 'service', 'vessel_type', 'fate', 'events_n'], facets: ['side', 'service', 'vessel_type']},
  squadrons:  {label: 'Squadrons & flotillas', one: 'Squadron', prefix: 'C', file: 'formations', detail: 'formations',
               filter: r => r.service === 'navy',
               show: ['name', 'echelon', 'side', 'd0', 'd1', 'commanders_n'], facets: ['side']},
  naval:      {label: 'Naval actions', one: 'Naval action', prefix: 'E', file: 'events', detail: 'events',
               filter: r => r.domain === 'naval' || r.domain === 'riverine' || r.domain === 'joint',
               show: ['name', 'type', 'domain', 'd0', 'd1', 'state', 'sides'], facets: ['side', 'domain', 'year']},
  places:     {label: 'Places', one: 'Place', prefix: 'L', file: 'places',
               note: 'Every place the sources name. Coordinates from OpenStreetMap, with the precision of each match.',
               show: ['name', 'kind', 'state', 'county', 'geo_precision', 'events_n'], facets: ['state', 'kind', 'geo_precision']},
  volumes:    {label: 'Sources', one: 'Volume', prefix: 'VOL', file: 'volumes',
               show: ['title', 'year', 'pages', 'status', 'completed'], facets: []}
};
const LABELS = {name: 'Name', type: 'Type', d0: 'From', d1: 'To', state: 'State', sides: 'Sides', units_n: 'Units',
  usa_loss: 'Union loss', csa_loss: 'Conf. loss', kind: 'Kind', side: 'Side', theater: 'Theater', events_n: 'Events',
  mover_name: 'Who', from_name: 'From', to_name: 'To', arm: 'Arm', echelon: 'Echelon', parent_name: 'Part of',
  commanders_n: 'Commanders', branch: 'Branch', rank: 'Rank', fate: 'Fate', commands_n: 'Commands', service: 'Service',
  vessel_type: 'Type', domain: 'Domain', county: 'County', geo_precision: 'Location', title: 'Title', year: 'Year',
  pages: 'Pages', status: 'Status', completed: 'Completed'};
const PLURAL = {side: 'sides', type: 'types', year: 'years', state: 'states', domain: 'domains', kind: 'kinds', theater: 'theaters', arm: 'arms', echelon: 'echelons', branch: 'branches', fate: 'fates', service: 'services', vessel_type: 'types', geo_precision: 'location precisions'};
const NUMERIC = new Set(['units_n', 'usa_loss', 'csa_loss', 'events_n', 'commanders_n', 'commands_n', 'pages']);
// Which detail shard folder an id belongs to, by prefix.
const DETAIL_BY_PREFIX = {E: 'events', K: 'campaigns', M: 'movements', U: 'units', C: 'formations', D: 'areas', O: 'orgs', P: 'persons', L: 'places', VOL: 'volumes'};

// ---------- state ----------
const S = {manifest: null, idx: {}, vols: {}, shards: {}, map: null};

// ---------- utils ----------
const $ = (s, r = document) => r.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const MON = ['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'];
function fmtDate(d) {
  if (!d) return '';
  const s = String(d), approx = /[~?]$/.test(s), core = s.replace(/[~?]$/, ''), p = core.split('-');
  let out = p[0];
  if (p[1]) out = MON[+p[1] - 1] + ' ' + (p[2] ? (+p[2]) + ', ' : '') + p[0];
  return (approx ? 'c. ' : '') + out;
}
function fmtRange(a, b) { if (!a) return ''; if (!b || a === b) return fmtDate(a); return fmtDate(a) + ' – ' + fmtDate(b); }
const toDay = iso => Math.round(Date.parse(String(iso).slice(0, 10) + 'T00:00:00Z') / 864e5);
const fromDay = n => new Date(n * 864e5).toISOString().slice(0, 10);
const D0 = toDay(WAR0), D1 = toDay(WAR1);
function dayOf(iso, end) {
  if (!iso) return null;
  const c = String(iso).replace(/[~?]$/, ''), p = c.split('-');
  if (p.length === 1) return toDay(end ? p[0] + '-12-31' : p[0] + '-01-01');
  if (p.length === 2) { if (!end) return toDay(c + '-01'); const d = new Date(Date.UTC(+p[0], +p[1], 0)); return Math.round(d / 864e5); }
  return toDay(c);
}
function sidePill(s) { return s ? String(s).split(/[;,]/).map(x => `<span class="pill ${esc(x.trim())}">${esc(x.trim())}</span>`).join(' ') : ''; }

// Citation: [volume id, book page] or {vol, page}. Rendered "<short title>, p. 245", full title on hover.
function cite(c) {
  const vol = Array.isArray(c) ? c[0] : c.vol, page = Array.isArray(c) ? c[1] : c.page;
  const v = S.vols[vol] || {};
  const pages = Array.isArray(page) ? page.join(', ') : page;
  const full = (v.title || vol) + ', p. ' + pages;
  return `<span class="cite" title="${esc(full)}">${esc(v.short || vol)}, p.&nbsp;${esc(pages)}</span>`;
}
const cites = cs => (cs || []).map(cite).join('');

// A cell value can be plain, or {ref, t} (a link to an entity), or {v, c} (a value with citations).
function cell(v) {
  if (v == null || v === '') return '';
  if (Array.isArray(v)) return v.map(cell).join(', ');
  if (typeof v === 'object') {
    if (v.ref) return `<a href="#${esc(routeOf(v.ref))}">${esc(v.t || v.ref)}</a>`;
    if ('v' in v) return cell(v.v) + (v.flag ? ` <span class="flag" title="${esc(v.flag)}">⚑</span>` : '') + cites(v.c);
  }
  if (typeof v === 'string' && /^1[89]\d\d-\d\d(-\d\d)?[~?]?$/.test(v)) return esc(fmtDate(v));
  if (typeof v === 'string' && /^1[89]\d\d-\d\d(-\d\d)?[~?]? – 1[89]\d\d-\d\d(-\d\d)?[~?]?$/.test(v)) { const [x, y] = v.split(' – '); return esc(fmtRange(x, y)); }
  return esc(v);
}
function routeOf(id) {
  const pre = id.startsWith('VOL') ? 'VOL' : id.split('-')[0];
  return (DETAIL_BY_PREFIX[pre] || 'events') + '/' + id;
}
async function getJSON(path) {
  const r = await fetch(DATA + path, {cache: 'no-cache'});
  if (!r.ok) throw new Error(r.status + ' ' + path);
  return r.json();
}
function empty(title, text) { return `<div class="empty"><b>${esc(title)}</b>${esc(text)}</div>`; }
const NO_DATA = 'Records appear here as reference volumes are read, reconciled and audited.';

// ---------- data loading ----------
async function loadManifest() {
  try { S.manifest = await getJSON('manifest.json'); } catch (e) { S.manifest = {schema: 'v5', built: null, counts: {}, index: {}}; }
  const vols = await loadIndex('volumes');
  vols.forEach(v => S.vols[v.id] = v);
  const st = $('#build-stamp');
  if (st) st.textContent = S.manifest.built ? 'Data built ' + S.manifest.built + (S.manifest.preview ? ' (preview).' : '.') : 'No data published yet.';
}
async function loadIndex(file) {
  if (S.idx[file]) return S.idx[file];
  const path = (S.manifest.index && S.manifest.index[file]) || ('index/' + file + '.json');
  let rows = [];
  try {
    const j = await getJSON(path);
    const cols = j.cols || [];
    rows = (j.rows || []).map(a => { const o = {}; cols.forEach((c, i) => o[c] = a[i]); return o; });
  } catch (e) { rows = []; }
  rows.forEach(r => { r._year = r.d0 ? String(r.d0).slice(0, 4) : ''; });
  return (S.idx[file] = rows);
}
async function loadDetail(id) {
  const pre = id.startsWith('VOL') ? 'VOL' : id.split('-')[0];
  const kind = DETAIL_BY_PREFIX[pre]; if (!kind) return null;
  const h = id.replace(/^[A-Z]+-/, ''), sh = h.slice(0, 2).toLowerCase();
  const key = kind + '/' + sh;
  if (!(key in S.shards)) { try { S.shards[key] = await getJSON('detail/' + key + '.json'); } catch (e) { S.shards[key] = {}; } }
  return S.shards[key][id] || null;
}

// ---------- router ----------
const main = $('#main');
const VIEWS = {home, map: mapView, timeline, navy, sources, method};
function parseHash() {
  const h = decodeURIComponent(location.hash.slice(1) || 'home');
  const [path, qs] = h.split('?');
  const parts = path.split('/');
  return {view: parts[0], id: parts[1], q: new URLSearchParams(qs || '')};
}
async function route() {
  const r = parseHash();
  document.querySelectorAll('.nav a').forEach(a => a.toggleAttribute('aria-current', false));
  const navKey = r.view === 'vessels' || r.view === 'squadrons' || r.view === 'naval' ? 'navy' : r.view === 'volumes' ? 'sources' : r.view;
  const cur = document.querySelector(`.nav a[data-nav="${navKey}"]`); if (cur) cur.setAttribute('aria-current', 'page');
  document.body.classList.toggle('full', r.view === 'map');
  if (r.view !== 'map' && S.map) { S.map.remove(); S.map = null; stopPlay(); }
  try {
    if (r.id) await detailView(r.view, r.id);
    else if (VIEWS[r.view]) await VIEWS[r.view](r);
    else if (TYPES[r.view]) await listView(r.view, r);
    else main.innerHTML = `<div class="page"><h1>Not found</h1><p><a href="#home">Home</a></p></div>`;
  } catch (e) {
    console.error(e);
    main.innerHTML = `<div class="page">${empty('Something went wrong', String(e.message || e))}</div>`;
  }
  if (r.view !== 'map') window.scrollTo(0, 0);
}

// ---------- home ----------
async function home() {
  const c = (S.manifest && S.manifest.counts) || {};
  const n = k => (c[k] || 0).toLocaleString();
  const vols = Object.values(S.vols);
  main.innerHTML = `<div class="page">
    <section class="hero">
      <h1>The armies and navies of the Civil War, both sides, day by day</h1>
      <p class="lede">Units, formations, commanders, battles, campaigns, troop movements and ships, Union and Confederate, extracted page by page from reference works. Every fact is cited to the volume and book page it comes from.</p>
    </section>
    <div class="stats">
      <div class="stat"><b>${n('volumes')}</b><span>Volumes read</span></div>
      <div class="stat"><b>${n('pages')}</b><span>Pages read</span></div>
      <div class="stat"><b>${n('events')}</b><span>Events</span></div>
      <div class="stat"><b>${n('units')}</b><span>Units</span></div>
      <div class="stat"><b>${n('formations')}</b><span>Formations</span></div>
      <div class="stat"><b>${n('persons')}</b><span>People</span></div>
      <div class="stat"><b>${n('vessels')}</b><span>Vessels</span></div>
      <div class="stat"><b>${n('places')}</b><span>Places</span></div>
      <div class="stat"><b>${n('assertions')}</b><span>Cited facts</span></div>
    </div>
    ${S.manifest.preview_note ? `<div class="empty" style="text-align:left;border-style:solid;border-color:var(--ochre)"><b>Preview</b>${esc(S.manifest.preview_note)}</div>` : ''}
    ${vols.length ? '' : empty('No volumes processed yet', 'This is the empty shell of v5. Each reference volume is read in full, reconciled with the earlier volumes and audited before its data appears here.')}
    <h2>Explore</h2>
    <div class="cards">
      ${card('map', 'Map', 'Day-by-day positions of units and the fighting each week.')}
      ${card('timeline', 'Timeline', 'Every dated event, by month, across the war.')}
      ${card('events', 'Battles & engagements', 'Fighting on land and water, with forces, commanders and losses.')}
      ${card('campaigns', 'Campaigns', 'Major operations with their events and forces.')}
      ${card('units', 'Units', 'Regiments, batteries and companies of both sides.')}
      ${card('formations', 'Armies & corps', 'Order of battle and chain of command by date.')}
      ${card('persons', 'Commanders', 'Ranks, commands, wounds and captures by date.')}
      ${card('proceedings', 'Political & administrative', 'Secession ordinances, demands, negotiations, orders and works.')}
      ${card('orgs', 'Governments & offices', 'Governments, departments, conventions and other bodies.')}
      ${card('places', 'Places', 'Every place named, located on OpenStreetMap.')}
      ${card('navy', 'Navy', 'Vessels, squadrons and naval actions.')}
      ${card('sources', 'Sources', 'The reference works read so far, page by page.')}
    </div></div>`;
}
const card = (h, t, d) => `<a class="card" href="#${h}"><h3>${esc(t)}</h3><p>${esc(d)}</p></a>`;

// ---------- list views ----------
async function listView(key, r) {
  const T = TYPES[key];
  let rows = await loadIndex(T.file);
  if (T.filter) rows = rows.filter(T.filter);
  const q = (r.q.get('q') || '').toLowerCase(), sort = r.q.get('sort') || '', dir = r.q.get('dir') === 'desc' ? -1 : 1, pg = +(r.q.get('p') || 0);
  const facetVals = {};
  (T.facets || []).forEach(f => facetVals[f] = r.q.get(f) || '');
  const fval = (row, f) => f === 'year' ? row._year : f === 'side' ? (row.side || row.sides || '') : row[f];
  let shown = rows.filter(row => {
    if (q && !String(row.name || row.title || row.mover_name || '').toLowerCase().includes(q) && !String(row.variants || '').toLowerCase().includes(q)) return false;
    for (const f in facetVals) { const v = facetVals[f]; if (v && !String(fval(row, f) || '').split(/[;,]/).map(s => s.trim()).includes(v)) return false; }
    return true;
  });
  if (sort) shown.sort((a, b) => { const x = a[sort], y = b[sort]; return (NUMERIC.has(sort) ? ((+x || 0) - (+y || 0)) : String(x ?? '').localeCompare(String(y ?? ''))) * dir; });
  const total = shown.length, pages = Math.max(1, Math.ceil(total / PAGE));
  shown = shown.slice(pg * PAGE, pg * PAGE + PAGE);
  const facetSel = (T.facets || []).map(f => {
    const vals = [...new Set(rows.flatMap(row => String(fval(row, f) || '').split(/[;,]/).map(s => s.trim())).filter(Boolean))].sort();
    return `<label class="vh" for="f-${f}">${esc(LABELS[f] || f)}</label><select class="select" id="f-${f}" data-f="${f}"><option value="">All ${esc(PLURAL[f] || f + 's')}</option>${vals.map(v => `<option${v === facetVals[f] ? ' selected' : ''}>${esc(v)}</option>`).join('')}</select>`;
  }).join('');
  const head = T.show.map(c => `<th data-c="${c}"${sort === c ? ` aria-sort="${dir > 0 ? 'ascending' : 'descending'}"` : ''}>${esc(LABELS[c] || c)}</th>`).join('');
  const detailKind = T.detail || key;
  const body = shown.map(row => '<tr>' + T.show.map((c, i) => {
    let v = row[c];
    if (c === 'd0' || c === 'd1' || c === 'completed') v = esc(fmtDate(v));
    else if (c === 'side' || c === 'sides') v = sidePill(v);
    else v = cell(v);
    if (i === 0) v = `<a href="#${detailKind}/${esc(row.id)}">${v || esc(row.id)}</a>`;
    return `<td${NUMERIC.has(c) ? ' class="n"' : ''}>${v}</td>`;
  }).join('') + '</tr>').join('');
  main.innerHTML = `<div class="page">
    <h1>${esc(T.label)}</h1>${T.note ? `<p class="lede">${esc(T.note)}</p>` : ''}
    <div class="toolbar">
      <label class="vh" for="lq">Filter</label><input id="lq" class="input" type="search" placeholder="Filter by name" value="${esc(r.q.get('q') || '')}">
      ${facetSel}<span class="count">${total.toLocaleString()} ${total === 1 ? 'record' : 'records'}</span>
    </div>
    ${rows.length ? `<div class="tbl-wrap"><table><thead><tr>${head}</tr></thead><tbody>${body || `<tr><td colspan="${T.show.length}" class="muted">No records match.</td></tr>`}</tbody></table></div>
    ${pages > 1 ? `<div class="pager"><button class="btn" data-p="${pg - 1}"${pg ? '' : ' disabled'}>Previous</button> Page ${pg + 1} of ${pages} <button class="btn" data-p="${pg + 1}"${pg + 1 < pages ? '' : ' disabled'}>Next</button></div>` : ''}`
    : empty('No ' + T.label.toLowerCase() + ' yet', NO_DATA)}</div>`;
  const setQ = (k, v) => { const p = new URLSearchParams(r.q); if (v === '' || v == null) p.delete(k); else p.set(k, v); if (k !== 'p') p.delete('p'); location.hash = key + (p.toString() ? '?' + p : ''); };
  const lq = $('#lq'); let t;
  lq.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => setQ('q', lq.value), 300); });
  main.querySelectorAll('select[data-f]').forEach(s => s.addEventListener('change', () => setQ(s.dataset.f, s.value)));
  main.querySelectorAll('th[data-c]').forEach(th => th.addEventListener('click', () => {
    const p = new URLSearchParams(r.q); const c = th.dataset.c;
    if (p.get('sort') === c) p.set('dir', p.get('dir') === 'desc' ? 'asc' : 'desc'); else { p.set('sort', c); p.set('dir', 'asc'); }
    location.hash = key + '?' + p;
  }));
  main.querySelectorAll('button[data-p]').forEach(b => b.addEventListener('click', () => setQ('p', b.dataset.p)));
}

// ---------- detail ----------
// Detail record: {id, name, kind, summary: [[label, {v, c}]...], sections: [{title, note?, cols, rows: [[cells..., cites?]]}]}
async function detailView(kind, id) {
  const T = TYPES[kind] || {};
  const rec = await loadDetail(id);
  if (!rec) {
    main.innerHTML = `<div class="page"><div class="crumbs"><a href="#${esc(kind)}">${esc(T.label || kind)}</a></div><h1>${esc(id)}</h1>${empty('Record not found', 'This record is not in the published data. It may have been merged into another record during an audit.')}</div>`;
    return;
  }
  if (rec.merged_into) { location.replace('#' + routeOf(rec.merged_into)); return; }
  const kv = (rec.summary || []).map(([k, v]) => `<dt>${esc(k)}</dt><dd>${cell(v)}</dd>`).join('');
  const secs = (rec.sections || []).map(s => {
    const hasC = (s.rows || []).some(row => row.length > s.cols.length);
    return `<h2>${esc(s.title)}</h2>${s.note ? `<p class="muted">${esc(s.note)}</p>` : ''}
    ${(s.rows || []).length ? `<div class="tbl-wrap"><table><thead><tr>${s.cols.map(c => `<th>${esc(c)}</th>`).join('')}${hasC ? '<th>Source</th>' : ''}</tr></thead><tbody>
    ${s.rows.map(row => '<tr>' + s.cols.map((c, i) => `<td>${cell(row[i])}</td>`).join('') + (hasC ? `<td>${cites(row[s.cols.length])}</td>` : '') + '</tr>').join('')}
    </tbody></table></div>` : `<p class="muted">None recorded.</p>`}`;
  }).join('');
  main.innerHTML = `<div class="page">
    <div class="crumbs"><a href="#${esc(kind)}">${esc(T.label || kind)}</a></div>
    <h1>${esc(rec.name || id)}</h1>${rec.kind ? `<p class="muted">${esc(rec.kind)}</p>` : ''}
    ${kv ? `<dl class="kv">${kv}</dl>` : ''}${secs}
    <p class="muted" style="margin-top:32px">Record ${esc(id)}${rec.cites ? ' · ' + cites(rec.cites) : ''}</p></div>`;
}

// ---------- map ----------
let playTimer = null;
function stopPlay() { if (playTimer) { clearInterval(playTimer); playTimer = null; } }
async function mapView(r) {
  const [events, tracks] = await Promise.all([loadIndex('events'), loadIndex('tracks')]);
  const startDay = r.q.get('d') ? toDay(r.q.get('d')) : D0;
  main.innerHTML = `<div class="mapview">
    <div id="mapc" style="position:relative"></div>
    <div class="timebar">
      <div class="row">
        <button id="play" class="btn" type="button" aria-label="Play">▶ Play</button>
        <span class="date" id="mdate"></span>
        <label class="vh" for="speed">Speed</label>
        <select id="speed" class="select"><option value="1">1 day/sec</option><option value="3">3 days/sec</option><option value="7" selected>1 week/sec</option><option value="30">1 month/sec</option></select>
        <label class="vh" for="view">View</label>
        <select id="view" class="select">
          <option value="us">Whole country</option><option value="east">Virginia &amp; Maryland</option><option value="west">Kentucky, Tennessee &amp; Mississippi</option>
          <option value="tm">West of the Mississippi</option><option value="coast">Atlantic coast</option><option value="gulf">Gulf coast</option><option value="pac">Pacific &amp; Far West</option>
        </select>
      </div>
      <label class="vh" for="slider">Date</label>
      <input id="slider" type="range" min="${D0}" max="${D1}" step="1" value="${startDay}" style="width:100%">
      <canvas class="hist" id="hist" aria-label="Events per week; click to jump"></canvas>
    </div>
    <aside class="side">
      <h2>This week</h2><div id="week"></div>
      <h3>Layers</h3>
      <div class="layers">
        <label><input type="checkbox" data-l="fight" checked> <span class="legend-dot" style="background:var(--blood)"></span> Battles &amp; engagements</label>
        <label><input type="checkbox" data-l="op" checked> <span class="legend-dot" style="background:var(--slate)"></span> Expeditions &amp; raids</label>
        <label><input type="checkbox" data-l="usa" checked> <span class="legend-dot" style="background:var(--union)"></span> Union units</label>
        <label><input type="checkbox" data-l="csa" checked> <span class="legend-dot" style="background:var(--confed)"></span> Confederate units</label>
        <label><input type="checkbox" data-l="weak"> Show approximate locations</label>
      </div>
    </aside></div>`;
  const VIEWS_BOX = {us: [[24, -125], [49.5, -66]], east: [[36.4, -79.8], [39.9, -75.5]], west: [[30.5, -91.5], [39.2, -82.5]],
    tm: [[25.8, -106.6], [40.6, -89.5]], coast: [[29.8, -82.8], [39.3, -74.5]], gulf: [[24.4, -97.8], [31.5, -80.0]], pac: [[31.3, -125], [49.2, -103]]};
  const map = S.map = L.map('mapc', {zoomSnap: .25, preferCanvas: true, worldCopyJump: false}).fitBounds(VIEWS_BOX.us);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom: 17, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map);
  const layer = L.layerGroup().addTo(map);
  if (!events.length && !tracks.length) $('#mapc').insertAdjacentHTML('beforeend', '<div class="map-empty">No geocoded data yet</div>');
  // Resolve a CSS custom property (which may use light-dark()) to a concrete colour for Leaflet and canvas.
  const probe = document.createElement('span'); probe.style.display = 'none'; document.body.appendChild(probe);
  const css = n => { probe.style.color = `var(${n})`; return getComputedStyle(probe).color || '#888'; };
  const on = {fight: true, op: true, usa: true, csa: true, weak: false};
  const weak = p => p === 'approximate' || p === 'county' || p === 'none';
  // Tracks: one row per station {unit, unit_name, side, d0, d1, lat, lon, prec}
  const draw = day => {
    layer.clearLayers();
    const w0 = day - 3, w1 = day + 3, wk = [];
    for (const e of events) {
      if (e.lat == null) continue;
      const a = dayOf(e.d0), b = dayOf(e.d1 || e.d0, true) ?? a;
      if (a == null || b < w0 || a > w1) continue;
      const isF = e.cls === 'fighting';
      if ((isF && !on.fight) || (!isF && !on.op) || (weak(e.geo_precision) && !on.weak)) continue;
      wk.push(e);
      L.circleMarker([e.lat, e.lon], {radius: isF ? 7 : 5, color: css(isF ? '--blood' : '--slate'), weight: 1.5, fillOpacity: .55})
        .bindTooltip(esc(e.name) + '<br>' + esc(fmtRange(e.d0, e.d1))).on('click', () => location.hash = 'events/' + e.id).addTo(layer);
    }
    for (const t of tracks) {
      if (t.lat == null) continue;
      const a = dayOf(t.d0), b = dayOf(t.d1 || t.d0, true) ?? a;
      if (a == null || day < a || day > b) continue;
      const usa = t.side === 'USA';
      if ((usa && !on.usa) || (!usa && !on.csa) || (weak(t.prec) && !on.weak)) continue;
      L.circleMarker([t.lat, t.lon], {radius: 3, color: css(usa ? '--union' : '--confed'), weight: 1, fillOpacity: weak(t.prec) ? .25 : .8})
        .bindTooltip(esc(t.unit_name || t.unit)).on('click', () => location.hash = 'units/' + t.unit).addTo(layer);
    }
    $('#mdate').textContent = fmtDate(fromDay(day));
    $('#week').innerHTML = wk.length ? wk.sort((a, b) => String(a.d0).localeCompare(b.d0)).map(e => `<p><a href="#events/${esc(e.id)}">${esc(e.name)}</a><br><span class="muted">${esc(fmtRange(e.d0, e.d1))}</span></p>`).join('')
      : `<p class="muted">${events.length ? 'No events this week.' : NO_DATA}</p>`;
    drawHist(day);
  };
  // weekly histogram of events
  const weeks = new Array(Math.ceil((D1 - D0 + 1) / 7)).fill(0);
  events.forEach(e => { const a = dayOf(e.d0); if (a != null && a >= D0 && a <= D1) weeks[Math.floor((a - D0) / 7)]++; });
  const cv = $('#hist'), ctx = cv.getContext('2d');
  function drawHist(day) {
    const w = cv.clientWidth, h = cv.clientHeight, dpr = devicePixelRatio || 1;
    cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
    const mx = Math.max(1, ...weeks), bw = w / weeks.length;
    ctx.fillStyle = css('--slate');
    weeks.forEach((n, i) => { if (n) { const bh = Math.max(1, (n / mx) * (h - 14)); ctx.fillRect(i * bw, h - 12 - bh, Math.max(1, bw - .5), bh); } });
    ctx.fillStyle = css('--ink-2'); ctx.font = '10px system-ui';
    for (let y = 1861; y <= 1866; y++) { const x = (toDay(y + '-01-01') - D0) / (D1 - D0) * w; ctx.fillRect(x, h - 12, 1, 4); ctx.fillText(String(y), x + 3, h - 2); }
    ctx.fillStyle = css('--accent'); ctx.fillRect((day - D0) / (D1 - D0) * w - 1, 0, 2, h - 12);
  }
  const slider = $('#slider');
  slider.addEventListener('input', () => draw(+slider.value));
  cv.addEventListener('click', ev => { const r0 = cv.getBoundingClientRect(); slider.value = Math.round(D0 + (ev.clientX - r0.left) / r0.width * (D1 - D0)); draw(+slider.value); });
  $('#view').addEventListener('change', e => map.fitBounds(VIEWS_BOX[e.target.value]));
  main.querySelectorAll('input[data-l]').forEach(c => c.addEventListener('change', () => { on[c.dataset.l] = c.checked; draw(+slider.value); }));
  $('#play').addEventListener('click', () => {
    if (playTimer) { stopPlay(); $('#play').textContent = '▶ Play'; return; }
    $('#play').textContent = '❚❚ Pause';
    playTimer = setInterval(() => { const n = Math.min(D1, +slider.value + +$('#speed').value); slider.value = n; draw(n); if (n >= D1) { stopPlay(); $('#play').textContent = '▶ Play'; } }, 1000);
  });
  addEventListener('resize', () => S.map && drawHist(+slider.value));
  draw(startDay);
}

// ---------- timeline ----------
async function timeline(r) {
  const events = (await loadIndex('events')).filter(e => e.d0);
  const months = {};
  events.forEach(e => { const m = String(e.d0).slice(0, 7); (months[m] = months[m] || []).push(e); });
  const sel = r.q.get('m') || '';
  const keys = [];
  for (let y = 1860; y <= 1866; y++) for (let m = 1; m <= 12; m++) { const k = y + '-' + String(m).padStart(2, '0'); if (k >= WAR0.slice(0, 7) && k <= WAR1.slice(0, 7)) keys.push(k); }
  const mx = Math.max(1, ...keys.map(k => (months[k] || []).length));
  const bars = keys.map(k => { const n = (months[k] || []).length; return `<a href="#timeline?m=${k}" title="${esc(fmtDate(k))}: ${n} events" style="flex:1;display:flex;align-items:flex-end;height:120px;${k === sel ? 'background:var(--accent-2)' : ''}"><span style="display:block;width:100%;height:${n ? Math.max(2, n / mx * 116) : 0}px;background:var(--slate);border-radius:2px 2px 0 0"></span></a>`; }).join('');
  const list = sel ? (months[sel] || []).sort((a, b) => String(a.d0).localeCompare(b.d0)) : [];
  main.innerHTML = `<div class="page"><h1>Timeline</h1><p class="lede">Every dated event, month by month. Pick a month to list its events.</p>
    <div style="display:flex;gap:1px;border-bottom:1px solid var(--rule)">${bars}</div>
    <div style="display:flex;justify-content:space-between" class="muted">${[1861, 1862, 1863, 1864, 1865, 1866].map(y => `<span>${y}</span>`).join('')}</div>
    ${!events.length ? '<p></p>' + empty('No events yet', NO_DATA) : sel ? `<h2>${esc(fmtDate(sel))}</h2>${list.length ? `<div class="tbl-wrap"><table><thead><tr><th>Date</th><th>Event</th><th>Type</th><th>State</th><th>Sides</th></tr></thead><tbody>${list.map(e => `<tr><td>${esc(fmtRange(e.d0, e.d1))}</td><td><a href="#events/${esc(e.id)}">${esc(e.name)}</a></td><td>${esc(e.type)}</td><td>${esc(e.state)}</td><td>${sidePill(e.sides)}</td></tr>`).join('')}</tbody></table></div>` : '<p class="muted">No events this month.</p>'}` : ''}
  </div>`;
}

// ---------- navy ----------
async function navy() {
  const [v, f, e] = await Promise.all([loadIndex('vessels'), loadIndex('formations'), loadIndex('events')]);
  const sq = f.filter(TYPES.squadrons.filter).length, na = e.filter(TYPES.naval.filter).length;
  main.innerHTML = `<div class="page"><h1>Navy</h1><p class="lede">Union and Confederate navies, Army transports, revenue cutters, privateers and blockade runners: vessels, squadrons and the actions they fought.</p>
    <div class="cards">
      <a class="card" href="#vessels"><h3>Vessels</h3><p>${v.length.toLocaleString()} records</p></a>
      <a class="card" href="#squadrons"><h3>Squadrons &amp; flotillas</h3><p>${sq.toLocaleString()} records</p></a>
      <a class="card" href="#naval"><h3>Naval actions</h3><p>${na.toLocaleString()} records</p></a>
    </div></div>`;
}

// ---------- sources & method ----------
async function sources() {
  const vols = await loadIndex('volumes');
  main.innerHTML = `<div class="page"><h1>Sources</h1>
    <p class="lede">The reference works read so far. Every fact on this site cites one of them by title and book page.</p>
    ${vols.length ? `<div class="tbl-wrap"><table><thead><tr><th>Title</th><th>Year</th><th>Pages</th><th>Status</th><th>Completed</th></tr></thead><tbody>
      ${vols.map(v => `<tr><td><a href="#volumes/${esc(v.id)}">${esc(v.title)}</a></td><td>${esc(v.year)}</td><td class="n">${esc(v.pages)}</td><td>${esc(v.status)}</td><td>${esc(fmtDate(v.completed))}</td></tr>`).join('')}
    </tbody></table></div>` : empty('No volumes yet', 'Volumes are listed here once they have been read, reconciled and audited.')}</div>`;
}
function method() {
  main.innerHTML = `<div class="page prose"><h1>Data &amp; method</h1>
    <p class="lede">How the reference works become the records on this site.</p>
    <h2>Sources</h2>
    <p>Everything here comes from the reference works listed under <a href="#sources">Sources</a>, and nothing else. No outside databases, no background knowledge and no hand-added facts. The single exception is location: places named in the sources are located with OpenStreetMap, and each coordinate records the OpenStreetMap feature it came from and how precise the match is.</p>
    <h2>Citations</h2>
    <p>Every fact is cited to the volume title and the book page, the page number printed in the book. Where a book's page number could not be read and had to be inferred from the neighbouring pages, the citation is flagged.</p>
    <h2>Reading</h2>
    <ul>
      <li>Every page is read in full and in context: who is writing, about which command, on what date. Facts are not pulled out by keyword or pattern matching.</li>
      <li>Two independent readings of each page are compared line by line against the text, and every disagreement is settled by re-reading the page.</li>
      <li>OCR errors are read through, with both the printed text and its reading kept.</li>
    </ul>
    <h2>Reconciliation and audit</h2>
    <ul>
      <li>Each new volume is matched against everything already read, by reading the records rather than by name-similarity scores.</li>
      <li>After every volume the whole dataset is audited: every record is read for duplicates, wrongly merged records, internal consistency and gaps in each unit's, formation's and person's history. Nothing is sampled.</li>
      <li>Where sources disagree, both versions are kept, with the preferred one marked and the reason given.</li>
    </ul>
    <h2>Limits</h2>
    <p>The site can only be as complete as the volumes read so far. A missing unit, battle or fact usually means no volume read yet covers it.</p></div>`;
}

// ---------- global search ----------
const SEARCH_FILES = [['events', 'events', 'Event'], ['units', 'units', 'Unit'], ['formations', 'formations', 'Formation'], ['persons', 'persons', 'Person'],
  ['vessels', 'vessels', 'Vessel'], ['campaigns', 'campaigns', 'Campaign'], ['areas', 'areas', 'Department'], ['orgs', 'orgs', 'Government or office'], ['places', 'places', 'Place']];
const qbox = $('#q'), pop = $('#searchpop');
let sel = -1;
qbox.addEventListener('input', async () => {
  const q = qbox.value.trim().toLowerCase();
  if (q.length < 2) { pop.hidden = true; return; }
  const out = [];
  for (const [file, kind, label] of SEARCH_FILES) {
    for (const r of await loadIndex(file)) {
      const nm = String(r.name || ''), vars = String(r.variants || '');
      if (nm.toLowerCase().includes(q) || vars.toLowerCase().includes(q)) out.push({kind: file === 'formations' && r.service === 'navy' ? 'formations' : kind, id: r.id, name: nm, label, d: r.d0});
      if (out.length > 60) break;
    }
  }
  sel = -1;
  pop.innerHTML = out.length ? out.slice(0, 40).map(o => `<a href="#${o.kind}/${esc(o.id)}"><span>${esc(o.name)}</span><span class="t">${esc(o.label)}${o.d ? ' · ' + esc(String(o.d).slice(0, 4)) : ''}</span></a>`).join('')
    : `<p class="muted" style="padding:8px 10px;margin:0">${Object.values(S.idx).some(a => a.length) ? 'No matches.' : 'Nothing to search yet.'}</p>`;
  pop.hidden = false;
});
qbox.addEventListener('keydown', e => {
  const items = [...pop.querySelectorAll('a')];
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(items.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); items.forEach((a, i) => a.classList.toggle('on', i === sel)); }
  else if (e.key === 'Enter' && items[Math.max(0, sel)]) { location.hash = items[Math.max(0, sel)].getAttribute('href'); pop.hidden = true; qbox.blur(); }
  else if (e.key === 'Escape') pop.hidden = true;
});
document.addEventListener('click', e => { if (!pop.contains(e.target) && e.target !== qbox) pop.hidden = true; });
pop.addEventListener('click', () => pop.hidden = true);

// ---------- theme ----------
$('#theme').addEventListener('click', () => {
  const root = document.documentElement;
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('cw5-theme', root.dataset.theme); } catch (e) {}
});

// ---------- boot ----------
addEventListener('hashchange', route);
loadManifest().then(route);
})();
