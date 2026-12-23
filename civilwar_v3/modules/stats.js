// Statistics tab: D3 charts over x/stats.json with drill-down lists and a comparison mode.
(() => {
  const C = i => `var(--st-${i})`;
  const CLS = ['Combat', 'Operation / expedition', 'Troop movement', 'Campaign record', 'Administrative'];
  const ARMG = [
    ['Infantry', a => a === 'infantry' || a === 'mounted_infantry' || a === 'sharpshooters'],
    ['Cavalry', a => a === 'cavalry'],
    ['Artillery', a => /artillery/.test(a) && !/colored/.test(a)],
    ['U.S. Colored Troops', a => /colored/.test(a)],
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

  // Horizontal stacked bars. rows: [{key, label, vals:[...], ...}]
  function hbars(el, rows, series, o) {
    const W = 560, m = { l: o.ml || 210, r: 16, t: 4, b: 34 }, bh = o.bh || 14;
    const H = m.t + m.b + rows.length * bh;
    const svg = svgIn(el, W, H, o.title, o.desc);
    const tot = d => d3.sum(d.vals);
    const x = d3.scaleLinear().domain([0, d3.max(rows, tot) || 1]).nice().range([m.l, W - m.r]);
    const y = d3.scaleBand().domain(rows.map(r => r.key)).range([m.t, H - m.b]).padding(0.18);
    svg.append('g').attr('class', 'st-axis').attr('transform', `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(6, '~s')).attr('font-family', null).attr('font-size', null);
    svg.append('g').attr('class', 'st-axis').attr('transform', `translate(${m.l},0)`)
      .call(d3.axisLeft(y).tickFormat(k => { const r = rows.find(r => r.key === k); const s = r.label; return s.length > 34 ? s.slice(0, 33) + '…' : s; })).attr('font-family', null).attr('font-size', null);
    svg.append('text').attr('class', 'st-alab').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text(o.xlab);
    const segs = [];
    rows.forEach(r => { let x0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, i, x0, v }); x0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect')
      .attr('x', d => x(d.x0)).attr('width', d => Math.max(1, x(d.x0 + d.v) - x(d.x0)))
      .attr('y', d => y(d.r.key)).attr('height', y.bandwidth()).style('fill', d => C(series[d.i][1])),
    d => `<b>${esc(d.r.label)}</b><br>${esc(series[d.i][0])}: ${nf(d.v)}<br>Total: ${nf(tot(d.r))}`, o.onPick);
  }

  // Vertical stacked monthly bars. rows: [{key:'YYYY-MM', vals:[...]}]
  function mbars(el, rows, series, o) {
    /* narrow screens: draw at the card's real width so tick labels stay at their CSS size instead of shrinking with the viewBox */
    const cw0 = el.clientWidth || (innerWidth < 600 ? innerWidth - 60 : 560), W = Math.max(300, Math.min(560, Math.round(cw0))), H = W < 560 ? 220 : 250, m = { l: 58, r: 10, t: 6, b: 40 };
    const svg = svgIn(el, W, H, o.title, o.desc);
    const months = rows.map(r => r.key);
    const x = d3.scaleBand().domain(months).range([m.l, W - m.r]).padding(0.1);
    const y = d3.scaleLinear().domain([0, d3.max(rows, r => d3.sum(r.vals)) || 1]).nice().range([H - m.b, m.t]);
    svg.append('g').attr('class', 'st-axis').attr('transform', `translate(0,${H - m.b})`)
      .call(d3.axisBottom(x).tickValues(months.filter(k => k.endsWith('-01') || k.endsWith('-07'))).tickFormat(k => k.endsWith('-01') ? k.slice(0, 4) : 'Jul')).attr('font-family', null).attr('font-size', null);
    svg.append('g').attr('class', 'st-axis').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5, '~s')).attr('font-family', null).attr('font-size', null);
    svg.append('text').attr('class', 'st-alab').attr('x', (m.l + W) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text('Month');
    svg.append('text').attr('class', 'st-alab').attr('transform', `translate(12,${(H - m.b) / 2}) rotate(-90)`).attr('text-anchor', 'middle').text(o.ylab);
    const segs = [];
    rows.forEach(r => { let y0 = 0; r.vals.forEach((v, i) => { if (v > 0) segs.push({ r, i, y0, v }); y0 += v; }); });
    wire(svg.append('g').selectAll('rect').data(segs).join('rect')
      .attr('x', d => x(d.r.key)).attr('width', x.bandwidth())
      .attr('y', d => y(d.y0 + d.v)).attr('height', d => Math.max(0.5, y(d.y0) - y(d.y0 + d.v)))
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
  // Event rows carry a placeholder; fill the Dyer citation from the event shard lazily.
  function fillEventCites() {
    drill.querySelectorAll('[data-ecite]').forEach(n => {
      const id = n.getAttribute('data-ecite'); n.removeAttribute('data-ecite');
      cw.data.eventDetail(id).then(x => { if (x && x.src) n.innerHTML = cite(x.src); }).catch(() => {});
    });
  }
  const EV_COLS = [
    { h: 'Event', f: e => cw.util.link('event', e.id, esc(e.name)) },
    { h: 'Type', f: e => esc(e.type) },
    { h: 'Date', v: e => e.start || null, f: e => esc(cw.util.range(e.start, e.end)) },
    { h: 'State', f: e => esc(e.state) },
    { h: 'Union losses', n: 1, f: e => e.unionLoss ? nf(e.unionLoss) : '' },
    { h: 'Source', f: e => `<span data-ecite="${esc(e.id)}"></span>` },
  ];
  const UN_COLS = [
    { h: 'Unit', f: u => cw.util.link('unit', u.id, esc(u.name)) },
    { h: 'State', f: u => esc(u.state) },
    { h: 'Branch', f: u => esc((u.arm || '').replace(/_/g, ' ')) },
    { h: 'Organized', v: u => u.organized || null, f: u => esc(u.organized ? (cw.util.fmt ? cw.util.fmt(u.organized) : u.organized) : '') },
    { h: 'Deaths', n: 1, f: u => u.deaths != null ? nf(u.deaths) : '' },
  ];
  const evs = ids => ids.map(id => cw.data.event(id)).filter(Boolean);
  const unitsWhere = fn => cw.data.units().map((r, i) => fn(r) ? cw.data.unit(i) : null).filter(Boolean)
    .sort((a, b) => (b.deaths || 0) - (a.deaths || 0) || a.name.localeCompare(b.name));

  // ---------- charts ----------
  function chartStates(grid) {
    const ser = [['Killed & died of wounds', 2], ['Died of disease', 1], ['Other deaths (prison, accident, etc.)', 7]];
    const rows = Object.entries(S.losses_by_state).filter(([k]) => !/^(total|recapitulation)/i.test(k)).map(([k, v]) => {
      const kk = v.k || 0, dd = v.dis || 0, ag = v.agg || kk + dd;
      return { key: k, label: stateName(k), vals: [kk, dd, Math.max(0, ag - kk - dd)], v };
    }).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals)).slice(0, 35);
    const el = card(grid, 'st-c-state', 'Union deaths by state', `Dyer's state table, ${cite('1:7-8')}. Top 35 rows. Click a bar for that state's units.`, ser.map(s => [s[0], s[1]]));
    hbars(el, rows, ser, {
      title: 'Union deaths by state, stacked by cause', desc: `Horizontal stacked bar chart of ${rows.length} states. Largest: ${rows[0].label}, ${nf(d3.sum(rows[0].vals))} deaths.`,
      xlab: 'Deaths', ml: 130, bh: 13,
      onPick: d => openDrill(`Units of ${esc(d.r.label)}`, `State total: ${nf(d.r.v.k || 0)} killed, ${nf(d.r.v.dis || 0)} disease, ${nf(d.r.v.agg || 0)} all deaths. Units sorted by recorded deaths.`,
        UN_COLS, unitsWhere(r => r[1] === d.r.key), d.r.v.src),
    });
  }

  function chartMonthlyLosses(grid) {
    const ser = [['Killed', 2], ['Wounded', 1], ['Captured / missing', 5]];
    const R = S.losses_by_month.rows;
    const rows = Object.keys(R).sort().map(k => ({ key: k, vals: R[k].slice(0, 3), ids: R[k][4] || [], agg: R[k][3] }));
    const el = card(grid, 'st-c-month', 'Union casualties by month', `Union losses of Part II engagements, by start month. Click a bar for the engagements.`, ser);
    mbars(el, rows, ser, {
      title: 'Union casualties per month, stacked by class', ylab: 'Casualties',
      desc: `Monthly stacked bars, ${rows[0].key} to ${rows[rows.length - 1].key}.`,
      onPick: d => openDrill(`Engagements, ${mlabel(d.r.key)}`, `${nf(d.r.agg)} Union casualties (${ser.map((s, i) => `${s[0].toLowerCase()} ${nf(d.r.vals[i])}`).join(', ')}). Sorted by losses.`,
        EV_COLS, evs(d.r.ids)),
    });
  }

  function chartRegiments(grid) {
    const ser = [['Killed & mortally wounded', 2], ['Died of disease', 1]];
    const rows = S.top_regiments_killed.rows.slice(0, 25).map(r => ({ key: r[0], label: r[1], vals: [r[2] || 0, r[3] || 0], r }));
    const el = card(grid, 'st-c-reg', 'Bloodiest regiments', `Top 25 by killed and mortally wounded (Dyer Part III regimental losses). Click for the record.`, ser);
    hbars(el, rows, ser, {
      title: 'Top 25 regiments by killed and mortally wounded', desc: `Horizontal stacked bars. First: ${rows[0].label}, ${nf(rows[0].vals[0])} killed.`,
      xlab: 'Deaths', ml: 210, bh: 15,
      onPick: d => openDrill(esc(d.r.label), 'Regimental loss record.', [
        { h: 'Unit', f: r => cw.util.link('unit', r[0], esc(r[1])) },
        { h: 'Killed & m.w.', n: 1, f: r => nf(r[2] || 0) }, { h: 'Disease', n: 1, f: r => nf(r[3] || 0) },
        { h: 'Total', n: 1, f: r => nf(r[4] || 0) }, { h: 'Source', f: r => cite(r[6]) },
      ], [d.r.r]),
    });
  }

  function chartEventsMonth(grid) {
    const ser = CLS.map((c, i) => [c, i + 1]);
    const R = S.events_per_month_by_class.rows;
    const rows = Object.keys(R).sort().map(k => ({ key: k, vals: R[k] }));
    const el = card(grid, 'st-c-evm', 'Events per month by type', 'All dated records in Part II, by start month. Click a segment for its events.', ser);
    const all = cw.data.events();
    mbars(el, rows, ser, {
      title: 'Events per month, stacked by class', ylab: 'Events', desc: 'Monthly stacked bars of event counts by class.',
      onPick: d => {
        const list = [];
        all.forEach((e, i) => { if (e[14] === d.i && (e[3] || '').slice(0, 7) === d.r.key) list.push(cw.data.event(i)); });
        list.sort((a, b) => (a.start || '').localeCompare(b.start || ''));
        openDrill(`${esc(CLS[d.i])}, ${mlabel(d.r.key)}`, 'Sorted by date.', EV_COLS, list);
      },
    });
  }

  function chartUnits(grid) {
    const ser = ARMG.map((g, i) => [g[0], i + 1]);
    const rows = Object.entries(S.units_by_state_arm.rows).map(([k, v]) => {
      const vals = ARMG.map(() => 0);
      Object.entries(v).forEach(([a, n]) => { vals[armGroup(a)] += n; });
      return { key: k, label: k === '-' ? 'No state' : stateName(k), vals };
    }).sort((a, b) => d3.sum(b.vals) - d3.sum(a.vals));
    const el = card(grid, 'st-c-units', 'Units by state and branch', 'Regiments, batteries and companies in Dyer Part III. Click a segment for its units.', ser);
    hbars(el, rows, ser, {
      title: 'Units by state, stacked by branch', desc: `Horizontal stacked bars of ${rows.length} states. Largest: ${rows[0].label}.`,
      xlab: 'Units', ml: 130, bh: 13,
      onPick: d => openDrill(`${esc(ser[d.i][0])} units of ${esc(d.r.label)}`, 'Sorted by recorded deaths. Each unit record carries its Dyer citation.',
        UN_COLS, unitsWhere(r => (r[1] || '-') === d.r.key && armGroup(r[2]) === d.i)),
    });
  }

  // ---------- comparison ----------
  function compare(root) {
    const el = card(root, 'st-cmp', 'Compare side by side', 'Pick two or three states or regiments.');
    const stOpts = Object.keys(S.losses_by_state).filter(k => !/^(total|recapitulation)/i.test(k) && (!cw.util.states || !Object.keys(cw.util.states).length || cw.util.states[k])).sort((a, b) => stateName(a).localeCompare(stateName(b)));
    const regs = ((S.top_regiments_killed && S.top_regiments_killed.rows) || []).filter(r => Array.isArray(r) && r[0] != null);
    const ctl = document.createElement('div'); ctl.className = 'st-cmp-ctl';
    ctl.innerHTML = `<label>Compare <select id="st-cmp-mode" aria-label="What to compare"><option value="state">states</option><option value="reg">regiments (top 100)</option></select></label>
      <span id="st-cmp-sel"></span>`;
    el.appendChild(ctl);
    const out = document.createElement('div'); out.className = 'st-cmp-grid'; el.appendChild(out);
    const mode = ctl.querySelector('#st-cmp-mode'), selBox = ctl.querySelector('#st-cmp-sel');
    const unitCount = {}; Object.entries(S.units_by_state_arm.rows).forEach(([k, v]) => { unitCount[k] = d3.sum(Object.values(v)); });
    const uregs = [...new Map(regs.map(r => [r[0], r])).values()];
    const defaults = { state: ['NY', 'PA', 'OH'], reg: [...new Set(uregs.map(r => r && r[0]).filter(Boolean))].slice(0, 3) };
    if (mode.value !== 'state' && mode.value !== 'reg') mode.value = 'state';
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
      const leg = document.createElement('div'); leg.className = 'st-legend'; leg.style.gridColumn = '1/-1';
      leg.innerHTML = items.map((it, i) => `<span><i style="background:${C([3, 4, 6][i])}"></i>${m === 'reg' ? cw.util.link('unit', it.id, esc(it.label)) : esc(it.label)} <small>${cite(it.src)}</small></span>`).join('');
      out.appendChild(leg);
      metrics.forEach((mt, j) => {
        const box = document.createElement('div'); box.id = `st-cmp-${j}`;
        box.innerHTML = `<h4 id="st-cmp-${j}-t" class="st-h4">${esc(mt[0])}</h4>`;
        out.appendChild(box);
        const W = Math.max(200, Math.min(420, Math.round(box.clientWidth || out.clientWidth || (innerWidth < 600 ? innerWidth - 60 : 240)))), H = 130, ml = 8, mb = 22;
        const svg = svgIn(box, W, H, mt[0], items.map(it => `${it.label}: ${mt[1](it)}`).join('; '));
        const x = d3.scaleBand().domain(items.map(it => it.id)).range([ml, W - 8]).padding(0.25);
        const y = d3.scaleLinear().domain([0, d3.max(items, mt[1]) || 1]).nice().range([H - mb, 14]);
        svg.append('line').attr('x1', ml).attr('x2', W - 8).attr('y1', H - mb).attr('y2', H - mb).style('stroke', 'var(--line)');
        items.forEach((it, i) => { it.col = C([3, 4, 6][i]); });
        const g = svg.append('g').selectAll('g').data(items).join('g');
        wire(g.append('rect').attr('x', it => x(it.id)).attr('width', x.bandwidth()).attr('y', it => y(mt[1](it))).attr('height', it => H - mb - y(mt[1](it)))
          .style('fill', it => it.col),
        it => `<b>${esc(it.label)}</b><br>${esc(mt[0])}: ${nf(mt[1](it))}`,
        it => m === 'state' ? openDrill(`Units of ${esc(it.label)}`, 'Sorted by recorded deaths.', UN_COLS, unitsWhere(r => r[1] === it.id), it.src) : cw.openDetail('unit', it.id));
        g.append('text').attr('x', it => x(it.id) + x.bandwidth() / 2).attr('y', it => y(mt[1](it)) - 3).attr('text-anchor', 'middle').text(it => nf(mt[1](it)));
        g.append('text').attr('x', it => x(it.id) + x.bandwidth() / 2).attr('y', H - 7).attr('text-anchor', 'middle').attr('class', 'st-alab')
          .text(it => m === 'state' ? it.id : (n => it.label.length > n ? it.label.slice(0, n - 1).trimEnd() + '…' : it.label)(Math.max(6, Math.floor(x.bandwidth() / 7.5))));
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
    try { S = await (await fetch('x/stats.json')).json(); }
    catch (e) { el.querySelector('.st-note').textContent = 'Could not load statistics.'; return; }
    el.innerHTML = `<h2>Statistics</h2><p class="st-note">Sources: ${esc(S.src)}. Bars are keyboard-focusable (Tab, then Enter) and list the records behind them; records open their detail pages.</p>
      <div id="st-cmpwrap"></div><div id="st-drill"></div><div class="st-grid"></div>`;
    drill = el.querySelector('#st-drill');
    const grid = el.querySelector('.st-grid');
    compare(el.querySelector('#st-cmpwrap'));
    [chartStates, chartMonthlyLosses, chartRegiments, chartEventsMonth, chartUnits].forEach(f => {
      try { f(grid); } catch (e) { console.error('stats chart', f.name, e); }
    });
  }, { before: 'data' });
})();
