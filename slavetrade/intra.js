/* Within the Americas: the SlaveVoyages Intra-American Slave Trade Database (I-Am 1.0).
   Voyages that carried enslaved people onward from one place in the Americas to another. */
'use strict';

let IA = null;
async function loadIA() {
  if (!IA) {
    const d = await fetch('data/intra.json').then(r => r.json());
    const c = d.cols, n = c.id.length, list = [];
    for (let i = 0; i < n; i++) {
      const v = {}; for (const k in c) v[k] = c[k][i];
      v.br = v.buy ? Math.floor(v.buy / 100) * 100 : null;
      v.lr = v.land ? Math.floor(v.land / 100) * 100 : null;
      list.push(v);
    }
    IA = {list, R: d.regions, P: d.places};
    if (!LAND) LAND = await fetch('geo/land50.json').then(r => r.json());
  }
  return IA;
}
const IA_BROAD = {20000: 'Mainland North America', 30000: 'Caribbean', 40000: 'Spanish mainland', 50000: 'Brazil', 80000: 'Other'};
const IA_STEPS = [[1550, 1650], [1650, 1700], [1700, 1725], [1725, 1750], [1750, 1775], [1775, 1800], [1800, 1825], [1825, 1842]];

async function intraView(el, arg) {
  filterNote(V); $('#filters').hidden = true;
  el.insertAdjacentHTML('beforeend', `<p class="kicker">Within the Americas</p><h1>The second voyage</h1>
    <p class="lede">For many captives, landing in the Americas was not the end of the journey. Merchants re-sold them onward, from Jamaica to Cuba and the Spanish mainland, from Barbados to South Carolina, from Rio de Janeiro to the River Plate. These are the documented voyages of that second trade.</p>
    <div class="ctl"><button type="button" id="iplay" class="primary" aria-pressed="false">▶ Play</button>
      <span class="jumps" role="group" aria-label="Period">${IA_STEPS.map(([a, b], i) => `<button type="button" class="chip" data-i="${i}" aria-pressed="false">${a}–${b - 1}</button>`).join('')}<button type="button" class="chip" data-i="all" aria-pressed="true">All years</button></span></div>
    <div class="mapbox" id="ibox"><div class="hud"><b id="iyr"></b><span id="icnt"></span></div></div>
    <p class="note">Line width is the number of people carried on a route; the arrowhead marks where they were landed. Circles are sized by people landed in each region. Hover a route or circle for figures; click a region to see only its routes. Positions are approximate region centres.</p>
    <div class="stats" id="istats"></div>
    <div class="grid2"><div id="itop"></div><div id="ireg"></div></div>
    <div id="irest"></div>`);
  const D = await loadIA();
  if (!document.body.contains(el.querySelector('#ibox'))) return;
  const {list, R, P} = D;
  const rname = r => R[r]?.[0] || 'Unknown', pname = p => P[p] || 'Unknown';
  const at = r => R[r]?.[2] || null;

  const tot = sum(list, v => v.emb), totD = sum(list, v => v.dis);
  const drawable = list.filter(v => at(v.br) && at(v.lr) && v.br !== v.lr);
  const local = list.filter(v => v.br && v.br === v.lr);
  $('#istats').innerHTML = `<div class="stat"><b>${fmt(list.length)}</b><span>documented voyages within the Americas, ${d3.min(list, v => v.yr)}–${d3.max(list, v => v.yr)}</span></div>
    <div class="stat"><b>${big(tot)}</b><span>people embarked on them <span class="note">(${fmt(totD)} landed)</span></span></div>
    <div class="stat"><b>${pct(sum(list.filter(v => R[v.lr]?.[1] === 30000), v => v.emb) / tot)}</b><span>of them were taken to another part of the Caribbean</span></div>
    <div class="stat"><b>${big(sum(list.filter(v => R[v.br]?.[1] === 30000 && R[v.lr]?.[1] === 40000), v => v.emb))}</b><span>carried from Caribbean islands to the Spanish mainland</span></div>`;

  /* ---------- map ---------- */
  const box = $('#ibox'), w = box.clientWidth || 900, h = Math.round(w < 640 ? w * 1.2 : Math.max(380, Math.min(w * 0.78, innerHeight - 250)));
  box.style.height = h + 'px'; box.style.aspectRatio = 'auto';
  const proj = d3.geoMercator().fitExtent([[10, 10], [w - 10, h - 10]], {type: 'MultiPoint', coordinates: [[-98, 46], [-30, 46], [-98, -36], [-30, -36]]});
  const svg = d3.select(box).insert('svg', ':first-child').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img')
    .attr('aria-label', 'Map of voyages carrying enslaved people between regions of the Americas');
  svg.append('defs').append('marker').attr('id', 'iarr').attr('viewBox', '0 0 10 10').attr('refX', 8).attr('refY', 5)
    .attr('markerWidth', 4).attr('markerHeight', 4).attr('orient', 'auto-start-reverse').append('path').attr('d', 'M0,0L10,5L0,10z').attr('fill', css('--dis'));
  svg.append('path').datum(topojson.feature(LAND, LAND.objects.land)).attr('class', 'land').attr('d', d3.geoPath(proj));
  const gF = svg.append('g'), gR = svg.append('g');
  const xy = r => { const a = at(r); return proj([a[1], a[0]]); };

  let step = 'all', focus = +arg || null, timer = 0;
  const inStep = v => step === 'all' || (v.yr >= IA_STEPS[step][0] && v.yr < IA_STEPS[step][1]);
  const allFlows = d3.rollups(drawable, vs => sum(vs, v => v.emb), v => v.br, v => v.lr);
  const maxFlow = d3.max(allFlows.flatMap(([, ds]) => ds.map(d => d[1])));
  const wid = d3.scaleSqrt().domain([0, maxFlow]).range([0, Math.max(10, w / 55)]);
  const rad = d3.scaleSqrt().domain([0, d3.max(d3.rollups(drawable, vs => sum(vs, v => v.emb), v => v.lr), d => d[1])]).range([0, Math.max(14, w / 32)]);

  function draw() {
    const vs = drawable.filter(inStep);
    const sel = vs.filter(v => !focus || v.br === focus || v.lr === focus);
    const flows = d3.rollups(sel, g => ({n: sum(g, v => v.emb), k: g.length, y0: d3.min(g, v => v.yr), y1: d3.max(g, v => v.yr)}), v => v.br + '>' + v.lr)
      .map(([k, d]) => { const [a, b] = k.split('>').map(Number); return {a, b, ...d}; }).sort((p, q) => q.n - p.n);
    const arc = f => {
      const p0 = xy(f.a), p1 = xy(f.b), dx = p1[0] - p0[0], dy = p1[1] - p0[1], len = Math.hypot(dx, dy) || 1;
      const c = [(p0[0] + p1[0]) / 2 - dy * 0.22, (p0[1] + p1[1]) / 2 + dx * 0.22];
      const e = [p1[0] - (p1[0] - c[0]) / len * Math.min(len * 0.3, rad(inn.get(f.b) || 0) + 3), p1[1] - (p1[1] - c[1]) / len * Math.min(len * 0.3, rad(inn.get(f.b) || 0) + 3)];
      return `M${p0}Q${c} ${e}`;
    };
    const inn = new Map(d3.rollups(vs, g => sum(g, v => v.emb), v => v.lr)), out = new Map(d3.rollups(vs, g => sum(g, v => v.emb), v => v.br));
    gF.selectAll('path').data(flows, f => f.a + '>' + f.b).join(
      en => en.append('path').attr('fill', 'none').attr('stroke', css('--dis')).attr('stroke-linecap', 'round').attr('marker-end', 'url(#iarr)').attr('opacity', 0).attr('d', arc),
      up => up, ex => ex.transition().duration(dur(300)).attr('opacity', 0).remove())
      .on('mousemove', (ev, f) => showTip(ev, `<b>${esc(rname(f.a))} → ${esc(rname(f.b))}</b><br>${fmt(f.n)} people embarked on ${fmt(f.k)} voyage${f.k > 1 ? 's' : ''}<br>${f.y0}${f.y1 > f.y0 ? '–' + f.y1 : ''}`))
      .on('mouseleave', hideTip)
      .transition().duration(dur(500)).attr('d', arc).attr('stroke-width', f => Math.max(0.8, wid(f.n))).attr('opacity', f => f.n > maxFlow / 400 ? 0.55 : 0.3);
    const regs = [...new Set(vs.flatMap(v => [v.br, v.lr]))].map(r => ({r, i: inn.get(r) || 0, o: out.get(r) || 0}));
    const g = gR.selectAll('g').data(regs, d => d.r).join(en => {
      const g = en.append('g').attr('class', 'rn').style('cursor', 'pointer');
      g.append('circle').attr('fill', css('--emb')).attr('fill-opacity', 0.35).attr('stroke', css('--ink')).attr('stroke-width', 0.8);
      g.append('text').attr('class', 'mlab').attr('text-anchor', 'middle');
      return g;
    }, up => up, ex => ex.remove())
      .attr('transform', d => `translate(${xy(d.r)})`).attr('opacity', d => !focus || d.r === focus || flows.some(f => f.a === d.r || f.b === d.r) ? 1 : 0.25)
      .on('mousemove', (ev, d) => showTip(ev, `<b>${esc(rname(d.r))}</b><br>${fmt(d.i)} people brought in<br>${fmt(d.o)} people sent on`))
      .on('mouseleave', hideTip).on('click', (ev, d) => { focus = focus === d.r ? null : d.r; draw(); region(); });
    g.select('circle').transition().duration(dur(500)).attr('r', d => Math.max(2.5, rad(d.i))).attr('stroke-width', d => d.r === focus ? 2.5 : 0.8);
    g.select('text').attr('y', d => -Math.max(2.5, rad(d.i)) - 3).text(d => d.r === focus || d.i + d.o > maxFlow * 0.8 ? rname(d.r) : '');
    $('#iyr').textContent = step === 'all' ? `${d3.min(list, v => v.yr)}–${d3.max(list, v => v.yr)}` : `${IA_STEPS[step][0]}–${IA_STEPS[step][1] - 1}`;
    $('#icnt').textContent = `${fmt(sum(sel, v => v.emb))} people on ${fmt(sel.length)} voyages${focus ? ' to or from ' + rname(focus) : ''}`;
    for (const b of el.querySelectorAll('.jumps .chip')) b.setAttribute('aria-pressed', String(b.dataset.i === String(step)));
    $('#itop').innerHTML = `<h3>Largest routes${focus ? ' for ' + esc(rname(focus)) : ''}, ${$('#iyr').textContent}</h3>` +
      barList(flows.slice(0, 10).map(f => ({label: `${rname(f.a)} → ${rname(f.b)}`, v: f.n})));
  }
  function region() {
    const box = $('#ireg');
    if (!focus) {
      const top = d3.rollups(drawable, g => sum(g, v => v.emb), v => v.lr).sort((a, b) => b[1] - a[1]).slice(0, 10);
      box.innerHTML = '<h3>Regions that received the most people</h3><p class="note">All years. Pick one, or click a circle on the map, to see only its routes.</p>' + barList(top.map(([r, n]) => ({label: rname(r), href: '#intra/' + r, v: n})));
      return;
    }
    const vin = list.filter(v => v.lr === focus), vout = list.filter(v => v.br === focus);
    const ports = (vs, k) => d3.rollups(vs, g => sum(g, v => v.emb), v => v[k]).sort((a, b) => b[1] - a[1]).slice(0, 5);
    box.innerHTML = `<h3>${esc(rname(focus))}</h3>
      <p>${fmt(sum(vin, v => v.emb))} people brought in on ${fmt(vin.length)} voyages; ${fmt(sum(vout, v => v.emb))} sent on, on ${fmt(vout.length)} voyages (all years).</p>
      ${vin.length ? `<h4>Ports landed at</h4>${barList(ports(vin, 'land').map(([p, n]) => ({label: pname(p), v: n})), {d: true})}` : ''}
      ${vout.length ? `<h4>Ports sent from</h4>${barList(ports(vout, 'buy').map(([p, n]) => ({label: pname(p), v: n})))}` : ''}
      <p><button type="button" class="chip" id="iclear">Show all regions</button></p>`;
    $('#iclear').onclick = () => { focus = null; draw(); region(); };
  }
  const stop = () => { clearInterval(timer); timer = 0; $('#iplay').textContent = '▶ Play'; $('#iplay').setAttribute('aria-pressed', 'false'); };
  $('#iplay').onclick = () => {
    if (timer) return stop();
    step = step === 'all' || step >= IA_STEPS.length - 1 ? 0 : step + 1; draw();
    $('#iplay').textContent = '❚❚ Pause'; $('#iplay').setAttribute('aria-pressed', 'true');
    timer = setInterval(() => { if (step >= IA_STEPS.length - 1) return stop(); step++; draw(); }, 1800);
  };
  for (const b of el.querySelectorAll('.jumps .chip')) b.onclick = () => { stop(); step = b.dataset.i === 'all' ? 'all' : +b.dataset.i; draw(); };
  $('#ireg').addEventListener('click', e => { const a = e.target.closest('a[href^="#intra/"]'); if (!a) return; e.preventDefault(); focus = +a.getAttribute('href').split('/')[1]; draw(); region(); history.replaceState(null, '', a.getAttribute('href')); });
  route.cleanup = stop;
  if (focus && !R[focus]) focus = null;
  draw(); region();

  /* ---------- charts and table ---------- */
  const rest = $('#irest');
  const keys = [30000, 40000, 20000, 50000, 80000], cols = ['--c1', '--c6', '--c3', '--c4', '--c8'].map(css);
  stackBars(fig(rest, 'People embarked on voyages within the Americas, by where they were landed', 'Five-year periods. Voyages with no known landing place are grouped as Other.'),
    byBin(list, 5, (vs, x) => Object.assign({x}, Object.fromEntries(keys.map(k => [IA_BROAD[k], sum(vs.filter(v => (R[v.lr]?.[1] || 80000) === k), v => v.emb)])))),
    keys.map(k => IA_BROAD[k]), cols, {desc: 'Stacked bars of people embarked on intra-American voyages by five-year period and destination'});
  rest.insertAdjacentHTML('beforeend', legend(keys.map((k, i) => [IA_BROAD[k], cols[i]])));

  const top = [...list].sort((a, b) => (b.emb || 0) - (a.emb || 0)).slice(0, 40);
  rest.insertAdjacentHTML('beforeend', `<h2>The largest recorded voyages</h2>
    <div class="tablewrap"><table><thead><tr><th>Year</th><th>Ship</th><th>Captain</th><th>From</th><th>To</th><th class="n">Embarked</th><th class="n">Landed</th></tr></thead><tbody>
    ${top.map((v, i) => `<tr${i >= 12 ? ' hidden class="more"' : ''}><td>${v.yr}</td><td>${v.ship ? esc(v.ship) : '<span class="note">unnamed</span>'}</td><td>${esc(v.cap || '')}</td>
      <td>${esc(pname(v.buy))}</td><td>${esc(pname(v.land))}</td>
      <td class="n">${v.embR != null ? fmt(v.embR) : `<i>${fmt(v.emb)}*</i>`}</td><td class="n">${v.disR != null ? fmt(v.disR) : `<i>${fmt(v.dis)}*</i>`}</td></tr>`).join('')}
    </tbody></table></div>
    <p><button type="button" id="iall">Show all ${top.length}</button></p>
    <p class="note">* Estimated by SlaveVoyages where the record gives no count. ${fmt(local.length)} voyages moved people within a single region (for example, between two Jamaican ports) and ${fmt(list.length - drawable.length - local.length)} lack a known start or end; they are counted in the totals but not drawn. This database is younger and less complete than the trans-Atlantic one, so these figures are a floor, not an estimate of the whole trade.</p>
    <p class="note">Source: <a href="https://www.slavevoyages.org/" target="_blank" rel="noopener">SlaveVoyages</a>, Intra-American Slave Trade Database, version 1.0, compiled by Alex Borucki and Gregory O’Malley.</p>`);
  $('#iall').onclick = e => { rest.querySelectorAll('tr.more').forEach(r => r.hidden = false); e.target.remove(); };
}
VIEWS.intra = intraView;
