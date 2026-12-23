/* home.js: the landing page (#home): masthead, search, stat strip, On this day,
   featured campaigns (mini route maps), famous regiments. Built from CW.data only. */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => (n == null ? '—' : Number(n).toLocaleString());
  const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  const FEATURED = [
    ['gettysburg-1863', 'The high-water mark: Lee’s second invasion of the North, turned back in Pennsylvania.'],
    ['vicksburg-1863', 'Grant’s river campaign that opened the Mississippi and split the Confederacy.'],
    ['atlanta-1864', 'Sherman’s four-month advance on the rail hub of the Deep South.'],
    ['overland-1864', 'Grant and Lee locked in six weeks of continuous fighting from the Wilderness to Petersburg.'],
    ['peninsula-1862', 'McClellan’s amphibious drive up the Virginia Peninsula toward Richmond.'],
    ['maryland-1862', 'Antietam, the bloodiest single day of the war.']
  ];
  const FAMOUS = [
    ['20th Maine Infantry', 'Held the far left of the Union line on Little Round Top, July 2, 1863.'],
    ['54th Massachusetts Colored Infantry', 'Led the assault on Fort Wagner, July 18, 1863.'],
    ['1st Minnesota Infantry', 'Its charge on July 2 at Gettysburg bought minutes at a terrible price.'],
    ['6th Wisconsin Infantry', 'Iron Brigade: the railroad cut at Gettysburg, July 1, 1863.'],
    ['24th Michigan Infantry', 'Iron Brigade: lost heavily in McPherson’s Woods at Gettysburg.'],
    ['5th New York Infantry', 'Duryée’s Zouaves, cut down at Second Bull Run in ten minutes.']
  ];

  let built = false, el = null;
  const unitByName = name => { const us = CW.data.units(); for (let i = 0; i < us.length; i++) if (us[i][0] === name) return i; return -1; };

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

    /* On this day: same month-day; widen to the week around it if the day is quiet */
    const pick = days => { const keys = new Set(days); return ev.map((e, i) => [e, i]).filter(([e]) => e[14] === 0 && e[3] && e[3].length >= 10 && keys.has(e[3].slice(5, 10))); };
    let otd = pick([md(mm, dd)]), widened = false;
    if (otd.length < 4) { const ks = []; for (let o = -3; o <= 3; o++) { const t = new Date(2001, mm - 1, dd + o); ks.push(md(t.getMonth() + 1, t.getDate())); } otd = pick(ks); widened = true; }
    otd.sort((a, b) => (b[0][12] || 0) * 20 + loss(b[0]) - ((a[0][12] || 0) * 20 + loss(a[0])));
    otd = otd.slice(0, 6).sort((a, b) => a[0][3].localeCompare(b[0][3]));

    const camp = FEATURED.map(([id, blurb]) => { const i = CW.data.campaignIndex(id); return i == null ? null : { i, c: camps[i], blurb }; }).filter(Boolean);
    const regs = FAMOUS.map(([name, blurb]) => { const i = unitByName(name); return i < 0 ? null : { u: CW.data.unit(i), blurb }; }).filter(Boolean);
    const route = (p, q) => CW.route && CW.route.href ? CW.route.href(p, q) : '#' + p;

    el.innerHTML = `
    <div class="hm">
      <section class="hm-mast">
        <div class="hm-kick">A Compendium of the War of the Rebellion · Frederick H. Dyer, 1908</div>
        <h1 class="hm-h1">Every Union regiment, every fight</h1>
        <p class="hm-lede">Forty years of Dyer’s research as open data: every regiment’s service, every engagement and campaign, moving day by day across the map, cited to the page.</p>
        <div class="hm-cta">
          <a class="btn btn-primary hm-go" href="${route('map', { date: '1861-04-12' })}">Open the map</a>
          <a class="btn btn-quiet" href="#timeline">Browse the timeline</a>
        </div>
        <label class="hm-search"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5l3.5 3.5"/></svg><input type="search" placeholder="Find a regiment, battle, commander or place…" aria-label="Search the compendium" autocomplete="off"><kbd>/</kbd></label>
      </section>
      <dl class="hm-stats">
        ${[[nUnits, 'regiments, batteries & companies', 'units'], [nFight, 'battles, engagements & skirmishes', 'events'], [camps.length, 'campaigns', 'camps'], [nExp, 'expeditions, scouts & raids', 'ops'], [null, 'commands', 'browse?e=commands']]
          .map(([n, l, v]) => `<a class="hm-stat" href="#${v}" data-k="${v.split('?')[0]}"><dt>${esc(l)}</dt><dd>${nf(n)}</dd></a>`).join('')}
      </dl>
      <section class="hm-sec" aria-labelledby="hm-otd-h">
        <div class="hm-sh"><h2 id="hm-otd-h">On this day</h2><span class="hm-sub">${widened ? 'The week of ' : ''}${MON[mm - 1]} ${dd}, 1861–1865</span></div>
        ${otd.length ? `<div class="hm-grid hm-grid-otd">${otd.map(([e]) => `
          <article class="card hm-card hm-otd">
            <div class="hm-yr">${esc(e[3].slice(0, 4))}<span>${esc(CW.util.fmt(e[3]).replace(/, \d{4}$/, ''))}</span></div>
            <h3><a href="#event/${encodeURIComponent(e[0])}?tab=events" data-ev="${esc(e[0])}">${esc(e[1])}</a></h3>
            <p class="hm-meta">${esc((CW.util.states && CW.util.states[e[5]]) || e[5] || '')}${loss(e) ? ` · ${nf(loss(e))} Union losses` : ''}</p>
            <a class="hm-lnk" href="${route('map', { date: e[3].slice(0, 10) })}">See it on the map →</a>
          </article>`).join('')}</div>` : '<p class="empty">No engagements recorded around this date.</p>'}
      </section>
      <section class="hm-sec" aria-labelledby="hm-camp-h">
        <div class="hm-sh"><h2 id="hm-camp-h">Featured campaigns</h2><a class="hm-more" href="#camps">All ${nf(camps.length)} campaigns →</a></div>
        <div class="hm-grid hm-grid-camp">${camp.map(({ i, c, blurb }) => `
          <article class="card hm-card hm-camp">
            <a class="hm-mm" data-camp="${i}" href="#campaign/${encodeURIComponent(c[0])}?tab=camps" aria-label="${esc(c[1])}" tabindex="-1"></a>
            <div class="hm-cb">
              <h3><a href="#campaign/${encodeURIComponent(c[0])}?tab=camps">${esc(c[1].replace(/\s*\(.*\)$/, ''))}</a></h3>
              <p class="hm-meta">${esc(CW.util.range(c[4], c[5]))} · ${nf(c[9] || c[8])} engagements · ${nf(c[10])} units</p>
              <p class="hm-blurb">${esc(blurb)}</p>
              <a class="hm-lnk" href="${route('map', { camp: c[0], date: c[4] })}">Play on the map →</a>
            </div>
          </article>`).join('')}</div>
      </section>
      <section class="hm-sec" aria-labelledby="hm-reg-h">
        <div class="hm-sh"><h2 id="hm-reg-h">Famous regiments</h2><a class="hm-more" href="#units">All ${nf(nUnits)} units →</a></div>
        <div class="hm-grid hm-grid-reg">${regs.map(({ u, blurb }) => `
          <article class="card hm-card hm-reg">
            <h3><a href="#unit/${encodeURIComponent(u.id)}?tab=units">${esc(u.name)}</a></h3>
            <p class="hm-blurb">${esc(blurb)}</p>
            <dl class="hm-kv"><div><dt>Engagements</dt><dd>${nf((u.events || []).length)}</dd></div><div><dt>Deaths</dt><dd>${nf(u.deaths)}</dd></div><div><dt>Service</dt><dd>${esc((u.organized || '').slice(0, 4) || '?')}–${esc((u.musteredOut || '').slice(0, 4) || '?')}</dd></div></dl>
          </article>`).join('')}</div>
      </section>
      <section class="hm-foot">
        <div><h2>How this was built</h2><p>The three volumes of Dyer’s <i>Compendium</i> (4,945 pages) were read by AI agents, cross-checked, merged and curated into <span data-stat="events">${nf(st.events || ev.length)}</span> events, <span data-stat="units">${nf(nUnits)}</span> units and ${nf(st.service)} service records, each cited to its page.</p></div>
        <a class="btn" href="#data">Data &amp; method</a>
      </section>
    </div>`;
    if (CW.data.counts) CW.data.counts().then(c => {
      const a = el.querySelector('.hm-stat[data-k="browse"]');
      if (a && c.commands != null) { a.querySelector('dd').textContent = nf(c.commands); if (c.commandsCSA) a.querySelector('dt').innerHTML = `commands <small class="hm-sub">incl. ${nf(c.commandsCSA)} Confederate</small>`; }
      if (c.events != null) el.querySelectorAll('[data-stat="events"]').forEach(x => { x.textContent = nf(c.events); });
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
