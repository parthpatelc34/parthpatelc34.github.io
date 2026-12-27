/* browse.js: "Browse all data" (#browse). An index of every entity with counts, and a full paginated table per entity,
   read from the static paged browse data in x/b/ (BROWSE_DATA.md, BROWSE_DATA_CSA.md).
   URL: #browse?e=<entity>&s=<sort>&p=<page>&z=<page size>&q=<search>&f-<facet>=<value>
   - No filter: one x/b page (or a few) per screen, straight from the server pages of the chosen sort.
   - One facet, default sort: the x/b/<e>/f/<facet>/<value>/ pages.
   - Several facets, a search, or a facet with another sort: that facet's pages (or every page) are loaded once,
     then filtered and sorted here.
   Also registers the #csa/<id> detail (Confederate nodes and persons from x/csa/). */
(function () {
  'use strict';
  const CW = window.CW;
  const B = 'x/b/';
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const pl = (n, w) => (n ? nf(n) + ' ' + w + (+n === 1 ? '' : 's') : '');
  const nf = n => (n == null || n === '' ? '' : Number(n).toLocaleString());
  const SIZES = [25, 50, 100, 200];
  const cache = new Map();
  const get = (u, n = 0) => fetch(u).then(r => { if (!r.ok) throw new Error(r.status + ' ' + u); return r.json(); }).catch(e => { if (n < 2 && !/^4/.test(e.message)) return new Promise(res => setTimeout(res, 300 * (n + 1))).then(() => get(u, n + 1)); throw e; });
  const J = u => { if (!cache.has(u)) cache.set(u, get(u).catch(e => { cache.delete(u); throw e; })); return cache.get(u); };
  const pageUrl = (e, path, n) => `${B}${e}/${path}page-${String(n).padStart(4, '0')}.json`;
  const U = () => CW.util;
  const stN = s => (U().states && U().states[s]) || s || '';
  const lab = s => (U().label ? U().label(s) : String(s ?? '').replace(/_/g, ' '));
  const th = s => (U().theater ? U().theater(s) : lab(s));
  const fmt = s => (s ? U().fmt(s) : '');
  const rng = (a, b) => (a || b ? (a && b && a !== b ? U().range(a, b) : fmt(a || b)) : '');
  const sideL = s => (U().sideText ? U().sideText(s) : s === 'USA' ? 'Union' : s === 'CSA' ? 'Confederate' : lab(s));
  const campName = id => { if (!id) return ''; const c = CW.data.campaign && CW.data.campaign(id); return c ? c.name : id; };

  const DESC = {
    units: 'Every regiment, battery and company, with its state, arm, service dates and engagement count.',
    events: 'Every battle, skirmish, expedition, movement and administrative record, in date order.',
    campaigns: 'Campaigns and named operations, with their theaters, dates and engagements.',
    persons: 'Commanders and other persons named in the records, on both sides.',
    commands: 'Armies, departments, districts, formations and posts of both sides.',
    vessels: 'Union and Confederate ships named in the naval records.',
    locations: 'Every place named in the records, with the events fought there. Open one for its page and map.',
    govs: 'Governments, departments, offices, conventions and other bodies named in the records, on both sides.'
  };
  /* client-side sort for non-default sorts: [column, direction] */
  const SORTC = { name: ['name', 1], events: ['ev', -1], deaths: ['deaths', -1], organized: ['org', 1], date: ['d0', 1], losses: ['ua', -1], units: ['units', -1], commands: ['cmds', -1], state: ['state', 1], echelon: ['echelon', 1] };

  /* ---------- columns per entity ---------- */
  function columns(e, m) {
    const ci = {}; m.cols.forEach((c, i) => { ci[c] = i; });
    const g = (r, c) => (ci[c] == null ? null : r[ci[c]]);
    const der = (r, c, html) => { const d = g(r, 'der'); return d && String(d).split(',').includes(c) && html ? `<i class="bw-der" title="derived: computed, not recorded">${html}</i>` : html; };
    const T = (key, label, f, o = {}) => Object.assign({ key, label, sort: false, value: r => f(r), render: r => esc(f(r)) }, o);
    const N = (key, label, c, o = {}) => T(key, label, r => g(r, c), Object.assign({ align: 'num', width: '96px', render: r => nf(g(r, c)), priority: 2 }, o));
    const name = (l, o = {}) => T('name', l, r => g(r, 'name'), Object.assign({ primary: true, render: r => `<a href="#" class="bw-a">${esc(g(r, 'name'))}</a>${g(r, 'dt') === 'csa' ? ' <span class="badge c bw-csa">CSA record</span>' : ''}` }, o));
    const side = () => T('side', 'Side', r => sideL(g(r, 'side')), { width: '170px', render: r => U().sideBadges ? U().sideBadges(g(r, 'side')) : esc(sideL(g(r, 'side'))), priority: 2 });
    switch (e) {
      case 'units': return [name('Unit'), ...(m.cols.includes('side') ? [side()] : []), T('state', 'State', r => stN(g(r, 'state')), { width: '130px', priority: 2 }), T('arm', 'Arm', r => lab(g(r, 'arm')), { width: '150px', priority: 2 }),
        T('ech', 'Echelon', r => lab(g(r, 'echelon')), { width: '150px', priority: 3 }), T('org', 'Organized', r => fmt(g(r, 'org')), { align: 'date', width: '120px', render: r => der(r, 'org', esc(fmt(g(r, 'org')))), priority: 3 }),
        T('out', 'Mustered out', r => fmt(g(r, 'out')), { align: 'date', width: '120px', priority: 3 }), N('ev', 'Events', 'ev', { text: r => pl(g(r, 'ev'), 'event') }), N('deaths', 'Deaths', 'deaths', { title: 'Deaths as the records give them; a dash where they give none', render: r => g(r, 'deaths') != null ? nf(g(r, 'deaths')) : '<span class="cwt-none" title="Not recorded">–</span>', text: r => g(r, 'deaths') ? nf(g(r, 'deaths')) + ' died' : '' })];
      case 'events': return [T('date', 'Dates', r => rng(g(r, 'd0'), g(r, 'd1')), { align: 'date', width: '172px', priority: 2 }), name('Event'),
        T('type', 'Type', r => lab(g(r, 'type')), { width: '130px', priority: 2 }), T('state', 'State', r => stN(g(r, 'state')), { width: '120px', render: r => der(r, 'state', esc(stN(g(r, 'state')))), priority: 2 }),
        ...(m.cols.includes('sides') ? [T('sides', 'Sides', r => sideL(g(r, 'sides')), { width: '170px', render: r => U().sideBadges ? U().sideBadges(g(r, 'sides')) : esc(sideL(g(r, 'sides'))), priority: 3 })] : []),
        ...(m.cols.includes('ua') ? [N('ua', 'Union losses', 'ua', { width: '112px', text: r => g(r, 'ua') ? nf(g(r, 'ua')) + ' lost' : '' })] : []),
        ...(m.cols.includes('oa') ? [N('oa', 'Confederate losses', 'oa', { width: '124px', text: r => g(r, 'oa') ? nf(g(r, 'oa')) + ' lost' : '', priority: 3 })] : []),
        N('units', 'Units', 'units', { width: '76px', priority: 3 }),
        T('cp', 'Campaign', r => campName(g(r, 'cp')), { width: '22%', priority: 3 })];
      case 'campaigns': return [T('date', 'Dates', r => rng(g(r, 'd0'), g(r, 'd1')), { align: 'date', width: '190px', priority: 2 }), name('Campaign'),
        T('th', 'Theater', r => th(g(r, 'theater')), { width: '160px', priority: 2 }), T('kind', 'Kind', r => lab(g(r, 'kind')), { width: '120px', priority: 3 }),
        T('states', 'States', r => String(g(r, 'states') || '').split(';').filter(Boolean).join(', '), { width: '14%', priority: 3 }), N('ev', 'Events', 'ev'), N('units', 'Units', 'units', { priority: 3 })];
      case 'persons': return [name('Name'), side(), T('branch', 'Branch', r => lab(g(r, 'branch')), { width: '110px', priority: 3 }), T('rank', 'Rank', r => g(r, 'rank') || '', { width: '22%', priority: 2 }),
        T('fate', 'Fate', r => lab(g(r, 'fate')), { width: '130px', priority: 3 }), N('cmds', 'Commands', 'cmds', { width: '104px', text: r => pl(g(r, 'cmds'), 'command') })];
      case 'commands': return [name('Formation'), T('ech', 'Echelon', r => lab(g(r, 'echelon')), { width: '140px', priority: 2 }), side(),
        T('period', 'Period', r => rng(g(r, 'd0'), g(r, 'd1')), { align: 'date', width: '190px', render: r => der(r, 'd0', esc(rng(g(r, 'd0'), g(r, 'd1')))), priority: 3 }),
        T('th', 'Theater', r => th(g(r, 'theater')), { width: '170px', priority: 2 }), N('comp', 'Parts', 'comp', { width: '76px', priority: 3 }), N('cmdrs', 'Commanders', 'cmdrs', { width: '110px', priority: 3 })];
      case 'vessels': return [name('Ship'), side(), T('svc', 'Service', r => lab(g(r, 'service') || ''), { width: '100px', priority: 2 }), T('type', 'Type', r => lab(g(r, 'type')), { width: '150px', priority: 2 }),
        T('guns', 'Guns', r => g(r, 'guns') || '', { width: '70px', align: 'num', priority: 3 }), T('tons', 'Tons', r => g(r, 'tons') || '', { width: '80px', align: 'num', priority: 3 }),
        T('fate', 'Fate', r => lab(g(r, 'fate')), { width: '120px', priority: 3 }), N('ev', 'Events', 'ev', { width: '80px' })];
      case 'locations': return [T('name', 'Place', r => g(r, 'name'), { primary: true, render: r => `<a href="#" class="bw-a">${esc(g(r, 'name'))}</a>` }),
        T('state', 'State', r => stN(g(r, 'state')), { width: '130px', priority: 2 }), T('county', 'County', r => g(r, 'county') || '', { width: '140px', priority: 3 }),
        T('type', 'Type', r => lab(g(r, 'type')), { width: '120px', priority: 2 }), N('ev', 'Events', 'ev', { width: '80px' }), N('mentions', 'Mentions', 'mentions', { width: '96px', priority: 3 }),
        T('map', 'Map', r => '', { width: '110px', render: r => g(r, 'lat') != null ? `<span class="bw-map">${(+g(r, 'lat')).toFixed(2)}, ${(+g(r, 'lon')).toFixed(2)}</span>` : '<span class="cwt-mute">no coordinates</span>', text: r => g(r, 'lat') != null ? 'on map' : '', priority: 2 })];
      case 'govs': return [name('Name'), T('kind', 'Kind', r => lab(g(r, 'kind')), { width: '190px', priority: 2 }), side(),
        T('state', 'State', r => stN(g(r, 'state')), { width: '130px', priority: 3 }), N('n', 'Mentions', 'n', { width: '100px' })];
    }
    return m.cols.map(c => T(c, c, r => g(r, c)));
  }

  /* ---------- filtering helpers ---------- */
  function facetTest(e, m, key) {
    const ci = c => m.cols.indexOf(c);
    if (key === 'year') { const i = ci(e === 'units' ? 'org' : 'd0'); return (r, v) => String(r[i] || '').slice(0, 4) === v; }
    if (key === 'geo') { const i = ci('lat'); return (r, v) => (r[i] != null ? 'yes' : 'no') === v; }
    if (e === 'campaigns' && key === 'state') { const i = ci('states'); return (r, v) => (v === '' ? !r[i] : String(r[i] || '').split(';').includes(v)); }
    const i = ci(key);
    return (r, v) => String(r[i] ?? '') === v;
  }
  function facetLabel(e, key, v) {
    if (v === '') return 'Unknown';
    if (key === 'state') return stN(v);
    if (key === 'cp') return campName(v);
    if (key === 'theater') return th(v);
    if (key === 'side') return sideL(v);
    if (key === 'geo') return v === 'yes' ? 'Has coordinates' : 'No coordinates';
    if (key === 'service') return v;
    return lab(v);
  }
  async function all(e, path, pages, onProg) {
    const out = new Array(pages); let done = 0, next = 1;
    const work = async () => { while (next <= pages) { const n = next++; out[n - 1] = (await J(pageUrl(e, path, n))).rows; done++; onProg && onProg(done, pages); } };
    await Promise.all(Array.from({ length: Math.min(6, pages) }, work));
    return out.flat();
  }
  async function range(e, path, a, b) {
    const p0 = Math.floor(a / 100) + 1, p1 = Math.floor((b - 1) / 100) + 1, ps = [];
    for (let n = p0; n <= p1; n++) ps.push(J(pageUrl(e, path, n)));
    const rows = (await Promise.all(ps)).flatMap(p => p.rows);
    const off = (p0 - 1) * 100; return rows.slice(a - off, b - off);
  }

  /* ---------- view ---------- */
  let sec = null, tok = 0, TB = null;
  const readState = q => {
    const g = k => (q.get ? q.get(k) : q[k]);
    const f = {}; (q.forEach ? [...q.keys()] : Object.keys(q)).forEach(k => { if (k.startsWith('f-')) f[k.slice(2)] = g(k); });
    return { e: g('e') || '', s: g('s') || '', p: Math.max(1, +g('p') || 1), z: SIZES.includes(+g('z')) ? +g('z') : 100, q: g('q') || '', l: /^[A-Z#]$/.test(g('l') || '') ? g('l') : '', f };
  };
  let ST = { e: '', s: '', p: 1, z: 100, q: '', l: '', f: {} };
  function go(patch, push = true) {
    const n = Object.assign({}, ST, patch);
    if (patch.f) n.f = patch.f;
    const cur = CW.route.current().params || {}, params = {};
    Object.keys(cur).forEach(k => { if (k.startsWith('f-')) params[k] = null; });
    params.e = n.e || null; params.s = n.s || null; params.p = n.p > 1 ? n.p : null; params.z = n.z !== 100 ? n.z : null; params.q = n.q || null; params.l = n.l || null;
    Object.entries(n.f).forEach(([k, v]) => { if (v != null) params['f-' + k] = v; });
    CW.route.go({ path: 'browse', params }, { replace: !push });
  }

  async function renderIndex() {
    const t = ++tok;
    sec.innerHTML = `<div class="bw"><header class="bw-h"><h2>Browse all data</h2><p class="meta">Every record in the dataset, listed in full and page by page. Pick a collection to page through it, sort it, filter it by facet, or search inside it. The search box at the top searches everything at once.</p></header><div class="bw-cards"><p class="meta">Loading…</p></div></div>`;
    const ix = await J(B + 'index.json').catch(() => null);
    if (t !== tok) return;
    const box = sec.querySelector('.bw-cards');
    if (!ix || !(ix.entities || []).length) { box.innerHTML = '<p class="empty">There are no browse pages in this dataset yet. The tables under Fighting, Armies, Navy and Government list every record, and the search box at the top searches everything.</p>'; return; }
    const total = ix.entities.reduce((a, x) => a + x.total, 0);
    box.innerHTML = ix.entities.map(x => `<a class="bw-card card" href="${CW.route.href('browse', { e: x.key })}" data-e="${esc(x.key)}"><span class="bw-k">${esc(x.label)}</span><b class="bw-n">${nf(x.total)}</b><span class="bw-d">${esc(DESC[x.key] || '')}</span><span class="bw-p">${nf(x.pages)} pages · ${ix.page_size} per page</span></a>`).join('') +
      `<p class="meta bw-tot">${nf(total)} records in ${ix.entities.length} collections.</p>`;
  }

  async function renderEntity() {
    const t = ++tok, e = ST.e;
    let m;
    try { m = await J(`${B}${e}/meta.json`); } catch (err) { sec.innerHTML = `<div class="bw"><p class="empty">No collection “${esc(e)}”. <a href="#browse">All data</a></p></div>`; return; }
    if (t !== tok) return;
    m.sorts = m.sorts || []; m.facets = m.facets || []; m.cols = m.cols || [];
    if (!m.sorts.length) { sec.innerHTML = `<div class="bw"><p class="empty">The collection “${esc(e)}” has no pages. <a href="#browse">All data</a></p></div>`; return; }
    const defSort = m.sorts.find(s => s.default) || m.sorts[0];
    const sort = m.sorts.find(s => s.key === ST.s) || defSort;
    const F = Object.entries(ST.f).filter(([k, v]) => v != null && m.facets.some(f => f.key === k));
    if (!sec.querySelector(`.bw[data-e="${e}"]`)) {
      sec.innerHTML = `<div class="bw" data-e="${esc(e)}"><nav class="bw-crumb"><a href="#browse">All data</a> <span aria-hidden="true">›</span></nav>
        <header class="bw-h"><h2>${esc(m.label)}</h2><p class="meta">${esc(DESC[e] || '')}</p></header>
        <div class="bw-bar cwt-bar">
          <label class="cwt-search"><span class="sr-only">Search ${esc(m.label)}</span><svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m10.5 10.5 4 4" stroke="currentColor" stroke-width="1.6"/></svg><input type="search" class="bw-q" placeholder="Search ${esc(m.label.toLowerCase())}…" autocomplete="off" spellcheck="false"></label>
          <label class="cwt-chip${sort !== defSort ? ' is-on' : ''}"><span class="cwt-chip-l">Sort</span><select class="bw-s" aria-label="Sort">${m.sorts.map(s => `<option value="${esc(s.key)}">${esc(s.label)}</option>`).join('')}</select></label>
          ${m.facets.map(f => `<label class="cwt-chip" data-f="${esc(f.key)}"><span class="cwt-chip-l">${esc(f.label)}</span><select class="bw-f" data-f="${esc(f.key)}" aria-label="${esc(f.label)}"><option value="__all">All</option>${f.values.map(v => `<option value="${esc(v.v)}">${esc(facetLabel(e, f.key, v.v))} (${nf(v.n)})</option>`).join('')}</select></label>`).join('')}
          <span class="cwt-count bw-count" aria-live="polite"></span>
        </div>
        <nav class="cwt-az bw-az" aria-label="Jump to letter" hidden></nav>
        <div class="bw-tw"></div>
        <nav class="cwt-pager bw-pg" aria-label="Pages" hidden></nav></div>`;
      const root = sec.querySelector('.bw');
      let qt = 0;
      root.querySelector('.bw-q').addEventListener('input', ev => { clearTimeout(qt); qt = setTimeout(() => go({ q: ev.target.value.trim(), p: 1 }, false), 350); });
      root.querySelector('.bw-s').addEventListener('change', ev => go({ s: ev.target.value === defSort.key ? '' : ev.target.value, p: 1, l: '' }));
      root.querySelectorAll('.bw-f').forEach(s => s.addEventListener('change', () => { const f = Object.assign({}, ST.f); if (s.value === '__all') delete f[s.dataset.f]; else f[s.dataset.f] = s.value; go({ f, p: 1 }); }));
      root.querySelector('.bw-pg').addEventListener('click', ev => { const b = ev.target.closest('button[data-p]'); if (b && !b.disabled) { go({ p: +b.dataset.p }); root.scrollIntoView({ block: 'start' }); } });
      root.querySelector('.bw-pg').addEventListener('change', ev => { if (ev.target.matches('.cwt-psize')) go({ z: +ev.target.value, p: 1 }); });
      root.querySelector('.bw-count').addEventListener('click', ev => { if (ev.target.closest('.cwt-clear')) go({ f: {}, q: '', l: '', p: 1 }); });
      root.querySelector('.bw-az').addEventListener('click', ev => { const b = ev.target.closest('button[data-l]'); if (b) go({ l: b.dataset.l, p: 1 }); });
      const cols = columns(e, m), ci = c => m.cols.indexOf(c);
      TB = CW.table.mount(root.querySelector('.bw-tw'), { id: 'bw-' + e, bar: false, paged: false, url: false, columns: cols, rows: [], loading: true, noun: [m.label.toLowerCase(), m.label.toLowerCase()], label: m.label,
        empty: 'Nothing matches these filters.', emptyAll: 'Nothing matches these filters.', onRow: r => openRow(e, m, r, ci) });
    }
    const root = sec.querySelector('.bw');
    const qi = root.querySelector('.bw-q'); if (document.activeElement !== qi) qi.value = ST.q;
    root.querySelector('.bw-s').value = sort.key;
    root.querySelectorAll('.bw-f').forEach(s => { const v = ST.f[s.dataset.f]; s.value = v == null ? '__all' : v; if (s.value !== (v == null ? '__all' : v)) s.value = '__all'; s.closest('.cwt-chip').classList.toggle('is-on', v != null); });
    const cnt = root.querySelector('.bw-count'), pg = root.querySelector('.bw-pg'), az = root.querySelector('.bw-az');
    TB.setLoading(true); cnt.textContent = 'Loading…';
    const z = ST.z;
    let total, rows, alphaFirst = null;
    const fv = F.length === 1 ? m.facets.find(f => f.key === F[0][0]).values.find(v => v.v === F[0][1]) : null;
    const client = !!ST.q || F.length > 1 || (F.length === 1 && (sort !== defSort || (fv && fv.pages <= 10)));
    const UB = e === 'units' && m.cols.includes('state') && m.facets.some(f => f.key === 'state');
    try {
      if (UB) {
        /* units: letters filter by STATE name; units with no state (U.S. forces, unknown) by their own name */
        const si = m.cols.indexOf('state'), ni = m.cols.indexOf('name'), sf = m.facets.find(f => f.key === 'state');
        const nost = v => !v || v === 'US';
        const uL = r => nost(r[si]) ? nameL(r[ni]) : letter(stN(r[si]));
        const loadF = v => all(e, v.path, v.pages);
        const extra = sf.values.filter(v => nost(v.v));
        const exRows = (await Promise.all(extra.map(loadF))).flat();
        if (t !== tok) return;
        alphaFirst = {}; sf.values.forEach(v => { if (!nost(v.v)) alphaFirst[letter(stN(v.v))] = 1; }); exRows.forEach(r => { alphaFirst[uL(r)] = 1; });
        if (ST.l && !(ST.l in alphaFirst)) ST.l = '';
      }
      if (UB && ST.l) {
        const si = m.cols.indexOf('state'), ni = m.cols.indexOf('name'), sf = m.facets.find(f => f.key === 'state');
        const nost = v => !v || v === 'US';
        const uL = r => nost(r[si]) ? nameL(r[ni]) : letter(stN(r[si]));
        const vs = sf.values.filter(v => nost(v.v) || letter(stN(v.v)) === ST.l);
        let all_ = (await Promise.all(vs.map(v => all(e, v.path, v.pages)))).flat();
        if (t !== tok) return;
        const tests = F.map(([k, v]) => [facetTest(e, m, k), v]);
        const qs = ST.q.toLowerCase().split(/\s+/).filter(Boolean);
        const strCols = m.cols.map((c, i) => [c, i]).filter(([c]) => !['id', 'sh', 'dt', 'der', 'lat', 'lon'].includes(c)).map(x => x[1]);
        all_ = all_.filter(r => uL(r) === ST.l && tests.every(([f, v]) => f(r, v)) && (!qs.length || (() => { const s = strCols.map(i => r[i] ?? '').join(' ').toLowerCase() + ' ' + stN(r[si] || '').toLowerCase(); return qs.every(q => s.includes(q)); })()));
        const sc = sort === defSort ? null : SORTC[sort.key], i = sc ? m.cols.indexOf(sc[0]) : -1;
        const key = r => nost(r[si]) ? '\uffff' + (r[si] || '~') : stN(r[si]);
        all_.sort((a, b) => { if (i >= 0) { const x = a[i], y = b[i]; if (x !== y) { if (x == null) return 1; if (y == null) return -1; return (typeof x === 'number' ? x - y : String(x).localeCompare(String(y))) * sc[1]; } return 0; } return key(a).localeCompare(key(b)); });
        total = all_.length; const P = Math.max(1, Math.ceil(total / z)); ST.p = Math.min(ST.p, P);
        rows = all_.slice((ST.p - 1) * z, ST.p * z);
      } else if (!F.length && !ST.q) {
        let a0 = 0, a1 = m.total;
        if (UB) {} else
        if (sort.alpha) {
          alphaFirst = 'server';
          if (ST.l && ST.l in sort.alpha) {
            /* letter filter: rows from the first entry of this letter up to the first entry of the next one */
            const ni = m.cols.indexOf('name');
            const offOf = async L => { const p100 = sort.alpha[L]; const pr = await J(pageUrl(e, sort.path, p100)); const k = pr.rows.findIndex(r => letter(r[ni]) === L); return (p100 - 1) * 100 + (k < 0 ? pr.rows.length : k); };
            const LS = ['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'].filter(L => L in sort.alpha), j = LS.indexOf(ST.l);
            a0 = await offOf(ST.l); if (j < LS.length - 1) a1 = await offOf(LS[j + 1]);
          }
        }
        total = a1 - a0; const P = Math.max(1, Math.ceil(total / z)); ST.p = Math.min(ST.p, P);
        rows = await range(e, sort.path, a0 + (ST.p - 1) * z, a0 + Math.min(total, ST.p * z));
      } else if (!client && fv) {
        total = fv.n; const P = Math.max(1, Math.ceil(total / z)); ST.p = Math.min(ST.p, P);
        rows = await range(e, fv.path, (ST.p - 1) * z, Math.min(total, ST.p * z));
      } else {
        /* load the smallest base set once, then filter and sort here */
        let base = { path: sort === defSort ? '' : sort.path, pages: sort === defSort ? Math.ceil(m.total / 100) : sort.pages, sorted: true };
        F.forEach(([k, v]) => { const x = m.facets.find(f => f.key === k).values.find(y => y.v === v); if (x && x.pages < base.pages && (sort === defSort || x.pages * 4 < base.pages)) base = { path: x.path, pages: x.pages, sorted: sort === defSort }; });
        let all_ = await all(e, base.path, base.pages, (d, n) => { if (t === tok && n > 3) cnt.textContent = `Loading ${d} of ${n} pages…`; });
        if (t !== tok) return;
        const tests = F.map(([k, v]) => [facetTest(e, m, k), v]);
        const qs = ST.q.toLowerCase().split(/\s+/).filter(Boolean);
        const strCols = m.cols.map((c, i) => [c, i]).filter(([c]) => !['id', 'sh', 'dt', 'der', 'lat', 'lon'].includes(c)).map(x => x[1]);
        all_ = all_.filter(r => tests.every(([f, v]) => f(r, v)) && (!qs.length || (() => { const s = strCols.map(i => r[i] ?? '').join(' ').toLowerCase() + ' ' + stN(r[m.cols.indexOf('state')] || '').toLowerCase(); return qs.every(q => s.includes(q)); })()));
        if (!base.sorted) { const sc = SORTC[sort.key], i = sc ? m.cols.indexOf(sc[0]) : -1; if (i >= 0) all_.sort((a, b) => { const x = a[i], y = b[i]; if (x === y) return 0; if (x == null) return 1; if (y == null) return -1; return (typeof x === 'number' ? x - y : String(x).localeCompare(String(y))) * sc[1]; }); }
        if (sort.key === 'name' && !UB) { const ni = m.cols.indexOf('name'); alphaFirst = {}; all_.forEach((r, i) => { const L = letter(r[ni]); if (!(L in alphaFirst)) alphaFirst[L] = i; }); if (ST.l) all_ = all_.filter(r => letter(r[ni]) === ST.l); }
        total = all_.length; const P = Math.max(1, Math.ceil(total / z)); ST.p = Math.min(ST.p, P);
        rows = all_.slice((ST.p - 1) * z, ST.p * z);
      }
    } catch (err) {
      if (t !== tok) return;
      TB.setRows([]); cnt.textContent = 'Could not load: ' + err.message; return;
    }
    if (t !== tok) return;
    /* deaths and losses are given for only some records: drop a column when nobody on this page has a figure */
    if (TB.setHidden) { const hid = (k, c) => { const di = m.cols.indexOf(c); TB.setHidden(k, di < 0 || !rows.some(r => r[di] != null && r[di] !== 0)); }; if (e === 'units') hid('deaths', 'deaths'); if (e === 'events') { hid('ua', 'ua'); hid('oa', 'oa'); } }
    TB.setRows(rows);
    const P = Math.max(1, Math.ceil(total / z)), af = F.length + (ST.q ? 1 : 0);
    cnt.innerHTML = `<b>${nf(total)}</b> ${esc(m.label.toLowerCase())}${total !== m.total ? ` <span class="cwt-of">of ${nf(m.total)}</span>` : ''}` + (af ? ` <i>·</i> ${af} filter${af > 1 ? 's' : ''} <i>·</i> <button type="button" class="cwt-clear">Clear</button>` : '');
    pg.hidden = !total;
    pg.innerHTML = CW.table.pagerHtml({ page: ST.p, pages: P, total, size: z, sizes: SIZES, noun: [m.label.toLowerCase(), m.label.toLowerCase()] });
    /* A–Z on name sorts */
    const letters = ['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
    let have = null;
    if (alphaFirst === 'server') { have = {}; Object.entries(sort.alpha).forEach(([L, p]) => { have[L] = p; }); }
    else if (alphaFirst) have = alphaFirst;
    az.hidden = !have || (P < 2 && !ST.l);
    if (CW.table.azHint) CW.table.azHint(az, UB ? 'Letters filter units by state; U.S. units by name.' : '');
    if (!az.hidden) {
      const cur = ST.l || '';
      az.innerHTML = `<span class="cwt-az-l">${UB ? 'State' : 'Show'}</span><button type="button" data-l=""${!cur ? ' aria-current="true"' : ''} class="cwt-az-all">All</button>` + letters.map(L => L in have ? `<button type="button" data-l="${L}"${L === cur ? ' aria-current="true"' : ''} title="${L === '#' ? 'Numbers and other' : UB ? 'Units from states starting with ' + L : 'Only entries starting with ' + L}">${L}</button>` : `<span class="cwt-az-off" aria-hidden="true">${L}</span>`).join('');
    }
  }
  /* stateless units (U.S. forces etc.): filed under the service name (see CW.table.unitLetter) */
  const nameL = v => letter(CW.table && CW.table.unitLetter ? CW.table.unitLetter(v, '') : v);
  const letter = v => { const ch = String(v == null ? '' : v).replace(/^[^A-Za-z0-9]+/, '').charAt(0).toUpperCase(); return /[A-Z]/.test(ch) ? ch : '#'; };

  function openRow(e, m, r, ci) {
    const id = r[ci('id')];
    if (e === 'locations') { CW.openDetail('loc', id); return; }
    if (ci('dt') >= 0 && r[ci('dt')] === 'csa') { CW.openDetail('csa', id); return; }
    const k = { units: 'unit', events: 'event', campaigns: 'campaign', persons: 'person', commands: 'formation', vessels: 'vessel', govs: 'gov' }[e] || (m && m.detail && m.detail.kind);
    if (k) CW.openDetail(k, id);
  }

  function apply(q) {
    if (!sec) return;
    ST = readState(q || {});
    /* the router drops tab-local params when the tab is first shown: write them back (no new history entry) */
    setTimeout(() => { const want = { e: ST.e || null, s: ST.s || null, p: ST.p > 1 ? ST.p : null, z: ST.z !== 100 ? ST.z : null, q: ST.q || null }; Object.entries(ST.f).forEach(([k, v]) => { want['f-' + k] = v; });
      const cur = CW.route.current(); if (cur.path !== 'browse') return; const pr = cur.params || {}; if (Object.entries(want).some(([k, v]) => (pr[k] ?? null) !== (v == null ? null : String(v)))) CW.route.set(want, { push: false }); }, 0);
    if (!ST.e) { TB = null; renderIndex(); } else renderEntity();
  }
  CW.registerTab('browse', 'Browse all data', el => { sec = el; el.classList.add('bw-view'); apply(CW.route.current().params || {}); }, { before: 'data' });
  CW.route.on('browse', (p, q) => apply(q));

  /* ---------- #csa/<id>: Confederate org nodes and persons (x/csa/) ---------- */
  const yrsOf = (a, b) => { const x = String(a || '').slice(0, 4), y = String(b || '').slice(0, 4); return x && y && x !== y ? x + '–' + (x.slice(0, 2) === y.slice(0, 2) ? y.slice(2) : y) : x || y; };
  const affL = s => (s ? sideL(s) : '');
  const shOf = id => (parseInt(String(id).slice(1, 3), 16) % 64).toString(16).padStart(2, '0');
  const src = s => (s ? U().cite(s, 8) : '');
  const L = (id, name) => (id ? `<a class="dt-a" href="${CW.route.href('csa/' + id)}">${esc(name || id)}</a>` : esc(name || ''));
  const evL = (id, name) => { const ev = id && CW.data.event(id); return ev ? U().link('event', id, ev.name) : esc(name || id || ''); };
  CW.registerDetail('csa', (box, id) => {
    box.innerHTML = '<div class="dt-wrap"><p class="dt-load">Loading…</p></div>';
    J(`x/csa/${shOf(id)}.json`).then(o => {
      const x = o && o[id];
      if (!x) { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">No record ${esc(id)}.</p></div>`; return; }
      const sb = sd => (U().sideBadges ? U().sideBadges(sd || 'CSA') : D.sideBadge ? D.sideBadge('CSA') : ''), sk = (U().sideOf && U().sideOf(x.sd)) || 'c', sn = sk === 'u' ? 'Union' : sk === 'c' ? 'Confederate' : 'Other';
      const D = CW.detail, kv = D.kv || (rows => `<dl class="dt-kv">${rows.filter(r => r[1]).map(r => `<dt>${r[0]}</dt><dd>${r[1]}</dd>`).join('')}</dl>`);
      const S = [];
      const li = (a, html) => a && a.length ? html(a) : '';
      if (x.t === 'person') {
        S.push({ g: 'overview', title: 'Overview', html: kv([['Rank or note', esc(x.rk || '')], ['Branch', esc(lab(x.b || ''))], ['Affiliation', esc(affL(x.sd))], ['Other names', esc((x.va || '').split(';').filter(Boolean).join(', '))], ['Born', esc(x.bi || '')], ['Died', esc(x.de || '')]]) });
        const cm = x.cmd || [];
        if (cm.length) S.push({ g: 'command', title: 'Commands', n: cm.length, html: `<ol class="dt-tl">${cm.map(c => `<li><span class="dt-d">${esc(rng(c[4], c[5]) || 'date unknown')}</span> ${L(c[0], c[1])}${c[2] ? ` <span class="dt-tag">${esc(lab(c[2]))}</span>` : ''}${c[3] ? ` <span class="dt-note">${esc(c[3])}</span>` : ''}${c[7] ? ' <span class="dt-tag" title="Dates inferred">inferred</span>' : ''} ${src(c[6])}</li>`).join('')}</ol>` });
        S.push({ g: 'sources', title: 'Sources', html: src(x.src) || '<p class="dt-note">No citation.</p>' });
        box.innerHTML = D.shell({ type: 'person', kind: sn + ' person', title: x.n, sub: esc(x.rk || ''), badges: [sb(x.sd)], facts: [['Commands', String(cm.length)], ['Branch', esc(lab(x.b || '') || '—')], ['Affiliation', esc(affL(x.sd) || '—')]], sections: S });
      } else {
        S.push({ g: 'overview', title: 'Overview', html: kv([['Kind', esc(lab(x.k || ''))], ['Echelon', esc(lab(x.ec || ''))], ['Short name', esc(x.sn || '')], ['Affiliation', esc(affL(x.sd))], ['Period', esc(rng(x.vf, x.vt))], ['Theater', esc(th(x.th))]]) });
        const cm = x.cmd || [], par = x.par || [], comp = x.comp || [], ev = x.ev || [];
        if (cm.length) S.push({ g: 'command', title: 'Commanders', n: cm.length, html: `<ol class="dt-tl">${cm.map(c => `<li><span class="dt-d">${esc(rng(c[4], c[5]) || 'date unknown')}</span> ${L(c[0], c[1])}${c[3] ? ` <span class="dt-note">${esc(c[3])}</span>` : ''}${c[2] ? ` <span class="dt-tag">${esc(lab(c[2]))}</span>` : ''} ${src(c[7])}</li>`).join('')}</ol>` });
        if (par.length) S.push({ g: 'command', title: 'Part of', n: par.length, html: `<ul class="dt-list">${par.map(p => `<li>${L(p[0], p[1])} <span class="dt-d">${esc(rng(p[2], p[3]))}</span> ${src(p[6])}</li>`).join('')}</ul>` });
        if (comp.length) S.push({ g: 'related', title: 'Components', n: comp.length, html: `<ul class="dt-list">${comp.map(c => `<li>${L(c[0], c[1])} <span class="dt-d">${esc(rng(c[3], c[4]))}</span> ${src(c[7])}</li>`).join('')}</ul>` });
        if (ev.length) S.push({ g: 'timeline', title: 'Events', n: ev.length, html: `<ol class="dt-tl">${ev.slice().sort((a, b) => String(a[2] || '9').localeCompare(String(b[2] || '9'))).map(v => `<li><span class="dt-d">${esc(fmt(v[2]))}</span> ${evL(v[0], v[1])}</li>`).join('')}</ol>` });
        S.push({ g: 'sources', title: 'Sources', html: src(x.src) || '<p class="dt-note">No citation.</p>' });
        box.innerHTML = D.shell({ type: 'formation', kind: sn + ' ' + esc(lab(x.ec && x.ec !== 'other' ? x.ec : x.k || 'formation').toLowerCase()), title: x.n, sub: [esc(rng(x.vf, x.vt)), esc(th(x.th))].filter(Boolean).join(' · '), badges: [sb(x.sd)],
          facts: [['Echelon', esc(lab(x.ec || '') || '—')], ['Period', esc(yrsOf(x.vf, x.vt) || '—')], ['Commanders', String(cm.length)], ['Components', String(comp.length)], ['Events', String(ev.length)]], sections: S });
      }
      if (D.enhance) { const w = box.querySelector('.dt-wrap') || box.firstElementChild; if (w) try { D.enhance(w); } catch (e) {} }
    }).catch(err => { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">Could not load the record (${esc(err.message)}).</p></div>`; });
  });
})();
