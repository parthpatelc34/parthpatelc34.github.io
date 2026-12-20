/* The trans-Atlantic slave trade in data. Reads data/voyages.json (built by tools/build.py
   from the Trans-Atlantic Slave Trade Database) and draws every view client-side. */
'use strict';

const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const nf = new Intl.NumberFormat('en-US');
const fmt = n => n == null || isNaN(n) ? '–' : nf.format(Math.round(n));
const pct = (n, d = 1) => n == null || !isFinite(n) ? '–' : (n * 100).toFixed(d) + '%';
const big = n => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 1 : 2) + ' million' : fmt(n);
const sum = (a, f) => a.reduce((s, x) => s + (f(x) || 0), 0);
// Canvas cannot read light-dark() colours: resolve any CSS colour to rgb() through a probe element.
const rc = (() => { const p = document.createElement('i'); p.style.display = 'none'; const m = new Map();
  return v => { if (m.has(v)) return m.get(v); if (!p.isConnected) document.body.append(p); p.style.color = v.startsWith('--') ? `var(${v})` : v; const c = getComputedStyle(p).color; m.set(v, c); return c; }; })();
const css = v => rc(v);
// One colour per flag everywhere on the site. Red is kept for deaths.
const FLAG_COL = {7: '--c1', 6: '--c4', 10: '--c3', 9: '--c5', 8: '--c6', 3: '--c7'};
const flagCol = f => rc(FLAG_COL[f] || '--c8');
// categorical palette; --c2 (red) is left out because red means deaths
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches, dur = ms => RM ? 0 : ms;
const PAL = ['--c1', '--c3', '--c4', '--c5', '--c6', '--c7', '--c8'];
const SV = id => `https://www.slavevoyages.org/voyage/${id}/variables`;

let V = [], L = null, LAND = null;
const F = {y0: 1514, y1: 1866, flag: '', emb: '', dis: ''};

/* ---------- lookups ---------- */
const placeName = c => c ? (L.places[c]?.[0] || 'Unknown place') : 'Unknown';
const regionOf = c => c ? Math.floor(c / 100) * 100 : null;
const regionName = r => r ? (L.regions[r]?.[0] || 'Unknown region') : 'Unknown';
const broadOf = c => c ? Math.floor(c / 10000) * 10000 : null;
const broadName = b => b ? (L.broad[b]?.[0] || 'Unknown') : 'Unknown';
const flagName = f => f ? (L.flags[f] || 'Unknown') : 'Unknown';
const AFR = [60100, 60200, 60300, 60400, 60500, 60600, 60700, 60800];
const AFR_SHORT = {60100: 'Senegambia', 60200: 'Sierra Leone', 60300: 'Windward Coast', 60400: 'Gold Coast', 60500: 'Bight of Benin',
  60600: 'Bight of Biafra', 60700: 'West Central Africa', 60800: 'Southeast Africa', 60900: 'Africa, region unknown'};
const afrName = r => AFR_SHORT[r] || regionName(r);
const LANDB = [20000, 30000, 40000, 50000, 10000, 60000];

/* ---------- loading ---------- */
async function load() {
  const [cols, lk] = await Promise.all([fetch('data/voyages.json').then(r => r.json()), fetch('data/lookup.json').then(r => r.json())]);
  L = lk;
  const keys = Object.keys(cols), n = cols.id.length;
  V = new Array(n);
  for (let i = 0; i < n; i++) {
    const o = {};
    for (const k of keys) o[k] = cols[k][i];
    o.br = regionOf(o.buy); o.lr = regionOf(o.land); o.lb = broadOf(o.land);
    o.lost = o.emb != null && o.dis != null ? Math.max(0, o.emb - o.dis) : null;
    V[i] = o;
  }
  setupFilters();
  addEventListener('hashchange', route);
  route();
  loadText();
}
/* Owners and sources arrive in a second, smaller file after the first page has drawn. */
let textP = null, textReady = false;
function loadText() {
  return textP || (textP = fetch('data/voyages_text.json').then(r => r.json()).then(t => {
    for (const k in t) for (let i = 0; i < V.length; i++) V[i][k] = t[k][i];
    textReady = true;
  }));
}
const NEEDS_TEXT = new Set(['voyages', 'voyage', 'ships']);

/* ---------- filters ---------- */
function setupFilters() {
  const flags = d3.rollups(V, v => v.length, d => d.flag).filter(d => d[0]).sort((a, b) => b[1] - a[1]);
  $('#fflag').insertAdjacentHTML('beforeend', flags.map(([f, c]) => `<option value="${f}">${esc(flagName(f))} (${fmt(c)})</option>`).join(''));
  $('#femb').insertAdjacentHTML('beforeend', [...AFR, 60900].map(r => `<option value="${r}">${esc(afrName(r))}</option>`).join(''));
  $('#fdis').insertAdjacentHTML('beforeend', LANDB.map(b => `<option value="${b}">Landed in ${esc(broadName(b))}</option>`).join(''));
  try { Object.assign(F, JSON.parse(sessionStorage.getItem('stF') || '{}')); } catch (e) {}
  const sync = () => { $('#fy0').value = F.y0; $('#fy1').value = F.y1; $('#fflag').value = F.flag; $('#femb').value = F.emb; $('#fdis').value = F.dis; };
  sync();
  const upd = () => {
    let y0 = +$('#fy0').value || 1514, y1 = +$('#fy1').value || 1866;
    y0 = Math.max(1514, Math.min(1866, y0)); y1 = Math.max(y0, Math.min(1866, y1));
    Object.assign(F, {y0, y1, flag: $('#fflag').value, emb: $('#femb').value, dis: $('#fdis').value});
    sessionStorage.setItem('stF', JSON.stringify(F));
    route();
  };
  for (const id of ['fy0', 'fy1', 'fflag', 'femb', 'fdis']) $('#' + id).addEventListener('change', upd);
  $('#fclr').addEventListener('click', () => { Object.assign(F, {y0: 1514, y1: 1866, flag: '', emb: '', dis: ''}); sync(); upd(); });
}
const filtered = () => F.y0 > 1514 || F.y1 < 1866 || F.flag || F.emb || F.dis;
function FV(opt = {}) {
  const fl = +F.flag, em = +F.emb, di = +F.dis;
  return V.filter(v => v.yr >= F.y0 && v.yr <= F.y1 && (!fl || v.flag === fl) && (!em || v.br === em) && (!di || v.lb === di) && (!opt.only || opt.only(v)));
}
function filterNote(list) {
  $('#fclr').hidden = !filtered();
  const bits = [];
  if (F.y0 > 1514 || F.y1 < 1866) bits.push(`${F.y0}–${F.y1}`);
  if (F.flag) bits.push(flagName(+F.flag) + ' flag');
  if (F.emb) bits.push('from ' + afrName(+F.emb));
  if (F.dis) bits.push('to ' + broadName(+F.dis));
  $('#fnote').textContent = filtered() ? `Showing ${fmt(list.length)} of ${fmt(V.length)} voyages: ${bits.join(', ')}` : '';
}

/* ---------- routing ---------- */
const VIEWS = {overview, voyages, voyage, passage, people, resistance, routes, ports, port, flags: flagsView, ships, abolition, sources, about};
function route() {
  if (route.cleanup) { route.cleanup(); route.cleanup = null; }
  const [name, arg] = decodeURIComponent(location.hash.slice(1) || 'map').split('/');
  const fn = VIEWS[name] || VIEWS.map;
  const navName = name === 'voyage' ? 'voyages' : name === 'port' ? 'ports' : name;
  document.querySelectorAll('nav a').forEach(a => a.getAttribute('href') === '#' + navName ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  { const cur = document.querySelector('nav a[aria-current]'), nav = cur?.parentElement; if (cur && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = cur.offsetLeft - (nav.clientWidth - cur.offsetWidth) / 2; }
  $('#filters').hidden = ['about', 'voyage'].includes(name);
  { const links = [...document.querySelectorAll('nav a')], i = links.findIndex(a => a.getAttribute('href') === '#' + navName);
    const lk = (a, cls, lab) => a ? `<a class="${cls}" href="${a.getAttribute('href')}"><small>${lab}</small>${esc(a.textContent)}</a>` : '<span></span>';
    $('#pnav').innerHTML = i < 0 ? '' : lk(links[i - 1], 'prev', '← Previous') + lk(links[i + 1], 'next', 'Next →'); }
  const el = $('#view');
  el.innerHTML = '';
  hideTip();
  if (NEEDS_TEXT.has(name) && !textReady) { el.innerHTML = '<p class="note">Loading…</p>'; const h = location.hash; loadText().then(() => { if (location.hash === h) route(); }); return; }
  fn(el, arg);
  if (route.done) { $('#main').focus({preventScroll: true}); scrollTo(0, 0); }
  route.done = true;
}

/* ---------- tooltip ---------- */
function showTip(ev, html) {
  const t = $('#tip'); t.innerHTML = html; t.hidden = false;
  const r = t.getBoundingClientRect();
  t.style.left = Math.min(innerWidth - r.width - 8, ev.clientX + 14) + 'px';
  t.style.top = Math.min(innerHeight - r.height - 8, ev.clientY + 14) + 'px';
}
const hideTip = () => { $('#tip').hidden = true; };

/* ---------- chart helpers ---------- */
function frame(el, {w = 760, h = 300, ml = 58, mr = 16, mt = 12, mb = 30} = {}) {
  const cw = el.clientWidth; // draw at real size on narrow screens so text stays legible
  if (cw) { if (cw < w) { h = Math.round(Math.max(200, h * Math.sqrt(cw / w))); ml = Math.min(ml, 44); } w = cw; }
  const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img');
  svg.node()._dims = {W: w - ml - mr, H: h - mt - mb};
  return {svg, g: svg.append('g').attr('transform', `translate(${ml},${mt})`), W: w - ml - mr, H: h - mt - mb};
}
function fig(parent, title, cap) {
  const d = document.createElement('figure'); d.className = 'fig';
  d.innerHTML = (title ? `<h3>${title}</h3>` : '') + '<div class="plot"></div>' + (cap ? `<figcaption class="cap">${cap}</figcaption>` : '');
  parent.append(d);
  return d.querySelector('.plot');
}
const legend = items => `<div class="legend">${items.map(([lab, col, cls]) => `<span><i class="${cls || ''}" style="${col ? 'background:' + col : ''}"></i>${esc(lab)}</span>`).join('')}</div>`;
const yfmt = d => d >= 1e6 ? d / 1e6 + 'M' : d >= 1e3 ? d / 1e3 + 'k' : d;

/* Stacked bars over time: rows [{x, k1, k2…}], keys, colours. */
function stackBars(el, rows, keys, cols, {label = 'people', step = 5, desc = '', h = 300, w = 760, tip} = {}) {
  const {svg, g, W, H} = frame(el, {h, w});
  svg.attr('aria-label', desc);
  const x = d3.scaleLinear().domain([d3.min(rows, d => d.x), d3.max(rows, d => d.x) + step]).range([0, W]);
  const st = d3.stack().keys(keys)(rows);
  const y = d3.scaleLinear().domain([0, d3.max(st.at(-1), d => d[1]) || 1]).nice().range([H, 0]);
  g.append('g').attr('class', 'grid').call(d3.axisLeft(y).ticks(5).tickSize(-W).tickFormat('')).call(a => a.select('.domain').remove());
  const bw = Math.max(1, x(rows[0].x + step) - x(rows[0].x) - 1);
  g.selectAll('g.s').data(st).join('g').attr('fill', (d, i) => cols[i])
    .selectAll('rect').data(d => d.map(p => (p.key = d.key, p))).join('rect')
    .attr('x', d => x(d.data.x)).attr('width', bw).attr('y', d => y(d[1])).attr('height', d => Math.max(0, y(d[0]) - y(d[1])))
    .on('mousemove', (ev, d) => showTip(ev, tip ? tip(d) : `<b>${d.data.x}–${d.data.x + step - 1}</b><br>${esc(d.key)}: ${fmt(d[1] - d[0])} ${label}`))
    .on('mouseleave', hideTip);
  g.append('g').attr('class', 'axis').attr('transform', `translate(0,${H})`).call(d3.axisBottom(x).ticks(W < 400 ? 4 : 8).tickFormat(d3.format('d')));
  g.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(5).tickFormat(yfmt));
}

/* Lines over time: series [{name, col, pts:[[x,y]]}] */
function lines(el, series, {yf = d => d, ymax, desc = '', h = 280, yl = '', w = 760} = {}) {
  const {svg, g, W, H} = frame(el, {h, w});
  svg.attr('aria-label', desc);
  const all = series.flatMap(s => s.pts);
  const x = d3.scaleLinear().domain(d3.extent(all, d => d[0])).range([0, W]);
  const y = d3.scaleLinear().domain([0, ymax ?? d3.max(all, d => d[1])]).nice().range([H, 0]);
  g.append('g').attr('class', 'grid').call(d3.axisLeft(y).ticks(5).tickSize(-W).tickFormat('')).call(a => a.select('.domain').remove());
  for (const s of series) {
    g.append('path').datum(s.pts).attr('fill', 'none').attr('stroke', s.col).attr('stroke-width', 2.2).attr('stroke-dasharray', s.dash || null)
      .attr('d', d3.line().defined(d => d[1] != null).x(d => x(d[0])).y(d => y(d[1])));
    g.selectAll(null).data(s.pts.filter(p => p[1] != null)).join('circle').attr('r', 3.2).attr('fill', s.col)
      .attr('cx', d => x(d[0])).attr('cy', d => y(d[1]))
      .on('mousemove', (ev, d) => showTip(ev, `<b>${esc(s.name)}</b><br>${d[2] || d[0]}: ${yf(d[1])}${d[3] ? '<br>' + d[3] : ''}`)).on('mouseleave', hideTip);
  }
  g.append('g').attr('class', 'axis').attr('transform', `translate(0,${H})`).call(d3.axisBottom(x).ticks(W < 400 ? 4 : 8).tickFormat(d3.format('d')));
  g.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(5).tickFormat(yf));
  if (yl) g.append('text').attr('class', 'axis').attr('x', 4).attr('y', -2).attr('font-size', 12).attr('fill', css('--mute')).text(yl);
}

/* Horizontal bar list in HTML. items [{label, href, v, note}] */
function barList(items, {d = false, f = fmt} = {}) {
  const m = d3.max(items, i => i.v) || 1;
  return `<div class="bars">${items.map(i => `<div class="row"><span title="${esc(i.label)}">${i.href ? `<a href="${i.href}">${esc(i.label)}</a>` : esc(i.label)}</span>
    <div><div class="bar${d ? ' d' : ''}" style="width:${Math.max(0, i.v / m * 100).toFixed(1)}%"></div></div><span class="n" style="text-align:right">${f(i.v)}${i.note ? ' <span class="note">' + i.note + '</span>' : ''}</span></div>`).join('')}</div>`;
}

const bin = (y, s) => Math.floor(y / s) * s;
function byBin(list, step, f) {
  const lo = bin(d3.min(list, v => v.yr) ?? F.y0, step), hi = bin(d3.max(list, v => v.yr) ?? F.y1, step);
  const m = d3.group(list, v => bin(v.yr, step)), out = [];
  for (let x = lo; x <= hi; x += step) out.push(f(m.get(x) || [], x));
  return out;
}
const QC = [[1514, 1600], [1601, 1650], [1651, 1675], [1676, 1700], [1701, 1725], [1726, 1750], [1751, 1775], [1776, 1800], [1801, 1825], [1826, 1850], [1851, 1866]];
const per = y => QC.find(([a, b]) => y >= a && y <= b);

/* ---------- views ---------- */
function head(el, kicker, title, lede) {
  el.insertAdjacentHTML('beforeend', `<p class="kicker">${kicker}</p><h1>${title}</h1>${lede ? `<p class="lede">${lede}</p>` : ''}`);
}
function empty(el, list) {
  if (list.length) return false;
  el.insertAdjacentHTML('beforeend', '<p class="panel">No voyages match these filters. <button type="button" onclick="document.getElementById(\'fclr\').click()">Clear the filters</button></p>');
  return true;
}

function overview(el) {
  const list = FV(); filterNote(list);
  head(el, 'The trade over time', 'Three and a half centuries, 36,108 voyages',
    'Between 1514 and 1866, European and American ships carried enslaved African men, women and children across the Atlantic. This database documents the voyages we know of: their ships, routes and captains, and how many people were forced aboard and how many survived to be sold.');
  if (empty(el, list)) return;
  const emb = sum(list, v => v.emb), dis = sum(list, v => v.dis), lost = sum(list, v => v.lost);
  const withEmb = list.filter(v => v.emb != null).length;
  el.insertAdjacentHTML('beforeend', `<div class="stats">
    <div class="stat"><b>${fmt(list.length)}</b><span>documented voyages</span></div>
    <div class="stat"><b>${big(emb)}</b><span>people forced aboard in Africa<sup>*</sup></span></div>
    <div class="stat"><b>${big(dis)}</b><span>people landed alive<sup>*</sup></span></div>
    <div class="stat d"><b>${big(lost)}</b><span>died before landing<sup>*</sup>, about ${pct(lost / emb, 0)} of those taken</span></div></div>
    <p class="note">* Most voyage records do not give every count. These totals use the database's imputed figures, which fill gaps from similar voyages (${fmt(withEmb)} of these voyages have an imputed embarkation figure). They cover documented voyages only: the database's editors estimate that about 12.5 million people were embarked in all. See <a href="#sources">How sure are we?</a></p>`);

  const top = d3.rollups(list, v => sum(v, x => x.emb), v => v.flag).sort((a, b) => b[1] - a[1]).map(d => d[0]).filter(f => FLAG_COL[f]);
  const keys = [...top.map(flagName), 'Other or unknown'];
  const rows = byBin(list, 5, (vs, x) => {
    const o = {x}; keys.forEach(k => o[k] = 0);
    for (const v of vs) { const k = top.includes(v.flag) ? flagName(v.flag) : 'Other or unknown'; o[k] += v.emb || 0; }
    return o;
  });
  const p1 = fig(el, 'People embarked in Africa, five years at a time, by the flag of the ship',
    'Imputed numbers embarked. Hover a bar for the figure. The trade peaked in the 1780s and again in the late 1820s, when it was already illegal for most flags.');
  const fcols = [...top.map(flagCol), css('--c8')];
  p1.insertAdjacentHTML('beforebegin', legend(keys.map((k, i) => [k, fcols[i]])));
  stackBars(p1, rows, keys, fcols, {desc: 'Stacked bars of people embarked per five years by flag'});

  const lr = byBin(list, 5, (vs, x) => [x + 2, sum(vs, v => v.emb), sum(vs, v => v.dis)]);
  const p2 = fig(el, 'Taken, and landed alive', 'The gap between the two lines is the number who died on the Middle Passage, five years at a time.');
  p2.insertAdjacentHTML('beforebegin', legend([['Embarked in Africa', css('--emb')], ['Landed in the Americas', css('--dis')]]));
  lines(p2, [{name: 'Embarked', col: css('--emb'), pts: lr.map(d => [d[0], d[1], `${d[0] - 2}–${d[0] + 2}`])},
             {name: 'Landed', col: css('--dis'), pts: lr.map(d => [d[0], d[2], `${d[0] - 2}–${d[0] + 2}`])}], {yf: yfmt, desc: 'Lines of embarked and landed per five years', h: 220});

  // Findings computed from whatever is filtered.
  const dec = d3.rollups(list, v => sum(v, x => x.emb), v => bin(v.yr, 10)).sort((a, b) => b[1] - a[1])[0];
  const lb = d3.rollups(list, v => sum(v, x => x.dis), v => v.lb).filter(d => d[0]).sort((a, b) => b[1] - a[1]);
  const ar = d3.rollups(list.filter(v => v.br && v.br !== 60900), v => sum(v, x => x.emb), v => v.br).sort((a, b) => b[1] - a[1]);
  const after = list.filter(v => v.yr >= 1808);
  el.insertAdjacentHTML('beforeend', `<h2>What the records show</h2><div class="grid4">
    <div class="story"><h3>The busiest decade</h3><p>The ${dec[0]}s saw ${big(dec[1])} people embarked, more than any other decade in this selection.</p></div>
    ${lb[0] ? `<div class="story"><h3>Where most were taken</h3><p>${lb[0][0] === 30000 ? 'The ' : ''}${esc(broadName(lb[0][0]))} received ${pct(lb[0][1] / dis, 0)} of those who survived the crossing, ${big(lb[0][1])} people. <a href="#routes">See every route</a>.</p></div>` : ''}
    ${ar[0] ? `<div class="story"><h3>The largest source</h3><p>Of voyages whose African region is known, those from ${esc(afrName(ar[0][0]))} carried the most people: ${big(ar[0][1])}.</p></div>` : ''}
    ${after.length ? `<div class="story"><h3>After abolition</h3><p>${fmt(after.length)} voyages sailed from 1808 onward, after Britain and the United States banned the trade, carrying ${big(sum(after, v => v.emb))} people. <a href="#abolition">How the trade was suppressed</a>.</p></div>` : ''}
  </div>`);
}

/* The map view lives in map.js. */

/* ---------- voyages table ---------- */
const COLS = [
  ['yr', 'Year', 'n'], ['ship', 'Vessel'], ['cap', 'Captain'], ['flag', 'Flag'], ['buy', 'Bought captives at'], ['land', 'Landed at'],
  ['emb', 'Embarked', 'n'], ['dis', 'Landed', 'n'], ['lost', 'Died', 'n'], ['f2', 'Outcome'],
];
const outcomeShort = {1: 'Landed in the Americas', 2: 'No captives taken', 3: 'Landed in Africa or Europe', 4: 'Perished with the ship', 5: 'Embarked; fate unknown', 6: 'No information', 7: 'Not landed in the Americas'};
const numCell = (rec, imp) => rec != null ? fmt(rec) : imp != null ? `<span class="imp" title="Imputed estimate">${fmt(imp)}</span>` : '–';

function voyages(el, arg) {
  const params = new URLSearchParams(arg || '');
  const st = voyages.st || (voyages.st = {sort: 'yr', dir: 1, page: 0, q: ''});
  if (params.has('q')) { st.q = params.get('q'); st.page = 0; }
  head(el, 'Every voyage', 'The voyages, one by one',
    'Every documented voyage in the database. Search by vessel, captain, owner or place, sort any column, and open a voyage for its full record.');
  el.insertAdjacentHTML('beforeend', `<div class="ctl"><input id="vq" type="search" placeholder="Vessel, captain, owner or port" aria-label="Search the voyages" value="${esc(st.q)}" style="min-width:min(100%,340px)">
    <select id="vres" aria-label="Show only"><option value="">All voyages</option><option value="res">With recorded resistance</option><option value="per">Ship lost with captives aboard</option><option value="hi">Over 20% died on board</option></select>
    <button type="button" id="vcsv">Download CSV</button></div>
    <p class="note">Recorded numbers are shown in plain type. <span class="imp">Italic</span> numbers are the database's imputed estimates, used where the sources give no count.</p>
    <div class="tablewrap"><table class="vt"><thead><tr>${COLS.map(([k, l, c]) => `<th class="${c || ''}" aria-sort="none"><button data-k="${k}">${l}</button></th>`).join('')}</tr></thead><tbody id="vtb"></tbody></table></div>
    <div class="pager"><button type="button" id="vprev">Previous</button><span id="vpg" class="note"></span><button type="button" id="vnext">Next</button></div>`);
  $('#vres').value = st.only || '';
  let list = [];
  const get = (v, k) => k === 'emb' ? (v.embR ?? v.emb) : k === 'dis' ? (v.disR ?? v.dis) : k === 'buy' ? placeName(v.buy) : k === 'land' ? placeName(v.land) : k === 'flag' ? flagName(v.flag) : v[k];
  function build() {
    const q = st.q.trim().toLowerCase();
    const only = {res: v => v.res, per: v => v.f2 === 4, hi: v => v.died != null && v.tmort > 0 && v.died / v.tmort > .2}[st.only];
    list = FV({only: v => (!only || only(v)) && (!q || (v.ship + '|' + v.cap + '|' + v.own + '|' + placeName(v.buy) + '|' + placeName(v.land) + '|' + v.id).toLowerCase().includes(q))});
    filterNote(list);
    const {sort, dir} = st;
    list.sort((a, b) => { const x = get(a, sort), y = get(b, sort); return (x == null) - (y == null) || (x < y ? -dir : x > y ? dir : 0) || a.yr - b.yr; });
    draw();
  }
  function draw() {
    const pages = Math.max(1, Math.ceil(list.length / 25)); st.page = Math.min(st.page, pages - 1);
    const rows = list.slice(st.page * 25, st.page * 25 + 25);
    $('#vtb').innerHTML = rows.map(v => `<tr class="click" data-id="${v.id}"><td class="n">${v.yr}</td><td><a href="#voyage/${v.id}">${esc(v.ship || 'Unnamed')}</a></td><td title="${esc(v.cap)}">${esc(v.cap)}</td><td>${esc(flagName(v.flag))}</td>
      <td title="${esc(placeName(v.buy))}">${esc(placeName(v.buy))}</td><td title="${esc(placeName(v.land))}">${esc(placeName(v.land))}</td><td class="n">${numCell(v.embR, v.emb)}</td><td class="n">${numCell(v.disR, v.dis)}</td>
      <td class="n">${v.lost != null ? `<span class="${v.diedR != null ? '' : 'imp'}">${fmt(v.diedR ?? v.lost)}</span>` : '–'}</td><td>${v.res ? '<span class="badge d">Resistance</span> ' : ''}${esc(outcomeShort[v.f2] || '')}</td></tr>`).join('')
      || '<tr><td colspan="10">No voyages match.</td></tr>';
    $('#vpg').textContent = `${fmt(list.length)} voyages · page ${st.page + 1} of ${fmt(pages)}`;
    $('#vprev').disabled = st.page === 0; $('#vnext').disabled = st.page >= pages - 1;
    el.querySelectorAll('th').forEach((th, i) => th.setAttribute('aria-sort', COLS[i][0] === st.sort ? (st.dir > 0 ? 'ascending' : 'descending') : 'none'));
  }
  let tm;
  $('#vq').addEventListener('input', e => { clearTimeout(tm); tm = setTimeout(() => { st.q = e.target.value; st.page = 0; build(); }, 200); });
  $('#vres').addEventListener('change', e => { st.only = e.target.value; st.page = 0; build(); });
  el.querySelector('thead').addEventListener('click', e => { const k = e.target.closest('button')?.dataset.k; if (!k) return; st.dir = st.sort === k ? -st.dir : (COLS.find(c => c[0] === k)[2] ? -1 : 1); st.sort = k; st.page = 0; build(); });
  $('#vprev').addEventListener('click', () => { st.page--; draw(); });
  $('#vnext').addEventListener('click', () => { st.page++; draw(); });
  $('#vtb').addEventListener('click', e => { if (e.target.closest('a')) return; const id = e.target.closest('tr')?.dataset.id; if (id) location.hash = 'voyage/' + id; });
  $('#vcsv').addEventListener('click', () => {
    const hd = ['voyage_id', 'year', 'vessel', 'captain', 'flag', 'port_of_departure', 'place_of_purchase', 'place_of_landing', 'embarked_recorded', 'embarked_imputed', 'landed_recorded', 'landed_imputed', 'deaths_imputed', 'outcome', 'resistance'];
    const q = s => `"${String(s ?? '').replace(/"/g, '""')}"`;
    const body = list.map(v => [v.id, v.yr, v.ship, v.cap, flagName(v.flag), placeName(v.dep), placeName(v.buy), placeName(v.land), v.embR, v.emb, v.disR, v.dis, v.died, outcomeShort[v.f2], v.res ? L.resist[v.res] : ''].map(q).join(','));
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([hd.join(',') + '\n' + body.join('\n')], {type: 'text/csv'}));
    a.download = 'slave-voyages.csv'; a.click();
  });
  build();
}

function voyage(el, id) {
  const v = V.find(x => x.id === +id);
  if (!v) { el.innerHTML = '<p>No voyage with that number. <a href="#voyages">Back to every voyage</a></p>'; return; }
  const rate = v.died != null && v.tmort ? v.died / v.tmort : null;
  const row = (k, val) => val == null || val === '' ? '' : `<dt>${k}</dt><dd>${val}</dd>`;
  const pl = c => c ? `<a href="#port/${c}">${esc(placeName(c))}</a> <span class="note">${esc(regionName(regionOf(c)))}</span>` : null;
  el.innerHTML = `<p class="kicker"><a href="#voyages">Every voyage</a> · Voyage ${v.id}</p><h1>${esc(v.ship || 'Unnamed vessel')}, ${v.yr}</h1>
    <p class="lede">${esc(flagName(v.flag))} vessel${v.cap ? ', captain ' + esc(v.cap) : ''}. ${v.emb != null ? `About ${fmt(v.embR ?? v.emb)} African people were forced aboard` : 'The number of captives is not known'}${v.dis != null ? `; ${fmt(v.disR ?? v.dis)} were landed alive` : ''}.</p>
    ${v.res ? `<p class="panel"><span class="badge d">Resistance</span> ${esc(L.resist[v.res])}.</p>` : ''}
    <div class="grid2"><div><h3>The voyage</h3><dl class="kv">
      ${row('Year of arrival', v.yr)}${row('Vessel', esc(v.ship))}${row('Flag', esc(flagName(v.flag)))}${row('Rig', esc(L.rigs[v.rig]))}
      ${row('Tonnage', v.ton != null ? fmt(v.ton) + ' tons <span class="note">(standardized)</span>' : null)}${row('Guns', v.guns)}
      ${row('Captain', esc(v.cap))}${row('Owners', esc(v.own))}${row('Crew at outset', v.crew)}${row('Crew deaths', v.crewD)}
      ${row('Sailed from', pl(v.dep))}${row('Bought captives at', pl(v.buy))}${row('Landed captives at', pl(v.land))}
      ${row('Middle Passage', v.days != null ? v.days + ' days' : null)}${row('Outcome', esc(L.fates[v.fate]))}${row('For the captives', esc(L.fate2[v.f2]))}
    </dl></div><div><div class="mapbox vmap" id="vmap" role="img" aria-label="Map of this voyage's route"></div><div id="vmapk" class="legend"></div><h3>The people aboard</h3><dl class="kv">
      ${row('Embarked, recorded', v.embR != null ? fmt(v.embR) : null)}${row('Embarked, imputed', v.emb != null ? fmt(v.emb) : null)}
      ${row('Landed, recorded', v.disR != null ? fmt(v.disR) : null)}${row('Landed, imputed', v.dis != null ? fmt(v.dis) : null)}
      ${row('Died on the crossing, recorded', v.diedR != null ? fmt(v.diedR) : null)}${row('Died, imputed', v.died != null ? fmt(v.died) : null)}
      ${row('Death rate', rate != null ? pct(rate) : null)}${row('Children', v.child != null ? pct(v.child, 0) + ' of those counted' : null)}
      ${row('Male', v.male != null ? pct(v.male, 0) + ' of those counted' : null)}
    </dl>
    <p><button type="button" class="primary" onclick="watchView.pin=${v.id};watchView.t=0;location.hash='map/${v.yr}'">Watch it sail on the map</button></p>
    <h3>Sources</h3><p>${v.nsrc} source${v.nsrc === 1 ? '' : 's'} cited${v.src ? `, the first being <i>${esc(v.src)}</i>` : ''}. The full record, with every source and variable, is at <a href="${SV(v.id)}" rel="noopener">SlaveVoyages, voyage ${v.id}</a>.</p></div></div>`;
  const same = V.filter(x => x.ship && x.ship === v.ship && x.id !== v.id && Math.abs(x.yr - v.yr) < 25 && x.flag === v.flag);
  if (same.length) el.insertAdjacentHTML('beforeend', `<h3>Other voyages by a ${esc(flagName(v.flag))} vessel named ${esc(v.ship)}</h3><p class="note">Within 25 years. Many vessels shared names, so these may not be the same ship.</p>
    <ul class="cols">${same.slice(0, 30).map(x => `<li><a href="#voyage/${x.id}">${x.yr}</a>${x.cap ? ', ' + esc(x.cap) : ''}: ${esc(placeName(x.buy))} to ${esc(placeName(x.land))}${x.emb != null ? `, ${fmt(x.embR ?? x.emb)} embarked` : ''}</li>`).join('')}</ul>`);
  voyageMap(v);
  voyageNames(v, el);
}

/* Small route map on a voyage page: port of departure → place of purchase → place of landing (region centres). */
async function voyageMap(v) {
  if (!LAND) LAND = await fetch('geo/land50.json').then(r => r.json());
  const box = $('#vmap'); if (!box) return;
  const at = c => c ? L.regions[regionOf(c)]?.[2] : null;
  const stops = [[v.dep, 'Sailed from', css('--c8')], [v.buy, 'Captives taken aboard', css('--died')], [v.land, 'Captives landed', css('--dis')]]
    .map(([c, lab, col]) => ({c, lab, col, p: at(c)})).filter(s => s.p);
  if (stops.length < 2) { box.remove(); $('#vmapk').remove(); return; }
  const w = box.clientWidth || 440, h = Math.round(w * 0.62);
  box.style.height = h + 'px'; box.style.aspectRatio = 'auto';
  const pts = stops.map(s => [s.p[1], s.p[0]]);
  const proj = d3.geoNaturalEarth1().fitExtent([[30, 30], [w - 30, h - 30]], {type: 'MultiPoint', coordinates: [...pts, [-80, 5], [15, 5]]});
  const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`);
  svg.append('path').datum(topojson.feature(LAND, LAND.objects.land)).attr('class', 'land').attr('d', d3.geoPath(proj));
  const xy = stops.map(s => proj([s.p[1], s.p[0]]));
  for (let i = 1; i < xy.length; i++) {
    const [a, b] = [xy[i - 1], xy[i]], dx = b[0] - a[0], dy = b[1] - a[1], mp = stops[i - 1].c === v.buy;
    const c = [(a[0] + b[0]) / 2 - dy * 0.18, (a[1] + b[1]) / 2 + dx * 0.18];
    svg.append('path').attr('d', `M${a}Q${c} ${b}`).attr('fill', 'none').attr('stroke', mp ? css('--died') : css('--c8'))
      .attr('stroke-width', 2.5).attr('stroke-dasharray', mp ? null : '4 4');
  }
  svg.selectAll('circle').data(stops).join('circle').attr('cx', (s, i) => xy[i][0]).attr('cy', (s, i) => xy[i][1]).attr('r', 6)
    .attr('fill', s => s.col).attr('stroke', css('--bg')).attr('stroke-width', 2);
  svg.selectAll('text').data(stops).join('text').attr('class', 'mlab').attr('x', (s, i) => xy[i][0]).attr('y', (s, i) => xy[i][1] - 10).attr('text-anchor', 'middle').text(s => placeName(s.c));
  $('#vmapk').innerHTML = stops.map(s => `<span><i style="background:${s.col};border-radius:50%"></i>${s.lab}</span>`).join('') + '<span>Solid red: the Middle Passage. Positions are region centres.</span>';
}

/* ---------- Middle Passage ---------- */
function passage(el) {
  const list = FV(); filterNote(list);
  head(el, 'The Middle Passage', 'Who died on the crossing',
    'Captives were held below deck for weeks or months, in heat and filth, with little food or water. Disease, above all dysentery, killed many; others died of violence or took their own lives. This view uses the voyages for which the database can estimate deaths.');
  if (empty(el, list)) return;
  const m = list.filter(v => v.died != null && v.tmort > 0);
  const rate = vs => { const e = sum(vs, v => v.tmort); return e ? sum(vs, v => v.died) / e : null; };
  el.insertAdjacentHTML('beforeend', `<div class="stats"><div class="stat d"><b>${pct(rate(m))}</b><span>died aboard, on the ${fmt(m.length)} voyages with a death count</span></div>
    <div class="stat d"><b>${big(sum(list, v => v.lost))}</b><span>estimated deaths between embarking and landing, all voyages<sup>*</sup></span></div>
    <div class="stat"><b>${d3.median(list, v => v.days) ?? '–'} days</b><span>median length of the crossing</span></div>
    <div class="stat"><b>${fmt(list.filter(v => v.f2 === 4).length)}</b><span>voyages where the ship was lost with captives aboard</span></div></div>`);

  const byP = QC.map(([a, b]) => { const vs = m.filter(v => v.yr >= a && v.yr <= b); return [(a + b) / 2, vs.length >= 10 ? rate(vs) : null, `${a}–${b}`, `${fmt(vs.length)} voyages`]; });
  const byD = QC.map(([a, b]) => { const vs = list.filter(v => v.yr >= a && v.yr <= b && v.days != null); return [(a + b) / 2, vs.length >= 10 ? d3.median(vs, v => v.days) : null, `${a}–${b}`, `${fmt(vs.length)} voyages`]; });
  const g = document.createElement('div'); g.className = 'grid2'; el.append(g);
  lines(fig(g, 'Share who died, by period', 'Deaths as a share of those embarked, weighted by voyage. Periods with fewer than 10 voyages are left out.'), [{name: 'Died aboard', col: css('--died'), pts: byP}], {yf: d => pct(d, 0), ymax: .3, desc: 'Mortality rate by period', w: 460});
  lines(fig(g, 'Length of the crossing, by period', 'Median days from the African coast to the first landing.'), [{name: 'Median days', col: css('--emb'), pts: byD}], {yf: d => Math.round(d), desc: 'Median voyage length by period', w: 460});

  const ar = [...AFR].map(r => { const vs = m.filter(v => v.br === r); return {label: afrName(r), v: rate(vs), n: vs.length}; }).filter(d => d.n >= 10).sort((a, b) => b.v - a.v);
  const g2 = document.createElement('div'); g2.className = 'grid2'; el.append(g2);
  g2.insertAdjacentHTML('beforeend', `<div><h3>Share who died, by African region</h3><p class="note">Captives from Southeast Africa faced a far longer journey around the Cape of Good Hope; voyages from the Bight of Biafra were also among the deadliest.</p>`
    + barList(ar.map(d => ({label: d.label, v: d.v, note: `${fmt(d.n)} voyages`})), {d: true, f: d => pct(d)}) + '</div>');

  const sc = m.filter(v => v.days != null && v.days < 200);
  const p = fig(g2, 'Longer voyages, more deaths', `Each dot is one voyage (${fmt(sc.length)} with both a length and a death rate). Hover for the vessel; click to open it.`);
  const {svg, g: gg, W, H} = frame(p, {h: 300, w: 460});
  svg.attr('aria-label', 'Scatter of voyage length against mortality');
  const x = d3.scaleLinear().domain([0, 200]).range([0, W]), y = d3.scaleLinear().domain([0, 1]).range([H, 0]);
  gg.append('g').attr('class', 'grid').call(d3.axisLeft(y).ticks(5).tickSize(-W).tickFormat('')).call(a => a.select('.domain').remove());
  gg.selectAll('circle').data(sc).join('circle').attr('cx', v => x(v.days)).attr('cy', v => y(Math.min(1, v.died / v.tmort))).attr('r', 2.4)
    .attr('fill', css('--died')).attr('fill-opacity', .35).style('cursor', 'pointer')
    .on('mousemove', (ev, v) => showTip(ev, `<b>${esc(v.ship)}, ${v.yr}</b><br>${v.days} days · ${pct(v.died / v.tmort)} died (${fmt(v.died)} people)`)).on('mouseleave', hideTip)
    .on('click', (ev, v) => location.hash = 'voyage/' + v.id);
  gg.append('g').attr('class', 'axis').attr('transform', `translate(0,${H})`).call(d3.axisBottom(x).ticks(W < 400 ? 4 : 8).tickFormat(d => d + ' d'));
  gg.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(5).tickFormat(d => pct(d, 0)));

  const worst = m.filter(v => v.tmort >= 100).sort((a, b) => b.died / b.tmort - a.died / a.tmort).slice(0, 10);
  el.insertAdjacentHTML('beforeend', `<h2>The deadliest recorded crossings</h2><p class="note">Voyages with at least 100 people embarked, by the share who died.</p>
    <div class="tablewrap"><table><thead><tr><th class="n">Year</th><th>Vessel</th><th>Route</th><th class="n">Embarked</th><th class="n">Died</th><th class="n">Share</th></tr></thead><tbody>
    ${worst.map(v => `<tr><td class="n">${v.yr}</td><td><a href="#voyage/${v.id}">${esc(v.ship)}</a></td><td>${esc(placeName(v.buy))} → ${esc(placeName(v.land))}</td><td class="n">${fmt(v.tmort)}</td><td class="n">${fmt(v.died)}</td><td class="n">${pct(v.died / v.tmort, 0)}</td></tr>`).join('')}</tbody></table></div>`);
  const cr = list.filter(v => v.crew > 0 && v.crewD != null);
  if (cr.length) el.insertAdjacentHTML('beforeend', `<h2>The crews</h2><p class="prose">Sailors died too, mostly of tropical disease on the African coast: on the ${fmt(cr.length)} voyages that record both crew size and crew deaths, ${pct(sum(cr, v => v.crewD) / sum(cr, v => v.crew))} of the crew died over the whole voyage. Captives, held in chains below deck, had no choice in the matter.</p>`);
}

/* ---------- people ---------- */
function people(el) {
  const list = FV(); filterNote(list);
  head(el, 'Who was taken', 'Men, women and children',
    'Some voyage records count captives by age and sex. Children were anyone judged under about 14 or below a height threshold; the records were kept by the traders, not the people they enslaved.');
  if (empty(el, list)) return;
  const ch = list.filter(v => v.child != null && v.emb), ma = list.filter(v => v.male != null && v.emb);
  const wavg = (vs, k) => { const w = sum(vs, v => v.emb); return w ? sum(vs, v => v[k] * v.emb) / w : null; };
  el.insertAdjacentHTML('beforeend', `<div class="stats"><div class="stat"><b>${pct(wavg(ch, 'child'), 0)}</b><span>were children, on ${fmt(ch.length)} voyages that counted ages</span></div>
    <div class="stat"><b>${pct(wavg(ma, 'male'), 0)}</b><span>were male, on ${fmt(ma.length)} voyages that counted sexes</span></div></div>`);
  const pts = k => QC.map(([a, b]) => { const vs = (k === 'child' ? ch : ma).filter(v => v.yr >= a && v.yr <= b); return [(a + b) / 2, vs.length >= 10 ? wavg(vs, k) : null, `${a}–${b}`, `${fmt(vs.length)} voyages`]; });
  const gp = document.createElement('div'); gp.className = 'grid2'; el.append(gp);
  const p = fig(gp, 'Children and males among captives, by period', 'Weighted by the number embarked. Periods with fewer than 10 counted voyages are left out. The share of children rose sharply in the 1800s.');
  p.insertAdjacentHTML('beforebegin', legend([['Children', css('--c4')], ['Male', css('--c1')]]));
  lines(p, [{name: 'Children', col: css('--c4'), pts: pts('child')}, {name: 'Male', col: css('--c1'), pts: pts('male')}], {yf: d => pct(d, 0), ymax: 1, desc: 'Share of children and males by period', w: 460});
  const ar = AFR.map(r => ({r, c: wavg(ch.filter(v => v.br === r), 'child'), m: wavg(ma.filter(v => v.br === r), 'male'), n: ch.filter(v => v.br === r).length})).filter(d => d.n >= 10);
  gp.insertAdjacentHTML('beforeend', `<div><h3>By African region</h3><div class="tablewrap"><table><thead><tr><th>Region of embarkation</th><th class="n">Children</th><th class="n">Male</th><th class="n">Voyages</th></tr></thead>
    <tbody>${ar.map(d => `<tr><td>${esc(afrName(d.r))}</td><td class="n">${pct(d.c, 0)}</td><td class="n">${pct(d.m, 0)}</td><td class="n">${fmt(d.n)}</td></tr>`).join('')}</tbody></table></div></div>`);
  el.insertAdjacentHTML('beforeend', `<p class="panel">The voyage records count people. For 67,459 Africans taken from ships captured after abolition, the court registers also give a name, age and homeland. <a href="#names">Read the names</a>.</p>`);
}

/* ---------- resistance ---------- */
function resistance(el) {
  const list = FV(); filterNote(list);
  const rs = list.filter(v => v.res);
  head(el, 'Resistance', 'Captives fought back',
    `Captives resisted at every stage: on the coast, on board and at sea. The database records resistance on ${fmt(V.filter(v => v.res).length)} voyages; historians believe revolts broke out on about one voyage in ten, most never written down.`);
  if (empty(el, list)) return;
  const types = d3.rollups(rs, v => v.length, v => v.res).sort((a, b) => b[1] - a[1]);
  const gr = document.createElement('div'); gr.className = 'grid2'; el.append(gr);
  gr.insertAdjacentHTML('beforeend', '<div><h3>What the records describe</h3>' + barList(types.map(([k, n]) => ({label: L.resist[k], v: n}))) + '</div>');
  const rows = byBin(list, 10, (vs, x) => ({x, 'Recorded resistance': vs.filter(v => v.res).length}));
  stackBars(fig(gr, 'Voyages with recorded resistance, by decade', null), rows, ['Recorded resistance'], [css('--c4')], {step: 10, label: 'voyages', desc: 'Resistance by decade', h: 240, w: 460});
  const lost = rs.filter(v => [56, 66, 69].includes(v.fate));
  el.insertAdjacentHTML('beforeend', `<p class="prose">On ${fmt(lost.length)} of these voyages the captives or people on shore took the ship, destroyed it or stopped it from reaching the Americas.</p>
    <h2>Every recorded act of resistance</h2><div class="tablewrap"><table><thead><tr><th class="n">Year</th><th>Vessel</th><th>What happened</th><th>Where captives were bought</th><th>Outcome</th></tr></thead><tbody>
    ${rs.map((v, i) => `<tr${i >= 12 ? ' hidden' : ''}><td class="n">${v.yr}</td><td><a href="#voyage/${v.id}">${esc(v.ship || 'Unnamed')}</a></td><td>${esc(L.resist[v.res])}</td><td>${esc(placeName(v.buy))}</td><td>${esc(L.fates[v.fate] || '')}</td></tr>`).join('')}</tbody></table></div>
    ${rs.length > 12 ? `<p><button type="button" id="rsall">Show all ${fmt(rs.length)}</button></p>` : ''}`);
  const b = $('#rsall'); if (b) b.onclick = () => { el.querySelectorAll('tr[hidden]').forEach(r => r.hidden = false); b.remove(); };
}

/* ---------- routes matrix ---------- */
function routes(el) {
  const list = FV(); filterNote(list);
  head(el, 'From where, to where', 'Every route across the Atlantic',
    'People landed alive, by the African region where they were embarked (rows) and the region where they landed (columns). Darker cells carried more people.');
  if (empty(el, list)) return;
  const rows = [...AFR, 60900], cols = LANDB;
  const m = d3.rollup(list, vs => sum(vs, v => v.dis), v => v.br, v => v.lb);
  const mx = d3.max(rows.flatMap(r => cols.map(c => m.get(r)?.get(c) || 0))) || 1;
  const shade = d3.scaleSequentialSqrt(d3.interpolateRgb(css('--panel'), css('--emb'))).domain([0, mx]);
  const tot = c => sum(rows, r => m.get(r)?.get(c));
  el.insertAdjacentHTML('beforeend', `<div class="tablewrap"><table class="heat"><thead><tr><th>Embarked in</th>${cols.map(c => `<th class="n">${esc(broadName(c))}</th>`).join('')}<th class="n">Total</th></tr></thead><tbody>
    ${rows.map(r => { const rt = sum(cols, c => m.get(r)?.get(c)); return `<tr><th>${esc(afrName(r))}</th>${cols.map(c => { const v = m.get(r)?.get(c) || 0; return `<td class="n" style="background:${shade(v)};color:${v > mx * .35 ? 'var(--bg)' : 'inherit'}">${v ? fmt(v) : ''}</td>`; }).join('')}<td class="n"><b>${fmt(rt)}</b></td></tr>`; }).join('')}
    <tr><th>Total</th>${cols.map(c => `<td class="n"><b>${fmt(tot(c))}</b></td>`).join('')}<td class="n"><b>${fmt(sum(cols, tot))}</b></td></tr></tbody></table></div>
    <p class="note">Imputed numbers landed. “Africa, region unknown” are voyages whose place of purchase is not recorded. The Africa column counts captives landed back in Africa, mostly people freed from ships seized after abolition.</p>`);
  const lr = d3.rollups(list.filter(v => v.lr), vs => sum(vs, v => v.dis), v => v.lr).sort((a, b) => b[1] - a[1]).slice(0, 15);
  el.insertAdjacentHTML('beforeend', '<h2>The 15 regions that received the most people</h2>' + barList(lr.map(([r, n]) => ({label: regionName(r), v: n}))));
}

/* ---------- ports ---------- */
function ports(el) {
  const list = FV(); filterNote(list);
  head(el, 'Ports', 'The ports of the trade', 'Where ships sailed from, where they bought captives in Africa, and where they sold the survivors. Open a port for its history.');
  if (empty(el, list)) return;
  const top = (k, val, n = 15) => d3.rollups(list.filter(v => v[k] && !/unspecified|^\s*$/i.test(placeName(v[k]))), vs => [val(vs), vs.length], v => v[k]).sort((a, b) => b[1][0] - a[1][0]).slice(0, n);
  const g = document.createElement('div'); g.className = 'grid3'; el.append(g);
  const sec = (t, d, rows, lab) => g.insertAdjacentHTML('beforeend', `<div><h3>${t}</h3><p class="note">${d}</p>${barList(rows.map(([c, [v, n]]) => ({label: placeName(c), href: '#port/' + c, v, note: lab ? `${fmt(n)} ${lab}` : ''})))}</div>`);
  sec('Where captives were bought', 'People embarked, by principal place of purchase.', top('buy', vs => sum(vs, v => v.emb)), '');
  sec('Where survivors were landed', 'People landed, by principal place of landing.', top('land', vs => sum(vs, v => v.dis)), '');
  sec('Where voyages began', 'Voyages, by port of departure.', top('dep', vs => vs.length), '');
}
function port(el, code) {
  code = +code; const list = FV(); filterNote(list);
  const name = placeName(code);
  const asDep = list.filter(v => v.dep === code), asBuy = list.filter(v => v.buy === code), asLand = list.filter(v => v.land === code);
  el.insertAdjacentHTML('beforeend', `<p class="kicker"><a href="#ports">Ports</a> · ${esc(regionName(regionOf(code)))}</p><h1>${esc(name)}</h1>
    <div class="stats">${asDep.length ? `<div class="stat"><b>${fmt(asDep.length)}</b><span>voyages began here</span></div>` : ''}
    ${asBuy.length ? `<div class="stat"><b>${fmt(sum(asBuy, v => v.emb))}</b><span>people embarked here, on ${fmt(asBuy.length)} voyages</span></div>` : ''}
    ${asLand.length ? `<div class="stat"><b>${fmt(sum(asLand, v => v.dis))}</b><span>people landed here, on ${fmt(asLand.length)} voyages</span></div>` : ''}</div>`);
  const all = [...new Set([...asDep, ...asBuy, ...asLand])];
  if (!all.length) { el.insertAdjacentHTML('beforeend', '<p>No voyages for this port under the current filters.</p>'); return; }
  const step = d3.max(all, v => v.yr) - d3.min(all, v => v.yr) > 120 ? 10 : 5;
  const rows = byBin(all, step, (vs, x) => ({x, 'Began here': vs.filter(v => v.dep === code).length, 'Bought captives here': vs.filter(v => v.buy === code).length, 'Landed captives here': vs.filter(v => v.land === code).length}));
  const keys = ['Began here', 'Bought captives here', 'Landed captives here'].filter(k => rows.some(r => r[k]));
  const PC = {'Began here': css('--c8'), 'Bought captives here': css('--emb'), 'Landed captives here': css('--dis')};
  if (all.length >= 5) {
    const p = fig(el, 'Voyages by year', null);
    p.insertAdjacentHTML('beforebegin', legend(keys.map(k => [k, PC[k]])));
    stackBars(p, rows, keys, keys.map(k => PC[k]), {step, label: 'voyages', desc: 'Voyages through this port over time'});
  }
  const partners = (vs, k, val, lab) => { const r = d3.rollups(vs.filter(v => v[k]), x => sum(x, val), v => v[k]).sort((a, b) => b[1] - a[1]).slice(0, 10); return r.length ? `<h3>${lab}</h3>` + barList(r.map(([c, n]) => ({label: placeName(c), href: '#port/' + c, v: n}))) : ''; };
  el.insertAdjacentHTML('beforeend', `<div class="grid2"><div>${partners(asBuy, 'land', v => v.dis, 'Where people bought here were landed')}${partners(asDep, 'buy', v => v.emb, 'Where ships from here bought captives')}</div>
    <div>${partners(asLand, 'buy', v => v.dis, 'Where people landed here were bought')}</div></div>
    <p><a href="#voyages/q=${encodeURIComponent(name)}">See every voyage through ${esc(name)}</a></p>`);
}

/* ---------- flags ---------- */
function flagsView(el) {
  const list = FV(); filterNote(list);
  head(el, 'Nations and flags', 'Who ran the trade',
    'In the documented voyages, Portuguese and Brazilian ships carried more than a third of everyone taken, British ships nearly 30% (almost all before 1807) and French ships about 12%. The flag is the country where the vessel was registered.');
  if (empty(el, list)) return;
  const fl = d3.rollups(list, vs => ({n: vs.length, e: sum(vs, v => v.emb), d: sum(vs, v => v.dis), y0: d3.min(vs, v => v.yr), y1: d3.max(vs, v => v.yr)}), v => v.flag).sort((a, b) => b[1].e - a[1].e);
  const E = sum(fl, d => d[1].e);
  const top = fl.map(d => d[0]).filter(f => FLAG_COL[f]); const keys = [...top.map(flagName), 'Other'];
  const rows = QC.map(([a, b]) => { const o = {x: a}; keys.forEach(k => o[k] = 0); const vs = list.filter(v => v.yr >= a && v.yr <= b); const t = sum(vs, v => v.emb) || 1; for (const v of vs) o[top.includes(v.flag) ? flagName(v.flag) : 'Other'] += (v.emb || 0) / t; return o; });
  const p = fig(el, 'Share of people embarked, by flag and period', 'Each column is one period and adds up to 100%.');
  const fcols = [...top.map(flagCol), css('--c8')];
  p.insertAdjacentHTML('beforebegin', legend(keys.map((k, i) => [k, fcols[i]])));
  // periods are uneven, so draw them as equal-width columns
  const {svg, g, W, H} = frame(p, {h: 300});
  svg.attr('aria-label', 'Share by flag and period');
  const x = d3.scaleBand().domain(QC.map(q => q[0] + '–' + (W < 500 ? String(q[1]).slice(2) : q[1]))).range([0, W]).padding(.12), y = d3.scaleLinear().range([H, 0]);
  d3.stack().keys(keys)(rows).forEach((s, i) => g.append('g').attr('fill', fcols[i]).selectAll('rect').data(s).join('rect')
    .attr('x', (d, j) => x(x.domain()[j])).attr('width', x.bandwidth()).attr('y', d => y(d[1])).attr('height', d => y(d[0]) - y(d[1]))
    .on('mousemove', (ev, d) => showTip(ev, `<b>${esc(s.key)}</b><br>${pct(d[1] - d[0], 0)} of people embarked`)).on('mouseleave', hideTip));
  g.append('g').attr('class', 'axis').attr('transform', `translate(0,${H})`).call(d3.axisBottom(x)).selectAll('text').attr('font-size', 11);
  g.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(5).tickFormat(d => pct(d, 0)));
  el.insertAdjacentHTML('beforeend', `<div class="tablewrap"><table><thead><tr><th>Flag</th><th class="n">Voyages</th><th class="n">Embarked</th><th class="n">Share</th><th class="n">Landed</th><th class="n">Died before landing</th><th class="n">Years</th></tr></thead><tbody>
    ${fl.map(([f, d]) => `<tr><td>${esc(flagName(f))}</td><td class="n">${fmt(d.n)}</td><td class="n">${fmt(d.e)}</td><td class="n">${pct(d.e / E)}</td><td class="n">${fmt(d.d)}</td><td class="n">${d.e ? pct((d.e - d.d) / d.e) : '–'}</td><td class="n">${d.y0}–${d.y1}</td></tr>`).join('')}</tbody></table></div>
    <p class="note">Imputed numbers. The database assigns a flag to most voyages from the port they sailed from when the register is not known.</p>`);
}

/* ---------- ships, captains, owners ---------- */
function ships(el) {
  const list = FV(); filterNote(list);
  head(el, 'Ships, captains, owners', 'The people who ran the voyages',
    'Captains and merchants made fortunes from the trade. Names are as the sources spell them; the same person can appear under different spellings, and different people can share a name.');
  if (empty(el, list)) return;
  const who = (k, split) => { const m = new Map(); for (const v of list) { if (!v[k]) continue; for (const n of (split ? v[k].replace(/ \+\d+$/, '').split(' / ') : [v[k]])) { const o = m.get(n) || {n, c: 0, e: 0, y0: 9999, y1: 0}; o.c++; o.e += v.emb || 0; o.y0 = Math.min(o.y0, v.yr); o.y1 = Math.max(o.y1, v.yr); m.set(n, o); } } return [...m.values()].filter(o => !/^(unknown|\?|-)$/i.test(o.n)).sort((a, b) => b.c - a.c).slice(0, 15); };
  const tbl = (rows, lab) => `<div class="tablewrap"><table><thead><tr><th>${lab}</th><th class="n">Voyages</th><th class="n">Embarked</th><th class="n">Years</th></tr></thead><tbody>
    ${rows.map(o => `<tr><td><a href="#voyages/q=${encodeURIComponent(o.n)}">${esc(o.n)}</a></td><td class="n">${fmt(o.c)}</td><td class="n">${fmt(o.e)}</td><td class="n">${o.y0}–${o.y1}</td></tr>`).join('')}</tbody></table></div>`;
  const g = document.createElement('div'); g.className = 'grid2'; el.append(g);
  g.insertAdjacentHTML('beforeend', `<div><h3>Captains with the most voyages</h3>${tbl(who('cap', true), 'Captain')}</div><div><h3>Owners with the most voyages</h3>${tbl(who('own', true), 'Owner')}</div>`);
  const rg = d3.rollups(list.filter(v => v.rig), vs => vs.length, v => L.rigs[v.rig]).sort((a, b) => b[1] - a[1]).slice(0, 12);
  const tn = QC.map(([a, b]) => { const vs = list.filter(v => v.yr >= a && v.yr <= b && v.ton); return [(a + b) / 2, vs.length >= 10 ? d3.median(vs, v => v.ton) : null, `${a}–${b}`, `${fmt(vs.length)} vessels`]; });
  const ppt = QC.map(([a, b]) => { const vs = list.filter(v => v.yr >= a && v.yr <= b && v.ton && v.emb); return [(a + b) / 2, vs.length >= 10 ? d3.median(vs, v => v.emb / v.ton) : null, `${a}–${b}`, `${fmt(vs.length)} vessels`]; });
  const g2 = document.createElement('div'); g2.className = 'grid3'; el.append(g2);
  g2.insertAdjacentHTML('beforeend', `<div><h3>Kinds of vessel</h3>${barList(rg.map(([r, n]) => ({label: r, v: n, note: 'voyages'})))}</div>`);
  const d2 = g2;
  lines(fig(d2, 'Median tonnage, by period', 'Standardized to British measured tons.'), [{name: 'Median tonnage', col: css('--emb'), pts: tn}], {yf: d => Math.round(d), desc: 'Median tonnage by period', w: 400, h: 240});
  lines(fig(d2, 'Captives per ton, by period', 'How tightly people were packed: the median number embarked for each ton of the vessel. Britain’s Dolben Act of 1788 first limited it.'), [{name: 'People per ton', col: css('--c4'), pts: ppt}], {yf: d => d.toFixed(1), desc: 'Captives per ton by period', w: 400, h: 240});
}

/* ---------- abolition ---------- */
const BANS = [[1792, 'Denmark bans the trade, effective 1803'], [1807, 'Britain bans the trade'], [1808, 'United States ban takes effect'], [1814, 'Netherlands'], [1815, 'Congress of Vienna condemns the trade; Portugal bans it north of the equator'],
  [1817, 'Spain agrees to end the trade (1820)'], [1831, 'France and Brazil ban it again'], [1836, 'Portugal bans it entirely'], [1850, 'Brazil enforces the ban (Eusébio de Queirós Law)'], [1866, 'Last recorded voyage, to Cuba']];
function abolition(el) {
  const list = FV(); filterNote(list);
  head(el, 'Abolition and suppression', 'Banned, and carried on',
    'Nations began to outlaw the trade in the 1790s, yet more than 2.5 million people were embarked after 1807. Britain’s West Africa Squadron and other navies seized ships; courts in Sierra Leone, Havana, Rio de Janeiro and elsewhere condemned them and freed many of the captives aboard.');
  if (empty(el, list)) return;
  const supp = v => v.yr >= 1808 && /court|condemned|arrested|captured by (british|united states)|proceedings|given up/i.test(L.fates[v.fate] || '');
  const S = list.filter(supp), lib = list.filter(v => v.f2 === 3 && v.yr >= 1808);
  el.insertAdjacentHTML('beforeend', `<div class="stats"><div class="stat"><b>${fmt(list.filter(v => v.yr >= 1808).length)}</b><span>voyages from 1808 on</span></div>
    <div class="stat"><b>${big(sum(list.filter(v => v.yr >= 1808), v => v.emb))}</b><span>people embarked from 1808 on</span></div>
    <div class="stat"><b>${fmt(S.length)}</b><span>vessels seized and tried</span></div>
    <div class="stat"><b>${fmt(sum(lib, v => v.dis))}</b><span>captives from seized ships landed at Freetown, St Helena and other British ports</span></div></div>`);
  const rows = byBin(list.filter(v => v.yr >= 1780), 1, (vs, x) => ({x, 'Voyages that sailed': vs.filter(v => !supp(v)).length, 'Seized by anti-slavery patrols or courts': vs.filter(supp).length}));
  const keys = ['Voyages that sailed', 'Seized by anti-slavery patrols or courts'];
  const p = fig(el, 'Voyages each year, 1780 onward', 'Ticks mark the main bans. Hover a tick for the law.');
  p.insertAdjacentHTML('beforebegin', legend([[keys[0], css('--emb')], [keys[1], css('--hl')]]));
  stackBars(p, rows, keys, [css('--emb'), css('--hl')], {step: 1, label: 'voyages', desc: 'Voyages per year with seizures'});
  const svg = d3.select(p).select('svg'), g = svg.select('g'), [lo, hi] = d3.extent(rows, r => r.x);
  const {W, H} = svg.node()._dims, x = d3.scaleLinear().domain([lo, hi + 1]).range([0, W]);
  g.selectAll('line.ban').data(BANS.filter(b => b[0] >= lo && b[0] <= hi)).join('line').attr('class', 'ban').attr('x1', d => x(d[0])).attr('x2', d => x(d[0])).attr('y1', -6).attr('y2', H)
    .attr('stroke', css('--ink')).attr('stroke-dasharray', '3 3').attr('stroke-width', 1.2)
    .on('mousemove', (ev, d) => showTip(ev, `<b>${d[0]}</b><br>${esc(d[1])}`)).on('mouseleave', hideTip);
  el.insertAdjacentHTML('beforeend', `<h2>The bans</h2><ol class="bans">${BANS.map(b => `<li><b>${b[0]}</b><span>${esc(b[1])}</span></li>`).join('')}</ol>
    <h2>Where seized ships were tried</h2>` + barList(d3.rollups(S, vs => vs.length, v => L.fates[v.fate]).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => ({label: k, v: n, note: 'vessels'}))));
}

/* ---------- sources ---------- */
function sources(el) {
  const list = FV(); filterNote(list);
  head(el, 'How sure are we?', 'What is recorded, and what is estimated',
    'Ship records survive unevenly. For many voyages we know the ship and the year but not how many people were aboard. The database fills those gaps with imputed estimates, and this site labels them. Its editors estimate that the documented voyages account for more than four-fifths of everyone taken.');
  if (empty(el, list)) return;
  const pts = (f) => QC.map(([a, b]) => { const vs = list.filter(v => v.yr >= a && v.yr <= b); return [(a + b) / 2, vs.length ? vs.filter(f).length / vs.length : null, `${a}–${b}`, `${fmt(vs.length)} voyages`]; });
  const emb = sum(list, v => v.emb), rec = sum(list.filter(v => v.embR != null), v => v.emb);
  el.insertAdjacentHTML('beforeend', `<div class="stats"><div class="stat"><b>${pct(rec / emb, 0)}</b><span>of people embarked sailed on voyages with a recorded count</span></div>
    <div class="stat"><b>${fmt(list.filter(v => v.emb == null).length)}</b><span>voyages with no estimate of people aboard (often the ship never reached Africa)</span></div></div>`);
  const gs = document.createElement('div'); gs.className = 'grid2'; el.append(gs);
  const p = fig(gs, 'Share of voyages with a recorded figure, by period', 'Everything else in the totals is imputed.');
  const S = [['Number embarked recorded', v => v.embR != null, '--c1'], ['Number landed recorded', v => v.disR != null, '--c7'], ['Length of crossing known', v => v.days != null, '--c3'], ['Ages counted', v => v.child != null, '--c4']];
  p.insertAdjacentHTML('beforebegin', legend(S.map(s => [s[0], css(s[2])])));
  lines(p, S.map(s => ({name: s[0], col: css(s[2]), pts: pts(s[1])})), {yf: d => pct(d, 0), ymax: 1, desc: 'Share of voyages with recorded data', w: 460});
  const ns = d3.rollups(list, vs => vs.length, v => Math.min(v.nsrc, 6)).sort((a, b) => a[0] - b[0]);
  gs.insertAdjacentHTML('beforeend', `<div><h3>Sources per voyage</h3><p class="note">How many archival sources each voyage record cites.</p>${barList(ns.map(([k, n]) => ({label: k === 6 ? '6 or more' : `${k} source${k === 1 ? '' : 's'}`, v: n, note: 'voyages'})))}</div>`);
  el.insertAdjacentHTML('beforeend', `
    <h2>How the estimates work</h2><div class="prose"><p>Where a record lacks the number embarked or landed, the database imputes it from the average of similar voyages: same rig of vessel, period, flag and African region. Deaths are imputed as the difference between embarked and landed. The imputed totals here (${big(emb)} embarked) cover documented voyages only. The editors' separate <a href="https://www.slavevoyages.org/assessment/estimates" rel="noopener">Estimates</a> add the voyages that left no record, for a total of about 12.5 million embarked and 10.7 million landed.</p>
    <p>Counts by age and sex come from a few thousand voyages, mostly late in the trade, and may not represent the whole.</p></div>`);
}

function about(el) {
  head(el, 'About the data', 'Sources and credits');
  el.insertAdjacentHTML('beforeend', `<div class="prose">
  <p>Every figure here comes from the <b>Trans-Atlantic Slave Trade Database</b>, 2020 SPSS release (36,108 voyages, 274 variables), with its 2022 codebook. The database is the work of David Eltis and David Richardson with many collaborators, and is published by <a href="https://www.slavevoyages.org/" rel="noopener">SlaveVoyages</a>, where you can search it in full, read each voyage's sources, and consult the companion databases of intra-American voyages and of African names.</p>
  <p><b>Cite it as:</b> Trans-Atlantic Slave Trade Database, SlaveVoyages, <a href="https://www.slavevoyages.org/" rel="noopener">slavevoyages.org</a>.</p>
  <h2>How this site uses it</h2>
  <ul><li>Totals use the database's imputed variables (people embarked, landed and dying), which fill gaps in the records. Voyage pages and the voyage table show recorded figures where they exist and mark imputed ones in italics.</li>
  <li>Dates are the imputed year of arrival in the Americas, which the database supplies for every voyage.</li>
  <li>Routes use the principal place of purchase and of landing, and the database's regions. Map positions are approximate centres of each region.</li>
  <li>“Died before landing” is people embarked minus people landed, imputed. Mortality rates use only voyages for which the database estimates deaths.</li>
  <li>Nothing here adds information that is not in the database. Mistakes in reading it are mine.</li></ul>
  <h2>Slavery in the United States</h2>
  <p>County and state figures for 1790–1860 come from the U.S. census as tabulated by the <a href="https://www.nhgis.org/" rel="noopener">National Historical Geographic Information System</a> (Steven Manson et al., IPUMS NHGIS, University of Minnesota), with county boundaries as prepared by Lincoln Mullen for <a href="https://github.com/lmullen/slavery-map" rel="noopener">The Spread of U.S. Slavery, 1790–1860</a> (doi:10.5281/zenodo.9825). The 1790 Southwest Territory figures and the official national totals are from the census returns as given in Wikipedia's articles on the 1790 census and on slavery in the United States. State totals are sums of counties; they match the official national totals exactly in some years and within 0.3% in all.</p>
  <h2>Voyages within the Americas</h2><p>The “Within the Americas” view uses the <a href="https://www.slavevoyages.org/blog/downloads-intra-american" rel="noopener">Intra-American Slave Trade Database</a>, version 1.0, from SlaveVoyages, compiled by Alex Borucki and Gregory O’Malley: 11,521 voyages that carried enslaved people from one place in the Americas to another. It uses the same place codes and imputation methods as the trans-Atlantic database.</p>
  <h2>Named in the records</h2><p>The “Named in the records” view uses the <b>African Names Database</b> from SlaveVoyages (the <code>AfricanNamesDatabase.csv</code> download): 67,459 people registered by the Courts of Mixed Commission and other British courts at Freetown and Havana, with a few in the Bahamas and Jamaica, between 1819 and 1845, from records in the British National Archives (FO 84 and FO 313). 283 of its 299 ships match voyages in the trans-Atlantic database and are linked to them.</p>
  <h2>Words</h2><p>The sources were written by the traders and use their language. This site says “enslaved people” and “captives” for the people who were bought and sold, except when quoting the database's own labels.</p>
  <h2>Code</h2><p>The data files are built by <code>tools/build.py</code> (trans-Atlantic voyages), <code>tools/intra.py</code> (voyages within the Americas), <code>tools/names.py</code> (African names) and the scripts in <code>tools/us/</code> (census), as described in <code>tools/README.md</code>. The map uses Natural Earth land outlines. Charts use D3.</p>
  </div>`);
}

/* ---------- search ---------- */
function setupSearch() {
  const q = $('#gq'), out = $('#gres'); let tm;
  const show = on => { out.hidden = !on; q.setAttribute('aria-expanded', on); };
  q.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(run, 150); });
  q.addEventListener('keydown', e => { if (e.key === 'Enter') { location.hash = 'voyages/q=' + encodeURIComponent(q.value); show(false); } if (e.key === 'Escape') show(false); });
  out.addEventListener('click', () => { show(false); q.value = ''; });
  function run() {
    const s = q.value.trim().toLowerCase();
    if (s.length < 2 || !V.length) { show(false); return; }
    const res = [];
    for (const [c, [n]] of Object.entries(L.places)) if (n.toLowerCase().includes(s)) res.push(`<li><a href="#port/${c}">${esc(n)}<small>Port · ${esc(regionName(regionOf(+c)))}</small></a></li>`);
    const vs = V.filter(v => (v.ship + '|' + v.cap).toLowerCase().includes(s)).slice(0, 12);
    for (const v of vs) res.push(`<li><a href="#voyage/${v.id}">${esc(v.ship)}, ${v.yr}<small>${esc(v.cap || 'Captain unknown')} · ${esc(flagName(v.flag))}</small></a></li>`);
    res.splice(20);
    res.push(`<li><a href="#voyages/q=${encodeURIComponent(q.value)}">All voyages matching “${esc(q.value)}”</a></li>`);
    out.innerHTML = res.join(''); show(true);
  }
}

setupSearch();

/* ---------- shared shell: menu, skip link, copy link, theme ---------- */
{ const B = document.body, mb = $('#menub'), sc = $('#scrim');
  const setM = o => { B.classList.toggle('menu', o); mb.setAttribute('aria-expanded', o); sc.hidden = !o; };
  mb.onclick = () => setM(!B.classList.contains('menu')); sc.onclick = () => setM(false);
  document.querySelectorAll('#side nav a, #gres').forEach(a => a.addEventListener('click', () => setM(false)));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && B.classList.contains('menu')) setM(false); });
  $('#skip').onclick = () => { const m = $('#main'); m.focus(); m.scrollIntoView(); };
  const gl = $('#glink');
  gl.onclick = async () => { try { await navigator.clipboard.writeText(location.href); gl.textContent = 'Link copied'; } catch (e) { prompt('Copy this address:', location.href); } setTimeout(() => gl.textContent = 'Copy a link to this view', 2500); };
  const th = $('#gtheme'); th.value = document.documentElement.dataset.theme || '';
  // Charts and the map cache resolved colours, so redraw from scratch after a theme change.
  th.onchange = () => { const v = th.value; try { localStorage.setItem('site-theme', v); } catch (x) {} if (v) document.documentElement.dataset.theme = v; else document.documentElement.removeAttribute('data-theme'); location.reload(); };
}
load().catch(e => { $('#view').innerHTML = `<p>Could not load the data: ${esc(e.message)}</p>`; });
