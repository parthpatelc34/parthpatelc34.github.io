/* losses.js: the Losses view, in the style of civilwar_v4design's Statistics tab (stats.css cards, D3 charts with
   tooltips, keyboard-focusable marks and drill-down lists). Everything is computed from data/engagements.json:
   the rows (ev), the book's printed yearly totals (totals) and its summary table on p. 130 (summ). */
(() => {
  const CW = window.CW; if (!CW) return;
  const C = i => `var(--st-${i})`;
  const LSER = [['Killed', 2], ['Wounded', 5], ['Captured', 7], ['Missing', 8], ['Deserted', 4]];
  const GSER = [['Battles & sieges', 2], ['Skirmishes & raids', 5], ['Captures & bombardments', 7], ['Naval actions', 1]];
  const RSER = [['American success', 1], ['Enemy success', 6], ['Inconclusive', 8]];
  let U, esc, nf, tip = null, drill = null;

  function showTip(ev, html) {
    tip.innerHTML = html; tip.style.display = 'block';
    let x, y;
    if (ev.clientX != null && ev.type !== 'focus') { x = ev.clientX; y = ev.clientY; } else { const r = ev.target.getBoundingClientRect(); x = r.right; y = r.top; }
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.min(innerWidth - w - 6, x + 12) + 'px'; tip.style.top = Math.max(4, y - h - 8) + 'px';
  }
  const hideTip = () => { tip.style.display = 'none'; };
  function wire(sel, label, onPick) {
    sel.attr('class', 'st-mark').attr('tabindex', 0).attr('role', 'button')
      .attr('aria-label', d => label(d).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim())
      .on('mousemove focus', (ev, d) => showTip(ev, label(d))).on('mouseleave blur', hideTip)
      .on('click', function (ev, d) { pick(this, d, onPick); })
      .on('keydown', function (ev, d) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(this, d, onPick); } });
  }
  function pick(node, d, fn) { d3.selectAll('#v-losses .st-sel').classed('st-sel', false); d3.select(node).classed('st-sel', true); if (fn) fn(d); }
  function card(parent, id, title, sub, keys, wide) {
    const el = document.createElement('section'); el.className = 'st-card' + (wide ? ' st-wide' : ''); el.id = id;
    el.innerHTML = `<h3 id="${id}-t">${title}</h3><p class="st-sub">${sub}</p>` + (keys ? `<div class="st-legend" aria-hidden="true">${keys.map(k => `<span><i style="background:${C(k[1])}"></i>${esc(k[0])}</span>`).join('')}</div>` : '');
    parent.appendChild(el); return el;
  }
  function svgIn(el, w, h, title, desc) {
    const id = el.id, svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'group').attr('aria-labelledby', `${id}-t ${id}-d`);
    svg.append('title').text(title); svg.append('desc').attr('id', `${id}-d`).text(desc); return svg;
  }
  function plotW(el, fb, min = 260) { const cs = getComputedStyle(el), w = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); return Math.max(min, Math.round(w > 0 ? w : fb)); }
  function measure(svg, strs, cls) { const t = svg.append('text').attr('class', cls).attr('visibility', 'hidden'); let mx = 0; strs.forEach(s => { t.text(s); mx = Math.max(mx, t.node().getComputedTextLength()); }); t.remove(); return Math.ceil(mx); }
  const clip = (s, n) => s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s;
  function grid(svg, scale, ticks, o) {
    const g = svg.append('g').attr('class', 'st-grid-l').attr('aria-hidden', 'true');
    ticks.forEach(t => { const p = Math.round(scale(t)) + .5;
      if (o.vertical) { g.append('line').attr('x1', p).attr('x2', p).attr('y1', o.y0).attr('y2', o.y1).attr('class', t === 0 ? 'st-base' : null); g.append('text').attr('class', 'st-tick').attr('x', p).attr('y', o.y1 + 16).attr('text-anchor', t === 0 ? 'start' : 'middle').text(o.fmt(t)); }
      else { g.append('line').attr('x1', o.x0).attr('x2', o.x1).attr('y1', p).attr('y2', p).attr('class', t === 0 ? 'st-base' : null); g.append('text').attr('class', 'st-tick').attr('x', o.x1 + 6).attr('y', p + 4).attr('text-anchor', 'start').text(o.fmt(t)); } });
  }
  const tickFmt = v => v === 0 ? '0' : Math.abs(v) >= 1000 ? d3.format('~s')(v).replace('k', 'K') : nf(v);
  /* horizontal stacked bars: rows [{label, vals, evs}] */
  function hbars(el, rows, series, o) {
    const W = plotW(el, 520), RH = 22, BH = 14, top = 2, bot = 26, gap = 12, H = top + bot + rows.length * RH;
    const svg = svgIn(el, W, H, o.title, o.desc), tot = d => d3.sum(d.vals), labs = rows.map(r => clip(r.label, 30));
    const ml = Math.min(Math.round(W * .42), measure(svg, labs, 'st-lab') + gap), mr = measure(svg, rows.map(r => nf(tot(r))), 'st-val') + 8;
    const x = d3.scaleLinear().domain([0, d3.max(rows, tot) || 1]).nice(5).range([ml, W - mr]), y = i => top + i * RH + (RH - BH) / 2;
    grid(svg, x, x.ticks(5), { vertical: true, y0: top, y1: H - bot, fmt: tickFmt });
    const lg = svg.append('g').attr('aria-hidden', 'true');
    rows.forEach((r, i) => { lg.append('text').attr('class', 'st-lab').attr('x', ml - gap).attr('y', y(i) + BH / 2 + 4.5).attr('text-anchor', 'end').text(labs[i]); lg.append('text').attr('class', 'st-val').attr('x', x(tot(r)) + 6).attr('y', y(i) + BH / 2 + 4).text(nf(tot(r))); });
    const segs = []; rows.forEach((r, ri) => { let x0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, ri, i, x0, v }); x0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect').attr('x', d => x(d.x0)).attr('width', d => Math.max(1, x(d.x0 + d.v) - x(d.x0))).attr('y', d => y(d.ri)).attr('height', BH).attr('rx', 2).style('fill', d => C(series[d.i][1])),
      d => `<b>${esc(d.r.label)}</b><br>${esc(series[d.i][0])}: ${nf(d.v)}<br>${esc(o.totLabel || 'Total')}: ${nf(tot(d.r))}`, o.onPick);
  }
  /* vertical stacked bars over ordered keys (years or months): rows [{key, label, vals}] */
  function vbars(el, rows, series, o) {
    const W = plotW(el, 520), H = o.h || (W < 480 ? 200 : 240), svg = svgIn(el, W, H, o.title, o.desc);
    const y = d3.scaleLinear().domain([0, d3.max(rows, r => d3.sum(r.vals)) || 1]).nice(4);
    const mr = measure(svg, y.ticks(4).map(tickFmt), 'st-tick') + 10, m = { l: 0, r: mr, t: 8, b: 24 };
    y.range([H - m.b, m.t]);
    const x = d3.scaleBand().domain(rows.map(r => r.key)).range([m.l, W - m.r]).paddingInner(o.pad ?? 0.22).paddingOuter(0.1);
    grid(svg, y, y.ticks(4), { x0: m.l, x1: W - m.r, fmt: tickFmt });
    const xg = svg.append('g').attr('aria-hidden', 'true');
    rows.forEach((r, i) => { const lab = o.tick ? o.tick(r, i) : r.label; if (!lab) return; const px = Math.round(x(r.key) - x.step() * x.paddingInner() / 2) + .5;
      if (o.tickLine) xg.append('line').attr('class', 'st-ytick').attr('x1', px).attr('x2', px).attr('y1', H - m.b).attr('y2', H - m.b + 5);
      xg.append('text').attr('class', 'st-tick').attr('x', o.tickLine ? px + 4 : x(r.key) + x.bandwidth() / 2).attr('text-anchor', o.tickLine ? 'start' : 'middle').attr('y', H - m.b + 16).text(lab); });
    const segs = []; rows.forEach(r => { let y0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, i, y0, v }); y0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect').attr('x', d => x(d.r.key)).attr('width', x.bandwidth()).attr('y', d => y(d.y0 + d.v)).attr('height', d => Math.max(1, y(d.y0) - y(d.y0 + d.v))).style('fill', d => C(series[d.i][1])),
      d => `<b>${esc(d.r.label)}</b><br>${esc(series[d.i][0])}: ${nf(d.v)}<br>${esc(o.totLabel || 'All')}: ${nf(d3.sum(d.r.vals))}`, o.onPick);
  }
  /* drill-down list: the engagements behind a bar, on the shared table component */
  function openDrill(title, note, evs) {
    drill.innerHTML = `<section class="st-card st-drill" aria-live="polite"><button class="st-close" type="button" aria-label="Close list">Close</button><h3>${esc(title)}</h3><p class="st-sub">${note}</p><div class="st-dt"></div></section>`;
    drill.querySelector('.st-close').onclick = () => { drill.innerHTML = ''; d3.selectAll('#v-losses .st-sel').classed('st-sel', false); };
    const box = drill.querySelector('.st-dt');
    if (CW.table) CW.table.mount(box, { id: 'drill', compact: true, paged: true, pageSize: 25, url: false, noun: ['engagement', 'engagements'], rows: evs.slice().sort((a, b) => b.loss - a.loss || a.s.localeCompare(b.s)), defaultSort: '-loss',
      columns: [{ key: 'date', label: 'Date', align: 'date', width: '130px', value: r => r.s, render: r => esc(U.printed(r)) },
        { key: 'name', label: 'Engagement', primary: true, value: r => r.nm, render: r => `<a href="#event/${encodeURIComponent(r.id)}" data-dt="event" data-id="${esc(r.id)}">${esc(r.nm)}</a>` },
        { key: 'type', label: 'Type', width: '120px', value: r => U.types[r.ty] || '' },
        { key: 'loss', label: 'American losses', align: 'num', width: '140px', value: r => r.loss || null }],
      onRow: r => CW.openDetail('event', r.id) });
    drill.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  /* ---------- the charts ---------- */
  const EV = () => CW.data.ev();
  const lossVals = e => [e.k || 0, e.w || 0, e.c || 0, e.m || 0, e.d || 0];
  const sumVals = evs => evs.reduce((t, e) => { lossVals(e).forEach((v, i) => t[i] += v); return t; }, [0, 0, 0, 0, 0]);
  function chartYear(grid) {
    const ys = [...new Set(EV().map(e => e.y).filter(Boolean))].sort();
    const rows = ys.map(y => { const evs = EV().filter(e => e.y === y); return { key: String(y), label: String(y), vals: sumVals(evs), evs }; });
    const el = card(grid, 'st-c-year', 'American losses by year', 'Killed, wounded, captured, missing and deserted in the military and naval engagements of each year, summed from the rows. Click a bar for its engagements.', LSER);
    if (!rows.length) { el.insertAdjacentHTML('beforeend', '<p class="st-note">No engagements loaded.</p>'); return; }
    vbars(el, rows, LSER, { title: 'American losses per year, stacked by kind', desc: `Yearly stacked bars, ${ys[0]} to ${ys[ys.length - 1]}.`, pad: 0.3,
      onPick: d => openDrill(`Engagements of ${d.r.label}`, `${nf(d3.sum(d.r.vals))} American losses (${LSER.map((s, i) => `${s[0].toLowerCase()} ${nf(d.r.vals[i])}`).join(', ')}). Sorted by losses.`, d.r.evs) });
  }
  function chartMonth(grid) {
    const by = new Map();
    EV().forEach(e => { if (!e.s) return; const k = e.s.slice(0, 7); let r = by.get(k); if (!r) by.set(k, r = { key: k, vals: [0, 0, 0, 0], evs: [] }); r.vals[e.g]++; r.evs.push(e); });
    const ks = [...by.keys()].sort(); if (!ks.length) return;
    const p = k => { const [y, m] = k.split('-').map(Number); return y * 12 + m - 1; }, rows = [];
    for (let i = p(ks[0]); i <= p(ks[ks.length - 1]); i++) { const k = `${Math.floor(i / 12)}-${String(i % 12 + 1).padStart(2, '0')}`; const r = by.get(k) || { key: k, vals: [0, 0, 0, 0], evs: [] }; r.label = d3.timeFormat('%b %Y')(d3.timeParse('%Y-%m')(k)); rows.push(r); }
    const el = card(grid, 'st-c-month', 'Engagements per month by type', 'Number of engagements beginning in each month (vague dates count in their first month). Click a segment for its engagements.', GSER);
    vbars(el, rows, GSER, { title: 'Engagements per month, stacked by type', desc: `Monthly stacked bars, ${ks[0]} to ${ks[ks.length - 1]}.`, tickLine: true, totLabel: 'All engagements',
      tick: (r, i) => r.key.endsWith('-01') || i === 0 ? r.key.slice(0, 4) : '',
      onPick: d => openDrill(`${GSER[d.i][0]}, ${d.r.label}`, `${nf(d.v)} of ${nf(d3.sum(d.r.vals))} engagements that month.`, d.r.evs.filter(e => e.g === d.i)) });
  }
  function chartRegions(grid) {
    const by = new Map(); EV().forEach(e => { if (!e.st) return; let r = by.get(e.st); if (!r) by.set(e.st, r = { code: e.st, evs: [] }); r.evs.push(e); });
    const rows = [...by.values()].map(r => { const v = sumVals(r.evs); return { label: U.reg(r.code), vals: [v[0], v[1], v[2], v[3] + v[4]], evs: r.evs }; }).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals)).slice(0, 18);
    const ser = [['Killed', 2], ['Wounded', 5], ['Captured', 7], ['Missing or deserted', 8]];
    const el = card(grid, 'st-c-reg', 'American losses by state or region', 'The 18 states and regions with the most American losses. Click a bar for its engagements.', ser);
    if (rows.length) hbars(el, rows, ser, { title: 'American losses by state or region', desc: 'Horizontal stacked bars.', totLabel: 'All losses', onPick: d => openDrill(d.r.label, `${nf(d.r.evs.length)} engagements; ${nf(d3.sum(d.r.vals))} American losses.`, d.r.evs) });
  }
  function chartTypes(grid) {
    const by = new Map(); EV().forEach(e => { const k = e.ty || 'other'; let r = by.get(k); if (!r) by.set(k, r = { ty: k, evs: [] }); r.evs.push(e); });
    const rows = [...by.values()].map(r => ({ label: U.types[r.ty] || r.ty, vals: ['A', 'B', 'I'].map(o => r.evs.filter(e => (e.out || 'I') === o).length), evs: r.evs })).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals));
    const el = card(grid, 'st-c-type', 'Engagements by type and result', 'How many engagements of each type, and how they ended for the Americans, as classified from each description. Click a segment for its engagements.', RSER);
    if (rows.length) hbars(el, rows, RSER, { title: 'Engagements by type and result', desc: 'Horizontal stacked bars.', totLabel: 'Engagements', onPick: d => openDrill(`${d.r.label}: ${RSER[d.i][0].toLowerCase()}`, `${nf(d.v)} of ${nf(d3.sum(d.r.vals))} engagements of this type.`, d.r.evs.filter(e => (e.out || 'I') === ['A', 'B', 'I'][d.i])) });
  }
  /* the book's printed totals against the sums of the rows */
  function totalsTable(grid) {
    const summ = CW.data.summ(), totals = CW.data.totals();
    const el = card(grid, 'st-c-tot', 'The book’s totals and the rows', 'The summary table on p. 130 of the book (or, where it is missing, the “Totals for the year” printed after each year) beside the sums of the individual engagement rows on this site. A row whose sums differ from the printed figure is marked.', null, true);
    const rowsFor = (y, sec) => EV().filter(e => (y == null || e.y === y) && (!sec || (sec === 'n' ? e.sec === 'n' : e.sec !== 'n')));
    const lines = [];
    if (summ.length) {
      let y = null;
      summ.forEach(r => { if (r.y) y = +r.y; const t = String(r.t || ''); const sec = /naval/i.test(t) ? 'n' : /military/i.test(t) ? 'm' : null; const n = +(t.match(/(\d[\d,]*)\s+(military|naval)/i) || [])[1]?.replace(/,/g, '') || null;
        const est = /estimate|probable/i.test(t), grand = /grand total/i.test(t), totl = /^totals?/i.test(t);
        const yy = totl || grand || est ? null : y;
        lines.push({ y: yy, label: t, sec: grand ? null : sec, book: r.v || [], n, est, cmp: !est }); });
    } else totals.forEach(r => lines.push({ y: r.y, label: `Totals for ${r.y}, ${r.sec === 'n' ? 'naval' : 'military'} engagements`, sec: r.sec, book: r.v || [], n: null, cmp: true }));
    if (!lines.length) { el.insertAdjacentHTML('beforeend', '<p class="st-note">The book’s totals are not in the data yet.</p>'); return; }
    let ok = 0, bad = 0;
    const body = lines.map(l => {
      if (!l.cmp) return `<tr class="rw-est-row"><td></td><td>${esc(l.label)}</td><td class="n">—</td>${[0, 1, 2, 3, 4].map(i => `<td class="n">${l.book[i] != null ? nf(l.book[i]) : ''}</td>`).join('')}<td><span class="dt-note">estimate</span></td></tr>`;
      const evs = rowsFor(l.y, l.sec), s = sumVals(evs);
      const same = [0, 1, 2, 3, 4].every(i => (l.book[i] || 0) === s[i]) && (l.n == null || l.n === evs.length);
      same ? ok++ : bad++;
      const cell = (b, v) => (b || 0) === v ? `<td class="n">${b != null ? nf(b) : (v ? nf(v) : '')}</td>` : `<td class="n rw-diff" title="Sum of the rows: ${nf(v)}">${b != null ? nf(b) : '—'}<small>rows ${nf(v)}</small></td>`;
      return `<tr${same ? '' : ' class="rw-bad"'}><td>${l.y || ''}</td><td>${esc(l.label)}</td>${l.n != null && l.n !== evs.length ? `<td class="n rw-diff">${nf(l.n)}<small>rows ${nf(evs.length)}</small></td>` : `<td class="n">${nf(evs.length)}</td>`}${[0, 1, 2, 3, 4].map(i => cell(l.book[i], s[i])).join('')}<td>${same ? '<span class="rw-ok" title="Rows match the printed figures">Match</span>' : '<span class="rw-no">Differs</span>'}</td></tr>`;
    }).join('');
    el.insertAdjacentHTML('beforeend', `<p class="st-note rw-sum">${ok} of ${ok + bad} printed lines match the sums of the rows${bad ? `; ${bad} differ (hover a marked figure for the rows’ sum)` : ''}.</p><div class="dt-tw"><table class="dt-t rw-tot"><thead><tr><th>Year</th><th>Line as printed</th><th class="n">Engagements</th>${['Killed', 'Wounded', 'Captured', 'Missing', 'Deserted'].map(h => `<th class="n">${h}</th>`).join('')}<th></th></tr></thead><tbody>${body}</tbody></table></div><p class="st-note">Book p. ${U.cite([130], 1)}. Peckham counts American losses only, and calls his figures the “ascertainable minimum”.</p>`);
  }

  CW.registerTab('losses', 'Losses', (el, cw) => {
    U = cw.util; esc = U.esc; nf = U.nf;
    if (!tip) { tip = document.createElement('div'); tip.className = 'st-tip'; tip.setAttribute('role', 'tooltip'); document.body.appendChild(tip); }
    el.innerHTML = `<h2>Losses</h2><p class="st-note">American killed, wounded, captured, missing and deserted, from the engagement rows of <i>The Toll of Independence</i> and the book’s own totals. Bars are keyboard-focusable (Tab, then Enter) and list the engagements behind them.</p>
      <div class="st-stack"><div id="st-drill"></div><div class="st-grid"></div></div>`;
    drill = el.querySelector('#st-drill');
    const grid = el.querySelector('.st-grid');
    const charts = [chartYear, chartMonth, chartRegions, chartTypes, totalsTable];
    const paint = () => { grid.innerHTML = ''; charts.forEach(f => { try { f(grid); } catch (e) { console.error('losses chart', f.name, e); } }); };
    paint();
    if (window.ResizeObserver) { let lw = grid.clientWidth, rt = 0; new ResizeObserver(([e]) => { const w = Math.round(e.contentRect.width); if (w && Math.abs(w - lw) > 24) { lw = w; clearTimeout(rt); rt = setTimeout(paint, 150); } }).observe(grid); }
    cw.on('theme', () => {});
  }, { before: 'sources' });
})();
