/* Revolutionary War data explorer */
'use strict';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fmt = n => n == null ? '—' : d3.format(',')(n);
const MAIN = $('#main');
const SIDE = {A: 'American', B: 'British', F: 'French', S: 'Spanish', N: 'Dutch', M: 'Mysorean', O: 'Other', I: 'Inconclusive', U: 'Unknown'};
const SIDEL = {A: 'Americans', B: 'British and allies', F: 'France', S: 'Spain', N: 'Dutch Republic', M: 'Mysore', O: 'Other'};
const col = k => `var(--${k && 'ABFSNMI'.includes(k) ? k : 'U'})`;
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
let EPOCH;  // Date of day 0 (1775-04-19)
const D = {};          // loaded data
const cache = {};

function get(url) {
  if (!cache[url]) cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); });
  return cache[url];
}
const dayDate = t => new Date(EPOCH.getTime() + t * 864e5);
const isoDay = t => dayDate(t).toISOString().slice(0, 10);
const dayOf = iso => Math.round((new Date(iso + 'T00:00:00Z') - EPOCH) / 864e5);
function fmtDate(t, opt = {}) {
  const d = dayDate(t);
  const m = MONTHS[d.getUTCMonth()];
  if (opt.month) return `${m} ${d.getUTCFullYear()}`;
  return `${opt.short ? m.slice(0, 3) : m} ${d.getUTCDate()}${opt.noyear ? '' : ', ' + d.getUTCFullYear()}`;
}
function fmtRange(e) {
  if (e.p === 'y') return String(dayDate(e.s).getUTCFullYear());
  if (e.p === 'm' && e.s === e.e) return fmtDate(e.s, {month: true});
  if (e.e <= e.s) return fmtDate(e.s);
  const a = dayDate(e.s), b = dayDate(e.e);
  if (a.getUTCFullYear() === b.getUTCFullYear()) {
    if (a.getUTCMonth() === b.getUTCMonth()) return `${MONTHS[a.getUTCMonth()]} ${a.getUTCDate()}–${b.getUTCDate()}, ${a.getUTCFullYear()}`;
    return `${fmtDate(e.s, {noyear: true})} – ${fmtDate(e.e)}`;
  }
  return `${fmtDate(e.s)} – ${fmtDate(e.e)}`;
}
const yearOf = t => dayDate(t).getUTCFullYear();
const badge = w => `<span class="badge" style="background:${col(w)}">${esc(w ? (w === 'I' ? 'Inconclusive' : SIDE[w] + ' victory') : 'Result unclear')}</span>`;
const totc = e => (e.c[0] || 0) + (e.c[1] || 0);
const hasc = e => e.c[0] != null || e.c[1] != null;
const allied = w => w === 'A' || w === 'F' || w === 'S' || w === 'N' || w === 'M';
const TB = {P: 'Politics', D: 'Diplomacy', S: 'Society and economy', X: 'Espionage', N: 'Native nations'};
const TBC = {P: 'var(--A)', D: 'var(--F)', S: 'var(--S)', X: 'var(--M)', N: 'var(--N)'};
const precOf = e => e.la == null ? null : e.g === 2 ? 'state' : e.g ? 'county/region' : 'site';
const CONF = {h: 'High confidence', m: 'Medium confidence', l: 'Low confidence'};
const confTag = c => c ? `<span class="conf ${c}" title="How well sourced this record is">${CONF[c]}</span>` : '';
const host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return u; } };
function srcList(urls, label = 'Sources') {
  if (!urls || !urls.length) return '';
  return `<p class="note" style="margin:10px 0 0">${esc(label)}</p><ul class="srcs">${urls.map(u => `<li><a href="${esc(u)}" rel="noopener">${esc(host(u))}</a> <span class="muted">${esc(decodeURIComponent(u.replace(/^https?:\/\/[^/]+\/?/, '')).replace(/_/g, ' ').slice(0, 90))}</span></li>`).join('')}</ul>`;
}
const slugify = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 80);
const forceSlug = f => slugify(f);
const MVT = {march: 'March', retreat: 'Retreat', 'sea transport': 'By sea', encampment: 'Encampment', 'winter quarters': 'Winter quarters', 'river crossing': 'River crossing', pursuit: 'Pursuit'};
function legHtml(m) {
  const when = m.e > m.s ? `${fmtDate(m.s, {short: true})} – ${fmtDate(m.e, {short: true})}` : fmtDate(m.s);
  const route = m.ty === 'encampment' || m.ty === 'winter quarters' ? esc(m.tp || m.fp || '') : `${esc(m.fp || '?')} → ${esc(m.tp || '?')}`;
  return `<b>${esc(m.f)}</b><br>${esc(MVT[m.ty] || m.ty || '')}: ${route}<br>${esc(when)}${m.n ? ' · about ' + fmt(m.n) + ' men' : ''}`;
}

/* ---------------- map ---------------- */
const VIEWS = {
  colonies: [-84.5, 29.5, -65.5, 47.5],
  north: [-80.5, 38.5, -68, 46.5],
  south: [-85, 30, -74.5, 39.5],
  na: [-98, 12, -52, 55],
  world: [-130, -40, 150, 70]
};
class WarMap {
  constructor(el, opt = {}) {
    this.el = el; this.opt = opt;
    el.classList.add('mapbox');
    if (opt.height) el.style.aspectRatio = 'auto', el.style.height = opt.height;
    this.mode = opt.mode || 'na';
    this.svg = d3.select(el).append('svg').attr('role', 'img').attr('aria-label', opt.label || 'Map of events');
    this.g = this.svg.append('g');
    this.gBase = this.g.append('g');
    this.gOver = this.g.append('g');
    this.gMv = this.g.append('g');
    this.gEv = this.g.append('g');
    this.gLab = this.g.append('g');
    this.tip = d3.select(el).append('div').attr('class', 'tip').style('display', 'none');
    const z = d3.select(el).append('div').attr('class', 'mapzoom');
    z.append('button').attr('aria-label', 'Zoom in').text('+').on('click', () => this.svg.transition().call(this.zoom.scaleBy, 1.6));
    z.append('button').attr('aria-label', 'Zoom out').text('−').on('click', () => this.svg.transition().call(this.zoom.scaleBy, 1 / 1.6));
    z.append('button').attr('aria-label', 'Reset view').attr('title', 'Reset view').text('⟲').on('click', () => this.fit(this.home, true));
    this.k = 1;
    this.zoom = d3.zoom().scaleExtent([1, 60]).on('zoom', ev => {
      this.g.attr('transform', ev.transform); this.k = ev.transform.k; this.rescale();
    });
    this.svg.call(this.zoom).on('dblclick.zoom', null);
    this.ro = new ResizeObserver(() => this.layout());
    this.ro.observe(el);
    this.events = [];
    this.home = opt.view || VIEWS.colonies;
  }
  async init() {
    await this.base();
    this.layout(true);
    return this;
  }
  setMode(mode) {
    if (mode === this.mode) return;
    this.mode = mode; this.drawn = false; this.layout(true);
  }
  size() { const r = this.el.getBoundingClientRect(); return [Math.max(200, r.width), Math.max(150, r.height)]; }
  makeProj() {
    const [w, h] = this.size();
    let p;
    if (this.mode === 'world') p = d3.geoNaturalEarth1();
    else p = d3.geoConicConformal().parallels([30, 45]).rotate([78, 0]).center([0, 38]);
    const big = this.mode === 'world' ? VIEWS.world : VIEWS.na;
    p.fitExtent([[4, 4], [w - 4, h - 4]], bboxFeature(big));
    p.clipExtent([[-w * .5, -h * .5], [w * 1.5, h * 1.5]]);
    this.zoom.translateExtent([[-w * .5, -h * .5], [w * 1.5, h * 1.5]]);
    this.W = w; this.H = h;
    return p;
  }
  layout(force) {
    if (!D.states83 || !D.land) return;
    const [w, h] = this.size();
    if (!force && w === this.W && h === this.H) return;
    this.proj = this.makeProj();
    this.path = d3.geoPath(this.proj);
    this.svg.attr('viewBox', `0 0 ${w} ${h}`);
    this.drawBase();
    this.draw();
    if (this.onLayout) this.onLayout();
    this.fit(this.cur || this.home, false);
  }
  async base() {
    const [land, st, rivers, lakes] = await Promise.all([get('geo/land50.json'), get('geo/states10.json'), get('geo/rivers.json'), get('geo/lakes.json')]);
    D.land = D.land || topojson.feature(land, land.objects.land);
    if (!D.states83) {
      const groups = {};
      const H = {Maine: 'Massachusetts', Kentucky: 'Virginia', 'West Virginia': 'Virginia', Tennessee: 'North Carolina', 'District of Columbia': 'Maryland'};
      for (const g of st.objects.states.geometries) { const n = H[g.properties.name] || g.properties.name; (groups[n] = groups[n] || []).push(g); }
      D.states83 = Object.entries(groups).map(([n, gs]) => ({type: 'Feature', properties: {name: n}, geometry: topojson.merge(st, gs)}));
      D.stmesh = topojson.mesh(st, st.objects.states, (a, b) => a !== b && (H[a.properties.name] || a.properties.name) !== (H[b.properties.name] || b.properties.name));
    }
    D.rivers = rivers;
    if (!D.lakeGeo) D.lakeGeo = lakes.map(l => ({type: 'MultiPolygon', coordinates: l.c.map(r => { const g = {type: 'Polygon', coordinates: [r]}; return d3.geoArea(g) > 2 * Math.PI ? [r.slice().reverse()] : [r]; })}));
  }
  drawBase() {
    const P = this.path, g = this.gBase;
    g.selectAll('*').remove();
    g.append('path').attr('class', 'land').attr('d', P(D.land));
    if (this.mode !== 'world') {
      const T = new Set(THIRTEEN);
      g.append('g').selectAll('path').data(D.states83.filter(f => T.has(f.properties.name))).join('path').attr('class', 'st13').attr('d', P);
      g.append('path').attr('class', 'st').attr('d', P(D.stmesh));
      g.append('g').selectAll('path').data(D.lakeGeo).join('path').attr('class', 'lake').attr('d', P);
      g.append('g').selectAll('path').data(D.rivers).join('path').attr('class', 'riv').attr('d', r => P({type: 'MultiLineString', coordinates: r.c}));
      const lab = this.gLab; lab.selectAll('.lbl').remove();
      lab.selectAll('text.lbl').data(D.states83.filter(f => T.has(f.properties.name) || f.properties.name === 'Vermont')).join('text').attr('class', 'lbl')
        .attr('transform', f => { const c = LABELAT[f.properties.name] ? this.proj(LABELAT[f.properties.name]) : P.centroid(f); return `translate(${c})`; })
        .text(f => STABBR[f.properties.name] || f.properties.name);
    } else {
      this.gLab.selectAll('.lbl').remove();
    }
    this.rescale();
  }
  fit(b, anim) {
    this.cur = b;
    const [[x0, y0], [x1, y1]] = this.path.bounds(bboxFeature(b));
    const k = Math.max(1, Math.min(60, 0.94 / Math.max((x1 - x0) / this.W, (y1 - y0) / this.H)));
    const t = d3.zoomIdentity.translate(this.W / 2, this.H / 2).scale(k).translate(-(x0 + x1) / 2, -(y0 + y1) / 2);
    (anim ? this.svg.transition().duration(900) : this.svg).call(this.zoom.transform, t);
  }
  setEvents(evs, opt = {}) { this.events = evs; this.evopt = opt; this.draw(); }
  rad(e) { const c = totc(e); return (hasc(e) && c > 0 ? Math.min(14, 3 + Math.sqrt(c) * 0.12) : 3.5); }
  draw() {
    if (!this.path) return;
    const o = this.evopt || {}, pr = this.proj;
    const evs = this.events.filter(e => e.la != null);
    const sel = this.gEv.selectAll('circle.ev').data(evs, e => e.id);
    sel.exit().remove();
    const en = sel.enter().append('circle').attr('class', 'ev')
      .on('mouseenter', (ev, e) => this.showTip(ev, e)).on('mousemove', (ev, e) => this.showTip(ev, e)).on('mouseleave', () => this.tip.style('display', 'none'))
      .on('click', (ev, e) => { this.tip.style('display', 'none'); (o.click || (e => go('battle/' + e.id)))(e); });
    en.merge(sel).each(function (e) { const p = pr([e.lo, e.la]); e._x = p[0]; e._y = p[1]; })
      .attr('cx', e => e._x).attr('cy', e => e._y)
      .style('fill', e => col(o.color ? o.color(e) : e.w))
      .attr('class', e => 'ev' + (o.cls ? ' ' + o.cls(e) : ''));
    this.gEv.selectAll('circle.ev').sort((a, b) => totc(b) - totc(a));
    // routes
    this.gOver.selectAll('*').remove();
    if (o.routes) for (const r of o.routes) {
      const pts = r.ev.filter(e => e.la != null).map(e => pr([e.lo, e.la]));
      if (pts.length > 1) this.gOver.append('path').attr('class', 'route').attr('d', d3.line().curve(d3.curveCatmullRom.alpha(.5))(pts)).style('stroke', r.color || 'var(--hl)').style('stroke-dasharray', r.dash || null);
    }
    this.gLab.selectAll('text.evl').remove();
    if (o.labels) this.gLab.selectAll('text.evl').data(evs.filter(o.labels)).join('text').attr('class', 'evl').text(e => shortName(e.n));
    this.rescale();
  }
  rescale() {
    const k = this.k || 1, o = this.evopt || {};
    this.gEv.selectAll('circle.ev').attr('r', e => this.rad(e) / k * Math.min(2.2, Math.pow(k, .3)) * (o.big && o.big(e) ? 1.5 : 1));
    this.gLab.selectAll('text.lbl').style('font-size', 11 / k + 'px').style('stroke-width', 3 / k + 'px').style('opacity', k > 6 ? 0 : 1);
    this.gMv.selectAll('.mvp').attr('d', d => d3.symbol(d3.symbolSquare, (d.big ? 90 : 48) / (k * k) * Math.min(4, Math.pow(k, .6)))());
    this.gMv.selectAll('text.mvl').attr('x', d => d._x + 8 / k).attr('y', d => d._y - 6 / k).style('font-size', 11 / k + 'px').style('stroke-width', 3 / k + 'px');
    this.gLab.selectAll('text.evl').attr('x', e => e._x + 9 / k).attr('y', e => e._y + 4 / k).style('font-size', 12 / k + 'px').style('stroke-width', 3.5 / k + 'px');
  }
  /* troop movements: legs as lines, forces as squares */
  setMoves(legs, pts, opt = {}) {
    const pr = this.proj, g = this.gMv;
    g.selectAll('*').remove();
    if (!pr) return;
    const xy = p => pr([p[1], p[0]]);
    g.selectAll('path.mv').data(legs.filter(m => m.a && m.b)).join('path').attr('class', m => 'mv ' + (m.ty === 'sea transport' ? 'sea' : m.ty === 'retreat' ? 'ret' : ''))
      .attr('d', m => { const a = xy(m.a), b = xy(m.b); return `M${a}L${b}`; }).style('stroke', m => col(m.sd)).style('opacity', opt.fade ? (m => opt.fade(m)) : null)
      .on('mouseenter mousemove', (ev, m) => this.showTipHtml(ev, legHtml(m))).on('mouseleave', () => this.tip.style('display', 'none'))
      .on('click', (ev, m) => go('march/' + forceSlug(m.f)));
    for (const p of pts) { const q = xy(p.at); p._x = q[0]; p._y = q[1]; }
    g.selectAll('path.mvp').data(pts).join('path').attr('class', 'mvp').attr('transform', p => `translate(${p._x},${p._y})`).style('fill', p => col(p.sd))
      .on('mouseenter mousemove', (ev, p) => this.showTipHtml(ev, `<b>${esc(p.f)}</b>${p.cmd ? '<br>' + esc(p.cmd) : ''}<br>${esc(p.txt || '')}`)).on('mouseleave', () => this.tip.style('display', 'none'))
      .on('click', (ev, p) => (opt.click || (p => go('march/' + forceSlug(p.f))))(p));
    g.selectAll('text.mvl').data(pts.filter(p => p.label)).join('text').attr('class', 'mvl').text(p => p.label);
    this.rescale();
  }
  showTipHtml(ev, html) {
    const r = this.el.getBoundingClientRect();
    this.tip.style('display', 'block').html(html).style('left', Math.min(ev.clientX - r.left + 12, r.width - 270) + 'px').style('top', (ev.clientY - r.top + 14) + 'px');
  }
  showTip(ev, e) {
    const r = this.el.getBoundingClientRect();
    const x = ev.clientX - r.left, y = ev.clientY - r.top;
    this.tip.style('display', 'block').html(`<b>${esc(e.n)}</b><br>${esc(fmtRange(e))}${e.pl ? ' · ' + esc(e.pl) : ''}<br>${e.w ? esc(e.w === 'I' ? 'Inconclusive' : SIDE[e.w] + ' victory') : 'Result unclear'}${hasc(e) ? ' · ' + fmt(totc(e)) + ' casualties' : ''}`)
      .style('left', Math.min(x + 12, r.width - 270) + 'px').style('top', (y + 14) + 'px');
  }
}
const THIRTEEN = ['New Hampshire', 'Massachusetts', 'Rhode Island', 'Connecticut', 'New York', 'New Jersey', 'Pennsylvania', 'Delaware', 'Maryland', 'Virginia', 'North Carolina', 'South Carolina', 'Georgia'];
const STABBR = {'New Hampshire': 'N.H.', 'Massachusetts': 'Mass.', 'Rhode Island': 'R.I.', 'Connecticut': 'Conn.', 'New York': 'New York', 'New Jersey': 'N.J.', 'Pennsylvania': 'Pennsylvania', 'Delaware': 'Del.', 'Maryland': 'Md.', 'Virginia': 'Virginia', 'North Carolina': 'North Carolina', 'South Carolina': 'S.C.', 'Georgia': 'Georgia', 'Vermont': 'Vt.'};
const LABELAT = {'Massachusetts': [-72.1, 42.35], 'Virginia': [-78.6, 37.6], 'North Carolina': [-79.2, 35.6], 'New York': [-75.5, 42.9], 'Georgia': [-83.2, 32.6], 'Pennsylvania': [-77.6, 40.9], 'South Carolina': [-80.9, 33.9], 'New Hampshire': [-71.6, 43.6], 'Maryland': [-76.9, 39.35], 'Delaware': [-75.45, 38.75], 'New Jersey': [-74.6, 40.2], 'Rhode Island': [-71.55, 41.67], 'Connecticut': [-72.7, 41.6], 'Vermont': [-72.75, 44.05]};
function bboxFeature([w, s, e, n]) {
  const pts = [];
  for (let i = 0; i <= 8; i++) pts.push([w + (e - w) * i / 8, s]);
  for (let i = 0; i <= 8; i++) pts.push([e, s + (n - s) * i / 8]);
  for (let i = 0; i <= 8; i++) pts.push([e - (e - w) * i / 8, n]);
  for (let i = 0; i <= 8; i++) pts.push([w, n - (n - s) * i / 8]);
  return {type: 'Feature', geometry: {type: 'MultiPoint', coordinates: pts}};
}
function bboxOf(evs, pad = 0.6) {
  const p = evs.filter(e => e.la != null);
  if (!p.length) return VIEWS.colonies;
  let w = d3.min(p, e => e.lo), e_ = d3.max(p, e => e.lo), s = d3.min(p, e => e.la), n = d3.max(p, e => e.la);
  const minspan = 0.6;
  if (e_ - w < minspan) { const c = (w + e_) / 2; w = c - minspan / 2; e_ = c + minspan / 2; }
  if (n - s < minspan * .7) { const c = (s + n) / 2; s = c - minspan * .35; n = c + minspan * .35; }
  const dx = (e_ - w) * pad * .5, dy = (n - s) * pad * .5;
  return [w - dx, s - dy, e_ + dx, n + dy];
}
const shortName = n => n.replace(/^(Battle|Siege|Battles|Capture|Action|Raid|Skirmish|Engagement) (of|on|at) (the )?/, '').replace(/\s*\(\d{4}\)$/, '');
const needsWorld = b => b[0] < -100 || b[2] > -45 || b[1] < 8;

/* ---------------- routing ---------------- */
const ROUTES = {};
let curView = null, cleanup = [];
function go(h) { location.hash = '#' + h; }
async function route() {
  const h = decodeURIComponent(location.hash.slice(1)) || 'war';
  const [view, ...rest] = h.split('/');
  const arg = rest.join('/');
  cleanup.forEach(f => f()); cleanup = [];
  const navKey = {battle: 'battles', campaign: 'campaigns', person: 'people', unit: 'units', ship: 'navy', story: 'stories', march: 'marches', fort: 'forts', rec: 'home'}[view] || view;
  $$('#side nav a').forEach(a => a.getAttribute('href') === '#' + navKey ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  const fn = ROUTES[view] || ROUTES.war;
  const same = curView === view && view === 'war';
  curView = view;
  if (!same) { MAIN.innerHTML = '<p class="loading">Loading…</p>'; window.scrollTo(0, 0); }
  try { await fn(arg, same); } catch (err) { console.error(err); MAIN.innerHTML = `<h1>Something went wrong</h1><p>${esc(err.message)}</p>`; }
  const t = $('h1', MAIN); document.title = (t ? t.textContent + ' · ' : '') + 'Revolutionary War data explorer';
}
window.addEventListener('hashchange', route);

/* ---------------- helpers for views ---------------- */
function sortable(table, rows, cols, render, initial) {
  let key = initial?.[0], dir = initial?.[1] || -1;
  const thead = table.querySelector('thead tr'), tbody = table.querySelector('tbody');
  thead.innerHTML = cols.map(c => `<th${c.k ? ` data-k="${c.k}" tabindex="0"` : ''}${c.n ? ' class="n"' : ''}>${c.h}</th>`).join('');
  function paint() {
    const c = cols.find(c => c.k === key);
    const sorted = c ? rows.slice().sort((a, b) => { const x = c.v(a), y = c.v(b); if (x == null && y == null) return 0; if (x == null) return 1; if (y == null) return -1; return (x < y ? -1 : x > y ? 1 : 0) * dir; }) : rows;
    $$('th', thead).forEach(th => th.dataset.k === key ? th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending') : th.removeAttribute('aria-sort'));
    tbody.innerHTML = sorted.slice(0, table._limit || 2000).map(render).join('');
  }
  thead.onclick = thead.onkeydown = ev => {
    if (ev.type === 'keydown' && ev.key !== 'Enter') return;
    const th = ev.target.closest('th[data-k]'); if (!th) return;
    if (key === th.dataset.k) dir = -dir; else { key = th.dataset.k; dir = cols.find(c => c.k === key).s || 1; }
    paint();
  };
  tbody.onclick = ev => { const tr = ev.target.closest('tr[data-h]'); if (tr && !ev.target.closest('a')) go(tr.dataset.h); };
  paint();
  return {set(r) { rows = r; paint(); }};
}
function barList(el, items, opt = {}) {
  const max = opt.max || d3.max(items, d => d3.sum(d.parts, p => p.v)) || 1;
  el.innerHTML = items.map(d => `<div class="bar" ${d.h ? `data-h="${esc(d.h)}" tabindex="0" role="link"` : ''}><span class="nm" title="${esc(d.n)}">${esc(d.n)}</span><span class="tr">${d.parts.map(p => `<i style="width:${100 * p.v / max}%;background:${p.c}" title="${esc(p.t || '')}: ${fmt(p.v)}"></i>`).join('')}</span><span class="v">${opt.fmtv ? opt.fmtv(d) : fmt(d3.sum(d.parts, p => p.v))}</span></div>`).join('');
  el.onclick = el.onkeydown = ev => { if (ev.type === 'keydown' && ev.key !== 'Enter') return; const b = ev.target.closest('.bar[data-h]'); if (b) go(b.dataset.h); };
}
function stackChart(el, data, keys, opt = {}) {
  // data: [{x:label, ...keys}] ; vertical stacked bars
  const W = el.clientWidth || 600, H = opt.h || 260, m = {t: 10, r: 10, b: 28, l: 44};
  const x = d3.scaleBand().domain(data.map(d => d.x)).range([m.l, W - m.r]).padding(.18);
  const st = d3.stack().keys(keys.map(k => k.k))(data);
  const y = d3.scaleLinear().domain([0, d3.max(st.at(-1) || [[0, 1]], d => d[1]) || 1]).nice().range([H - m.b, m.t]);
  const svg = d3.select(el).html('').append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', opt.label || '');
  svg.append('g').selectAll('line').data(y.ticks(5)).join('line').attr('class', 'gl').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y).attr('y2', y);
  svg.append('g').selectAll('text').data(y.ticks(5)).join('text').attr('x', m.l - 6).attr('y', d => y(d) + 4).attr('text-anchor', 'end').text(d3.format(opt.yfmt || '~s'));
  const tip = d3.select(el).style('position', 'relative').append('div').attr('class', 'tip').style('display', 'none');
  svg.append('g').selectAll('g').data(st).join('g').style('fill', (s, i) => keys[i].c).selectAll('rect').data(s => s.map(d => (d.key = s.key, d))).join('rect')
    .attr('x', d => x(d.data.x)).attr('width', x.bandwidth()).attr('y', d => y(d[1])).attr('height', d => Math.max(0, y(d[0]) - y(d[1])))
    .on('mousemove', (ev, d) => { const r = el.getBoundingClientRect(); tip.style('display', 'block').style('left', (ev.clientX - r.left + 10) + 'px').style('top', (ev.clientY - r.top + 10) + 'px').html(`<b>${esc(d.data.x)}</b><br>${keys.map(k => `${esc(k.n)}: ${fmt(d.data[k.k])}`).join('<br>')}`); })
    .on('mouseleave', () => tip.style('display', 'none'))
    .style('cursor', opt.click ? 'pointer' : null).on('click', (ev, d) => opt.click && opt.click(d.data));
  const every = Math.ceil(data.length / Math.max(1, Math.floor((W - m.l) / 46)));
  svg.append('g').selectAll('text').data(data.filter((d, i) => i % every === 0)).join('text').attr('x', d => x(d.x) + x.bandwidth() / 2).attr('y', H - 8).attr('text-anchor', 'middle').text(d => d.x);
}
function keysHtml(list) { return `<div class="keys">${list.map(([c, t]) => `<span><i style="background:${c}"></i>${esc(t)}</span>`).join('')}</div>`; }
const WINKEYS = [['var(--A)', 'American victory'], ['var(--B)', 'British victory'], ['var(--F)', 'French'], ['var(--S)', 'Spanish'], ['var(--N)', 'Dutch'], ['var(--M)', 'Mysorean'], ['var(--I)', 'Inconclusive'], ['var(--U)', 'Unclear']];
function evRow(e) {
  return `<tr class="click" data-h="battle/${e.id}"><td>${esc(fmtRange(e))}</td><td><a href="#battle/${e.id}">${esc(e.n)}</a><br><small class="muted">${esc(e.k)}${e.pl ? ' · ' + esc(e.pl) : ''}${e.cf === 'l' ? ' · low confidence' : ''}</small></td><td><span class="dot" style="background:${col(e.w)}"></span>${esc(e.w ? (e.w === 'I' ? 'Inconclusive' : SIDE[e.w]) : '—')}</td><td class="n">${fmt(e.f[0])}</td><td class="n">${fmt(e.f[1])}</td><td class="n">${fmt(e.c[0])}</td><td class="n">${fmt(e.c[1])}</td></tr>`;
}
const EVCOLS = [
  {h: 'Date', k: 'd', v: e => e.s, s: 1}, {h: 'Event', k: 'n', v: e => e.n.toLowerCase(), s: 1}, {h: 'Victor', k: 'w', v: e => e.w || 'Z', s: 1},
  {h: 'Allied strength', k: 'fa', v: e => e.f[0], n: 1, s: -1}, {h: 'British strength', k: 'fb', v: e => e.f[1], n: 1, s: -1},
  {h: 'Allied losses', k: 'ca', v: e => e.c[0], n: 1, s: -1}, {h: 'British losses', k: 'cb', v: e => e.c[1], n: 1, s: -1}];
function evTable(el, evs, initial = ['d', 1]) {
  el.innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  return sortable($('table', el), evs, EVCOLS, evRow, initial);
}

/* ---------------- the war, day by day ---------------- */
let warState = null;
ROUTES.war = async function (arg, same) {
  const EV = D.ev;
  const t0 = d3.min(EV, e => e.s), t1 = dayOf('1783-12-31');
  if (same && warState) { if (arg) warState.set(dayOf(arg), true); return; }
  MAIN.innerHTML = `
  <div class="stage">
    <div class="mapcol">
      <p class="date" id="wdate">April 19, 1775<small id="wsub"></small></p>
      <div class="ctl"><button id="wplay" aria-pressed="false">Play</button>
        <select id="wreg" aria-label="Map area"><option value="colonies">Thirteen colonies</option><option value="north">The North</option><option value="south">The South</option><option value="na">North America and the Caribbean</option><option value="world">The whole world</option><option value="follow">Follow the action</option></select>
        <select id="wspd" aria-label="Speed"><option value="2">1 week/sec</option><option value="8" selected>1 month/sec</option><option value="30">4 months/sec</option></select>
        <button id="wprev" aria-label="Previous event">◀</button><button id="wnext" aria-label="Next event">▶</button>
        <label title="Show where the main armies and fleets were"><input type="checkbox" id="wmv" checked> Armies</label></div>
      <div id="wmap"></div>
      <svg id="hist" role="slider" aria-label="Date" tabindex="0"></svg>
      <p class="note">Drag along the chart to move through the war; each bar is one month of fighting, coloured by who won. Arrow keys step a week.</p>
      ${keysHtml(WINKEYS.slice(0, 7))}
      <p class="note">Circle size shows total casualties where known. Bright circles are under way; faded ones are past. Squares are armies and fleets (<a href="#marches">marches and camps</a>), with their routes over the past month: solid by land, dashed by sea.</p>
    </div>
    <div>
      <section class="panel"><h3>So far</h3><div class="figs" id="wfigs" style="margin:6px 0"></div></section>
      <section class="panel"><h3 id="wnowh">This month</h3><ul class="ticker" id="wnow"></ul></section>
      <section class="panel"><h3>Home front</h3><p class="note">Politics, diplomacy, society and spies in the past six weeks. <a href="#home">All of it</a>.</p><ul class="ticker" id="whome"></ul></section>
      <section class="panel"><h3>Headlines</h3><p class="note">Congress, diplomacy and the armies, from the milestones list.</p><ul class="news" id="wnews"></ul></section>
      <section class="panel"><h3>Guided stories</h3><p>Scroll through a campaign with the map following along: <a href="#stories">all stories</a>.</p></section>
    </div>
  </div>`;
  const map = await new WarMap($('#wmap')).init();
  const [miles] = await Promise.all([get('milestones.json').catch(() => []), loadMoves(), loadSoc()]);
  const paintMoves = () => {
    if (!$('#wmv') || !$('#wmv').checked) { map.setMoves([], []); return; }
    const legs = D.moves.filter(m => m.s <= t && m.e >= t - 30 && m.ty !== 'encampment' && m.ty !== 'winter quarters');
    map.setMoves(legs, forcesAt(t), {fade: m => 0.25 + 0.65 * Math.max(0, 1 - (t - m.e) / 30)});
  };

  const MS = miles.map(m => ({d: m.d, t: dayOf(m.d), tx: m.t, k: m.k})).sort((a, b) => a.t - b.t);
  let t = arg ? dayOf(arg) : dayOf('1775-04-19'), playing = false, raf = 0, last = 0, region = 'colonies';
  const hist = d3.select('#hist');
  const months = d3.range(0, Math.ceil((t1 - t0) / 30.44) + 1);
  const monthOf = tt => Math.floor((tt - t0) / 30.44);
  const bins = months.map(() => ({A: 0, B: 0, O: 0}));
  for (const e of EV) { const m = monthOf(e.s); if (bins[m]) bins[m][e.w === 'B' ? 'B' : allied(e.w) ? 'A' : 'O']++; }
  function drawHist() {
    const W = hist.node().clientWidth || 600, H = 78;
    hist.attr('viewBox', `0 0 ${W} ${H}`).selectAll('*').remove();
    const x = d3.scaleLinear().domain([t0, t1]).range([0, W]);
    const y = d3.scaleLinear().domain([0, d3.max(bins, b => b.A + b.B + b.O) || 1]).range([0, H - 18]);
    const bw = Math.max(1, W / months.length - 1);
    bins.forEach((b, i) => {
      let yy = H - 16;
      for (const [k, c] of [['A', 'var(--A)'], ['B', 'var(--B)'], ['O', 'var(--I)']]) {
        if (!b[k]) continue; const h = y(b[k]); yy -= h;
        hist.append('rect').attr('x', x(t0 + i * 30.44)).attr('y', yy).attr('width', bw).attr('height', h).style('fill', c);
      }
    });
    for (let yr = 1775; yr <= 1783; yr++) {
      const xx = x(dayOf(yr + '-01-01'));
      hist.append('line').attr('x1', xx).attr('x2', xx).attr('y1', H - 16).attr('y2', H - 10).style('stroke', 'var(--mute)');
      hist.append('text').attr('x', xx + 3).attr('y', H - 2).text(yr).style('font', '600 11px Libre Franklin').style('fill', 'var(--mute)');
    }
    hist.append('line').attr('id', 'hcur').attr('y1', 0).attr('y2', H - 14).style('stroke', 'var(--ink)').style('stroke-width', 2);
    hist.node()._x = x;
    paintCursor();
  }
  function paintCursor() { const x = hist.node()._x; if (x) hist.select('#hcur').attr('x1', x(t)).attr('x2', x(t)); }
  function scrub(ev) { const x = hist.node()._x, r = hist.node().getBoundingClientRect(); set(Math.round(x.invert(ev.clientX - r.left))); }
  hist.on('pointerdown', ev => { stop(); hist.node().setPointerCapture(ev.pointerId); scrub(ev); hist.on('pointermove', scrub); })
    .on('pointerup', ev => { hist.on('pointermove', null); writeHash(); });
  hist.on('keydown', ev => { if (ev.key === 'ArrowRight') set(t + 7), writeHash(); else if (ev.key === 'ArrowLeft') set(t - 7), writeHash(); else return; ev.preventDefault(); });
  const ro = new ResizeObserver(drawHist); ro.observe(hist.node()); cleanup.push(() => ro.disconnect());
  map.setEvents(EV.filter(e => e.k !== 'Campaign'), {
    cls: e => e.s > t ? 'fut' : (t <= e.e + 10 ? 'now' : 'old'),
  });
  function set(nt, fromHash) {
    t = Math.max(t0, Math.min(t1, nt));
    $('#wdate').firstChild.textContent = fmtDate(t);
    const shown = EV.filter(e => e.s <= t && e.k !== 'Campaign');
    const now = shown.filter(e => t - e.s <= 31 || t <= e.e).sort((a, b) => b.s - a.s);
    $('#wsub').textContent = `${now.length} in the last month · ${shown.length} so far`;
    map.gEv.selectAll('circle.ev').attr('display', e => e.s > t ? 'none' : null).attr('class', e => 'ev ' + (t <= e.e + 10 && t - e.s <= 31 ? 'now' : 'old'));
    $('#wnowh').textContent = 'The last month';
    $('#wnow').innerHTML = now.slice(0, 14).map(e => `<li data-id="${e.id}"><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)} <small>· ${esc(e.pl || '')}</small></span><b>${fmtDate(e.s, {short: true, noyear: true})}</b></li>`).join('') || '<li><span></span><span class="muted">No fighting recorded in the past month.</span></li>';
    const won = k => shown.filter(e => e.w === k).length;
    const sumc = i => d3.sum(shown, e => e.c[i] || 0);
    $('#wfigs').innerHTML = [[shown.length, 'actions'], [won('A'), 'American victories'], [won('B'), 'British victories'], [shown.filter(e => 'FSNM'.includes(e.w || 'x')).length, 'French, Spanish, Dutch or Mysorean'], [sumc(0), 'allied casualties*'], [sumc(1), 'British casualties*']]
      .map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('') + '<p class="note" style="grid-column:1/-1;margin:0">*Killed, wounded, captured and missing, summed where the sources give figures.</p>';
    const near = MS.filter(m => m.t <= t).slice(-6).reverse();
    $('#wnews').innerHTML = near.map((m, i) => `<li class="${i === 0 && t - m.t < 45 ? 'cur' : ''}"><b>${esc(fmtDate(m.t, {short: true}))}</b><span>${esc(m.tx)}</span></li>`).join('') || '<li><b></b><span class="muted">—</span></li>';
    paintMoves();
    const hf = D.soc.filter(x => x.s != null && x.s <= t && x.s > t - 45 && x.p === 'd').slice(-8).reverse();
    $('#whome').innerHTML = hf.map(x => `<li data-id="${esc(x.id)}"><i class="dot" style="background:${TBC[x.tb]}"></i><span>${esc(x.n)} <small>· ${esc(TB[x.tb])}</small></span><b>${fmtDate(x.s, {short: true, noyear: true})}</b></li>`).join('') || '<li><span></span><span class="muted">Nothing recorded in the past six weeks.</span></li>';
    paintCursor();
    if (region === 'follow' && now.length) { const b = bboxOf(now.slice(0, 6), 1.4); map.fit(b, true); }
  }
  function writeHash() { history.replaceState(null, '', '#war/' + isoDay(t)); }
  function stop() { playing = false; cancelAnimationFrame(raf); $('#wplay').textContent = 'Play'; $('#wplay').setAttribute('aria-pressed', 'false'); }
  function frame(ts) {
    if (!playing) return;
    const dt = Math.min(100, ts - (last || ts)); last = ts;
    const spd = +$('#wspd').value * 3.5;   // days per second
    set(t + spd * dt / 1000);
    if (t >= t1) { stop(); writeHash(); return; }
    raf = requestAnimationFrame(frame);
  }
  $('#wplay').onclick = () => { if (playing) { stop(); writeHash(); return; } if (t >= t1) set(t0); playing = true; last = 0; $('#wplay').textContent = 'Pause'; $('#wplay').setAttribute('aria-pressed', 'true'); raf = requestAnimationFrame(frame); };
  const step = dir => { stop(); const cand = EV.filter(e => e.k !== 'Campaign' && (dir > 0 ? e.s > t : e.s < Math.floor(t))); const n = dir > 0 ? d3.least(cand, e => e.s) : d3.greatest(cand, e => e.s); if (n) { set(n.s); writeHash(); } };
  $('#wprev').onclick = () => step(-1); $('#wnext').onclick = () => step(1);
  $('#wreg').onchange = () => {
    region = $('#wreg').value;
    const v = region === 'follow' ? VIEWS.colonies : VIEWS[region];
    map.setMode(region === 'world' ? 'world' : 'na');
    map.home = v; map.fit(v, true); set(t);
  };
  $('#wnow').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  $('#whome').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('rec/' + li.dataset.id); };
  $('#wmv').onchange = () => paintMoves();
  cleanup.push(stop);
  warState = {set: (x) => set(x)};
  cleanup.push(() => { warState = null; });
  drawHist(); set(t);
  map.onLayout = () => paintMoves();
};

/* ---------------- battles ---------------- */
ROUTES.battles = async function () {
  const EV = D.ev;
  const years = [...new Set(EV.map(e => yearOf(e.s)))].sort();
  const kinds = [...new Set(EV.map(e => e.k))].sort();
  MAIN.innerHTML = `<p class="kicker">Battles</p><h1>Every action in the data</h1>
  <p class="lede">${EV.filter(e => e.k !== 'Campaign').length.toLocaleString()} battles, skirmishes, raids, sieges, ambushes, captures, massacres and naval actions. ${EV.filter(e => e.src !== 'u').length} have their own Wikipedia article; the rest come from the research dataset's state lists, regional histories and naval records. Click a row or a circle to open it.</p>
  <div class="ctl"><input id="bq" type="search" placeholder="Filter by name or place" aria-label="Filter battles">
  <select id="bth" aria-label="Theater"><option value="">All theaters</option>${Object.entries(D.th).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
  <select id="byr" aria-label="Year"><option value="">All years</option>${years.map(y => `<option>${y}</option>`).join('')}</select>
  <select id="bkd" aria-label="Kind"><option value="">All kinds</option>${kinds.map(k => `<option>${k}</option>`).join('')}</select>
  <select id="bwn" aria-label="Victor"><option value="">Any victor</option>${Object.entries(SIDE).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
  <select id="bnv" aria-label="Land or sea"><option value="">Land and sea</option><option value="0">Land</option><option value="1">Naval</option></select>
  <select id="bcf" aria-label="Confidence"><option value="">Any confidence</option><option value="h">High confidence</option><option value="hm">High or medium</option><option value="l">Low confidence</option></select>
  <select id="bsr" aria-label="Source"><option value="">All sources</option><option value="b">With a Wikipedia article</option><option value="u">Research dataset only</option><option value="fl">With Founders letters</option></select></div>
  <p class="note" id="bn2"></p>
  <div class="split"><div id="btab"></div><div><div class="mapcol"><div id="bmap"></div>${keysHtml(WINKEYS)}</div></div></div>
  ${undatedHtml()}`;
  const map = await new WarMap($('#bmap')).init();
  const tab = evTable($('#btab'), EV);
  function apply() {
    const q = $('#bq').value.trim().toLowerCase(), th = $('#bth').value, yr = $('#byr').value, kd = $('#bkd').value, wn = $('#bwn').value, nv = $('#bnv').value, cf = $('#bcf').value, sr = $('#bsr').value;
    const r = EV.filter(e => (!q || (e.n + ' ' + (e.pl || '')).toLowerCase().includes(q)) && (!th || e.th === th) && (!yr || yearOf(e.s) == yr) && (!kd || e.k === kd) && (!wn || (e.w || 'U') === wn) && (nv === '' || e.nv == nv)
      && (!cf || (e.cf && cf.includes(e.cf))) && (!sr || (sr === 'fl' ? e.fl : sr === 'u' ? e.src === 'u' : e.src !== 'u')));
    tab.set(r);
    $('#bn2').textContent = `${r.length} shown · ${r.filter(e => e.la == null).length} without a position`;
    map.setEvents(r);
    const b = bboxOf(r, .3);
    const world = needsWorld(b);
    map.setMode(world ? 'world' : 'na');
    map.home = world ? VIEWS.world : (r.length ? b : VIEWS.colonies);
    map.fit(map.home, true);
  }
  $$('.ctl input,.ctl select', MAIN).forEach(x => x.oninput = apply);
  apply();
};

function undatedHtml() {
  const U = D.undated || [];
  if (!U.length) return '';
  return `<h2 id="undated">Actions with no known date (${U.length})</h2><p class="note">These are listed in the sources without a date, so they cannot go on the timeline or the day-by-day map. Each is shown here with what the source says.</p>
  <div class="scroll"><table class="data"><thead><tr><th>Action</th><th>Where</th><th>What the source says</th></tr></thead><tbody>${U.map(x => `<tr><td>${esc(x.n)}<br><small class="muted">${esc(x.k)}${x.cf === 'l' ? ' · low confidence' : ''}</small></td><td>${esc([x.pl, x.st].filter(Boolean).join(', '))}</td><td>${esc(x.sum || '')}${x.res ? ` <b>${esc(x.res)}</b>` : ''}${(x.src || []).map(u => ` <a href="${esc(u)}" rel="noopener">${esc(host(u))}</a>`).join('')}</td></tr>`).join('')}</tbody></table></div>`;
}
async function loadDetails() { return D.det || (D.det = await get('battles.json')); }
async function loadPeople() { return D.people || (D.people = await get('people.json').catch(() => [])); }
async function loadUnits() { return D.units || (D.units = await get('units.json').catch(() => [])); }
async function loadShips() { return D.ships || (D.ships = await get('ships.json').catch(() => [])); }
async function loadMoves() {
  if (D.moves) return D.moves;
  D.moves = await get('moves.json').catch(() => []);
  D.forces = [...d3.group(D.moves, m => m.f)].map(([f, legs]) => ({f, id: forceSlug(f), legs, sd: d3.greatest(d3.rollups(legs, v => v.length, m => m.sd), x => x[1])[0], s: d3.min(legs, m => m.s), e: d3.max(legs, m => m.e), cmd: [...new Set(legs.map(m => m.cmd).filter(Boolean))]}));
  D.forceid = Object.fromEntries(D.forces.map(x => [x.id, x]));
  return D.moves;
}
async function loadForts() { return D.forts || (D.forts = await get('forts.json').catch(() => [])); }
async function loadSoc() { if (!D.soc) { D.soc = await get('society.json').catch(() => []); D.socid = Object.fromEntries(D.soc.map(x => [x.id, x])); } return D.soc; }
async function loadLetters() { return D.letters || (D.letters = await get('letters.json').catch(() => ({}))); }
/* where each force stood at day t: [{f, sd, at:[lat,lon], txt, leg}] */
function forcesAt(t, maxAge = 75) {
  const out = [];
  for (const F of D.forces || []) {
    if (F.s > t || F.e < t - maxAge) continue;
    let cur = null;
    for (const m of F.legs) if (m.s <= t && (!cur || m.s >= cur.s)) cur = m;
    if (!cur) continue;
    let at = cur.b || cur.a;
    const moving = !['encampment', 'winter quarters'].includes(cur.ty) && cur.a && cur.b && t < cur.e + 1;
    if (moving) { const f = Math.max(0, Math.min(1, (t - cur.s + 0.5) / (cur.e - cur.s + 1))); at = [cur.a[0] + (cur.b[0] - cur.a[0]) * f, cur.a[1] + (cur.b[1] - cur.a[1]) * f]; }
    if (!at) continue;
    out.push({f: F.f, sd: cur.sd, cmd: cur.cmd, at, leg: cur, txt: (moving ? (MVT[cur.ty] || cur.ty) + ' to ' + (cur.tp || '?') : 'At ' + (cur.tp || cur.fp || '?')) + (cur.e > cur.s ? '' : ''), big: F.legs.length > 25});
  }
  return out;
}
function personLink(t, label) {
  const p = D.pidx && D.pidx[t];
  return p ? `<a href="#person/${p.id}">${esc(label || p.n)}</a>` : esc(label || t);
}

ROUTES.battle = async function (id) {
  const e = D.evid[id];
  if (!e) { MAIN.innerHTML = `<h1>Not found</h1><p>No battle called “${esc(id)}”. <a href="#battles">See all battles</a>.</p>`; return; }
  const [det, , , , letters] = await Promise.all([loadDetails(), loadPeople(), loadUnits(), loadShips(), loadLetters(), loadForts()]);
  indexThings();
  const d = det[id] || {}, U = d.u || {};
  const isWp = e.src !== 'u';
  const i = D.ev.indexOf(e);
  const prev = D.ev.slice(0, i).reverse().find(x => x.k !== 'Campaign'), next = D.ev.slice(i + 1).find(x => x.k !== 'Campaign');
  const camps = (e.cp || []).map(c => D.campid[c]).filter(Boolean);
  const cmdHtml = k => (d.cmdl && d.cmdl[k] && d.cmdl[k].length ? d.cmdl[k].filter(([t]) => D.pidx[t]).map(([t, l]) => personLink(t, l)).join(', ') : '');
  const cmdText = k => { const linked = cmdHtml(k); const all = (d.cmd && d.cmd[k] || []).join('; '); return linked ? linked + (all ? `<br><small class="muted">${esc(all)}</small>` : '') : esc(all) || '—'; };
  const unitHtml = k => { const ls = (d.unitl && d.unitl[k] || []).map(([t, l]) => D.uidx[t] ? `<a href="#unit/${D.uidx[t].id}">${esc(l)}</a>` : D.sidx[t] ? `<a href="#ship/${D.sidx[t].id}">${esc(l)}</a>` : null).filter(Boolean); return [...new Set(ls)].join(', '); };
  const sideName = k => (e.sd[k] || '').split('').map(c => SIDEL[c]).filter(Boolean).join(', ') || '—';
  const wpurl = 'https://en.wikipedia.org/wiki/' + encodeURIComponent((d.t || '').replace(/ /g, '_'));
  const linkedUnits = [unitHtml(0), unitHtml(1)];
  const forts = D.forts.filter(f => f.ev.includes(id));
  const L = letters[id] || [];
  const LC = L.filter(x => x[3] === 'c'), LP = L.filter(x => x[3] === 'p');
  const letterList = ls => `<ul class="letters">${ls.map(([t, dt, p]) => `<li><b>${esc(dt ? fmtDate(dayOf(dt), {short: true}) : '')}</b><a href="https://founders.archives.gov/documents/${esc(p)}" rel="noopener">${esc(t)}</a></li>`).join('')}</ul>`;
  const VF = {ok: 'checked against a source and found correct', minor: 'checked: minor errors found', major: 'checked: major errors found (since corrected where the checker gave a source)', unver: 'checked, but no source could confirm it', unverifiable: 'checked, but no source could confirm it', 'minor errors': 'checked: minor errors found', 'major errors': 'checked: major errors found'};
  const PREC = {site: 'at the site itself', 'county/region': 'at the centre of the town, county or region, not the exact site', state: 'only at the centre of the state'};
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#battles">Battles</a> · ${esc(e.k)} · ${esc(D.th[e.th] || '')}${confTag(e.cf)}</p>
    <h1>${esc(e.n)}</h1>
    <p>${esc(fmtRange(e))}${d.loc ? ' · ' + esc(d.loc) : ''}</p>
    <p>${badge(e.w)} ${d.res ? `<span>${esc(d.res)}</span>` : ''}${e.wi ? `<br><small>No source states a result; the winner is inferred from the description${U.wy ? `: “${esc(U.wy)}”` : ''}.</small>` : ''}</p>
    <div class="figs">${[[e.f[0], 'allied strength'], [e.f[1], 'British strength'], [e.c[0], 'allied casualties'], [e.c[1], 'British casualties'], [L.length || null, 'Founders letters']].filter(x => x[0] != null).map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('')}</div></div>
  <div class="stage"><div>
    ${d.img ? `<figure class="thumb"><img src="${esc(d.img)}" alt="" loading="lazy"><figcaption>Image from the Wikipedia article</figcaption></figure>` : ''}
    ${isWp ? `<div class="lead">${(d.lead || []).map(p => `<p>${esc(p)}</p>`).join('')}</div>
    <p class="src">From <a href="${wpurl}" rel="noopener">Wikipedia: ${esc(d.t)}</a>, CC BY-SA 4.0. Read the full article for the battle's course, sources and disputes.</p>` : ''}
    ${U.sum ? `${isWp ? '<h3>In the research dataset</h3>' : ''}<div class="lead"><p>${esc(U.sum)}</p>${U.sig ? `<p><b>Why it mattered.</b> ${esc(U.sig)}</p>` : ''}</div>` : ''}
    ${!isWp && !U.sum ? '<p class="muted">The sources give no description of this action beyond the details below.</p>' : ''}
    <h2>The two sides</h2>
    <div class="vs"><div class="l"></div><div class="h" style="color:${col(e.sd[0]?.[0] || 'A')}">${esc(sideName(0))}</div><div class="h" style="color:${col(e.sd[1]?.[0] || 'B')}">${esc(sideName(1))}</div>
      <div class="l">Combatants</div><div>${esc(d.flags?.[0] || '—').replace(/\n/g, '<br>')}</div><div>${esc(d.flags?.[1] || '—').replace(/\n/g, '<br>')}</div>
      <div class="l">Commanders</div><div>${cmdText(0)}</div><div>${cmdText(1)}</div>
      ${(d.units?.[0] || d.units?.[1]) ? `<div class="l">Units</div><div>${linkedUnits[0] || esc(d.units[0] || '—').replace(/\n/g, '<br>')}</div><div>${linkedUnits[1] || esc(d.units[1] || '—').replace(/\n/g, '<br>')}</div>` : ''}
      <div class="l">Strength</div><div>${esc(d.strr?.[0] || '—').replace(/\n/g, '<br>')}</div><div>${esc(d.strr?.[1] || '—').replace(/\n/g, '<br>')}</div>
      <div class="l">Casualties and losses</div><div>${esc(d.casr?.[0] || '—').replace(/\n/g, '<br>')}</div><div>${esc(d.casr?.[1] || '—').replace(/\n/g, '<br>')}</div>
      ${d.cas3 ? `<div class="l">Others</div><div style="grid-column:span 2">${esc(d.cas3).replace(/\n/g, '<br>')}</div>` : ''}
    </div>
    ${U.sn ? `<p class="note"><b>On the strengths:</b> ${esc(U.sn)}</p>` : ''}${U.cn ? `<p class="note"><b>On the losses:</b> ${esc(U.cn)}</p>` : ''}
    <p class="note">${isWp ? "Figures as the article's infobox gives them, filled in from the research dataset where the infobox has none." : 'Figures as the dataset records them.'} The totals above add killed, wounded, captured and missing; ranges use the low figure.</p>
    <div class="box"><h3>How sure is this record?</h3>
      <p>${e.cf ? confTag(e.cf).replace('margin-left:6px', '') + ' ' : ''}${e.cf === 'h' ? 'A source the researchers read states these facts.' : e.cf === 'm' ? 'The facts come from a single source, or a script filled some fields.' : e.cf === 'l' ? 'Only a list entry supports it, or the identification is uncertain.' : ''}
      ${U.vf ? ` A fact-checker ${esc(VF[U.vf] || U.vf)}${U.vn ? `: <i>${esc(U.vn)}</i>` : ''}.` : ''}</p>
      <p>${e.la == null ? 'The record has no map position.' : `The map places it ${esc(PREC[precOf(e)])}.`}</p>
      ${U.corr ? `<p class="note">Corrected after fact-checking: ${U.corr.map(([f, u]) => u ? `<a href="${esc(u)}" rel="noopener">${esc(f.replace(/_/g, ' '))}</a>` : esc(f.replace(/_/g, ' '))).join(', ')}.</p>` : ''}
      ${U.prop ? `<p class="note">Unverified corrections proposed, not applied: ${U.prop.map(([f, v, n]) => `${esc(f.replace(/_/g, ' '))} → ${esc(Array.isArray(v) ? v.join(', ') : v)}${n ? ` (${esc(n)})` : ''}`).join('; ')}.</p>` : ''}
      ${U.sw ? '<p class="note">The dataset listed the British side first; the columns are swapped here so the American or allied side is on the left.</p>' : ''}
      ${U.also ? `<p class="note">Also recorded as: ${U.also.map(x => esc(x[1])).join('; ')}.</p>` : ''}
      ${srcList(U.src)}
    </div>
    ${forts.length ? `<h2>Forts</h2><div class="chips">${forts.map(f => `<a class="chip" href="#fort/${f.id}">${esc(f.n)}</a>`).join('')}</div>` : ''}
    ${camps.length ? `<h2>Part of</h2><div class="chips">${camps.map(c => `<a class="chip" href="#campaign/${c.id}">${esc(c.n)}</a>`).join('')}</div>` : ''}
    ${L.length ? `<h2>Letters from Founders Online</h2>
      <p class="note">Letters in the papers of Washington, Adams, Franklin, Hamilton, Jay, Jefferson and Madison, matched to this action by script. ${LC.length ? 'Correspondence by or to its commanders, written from the start of the action to a week after it.' : ''} ${LP.length ? 'Letters whose title names the place, within two weeks.' : ''} Some will be related only by date and correspondent.</p>
      ${LC.length ? `<h3>Commanders' correspondence (${LC.length})</h3>${letterList(LC.slice(0, 12))}${LC.length > 12 ? `<details class="more"><summary>Show all ${LC.length}</summary>${letterList(LC.slice(12))}</details>` : ''}` : ''}
      ${LP.length ? `<h3>Letters naming the place (${LP.length})</h3>${letterList(LP.slice(0, 12))}${LP.length > 12 ? `<details class="more"><summary>Show all ${LP.length}</summary>${letterList(LP.slice(12))}</details>` : ''}` : ''}` : ''}
    <h2>Before and after</h2>
    <div class="two"><div>${prev ? `<p class="note">Previous</p><p><a href="#battle/${prev.id}">${esc(prev.n)}</a><br><small class="muted">${esc(fmtRange(prev))}</small></p>` : ''}</div><div>${next ? `<p class="note">Next</p><p><a href="#battle/${next.id}">${esc(next.n)}</a><br><small class="muted">${esc(fmtRange(next))}</small></p>` : ''}</div></div>
    <p><a class="btn" href="#war/${isoDay(e.s)}">See this day on the war map</a></p>
  </div>
  <div class="mapcol"><div id="dmap"></div><p class="note">Nearby actions within the war. The highlighted circle is this one.</p><h3>Nearby</h3><ul class="ticker" id="near"></ul></div></div>`;
  if (e.la != null) {
    const near = D.ev.filter(x => x.la != null && x !== e && x.k !== 'Campaign' && Math.hypot((x.la - e.la), (x.lo - e.lo) * Math.cos(e.la * Math.PI / 180)) < 1.2)
      .sort((a, b) => Math.hypot(a.la - e.la, a.lo - e.lo) - Math.hypot(b.la - e.la, b.lo - e.lo));
    const world = e.th === 'E' || e.th === 'I';
    const map = await new WarMap($('#dmap'), {mode: world ? 'world' : 'na'}).init();
    map.setEvents([...near, e], {cls: x => x === e ? 'hl' : 'old', labels: x => x === e, big: x => x === e});
    map.home = world ? [e.lo - 12, e.la - 8, e.lo + 12, e.la + 8] : [e.lo - .9, e.la - .6, e.lo + .9, e.la + .6];
    map.fit(map.home, false);
    $('#near').innerHTML = near.slice(0, 12).map(x => `<li data-id="${x.id}"><i class="dot" style="background:${col(x.w)}"></i><span>${esc(x.n)}</span><b>${yearOf(x.s)}</b></li>`).join('') || '<li><span></span><span class="muted">None within about 80 miles.</span></li>';
    $('#near').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  } else $('#dmap').outerHTML = '<p class="note">This event has no position in the data.</p>';
};

/* ---------------- campaigns ---------------- */
ROUTES.campaigns = async function () {
  await loadMoves();
  const C = D.camps;
  const evsOf = c => c.ev.map(i => D.evid[i]).filter(e => e && e.k !== 'Campaign');
  const big = C.filter(c => evsOf(c).length >= 8);
  MAIN.innerHTML = `<p class="kicker">Campaigns</p><h1>Campaigns and theaters</h1>
  <p class="lede">${C.length} campaigns, expeditions and theaters. The big ones come from Wikipedia's campaign boxes; the research dataset adds smaller expeditions, raids, cruises and the wars against the Cherokee and the Ohio nations. Open one to see its actions and, where the data has them, its marches.</p>
  <h2>The major campaigns</h2><div class="three" id="clist"></div>
  <h2>When each campaign ran</h2><div id="cgantt"></div>
  <h2>Every campaign</h2><div class="ctl"><input id="cq" type="search" placeholder="Filter campaigns" aria-label="Filter campaigns"></div><div id="ctab2"></div>`;
  const card = c => {
    const evs = evsOf(c);
    const w = k => evs.filter(e => k === 'A' ? allied(e.w) : e.w === k).length;
    return `<a class="card" href="#campaign/${c.id}"><h3>${esc(c.n)}</h3><p>${esc(fmtDate(c.s, {month: true}))} – ${esc(fmtDate(c.e, {month: true}))} · ${evs.length} actions</p>
    <p><span class="dot" style="background:var(--A)"></span>${w('A')} allied wins · <span class="dot" style="background:var(--B)"></span>${w('B')} British wins</p></a>`;
  };
  $('#clist').innerHTML = big.map(card).join('');
  const G = C.filter(c => evsOf(c).length >= 4);
  const el = $('#cgantt'), W = el.clientWidth || 700, rowH = 24, H = G.length * rowH + 30;
  const t0 = d3.min(G, c => c.s), t1 = d3.max(G, c => c.e);
  const x = d3.scaleLinear().domain([t0, t1]).range([230, W - 10]);
  const svg = d3.select(el).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`);
  for (let y = yearOf(t0) + 1; y <= yearOf(t1); y++) { const xx = x(dayOf(y + '-01-01')); svg.append('line').attr('class', 'gl').attr('x1', xx).attr('x2', xx).attr('y1', 0).attr('y2', H - 20); svg.append('text').attr('x', xx).attr('y', H - 6).attr('text-anchor', 'middle').text(y); }
  G.forEach((c, i) => {
    const g = svg.append('g').style('cursor', 'pointer').on('click', () => go('campaign/' + c.id));
    g.append('text').attr('x', 0).attr('y', i * rowH + 16).text(c.n.length > 34 ? c.n.slice(0, 33) + '…' : c.n).style('fill', 'var(--ink)').style('font-size', '13px');
    g.append('rect').attr('x', x(c.s)).attr('width', Math.max(3, x(c.e) - x(c.s))).attr('y', i * rowH + 5).attr('height', 14).attr('rx', 3).style('fill', 'var(--side2)').style('opacity', .35);
    for (const e of evsOf(c)) g.append('circle').attr('cx', x(e.s)).attr('cy', i * rowH + 12).attr('r', 3).style('fill', col(e.w));
  });
  $('#ctab2').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const nm = c => D.moves.filter(m => m.cp === c.id).length;
  C.forEach(c => { c._n = evsOf(c).length; c._m = nm(c); });
  const tab = sortable($('#ctab2 table'), C, [{h: 'Campaign', k: 'n', v: c => c.n.toLowerCase(), s: 1}, {h: 'Began', k: 's', v: c => c.s, s: 1}, {h: 'Theater', k: 't', v: c => c.tht || 'zz', s: 1}, {h: 'Actions', k: 'ev', v: c => c._n, n: 1, s: -1}, {h: 'March legs', k: 'm', v: c => c._m, n: 1, s: -1}],
    c => `<tr class="click" data-h="campaign/${c.id}"><td><a href="#campaign/${c.id}">${esc(c.n)}</a>${c.out ? `<br><small class="muted">${esc(c.out)}</small>` : ''}</td><td>${esc(fmtDate(c.s, {month: true}))}</td><td>${esc(c.tht || '')}</td><td class="n">${c._n || ''}</td><td class="n">${c._m || ''}</td></tr>`, ['s', 1]);
  $('#cq').oninput = () => { const q = $('#cq').value.toLowerCase(); tab.set(C.filter(c => c.n.toLowerCase().includes(q) || (c.sum || '').toLowerCase().includes(q))); };
};
ROUTES.campaign = async function (id) {
  const c = D.campid[id];
  if (!c) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  await Promise.all([loadMoves(), loadPeople(), loadUnits(), loadShips()]); indexThings();
  const evs = c.ev.map(i => D.evid[i]).filter(e => e && e.k !== 'Campaign');
  const mv = D.moves.filter(m => m.cp === c.id);
  const forces = [...new Set(mv.map(m => m.f))];
  const w = k => evs.filter(e => k === 'A' ? allied(e.w) : e.w === k).length;
  const plist = l => (l || []).map(n => personLink(n)).join(', ');
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#campaigns">Campaigns</a>${c.tht ? ' · ' + esc(c.tht) : ''}${confTag(c.cf)}</p><h1>${esc(c.n)}</h1><p>${esc(fmtDate(c.s))} – ${esc(fmtDate(c.e))}</p>
  <div class="figs">${[[evs.length, 'actions'], [w('A'), 'allied victories'], [w('B'), 'British victories'], [d3.sum(evs, e => e.c[0] || 0), 'allied casualties'], [d3.sum(evs, e => e.c[1] || 0), 'British casualties'], [mv.length || null, 'march legs']].filter(x => x[0] != null).map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('')}</div></div>
  ${c.sum || c.obj ? `<div class="lead">${c.sum && !c.sum.toLowerCase().startsWith(c.n.toLowerCase() + ':') ? `<p>${esc(c.sum)}</p>` : ''}${c.obj ? `<p><b>Objectives.</b> ${esc(c.obj)}</p>` : ''}${c.out ? `<p><b>Outcome.</b> ${esc(c.out)}</p>` : ''}
  ${c.ca && c.ca.length ? `<p><b>American and allied commanders.</b> ${plist(c.ca)}</p>` : ''}${c.cb && c.cb.length ? `<p><b>British commanders.</b> ${plist(c.cb)}</p>` : ''}</div>` : ''}
  ${c.inf ? '<p class="note">The dataset names no actions for this campaign, so the actions below are matched by date and by a shared commander. Treat the list as a guide.</p>' : ''}${c.rv ? "<p class=\"note\">The dataset names no actions for this campaign. The actions below were picked from those in its dates and area by a reviewer reading their names, places, commanders and the campaign's description.</p>" : ''}
  <div class="split"><div><div class="mapcol"><div id="cmap"></div><p class="note">${mv.length ? 'Lines are the marches and sailings recorded for this campaign (solid by land, dashed by sea); circles are its actions.' : "The line joins the campaign's actions in date order; it is not a march route."}</p>${keysHtml(WINKEYS.slice(0, 7))}
  ${forces.length ? `<h3>Forces on the move</h3><div class="chips">${forces.map(f => `<a class="chip" href="#march/${forceSlug(f)}">${esc(f)}</a>`).join('')}</div>` : ''}${srcList(c.src)}</div></div><div id="ctab"></div></div>`;
  const pts = [...evs, ...mv.flatMap(m => [m.a, m.b]).filter(Boolean).map(p => ({la: p[0], lo: p[1]}))];
  const b = bboxOf(pts, .4), world = needsWorld(b);
  const map = await new WarMap($('#cmap'), {mode: world ? 'world' : 'na'}).init();
  map.setEvents(evs, {routes: mv.length ? [] : [{ev: evs}], labels: e => totc(e) > 300 || evs.length < 12});
  map.onLayout = () => map.setMoves(mv, []);
  map.setMoves(mv, []);
  map.home = b; map.fit(b);
  if (evs.length) evTable($('#ctab'), evs); else $('#ctab').innerHTML = '<p class="muted">No actions in the data are linked to this campaign.</p>';
};

/* ---------------- people ---------------- */
function indexThings() {
  if (D.pidx && D.uidx && D.sidx) return;
  D.pidx = {}; for (const p of D.people || []) { D.pidx[p.t] = p; for (const a of p.alias || []) D.pidx[a] = p; }
  D.pid = Object.fromEntries((D.people || []).map(p => [p.id, p]));
  D.uidx = {}; for (const u of D.units || []) { D.uidx[u.t] = u; for (const a of u.alias || []) D.uidx[a] = u; }
  D.uid = Object.fromEntries((D.units || []).map(u => [u.id, u]));
  D.sidx = {}; for (const s of D.ships || []) { D.sidx[s.t] = s; for (const a of s.alias || []) D.sidx[a] = s; }
  D.sid = Object.fromEntries((D.ships || []).map(s => [s.id, s]));
}
const SIDECHIP = {A: 'American', B: 'British', L: 'Loyalist', F: 'French', S: 'Spanish', G: 'German', N: 'Native nations', D: 'Dutch', M: 'Mysore', O: 'Other'};
ROUTES.people = async function () {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const P = D.people;
  MAIN.innerHTML = `<p class="kicker">People</p><h1>Commanders and leaders</h1>
  <p class="lede">${P.length.toLocaleString()} people: every commander named in a battle infobox, the Continental Army's generals, the British generals and admirals, the signers of the Declaration of Independence, and the officers, diplomats, spies, Loyalists and Native leaders in the research dataset. A person's battles are the actions where they are named as a commander.</p>
  <div class="ctl"><input id="pq" type="search" placeholder="Filter by name" aria-label="Filter people"><select id="ps" aria-label="Side"><option value="">All sides</option>${Object.entries(SIDECHIP).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
  <select id="pr" aria-label="Role"><option value="">Any role</option><option value="cmd">Commanded in a battle here</option><option value="sig">Signed the Declaration</option></select></div>
  <div id="ptab"></div>`;
  $('#ptab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const rec = p => { const evs = p.ev.map(i => D.evid[i]).filter(e => e && e.k !== 'Campaign'); const mine = p.sd === 'B' || p.sd === 'L' || p.sd === 'G' || p.sd === 'N' ? 'B' : 'A'; return [evs.filter(e => mine === 'A' ? allied(e.w) : e.w === 'B').length, evs.filter(e => mine === 'A' ? e.w === 'B' : allied(e.w)).length, evs.length]; };
  P.forEach(p => p._r = rec(p));
  const tab = sortable($('table', MAIN), P, [
    {h: 'Name', k: 'n', v: p => p.sort || p.n, s: 1}, {h: 'Side', k: 's', v: p => p.sd, s: 1}, {h: 'Life', k: 'b', v: p => p.b, s: 1},
    {h: 'Battles here', k: 'ev', v: p => p._r[2], n: 1, s: -1}, {h: 'Won', k: 'w', v: p => p._r[0], n: 1, s: -1}, {h: 'Lost', k: 'l', v: p => p._r[1], n: 1, s: -1}],
    p => `<tr class="click" data-h="person/${p.id}"><td><a href="#person/${p.id}">${esc(p.n)}</a><br><small class="muted">${esc(p.desc || '')}</small></td><td><span class="dot" style="background:${col(p.sd === 'L' || p.sd === 'G' || p.sd === 'N' ? 'B' : p.sd === 'D' ? 'N' : p.sd)}"></span>${esc(SIDECHIP[p.sd] || '')}</td><td>${p.b || '?'}–${p.d || '?'}</td><td class="n">${p._r[2] || ''}</td><td class="n">${p._r[2] ? p._r[0] : ''}</td><td class="n">${p._r[2] ? p._r[1] : ''}</td></tr>`, ['ev', -1]);
  const apply = () => { const q = $('#pq').value.toLowerCase(), s = $('#ps').value, r = $('#pr').value; tab.set(P.filter(p => (!q || p.n.toLowerCase().includes(q)) && (!s || p.sd === s) && (!r || (r === 'cmd' ? p.ev.length : p.sig)))); };
  $('#pq').oninput = $('#ps').oninput = $('#pr').oninput = apply;
};
ROUTES.person = async function (id) {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const p = D.pid[id];
  if (!p) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  const evs = p.ev.map(i => D.evid[i]).filter(e => e && e.k !== 'Campaign').sort((a, b) => a.s - b.s);
  { const mine = p.sd === 'B' || p.sd === 'L' || p.sd === 'G' || p.sd === 'N' ? 'B' : 'A'; p._r = [evs.filter(e => mine === 'A' ? allied(e.w) : e.w === 'B').length, evs.filter(e => mine === 'A' ? e.w === 'B' : allied(e.w)).length, evs.length]; }
  const wpurl = 'https://en.wikipedia.org/wiki/' + encodeURIComponent(p.t.replace(/ /g, '_'));
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#people">People</a> · ${esc(SIDECHIP[p.sd] || '')}</p><h1>${esc(p.n)}</h1><p>${esc(p.desc || '')}${p.b || p.d ? ` · ${p.b || '?'}–${p.d || '?'}` : ''}</p>
  ${p.rank ? `<p>${esc(p.rank)}</p>` : ''}
  ${evs.length ? `<div class="figs">${[[evs.length, 'battles commanded here'], [p._r ? p._r[0] : '', 'won'], [p._r ? p._r[1] : '', 'lost']].map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('')}</div>` : ''}</div>
  <div class="stage"><div>${p.img ? `<img class="pimg" src="${esc(p.img)}" alt="" loading="lazy">` : ''}<div class="lead">${(p.lead || []).map(x => `<p>${esc(x)}</p>`).join('')}</div>
  ${p.nw ? '' : `<p class="src">From <a href="${wpurl}" rel="noopener">Wikipedia: ${esc(p.t)}</a>, CC BY-SA 4.0.</p>`}
  ${p.roles || p.pos ? `<div class="box">${p.roles ? `<p><b>Roles.</b> ${esc(p.roles.join(', '))}${p.nat ? ` · ${esc(p.nat)}` : ''}</p>` : ''}${p.pos && p.pos.length ? `<p><b>Positions.</b></p><ul>${p.pos.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}${p.cf ? `<p class="note">Research dataset record ${confTag(p.cf)}</p>` : ''}${srcList(p.src)}</div>` : (p.src ? srcList(p.src) : '')}
  ${evs.length ? `<h2>Battles in the data</h2><ul class="svc" id="psvc">${evs.map(e => `<li data-id="${e.id}"><b>${esc(fmtRange(e))}</b><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span></li>`).join('')}</ul>` : '<p class="note">This person is not named as a commander in any action in the data.</p>'}
  </div><div class="mapcol">${evs.length ? '<div id="pmap"></div><p class="note">The line joins the battles in date order.</p>' : ''}</div></div>`;
  if (evs.length) {
    const b = bboxOf(evs, .4), world = needsWorld(b);
    const map = await new WarMap($('#pmap'), {mode: world ? 'world' : 'na'}).init();
    map.setEvents(evs, {routes: [{ev: evs, color: 'var(--hl)'}], labels: () => evs.length < 14});
    map.home = b; map.fit(b);
    $('#psvc').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  }
};

/* ---------------- units ---------------- */
const ARMY = {C: 'Continental Army', M: 'State troops and militia', R: 'British regulars', L: 'Loyalist units', G: 'German auxiliaries', F: 'French army', O: 'Other'};
ROUTES.units = async function () {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const U = D.units;
  MAIN.innerHTML = `<p class="kicker">Regiments and units</p><h1>Trace a regiment</h1>
  <p class="lede">${U.length} regiments, legions, corps and militia brigades: Continental regiments state by state, British regiments of foot, Loyalist provincial corps, the German auxiliaries and the French regiments. A unit's battles come from its own record (infobox or dataset) and from the actions that name it.</p>
  <div class="ctl"><input id="uq" type="search" placeholder="Filter by name" aria-label="Filter units"><select id="ua" aria-label="Army"><option value="">All armies</option>${Object.entries(ARMY).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
  <label><input type="checkbox" id="uh"> Only units with battles in the data</label></div>
  <div class="split"><div id="utab"></div><div class="mapcol"><div id="umap"></div><p class="note" id="unote">Pick units to compare their battles on the map.</p></div></div>`;
  $('#utab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const tab = sortable($('table', MAIN), U, [
    {h: 'Unit', k: 'n', v: u => u.n, s: 1}, {h: 'Army', k: 'a', v: u => u.a, s: 1}, {h: 'From', k: 'st', v: u => u.st || 'zz', s: 1}, {h: 'Battles', k: 'ev', v: u => u.ev.length, n: 1, s: -1}],
    u => `<tr class="click" data-h="unit/${u.id}"><td><a href="#unit/${u.id}">${esc(u.n)}</a>${u.act ? `<br><small class="muted">${esc(u.act)}</small>` : ''}</td><td>${esc(ARMY[u.a] || '')}</td><td>${esc(u.st || '')}</td><td class="n">${u.ev.length || ''}</td></tr>`, ['ev', -1]);
  const map = await new WarMap($('#umap')).init();
  const apply = () => {
    const q = $('#uq').value.toLowerCase(), a = $('#ua').value, h = $('#uh').checked;
    const r = U.filter(u => (!q || u.n.toLowerCase().includes(q)) && (!a || u.a === a) && (!h || u.ev.length));
    tab.set(r);
    const evs = [...new Set(r.flatMap(u => u.ev))].map(i => D.evid[i]).filter(Boolean);
    map.setEvents(evs);
    $('#unote').textContent = `${r.length} units · ${evs.length} battles between them.`;
  };
  $('#uq').oninput = $('#ua').oninput = $('#uh').onchange = apply; apply();
};
ROUTES.unit = async function (id) {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const u = D.uid[id];
  if (!u) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  const evs = u.ev.map(i => D.evid[i]).filter(e => e && e.k !== 'Campaign').sort((a, b) => a.s - b.s);
  const wpurl = 'https://en.wikipedia.org/wiki/' + encodeURIComponent(u.t.replace(/ /g, '_'));
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#units">Regiments and units</a> · ${esc(ARMY[u.a] || '')}</p><h1>${esc(u.n)}</h1><p>${[u.act, u.st, u.type].filter(Boolean).map(esc).join(' · ')}</p>
  <div class="figs"><div class="fig"><b>${evs.length}</b><span>battles in the data</span></div>${u.bt ? `<div class="fig"><b>${u.bt.length}</b><span>battle honours listed</span></div>` : ''}</div></div>
  <div class="stage"><div>${u.img ? `<figure class="thumb"><img src="${esc(u.img)}" alt="" loading="lazy"></figure>` : ''}<div class="lead">${(u.lead || []).map(x => `<p>${esc(x)}</p>`).join('')}</div>
  ${u.nw ? '' : `<p class="src">From <a href="${wpurl}" rel="noopener">Wikipedia: ${esc(u.t)}</a>, CC BY-SA 4.0.</p>`}${u.cf ? `<p class="note">Research dataset record ${confTag(u.cf)}</p>` : ''}${srcList(u.src)}
  ${evs.length ? `<h2>Service</h2><ul class="svc" id="usvc">${evs.map(e => `<li data-id="${e.id}"><b>${esc(fmtRange(e))}</b><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span></li>`).join('')}</ul>` : ''}
  ${u.bt && u.bt.length ? `<h3>All battles the article lists</h3><p class="note">${u.bt.map(esc).join(' · ')}</p>` : ''}
  ${u.cmd && u.cmd.length ? `<h3>Commanders</h3><p>${u.cmd.map(([t, l]) => personLink(t, l)).join(', ')}</p>` : ''}
  </div><div class="mapcol">${evs.length ? '<div id="umap"></div><p class="note">The line joins the unit\'s battles in date order; it is not the route it marched.</p>' : ''}</div></div>`;
  if (evs.length) {
    const b = bboxOf(evs, .4), world = needsWorld(b);
    const map = await new WarMap($('#umap'), {mode: world ? 'world' : 'na'}).init();
    map.setEvents(evs, {routes: [{ev: evs, color: 'var(--hl)'}], labels: () => evs.length < 14});
    map.home = b; map.fit(b);
    $('#usvc').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  }
};

/* ---------------- navy ---------------- */
ROUTES.navy = async function () {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const NV = D.ev.filter(e => e.nv);
  const S = D.ships;
  MAIN.innerHTML = `<p class="kicker">Navy</p><h1>The war at sea</h1>
  <p class="lede">${NV.length} naval actions, from Machias and Valcour Island to the Chesapeake, the Saintes and the Bay of Bengal, and ${S.length} ships of the Continental, state, French, Spanish, Dutch and Royal navies and the privateers.</p>
  <div class="split"><div><div class="mapcol"><div id="nmap"></div>${keysHtml(WINKEYS.slice(0, 7))}</div></div><div><h2 style="margin-top:0">Naval actions</h2><div id="ntab"></div></div></div>
  <h2>Ships</h2><div class="ctl"><input id="sq" type="search" placeholder="Filter ships" aria-label="Filter ships"><select id="ss" aria-label="Navy"><option value="">All navies</option><option value="A">Continental and state navies</option><option value="B">Royal Navy</option><option value="F">French navy</option><option value="S">Spanish navy</option><option value="N">Dutch navy</option><option value="O">Other</option></select></div><div id="stab"></div>`;
  const map = await new WarMap($('#nmap'), {mode: 'world'}).init();
  map.setEvents(NV); map.home = VIEWS.world; map.fit(VIEWS.world);
  evTable($('#ntab'), NV);
  $('#stab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const tab = sortable($('#stab table'), S, [{h: 'Ship', k: 'n', v: s => s.n, s: 1}, {h: 'Navy', k: 's', v: s => s.sd, s: 1}, {h: 'Type', k: 'ty', v: s => s.type || 'zz', s: 1}, {h: 'Guns', k: 'g', v: s => s.guns, n: 1, s: -1}, {h: 'Actions here', k: 'ev', v: s => s.ev.length, n: 1, s: -1}],
    s => `<tr class="click" data-h="ship/${s.id}"><td><a href="#ship/${s.id}">${esc(s.n)}</a>${s.fate ? `<br><small class="muted">${esc(s.fate)}</small>` : ''}</td><td><span class="dot" style="background:${col(s.sd)}"></span>${esc(SIDE[s.sd] || '')}</td><td>${esc(s.type || '')}</td><td class="n">${s.guns || ''}</td><td class="n">${s.ev.length || ''}</td></tr>`, ['ev', -1]);
  const apply = () => { const q = $('#sq').value.toLowerCase(), sd = $('#ss').value; tab.set(S.filter(s => (!q || s.n.toLowerCase().includes(q)) && (!sd || s.sd === sd))); };
  $('#sq').oninput = $('#ss').oninput = apply;
};
ROUTES.ship = async function (id) {
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const s = D.sid[id];
  if (!s) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  const evs = s.ev.map(i => D.evid[i]).filter(Boolean).sort((a, b) => a.s - b.s);
  const wpurl = 'https://en.wikipedia.org/wiki/' + encodeURIComponent(s.t.replace(/ /g, '_'));
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#navy">Navy</a> · ${esc(SIDE[s.sd] || '')}</p><h1>${esc(s.n)}</h1><p>${[s.type, s.guns ? s.guns + ' guns' : '', s.fate].filter(Boolean).map(esc).join(' · ')}</p></div>
  <div class="stage"><div>${s.img ? `<figure class="thumb"><img src="${esc(s.img)}" alt="" loading="lazy"></figure>` : ''}<div class="lead">${(s.lead || []).map(x => `<p>${esc(x)}</p>`).join('')}</div>
  ${s.nw ? '' : `<p class="src">From <a href="${wpurl}" rel="noopener">Wikipedia: ${esc(s.t)}</a>, CC BY-SA 4.0.</p>`}
  ${s.navy || s.cmd?.length || s.built ? `<div class="box">${s.navy ? `<p><b>Navy or owner.</b> ${esc(s.navy)}</p>` : ''}${s.built ? `<p><b>Launched or acquired.</b> ${esc(s.built)}</p>` : ''}${s.cmd?.length ? `<p><b>Commanders.</b> ${s.cmd.map(n => personLink(n)).join(', ')}</p>` : ''}${s.cf ? `<p class="note">Research dataset record ${confTag(s.cf)}</p>` : ''}${srcList(s.src)}</div>` : ''}
  ${evs.length ? `<h2>Actions in the data</h2><ul class="svc" id="ssvc">${evs.map(e => `<li data-id="${e.id}"><b>${esc(fmtRange(e))}</b><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span></li>`).join('')}</ul>` : ''}
  </div><div class="mapcol">${evs.length ? '<div id="smap"></div>' : ''}</div></div>`;
  if (evs.length) {
    const b = bboxOf(evs, .6), world = needsWorld(b);
    const map = await new WarMap($('#smap'), {mode: world ? 'world' : 'na'}).init();
    map.setEvents(evs, {routes: [{ev: evs, color: 'var(--hl)', dash: '4 4'}], labels: () => true});
    map.home = b; map.fit(b);
    $('#ssvc').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  }
};

/* ---------------- marches and camps ---------------- */
const SIDEF = {A: 'American', B: 'British', F: 'French', S: 'Spanish', O: 'Mixed'};
ROUTES.marches = async function () {
  await loadMoves();
  const F = D.forces.slice().sort((a, b) => b.legs.length - a.legs.length);
  const years = d3.range(1775, 1784);
  MAIN.innerHTML = `<p class="kicker">Marches and camps</p><h1>Where the armies went</h1>
  <p class="lede">${D.moves.length} legs of marches, sailings, river crossings, retreats, encampments and winter quarters for ${F.length} armies, columns and fleets: Washington's headquarters from Cambridge to Newburgh, every camp on Rochambeau's road to Yorktown and back, Burgoyne's descent of the Hudson, Cornwallis's chase across the Carolinas and more. Pick a force to follow it.</p>
  <div class="ctl"><select id="myr" aria-label="Year"><option value="">All years</option>${years.map(y => `<option>${y}</option>`).join('')}</select>
  <select id="msd" aria-label="Side"><option value="">All sides</option>${Object.entries(SIDEF).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
  <input id="mq" type="search" placeholder="Filter by force or commander" aria-label="Filter forces"></div>
  <div class="split"><div><div class="mapcol"><div id="mmap"></div>${keysHtml([['var(--A)', 'American'], ['var(--B)', 'British'], ['var(--F)', 'French'], ['var(--S)', 'Spanish']])}<p class="note">Solid lines are marches, dashed lines voyages, dotted lines retreats. Hover for details; click to follow the force.</p></div></div><div id="mtab"></div></div>`;
  $('#mtab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const tab = sortable($('#mtab table'), F, [{h: 'Force', k: 'f', v: x => x.f.toLowerCase(), s: 1}, {h: 'Side', k: 'sd', v: x => x.sd, s: 1}, {h: 'From', k: 's', v: x => x.s, s: 1}, {h: 'Legs', k: 'n', v: x => x.legs.length, n: 1, s: -1}],
    x => `<tr class="click" data-h="march/${x.id}"><td><a href="#march/${x.id}">${esc(x.f)}</a>${x.cmd.length ? `<br><small class="muted">${esc(x.cmd.slice(0, 3).join(', '))}</small>` : ''}</td><td><span class="dot" style="background:${col(x.sd)}"></span>${esc(SIDEF[x.sd] || '')}</td><td>${esc(fmtDate(x.s, {month: true}))}${yearOf(x.e) !== yearOf(x.s) ? '–' + yearOf(x.e) : ''}</td><td class="n">${x.legs.length}</td></tr>`, ['n', -1]);
  const map = await new WarMap($('#mmap')).init();
  let legs = [];
  map.onLayout = () => map.setMoves(legs, []);
  const apply = () => {
    const y = $('#myr').value, sd = $('#msd').value, q = $('#mq').value.toLowerCase();
    const fs = F.filter(x => (!sd || x.sd === sd) && (!q || (x.f + ' ' + x.cmd.join(' ')).toLowerCase().includes(q)) && (!y || x.legs.some(m => yearOf(m.s) == y)));
    tab.set(fs);
    const set = new Set(fs.map(x => x.f));
    legs = D.moves.filter(m => set.has(m.f) && (!y || yearOf(m.s) == y));
    map.setMoves(legs, []);
    const pts = legs.flatMap(m => [m.a, m.b]).filter(Boolean).map(p => ({la: p[0], lo: p[1]}));
    const b = pts.length ? bboxOf(pts, .2) : VIEWS.colonies;
    map.setMode(needsWorld(b) ? 'world' : 'na'); map.home = b; map.fit(b, true);
  };
  $('#myr').onchange = $('#msd').onchange = apply; $('#mq').oninput = apply;
  apply();
};
ROUTES.march = async function (id) {
  await loadMoves();
  const F = D.forceid[id];
  if (!F) { MAIN.innerHTML = '<h1>Not found</h1><p><a href="#marches">All forces</a></p>'; return; }
  await Promise.all([loadPeople(), loadUnits(), loadShips()]); indexThings();
  const legs = F.legs.slice().sort((a, b) => a.s - b.s);
  const camps = [...new Set(legs.map(m => m.cp).filter(Boolean))].map(c => D.campid[c]).filter(Boolean);
  const evs = D.ev.filter(e => e.k !== 'Campaign' && e.la != null && e.s >= F.s - 2 && e.s <= F.e + 2 && legs.some(m => Math.abs(m.s - e.s) <= 3 && [m.a, m.b].some(p => p && Math.hypot(p[0] - e.la, p[1] - e.lo) < .25)));
  // the force's path: every leg's start and end in order, so a chain of camps still draws as a route
  const path = [];
  for (const m of legs) for (const p of [m.a, m.b]) if (p && (!path.length || Math.hypot(p[0] - path.at(-1).p[0], p[1] - path.at(-1).p[1]) > 1e-4)) path.push({p, m});
  const links = path.slice(1).map((x, k) => ({...x.m, a: path[k].p, b: x.p, fp: path[k].m === x.m ? x.m.fp : (path[k].m.tp || path[k].m.fp), tp: x.p === x.m.a ? (x.m.fp || x.m.tp) : (x.m.tp || x.m.fp), ty: x.m.ty === 'sea transport' ? 'sea transport' : x.m.ty === 'retreat' ? 'retreat' : 'march'}));
  const miles = d3.sum(links, m => d3.geoDistance([m.a[1], m.a[0]], [m.b[1], m.b[0]]) * 3959);
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#marches">Marches and camps</a> · ${esc(SIDEF[F.sd] || '')}</p><h1>${esc(F.f)}</h1><p>${esc(fmtDate(F.s))} – ${esc(fmtDate(F.e))}${F.cmd.length ? ' · ' + F.cmd.map(n => personLink(n)).join(', ') : ''}</p>
  <div class="figs">${[[legs.length, 'legs'], [Math.round(miles), 'miles in straight lines'], [legs.filter(m => m.ty === 'encampment' || m.ty === 'winter quarters').length, 'camps and winter quarters'], [evs.length, 'actions on the way']].map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('')}</div></div>
  <div class="ctl"><button id="mplay">Play the route</button><span class="note" id="mnow"></span></div>
  <div class="split"><div><div class="mapcol"><div id="fmap"></div><p class="note">The route joins each stop to the next in date order; distances are straight lines between stops, so real roads were longer. Squares are camps and headquarters.</p>
  ${camps.length ? `<h3>Campaigns</h3><div class="chips">${camps.map(c => `<a class="chip" href="#campaign/${c.id}">${esc(c.n)}</a>`).join('')}</div>` : ''}
  ${evs.length ? `<h3>Actions along the route</h3><ul class="ticker" id="fev">${evs.map(e => `<li data-id="${e.id}"><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span><b>${esc(fmtDate(e.s, {short: true}))}</b></li>`).join('')}</ul>` : ''}</div></div>
  <div><h2 style="margin-top:0">Leg by leg</h2><div class="scroll"><table class="data"><thead><tr><th>Date</th><th>Leg</th><th class="n">Men</th></tr></thead><tbody id="flegs">${legs.map((m, k) => `<tr data-k="${k}"><td>${esc(m.e > m.s ? fmtDate(m.s, {short: true}) + ' – ' + fmtDate(m.e, {short: true, noyear: yearOf(m.s) === yearOf(m.e)}) : fmtDate(m.s, {short: true}))}</td><td><b>${esc(MVT[m.ty] || m.ty || '')}</b>: ${m.ty === 'encampment' || m.ty === 'winter quarters' ? esc(m.tp || m.fp || '') : `${esc(m.fp || '?')} → ${esc(m.tp || '?')}`}${m.note ? `<br><small class="muted">${esc(m.note)}</small>` : ''}${m.cf === 'l' ? ' <small class="muted">(low confidence)</small>' : ''}</td><td class="n">${fmt(m.n)}</td></tr>`).join('')}</tbody></table></div>
  ${srcList([...new Set(legs.flatMap(m => m.src || []))].slice(0, 30))}</div></div>`;
  const pts = legs.flatMap(m => [m.a, m.b]).filter(Boolean).map(p => ({la: p[0], lo: p[1]}));
  const b = bboxOf(pts, .25), world = needsWorld(b);
  const map = await new WarMap($('#fmap'), {mode: world ? 'world' : 'na'}).init();
  const stops = legs.filter(m => m.ty === 'encampment' || m.ty === 'winter quarters').map(m => ({f: F.f, sd: m.sd, at: m.b || m.a, txt: `${MVT[m.ty]} at ${m.tp || m.fp}, ${fmtDate(m.s, {short: true})}${m.e > m.s ? ' – ' + fmtDate(m.e, {short: true}) : ''}`, label: legs.length < 40 && m.ty === 'winter quarters' ? (m.tp || m.fp || '').split(',')[0] : null}));
  let shown = links, extra = stops;
  const paint = () => map.setMoves(shown, extra);
  map.onLayout = paint;
  map.setEvents(evs, {cls: () => 'old'});
  paint(); map.home = b; map.fit(b);
  if ($('#fev')) $('#fev').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  let raf = 0, playing = false;
  const stop = () => { playing = false; cancelAnimationFrame(raf); $('#mplay').textContent = 'Play the route'; shown = links; extra = stops; paint(); $('#mnow').textContent = ''; };
  $('#mplay').onclick = () => {
    if (playing) return stop();
    playing = true; $('#mplay').textContent = 'Stop';
    let t = F.s, last = 0; const span = Math.max(30, F.e - F.s), rate = span / 20;  // whole route in about 20 seconds
    const frame = ts => {
      if (!playing) return;
      const dt = Math.min(100, ts - (last || ts)); last = ts; t += rate * dt / 1000;
      shown = links.filter(m => m.s <= t);
      const here = forcesAt(t, 1e5).filter(p => p.f === F.f);
      extra = here.map(p => ({...p, big: true}));
      paint();
      $('#mnow').textContent = fmtDate(Math.floor(t)) + (here[0] ? ' · ' + here[0].txt : '');
      if (t > F.e + 1) { playing = false; $('#mplay').textContent = 'Play the route'; return; }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
  };
  cleanup.push(() => { playing = false; cancelAnimationFrame(raf); });
};

/* ---------------- forts ---------------- */
ROUTES.forts = async function () {
  const FT = await loadForts();
  const types = [...new Set(FT.map(f => f.ty).filter(Boolean))].sort();
  MAIN.innerHTML = `<p class="kicker">Forts</p><h1>Forts, redoubts and lines</h1>
  <p class="lede">${FT.length} fortifications, from Ticonderoga and West Point to the sand forts of Charleston and the blockhouses of the frontier, with who held each one and when, and the actions fought at them.</p>
  <div class="ctl"><input id="fq" type="search" placeholder="Filter forts" aria-label="Filter forts"><select id="fty" aria-label="Type"><option value="">All types</option>${types.map(t => `<option>${esc(t)}</option>`).join('')}</select></div>
  <div class="split"><div><div class="mapcol"><div id="ftmap"></div><p class="note">Squares are forts, coloured by who held them first in the data; hover for the name, click to open.</p></div></div><div id="fttab"></div></div>`;
  $('#fttab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const tab = sortable($('#fttab table'), FT, [{h: 'Fort', k: 'n', v: f => f.n.toLowerCase(), s: 1}, {h: 'Type', k: 'ty', v: f => f.ty || 'zz', s: 1}, {h: 'Where', k: 'st', v: f => f.st || 'zz', s: 1}, {h: 'Actions', k: 'ev', v: f => f.ev.length, n: 1, s: -1}],
    f => `<tr class="click" data-h="fort/${f.id}"><td><a href="#fort/${f.id}">${esc(f.n)}</a>${f.pl ? `<br><small class="muted">${esc(f.pl)}</small>` : ''}</td><td>${esc(f.ty || '')}</td><td>${esc(f.st || '')}</td><td class="n">${f.ev.length || ''}</td></tr>`, ['ev', -1]);
  const map = await new WarMap($('#ftmap')).init();
  let fs = FT;
  const firstSide = f => { const m = /^(American|British|French|Spanish|Loyalist)/i.exec(f.ctl || ''); return m ? ({american: 'A', british: 'B', loyalist: 'B', french: 'F', spanish: 'S'})[m[1].toLowerCase()] : 'O'; };
  const paint = () => map.setMoves([], fs.filter(f => f.la != null).map(f => ({f: f.n, sd: firstSide(f), at: [f.la, f.lo], txt: [f.ty, f.ctl].filter(Boolean).join(' · '), id: f.id})), {click: p => go('fort/' + p.id)});
  map.onLayout = paint;
  const apply = () => { const q = $('#fq').value.toLowerCase(), ty = $('#fty').value; fs = FT.filter(f => (!q || (f.n + ' ' + (f.pl || '') + ' ' + (f.st || '')).toLowerCase().includes(q)) && (!ty || f.ty === ty)); tab.set(fs); paint(); };
  $('#fq').oninput = $('#fty').onchange = apply; apply();
};
ROUTES.fort = async function (id) {
  const FT = await loadForts();
  const f = FT.find(x => x.id === id);
  if (!f) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  const evs = f.ev.map(i => D.evid[i]).filter(Boolean).sort((a, b) => a.s - b.s);
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#forts">Forts</a> · ${esc(f.ty || '')}${confTag(f.cf)}</p><h1>${esc(f.n)}</h1><p>${[f.pl, f.st].filter(Boolean).map(esc).join(', ')}${f.bu ? ' · built or first held ' + esc(f.bu) : ''}</p></div>
  <div class="stage"><div><div class="lead">${f.sum ? `<p>${esc(f.sum)}</p>` : ''}</div>
  ${f.alt.length ? `<p class="note">Also called ${f.alt.map(esc).join(', ')}.</p>` : ''}
  ${f.ctl ? `<h2>Who held it</h2><ul class="svc">${f.ctl.split(/;\s*/).filter(Boolean).map(x => `<li style="grid-template-columns:1fr;cursor:default"><span>${esc(x)}</span></li>`).join('')}</ul>` : ''}
  ${evs.length ? `<h2>Actions here</h2><ul class="svc" id="fsvc">${evs.map(e => `<li data-id="${e.id}"><b>${esc(fmtRange(e))}</b><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span></li>`).join('')}</ul>` : ''}
  ${srcList(f.src)}</div><div class="mapcol">${f.la != null ? '<div id="fmap1"></div>' : '<p class="note">No position in the data.</p>'}</div></div>`;
  if ($('#fsvc')) $('#fsvc').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  if (f.la != null) {
    const map = await new WarMap($('#fmap1')).init();
    const pt = [{f: f.n, sd: 'O', at: [f.la, f.lo], txt: f.ty, label: f.n, big: true}];
    map.onLayout = () => map.setMoves([], pt, {click: () => {}});
    map.setEvents(evs, {cls: () => 'old'}); map.onLayout();
    map.home = [f.lo - .5, f.la - .35, f.lo + .5, f.la + .35]; map.fit(map.home);
  }
};

/* ---------------- home front ---------------- */
ROUTES.home = async function (arg) {
  await Promise.all([loadSoc(), loadPeople(), loadUnits(), loadShips()]); indexThings();
  const S = D.soc;
  let tb = arg && TB[arg] ? arg : '';
  MAIN.innerHTML = `<p class="kicker">Home front</p><h1>Beyond the battlefield</h1>
  <p class="lede">${S.length.toLocaleString()} dated records of the Revolution away from the fighting, 1763–1789: acts of Parliament and Congress, state constitutions and mutinies; treaties, loans and embassies; boycotts, riots, prices, epidemics, slavery and emancipation, women and the press; spy rings and betrayals; and the choices of the Native nations.</p>
  <div class="tabs" role="tablist"><button role="tab" data-t="">All</button>${Object.entries(TB).map(([k, v]) => `<button role="tab" data-t="${k}">${v} (${S.filter(x => x.tb === k).length})</button>`).join('')}</div>
  <section><h2 id="hh2">By year</h2><div id="hyr"></div>${keysHtml(Object.entries(TB).map(([k, v]) => [TBC[k], v]))}</section>
  <div class="ctl"><input id="hq" type="search" placeholder="Filter by name, person or place" aria-label="Filter records"><select id="hcat" aria-label="Category"></select><select id="hy" aria-label="Year"><option value="">All years</option>${d3.range(1763, 1790).map(y => `<option>${y}</option>`).join('')}</select></div>
  <div id="hmapw"></div>
  <div id="htab"></div>`;
  $('#htab').innerHTML = `<div class="scroll"><table class="data"><thead><tr></tr></thead><tbody></tbody></table></div>`;
  const tab = sortable($('#htab table'), S, [{h: 'Date', k: 's', v: x => x.s, s: 1}, {h: 'Record', k: 'n', v: x => x.n.toLowerCase(), s: 1}, {h: 'Kind', k: 'tb', v: x => x.tb + (x.cat || ''), s: 1}, {h: 'Where', k: 'pl', v: x => x.pl || 'zz', s: 1}],
    x => `<tr class="click" data-h="rec/${esc(x.id)}"><td style="white-space:nowrap">${esc(x.p === 'y' ? x.d.slice(0, 4) : x.p === 'm' ? fmtDate(x.s, {month: true}) : fmtDate(x.s, {short: true}))}</td><td><a href="#rec/${esc(x.id)}">${esc(x.n)}</a><br><small class="muted">${esc((x.sum || '').slice(0, 140))}${(x.sum || '').length > 140 ? '…' : ''}</small></td><td><span class="dot" style="background:${TBC[x.tb]}"></span>${esc(TB[x.tb])}${x.cat ? `<br><small class="muted">${esc(x.cat)}</small>` : ''}</td><td>${esc(x.pl || '')}</td></tr>`, ['s', 1]);
  let map = null;
  async function apply() {
    $$('.tabs button', MAIN).forEach(b => b.setAttribute('aria-selected', b.dataset.t === tb));
    const cats = [...new Set(S.filter(x => !tb || x.tb === tb).map(x => x.cat).filter(Boolean))].sort();
    const cur = $('#hcat').value;
    $('#hcat').innerHTML = `<option value="">All categories</option>${cats.map(c => `<option${c === cur ? ' selected' : ''}>${esc(c)}</option>`).join('')}`;
    const q = $('#hq').value.toLowerCase(), cat = $('#hcat').value, y = $('#hy').value;
    const r = S.filter(x => (!tb || x.tb === tb) && (!cat || x.cat === cat) && (!y || x.d.slice(0, 4) === y) && (!q || [x.n, x.sum, x.pl, (x.who || []).join(' ')].join(' ').toLowerCase().includes(q)));
    tab.set(r);
    const data = d3.range(1763, 1790).map(yy => { const o = {x: String(yy)}; for (const k of Object.keys(TB)) o[k] = r.filter(x => x.tb === k && +x.d.slice(0, 4) === yy).length; return o; });
    stackChart($('#hyr'), data, Object.keys(TB).map(k => ({k, n: TB[k], c: TBC[k]})), {yfmt: 'd', h: 200, click: d => { $('#hy').value = d.x; apply(); }});
    const placed = tb === 'N' ? r.filter(x => x.la != null) : [];
    if (placed.length) {
      if (!map) { $('#hmapw').innerHTML = '<div class="mapcol" style="max-width:820px"><div id="hmap"></div><p class="note">Councils, treaties, raids and campaigns, placed where the record gives a position. Red: aligned with Britain; blue: with the Americans; grey: neutral, divided or other.</p></div>'; map = await new WarMap($('#hmap')).init(); }
      const pts = placed.map(x => ({f: x.n, sd: /british/i.test(x.sd || '') ? 'B' : /americ|patriot/i.test(x.sd || '') ? 'A' : 'O', at: [x.la, x.lo], txt: (x.d || '') + ' · ' + (x.sd ? 'aligned: ' + x.sd : ''), id: x.id}));
      map.onLayout = () => map.setMoves([], pts, {click: p => go('rec/' + p.id)});
      map.onLayout();
      const b = bboxOf(placed.filter(x => x.lo < -50), .2); map.home = b; map.fit(b, true);
    } else if (map) { $('#hmapw').innerHTML = ''; map = null; }
  }
  $$('.tabs button', MAIN).forEach(b => b.onclick = () => { tb = b.dataset.t; $('#hcat').value = ''; history.replaceState(null, '', '#home' + (tb ? '/' + tb : '')); apply(); });
  $('#hq').oninput = $('#hcat').onchange = $('#hy').onchange = apply;
  apply();
};
ROUTES.rec = async function (id) {
  await Promise.all([loadSoc(), loadPeople(), loadUnits(), loadShips()]); indexThings();
  const x = D.socid[id];
  if (!x) { MAIN.innerHTML = '<h1>Not found</h1><p><a href="#home">Home front</a></p>'; return; }
  const same = D.soc.filter(y => y !== x && y.s != null && Math.abs(y.s - x.s) <= 20).slice(0, 12);
  const fights = x.s != null ? D.ev.filter(e => e.k !== 'Campaign' && Math.abs(e.s - x.s) <= 10).sort((a, b) => totc(b) - totc(a)).slice(0, 8) : [];
  const when = x.p === 'y' ? x.d.slice(0, 4) : x.p === 'm' ? fmtDate(x.s, {month: true}) : fmtDate(x.s) + (x.e ? ' – ' + fmtDate(x.e) : '');
  MAIN.innerHTML = `<div class="hero"><p class="kicker"><a href="#home/${x.tb}">${esc(TB[x.tb])}</a>${x.cat ? ' · ' + esc(x.cat) : ''}${confTag(x.cf)}</p><h1>${esc(x.n)}</h1><p>${esc(when)}${x.pl ? ' · ' + esc(x.pl) : ''}</p></div>
  <div class="stage"><div><div class="lead">${x.sum ? `<p>${esc(x.sum)}</p>` : ''}${x.sig ? `<p><b>Why it mattered.</b> ${esc(x.sig)}</p>` : ''}${x.q ? `<p><b>In numbers.</b> ${esc(x.q)}</p>` : ''}${x.out ? `<p><b>Outcome.</b> ${esc(x.out)}</p>` : ''}</div>
  <div class="box">${x.who && x.who.length ? `<p><b>People.</b> ${x.who.map(n => personLink(n)).join(', ')}</p>` : ''}${x.par ? `<p><b>Parties.</b> ${esc(x.par.join(', '))}</p>` : ''}${x.net ? `<p><b>Network or agent.</b> ${esc(x.net)}</p>` : ''}${x.sd ? `<p><b>Side.</b> ${esc(x.sd)}</p>` : ''}${x.nat ? `<p><b>Nation.</b> ${esc(x.nat)}</p>` : ''}${srcList(x.src)}</div>
  ${x.s != null && x.s > -200 ? `<p><a class="btn" href="#war/${isoDay(Math.max(x.s, dayOf('1775-04-19')))}">See the war map on this date</a></p>` : ''}</div>
  <div>${fights.length ? `<h3>Fighting within ten days</h3><ul class="ticker" id="rfi">${fights.map(e => `<li data-h="battle/${e.id}"><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span><b>${esc(fmtDate(e.s, {short: true, noyear: true}))}</b></li>`).join('')}</ul>` : ''}
  ${same.length ? `<h3>Around the same time</h3><ul class="ticker" id="rsm">${same.map(y => `<li data-h="rec/${esc(y.id)}"><i class="dot" style="background:${TBC[y.tb]}"></i><span>${esc(y.n)}</span><b>${esc(y.d)}</b></li>`).join('')}</ul>` : ''}</div></div>`;
  $$('.ticker', MAIN).forEach(u => u.onclick = ev => { const li = ev.target.closest('li[data-h]'); if (li) go(li.dataset.h); });
};

/* ---------------- patterns ---------------- */
ROUTES.patterns = async function () {
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  const yrs = d3.range(1775, 1784);
  MAIN.innerHTML = `<p class="kicker">Who won, and why</p><h1>Who won, and why</h1>
  <p class="lede">Of the ${EV.filter(e => e.w && e.w !== 'I').length.toLocaleString()} actions in the data with a clear winner, Britain and its allies won ${EV.filter(e => e.w === 'B').length.toLocaleString()} and the Americans and their allies ${EV.filter(e => allied(e.w)).length.toLocaleString()}: an even fight, small action by small action, in a war Britain lost. The charts below show where and when each side won, and whether the bigger army usually came out on top. ${EV.filter(e => !e.w).length.toLocaleString()} actions, mostly small skirmishes from state lists, have no recorded winner.</p>
  <div class="two"><section><h2>Victories by year</h2><div id="py"></div>${keysHtml([['var(--A)', 'American'], ['var(--F)', 'French, Spanish, Dutch, Mysorean'], ['var(--B)', 'British'], ['var(--I)', 'Inconclusive or unclear']])}</section>
  <section><h2>Victories by theater</h2><div class="bars" id="pt"></div></section></div>
  <div class="two"><section><h2>Did the bigger force win?</h2><div id="pbig"></div></section>
  <section><h2>Biggest mismatches won by the smaller side</h2><ul class="ticker" id="pupset"></ul></section></div>
  <section><h2>The turning of the tide</h2><p>Share of decided actions won by the Americans and their allies, by half-year.</p><div id="pshare"></div></section>`;
  const grp = e => e.w === 'A' ? 'A' : 'FSNM'.includes(e.w || 'x') ? 'F' : e.w === 'B' ? 'B' : 'O';
  const data = yrs.map(y => { const r = {x: String(y), A: 0, F: 0, B: 0, O: 0}; for (const e of EV) if (yearOf(e.s) === y) r[grp(e)]++; return r; });
  stackChart($('#py'), data, [{k: 'A', n: 'American', c: 'var(--A)'}, {k: 'F', n: 'French, Spanish, Dutch, Mysorean', c: 'var(--F)'}, {k: 'B', n: 'British', c: 'var(--B)'}, {k: 'O', n: 'Inconclusive or unclear', c: 'var(--I)'}], {label: 'Victories by year', yfmt: 'd'});
  barList($('#pt'), Object.entries(D.th).filter(([k]) => k !== 'X').map(([k, n]) => { const es = EV.filter(e => e.th === k); return {n, h: 'battles', parts: [{v: es.filter(e => e.w === 'A').length, c: 'var(--A)', t: 'American'}, {v: es.filter(e => 'FSNM'.includes(e.w || 'x')).length, c: 'var(--F)', t: 'Allies'}, {v: es.filter(e => e.w === 'B').length, c: 'var(--B)', t: 'British'}, {v: es.filter(e => !e.w || e.w === 'I').length, c: 'var(--I)', t: 'Other'}]}; }));
  const both = EV.filter(e => e.f[0] && e.f[1] && e.w && e.w !== 'I' && e.f[0] !== e.f[1]);
  const bigWon = both.filter(e => (e.f[0] > e.f[1]) === allied(e.w));
  const ratio = e => Math.max(e.f[0], e.f[1]) / Math.min(e.f[0], e.f[1]);
  const bands = [[1, 1.5, 'Under 1.5 to 1'], [1.5, 2, '1.5 to 2 times'], [2, 4, '2 to 4 times'], [4, 1e9, '4 times or more']];
  barList($('#pbig'), bands.map(([a, b, n]) => { const es = both.filter(e => ratio(e) >= a && ratio(e) < b); const bw = es.filter(e => (e.f[0] > e.f[1]) === allied(e.w)).length; return {n: n + ` (${es.length})`, parts: [{v: bw, c: 'var(--neu, var(--sel))', t: 'Bigger side won'}, {v: es.length - bw, c: 'var(--hl)', t: 'Smaller side won'}]}; }),
    {fmtv: d => d3.format('.0%')(d.parts[0].v / Math.max(1, d.parts[0].v + d.parts[1].v)), max: d3.max(bands, ([a, b]) => both.filter(e => ratio(e) >= a && ratio(e) < b).length)});
  $('#pbig').insertAdjacentHTML('beforeend', `<p class="note">${both.length} decided actions give a strength for both sides; the larger force won ${bigWon.length} (${d3.format('.0%')(bigWon.length / both.length)}). Bars: dark, the bigger side won; gold, the smaller side won. The figure is the bigger side's winning rate.</p>`);
  const ups = both.filter(e => (e.f[0] > e.f[1]) !== allied(e.w)).sort((a, b) => ratio(b) - ratio(a)).slice(0, 10);
  $('#pupset').innerHTML = ups.map(e => `<li data-id="${e.id}"><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)} <small>· ${fmt(e.f[0])} v ${fmt(e.f[1])}</small></span><b>${yearOf(e.s)}</b></li>`).join('');
  $('#pupset').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  const halves = []; for (let y = 1775; y <= 1783; y++) for (const h of [0, 1]) halves.push([y, h]);
  const sh = halves.map(([y, h]) => { const es = EV.filter(e => yearOf(e.s) === y && (dayDate(e.s).getUTCMonth() < 6 ? 0 : 1) === h && e.w && e.w !== 'I'); const a = es.filter(e => allied(e.w)).length; return {x: `${h ? 'H2' : 'H1'} ${String(y).slice(2)}`, A: a, B: es.length - a}; });
  stackChart($('#pshare'), sh, [{k: 'A', n: 'Allied wins', c: 'var(--A)'}, {k: 'B', n: 'British wins', c: 'var(--B)'}], {label: 'Wins by half-year', yfmt: 'd', h: 220});
};

/* ---------------- losses ---------------- */
ROUTES.losses = async function () {
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  await loadDetails();
  const parts = (e, i) => (D.det[e.id]?.cas?.[i]) || null;
  const sumk = (i, k) => d3.sum(EV, e => (parts(e, i) || {})[k] || 0);
  MAIN.innerHTML = `<p class="kicker">Losses</p><h1>What the fighting cost</h1>
  <p class="lede">Totals add up what the sources report, so they count only the actions in the data and only where a figure is given. They leave out disease, which killed far more soldiers than combat, and the prison ships, where thousands of American captives died.</p>
  <div class="figs">${[[sumk(0, 'k'), 'allied killed'], [sumk(0, 'w'), 'allied wounded'], [sumk(0, 'c'), 'allied captured'], [sumk(1, 'k'), 'British killed'], [sumk(1, 'w'), 'British wounded'], [sumk(1, 'c'), 'British captured']].map(([v, l]) => `<div class="fig"><b>${fmt(v)}</b><span>${l}</span></div>`).join('')}</div>
  <div class="two"><section><h2>Casualties by year</h2><div id="ly"></div>${keysHtml([['var(--A)', 'Americans and allies'], ['var(--B)', 'British and allies']])}</section>
  <section><h2>Costliest actions</h2><div class="bars" id="lbig"></div>${keysHtml([['var(--A)', 'Americans and allies'], ['var(--B)', 'British and allies']])}</section></div>
  <div class="two"><section><h2>The great surrenders</h2><p class="note">Actions where one side lost more than 1,000 men captured.</p><div class="bars" id="lcap"></div></section>
  <section><h2>Killed, wounded and captured</h2><div id="lk"></div></section></div>`;
  const data = d3.range(1775, 1784).map(y => ({x: String(y), A: d3.sum(EV.filter(e => yearOf(e.s) === y), e => e.c[0] || 0), B: d3.sum(EV.filter(e => yearOf(e.s) === y), e => e.c[1] || 0)}));
  stackChart($('#ly'), data, [{k: 'A', n: 'Americans and allies', c: 'var(--A)'}, {k: 'B', n: 'British and allies', c: 'var(--B)'}], {label: 'Casualties by year'});
  barList($('#lbig'), EV.filter(hasc).sort((a, b) => totc(b) - totc(a)).slice(0, 20).map(e => ({n: e.n, h: 'battle/' + e.id, parts: [{v: e.c[0] || 0, c: 'var(--A)', t: 'Allied'}, {v: e.c[1] || 0, c: 'var(--B)', t: 'British'}]})));
  const caps = EV.map(e => ({e, a: (parts(e, 0) || {}).c || 0, b: (parts(e, 1) || {}).c || 0})).filter(x => x.a > 1000 || x.b > 1000).sort((x, y) => Math.max(y.a, y.b) - Math.max(x.a, x.b));
  barList($('#lcap'), caps.map(x => ({n: x.e.n, h: 'battle/' + x.e.id, parts: [{v: x.a, c: 'var(--A)', t: 'Allied captured'}, {v: x.b, c: 'var(--B)', t: 'British captured'}]})));
  const kk = [{x: 'Allied', k: sumk(0, 'k'), w: sumk(0, 'w'), c: sumk(0, 'c'), m: sumk(0, 'm')}, {x: 'British', k: sumk(1, 'k'), w: sumk(1, 'w'), c: sumk(1, 'c'), m: sumk(1, 'm')}];
  stackChart($('#lk'), kk, [{k: 'k', n: 'Killed', c: 'var(--k)'}, {k: 'w', n: 'Wounded', c: 'var(--w)'}, {k: 'c', n: 'Captured', c: 'var(--c)'}, {k: 'm', n: 'Missing', c: 'var(--I)'}], {h: 240});
  $('#lk').insertAdjacentHTML('beforeend', keysHtml([['var(--k)', 'Killed'], ['var(--w)', 'Wounded'], ['var(--c)', 'Captured'], ['var(--I)', 'Missing']]));
};

/* ---------------- states and places ---------------- */
ROUTES.states = async function (arg) {
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  const by = d3.group(EV.filter(e => e.pl), e => e.pl);
  const rows = [...by].map(([n, es]) => ({n, es, A: es.filter(e => allied(e.w)).length, B: es.filter(e => e.w === 'B').length, c: d3.sum(es, totc), t13: THIRTEEN.includes(n)})).sort((a, b) => b.es.length - a.es.length);
  MAIN.innerHTML = `<p class="kicker">States and places</p><h1>Where the war was fought</h1>
  <p class="lede">Actions counted by where they happened, using the 1783 framing: Maine counts with Massachusetts, Kentucky and West Virginia with Virginia, Tennessee with North Carolina. Places outside the thirteen states keep their own names. Click a state for its battles.</p>
  <div class="split"><div><div class="mapcol"><div id="smap"></div><div id="slegend"></div></div></div><div><div class="bars" id="sbars"></div><p class="note">Bars: blue, allied victories; red, British victories; grey, other.</p></div></div>
  <h2 id="sh2">${arg ? esc(arg) : 'Pick a place'}</h2><div id="stab"></div>`;
  const map = await new WarMap($('#smap')).init();
  const cnt = Object.fromEntries(rows.map(r => [r.n, r.es.length]));
  const sc = d3.scaleSequential(d3.interpolateRgb('#f3e3bd', '#8a3b12')).domain([0, d3.max(rows.filter(r => r.t13), r => r.es.length) || 1]);
  map.gBase.selectAll('path.st13').style('fill', f => sc(cnt[f.properties.name] || 0)).style('cursor', 'pointer').on('click', (ev, f) => go('states/' + f.properties.name));
  $('#slegend').innerHTML = `<p class="note">Shading: number of actions in each state (darker is more). Circles are the actions.</p>`;
  map.setEvents(EV.filter(e => e.th !== 'E' && e.th !== 'I'));
  barList($('#sbars'), rows.slice(0, 30).map(r => ({n: r.n, h: 'states/' + r.n, parts: [{v: r.A, c: 'var(--A)', t: 'Allied wins'}, {v: r.B, c: 'var(--B)', t: 'British wins'}, {v: r.es.length - r.A - r.B, c: 'var(--I)', t: 'Other'}]})));
  if (arg && by.get(arg)) { const es = by.get(arg); evTable($('#stab'), es); map.setEvents(es); map.home = bboxOf(es, .3); if (!needsWorld(map.home)) map.fit(map.home, true); $('#sh2').scrollIntoView({behavior: 'smooth'}); }
};

/* ---------------- world ---------------- */
ROUTES.world = async function () {
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  const far = EV.filter(e => 'CEIG'.includes(e.th));
  MAIN.innerHTML = `<p class="kicker">A world war</p><h1>A colonial rebellion becomes a world war</h1>
  <p class="lede">France joined the war in 1778, Spain in 1779 and the Dutch Republic in 1780. From then on most of the fighting by fleets and garrisons happened far from the thirteen states: in the Caribbean, on the Gulf Coast, off Europe, at Gibraltar and Minorca, and in India, where Britain also fought Mysore. ${far.length} of the actions in the data took place in these theaters.</p>
  <div id="wmap2"></div>${keysHtml(WINKEYS.slice(0, 7))}
  <div class="two"><section><h2>By theater and year</h2><div id="wty"></div>${keysHtml([['var(--A)', 'Thirteen states and frontier'], ['var(--F)', 'Canada and Gulf'], ['var(--S)', 'Caribbean'], ['var(--N)', 'Europe and the Atlantic'], ['var(--M)', 'India']])}</section>
  <section><h2>Far from America</h2><div id="wtab"></div></section></div>`;
  const map = await new WarMap($('#wmap2'), {mode: 'world'}).init();
  map.setEvents(EV); map.home = VIEWS.world; map.fit(VIEWS.world);
  const g = e => 'NSW'.includes(e.th) ? 'a' : 'KG'.includes(e.th) ? 'b' : e.th === 'C' ? 'c' : e.th === 'E' ? 'd' : e.th === 'I' ? 'e' : null;
  const data = d3.range(1775, 1784).map(y => { const r = {x: String(y), a: 0, b: 0, c: 0, d: 0, e: 0}; for (const e of EV) if (yearOf(e.s) === y && g(e)) r[g(e)]++; return r; });
  stackChart($('#wty'), data, [{k: 'a', n: 'Thirteen states and frontier', c: 'var(--A)'}, {k: 'b', n: 'Canada and Gulf', c: 'var(--F)'}, {k: 'c', n: 'Caribbean', c: 'var(--S)'}, {k: 'd', n: 'Europe and Atlantic', c: 'var(--N)'}, {k: 'e', n: 'India', c: 'var(--M)'}], {yfmt: 'd'});
  evTable($('#wtab'), far);
};

/* ---------------- on this day ---------------- */
ROUTES.day = async function (arg) {
  const today = new Date();
  let md = arg && /^\d\d-\d\d$/.test(arg) ? arg : String(today.getMonth() + 1).padStart(2, '0') + '-' + String(today.getDate()).padStart(2, '0');
  const miles = await get('milestones.json').catch(() => []);
  const covers = e => { for (let t = e.s; t <= Math.min(e.e, e.s + 400); t++) if (isoDay(t).slice(5) === md) return true; return false; };
  const evs = D.ev.filter(e => e.p === 'd' && e.k !== 'Campaign' && covers(e)).sort((a, b) => a.s - b.s);
  const ms = miles.filter(m => m.d.slice(5) === md);
  await loadSoc();
  const hs = D.soc.filter(x => x.p === 'd' && x.d.slice(5) === md);
  const [mm, dd] = md.split('-').map(Number);
  MAIN.innerHTML = `<p class="kicker">On this day</p><h1>${MONTHS[mm - 1]} ${dd} in the Revolution</h1>
  <div class="ctl"><label>Pick a day <input type="date" id="dpick" value="1776-${md}" min="1776-01-01" max="1776-12-31"></label><button id="dtoday">Today</button></div>
  <div class="split"><div><h2>Fighting on this date</h2>${evs.length ? `<ul class="svc" id="dl">${evs.map(e => `<li data-id="${e.id}"><b>${yearOf(e.s)}${e.e > e.s ? ' (day ' + (d3.range(e.s, e.e + 1).findIndex(t => isoDay(t).slice(5) === md) + 1) + ')' : ''}</b><i class="dot" style="background:${col(e.w)}"></i><span>${esc(e.n)}</span></li>`).join('')}</ul>` : '<p class="muted">No battle in the data was fought on this date.</p>'}
  <h2>Headlines</h2>${ms.length ? `<ul class="news">${ms.map(m => `<li><b>${m.d.slice(0, 4)}</b><span>${esc(m.t)}</span></li>`).join('')}</ul>` : '<p class="muted">No milestones on this date.</p>'}
  ${hs.length ? `<h2>Home front</h2><ul class="svc" id="dh">${hs.map(x => `<li data-h="rec/${esc(x.id)}"><b>${x.d.slice(0, 4)}</b><i class="dot" style="background:${TBC[x.tb]}"></i><span>${esc(x.n)}</span></li>`).join('')}</ul>` : ''}</div>
  <div class="mapcol"><div id="dmap"></div></div></div>`;
  $('#dpick').onchange = () => go('day/' + $('#dpick').value.slice(5));
  $('#dtoday').onclick = () => go('day');
  if ($('#dl')) $('#dl').onclick = ev => { const li = ev.target.closest('li[data-id]'); if (li) go('battle/' + li.dataset.id); };
  if ($('#dh')) $('#dh').onclick = ev => { const li = ev.target.closest('li[data-h]'); if (li) go(li.dataset.h); };
  const b = bboxOf(evs, .5), world = needsWorld(b);
  const map = await new WarMap($('#dmap'), {mode: world ? 'world' : 'na'}).init();
  map.setEvents(evs, {labels: () => true}); map.home = evs.length ? b : VIEWS.colonies; map.fit(map.home);
};

/* ---------------- stories ---------------- */
ROUTES.stories = async function () {
  const S = await get('stories.json').catch(() => []);
  MAIN.innerHTML = `<p class="kicker">Stories</p><h1>Scroll through the war</h1><p class="lede">Each story moves the map as you read, from the first shots at Lexington to the surrender at Yorktown and the peace.</p>
  <div class="three">${S.map(s => `<a class="card" href="#story/${s.id}"><h3>${esc(s.title)}</h3><p>${esc(s.dek)}</p><p class="note">${s.steps.length} steps · ${esc(s.steps[0].date.slice(0, 4))}${s.steps.at(-1).date.slice(0, 4) !== s.steps[0].date.slice(0, 4) ? '–' + esc(s.steps.at(-1).date.slice(0, 4)) : ''}</p></a>`).join('')}</div>`;
};
ROUTES.story = async function (id) {
  const S = await get('stories.json').catch(() => []);
  const s = S.find(x => x.id === id);
  if (!s) { MAIN.innerHTML = '<h1>Not found</h1>'; return; }
  const i = S.indexOf(s), nxt = S[i + 1];
  MAIN.innerHTML = `<p class="kicker"><a href="#stories">Stories</a></p><h1>${esc(s.title)}</h1><p class="lede">${esc(s.dek)}</p>
  <div class="story"><div class="steps">${s.steps.map((st, k) => `<div class="step" data-k="${k}"><div><p class="when">${esc(fmtDate(dayOf(st.date)))}</p><h3 style="margin-top:2px">${esc(st.h || '')}</h3><p>${st.text}</p>${(st.hl || []).filter(h => D.evid[h]).length ? `<p class="chips">${st.hl.filter(h => D.evid[h]).map(h => `<a class="chip" href="#battle/${h}">${esc(D.evid[h].n)}</a>`).join('')}</p>` : ''}</div></div>`).join('')}
  <div class="step"><div><p>${nxt ? `Next story: <a href="#story/${nxt.id}">${esc(nxt.title)}</a>` : `<a href="#stories">Back to all stories</a>`}</p></div></div></div>
  <div class="stmap"><div id="stmap"></div></div></div>`;
  const map = await new WarMap($('#stmap'), {height: '100%'}).init();
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  let cur = -1;
  function show(k) {
    if (k === cur || k < 0 || k >= s.steps.length) return; cur = k;
    const st = s.steps[k], t = dayOf(st.date), hl = new Set(st.hl || []);
    $$('.step', MAIN).forEach(el => el.classList.toggle('on', +el.dataset.k === k));
    const v = st.view || VIEWS.colonies;
    map.setMode(needsWorld(v) ? 'world' : 'na');
    map.setEvents(EV.filter(e => e.s <= t || hl.has(e.id)), {cls: e => hl.has(e.id) ? 'hl' : (t - e.s < 60 ? 'now' : 'old'), labels: e => hl.has(e.id), big: e => hl.has(e.id)});
    map.home = v; map.fit(v, true);
  }
  const io = new IntersectionObserver(ents => { for (const en of ents) if (en.isIntersecting) show(+en.target.dataset.k); }, {rootMargin: '-45% 0px -45% 0px'});
  $$('.step[data-k]', MAIN).forEach(el => io.observe(el));
  cleanup.push(() => io.disconnect());
  show(0);
};

/* ---------------- sources, library, about ---------------- */
ROUTES.sources = async function () {
  const EV = D.ev.filter(e => e.k !== 'Campaign');
  const n = EV.length, pc = x => d3.format('.0%')(x / n);
  await loadDetails();
  const U = e => (D.det[e.id] || {}).u || {};
  const prec = k => EV.filter(e => precOf(e) === k).length;
  const f2 = EV.filter(e => e.f[0] != null && e.f[1] != null).length, c2 = EV.filter(e => e.c[0] != null && e.c[1] != null).length;
  const cmd = EV.filter(e => (D.det[e.id]?.cmd || []).some(x => x && x.length)).length;
  const vf = d3.rollup(EV.filter(e => U(e).vf), v => v.length, e => U(e).vf);
  MAIN.innerHTML = `<p class="kicker">How sure are we?</p><h1>How sure are we?</h1>
  <p class="lede">The data has two layers. ${EV.filter(e => e.src !== 'u').length} actions have a Wikipedia article whose infobox a script read. A research dataset, compiled from Wikipedia, state lists (carolana.com for the Carolinas, D. C. Munn's survey of New Jersey), regional and naval histories, and checked by fact-checking passes, adds ${EV.filter(e => e.src === 'u').length.toLocaleString()} more and enriches the rest. Big battles have careful, sourced figures; many small skirmishes rest on one list entry.</p>
  <div class="bars" id="qbars"></div>
  <h2>Confidence</h2><div class="bars" id="qconf"></div>
  <p class="note">High: a source the researchers read states the facts. Medium: a single source, or a script filled some fields. Low: only a list entry, or an uncertain identification.</p>
  <h2>Fact-checking</h2><p>Separate fact-checkers took random samples and checked them against sources. Of the ${d3.sum([...vf.values()])} actions checked: ${[...vf].map(([k, v]) => `${v} ${({ok: 'correct', 'minor errors': 'with minor errors', 'major errors': 'with major errors', unverifiable: 'unverifiable'})[k] || k}`).join(', ')}. The patterns behind the major errors (commanders put on the wrong side, coordinates in the wrong state) were then fixed across the whole table by automated audits. Each battle page shows its own verdict, corrections and sources.</p>
  <h2>What can go wrong</h2>
  <ul class="lead"><li><p><b>Coverage is uneven.</b> South Carolina and New Jersey have exhaustive state lists, so they dominate the small-skirmish counts; Virginia, Pennsylvania, New York, New England and the frontier are thinner. Howard Peckham's <i>The Toll of Independence</i> (1974) counted about 1,330 land actions and 220 naval ones.</p></li>
  <li><p><b>Who won.</b> The victor is read from the result line. Where the source gives no result, it was inferred from the action's description when that makes it plain (a raid that burned what it came for, militia routed, an attack driven off): ${EV.filter(e => e.wi).length.toLocaleString()} actions, each labelled on its page. ${EV.filter(e => !e.w).length.toLocaleString()} actions (${pc(EV.filter(e => !e.w).length)}) still have no clear result, mostly list entries with no description.</p></li>
  <li><p><b>Sides.</b> Each action has an allied column (Americans, French, Spanish, Dutch, Mysore) and a British column (British, Loyalists, German auxiliaries and allied Native nations). Native nations fought on both sides.</p></li>
  <li><p><b>Numbers.</b> Strengths and casualties are taken from the sources; where historians disagree the alternatives are in the notes on each battle page. Totals are a floor, not an estimate of the war's real cost.</p></li>
  <li><p><b>Places.</b> ${prec('site')} actions are placed at the site (${pc(prec('site'))}); ${prec('county/region')} at a town, county or region centre; ${prec('state')} only at a state centre; ${EV.filter(e => e.la == null).length} have no position.</p></li>
  <li><p><b>Duplicates.</b> Records from different lists were matched by name and date and merged; ${EV.filter(e => U(e).also).length} actions carry a note that they were also recorded under another name. Some near-duplicates under quite different names may remain.</p></li></ul>
  <h2>Check the weakest records</h2><div class="ctl"><select id="qsel" aria-label="Records"><option value="l">Low confidence</option><option value="major">Fact-check found major errors</option><option value="state">Placed only at a state centre</option><option value="none">No position</option><option value="wi">Winner inferred from the description</option></select></div><div id="qtab"></div>${undatedHtml()}`;
  barList($('#qbars'), [['Placed at the site', prec('site')], ['Exact day known', EV.filter(e => e.p === 'd').length], ['A victor', EV.filter(e => e.w).length], ['Commander named', cmd], ['Strength for both sides', f2], ['Casualties for both sides', c2], ['Founders Online letters linked', EV.filter(e => e.fl).length]].map(([nm, v]) => ({n: nm, parts: [{v, c: 'var(--sel)', t: nm}, {v: n - v, c: 'transparent'}]})), {fmtv: d => pc(d.parts[0].v), max: n});
  barList($('#qconf'), [['High', 'h', '#2f7d4f'], ['Medium', 'm', '#c9952e'], ['Low', 'l', '#b23b2e']].map(([nm, k, c]) => ({n: nm, parts: [{v: EV.filter(e => e.cf === k).length, c, t: nm}]})), {max: n, fmtv: d => fmt(d.parts[0].v)});
  const tab = evTable($('#qtab'), []);
  const pick = () => { const v = $('#qsel').value; tab.set(EV.filter(e => v === 'l' ? e.cf === 'l' : v === 'major' ? U(e).vf === 'major errors' : v === 'wi' ? e.wi : v === 'state' ? precOf(e) === 'state' : e.la == null)); };
  $('#qsel').onchange = pick; pick();
};
ROUTES.library = async function () {
  MAIN.innerHTML = `<p class="kicker">Data library</p><h1>Download the data</h1>
  <p class="lede">Everything on this site is in a handful of JSON files. Text taken from Wikipedia stays under CC BY-SA 4.0; the Founders Online metadata is published by the National Archives under CC BY-NC 4.0; other sources are cited record by record.</p>
  <table class="data"><thead><tr><th>File</th><th>What it holds</th></tr></thead><tbody>
  <tr><td><a href="events.json" download>events.json</a></td><td>One row per action: id, name, kind, start and end (days since April 19, 1775, and ISO dates), position, victor, sides, strengths, casualty totals, theater, place, campaigns, confidence and source layer. Also the campaigns.</td></tr>
  <tr><td><a href="battles.json" download>battles.json</a></td><td>Per action: combatants, commanders, units, strength and losses as text, the result line, the Wikipedia article's opening and image, and the research dataset's summary, significance, notes, verification, corrections and sources.</td></tr>
  <tr><td><a href="people.json" download>people.json</a></td><td>Commanders, politicians, diplomats and others: life dates, side, rank, roles, positions, summary and the actions each commanded.</td></tr>
  <tr><td><a href="units.json" download>units.json</a></td><td>Regiments, corps and militia with army, origin, active years, commanders and battles.</td></tr>
  <tr><td><a href="ships.json" download>ships.json</a></td><td>Ships with navy, type, guns, commanders, fate and actions.</td></tr>
  <tr><td><a href="moves.json" download>moves.json</a></td><td>Troop movements leg by leg: force, commander, side, dates, from and to with coordinates, kind of move, strength and campaign.</td></tr>
  <tr><td><a href="forts.json" download>forts.json</a></td><td>Fortifications with type, position, who held them when, and related actions.</td></tr>
  <tr><td><a href="society.json" download>society.json</a></td><td>Politics, diplomacy, society and economy, espionage and Native nations, 1763–1789. Field <code>tb</code> gives the table: P, D, S, X or N.</td></tr>
  <tr><td><a href="letters.json" download>letters.json</a></td><td>Founders Online letters matched to actions: title, date, document path (after https://founders.archives.gov/documents/) and how matched (c, commander correspondence; p, place in title).</td></tr>
  <tr><td><a href="stories.json" download>stories.json</a>, <a href="milestones.json" download>milestones.json</a></td><td>The scroll stories and the timeline of political and diplomatic milestones.</td></tr>
  </tbody></table>
  <h2>As spreadsheets</h2><p><button id="csv">Download events.csv</button> <button id="csv2">Download marches.csv</button> <button id="csv3">Download home-front.csv</button></p>`;
  const q = v => v == null ? '' : /[",\n]/.test(String(v)) ? '"' + String(v).replace(/"/g, '""') + '"' : v;
  const save = (name, h, rows) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([h.join(',') + '\n' + rows.map(r => r.map(q).join(',')).join('\n')], {type: 'text/csv'})); a.download = name; a.click(); };
  $('#csv').onclick = () => save('revolutionary-war-events.csv', ['id', 'name', 'kind', 'start', 'end', 'lat', 'lon', 'place', 'theater', 'victor', 'allied_strength', 'british_strength', 'allied_casualties', 'british_casualties', 'naval', 'confidence', 'wikipedia_article', 'founders_letters'],
    D.ev.map(e => [e.id, e.n, e.k, e.d, e.de, e.la, e.lo, e.pl, D.th[e.th], SIDE[e.w] || '', e.f[0], e.f[1], e.c[0], e.c[1], e.nv, CONF[e.cf] || '', e.src !== 'u' ? 1 : 0, e.fl || 0]));
  $('#csv2').onclick = async () => { await loadMoves(); save('revolutionary-war-marches.csv', ['force', 'commander', 'side', 'start', 'end', 'type', 'from', 'from_lat', 'from_lon', 'to', 'to_lat', 'to_lon', 'strength', 'campaign', 'notes'],
    D.moves.map(m => [m.f, m.cmd, SIDEF[m.sd], m.d, isoDay(m.e), m.ty, m.fp, m.a?.[0], m.a?.[1], m.tp, m.b?.[0], m.b?.[1], m.n, m.cpn, m.note])); };
  $('#csv3').onclick = async () => { await loadSoc(); save('revolutionary-war-home-front.csv', ['id', 'table', 'date', 'name', 'category', 'place', 'people', 'summary', 'significance'],
    D.soc.map(x => [x.id, TB[x.tb], x.d, x.n, x.cat, x.pl, (x.who || []).join('; '), x.sum, x.sig])); };
};
ROUTES.about = async function () {
  MAIN.innerHTML = `<p class="kicker">About the data</p><h1>About the data</h1><div class="lead">
  <p>This explorer is built the same way as its sibling, the <a href="../civilwar/">Civil War battle data explorer</a>, but the Revolutionary War has no single official list of battles like the Civil War Sites Advisory Commission's. So the data is assembled in two layers.</p>
  <p><b>Wikipedia's battle articles.</b> The list of American Revolutionary War battles, its campaign boxes, the battle categories (including the French, Spanish, Dutch and Mysore wars that grew out of the Revolution) and the naval battle articles. A script reads each infobox (dates, place and coordinates, result, combatants, commanders, units, strength and casualties), turns the free text into numbers where it can, and keeps the original wording. People, regiments and ships with their own articles come from Wikipedia's categories.</p>
  <p><b>A research dataset of the Revolution, 1763–1789.</b> Compiled in eight rounds of research by theater, state and topic, with scripted harvests of Wikipedia's category tree, carolana.com's tables of every known action in the Carolinas, D. C. Munn's <i>Battles and Skirmishes of the American Revolution in New Jersey</i> (New Jersey Geological Survey, 1976), the list of Washington's headquarters, and the Washington–Rochambeau route surveys. It adds well over a thousand smaller actions, troop movements leg by leg, forts, campaigns, people, units and ships, and the politics, diplomacy, society, espionage and Native nations of the period. Every record cites the pages it was compiled from and carries a confidence rating; samples were fact-checked and the corrections applied. Places named without coordinates were geocoded with OpenStreetMap Nominatim.</p>
  <p><b>Merging the two.</b> Records were matched by the Wikipedia article they cite, by name and by date. Where both have a figure, the infobox figure is kept and the dataset fills the gaps; the dataset's summary, significance, sources and verification appear on each battle page. Records listed twice under different names were folded together.</p>
  <p><b>Founders Online.</b> Letters from the papers of the founders (National Archives, Founders Online metadata) are linked to actions by script: correspondence by or to an action's commanders written during it or within a week, and letters whose title names the place. Some links will be coincidences of date and correspondent.</p>
  <p>The base map uses Natural Earth coastlines, rivers and lakes and modern US state lines merged to approximate the states of 1783. Boundaries in the west and north were disputed throughout the war; treat them as a guide.</p>
  <p>The stories and the timeline of milestones were written for this site from the standard accounts; dates were checked against Wikipedia's timeline of the American Revolution.</p>
  <p>Built ${esc(D.built || '')}. Text from Wikipedia is available under the <a href="https://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0</a> licence; images are thumbnails hotlinked from Wikimedia Commons, each under its own licence. Founders Online metadata is published by the National Archives under <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>. Other sources are cited on each record; summaries are short paraphrases.</p></div>`;
};

/* ---------------- search ---------------- */
async function setupSearch() {
  const q = $('#gq'), out = $('#gres');
  const show = v => { out.hidden = !v; q.setAttribute('aria-expanded', String(v)); };
  let idx = null;
  async function build() {
    if (idx) return idx;
    await Promise.all([loadPeople(), loadUnits(), loadShips(), loadMoves(), loadForts(), loadSoc()]); indexThings();
    const st = await get('stories.json').catch(() => []);
    idx = [
      ...D.ev.map(e => ({n: e.n, s: `${e.k} · ${fmtRange(e)}`, h: 'battle/' + e.id})),
      ...D.camps.map(c => ({n: c.n, s: 'Campaign', h: 'campaign/' + c.id})),
      ...(D.people || []).map(p => ({n: p.n, s: 'Person' + (p.desc ? ' · ' + p.desc : ''), h: 'person/' + p.id})),
      ...(D.units || []).map(u => ({n: u.n, s: ARMY[u.a] || 'Unit', h: 'unit/' + u.id})),
      ...(D.ships || []).map(s => ({n: s.n, s: 'Ship · ' + (SIDE[s.sd] || ''), h: 'ship/' + s.id})),
      ...st.map(s => ({n: s.title, s: 'Story', h: 'story/' + s.id})),
      ...D.forces.map(f => ({n: f.f, s: 'March · ' + f.legs.length + ' legs', h: 'march/' + f.id})),
      ...D.forts.map(f => ({n: f.n, s: 'Fort' + (f.st ? ' · ' + f.st : ''), h: 'fort/' + f.id})),
      ...D.soc.map(x => ({n: x.n, s: TB[x.tb] + ' · ' + x.d, h: 'rec/' + x.id}))];
    idx.forEach(x => x.l = x.n.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''));
    return idx;
  }
  q.addEventListener('focus', build);
  q.addEventListener('input', async () => {
    const v = q.value.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    if (v.length < 2) { show(false); return; }
    const I = await build();
    const words = v.split(/\s+/);
    const r = I.filter(x => words.every(w => x.l.includes(w))).sort((a, b) => (b.l.startsWith(v) - a.l.startsWith(v)) || a.n.length - b.n.length).slice(0, 12);
    out.innerHTML = r.map(x => `<li><a href="#${esc(x.h)}">${esc(x.n)}<small>${esc(x.s)}</small></a></li>`).join('') || '<li><a>No matches</a></li>';
    show(true);
  });
  out.addEventListener('click', () => { show(false); q.value = ''; });
  q.addEventListener('keydown', ev => { if (ev.key === 'Enter') { const a = $('a[href]', out); if (a) { location.hash = a.getAttribute('href'); show(false); q.value = ''; } } if (ev.key === 'Escape') show(false); });
}


/* ---------------- shell: menu, theme, link ---------------- */
(function shell() {
  const side = $('#side'), mb = $('#menub'), scrim = $('#scrim');
  const menu = open => { document.body.classList.toggle('menu', open); mb.setAttribute('aria-expanded', String(open)); scrim.hidden = !open; if (open) $('#side nav a')?.focus({preventScroll: true}); };
  mb.onclick = () => menu(!document.body.classList.contains('menu'));
  scrim.onclick = () => menu(false);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('menu')) { menu(false); mb.focus(); } });
  side.addEventListener('click', e => { if (e.target.closest('nav a, #gres a')) menu(false); });
  $('#skip').onclick = () => $('#main').focus();
  const th = $('#gtheme'), root = document.documentElement;
  try { th.value = localStorage.getItem('site-theme') || ''; } catch (e) {}
  th.onchange = () => { const v = th.value; if (v) root.dataset.theme = v; else root.removeAttribute('data-theme'); try { localStorage.setItem('site-theme', v); } catch (e) {} };
  const lk = $('#glink');
  lk.onclick = async () => { try { await navigator.clipboard.writeText(location.href); lk.textContent = 'Link copied'; } catch (e) { prompt('Copy this link', location.href); } setTimeout(() => lk.textContent = 'Copy a link to this view', 1800); };
})();

/* ---------------- boot ---------------- */
(async function boot() {
  const ev = await get('events.json');
  EPOCH = new Date(ev.epoch + 'T00:00:00Z');
  D.ev = ev.ev; D.camps = ev.camps; D.th = ev.th; D.built = ev.built; D.undated = ev.undated || [];
  D.evid = Object.fromEntries(D.ev.map(e => [e.id, e]));
  D.campid = Object.fromEntries(D.camps.map(c => [c.id, c]));
  $('#bn').textContent = D.ev.filter(e => e.k !== 'Campaign').length.toLocaleString();
  setupSearch();
  route();
})();
