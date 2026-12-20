/* front lines over time (data/fronts.json) and orders of battle (data/oob.json) */
const FTH = {E: 'Eastern Front', W: 'Western Front', M: 'Mediterranean', C: 'China', B: 'Burma', P: 'Pacific perimeter'};
async function loadFronts() {
  if (D.FR) return D.FR; const j = await getJSON('data/fronts.json').catch(() => ({lines: []}));
  const by = {}; for (const l of j.lines) { l.t = d2t(l.d); if (l.t != null) (by[l.k] ??= []).push(l); }
  for (const k in by) by[k].sort((a, b) => a.t - b.t); D.FR = {by, src: j.src, note: j.note}; return D.FR;
}
/* polylines at day index t: [{k, th, pts}] — interpolated between frames of equal length, else nearest earlier; a line ends 20 days after its last frame */
function frontsAt(t) {
  const out = []; if (!D.FR) return out;
  for (const [k, L] of Object.entries(D.FR.by)) {
    if (t < L[0].t || t > L[L.length - 1].t + 20) continue;
    const i = Math.max(0, d3.bisector(l => l.t).right(L, t) - 1), A = L[i], B = L[i + 1];
    let pts = A.pts;
    if (B && B.pts.length === A.pts.length && B.t > A.t) { const f = (t - A.t) / (B.t - A.t); pts = A.pts.map((p, j) => [p[0] + (B.pts[j][0] - p[0]) * f, p[1] + (B.pts[j][1] - p[1]) * f]); }
    out.push({k, th: A.th, pts});
  }
  return out;
}
/* draw into a d3 <g> selection with a d3 projection (or any [lo,la] => [x,y] function) */
function drawFronts(g, proj, t) {
  const P = typeof proj === 'function' ? proj : p => proj(p);
  const line = pts => { let s = ''; for (const p of pts) { const xy = P(p); if (!xy) continue; s += (s ? 'L' : 'M') + xy[0].toFixed(1) + ',' + xy[1].toFixed(1); } return s; };
  g.selectAll('path.frontline').data(frontsAt(t), d => d.k).join('path').attr('class', 'frontline').attr('d', d => line(d.pts))
    .attr('fill', 'none').attr('stroke', '#8b3a1e').attr('stroke-width', 2.2).attr('stroke-dasharray', '6 4').attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round').attr('opacity', .9)
    .attr('vector-effect', 'non-scaling-stroke').selectAll('title').data(d => [d]).join('title').text(d => FTH[d.th] || d.th);
}
/* same for a canvas 2d context; P = (lo, la) => [x, y] (e.g. map.js's this.P) */
function drawFrontsCanvas(c, P, t) {
  c.save(); c.strokeStyle = '#8b3a1e'; c.lineWidth = 2.4; c.lineJoin = c.lineCap = 'round'; c.setLineDash([7, 4]); c.globalAlpha = .9;
  for (const f of frontsAt(t)) { c.beginPath(); f.pts.forEach(([lo, la], i) => { const [x, y] = P(lo, la); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); }
  c.restore();
}

VIEWS.fronts = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading front lines…</p>';
  const FR = await loadFronts(); const all = Object.values(FR.by).flat(); if (!all.length) return VIEWS.notfound(M);
  const t0 = d2t('1937-07-07'), t1 = d2t('1945-09-02'); let t = d2t(arg) ?? d2t('1942-11-18'); t = Math.max(t0, Math.min(t1, t));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Front lines</p><h2>Where the fighting was, week by week</h2><p>The front lines in Europe, North Africa, China, Burma and the Pacific from 1937 to 1945. Press Play to watch them move, or drag the slider to any date. Lines are drawn by hand from campaign atlases and are only approximate: between key dates they slide smoothly, while the real fronts moved in jumps.</p></div></section>
  <section class="band"><div class="wrap"><div class="tacbar"><button id="fplay">Play</button><input id="fsl" type="range" min="${t0}" max="${t1}" step="1" value="${t}" aria-label="Date"><b id="fdate"></b></div>
  <div id="fmap" class="mt-m" style="border:1px solid var(--line);border-radius:6px;overflow:hidden"></div>
  <p class="note" id="fnow"></p><p class="note">Dashed lines mark the front between the two sides; in China and the Pacific they show the edge of Japanese-held territory. Hover over a line to see which front it is.</p>${cites(FR.src || [])}</div></section>`;
  const box = $('#fmap'), W = box.clientWidth || 900, H = Math.round(W * .5);
  const proj = d3.geoNaturalEarth1().rotate([-75, 0]).fitExtent([[0, 0], [W, H]], {type: 'MultiPoint', coordinates: [[-12, -14], [180, 72], [-12, 72], [180, -14], [80, 74]]});
  const land = D.landF ??= topojson.feature(D.world, D.world.objects.countries);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="display:block;width:100%;height:auto;background:var(--sea);cursor:grab"><g id="fz"><path d="${d3.geoPath(proj)(land)}" fill="var(--land)" stroke="var(--line)" stroke-width=".5" vector-effect="non-scaling-stroke"/><g id="flines"></g></g></svg>`;
  const svg = d3.select(box).select('svg'), g = svg.select('#flines');
  svg.call(d3.zoom().scaleExtent([1, 12]).on('zoom', ev => svg.select('#fz').attr('transform', ev.transform)));
  const draw = v => { t = +v; drawFronts(g, proj, t); $('#fdate').textContent = dstr(t); const on = [...new Set(frontsAt(t).map(f => FTH[f.th]))]; $('#fnow').textContent = on.length ? 'Showing: ' + on.join(', ') + '.' : 'No land front at this date in the areas covered.'; };
  const sl = $('#fsl'); sl.oninput = () => draw(sl.value); draw(t);
  let timer = null; const stopP = () => { clearInterval(timer); timer = null; const b = $('#fplay'); if (b) b.textContent = 'Play'; };
  $('#fplay').onclick = () => { if (timer) return stopP(); if (+sl.value >= t1) sl.value = t0; $('#fplay').textContent = 'Pause'; timer = setInterval(() => { if (!$('#fsl')) return stopP(); const v = Math.min(t1, +sl.value + 4); sl.value = v; draw(v); if (v >= t1) stopP(); }, 40); };
  VIEWS.fronts.update = a => { const v = d2t(a); if (v != null) { sl.value = v; draw(v); } };
};

/* order of battle as nested HTML for battle pages ('' when none) */
async function oobHTML(id) {
  const O = D.OOB ??= await getJSON('data/oob.json').catch(() => ({})); const b = O[id]; if (!b) return '';
  await Promise.all([loadUnits().catch(() => 0), loadPeople().catch(() => 0)]);
  const PN = D.PN ??= Object.fromEntries((D.P || []).map(p => [p.n, p.id]));
  const who = n => n ? n.split(/\s*\/\s*|, later /).map(x => PN[x] ? `<a href="#person/${PN[x]}">${esc(x)}</a>` : esc(x)).join(' / ') : '';
  const row = (u, us) => { const kids = us.filter(c => c.parent === u.id);
    const nm = u.uq && D.UI?.[u.uq] ? uLink(u.uq, u.n) : esc(u.n);
    return `<li>${nm} <span class="note">${esc(u.kind)}${u.cmd ? ' · ' + who(u.cmd) : ''}${u.str ? ' · ' + esc(u.str) : ''}${u.fid ? ` · <a href="#force/${esc(u.fid)}">movements</a>` : ''}</span>${kids.length ? `<ul>${kids.map(c => row(c, us)).join('')}</ul>` : ''}</li>`; };
  return `<div class="two oob">${b.sides.map(s => `<div><h4>${SDOT(s.side)} ${esc(s.name)}</h4><p>Commander: ${who(s.cmdr)}<br>Strength: ${esc(s.str)}</p><ul>${s.units.filter(u => !u.parent).map(u => row(u, s.units)).join('')}</ul></div>`).join('')}</div>${cites([b.src])}`;
}
