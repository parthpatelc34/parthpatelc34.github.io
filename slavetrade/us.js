/* Slavery in the United States, 1790–1860: county census maps and state figures.
   Data: NHGIS census tables via Lincoln Mullen, "The Spread of U.S. Slavery" (see About). */
'use strict';

const CENSUS = [1790, 1800, 1810, 1820, 1830, 1840, 1850, 1860];
let OFFICIAL = {}; // official national [total, enslaved, free Black] per census, from data/us_states.json
let US = null;
async function loadUS() {
  if (!US) {
    const [topo, st] = await Promise.all([fetch('data/us_counties.json').then(r => r.json()), fetch('data/us_states.json').then(r => r.json())]);
    US = {topo, st, feats: {}};
    for (const y of CENSUS) OFFICIAL[y] = st.national_check[y].official;
    for (const y of CENSUS) US.feats[y] = topojson.feature(topo, topo.objects['c' + y]).features;
    // change since the previous census, matched by county name and state
    for (let i = 1; i < CENSUS.length; i++) {
      const prev = new Map(US.feats[CENSUS[i - 1]].map(f => [f.properties.n + '|' + f.properties.s, f.properties.e]));
      for (const f of US.feats[CENSUS[i]]) { const k = f.properties.n + '|' + f.properties.s; if (prev.has(k)) f.properties.dch = f.properties.e - prev.get(k); }
    }
  }
  return US;
}
const MEASURES = {
  share: ['Share of people enslaved', p => p.t ? p.e / p.t : null],
  count: ['Number of people enslaved', p => p.e],
  free: ['Free Black people, share of all Black people', p => (p.e + p.f) ? p.f / (p.e + p.f) : null],
  chg: ['Change in enslaved people since the last census', p => p.dch ?? null],
  hold: ['Slaveholders, 1860', p => p.h],
};

async function usView(el, arg) {
  filterNote(V); $('#filters').hidden = true;
  el.insertAdjacentHTML('beforeend', `<p class="kicker">Slavery in the United States</p><h1>From 700,000 to four million</h1>
    <p class="lede">The first census, in 1790, counted 697,681 enslaved people. By 1860 there were 3,953,760, nearly one in every eight Americans. Fewer than 400,000 Africans had been landed in mainland North America by the slave ships; most enslaved Americans were born in the country, and slavery spread west with cotton.</p>
    <div class="ctl"><button type="button" id="uplay" class="primary" aria-pressed="false">▶ Play</button>
      <span class="jumps" role="group" aria-label="Census year">${CENSUS.map(y => `<button type="button" class="chip" data-y="${y}" aria-pressed="false">${y}</button>`).join('')}</span>
      <select id="umeas" aria-label="Shade counties by">${Object.entries(MEASURES).map(([k, [l]]) => `<option value="${k}">${l}</option>`).join('')}</select></div>
    <div class="mapbox usmap" id="ubox"><div class="hud"><b id="uyr"></b><span id="ucnt"></span></div></div>
    <div id="ukey" class="ukey"></div>
    <div class="stats" id="ustats"></div>
    <div class="grid2"><div id="ucty"><h3>A county</h3><p class="note">Hover a county for its figures; click to follow it through every census.</p></div><div id="utop"></div></div>
    <p class="note">County boundaries change with each census. Some independent cities, such as Richmond and Norfolk, have no outline here, so their people are missing from the map but counted in state totals. The census called free Black people “free colored”; before 1820 the category may include some Native Americans.</p>
    <div id="urest"></div>`);
  const D = await loadUS();
  if (!document.body.contains(el.querySelector('#ubox'))) return;
  let year = CENSUS.includes(+arg) ? +arg : 1860, meas = 'share', pinned = null, playing = 0;

  /* ---------- national numbers ---------- */
  const o = OFFICIAL[1860];
  const naLanded = sum(V.filter(v => v.lb === 20000), v => v.dis);
  $('#ustats').innerHTML = `<div class="stat"><b>${fmt(o[1])}</b><span>enslaved people in 1860, ${pct(o[1] / o[0], 1)} of the population</span></div>
    <div class="stat"><b>${big(naLanded)}</b><span>Africans landed in mainland North America on documented slave voyages, ${d3.min(V.filter(v => v.lb === 20000), v => v.yr)}–${d3.max(V.filter(v => v.lb === 20000), v => v.yr)}</span></div>
    <div class="stat"><b>${fmt(sum(US.feats[1860], f => f.properties.h))}</b><span>slaveholders in 1860</span></div>
    <div class="stat"><b>${fmt(o[2])}</b><span>free Black people in 1860</span></div>`;

  /* ---------- map ---------- */
  const box = $('#ubox'), w = box.clientWidth || 900, h = Math.round(w < 640 ? w * 0.68 : Math.max(340, Math.min(w * 0.6, innerHeight - 260)));
  box.style.height = h + 'px'; box.style.aspectRatio = 'auto';
  const proj = d3.geoAlbers().fitExtent([[8, 8], [w - 8, h - 8]], {type: 'FeatureCollection', features: US.feats[1860].filter(f => d3.geoCentroid(f)[0] > -106)});
  const path = d3.geoPath(proj);
  const svg = d3.select(box).insert('svg', ':first-child').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img')
    .attr('aria-label', 'Map of U.S. counties shaded by enslaved population for the chosen census year. The tables below give the same figures by state.');
  const root = svg.append('g'), gC = root.append('g'), gS = root.append('path').attr('class', 'usst');
  const lo = rc('--land');
  const ramp = cs => d3.interpolateRgbBasis([lo, ...cs]);
  const colShare = d3.scaleSequential(ramp(['#d9b68c', '#a8553a', '#5e1414'])).domain([0, 0.8]).clamp(true);
  const scales = {share: colShare, count: d3.scaleSequentialSqrt(ramp(['#d9b68c', '#a8553a', '#5e1414'])).domain([0, 25000]).clamp(true),
    free: d3.scaleSequential(ramp(['#9cc0c4', '#2f6f78', '#123c44'])).domain([0, 1]),
    chg: d3.scaleDivergingSymlog(d3.interpolateRgbBasis(['#1f5f6b', '#8fbcc2', lo, '#d9a26b', '#7a1b1b'])).domain([-5000, 0, 5000]).constant(300).clamp(true), hold: d3.scaleSequentialSqrt(ramp(['#c3a0cf', '#6a4c8c', '#2e1a45'])).domain([0, 2500]).clamp(true)};
  const fmtM = {share: d => pct(d, 0), count: fmt, free: d => pct(d, 0), hold: fmt, chg: d => (d > 0 ? '+' : '') + fmt(d)};
  const key = f => f.properties.n + '|' + f.properties.s;

  function draw() {
    if (meas === 'hold' && year !== 1860) year = 1860;
    if (meas === 'chg' && year === 1790) year = 1800;
    const feats = US.feats[year], f = MEASURES[meas][1], sc = scales[meas];
    gC.selectAll('path').data(feats, key).join('path').attr('d', path).attr('class', 'cty')
      .attr('fill', d => { const v = f(d.properties); return v == null ? 'var(--panel)' : (meas === 'free' && d.properties.e + d.properties.f === 0) ? 'var(--panel)' : sc(v); })
      .classed('pin', d => pinned === key(d))
      .on('mousemove', (ev, d) => { const p = d.properties; showTip(ev, `<b>${esc(p.n)}, ${esc(p.s)}</b> · ${year}<br>${fmt(p.e)} enslaved of ${fmt(p.t)} people (${p.t ? pct(p.e / p.t, 0) : '–'})${p.dch != null ? `<br>${p.dch >= 0 ? '+' : ''}${fmt(p.dch)} enslaved since ${year - 10}` : ''}<br>${fmt(p.f)} free Black${p.h != null ? `<br>${fmt(p.h)} slaveholders` : ''}`); })
      .on('mouseleave', hideTip).on('click', (ev, d) => { pinned = key(d); county(d); draw(); });
    const st = topojson.mesh(US.topo, US.topo.objects['c' + year], (a, b) => a !== b && a.properties.s !== b.properties.s);
    gS.datum(st).attr('d', path);
    $('#uyr').textContent = year;
    const nat = OFFICIAL[year];
    $('#ucnt').innerHTML = `<span><b>${fmt(nat[1])}</b> enslaved</span><span><b>${pct(nat[1] / nat[0], 1)}</b> of all people</span>`;
    el.querySelectorAll('.jumps .chip').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.y === year)));
    keyBar(); topCounties();
    if (pinned) { const d = feats.find(x => key(x) === pinned); if (d) county(d, true); }
  }
  function keyBar() {
    if (meas === 'chg') { const sc = scales.chg; const st = d3.range(-1, 1.01, 0.1).map(t => sc(Math.sign(t) * 5000 * t * t)); $('#ukey').innerHTML = `<div class="kbar" style="background:linear-gradient(90deg,${st.join(',')})"></div><div class="kl"><span>−5,000 or fewer</span><span>Change in enslaved people, ${year - 10}–${year}</span><span>+5,000 or more</span></div><p class="note">Red counties gained enslaved people and blue ones lost them, as enslavers in the Upper South sold people to the cotton frontier or moved them there. Counties split or renamed since the last census are left blank, and boundary changes can exaggerate some gains and losses.</p>`; return; }
    const sc = scales[meas], [a, b] = sc.domain(), stops = d3.range(0, 1.01, 0.1).map(t => sc(a + (b - a) * (meas === 'count' || meas === 'hold' ? t * t : t)));
    $('#ukey').innerHTML = `<div class="kbar" style="background:linear-gradient(90deg,${stops.join(',')})"></div><div class="kl"><span>${fmtM[meas](a)}</span><span>${MEASURES[meas][0]}${meas === 'hold' ? '' : ', ' + year}</span><span>${fmtM[meas](b)}${meas !== 'share' && meas !== 'free' ? ' or more' : '+'}</span></div>`;
  }
  function topCounties() {
    const feats = US.feats[year].filter(f => f.properties.t >= 2000).slice();
    const by = meas === 'free' ? (p => (p.e + p.f) >= 500 ? p.f / (p.e + p.f) : -1) : MEASURES[meas][1];
    feats.sort((a, b) => (by(b.properties) ?? -1) - (by(a.properties) ?? -1));
    if (meas === 'chg') { const fs = US.feats[year].filter(f => f.properties.dch != null).sort((a, b) => b.properties.dch - a.properties.dch); $('#utop').innerHTML = `<h3>Largest increases, ${year - 10}–${year}</h3>` + barList(fs.slice(0, 8).map(f => ({label: `${f.properties.n}, ${f.properties.s}`, v: f.properties.dch})), {d: true, f: fmtM.chg}) + `<h3>Largest decreases</h3>` + barList(fs.slice(-5).reverse().map(f => ({label: `${f.properties.n}, ${f.properties.s}`, v: -f.properties.dch})), {f: d => '−' + fmt(d)}); return; }
    $('#utop').innerHTML = `<h3>Highest in ${year}: ${esc(MEASURES[meas][0].toLowerCase())}</h3>` + barList(feats.slice(0, 10).map(f => ({label: `${f.properties.n}, ${f.properties.s}`, v: by(f.properties)})), {d: meas !== 'free', f: fmtM[meas]});
  }
  function county(d, quiet) {
    const p = d.properties, rows = CENSUS.map(y => [y, US.feats[y].find(f => key(f) === key(d))?.properties]).filter(r => r[1]);
    $('#ucty').innerHTML = `<h3>${esc(p.n)}, ${esc(p.s)}</h3><div class="tablewrap"><table><thead><tr><th class="n">Census</th><th class="n">All people</th><th class="n">Enslaved</th><th class="n">Share</th><th class="n">Free Black</th></tr></thead><tbody>
      ${rows.map(([y, q]) => `<tr${y === year ? ' class="cur"' : ''}><td class="n">${y}</td><td class="n">${fmt(q.t)}</td><td class="n">${fmt(q.e)}</td><td class="n">${q.t ? pct(q.e / q.t, 0) : '–'}</td><td class="n">${fmt(q.f)}</td></tr>`).join('')}</tbody></table></div>
      ${p.h != null ? `<p class="note">${fmt(p.h)} slaveholders in 1860.</p>` : ''}<p class="note">Matched by county name; a county that was split or renamed may show only some years.</p>`;
  }
  el.querySelector('.jumps').addEventListener('click', e => { const y = +e.target.dataset.y; if (y) { stop(); year = y; if (meas === 'hold' && y !== 1860) { meas = 'share'; $('#umeas').value = 'share'; } if (meas === 'chg' && y === 1790) { meas = 'share'; $('#umeas').value = 'share'; } draw(); } });
  $('#umeas').addEventListener('change', e => { meas = e.target.value; draw(); });
  const btn = $('#uplay');
  function stop() { clearInterval(playing); playing = 0; btn.setAttribute('aria-pressed', 'false'); btn.textContent = '▶ Play'; }
  btn.addEventListener('click', () => {
    if (playing) return stop();
    if (meas === 'hold') { meas = 'share'; $('#umeas').value = 'share'; }
    btn.setAttribute('aria-pressed', 'true'); btn.textContent = '❚❚ Pause';
    if (year === 1860) year = meas === 'chg' ? 1800 : 1790; draw();
    playing = setInterval(() => { if (year >= 1860) return stop(); year += 10; draw(); }, 1400);
  });
  route.cleanup = stop;
  draw();
  usCharts($('#urest'));
}

function usCharts(el) {
  const S = US.st.states, yrs = CENSUS;
  const val = (k, y, f) => S[k]?.[y]?.[f] ?? null;
  const slaveStates = Object.keys(S).filter(k => yrs.some(y => (val(k, y, 'enslaved') || 0) > 10000));
  // national line
  const g = document.createElement('div'); g.className = 'grid2'; el.append(g);
  const p1 = fig(g, 'Enslaved and free Black Americans, 1790–1860', 'Official census totals.');
  p1.insertAdjacentHTML('beforebegin', legend([['Enslaved', css('--died')], ['Free Black', css('--c6')]]));
  lines(p1, [{name: 'Enslaved', col: css('--died'), pts: yrs.map(y => [y, OFFICIAL[y][1]])}, {name: 'Free Black', col: css('--c6'), pts: yrs.map(y => [y, OFFICIAL[y][2]])}], {yf: yfmt, w: 460, desc: 'Enslaved and free Black population by census'});
  const p2 = fig(g, 'Share of Americans who were enslaved', 'Enslaved people as a share of the whole population.');
  lines(p2, [{name: 'Enslaved share', col: css('--died'), pts: yrs.map(y => [y, OFFICIAL[y][1] / OFFICIAL[y][0]])}], {yf: d => pct(d, 0), ymax: 0.2, w: 460, desc: 'Share enslaved by census'});

  // stacked by state
  const top = slaveStates.sort((a, b) => (val(b, 1860, 'enslaved') || 0) - (val(a, 1860, 'enslaved') || 0));
  const keys = top.slice(0, 6).map(k => S[k].name).concat('Other states');
  const rows = yrs.map(y => { const o = {x: y}; keys.forEach(k => o[k] = 0); for (const k of Object.keys(S)) { const e = val(k, y, 'enslaved') || 0; const n = S[k].name; o[keys.includes(n) ? n : 'Other states'] += e; } return o; });
  el.insertAdjacentHTML('beforeend', '<h2>Where enslaved people lived</h2>');
  const p3 = fig(el, 'Enslaved people by state, each census', 'Virginia held the most enslaved people at every census. Over time, the Deep South states of Georgia, Alabama and Mississippi grew fastest.');
  p3.insertAdjacentHTML('beforebegin', legend(keys.map((k, i) => [k, css(PAL[i % PAL.length])])));
  stackBars(p3, rows, keys, keys.map((k, i) => css(PAL[i % PAL.length])), {step: 10, label: 'enslaved people', desc: 'Enslaved by state per census'});

  // domestic trade: growth 1820-1860 by state
  const gr = slaveStates.filter(k => val(k, 1820, 'enslaved') > 5000 && val(k, 1860, 'enslaved')).map(k => ({k, a: val(k, 1820, 'enslaved'), b: val(k, 1860, 'enslaved')})).map(d => ({...d, g: d.b / d.a - 1})).sort((x, y) => y.g - x.g);
  const natG = OFFICIAL[1860][1] / OFFICIAL[1820][1] - 1;
  el.insertAdjacentHTML('beforeend', `<h2>Sold south: the domestic slave trade</h2><div class="grid2"><div class="prose"><p>After the United States banned imports in 1808, the enslaved population grew by natural increase, and a vast internal trade moved people from the tobacco states of the Upper South to the cotton states of the Deep South. Historians estimate that about a million people were forced to move between 1790 and 1860, by sale or with migrating enslavers, tearing apart families.</p>
    <p>The census shows the result. Nationally the enslaved population grew ${pct(natG, 0)} between 1820 and 1860. States growing much faster were receiving people; states growing much slower were losing them.</p></div><div><h3>Growth in enslaved people, 1820–1860</h3>`
    + barList(gr.map(d => ({label: S[d.k].name, v: d.g, note: `${fmt(d.a)} → ${fmt(d.b)}`})), { f: d => (d >= 0 ? '+' : '') + pct(d, 0)}) + '</div></div>');

  // arrivals from Africa to mainland North America
  const na = V.filter(v => v.lb === 20000);
  el.insertAdjacentHTML('beforeend', `<h2>Arrivals from Africa</h2><p class="prose">Slave ships landed ${fmt(sum(na, v => v.dis))} people in mainland North America on the ${fmt(na.length)} documented voyages, most of them in South Carolina and Virginia. Arrivals peaked just before the Revolution and again in 1804–07, when South Carolina reopened its ports before the federal ban took effect. <a href="#voyages">See the voyages</a>, or filter any view to “Landed in Mainland North America”.</p>`);
  const ga = document.createElement('div'); ga.className = 'grid2'; el.append(ga);
  const ar = byBin(na, 5, (vs, x) => ({x, 'People landed': sum(vs, v => v.dis)}));
  stackBars(fig(ga, 'People landed, five years at a time', null), ar, ['People landed'], [css('--emb')], {h: 240, w: 460, desc: 'People landed in mainland North America per five years'});
  const reg = d3.rollups(na.filter(v => v.lr), vs => sum(vs, v => v.dis), v => v.lr).sort((a, b) => b[1] - a[1]).slice(0, 10);
  ga.insertAdjacentHTML('beforeend', '<div><h3>Where they were landed</h3>' + barList(reg.map(([r, n]) => ({label: regionName(r), v: n}))) + '</div>');

  // table
  const tk = Object.keys(S).filter(k => yrs.some(y => val(k, y, 'enslaved'))).sort((a, b) => (val(b, 1860, 'enslaved') || 0) - (val(a, 1860, 'enslaved') || 0));
  el.insertAdjacentHTML('beforeend', `<h2>Every state and territory</h2><p class="note">Enslaved people at each census, with their share of the state's population. Blank: not yet enumerated. Maine is counted with Massachusetts and Kentucky with Virginia before they became states; West Virginia stays within Virginia.</p>
    <div class="tablewrap"><table><thead><tr><th>State</th>${yrs.map(y => `<th class="n">${y}</th>`).join('')}</tr></thead><tbody>
    ${tk.map((k, i) => `<tr${i >= 15 ? ' hidden class="more"' : ''}><td>${esc(S[k].name || k)}</td>${yrs.map(y => { const e = val(k, y, 'enslaved'), t = val(k, y, 'total'); return `<td class="n">${e == null ? '' : fmt(e)}${e && t ? `<br><span class="note">${pct(e / t, 0)}</span>` : ''}</td>`; }).join('')}</tr>`).join('')}
    ${tk.length > 15 ? `<tr><td colspan="${yrs.length + 1}"><button type="button" id="ustall">Show all ${tk.length} states and territories</button></td></tr>` : ''}
    <tr><th>United States</th>${yrs.map(y => `<td class="n"><b>${fmt(OFFICIAL[y][1])}</b></td>`).join('')}</tr></tbody></table></div>
    <p class="note">States sum from county tables and differ slightly from the official national totals in some years (the largest gap is 0.3%, in 1800).</p>`);
  const sb = $('#ustall'); if (sb) sb.onclick = () => { el.querySelectorAll('tr.more').forEach(r => r.hidden = false); sb.closest('tr').remove(); };
}

VIEWS.us = usView;
