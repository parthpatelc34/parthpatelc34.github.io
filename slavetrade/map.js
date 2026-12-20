/* "Watch the voyages": every documented voyage as a ship crossing the Atlantic, on a playable timeline.
   Depends on globals from app.js (V, L, F, FV, helpers). */
'use strict';

const ERAS = [
  [1514, 'The first recorded voyages carry captives from Africa straight to Spanish America.'],
  [1560, 'Portuguese traders begin shipping captives to the sugar plantations of Brazil.'],
  [1640, 'Sugar spreads from Brazil to Barbados and the Caribbean. Dutch, English and French traders join the trade.'],
  [1672, 'England charters the Royal African Company, which ships tens of thousands of captives.', 'q=Royal African Company'],
  [1700, 'The eighteenth century is the busiest in the trade’s history. Jamaica, Saint-Domingue and Brazil absorb hundreds of thousands.'],
  [1781, 'Aboard the Zong, the crew throw more than 130 captives overboard to claim insurance. The case fuels the British abolition movement.', '#voyage/84106'],
  [1791, 'Enslaved people in Saint-Domingue rise up. The revolution creates Haiti, the first nation founded by formerly enslaved people, in 1804.'],
  [1807, 'Britain bans the trade, and the United States follows in 1808. British warships begin seizing slave ships off West Africa.', '#abolition'],
  [1820, 'Now illegal for most flags, the trade carries on to Brazil and Cuba, at its largest ever.'],
  [1850, 'Brazil finally enforces its ban. The trade shrinks to Cuba.'],
  [1860, 'The Clotilda lands 110 captives in Alabama, the last known slave ship to reach the United States.', '#voyage/36990'],
  [1866, 'The last recorded voyage lands captives in Cuba.'],
];
const TOUR = [
  {y: 1518, to: 1600, spd: 3, col: 'flag', t: 'The trade begins. The first ships, mostly Portuguese and Spanish, carry captives to Spanish America. Each dot is one voyage; bigger dots carried more people.'},
  {y: 1600, to: 1650, spd: 3, col: 'afr', focus: ['a', 60700], t: 'For most of the trade, West Central Africa, around the Congo River and Angola, was the largest source of captives. Its ships sail mainly to Brazil.'},
  {y: 1660, to: 1720, spd: 3, col: 'flag', t: 'Sugar spreads to the Caribbean. English, French and Dutch ships join, buying captives along the Gold Coast and the Bights of Benin and Biafra.'},
  {ship: 84106, t: 'In 1781 the crew of the British ship Zong, short of water and off course, threw more than 130 captives overboard so the owners could claim insurance. The highlighted ship is the Zong. Its record is pinned below the map.'},
  {y: 1783, to: 1800, spd: 1, col: 'flag', t: 'The 1780s and 1790s are the peak. Count the ships at sea in the corner: dozens at any moment, each carrying hundreds of people. About one in ten died before landing.'},
  {y: 1808, to: 1840, spd: 3, col: 'fate', t: 'Britain and the United States ban the trade in 1807–08. Now colour shows the outcome for the captives: green ships were seized by anti-slavery patrols, and their captives landed in Africa, mostly at Freetown in Sierra Leone.'},
  {y: 1835, to: 1850, spd: 1.5, col: 'flag', focus: ['m', 50400], t: 'The illegal trade to Brazil goes on into the 1840s on a huge scale. Here we follow only the ships bound for Rio de Janeiro and southeast Brazil.'},
  {ship: 36990, t: 'In 1860, more than fifty years after the U.S. ban, the Clotilda smuggled 110 people from the Bight of Benin to Mobile, Alabama. Their descendants still live in Africatown, near Mobile.'},
  {y: 1866, t: 'In 1866 the last recorded voyage lands captives in Cuba. Over three and a half centuries, the ships in this database carried about 10.7 million people. Now explore on your own: drag the timeline, click a region’s ring, or hover any ship.', end: true},
];
const SPEEDS = [[1 / 12, 'One month a second'], [0.25, 'A season a second'], [0.5, 'Half a year a second'], [1, 'A year a second'], [3, 'Three years a second'], [8, 'Eight years a second']];
// vertical nudges (px) so crowded region labels do not overlap
const LAB_LEFT = new Set([60400]);
const LAB_DY = {60400: 16, 60500: -8, 60600: 8, 35100: 9, 36400: -5, 31300: -6};
const COLOR_BY = {flag: 'Flag of the ship', afr: 'Where captives were taken', fate: 'Outcome for the captives'};

matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', () => location.reload());

function hash01(n) { let x = Math.imul(n ^ 0x9e3779b9, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16; return (x >>> 0) / 4294967296; }

async function watchView(el, arg) {
  const list = FV(); filterNote(list);
  el.insertAdjacentHTML('beforeend', `<p class="kicker">Watch the voyages</p><h1>Every ship, as it crossed</h1>
    <p class="lede">Each dot is one documented slave voyage, sailing from Africa to where it landed its captives; bigger dots carried more people. Press play, drag the timeline, or hover a ship.</p>
    <div class="watch">
      <div class="ctl wctl"><button type="button" id="wplay" class="primary" aria-pressed="false">▶ Play</button><button type="button" id="wtourb">Guided tour</button>
        <select id="wspd" aria-label="Speed">${SPEEDS.map(([v, l]) => `<option value="${v}"${v === 0.5 ? ' selected' : ''}>${l}</option>`).join('')}</select>
        <select id="wcol" aria-label="Colour ships by">${Object.entries(COLOR_BY).map(([k, l]) => `<option value="${k}">Colour: ${l.toLowerCase()}</option>`).join('')}</select>
        <label class="chk"><input type="checkbox" id="wtrail" checked> Trails</label></div>
      <div class="mapbox big" id="mbox"><div class="hud" aria-live="off"><b id="hyr"></b><span id="hcnt"></span></div>
        <div class="era" id="hera" aria-live="polite"></div>
        <div class="tour" id="wtour" hidden role="region" aria-label="Guided tour" aria-live="polite"><p id="wtt"></p><div class="tbtns"><button type="button" id="wtback">Back</button><span id="wtn" class="note"></span><button type="button" id="wtnext" class="primary">Next</button><button type="button" id="wtend" class="lnkb">End tour</button></div></div></div>
      <div class="tlbox"><svg id="tl" role="slider" tabindex="0" aria-label="Year" aria-valuemin="${F.y0}" aria-valuemax="${F.y1}"></svg></div>
      <div class="wfoot"><span class="jumps" role="group" aria-label="Jump to"><span class="note">Jump to</span>${[[1600, '1600'], [1700, '1700'], [1760, '1760s'], [1790, 'Peak, 1790s'], [1808, 'After abolition'], [1830, 'Illegal trade, 1830s']].filter(j => j[0] >= F.y0 && j[0] <= F.y1).map(([y, l]) => `<button type="button" class="chip" data-y="${y}">${l}</button>`).join('')}</span>
        <div id="wleg"></div></div>
      <div class="grid2 wbelow"><div><h3 id="wseah">At sea now</h3><div id="wsea"></div></div><div id="wcard"><h3>A voyage</h3><p class="note">Click any ship on the map to pin its details here.</p></div></div>
      <p class="note" id="wnote"></p>
      <p class="sr">The map animates ships crossing the Atlantic year by year. Use the Play button, or focus the year slider and use the arrow keys (Shift for ten years, Home and End for the first and last year). The figures in the corner give the year, ships at sea, and running totals. The other pages give the same data as tables.</p>
    </div>
    <p class="note">Keyboard: space plays or pauses; arrow keys move a year (with Shift, ten). Positions are the approximate centre of each region, spread slightly so ships do not overlap. Each ship sails on its recorded or estimated length of crossing. Times within a year are spread evenly, since most records give only the year.</p>`);
  if (empty(el, list)) return;
  if (!LAND) LAND = await fetch('geo/land50.json').then(r => r.json());
  if (!document.body.contains(el.querySelector('#mbox'))) return;

  /* ---------- geometry ---------- */
  const box = $('#mbox'), dpr = Math.min(2, devicePixelRatio || 1);
  const w = box.clientWidth || 900, h = Math.round(w < 640 ? w * 1.05 : Math.max(360, Math.min(w * 0.62, innerHeight - 365)));
  box.style.height = h + 'px';
  if (w < 640) box.after($('#hera'), $('#wtour'));
  const proj = d3.geoNaturalEarth1().fitExtent([[6, 6], [w - 6, h - 6]], {type: 'MultiPoint', coordinates: w < 640 ? [[-82, 30], [30, 30], [-82, -32], [30, -32]] : [[-96, 44], [44, 44], [-96, -38], [44, -38]]});
  const svg = d3.select(box).insert('svg', ':first-child').attr('viewBox', `0 0 ${w} ${h}`).attr('aria-hidden', 'true');
  const gLand = svg.append('g');
  gLand.append('path').datum(topojson.feature(LAND, LAND.objects.land)).attr('class', 'land').attr('d', d3.geoPath(proj));
  const trail = Object.assign(document.createElement('canvas'), {className: 'layer trail'}), cv = Object.assign(document.createElement('canvas'), {className: 'layer'});
  for (const c of [trail, cv]) { c.width = w * dpr; c.height = h * dpr; c.style.width = w + 'px'; c.style.height = h + 'px'; box.insertBefore(c, box.querySelector('.hud')); }
  const over = d3.select(box).insert('svg', '.hud').attr('class', 'over').attr('viewBox', `0 0 ${w} ${h}`);
  const gOver = over.append('g');
  const tx = trail.getContext('2d'), cx = cv.getContext('2d');
  let T = d3.zoomIdentity;

  const regAt = r => L.regions[r]?.[2] || null;
  const MEDDAYS = d3.median(list, v => v.days) || 60;
  const DEF_DEST = {10000: 10100, 20000: 21300, 30000: 35100, 40000: 41200, 50000: 50200};
  const ships = [];
  let undrawn = 0;
  for (const v of list) {
    const a = v.br && v.br !== 60900 ? regAt(v.br) : null;
    let dest = v.lr && regAt(v.lr) ? v.lr : null, lostAt = null;
    if (!dest && a && [4, 5, 7].includes(v.f2)) { dest = 35100; lostAt = 0.35 + hash01(v.id + 7) * 0.4; }
    if (!a || !dest) { undrawn += v.emb || 0; continue; }
    const b = regAt(dest);
    const j = (s, r) => { const t = hash01(v.id + s) * Math.PI * 2, d = Math.sqrt(hash01(v.id + s + 1)) * r; return [Math.cos(t) * d, Math.sin(t) * d]; };
    const ja = j(1, 1.3), jb = j(3, 0.9);
    const p0 = proj([a[1] + ja[0], a[0] + ja[1]]), p1 = proj([b[1] + jb[0], b[0] + jb[1]]);
    const dx = p1[0] - p0[0], dy = p1[1] - p0[1];
    const bend = (0.1 + hash01(v.id + 5) * 0.12) * (dx < 0 ? 1 : -1);
    const c = [(p0[0] + p1[0]) / 2 - dy * bend, (p0[1] + p1[1]) / 2 + dx * bend];
    const days = v.days || MEDDAYS;
    const ta = v.yr + hash01(v.id), td = ta - days / 365.25;
    ships.push({v, p0, c, p1, td, ta: lostAt ? td + (ta - td) * lostAt : ta, lostAt, r: Math.max(2.2, Math.sqrt(v.emb || 50) / 2.6)});
  }
  ships.sort((a, b) => a.td - b.td);
  const quad = (s, p) => { const q = 1 - p; return [q * q * s.p0[0] + 2 * q * p * s.c[0] + p * p * s.p1[0], q * q * s.p0[1] + 2 * q * p * s.c[1] + p * p * s.p1[1]]; };

  // cumulative counters, over every filtered voyage (drawn or not)
  const byDep = list.map(v => [v.yr + hash01(v.id) - (v.days || MEDDAYS) / 365.25, v.emb || 0]).sort((a, b) => a[0] - b[0]);
  const byArr = list.map(v => [v.yr + hash01(v.id), v.lost || 0]).sort((a, b) => a[0] - b[0]);
  const cum = arr => { let s = 0; return arr.map(d => (s += d[1])); };
  const cDep = cum(byDep), cArr = cum(byArr), bis = d3.bisector(d => d[0]).right;
  const upto = (arr, c, t) => { const i = bis(arr, t); return i ? c[i - 1] : 0; };

  /* ---------- colours ---------- */
  const topFlags = d3.rollups(list, vs => vs.length, v => v.flag).sort((a, b) => b[1] - a[1]).map(d => d[0]).filter(f => FLAG_COL[f]);
  const GREY = rc('--c8'), BG = rc('--bg');
  const FATE_COL = {1: rc('--c1'), 3: rc('--c3'), 4: rc('--c2'), 5: rc('--c4'), 7: rc('--c2'), 2: rc('--c8'), 6: rc('--c8')};
  const afrCols = Object.fromEntries(AFR.map((r, i) => [r, d3.schemeTableau10[i]]));
  let colorBy = 'flag';
  const colOf = s => colorBy === 'flag' ? flagCol(s.v.flag)
    : colorBy === 'afr' ? (afrCols[s.v.br] || GREY) : (FATE_COL[s.v.f2] || GREY);
  const colCache = new Map();
  const shipCol = s => { let c = colCache.get(s); if (!c) colCache.set(s, c = colOf(s)); return c; };
  function legendHTML() {
    const items = colorBy === 'flag' ? [...topFlags.map(f => [flagName(f), flagCol(f)]), ['Other flags', GREY]]
      : colorBy === 'afr' ? AFR.map(r => [afrName(r), afrCols[r]])
      : [['Captives landed in the Americas', FATE_COL[1]], ['Landed in Africa (freed by patrols) or Europe', FATE_COL[3]], ['Lost at sea or captives not landed', FATE_COL[4]], ['Fate unknown', FATE_COL[5]]];
    $('#wleg').innerHTML = legend(items).replace(/<\/div>$/, `<span><i class="ring"></i>Region: click to follow</span><span><i class="x">✕</i>Lost before landing</span></div>`);
  }

  /* ---------- regions you can click ---------- */
  let focus = null; // {kind:'a'|'m', code}
  const regTot = new Map();
  for (const s of ships) for (const [code, k] of [[s.v.br, 'a'], [s.lostAt ? null : s.v.lr, 'm']]) {
    if (!code) continue;
    const o = regTot.get(code) || {code, k, n: 0}; o.n += s.v.emb || 0; regTot.set(code, o);
  }
  const nodes = [...regTot.values()].filter(n => regAt(n.code));
  const nr = d3.scaleSqrt().domain([0, d3.max(nodes, n => n.n) || 1]).range([5, 18]);
  const at = n => proj([regAt(n.code)[1], regAt(n.code)[0]]);
  const ring = gOver.selectAll('g.rn').data(nodes).join('g').attr('class', n => 'rn ' + n.k)
    .attr('transform', n => `translate(${at(n)})`).attr('tabindex', 0).attr('role', 'button')
    .attr('aria-label', n => `${n.k === 'a' ? afrName(n.code) : regionName(n.code)}: follow only these voyages`);
  ring.append('circle').attr('r', n => nr(n.n));
  ring.filter(n => n.n > d3.max(nodes, x => x.n) * 0.08).append('text').attr('class', 'mlab').attr('x', n => n.k === 'a' && !LAB_LEFT.has(n.code) ? nr(n.n) + 4 : -nr(n.n) - 4)
    .attr('dy', n => 4 + (LAB_DY[n.code] || 0)).attr('text-anchor', n => n.k === 'a' && !LAB_LEFT.has(n.code) ? 'start' : 'end').text(n => n.k === 'a' ? afrName(n.code) : regionName(n.code));
  // keep labels inside the map: flip any that would run off the left or right edge
  ring.select('text').each(function (n) { const b = this.getBBox(), x0 = at(n)[0];
    if (x0 + b.x < 2) d3.select(this).attr('x', nr(n.n) + 4).attr('text-anchor', 'start');
    else if (x0 + b.x + b.width > w - 2) d3.select(this).attr('x', -nr(n.n) - 4).attr('text-anchor', 'end'); });
  ring.on('click', (ev, n) => setFocus(focus && focus.code === n.code ? null : {kind: n.k, code: n.code}))
    .on('keydown', (ev, n) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); setFocus(focus && focus.code === n.code ? null : {kind: n.k, code: n.code}); } })
    .on('mousemove', (ev, n) => showTip(ev, `<b>${esc(n.k === 'a' ? afrName(n.code) : regionName(n.code))}</b><br>${fmt(n.n)} people ${n.k === 'a' ? 'embarked here' : 'carried here'} in ${F.y0}–${F.y1}<br><i>Click to follow only these voyages</i>`))
    .on('mouseleave', hideTip);
  const inFocus = s => !focus || (focus.kind === 'a' ? s.v.br === focus.code : s.v.lr === focus.code);
  function setFocus(f) {
    focus = f;
    ring.classed('on', n => focus && n.code === focus.code).classed('dim', n => focus && n.code !== focus.code);
    $('#wseah').innerHTML = focus ? `At sea now, ${focus.kind === 'a' ? 'from ' + esc(afrName(focus.code)) : 'bound for ' + esc(regionName(focus.code))} <button type="button" class="lnkb" id="wunf">Show all</button>` : 'At sea now';
    $('#wunf')?.addEventListener('click', () => setFocus(null));
    rebuildTrail(); frame(true);
  }


  /* ---------- trails: every voyage that has already arrived ---------- */
  let trailUpTo = -Infinity, trailIdx = 0, trailTimer = 0;
  const arrived = ships.slice().sort((a, b) => a.ta - b.ta);
  function setT(ctx) { ctx.setTransform(dpr * T.k, 0, 0, dpr * T.k, dpr * T.x, dpr * T.y); }
  function drawTrail(s) {
    tx.strokeStyle = shipCol(s); tx.globalAlpha = 0.012 + Math.min(0.03, (s.v.emb || 100) / 16000);
    tx.lineWidth = Math.max(0.5, s.r * 0.35) / T.k;
    tx.beginPath(); tx.moveTo(...s.p0);
    if (s.lostAt) { const steps = 12; for (let i = 1; i <= steps; i++) tx.lineTo(...quad(s, s.lostAt * i / steps)); } else tx.quadraticCurveTo(...s.c, ...s.p1);
    tx.stroke();
  }
  function rebuildTrail() {
    tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, trail.width, trail.height); setT(tx);
    trailIdx = 0; trailUpTo = -Infinity; extendTrail();
  }
  function extendTrail() {
    if (!$('#wtrail').checked) return;
    setT(tx);
    while (trailIdx < arrived.length && arrived[trailIdx].ta <= t) { const s = arrived[trailIdx++]; if (inFocus(s)) drawTrail(s); }
    tx.globalAlpha = 1; trailUpTo = t;
  }
  function rebuildTrailSoon() { clearTimeout(trailTimer); trailTimer = setTimeout(rebuildTrail, 120); }

  /* ---------- timeline ---------- */
  const tl_w = () => document.getElementById('tl').getBoundingClientRect().width;
  const tl = d3.select('#tl'), TW = Math.round(tl_w()) || 1000, TH = 70, tm = {l: 8, r: 8, t: 16, b: 16};
  tl.attr('viewBox', `0 0 ${TW} ${TH}`).attr('preserveAspectRatio', 'none');
  const yrs = d3.range(F.y0, F.y1 + 1), perYr = d3.rollup(list, vs => sum(vs, v => v.emb), v => v.yr);
  const xs = d3.scaleLinear().domain([F.y0, F.y1 + 1]).range([tm.l, TW - tm.r]);
  const ys = d3.scaleSqrt().domain([0, d3.max(yrs, y => perYr.get(y) || 0) || 1]).range([TH - tm.b, tm.t]);
  const bw = Math.max(0.6, xs(F.y0 + 1) - xs(F.y0) - 0.4);
  const tlBars = tl.append('g').selectAll('rect').data(yrs).join('rect').attr('x', y => xs(y)).attr('width', bw)
    .attr('y', y => ys(perYr.get(y) || 0)).attr('height', y => TH - tm.b - ys(perYr.get(y) || 0)).attr('class', 'tlb');
  tl.append('g').selectAll('line').data(ERAS.filter(e => e[0] >= F.y0 && e[0] <= F.y1)).join('line').attr('class', 'tle')
    .attr('x1', e => xs(e[0])).attr('x2', e => xs(e[0])).attr('y1', tm.t - 6).attr('y2', TH - tm.b);
  tl.append('g').selectAll('text').data(xs.ticks(TW < 600 ? 5 : 10).filter(y => y >= F.y0)).join('text').attr('class', 'tlt')
    .attr('x', y => xs(y)).attr('y', TH - 4).text(y => y);
  tl.append('text').attr('class', 'tlt').attr('x', tm.l).attr('y', 10).style('text-anchor', 'start').text(TW < 600 ? 'People embarked each year · drag to move' : 'People embarked each year (gold lines: events; drag to move)');
  const head = tl.append('g').attr('class', 'tlh');
  head.append('line').attr('y1', tm.t - 8).attr('y2', TH - tm.b);
  head.append('rect').attr('y', tm.t - 18).attr('height', 13).attr('width', 0);
  const drag = ev => { const r = tl.node().getBoundingClientRect(); seek(xs.invert((ev.clientX - r.left) / r.width * TW)); };
  tl.on('pointerdown', ev => { tl.node().setPointerCapture(ev.pointerId); pause(); drag(ev); tl.on('pointermove', drag); })
    .on('pointerup pointercancel', () => tl.on('pointermove', null));

  /* ---------- state and drawing ---------- */
  let tourStop = 0, tourSpd = 0, tourI = -1;
  let t = F.y0 > 1514 || F.y1 < 1866 ? F.y0 : Math.max(F.y0, 1760), playing = false, raf = 0, last = 0, startIdx = 0, active = [], pinned = null;
  if (watchView.t && watchView.t >= F.y0 && watchView.t <= F.y1) t = watchView.t;
  if (+arg >= F.y0 && +arg <= F.y1) t = +arg + 0.5;
  const speed = () => +$('#wspd').value;

  function seek(y) {
    y = Math.max(F.y0, Math.min(F.y1 + 0.999, y));
    const back = y < t; t = y;
    if (back) rebuildTrail();
    frame(true);
  }
  function hudAndTimeline() {
    $('#hyr').textContent = Math.floor(t);
    const atSea = active.length, emb = upto(byDep, cDep, t), lost = upto(byArr, cArr, t);
    $('#hcnt').innerHTML = `<span><b>${fmt(atSea)}</b> ship${atSea === 1 ? '' : 's'} at sea</span><span><b>${fmt(emb)}</b> people embarked since ${F.y0}</span><span class="d"><b>${fmt(lost)}</b> died before landing</span>`;
    const era = ERAS.filter(e => e[0] <= t).at(-1);
    const eh = era ? `<b>${era[0]}</b> ${esc(era[1])}${era[2] ? ` <a href="${era[2].startsWith('#') ? era[2] : '#voyages/' + era[2]}">${era[2].includes('voyage/') ? 'See the voyage' : era[2].startsWith('#') ? 'More' : 'Find the voyages'}</a>` : ''}` : '';
    if ($('#hera').dataset.k !== String(era?.[0])) { $('#hera').innerHTML = eh; $('#hera').dataset.k = String(era?.[0]); }
    head.attr('transform', `translate(${xs(t)},0)`);
    tl.attr('aria-valuenow', Math.floor(t)).attr('aria-valuetext', String(Math.floor(t)));
    tlBars.classed('past', y => y <= t);
  }
  let lastList = 0;
  function frame(force) {
    // active ships: departed and not yet arrived
    active = [];
    for (let i = 0; i < ships.length && ships[i].td <= t; i++) { const s = ships[i]; if (s.ta > t - (s.lostAt ? 0.25 : 0) && inFocus(s)) active.push(s); }
    if (t < trailUpTo) rebuildTrail(); else extendTrail();
    cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, cv.width, cv.height); setT(cx);
    const k = T.k, rk = 1 / Math.sqrt(k);
    for (const s of active) {
      const col = shipCol(s);
      if (s.lostAt && t >= s.ta) { // wreck marker fades out
        const [x, y] = quad(s, s.lostAt), a = 1 - (t - s.ta) / 0.25, d = 4 * rk;
        cx.globalAlpha = Math.max(0, a); cx.strokeStyle = rc('--died'); cx.lineWidth = 1.6 / k;
        cx.beginPath(); cx.moveTo(x - d, y - d); cx.lineTo(x + d, y + d); cx.moveTo(x + d, y - d); cx.lineTo(x - d, y + d); cx.stroke();
        continue;
      }
      const p = Math.min(1, (t - s.td) / ((s.lostAt ? (s.ta - s.td) / s.lostAt : s.ta - s.td) || 1));
      // wake behind the ship
      cx.globalAlpha = 0.5; cx.strokeStyle = col; cx.lineWidth = Math.max(0.8, s.r * 0.45) / k;
      cx.beginPath(); const p0 = Math.max(0, p - 0.18);
      for (let i = 0; i <= 8; i++) { const q = quad(s, p0 + (p - p0) * i / 8); i ? cx.lineTo(...q) : cx.moveTo(...q); }
      cx.stroke();
      const [x, y] = quad(s, p);
      cx.globalAlpha = 0.95; cx.fillStyle = col; cx.strokeStyle = BG; cx.lineWidth = 1.2 / k;
      cx.beginPath(); cx.arc(x, y, s.r * rk, 0, Math.PI * 2); cx.fill(); cx.stroke();
      if (s === pinned || s === hover) { cx.globalAlpha = 1; cx.strokeStyle = rc('--ink'); cx.lineWidth = 2 / k; cx.beginPath(); cx.arc(x, y, s.r * rk + 3 / k, 0, Math.PI * 2); cx.stroke(); }
      s._x = x; s._y = y;
    }
    cx.globalAlpha = 1;
    hudAndTimeline();
    const now = performance.now();
    if (force || now - lastList > 400) { lastList = now; listSea(); }
  }
  function listSea() {
    const top = active.filter(s => !(s.lostAt && t >= s.ta)).sort((a, b) => (b.v.emb || 0) - (a.v.emb || 0)).slice(0, 6);
    $('#wsea').innerHTML = top.length ? `<ul class="sea">${top.map(s => `<li><button type="button" class="lnkb" data-id="${s.v.id}"><i style="background:${shipCol(s)}"></i>${esc(s.v.ship || 'Unnamed')}</button>
      <span class="note">${esc(flagName(s.v.flag))} · ${esc(afrName(s.v.br))} → ${esc(s.lostAt ? 'lost at sea' : regionName(s.v.lr))} · ${fmt(s.v.embR ?? s.v.emb)} people</span></li>`).join('')}</ul>`
      : '<p class="note">No ships at sea at this moment. Press play or drag the timeline.</p>';
  }
  function card(s) {
    pinned = s; const v = s.v;
    $('#wcard').innerHTML = `<h3>${esc(v.ship || 'Unnamed vessel')}, ${v.yr}</h3><dl class="kv">
      <dt>Flag</dt><dd>${esc(flagName(v.flag))}</dd>${v.cap ? `<dt>Captain</dt><dd>${esc(v.cap)}</dd>` : ''}
      <dt>Captives taken at</dt><dd>${esc(placeName(v.buy))}</dd><dt>Landed at</dt><dd>${v.land ? esc(placeName(v.land)) : 'Not landed'}</dd>
      <dt>People aboard</dt><dd>${numCell(v.embR, v.emb)} embarked, ${numCell(v.disR, v.dis)} landed</dd>
      ${v.lost ? `<dt>Died</dt><dd class="dtx">${fmt(v.diedR ?? v.lost)}${v.diedR == null ? ' (estimate)' : ''}</dd>` : ''}
      ${v.res ? `<dt>Resistance</dt><dd>${esc(L.resist[v.res])}</dd>` : ''}<dt>Outcome</dt><dd>${esc(L.fates[v.fate] || '')}</dd></dl>
      <p><a href="#voyage/${v.id}">Full record of voyage ${v.id}</a></p>`;
    frame(true);
  }

  /* ---------- hover and click ships ---------- */
  let hover = null;
  const pick = ev => {
    const r = cv.getBoundingClientRect(), [mx, my] = T.invert([(ev.clientX - r.left) * w / r.width, (ev.clientY - r.top) * h / r.height]);
    let best = null, bd = (8 / T.k) ** 2;
    for (const s of active) { if (s._x == null || (s.lostAt && t >= s.ta)) continue; const d = (s._x - mx) ** 2 + (s._y - my) ** 2; if (d < bd + (s.r / T.k) ** 2) { bd = d; best = s; } }
    return best;
  };
  box.addEventListener('pointermove', ev => {
    if (ev.target.closest('.rn')) return;
    const s = pick(ev);
    if (s !== hover) { hover = s; box.style.cursor = s ? 'pointer' : ''; if (!playing) frame(); }
    if (s) { const v = s.v; showTip(ev, `<b>${esc(v.ship || 'Unnamed')}</b> · ${esc(flagName(v.flag))}, ${v.yr}<br>${esc(placeName(v.buy))} → ${esc(v.land ? placeName(v.land) : 'never landed')}<br>${fmt(v.embR ?? v.emb)} people aboard${v.lost ? `; ${fmt(v.diedR ?? v.lost)} died` : ''}<br><i>Click to pin</i>`); }
    else if (!ev.target.closest('.rn')) hideTip();
  });
  box.addEventListener('pointerleave', () => { hover = null; hideTip(); });
  box.addEventListener('click', ev => { if (ev.target.closest('.rn')) return; const s = pick(ev); if (s) card(s); });
  $('#wsea').addEventListener('click', ev => { const id = +ev.target.closest('button')?.dataset.id; const s = active.find(x => x.v.id === id); if (s) card(s); });

  /* ---------- play ---------- */
  const btn = $('#wplay');
  function play() {
    if (t >= F.y1 + 0.99) seek(F.y0);
    playing = true; btn.setAttribute('aria-pressed', 'true'); btn.textContent = '❚❚ Pause'; last = performance.now();
    const step = now => {
      const dt = Math.min(0.1, (now - last) / 1000); last = now;
      t += dt * (tourSpd || speed());
      if (tourStop && t >= tourStop) { t = tourStop; frame(true); tourStop = 0; return pause(); }
      if (t >= F.y1 + 0.999) { t = F.y1 + 0.999; frame(true); return pause(); }
      frame(); raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }
  function pause(leaving) { playing = false; tourSpd = 0; cancelAnimationFrame(raf); btn.setAttribute('aria-pressed', 'false'); btn.textContent = '▶ Play'; watchView.t = t; if (!leaving && location.hash.startsWith('#map')) history.replaceState(null, '', '#map/' + Math.floor(t)); }
  btn.addEventListener('click', () => { tourStop = 0; playing ? pause() : play(); });
  $('#wcol').addEventListener('change', e => { colorBy = e.target.value; colCache.clear(); legendHTML(); rebuildTrail(); frame(true); });
  $('#wtrail').addEventListener('change', rebuildTrail);
  el.querySelector('.jumps').addEventListener('click', e => { const y = +e.target.dataset.y; if (y) { seek(y); if (!playing) play(); } });
  const key = e => {
    if (e.target.closest('input,select,textarea') || !document.body.contains(box)) return;
    if (e.key === ' ' && !e.target.closest('button')) { e.preventDefault(); playing ? pause() : play(); }
    else if ((e.key === 'Home' || e.key === 'End') && e.target.id === 'tl') { e.preventDefault(); pause(); seek(e.key === 'Home' ? F.y0 : F.y1); }
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); pause(); seek(Math.floor(t) + (e.key === 'ArrowRight' ? 1 : -1) * (e.shiftKey ? 10 : 1)); }
  };
  addEventListener('keydown', key);
  let rs; const onResize = () => { clearTimeout(rs); rs = setTimeout(() => { if (Math.abs(box.clientWidth - w) > 40) { watchView.t = t; route(); } }, 300); };
  addEventListener('resize', onResize);
  route.cleanup = () => { pause(true); removeEventListener('keydown', key); removeEventListener('resize', onResize); };

  $('#wnote').textContent = undrawn ? `${fmt(undrawn)} people sailed on voyages whose African region or place of landing is not recorded. They count in the totals above but have no ship on the map.` : '';
  function tourGo(i) {
    tourI = i; const s = TOUR[i];
    $('#wtour').hidden = false; $('#hera').hidden = true;
    $('#wtt').textContent = s.t; $('#wtn').textContent = `${i + 1} of ${TOUR.length}`;
    $('#wtback').disabled = i === 0; $('#wtnext').textContent = s.end ? 'Finish' : 'Next';
    pause();
    if (s.col && s.col !== colorBy) { colorBy = s.col; $('#wcol').value = s.col; colCache.clear(); legendHTML(); rebuildTrail(); }
    const f = s.focus ? {kind: s.focus[0], code: s.focus[1]} : null;
    if ((f && f.code) !== (focus && focus.code)) setFocus(f);
    if (s.ship) {
      const sh = ships.find(x => x.v.id === s.ship);
      if (sh) { seek(Math.min(sh.ta - 0.005, Math.max(sh.td + (sh.ta - sh.td) * 0.55, sh.v.yr + 0.002))); card(sh); }
      return;
    }
    if (pinned) { pinned = null; $('#wcard').innerHTML = '<h3>A voyage</h3><p class="note">Click any ship on the map to pin its details here.</p>'; }
    seek(s.y);
    if (s.to) { tourStop = s.to; tourSpd = s.spd; play(); }
  }
  function tourEnd() { $('#wtour').hidden = true; $('#hera').hidden = false; tourI = -1; tourStop = 0; pause(); }
  $('#wtourb').addEventListener('click', () => { if (F.y0 > 1514 || F.y1 < 1866 || F.flag || F.emb || F.dis) { $('#fclr').click(); watchView.tour = true; return; } tourGo(0); });
  $('#wtnext').addEventListener('click', () => TOUR[tourI].end ? tourEnd() : tourGo(tourI + 1));
  $('#wtback').addEventListener('click', () => tourGo(Math.max(0, tourI - 1)));
  $('#wtend').addEventListener('click', tourEnd);
  legendHTML(); rebuildTrail(); frame(true);
  if (watchView.tour) { watchView.tour = false; tourGo(0); }
  if (watchView.pin) {
    const sh = ships.find(x => x.v.id === watchView.pin); watchView.pin = 0;
    if (sh) { seek(Math.min(sh.ta - 0.005, Math.max(sh.td + (sh.ta - sh.td) * 0.5, sh.v.yr + 0.002))); card(sh); }
    else $('#wcard').innerHTML = '<h3>A voyage</h3><p class="note">That voyage has no known African region or place of landing, so it cannot be drawn on the map.</p>';
  }
}

VIEWS.map = watchView;
