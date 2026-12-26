/* home.js: the landing page (#home): masthead, search, stat strip, On this day,
   featured campaigns (mini route maps), famous regiments. Built from CW.data only. */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => (n == null ? '—' : Number(n).toLocaleString());
  const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  /* featured campaigns and famous regiments are matched by name against the data (slugs are the converter's);
     anything not found is dropped and the list is topped up from the data itself */
  const FEATURED = [
    [/boston/i, 'Eleven months of siege lines around Boston, from Lexington to the British evacuation.'],
    [/canada|quebec/i, 'Montgomery and Arnold’s winter invasion of Canada, ending in the assault on Quebec.'],
    [/trenton|princeton/i, 'Washington’s crossing of the Delaware and the ten days that saved the cause.'],
    [/saratoga/i, 'Burgoyne’s march down the Hudson, stopped at Freeman’s Farm and Bemis Heights.'],
    [/philadelphia.*monmouth|monmouth|defense of philadelphia/i, 'Brandywine, Germantown, Valley Forge and the long road to Monmouth.'],
    [/greene/i, 'Greene’s southern campaign: Guilford Courthouse, Hobkirk’s Hill and Eutaw Springs.'],
    [/yorktown/i, 'The allied march south and the siege that ended the war’s main fighting.']
  ];
  const FAMOUS = [
    [/^1st Maryland/i, 'The Maryland Line held at Long Island and broke the British at Cowpens and Guilford.'],
    [/^1st Rhode Island/i, 'Rebuilt in 1778 with Black and Native American recruits; fought at Rhode Island and Yorktown.'],
    [/^Delaware Regiment|^Delaware/i, 'The “Blue Hen’s Chickens,” from Long Island to Camden and the southern campaign.'],
    [/^11th Virginia|Morgan/i, 'Morgan’s riflemen: Quebec, Saratoga and the light corps of the main army.'],
    [/Continental Artillery Regiment|^Knox/i, 'Knox’s gunners, who brought the Ticonderoga cannon to Dorchester Heights.'],
    [/^2d Continental Light Dragoons|^2nd Continental Light Dragoons/i, 'Sheldon’s dragoons, the longest-serving mounted regiment of the army.'],
    [/Lee'?s Legion|Lee’s Legion|Partisan Corps/i, '“Light-Horse Harry” Lee’s legion of horse and foot, Paulus Hook to Eutaw Springs.'],
    [/^1st New York/i, 'Served from the Canada invasion of 1775 to the trenches at Yorktown.'],
    [/^3d New Jersey/i, 'The “Jersey Greys”: Canada, Brandywine, Monmouth and Sullivan’s expedition.'],
    [/^14th Continental|Glover|Marblehead/i, 'Glover’s Marblehead mariners, who rowed the army off Long Island and across the Delaware.']
  ];

  let built = false, el = null;
  const unitByName = re => { const us = CW.data.units(); for (let i = 0; i < us.length; i++) if (re.test(us[i][0]) && !(CW.data.isPlaceholder && CW.data.isPlaceholder(us[i]))) return i; return -1; };

  /* tiny route map: states outline + campaign engagements, cropped to the action */
  let statesP = null;
  const proj = () => (CW.util.mainProjection ? CW.util.mainProjection() : d3.geoMercator().fitExtent([[10, 10], [965, 600]], { type: 'MultiPoint', coordinates: [[-92, 24], [-59, 48], [-92, 48], [-59, 24]] }));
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

    const usedC = new Set(), camp = [];
    for (const [re, blurb] of FEATURED) { const i = camps.findIndex((c, j) => !usedC.has(j) && re.test(c[1] || '') && c[3] !== 'record'); if (i >= 0) { usedC.add(i); camp.push({ i, c: camps[i], blurb }); } if (camp.length >= 6) break; }
    if (camp.length < 6) camps.map((c, i) => [c, i]).filter(([c, i]) => !usedC.has(i) && (c[9] || 0) > 0).sort((a, b) => (b[0][9] || 0) - (a[0][9] || 0)).slice(0, 6 - camp.length)
      .forEach(([c, i]) => camp.push({ i, c, blurb: `${nf(c[9])} engagements${c[2] ? ' in the ' + c[2] + ' theater' : ''}, ${CW.util.range(c[4], c[5])}.` }));
    const usedU = new Set(), regs = [];
    for (const [re, blurb] of FAMOUS) { const i = unitByName(re); if (i >= 0 && !usedU.has(i)) { usedU.add(i); regs.push({ u: CW.data.unit(i), blurb }); } if (regs.length >= 6) break; }
    if (regs.length < 6) CW.data.units().map((u, i) => [u, i]).filter(([u, i]) => !usedU.has(i) && !(CW.data.isPlaceholder && CW.data.isPlaceholder(u))).map(([u, i]) => CW.data.unit(i)).filter(u => (u.events || []).length)
      .sort((a, b) => b.events.length - a.events.length).slice(0, 6 - regs.length).forEach(u => regs.push({ u, blurb: `${nf(u.events.length)} engagements linked by campaign and place.` }));
    const route = (p, q) => CW.route && CW.route.href ? CW.route.href(p, q) : '#' + p;

    el.innerHTML = `
    <div class="hm">
      <section class="hm-mast">
        <div class="hm-kick">Robert K. Wright, <i>The Continental Army</i> · Howard H. Peckham, <i>The Toll of Independence</i> · Francis B. Heitman, <i>Historical Register</i></div>
        <h1 class="hm-h1">Every Continental regiment, every engagement</h1>
        <p class="hm-lede">The Revolutionary War, 1775–1783, from three standard references: Wright’s lineages and commands of the Continental Army, Peckham’s count of every engagement with American losses and Heitman’s register of its officers, moving day by day across the map, cited to the page.</p>
        <div class="hm-cta">
          <a class="btn btn-primary hm-go" href="${route('map', { date: '1775-04-19' })}">Open the map</a>
          <a class="btn btn-quiet" href="#timeline">Browse the timeline</a>
        </div>
        <label class="hm-search"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5l3.5 3.5"/></svg><input type="search" placeholder="Find a regiment, battle, commander or place…" aria-label="Search the site" autocomplete="off"><kbd>/</kbd></label>
      </section>
      <dl class="hm-stats">
        ${[[nUnits, 'regiments, corps & companies', 'units'], [nFight, 'battles, engagements & skirmishes', 'events'], [camps.length, 'campaigns', 'camps'], [nExp, 'raids', 'ops'], [null, 'commands', 'browse?e=commands']]
          .map(([n, l, v]) => `<a class="hm-stat" href="#${v}" data-k="${v.split('?')[0]}"><dt>${esc(l)}</dt><dd>${nf(n)}</dd></a>`).join('')}
      </dl>
      <section class="hm-sec" aria-labelledby="hm-otd-h">
        <div class="hm-sh"><h2 id="hm-otd-h">On this day</h2><span class="hm-sub">${widened ? 'The week of ' : ''}${MON[mm - 1]} ${dd}, 1775–1783</span></div>
        ${otd.length ? `<div class="hm-grid hm-grid-otd">${otd.map(([e]) => `
          <article class="card hm-card hm-otd">
            <div class="hm-yr">${esc(e[3].slice(0, 4))}<span>${esc(CW.util.fmt(e[3]).replace(/, \d{4}$/, ''))}</span></div>
            <h3><a href="#event/${encodeURIComponent(e[0])}?tab=events" data-ev="${esc(e[0])}">${esc(e[1])}</a></h3>
            <p class="hm-meta">${esc((CW.util.states && CW.util.states[e[5]]) || e[5] || '')}${loss(e) ? ` · ${nf(loss(e))} American losses` : ''}</p>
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
        <div><h2>How this was built</h2><p>Three books were read by AI agents, cross-checked and merged: Wright’s <i>The Continental Army</i> (1983, 2006 printing, public domain) for regiments, commands and orders of battle; Peckham’s <i>The Toll of Independence</i> (1974) for engagements and American losses; and Heitman’s <i>Historical Register of Officers of the Continental Army</i> (1914, public domain) for generals, field officers, and the officers killed, wounded and captured. Together they give <span data-stat="events">${nf(st.events || ev.length)}</span> events and <span data-stat="units">${nf(nUnits)}</span> units, each cited to its page.</p></div>
        <a class="btn" href="#data">Data &amp; method</a>
      </section>
    </div>`;
    if (CW.data.counts) CW.data.counts().then(c => {
      const a = el.querySelector('.hm-stat[data-k="browse"]');
      if (a && c.commands != null) { a.querySelector('dd').textContent = nf(c.commands); if (c.commandsCSA) a.querySelector('dt').innerHTML = `commands <small class="hm-sub">incl. ${nf(c.commandsCSA)} British</small>`; }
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

  const onShow = () => { el = document.getElementById('v-home'); if (!el) return; try { localStorage.setItem('rw2.seenHome', '1'); } catch (e) {} CW.onReady(build); };
  CW.on('tab', v => { if (v === 'home') onShow(); });
  CW.onReady(() => { if (CW.currentTab() === 'home') onShow(); });
})();
