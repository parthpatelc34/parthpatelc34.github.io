// Statistics tab: D3 charts over x/stats.json (when present) and over core.json, with drill-down lists and a comparison mode.
// Every chart whose data is absent or empty is left out.
(() => {
  const C = i => `var(--st-${i})`;
  const CLS = ['Fighting', 'Operation / expedition', 'Troop movement', 'Campaign record', 'Political & administrative'];
  const ARMG = [
    ['Infantry', a => a === 'infantry' || a === 'mounted_infantry' || a === 'sharpshooters'],
    ['Cavalry', a => a === 'cavalry'],
    ['Artillery', a => /artillery/.test(a) && !/colored/.test(a)],
    ['Colored troops', a => /colored/.test(a)],
    ['Militia, guards, reserve', a => a === 'militia' || a === 'home_guard' || a === 'veteran_reserve'],
    ['Engineers & other', a => true],
  ];
  const armGroup = a => ARMG.findIndex(g => g[1](a || 'other'));
  const nf = d3.format(',');
  let S = null, cw = null, tip = null, drill = null;

  // ---------- shared helpers ----------
  const esc = s => cw.util.esc(s == null ? '' : String(s));
  const stateName = s => (cw.util.states && cw.util.states[s]) || s || 'Unknown';
  const cite = src => src ? cw.util.cite(src) : '';
  const mlabel = m => d3.timeFormat('%b %Y')(d3.timeParse('%Y-%m')(m));

  function showTip(ev, html) {
    tip.innerHTML = html; tip.style.display = 'block';
    let x, y;
    if (ev.clientX != null && ev.type !== 'focus') { x = ev.clientX; y = ev.clientY; }
    else { const r = ev.target.getBoundingClientRect(); x = r.right; y = r.top; }
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.min(innerWidth - w - 6, x + 12) + 'px';
    tip.style.top = Math.max(4, y - h - 8) + 'px';
  }
  const hideTip = () => { tip.style.display = 'none'; };

  // Make marks accessible + interactive: tooltip, keyboard focus, click.
  function wire(sel, label, onPick) {
    sel.attr('class', 'st-mark').attr('tabindex', 0).attr('role', 'button')
      .attr('aria-label', d => label(d).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim())
      .on('mousemove focus', (ev, d) => showTip(ev, label(d)))
      .on('mouseleave blur', hideTip)
      .on('click', function (ev, d) { pick(this, d, onPick); })
      .on('keydown', function (ev, d) {
        if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(this, d, onPick); }
      });
  }
  function pick(node, d, fn) {
    d3.selectAll('#v-stats .st-sel').classed('st-sel', false);
    d3.select(node).classed('st-sel', true);
    fn(d);
  }

  function card(parent, id, title, sub, keys) {
    const el = document.createElement('section');
    el.className = 'st-card'; el.id = id;
    el.innerHTML = `<h3 id="${id}-t">${title}</h3><p class="st-sub">${sub}</p>` +
      (keys ? `<div class="st-legend" aria-hidden="true">${keys.map((k, i) => `<span><i style="background:${C(k[1] || i + 1)}"></i>${esc(k[0] || k)}</span>`).join('')}</div>` : '');
    parent.appendChild(el);
    return el;
  }
  function svgIn(el, w, h, title, desc) {
    const id = el.id;
    const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'group')
      .attr('aria-labelledby', `${id}-t ${id}-d`);
    svg.append('title').text(title);
    svg.append('desc').attr('id', `${id}-d`).text(desc);
    return svg;
  }

  // Plot width: draw at the card's real content width so chart text stays at its CSS size (no viewBox scaling).
  function plotW(el, fb, min = 260) {
    const cs = getComputedStyle(el), w = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    return Math.max(min, Math.round(w > 0 ? w : fb));
  }
  // Widest rendered width of a set of strings in an SVG text class.
  function measure(svg, strs, cls) {
    const t = svg.append('text').attr('class', cls).attr('visibility', 'hidden');
    let mx = 0; strs.forEach(s => { t.text(s); mx = Math.max(mx, t.node().getComputedTextLength()); });
    t.remove(); return Math.ceil(mx);
  }
  const clip = (s, n) => s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s;
  // Light gridlines + trailing-free tick labels (HIG charts: light grid, familiar sequences, data most prominent).
  function grid(svg, scale, ticks, o) {
    const g = svg.append('g').attr('class', 'st-grid-l').attr('aria-hidden', 'true');
    ticks.forEach(t => {
      const p = Math.round(scale(t)) + .5;
      if (o.vertical) {
        g.append('line').attr('x1', p).attr('x2', p).attr('y1', o.y0).attr('y2', o.y1).attr('class', t === 0 ? 'st-base' : null);
        g.append('text').attr('class', 'st-tick').attr('x', p).attr('y', o.y1 + 16).attr('text-anchor', t === 0 ? 'start' : 'middle').text(o.fmt(t));
      } else {
        g.append('line').attr('x1', o.x0).attr('x2', o.x1).attr('y1', p).attr('y2', p).attr('class', t === 0 ? 'st-base' : null);
        g.append('text').attr('class', 'st-tick').attr('x', o.x1 + 6).attr('y', p + 4).attr('text-anchor', 'start').text(o.fmt(t));
      }
    });
  }
  const kfmt = d3.format('~s');
  const tickFmt = v => v === 0 ? '0' : Math.abs(v) >= 1000 ? kfmt(v).replace('k', 'K') : nf(v);

  // Horizontal stacked bars, one list row per category: label · gap · bar · total. rows: [{key, label, vals:[...]}]
  function hbars(el, rows, series, o) { if (!rows || !rows.length) { if (el) el.remove(); return; }
    const W = plotW(el, 520), RH = 22, BH = 14, top = 2, bot = 26, gap = 12;
    const H = top + bot + rows.length * RH;
    const svg = svgIn(el, W, H, o.title, o.desc);
    const tot = d => d3.sum(d.vals);
    const labs = rows.map(r => clip(r.label, 30));
    const ml = Math.min(Math.round(W * .42), measure(svg, labs, 'st-lab') + gap);
    const mr = measure(svg, rows.map(r => nf(tot(r))), 'st-val') + 8;
    const x = d3.scaleLinear().domain([0, d3.max(rows, tot) || 1]).nice(5).range([ml, W - mr]);
    const y = i => top + i * RH + (RH - BH) / 2;
    grid(svg, x, x.ticks(5), { vertical: true, y0: top, y1: H - bot, fmt: tickFmt });
    const lg = svg.append('g').attr('aria-hidden', 'true');
    rows.forEach((r, i) => {
      lg.append('text').attr('class', 'st-lab').attr('x', ml - gap).attr('y', y(i) + BH / 2 + 4.5).attr('text-anchor', 'end').text(labs[i]);
      lg.append('text').attr('class', 'st-val').attr('x', x(tot(r)) + 6).attr('y', y(i) + BH / 2 + 4).text(nf(tot(r)));
    });
    const segs = [];
    rows.forEach((r, ri) => { let x0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, ri, i, x0, v }); x0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect')
      .attr('x', d => x(d.x0)).attr('width', d => Math.max(1, x(d.x0 + d.v) - x(d.x0)))
      .attr('y', d => y(d.ri)).attr('height', BH).attr('rx', 2).style('fill', d => C(series[d.i][1])),
    d => `<b>${esc(d.r.label)}</b><br>${esc(series[d.i][0])}: ${nf(d.v)}<br>Total: ${nf(tot(d.r))}`, o.onPick);
  }

  // Vertical stacked monthly bars over a continuous month axis; y axis on the trailing side. rows: [{key:'YYYY-MM', vals:[...]}]
  function mbars(el, rows, series, o) { if (!rows || !rows.length) { if (el) el.remove(); return; }
    const W = plotW(el, 520), H = W < 480 ? 200 : 240;
    const svg = svgIn(el, W, H, o.title, o.desc);
    // fill missing months so bar width and spacing are uniform and time reads evenly
    const by = new Map(rows.map(r => [r.key, r])), all = [];
    const p = k => { const [y, m] = k.split('-').map(Number); return y * 12 + m - 1; };
    for (let i = p(rows[0].key); i <= p(rows[rows.length - 1].key); i++) {
      const k = `${Math.floor(i / 12)}-${String(i % 12 + 1).padStart(2, '0')}`;
      all.push(by.get(k) || { key: k, vals: series.map(() => 0), ids: [], agg: 0 });
    }
    const y = d3.scaleLinear().domain([0, d3.max(all, r => d3.sum(r.vals)) || 1]).nice(4);
    const mr = measure(svg, y.ticks(4).map(tickFmt), 'st-tick') + 10, m = { l: 0, r: mr, t: 8, b: 24 };
    y.range([H - m.b, m.t]);
    const x = d3.scaleBand().domain(all.map(r => r.key)).range([m.l, W - m.r]).paddingInner(0.22).paddingOuter(0.1);
    grid(svg, y, y.ticks(4), { x0: m.l, x1: W - m.r, fmt: tickFmt });
    const xg = svg.append('g').attr('aria-hidden', 'true');
    all.forEach((r, i) => {
      if (!r.key.endsWith('-01') && i) return;
      const px = Math.round(x(r.key) - x.step() * x.paddingInner() / 2) + .5;
      xg.append('line').attr('class', 'st-ytick').attr('x1', px).attr('x2', px).attr('y1', H - m.b).attr('y2', H - m.b + 5);
      if (r.key.endsWith('-01') || x.step() * (13 - +r.key.slice(5)) > 34) xg.append('text').attr('class', 'st-tick').attr('x', px + 4).attr('y', H - m.b + 16).text(r.key.slice(0, 4));
    });
    const segs = [];
    all.forEach(r => { let y0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, i, y0, v }); y0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect')
      .attr('x', d => x(d.r.key)).attr('width', x.bandwidth())
      .attr('y', d => y(d.y0 + d.v)).attr('height', d => Math.max(1, y(d.y0) - y(d.y0 + d.v)))
      .style('fill', d => C(series[d.i][1])),
    d => `<b>${mlabel(d.r.key)}</b><br>${esc(series[d.i][0])}: ${nf(d.v)}<br>All: ${nf(d3.sum(d.r.vals))}`, o.onPick);
  }

  // ---------- drill-down panel ----------
  function openDrill(title, note, cols, rows, src) {
    drill.innerHTML = `<section class="st-card st-drill" aria-live="polite"><button class="st-close" type="button" aria-label="Close list">Close</button>
      <h3>${title}</h3><p class="st-sub">${note} ${src ? '· ' + cite(src) : ''}</p><div class="st-dt"></div></section>`;
    drill.querySelector('.st-close').onclick = () => { drill.innerHTML = ''; d3.selectAll('#v-stats .st-sel').classed('st-sel', false); };
    const strip = h => String(h ?? '').replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"');
    const box = drill.querySelector('.st-dt');
    const columns = cols.map((c, i) => ({
      key: 'c' + i, label: c.h, align: c.n ? 'num' : /^(Date|Organized)$/.test(c.h) ? 'date' : 'text', primary: i === 0,
      sort: c.h !== 'Source', priority: c.h === 'Source' ? 3 : 2,
      value: c.v ? c.v : c.n ? r => { const v = parseFloat(strip(c.f(r)).replace(/,/g, '')); return isNaN(v) ? null : v; } : r => strip(c.f(r)),
      render: r => c.f(r), text: c.h === 'Source' ? () => '' : null
    }));
    if (cw.table) cw.table.mount(box, { id: 'st-drill', compact: true, url: false, paged: true, pageSize: 25, rows, columns, noun: ['record', 'records'],
      search: rows.length > 15 ? { placeholder: 'Filter this list…', text: r => cols.map(c => strip(c.f(r))).join(' ') } : null,
      onPaint: fillEventCites });
    else box.innerHTML = `<p class="st-sub">${nf(rows.length)} records</p>`;
    drill.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  // Event rows carry a placeholder; fill the citation from the event shard lazily.
  function fillEventCites() {
    drill.querySelectorAll('[data-ecite]').forEach(n => {
      const id = n.getAttribute('data-ecite'); n.removeAttribute('data-ecite');
      cw.data.eventDetail(id).then(x => { if (x && x.src) n.innerHTML = cite(x.src); }).catch(() => {});
    });
  }
  let EV_COLS = [], UN_COLS = [];
  function colsInit() {
    const U = cw.util, ul = e => (U.unionLoss ? U.unionLoss(e) : e[10]) || 0, cl = e => (U.confedLoss ? U.confedLoss(e) : e[11]) || 0;
    const us = cw.data.units(), hasSide = us.some(u => u[8]), hasD = us.some(u => u[6]), hasO = us.some(u => u[4]);
    EV_COLS = [
      { h: 'Event', f: e => cw.util.link('event', e.id, esc(e.name)) },
      { h: 'Type', f: e => esc(String(e.type || '').replace(/_/g, ' ')) },
      { h: 'Date', v: e => e.start || null, f: e => esc(cw.util.range(e.start, e.end)) },
      { h: 'State', f: e => esc(e.state) },
      ...(U.hasUnionLosses && !U.hasUnionLosses() ? [] : [{ h: 'Union losses', n: 1, f: e => { const r = cw.data.events()[e.index]; const v = r ? ul(r) : e.unionLoss; return v ? nf(v) : ''; } }]),
      ...(U.hasConfedLosses && U.hasConfedLosses() ? [{ h: 'Confederate losses', n: 1, f: e => { const r = cw.data.events()[e.index]; const v = r ? cl(r) : 0; return v ? nf(v) : ''; } }] : []),
      { h: 'Source', f: e => `<span data-ecite="${esc(e.id)}"></span>` },
    ];
    UN_COLS = [
      { h: 'Unit', f: u => cw.util.link('unit', u.id, esc(u.name)) },
      ...(hasSide && U.sideText ? [{ h: 'Side', f: u => esc(U.sideText(u.side)) }] : []),
      { h: 'State', f: u => esc(u.state) },
      { h: 'Branch', f: u => esc(cw.util.label ? cw.util.label(u.arm || '') : (u.arm || '').replace(/_/g, ' ')) },
      ...(hasO ? [{ h: 'Organized', v: u => u.organized || null, f: u => esc(u.organized ? (cw.util.fmt ? cw.util.fmt(u.organized) : u.organized) : '') }] : []),
      ...(hasD ? [{ h: 'Deaths', n: 1, f: u => u.deaths != null ? nf(u.deaths) : '' }] : []),
    ];
  }
  /* months inside the data window, 'YYYY-MM' */
  const inWin = k => { const w = cw.util.window ? cw.util.window() : null; return !w || (k >= w.start.slice(0, 7) && k <= w.end.slice(0, 7)); };
  const nonEmpty = o => o && typeof o === 'object' && Object.keys(o).length > 0;
  const evs = ids => ids.map(id => cw.data.event(id)).filter(Boolean);
  const unitsWhere = fn => cw.data.units().map((r, i) => fn(r) ? cw.data.unit(i) : null).filter(Boolean)
    .sort((a, b) => (b.deaths || 0) - (a.deaths || 0) || a.name.localeCompare(b.name));

  // ---------- charts ----------
  function chartStates(grid) {
    if (!nonEmpty(S.losses_by_state)) return;
    const ser = [['Killed & died of wounds', 2], ['Died of disease', 1], ['Other deaths (prison, accident, etc.)', 7]];
    const rows = Object.entries(S.losses_by_state).filter(([k]) => !/^(total|recapitulation)/i.test(k)).map(([k, v]) => {
      const kk = v.k || 0, dd = v.dis || 0, ag = v.agg || kk + dd;
      return { key: k, label: stateName(k), vals: [kk, dd, Math.max(0, ag - kk - dd)], v };
    }).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals));
    if (!rows.length || !d3.sum(rows, r => d3.sum(r.vals))) return;
    const el = card(grid, 'st-c-state', 'Union deaths by state', `Every row of the state table in the records${S.losses_by_state_src ? ', ' + cite(S.losses_by_state_src) : ''}. Click a bar for that state's units.`, ser.map(s => [s[0], s[1]]));
    hbars(el, rows, ser, {
      title: 'Union deaths by state, stacked by cause', desc: `Horizontal stacked bar chart of ${rows.length} states. Largest: ${rows[0].label}, ${nf(d3.sum(rows[0].vals))} deaths.`,
      onPick: d => openDrill(`Units of ${esc(d.r.label)}`, `State total: ${nf(d.r.v.k || 0)} killed, ${nf(d.r.v.dis || 0)} disease, ${nf(d.r.v.agg || 0)} all deaths. Units sorted by recorded deaths.`,
        UN_COLS, unitsWhere(r => r[1] === d.r.key), d.r.v.src),
    });
  }

  function chartMonthlyLosses(grid) {
    const ser = [['Killed', 2], ['Wounded', 5], ['Captured or missing', 8]];
    let rows;
    if (S.losses_by_month && nonEmpty(S.losses_by_month.rows)) {
      const R = S.losses_by_month.rows;
      rows = Object.keys(R).sort().filter(inWin).map(k => ({ key: k, vals: R[k].slice(0, 3), ids: R[k][4] || [], agg: R[k][3] }));
    } else {
      /* from core: e[7..9] Union killed, wounded, missing, by start month */
      const by = new Map();
      cw.data.events().forEach(e => { if (!e[3] || e[3].length < 7 || (e[7] == null && e[8] == null && e[9] == null)) return; const k = e[3].slice(0, 7); if (!inWin(k)) return;
        let r = by.get(k); if (!r) by.set(k, r = { key: k, vals: [0, 0, 0], ids: [], agg: 0 }); r.vals[0] += e[7] || 0; r.vals[1] += e[8] || 0; r.vals[2] += e[9] || 0; r.agg += (e[7] || 0) + (e[8] || 0) + (e[9] || 0); r.ids.push(e[0]); });
      rows = [...by.values()].sort((a, b) => a.key.localeCompare(b.key));
    }
    if (!rows.length || !d3.sum(rows, r => d3.sum(r.vals))) return;
    const el = card(grid, 'st-c-month', 'Union casualties by month', `Union killed, wounded and captured where the records print them, by start month. Click a bar for the engagements.`, ser);
    mbars(el, rows, ser, {
      title: 'Union casualties per month, stacked by class',
      desc: `Monthly stacked bars, ${rows[0].key} to ${rows[rows.length - 1].key}.`,
      onPick: d => openDrill(`Engagements, ${mlabel(d.r.key)}`, `${nf(d.r.agg)} Union casualties (${ser.map((s, i) => `${s[0].toLowerCase()} ${nf(d.r.vals[i])}`).join(', ')}). Sorted by losses.`,
        EV_COLS, evs(d.r.ids)),
    });
  }

  function chartConfedLosses(grid) {
    const by = new Map();
    cw.data.events().forEach(e => { if (!e[11] || !e[3] || e[3].length < 7) return; const k = e[3].slice(0, 7); if (!inWin(k)) return;
      let r = by.get(k); if (!r) by.set(k, r = { key: k, vals: [0], ids: [], agg: 0 }); r.vals[0] += e[11]; r.agg += e[11]; r.ids.push(e[0]); });
    const rows = [...by.values()].sort((a, b) => a.key.localeCompare(b.key));
    if (!rows.length) return;
    const ser = [['Confederate losses', 6]];
    const el = card(grid, 'st-c-cmonth', 'Confederate losses by month', 'Confederate losses where the records print them, by start month. Click a bar for the engagements.', ser);
    mbars(el, rows, ser, { title: 'Confederate losses per month', desc: `Monthly bars, ${rows[0].key} to ${rows[rows.length - 1].key}.`,
      onPick: d => openDrill(`Engagements, ${mlabel(d.r.key)}`, `${nf(d.r.agg)} Confederate losses. Sorted by date.`, EV_COLS, evs(d.r.ids)) });
  }

  function chartRegiments(grid) {
    if (!S.top_regiments_killed || !(S.top_regiments_killed.rows || []).length) return;
    const ser = [['Killed & mortally wounded', 2], ['Died of disease', 1]];
    const rows = S.top_regiments_killed.rows.slice(0, 25).map(r => ({ key: r[0], label: r[1], vals: [r[2] || 0, r[3] || 0], r }));
    const el = card(grid, 'st-c-reg', 'Bloodiest units', `Top ${rows.length} by killed and mortally wounded, from the regimental loss records. Click for the record.`, ser);
    el.classList.add('st-wide');
    hbars(el, rows, ser, {
      title: `Top ${rows.length} units by killed and mortally wounded`, desc: `Horizontal stacked bars. First: ${rows[0].label}, ${nf(rows[0].vals[0])} killed.`,
      onPick: d => openDrill(esc(d.r.label), 'Regimental loss record.', [
        { h: 'Unit', f: r => cw.util.link('unit', r[0], esc(r[1])) },
        { h: 'Killed & m.w.', n: 1, f: r => nf(r[2] || 0) }, { h: 'Disease', n: 1, f: r => nf(r[3] || 0) },
        { h: 'Total', n: 1, f: r => nf(r[4] || 0) }, { h: 'Source', f: r => cite(r[6]) },
      ], [d.r.r]),
    });
  }

  function chartEventsMonth(grid) {
    const ser = CLS.map((c, i) => [c, [2, 5, 1, 7, 8][i]]);
    const all = cw.data.events(), by = new Map();
    all.forEach(e => { if (!e[3] || e[3].length < 7 || e[14] == null) return; const k = e[3].slice(0, 7); if (!inWin(k)) return; let v = by.get(k); if (!v) by.set(k, v = [0, 0, 0, 0, 0]); v[e[14]] = (v[e[14]] || 0) + 1; });
    const rows = [...by.keys()].sort().map(k => ({ key: k, vals: by.get(k) }));
    if (!rows.length) return;
    const used = ser.map((s, i) => rows.some(r => r.vals[i])), keys = ser.filter((s, i) => used[i]);
    const el = card(grid, 'st-c-evm', 'Events per month by type', 'Number of dated events, by start month. Click a segment for its events.', keys);
    mbars(el, rows, ser, {
      title: 'Events per month, stacked by class', desc: 'Monthly stacked bars of event counts by class.',
      onPick: d => {
        const list = [];
        all.forEach((e, i) => { if (e[14] === d.i && (e[3] || '').slice(0, 7) === d.r.key) list.push(cw.data.event(i)); });
        list.sort((a, b) => (a.start || '').localeCompare(b.start || ''));
        openDrill(`${esc(CLS[d.i])}, ${mlabel(d.r.key)}`, 'Sorted by date.', EV_COLS, list);
      },
    });
  }

  function chartUnits(grid) {
    const ser = ARMG.map((g, i) => [g[0], [1, 5, 2, 4, 7, 8][i]]);
    const src = {};
    cw.data.units().forEach(u => { if (cw.data.isPlaceholder && cw.data.isPlaceholder(u)) return; const k = u[1] || '-', a = u[2] || 'other'; (src[k] ??= {})[a] = (src[k][a] || 0) + 1; });
    const rows = Object.entries(src).map(([k, v]) => {
      const vals = ARMG.map(() => 0);
      Object.entries(v).forEach(([a, n]) => { vals[armGroup(a)] += n; });
      return { key: k, label: k === '-' ? 'No state' : stateName(k), vals };
    }).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals));
    if (!rows.length) return;
    const el = card(grid, 'st-c-units', 'Units by state and branch', 'Number of units named in the records, both sides. Click a segment for its units.', ser.filter((s, i) => rows.some(r => r.vals[i])));
    hbars(el, rows, ser, {
      title: 'Units by state, stacked by branch', desc: `Horizontal stacked bars of ${rows.length} states. Largest: ${rows[0].label}.`,
      onPick: d => openDrill(`${esc(ser[d.i][0])} units of ${esc(d.r.label)}`, 'Each unit record carries its citation.',
        UN_COLS, unitsWhere(r => (r[1] || '-') === d.r.key && armGroup(r[2]) === d.i)),
    });
  }

  function chartSides(grid) {
    const U = cw.util; if (!U.sideOf) return;
    const us = cw.data.units(); if (!us.some(u => u[8])) return;
    const ser = ARMG.map((g, i) => [g[0], [1, 5, 2, 4, 7, 8][i]]), by = {};
    us.forEach(u => { if (cw.data.isPlaceholder && cw.data.isPlaceholder(u)) return; const L = U.sideList(u[8]), k = L.length ? L[L.length - 1] : ''; (by[k] ??= ARMG.map(() => 0))[armGroup(u[2])]++; });
    const rows = Object.entries(by).map(([k, vals]) => ({ key: k, label: k ? U.sideLabel(k) : 'Side not given', vals })).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals));
    const el = card(grid, 'st-c-side', 'Units by side and branch', 'Units named in the records, by the side they served (most recent). Click a segment for its units.', ser.filter((s, i) => rows.some(r => r.vals[i])));
    hbars(el, rows, ser, { title: 'Units by side, stacked by branch', desc: `Horizontal stacked bars of ${rows.length} sides.`,
      onPick: d => openDrill(`${esc(ser[d.i][0])} units: ${esc(d.r.label)}`, 'Each unit record carries its citation.', UN_COLS,
        unitsWhere(r => { const L = U.sideList(r[8]); return (L.length ? L[L.length - 1] : '') === d.r.key && armGroup(r[2]) === d.i; })) });
  }

  // ---------- comparison ----------
  function compare(root) {
    const hasSt = nonEmpty(S.losses_by_state), hasReg = S.top_regiments_killed && (S.top_regiments_killed.rows || []).length;
    if (!hasSt && !hasReg) return;
    if (!S.losses_by_state) S.losses_by_state = {};
    if (!S.units_by_state_arm) { S.units_by_state_arm = { rows: {} }; cw.data.units().forEach(u => { const k = u[1] || '-'; (S.units_by_state_arm.rows[k] ??= {})[u[2] || 'other'] = (S.units_by_state_arm.rows[k][u[2] || 'other'] || 0) + 1; }); }
    const el = card(root, 'st-cmp', 'Compare side by side', `Pick two or three ${hasSt && hasReg ? 'states or units' : hasSt ? 'states' : 'units'}.`);
    const stOpts = Object.keys(S.losses_by_state).filter(k => !/^(total|recapitulation)/i.test(k) && (!cw.util.states || !Object.keys(cw.util.states).length || cw.util.states[k])).sort((a, b) => stateName(a).localeCompare(stateName(b)));
    const regs = ((S.top_regiments_killed && S.top_regiments_killed.rows) || []).filter(r => Array.isArray(r) && r[0] != null);
    const ctl = document.createElement('div'); ctl.className = 'st-cmp-ctl';
    ctl.innerHTML = `<label>Compare <select id="st-cmp-mode" aria-label="What to compare">${hasSt ? '<option value="state">States</option>' : ''}${hasReg ? '<option value="reg">Units (top 100)</option>' : ''}</select></label>
      <span id="st-cmp-sel"></span>`;
    el.appendChild(ctl);
    const out = document.createElement('div'); out.className = 'st-cmp-grid'; el.appendChild(out);
    const mode = ctl.querySelector('#st-cmp-mode'), selBox = ctl.querySelector('#st-cmp-sel');
    const unitCount = {}; Object.entries(S.units_by_state_arm.rows).forEach(([k, v]) => { unitCount[k] = d3.sum(Object.values(v)); });
    const uregs = [...new Map(regs.map(r => [r[0], r])).values()];
    const defaults = { state: [], reg: [...new Set(uregs.map(r => r && r[0]).filter(Boolean))].slice(0, 3) };
    if (mode.value !== 'state' && mode.value !== 'reg') mode.value = hasSt ? 'state' : 'reg';
    function buildSelects() {
      const m = mode.value;
      const opts = (m === 'state' ? stOpts.filter(k => k && S.losses_by_state[k]).map(k => [k, stateName(k)]) : uregs.map(r => [r[0], r[1]])).filter(o => o && o[0] != null);
      // slots 1 and 2 always start on two different entries (never the first option twice)
      const pre = (defaults[m] || []).filter(k => opts.some(o => o[0] === k)).slice(0, 3);
      for (const o of opts) { if (pre.length >= 2) break; if (!pre.includes(o[0])) pre.push(o[0]); }
      selBox.innerHTML = [0, 1, 2].map(i => `<select aria-label="Item ${i + 1}" data-i="${i}">${i === 2 ? '<option value="">(none)</option>' : ''}${opts.map(o => `<option value="${esc(o[0])}"${pre[i] === o[0] ? ' selected' : ''}>${esc(o[1])}</option>`).join('')}</select>`).join(' ');
      selBox.querySelectorAll('select').forEach(s => s.onchange = draw);
      draw();
    }
    function draw() {
      const m = mode.value;
      // one slot per distinct pick: a repeated pick would draw two bars on one band (only the last colour shows)
      const ids = [...new Set([...selBox.querySelectorAll('select')].map(s => s.value).filter(Boolean))];
      defaults[m] = ids;
      let items, metrics;
      if (m === 'state') {
        items = ids.map(k => ({ id: k, label: stateName(k), v: S.losses_by_state[k], src: S.losses_by_state[k].src }));
        metrics = [['Killed & died of wounds', it => it.v.k || 0], ['Died of disease', it => it.v.dis || 0], ['All deaths', it => it.v.agg || 0], ['Units', it => unitCount[it.id] || 0],
          ['Disease deaths per battle death', it => it.v.k ? +(it.v.dis / it.v.k).toFixed(2) : 0]];
      } else {
        items = ids.map(k => { const r = regs.find(r => r[0] === k); return { id: k, label: r[1], r, src: r[6] }; });
        metrics = [['Killed & mortally wounded', it => it.r[2] || 0], ['Died of disease', it => it.r[3] || 0], ['Total deaths', it => it.r[4] || 0]];
      }
      out.innerHTML = '';
      // Items are named on the axis, so the bars need no identity colour: each tile takes the colour its measure
      // has in the charts below (killed red, disease blue, counts grey). The key names each item and its source.
      const leg = document.createElement('p'); leg.className = 'st-cmp-key';
      leg.innerHTML = items.map(it => `<span>${m === 'state' ? `<b>${esc(it.id)}</b> ${esc(it.label)}` : cw.util.link('unit', it.id, esc(it.label))} ${cite(it.src)}</span>`).join('');
      out.appendChild(leg);
      const tiles = document.createElement('div'); tiles.className = 'st-cmp-tiles'; out.appendChild(tiles);
      const colOf = m === 'state' ? [2, 1, 7, 7, 7] : [2, 1, 7];
      // lay out every tile first, then draw, so each chart measures its final width
      const boxes = metrics.map((mt, j) => {
        const box = document.createElement('div'); box.id = `st-cmp-${j}`; box.className = 'st-tile';
        box.innerHTML = `<h4 id="st-cmp-${j}-t" class="st-h4">${esc(mt[0])}</h4>`;
        tiles.appendChild(box); return box;
      });
      metrics.forEach((mt, j) => {
        const box = boxes[j];
        const W = plotW(box, 160, 100), H = 132, mt0 = 20, mb = 24;
        const svg = svgIn(box, W, H, mt[0], items.map(it => `${it.label}: ${mt[1](it)}`).join('; '));
        const x = d3.scaleBand().domain(items.map(it => it.id)).range([0, W]).paddingInner(0.28).paddingOuter(0.14);
        const bw = Math.min(x.bandwidth(), 56), off = (x.bandwidth() - bw) / 2;
        const y = d3.scaleLinear().domain([0, d3.max(items, mt[1]) || 1]).range([H - mb, mt0]);
        svg.append('line').attr('class', 'st-base').attr('x1', 0).attr('x2', W).attr('y1', H - mb + .5).attr('y2', H - mb + .5);
        const fmtv = v => Number.isInteger(v) ? nf(v) : v.toFixed(2);
        const g = svg.append('g').selectAll('g').data(items).join('g');
        wire(g.append('rect').attr('x', it => x(it.id) + off).attr('width', bw).attr('y', it => y(mt[1](it))).attr('height', it => Math.max(1, H - mb - y(mt[1](it)))).attr('rx', 3)
          .style('fill', C(colOf[j])),
        it => `<b>${esc(it.label)}</b><br>${esc(mt[0])}: ${fmtv(mt[1](it))}`,
        it => m === 'state' ? openDrill(`Units of ${esc(it.label)}`, 'Sorted by recorded deaths.', UN_COLS, unitsWhere(r => r[1] === it.id), it.src) : cw.openDetail('unit', it.id));
        g.append('text').attr('class', 'st-val st-val-b').attr('aria-hidden', 'true').attr('x', it => x(it.id) + x.bandwidth() / 2).attr('y', it => y(mt[1](it)) - 6).attr('text-anchor', 'middle').text(it => fmtv(mt[1](it)));
        g.append('text').attr('x', it => x(it.id) + x.bandwidth() / 2).attr('y', H - 6).attr('text-anchor', 'middle').attr('class', 'st-tick').attr('aria-hidden', 'true')
          .text(it => m === 'state' ? it.id : clip(it.label, Math.max(6, Math.floor(x.bandwidth() / 6.5))));
      });
    }
    mode.onchange = buildSelects;
    buildSelects();
    /* redraw at the new width when the card changes size (rotation, window resize), so labels never scale with the viewBox */
    if (window.ResizeObserver) { let lw = 0, rt = 0; new ResizeObserver(([e]) => { const w = Math.round(e.contentRect.width); if (w && Math.abs(w - lw) > 24) { const first = !lw; lw = w; if (!first) { clearTimeout(rt); rt = setTimeout(draw, 120); } } }).observe(out); }
  }

  // ---------- tab ----------
  CW.registerTab('stats', 'Statistics', async (el, CWr) => {
    cw = CWr;
    el.innerHTML = '<h2>Statistics</h2><p class="st-note">Loading…</p>';
    if (!tip) { tip = document.createElement('div'); tip.className = 'st-tip'; tip.setAttribute('role', 'tooltip'); document.body.appendChild(tip); }
    try { const r = await fetch('x/stats.json'); S = r.ok ? await r.json() : {}; } catch (e) { S = {}; }
    if (!S || typeof S !== 'object') S = {};
    colsInit();
    const srcH = S.src && /^[^:;\s]+:[^;]+/.test(String(S.src)) ? cite(S.src) : '';
    el.innerHTML = `<h2>Statistics</h2><p class="st-note">Counted from the records read so far${srcH ? '; tables as printed: ' + srcH : ''}. Bars are keyboard-focusable (Tab, then Enter) and list the records behind them; records open their detail pages.</p>
      <div class="st-stack"><div id="st-cmpwrap"></div><div id="st-drill"></div><div class="st-grid"></div></div>`;
    drill = el.querySelector('#st-drill');
    const grid = el.querySelector('.st-grid');
    compare(el.querySelector('#st-cmpwrap'));
    // Two monthly charts side by side, the two by-state lists side by side, the regiment list across the width.
    const charts = [chartMonthlyLosses, chartConfedLosses, chartEventsMonth, chartSides, chartStates, chartUnits, chartRegiments];
    const paint = () => {
      grid.innerHTML = '';
      charts.forEach(f => { try { f(grid); } catch (e) { console.error('stats chart', f.name, e); } });
      if (!grid.children.length && !el.querySelector('#st-cmp')) grid.innerHTML = '<p class="st-note">No statistics can be drawn from the records read so far.</p>';
    };
    paint();
    /* redraw at the new width (rotation, window resize) so chart text never scales with a viewBox */
    if (window.ResizeObserver) { let lw = grid.clientWidth, rt = 0; new ResizeObserver(([e]) => { const w = Math.round(e.contentRect.width); if (w && Math.abs(w - lw) > 24) { lw = w; clearTimeout(rt); rt = setTimeout(paint, 150); } }).observe(grid); }
  }, { before: 'data' });
})();
