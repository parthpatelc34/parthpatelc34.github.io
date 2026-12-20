/* ---------- charts (SVG, d3) ---------- */
const CAT = ['--cat1', '--u', '--c', '--cat2', '--cat3', '--cat4', '--cat5', '--cat6', '--sk', '--ex'];
const NATCOL = {USA: '--u', GBR: '--cat6', SUN: '--red', DEU: '--c', JPN: '--cat2', ITA: '--cat4', CHN: '--cat5', FRA: '--cat3', POL: '--sk', CAN: '--cat1', AUS: '--ex', IND: '--ai', YUG: '--neu'};
const natCol = (c, i) => `var(${NATCOL[c] || CAT[i % CAT.length]})`;
function chartTip(box) { let t = $('.tipb', box); if (!t) { t = document.createElement('div'); t.className = 'tipb'; t.hidden = true; box.append(t); } return t; }
function placeTip(tip, box, x, y, html) { tip.innerHTML = html; tip.hidden = false; const bw = box.clientWidth, tw = tip.offsetWidth; tip.style.left = Math.max(0, Math.min(bw - tw, x + 12)) + 'px'; tip.style.top = Math.max(0, y - 10) + 'px'; }

/* multi-series line chart. series: [{n, c, v:[...]}]; xs: labels (dates or years) */
function lineChart(box, xs, series, opt = {}) {
  box.classList.add('chartbox'); const W = box.clientWidth || 640, H = opt.h || 280, m = {t: 12, r: 14, b: 28, l: opt.ml || 52};
  const x = d3.scalePoint().domain(d3.range(xs.length)).range([m.l, W - m.r]);
  const ymax = opt.ymax || d3.max(series, s => d3.max(s.v, v => v ?? 0)) || 1;
  const y = d3.scaleLinear().domain([0, ymax]).nice().range([H - m.b, m.t]);
  const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).style('height', H + 'px').attr('role', 'img').attr('aria-label', opt.label || 'Chart');
  svg.append('g').selectAll('line').data(y.ticks(5)).join('line').attr('class', 'gl').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y).attr('y2', y);
  svg.append('g').selectAll('text').data(y.ticks(5)).join('text').attr('x', m.l - 6).attr('y', d => y(d) + 4).attr('text-anchor', 'end').text(opt.yf || d3.format('~s'));
  const every = opt.every ?? Math.ceil(xs.length / Math.max(2, Math.floor(W / 70)));
  svg.append('g').selectAll('text').data(xs.map((v, i) => [v, i]).filter(([, i]) => i % every === 0)).join('text').attr('x', d => x(d[1])).attr('y', H - 8).attr('text-anchor', 'middle').text(d => opt.xf ? opt.xf(d[0]) : d[0]);
  const line = d3.line().defined(v => v != null).x((v, i) => x(i)).y(v => y(v));
  for (const s of series) {
    if (opt.area) svg.append('path').attr('d', d3.area().defined(v => v != null).x((v, i) => x(i)).y0(y(0)).y1(v => y(v))(s.v)).attr('fill', s.c).attr('opacity', .18);
    svg.append('path').attr('d', line(s.v)).attr('fill', 'none').attr('stroke', s.c).attr('stroke-width', 2.2);
    if (xs.length < 12) svg.append('g').selectAll('circle').data(s.v.map((v, i) => [v, i]).filter(d => d[0] != null)).join('circle').attr('cx', d => x(d[1])).attr('cy', d => y(d[0])).attr('r', 3.5).attr('fill', s.c);
  }
  if (opt.marks) for (const [i, t] of opt.marks) { svg.append('line').attr('x1', x(i)).attr('x2', x(i)).attr('y1', m.t).attr('y2', H - m.b).attr('stroke', 'var(--mute)').attr('stroke-dasharray', '3 3'); svg.append('text').attr('x', x(i) + 4).attr('y', m.t + 10).text(t); }
  const hv = svg.append('line').attr('y1', m.t).attr('y2', H - m.b).attr('stroke', 'var(--ink)').attr('opacity', 0);
  const tip = chartTip(box);
  svg.on('pointermove', ev => { const [px] = d3.pointer(ev); const i = Math.max(0, Math.min(xs.length - 1, Math.round((px - m.l) / Math.max(1, x.step())))); hv.attr('x1', x(i)).attr('x2', x(i)).attr('opacity', .3);
    placeTip(tip, box, x(i) * box.clientWidth / W, 10, `<b>${esc(opt.xf ? opt.xf(xs[i], 1) : xs[i])}</b>` + series.map(s => `<br><i class="dot" style="background:${s.c}"></i>${esc(s.n)}: ${s.v[i] == null ? '—' : (opt.tf || fmt)(s.v[i])}`).join('')); })
    .on('pointerleave', () => { tip.hidden = true; hv.attr('opacity', 0); });
  if (opt.click) svg.style('cursor', 'pointer').on('click', ev => { const [px] = d3.pointer(ev); opt.click(Math.max(0, Math.min(xs.length - 1, Math.round((px - m.l) / Math.max(1, x.step()))))); });
  return svg;
}
/* stacked/grouped column chart. keys: [{k, n, c}], rows: [{x, [k]:v}] */
function colChart(box, rows, keys, opt = {}) {
  box.classList.add('chartbox'); const W = box.clientWidth || 640, H = opt.h || 260, m = {t: 12, r: 10, b: 28, l: opt.ml || 48};
  const x = d3.scaleBand().domain(rows.map((r, i) => i)).range([m.l, W - m.r]).padding(opt.pad ?? .18);
  const tot = r => keys.reduce((s, k) => s + (+r[k.k] || 0), 0);
  const y = d3.scaleLinear().domain([0, opt.ymax || d3.max(rows, opt.group ? r => d3.max(keys, k => +r[k.k] || 0) : tot) || 1]).nice().range([H - m.b, m.t]);
  const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).style('height', H + 'px').attr('role', 'img').attr('aria-label', opt.label || 'Chart');
  svg.append('g').selectAll('line').data(y.ticks(5)).join('line').attr('class', 'gl').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y).attr('y2', y);
  svg.append('g').selectAll('text').data(y.ticks(5)).join('text').attr('x', m.l - 6).attr('y', d => y(d) + 4).attr('text-anchor', 'end').text(opt.yf || d3.format('~s'));
  const every = opt.every ?? Math.ceil(rows.length / Math.max(2, Math.floor(W / 56)));
  svg.append('g').selectAll('text').data(rows.map((r, i) => [r.x, i]).filter(([, i]) => i % every === 0)).join('text').attr('x', d => x(d[1]) + x.bandwidth() / 2).attr('y', H - 8).attr('text-anchor', 'middle').text(d => opt.xf ? opt.xf(d[0]) : d[0]);
  const g = svg.append('g');
  rows.forEach((r, i) => { let acc = 0; const bw = opt.group ? x.bandwidth() / keys.length : x.bandwidth();
    keys.forEach((k, j) => { const v = +r[k.k] || 0; if (!v) return; const y0 = opt.group ? 0 : acc; acc += v;
      g.append('rect').attr('x', x(i) + (opt.group ? j * bw : 0)).attr('width', Math.max(1, bw - (opt.group ? 1 : 0))).attr('y', y(y0 + v)).attr('height', Math.max(0, y(y0) - y(y0 + v))).attr('fill', k.c); }); });
  const tip = chartTip(box);
  svg.on('pointermove', ev => { const [px] = d3.pointer(ev); const i = Math.floor((px - m.l) / x.step()); const r = rows[i]; if (!r) { tip.hidden = true; return; }
    placeTip(tip, box, (x(i) + x.bandwidth()) * box.clientWidth / W, 10, `<b>${esc(opt.xf ? opt.xf(r.x, 1) : r.x)}</b>` + keys.map(k => `<br><i class="dot" style="background:${k.c}"></i>${esc(k.n)}: ${(opt.tf || fmt)(r[k.k] ?? null)}`).join('') + (keys.length > 1 && !opt.group ? `<br><b>Total: ${(opt.tf || fmt)(tot(r))}</b>` : '')); })
    .on('pointerleave', () => tip.hidden = true);
  if (opt.click) svg.style('cursor', 'pointer').on('click', ev => { const [px] = d3.pointer(ev); const i = Math.floor((px - m.l) / x.step()); if (rows[i]) opt.click(rows[i], i); });
  return svg;
}
const legend = keys => `<div class="leg">${keys.map(k => `<span><i style="background:${k.c}"></i>${esc(k.n)}</span>`).join('')}</div>`;
/* small world/area locator map for detail pages (svg) */
function miniMap(box, pts, opt = {}) {
  if (!D.world) return;
  const W = box.clientWidth || 360, H = opt.h || Math.round(W * .62);
  const land = D.landF ??= topojson.feature(D.world, D.world.objects.countries);
  const valid = pts.filter(p => p.la != null);
  const pad = opt.pad ?? 6;
  // centre longitude, so that maps across the date line stay in one piece
  const ref = opt.box ? (opt.box[0] + opt.box[2]) / 2 : valid.length ? valid[0].lo : 0;
  const adj = lo => { let d = lo - ref; while (d > 180) d -= 360; while (d < -180) d += 360; return d; };
  let fc;
  if (opt.box) { const [w, s, e, n] = opt.box; const hw = (e - w) / 2; fc = {type: 'Feature', geometry: {type: 'MultiPoint', coordinates: [[-hw, s], [hw, n], [-hw, n], [hw, s]]}}; }
  else { const lo = d3.extent(valid, p => adj(p.lo)), la = d3.extent(valid, p => p.la); const sp = Math.max(pad, (lo[1] - lo[0]) * .25, (la[1] - la[0]) * .25);
    fc = {type: 'Feature', geometry: {type: 'MultiPoint', coordinates: [[lo[0] - sp, Math.max(-80, la[0] - sp * .7)], [lo[1] + sp, Math.min(84, la[1] + sp * .7)]]}}; }
  const proj = d3.geoMercator().rotate([-ref, 0]); proj.fitExtent([[4, 4], [W - 4, H - 4]], {type: 'Feature', geometry: {type: 'MultiPoint', coordinates: fc.geometry.coordinates.map(([x, y]) => [x + ref, y])}}); const path = d3.geoPath(proj);
  const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('class', 'mini').style('width', '100%').style('height', 'auto').style('background', 'var(--sea)').style('border-radius', '6px').style('border', '1px solid var(--line)');
  svg.append('path').attr('d', path(land)).attr('fill', 'var(--land)').attr('stroke', 'var(--line)').attr('stroke-width', .6);
  if (opt.line && valid.length > 1) svg.append('path').attr('d', d3.line()(valid.map(p => proj([p.lo, p.la])))).attr('fill', 'none').attr('stroke', 'var(--hl)').attr('stroke-width', 2).attr('opacity', .8);
  svg.append('g').selectAll('circle').data(valid).join('circle').attr('cx', p => proj([p.lo, p.la])[0]).attr('cy', p => proj([p.lo, p.la])[1]).attr('r', p => p.r || 5).attr('fill', p => p.c || 'var(--red)').attr('stroke', 'var(--bg)').attr('stroke-width', 1.2).style('cursor', p => p.h ? 'pointer' : null).on('click', (e, p) => p.h && (location.hash = p.h)).append('title').text(p => p.n || '');
  if (opt.labels) svg.append('g').selectAll('text').data(valid.filter(p => p.lab)).join('text').attr('x', p => proj([p.lo, p.la])[0] + 7).attr('y', p => proj([p.lo, p.la])[1] + 4).text(p => p.lab).attr('font', '600 11px Libre Franklin,sans-serif').attr('fill', 'var(--ink)').attr('paint-order', 'stroke').attr('stroke', 'var(--bg)').attr('stroke-width', 3);
  return svg;
}
