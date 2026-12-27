/* home.js: the landing page (#home): masthead, search, stat strip, On this day,
   featured campaigns (mini route maps), most active units. Built from CW.data only: the
   featured campaigns and units are picked from the data (most engagements / most events). */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => (n == null ? '—' : Number(n).toLocaleString());
  const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  let built = false, el = null;

  /* tiny route map: states outline + campaign engagements, cropped to the action */
  let statesP = null;
  const proj = () => d3.geoAlbersUsa().scale(1300).translate([487.5, 305]);
  function statesPath() {
    if (statesP) return statesP;
    statesP = CW.data.states().then(topo => {
      const key = Object.keys(topo.objects)[0], fc = topojson.feature(topo, topo.objects[key]);
      return d3.geoPath(proj())(fc) || '';
    }).catch(() => '');
    return statesP;
  }
  function miniMap(box, pts) {
    if (!window.d3 || !window.topojson || !pts.length) { box.classList.add('hm-mm-none'); return; }
    const p = proj(), xy = pts.map(o => [p([o.lon, o.lat]), o.w]).filter(o => o[0]);
    if (!xy.length) return;
    let [x0, y0, x1, y1] = [1e9, 1e9, -1e9, -1e9];
    xy.forEach(([[x, y]]) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); });
    let w = Math.max(x1 - x0, 60), h = Math.max(y1 - y0, 40); const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    const ar = 16 / 9; if (w / h < ar) w = h * ar; else h = w / ar; w *= 1.35; h *= 1.35;
    const vb = [cx - w / 2, cy - h / 2, w, h].map(v => v.toFixed(1)).join(' '), k = w / 320;
    statesPath().then(d => {
      box.innerHTML = `<svg viewBox="${vb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <path class="hm-mm-land" d="${d}" stroke-width="${(0.8 * k).toFixed(2)}"/>
        ${xy.map(([[x, y], wt]) => `<circle class="hm-mm-ev" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${((wt ? 3.4 : 1.8) * k).toFixed(2)}"/>`).join('')}
      </svg>`;
    });
  }

  function build() {
    if (built || !CW.data || !CW.data.events) return; built = true;
    const ev = CW.data.events(), camps = CW.data.camps(), st = CW.data.stats() || {};
    const nUnits = CW.data.isPlaceholder ? CW.data.units().filter(u => !CW.data.isPlaceholder(u)).length : CW.data.units().length;
    const nFight = ev.reduce((a, e) => a + (e[14] === 0), 0), nExp = ev.reduce((a, e) => a + (e[14] === 1), 0);
    const now = new Date(), mm = now.getMonth() + 1, dd = now.getDate();
    const md = (m, d) => `${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const loss = e => CW.util.unionLoss ? CW.util.unionLoss(e) || 0 : (e[10] || 0);
    const lossC = e => CW.util.confedLoss ? CW.util.confedLoss(e) || 0 : (e[11] || 0);
    const lossTxt = e => CW.util.lossTip ? CW.util.lossTip(e) : (loss(e) ? nf(loss(e)) + ' Union losses' : '');
    const W = CW.util.window ? CW.util.window() : { start: '1861-01-01', end: '1865-12-31', first: '1861-04-12' };
    const y0 = +W.start.slice(0, 4), y1 = +W.end.slice(0, 4), yrs = y0 === y1 ? String(y0) : `${y0}–${y1}`;
    const STN = CW.util.states || {}, lab = t => String(t || '').replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());
    const sideTxt = s => CW.util.sideText ? CW.util.sideText(s) : '';
    const srcs = Object.values(CW.util.sources ? CW.util.sources() || {} : {}), nVol = srcs.length, nPg = srcs.reduce((a, v) => a + (+v.pages || 0), 0);
    const core = CW.data.core, nLoc = CW.data.locs().length, nProc = ev.reduce((a, e) => a + (e[14] === 4), 0);

    /* On this day: same month-day; widen to the week around it if the day is quiet */
    /* fighting first; when the data has little fighting on these days, any dated event but campaign records */
    const pick = (days, cl) => { const keys = new Set(days); return ev.map((e, i) => [e, i]).filter(([e]) => cl.includes(e[14]) && e[3] && e[3].length >= 10 && keys.has(e[3].slice(5, 10))); };
    const wk = []; for (let o = -3; o <= 3; o++) { const t = new Date(2001, mm - 1, dd + o); wk.push(md(t.getMonth() + 1, t.getDate())); }
    let otd = pick([md(mm, dd)], [0]), widened = false, anyKind = false;
    if (otd.length < 4) { otd = pick(wk, [0]); widened = true; }
    if (otd.length < 2) { const more = pick(wk, [0, 1, 2, 4]); if (more.length > otd.length) { otd = more; anyKind = true; } }
    otd.sort((a, b) => (b[0][12] || 0) * 20 + loss(b[0]) + lossC(b[0]) - ((a[0][12] || 0) * 20 + loss(a[0]) + lossC(a[0])));
    otd = otd.slice(0, 6).sort((a, b) => a[0][3].localeCompare(b[0][3]));

    const camp = camps.map((c, i) => ({ i, c })).filter(({ c }) => (c[9] || c[8] || (c[11] || []).length))
      .sort((a, b) => (b.c[9] || 0) - (a.c[9] || 0) || (b.c[8] || 0) - (a.c[8] || 0) || String(a.c[4]).localeCompare(String(b.c[4]))).slice(0, 6)
      .map(o => ({ ...o, blurb: [lab(o.c[3]), (o.c[6] || '').split(';').filter(Boolean).map(k => STN[k] || k).join(', '), sideTxt(o.c[12])].filter(Boolean).join(' · ') }));
    const ue = core.unitEv || [], us = CW.data.units();
    const regs = us.map((u, i) => [i, (ue[i] || []).length]).filter(([i, n]) => n > 0 && !(CW.data.isPlaceholder && CW.data.isPlaceholder(us[i])))
      .sort((a, b) => b[1] - a[1]).slice(0, 6).map(([i]) => { const u = CW.data.unit(i);
        return { u, blurb: [sideTxt(u.side), STN[u.state] || u.state, lab(u.arm), lab(u.echelon)].filter(Boolean).join(' · ') }; });
    const hasDeaths = regs.some(r => r.u.deaths), hasSvc = regs.some(r => r.u.organized || r.u.musteredOut);
    const route = (p, q) => CW.route && CW.route.href ? CW.route.href(p, q) : '#' + p;

    el.innerHTML = `
    <div class="hm">
      <section class="hm-mast">
        <div class="hm-kick">The War of the Rebellion: Official Records of the Union and Confederate Armies</div>
        <h1 class="hm-h1">Every army and navy, both sides, day by day</h1>
        <p class="hm-lede">${nVol ? `Read so far: ${nf(nVol)} volume${nVol > 1 ? 's' : ''}${nPg ? `, ${nf(nPg)} pages` : ''}, every page read and verified. ` : ''}${nf(ev.length)} events, ${nf(nUnits)} units and ${nf(nLoc)} places of both sides, ${esc(CW.util.window ? CW.util.fmt(W.start) + ' to ' + CW.util.fmt(W.end) : yrs)}, moving day by day across the map and cited to the page.</p>
        <div class="hm-cta">
          <a class="btn btn-primary hm-go" href="${route('map', { date: W.first })}">Open the map</a>
          <a class="btn btn-quiet" href="#timeline">Browse the timeline</a>
        </div>
        <label class="hm-search"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5l3.5 3.5"/></svg><input type="search" placeholder="Find a unit, event, person or place…" aria-label="Search the records" autocomplete="off"><kbd>/</kbd></label>
      </section>
      <dl class="hm-stats">
        ${[[nUnits, 'units, both sides', 'units'], [nFight, 'battles, engagements & skirmishes', 'events'], [camps.length, 'campaigns', 'camps'], [nExp, 'expeditions, scouts & raids', 'ops'], [nProc, 'political & administrative proceedings', 'proceedings'], [st.commands || null, 'commands', 'cmds']]
          .filter(([n, , v]) => n || v === 'cmds').slice(0, 5).map(([n, l, v]) => `<a class="hm-stat" href="#${v}" data-k="${v.split('?')[0]}"><dt>${esc(l)}</dt><dd>${nf(n)}</dd></a>`).join('')}
      </dl>
      <section class="hm-sec" aria-labelledby="hm-otd-h">
        <div class="hm-sh"><h2 id="hm-otd-h">On this day</h2><span class="hm-sub">${widened ? 'The week of ' : ''}${MON[mm - 1]} ${dd}, ${yrs}</span></div>
        ${otd.length ? `<div class="hm-grid hm-grid-otd">${otd.map(([e]) => `
          <article class="card hm-card hm-otd">
            <div class="hm-yr">${esc(e[3].slice(0, 4))}<span>${esc(CW.util.fmt(e[3]).replace(/, \d{4}$/, ''))}</span></div>
            <h3><a href="#event/${encodeURIComponent(e[0])}?tab=events" data-ev="${esc(e[0])}">${esc(e[1])}</a></h3>
            <p class="hm-meta">${esc((CW.util.states && CW.util.states[e[5]]) || e[5] || '')}${lossTxt(e) ? ` · ${esc(lossTxt(e))}` : ''}</p>
            <a class="hm-lnk" href="${route('map', { date: e[3].slice(0, 10) })}">See it on the map →</a>
          </article>`).join('')}</div>` : `<p class="empty">No ${anyKind ? 'events' : 'engagements'} recorded around this date.</p>`}
      </section>
      ${camp.length ? `<section class="hm-sec" aria-labelledby="hm-camp-h">
        <div class="hm-sh"><h2 id="hm-camp-h">Featured campaigns</h2><a class="hm-more" href="#camps">All ${nf(camps.length)} campaigns →</a></div>
        <div class="hm-grid hm-grid-camp">${camp.map(({ i, c, blurb }) => `
          <article class="card hm-card hm-camp">
            <a class="hm-mm" data-camp="${i}" href="#campaign/${encodeURIComponent(c[0])}?tab=camps" aria-label="${esc(c[1])}" tabindex="-1"></a>
            <div class="hm-cb">
              <h3><a href="#campaign/${encodeURIComponent(c[0])}?tab=camps">${esc(c[1].replace(/\s*\(.*\)$/, ''))}</a></h3>
              <p class="hm-meta">${esc(CW.util.range(c[4], c[5]))}${c[9] ? ` · ${nf(c[9])} engagement${c[9] > 1 ? 's' : ''}` : c[8] ? ` · ${nf(c[8])} events` : ''}${c[10] ? ` · ${nf(c[10])} units` : ''}</p>
              <p class="hm-blurb">${esc(blurb)}</p>
              <a class="hm-lnk" href="${route('map', { camp: c[0], date: c[4] })}">Play on the map →</a>
            </div>
          </article>`).join('')}</div>
      </section>` : ''}
      ${regs.length ? `<section class="hm-sec" aria-labelledby="hm-reg-h">
        <div class="hm-sh"><h2 id="hm-reg-h">Most active units</h2><a class="hm-more" href="#units">All ${nf(nUnits)} units →</a></div>
        <div class="hm-grid hm-grid-reg">${regs.map(({ u, blurb }) => `
          <article class="card hm-card hm-reg">
            <h3><a href="#unit/${encodeURIComponent(u.id)}?tab=units">${esc(u.name)}</a></h3>
            <p class="hm-blurb">${esc(blurb)}</p>
            <dl class="hm-kv"><div><dt>Events</dt><dd>${nf((u.events || []).length)}</dd></div>${hasDeaths ? `<div><dt>Deaths</dt><dd>${nf(u.deaths)}</dd></div>` : ''}${hasSvc ? `<div><dt>Service</dt><dd>${esc((u.organized || '').slice(0, 4) || '?')}–${esc((u.musteredOut || '').slice(0, 4) || '?')}</dd></div>` : ''}${!hasDeaths || !hasSvc ? `<div><dt>Years</dt><dd>${esc((() => { const ys = (u.events || []).map(id => (CW.data.event(id) || {}).start).filter(Boolean).map(d => d.slice(0, 4)).sort(); return ys.length ? (ys[0] === ys[ys.length - 1] ? ys[0] : ys[0] + '–' + ys[ys.length - 1]) : '—'; })())}</dd></div>` : ''}</dl>
          </article>`).join('')}</div>
      </section>` : ''}
      <section class="hm-foot">
        <div><h2>How this was built</h2><p>${nVol ? `${nf(nVol)} volume${nVol > 1 ? 's' : ''} of the <i>Official Records</i>${nPg ? ` (${nf(nPg)} pages)` : ''} ${nVol > 1 ? 'were' : 'was'}` : 'The <i>Official Records</i> were'} read page by page, verified, and reconciled by reading into ${nf(ev.length)} events, ${nf(nUnits)} units and ${nf(nLoc)} places, each cited to its volume and page. Extraction, map and data by Parth Patel. Locations © OpenStreetMap contributors, ODbL.</p></div>
        <a class="btn" href="#data">Data &amp; method</a>
      </section>
    </div>`;
    if (CW.data.counts) CW.data.counts().then(c => {
      const b = el.querySelector('.hm-stat[data-k="cmds"]');
      if (b) { if (c.commands) b.querySelector('dd').textContent = nf(c.commands); else if (!st.commands) b.remove(); }
    });

    /* mini maps, lazily as they scroll in */
    const draw = a => { const i = +a.dataset.camp, c = camps[i]; const pts = [];
      (c[11] || []).forEach(ei => { const e = CW.data.event(ei); if (e && e.lat != null) pts.push({ lat: e.lat, lon: e.lon, w: e.major }); }); miniMap(a, pts); };
    const mms = [...el.querySelectorAll('.hm-mm')];
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { io.unobserve(x.target); draw(x.target); } }), { rootMargin: '200px' }); mms.forEach(a => io.observe(a)); }
    else mms.forEach(draw);

    /* the inline search hands off to the header search (one result list, one keyboard model) */
    const hs = el.querySelector('.hm-search input');
    const handoff = () => { const g = document.querySelector('#cw-search input, .srch input'); if (!g) return; const v = hs.value; hs.value = ''; g.value = v; g.focus(); if (v) g.dispatchEvent(new Event('input', { bubbles: true })); };
    hs.addEventListener('input', handoff);
    hs.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); handoff(); } });
    hs.addEventListener('focus', () => { if (matchMedia('(max-width: 767px)').matches) handoff(); });
  }

  const onShow = () => { el = document.getElementById('v-home'); if (!el) return; try { localStorage.setItem('cw.seenHome', '1'); } catch (e) {} CW.onReady(build); };
  CW.on('tab', v => { if (v === 'home') onShow(); });
  CW.onReady(() => { if (CW.currentTab() === 'home') onShow(); });
})();
