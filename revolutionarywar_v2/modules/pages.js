/* pages.js: the Commanders, Ships, Places and Sources views.
   Commanders, ships and places come from the book's index (data/people.json, ships.json, places.json, loaded when the
   view first opens); the state and region table is computed from the engagements; Sources is the bibliography in
   data/book.json. A file that is not there yet leaves its view empty. */
(() => {
  const CW = window.CW; if (!CW) return;
  const U = CW.util, esc = U.esc, nf = U.nf;
  const SD = { A: 'American', B: 'British', L: 'Loyalist', F: 'French', I: 'Indian', G: 'German' };
  const sdB = sd => sd ? `<span class="cwt-k cwt-k${sd === 'A' || sd === 'F' ? 'a' : 'b'}">${esc(SD[sd] || sd)}</span>` : '';
  const tabShell = id => { const s = document.getElementById('v-' + id); if (!s) return {}; const note = s.querySelector(':scope>.note'); const intro = note ? note.innerHTML : ''; if (note) note.remove(); return { s, tw: s.querySelector('.tw'), intro }; };
  const evsOf = ids => (ids || []).map(id => CW.data.event(id)).filter(Boolean);
  const agg = r => { if (r._a) return r._a; const evs = evsOf(r.ev); let l = 0, k = 0, y0 = 9999, y1 = 0; evs.forEach(e => { l += e.loss; k += e.k || 0; if (e.y) { y0 = Math.min(y0, e.y); y1 = Math.max(y1, e.y); } }); return r._a = { n: evs.length, l, k, y0: y1 ? y0 : null, y1: y1 || null }; };
  const yrs = a => a.y0 ? (a.y0 === a.y1 ? String(a.y0) : a.y0 + '–' + String(a.y1).slice(2)) : '';
  const link = (type, id, label) => `<a href="#${type}/${encodeURIComponent(id)}" data-dt="${type}" data-id="${esc(id)}">${esc(label)}</a>`;
  const pg = p => (p || []).length ? `<span title="Pages ${esc(p.join(', '))}">${esc(p.slice(0, 4).join(', '))}${p.length > 4 ? '…' : ''}</span>` : '';
  /* an index place's region: its printed state abbreviation, else the region of the engagements it is cited for */
  const placeRegion = r => { const c = U.regCode(r.st); if (c) return c; const m = {}; evsOf(r.ev).forEach(e => { if (e.st) m[e.st] = (m[e.st] || 0) + 1; }); return Object.keys(m).sort((a, b) => m[b] - m[a])[0] || ''; };
  CW.placeRegion = placeRegion;
  const whenTable = f => CW.table ? f(CW.table) : (CW._tq ??= []).push(f);
  const commonCols = () => [
    { key: 'n', label: 'Engagements', align: 'num', width: '120px', value: r => agg(r).n || null, text: r => agg(r).n ? agg(r).n + ' eng.' : '', priority: 2 },
    { key: 'loss', label: 'American losses', align: 'num', width: '140px', value: r => agg(r).l || null, text: r => agg(r).l ? nf(agg(r).l) + ' lost' : '', priority: 2 },
    { key: 'yrs', label: 'Years', width: '96px', value: r => agg(r).y0, render: r => esc(yrs(agg(r))), priority: 3 },
    { key: 'pg', label: 'Pages', width: '120px', sort: false, value: r => (r.p || []).join(' '), render: r => pg(r.p), priority: 3 }];

  /* ---------- commanders ---------- */
  function people(sec) {
    const { tw, intro } = tabShell('people'); if (!tw) return;
    whenTable(T => {
      const t = T.mount(tw, { id: 'people', noun: ['commander', 'commanders'], rows: [], loading: true, defaultSort: '-n', description: intro, label: 'Commanders',
        search: { placeholder: 'Search commanders…', text: r => [r.n, r.h, r.r, SD[r.sd]].join(' ') },
        filters: [{ key: 'sd', id: 'psd', label: 'Side', all: 'Both sides', options: [], test: (r, v) => (r.sd || '') === v }, { key: 'nv', id: 'pnv', label: 'Service', all: 'Land and sea', options: [['0', 'Land'], ['1', 'Naval']], test: (r, v) => (r.nv ? '1' : '0') === v }],
        columns: [{ key: 'name', label: 'Commander', primary: true, value: r => r.h || r.n, render: r => link('person', r.id, r.n || r.h) },
          { key: 'rank', label: 'Rank', width: '120px', value: r => r.r || '', priority: 2 },
          { key: 'side', label: 'Side', width: '120px', value: r => SD[r.sd] || '', render: r => sdB(r.sd), text: r => esc(SD[r.sd] || ''), priority: 2 }, ...commonCols()],
        empty: 'No commanders match these filters, or the index has not been published yet.', onRow: r => CW.openDetail('person', r.id) });
      CW.data.people().then(a => { a = Array.isArray(a) ? a : []; t.setFilterOptions('sd', T.counts(a, r => r.sd, k => SD[k] || k)); t.setRows(a); });
    });
  }
  /* ---------- ships ---------- */
  function ships() {
    const { tw, intro } = tabShell('ships'); if (!tw) return;
    whenTable(T => {
      const t = T.mount(tw, { id: 'ships', noun: ['ship', 'ships'], rows: [], loading: true, defaultSort: '-n', description: intro, label: 'Ships',
        search: { placeholder: 'Search ships…', text: r => [r.n, r.h, SD[r.sd]].join(' ') },
        filters: [{ key: 'sd', id: 'ssd', label: 'Side', all: 'Both sides', options: [], test: (r, v) => (r.sd || '') === v }],
        columns: [{ key: 'name', label: 'Ship', primary: true, value: r => r.n || r.h, render: r => link('ship', r.id, r.n || r.h) },
          { key: 'head', label: 'Index heading', width: '24%', value: r => r.h || '', priority: 3 },
          { key: 'side', label: 'Side', width: '120px', value: r => SD[r.sd] || '', render: r => sdB(r.sd), text: r => esc(SD[r.sd] || ''), priority: 2 }, ...commonCols()],
        empty: 'No ships match these filters, or the index has not been published yet.', onRow: r => CW.openDetail('ship', r.id) });
      CW.data.ships().then(a => { a = Array.isArray(a) ? a : []; t.setFilterOptions('sd', T.counts(a, r => r.sd, k => SD[k] || k)); t.setRows(a); });
    });
  }
  /* ---------- places: states and regions (from the engagements), then index places ---------- */
  function places() {
    const s = document.getElementById('v-places'); if (!s) return;
    const note = s.querySelector(':scope>.note'), intro = note ? note.innerHTML : ''; if (note) note.remove();
    const rt = document.getElementById('tw-regions'), pt = document.getElementById('tw-places');
    const by = new Map();
    CW.data.ev().forEach(e => { const k = e.st || ''; let r = by.get(k); if (!r) by.set(k, r = { code: k, n: 0, mil: 0, nav: 0, v: [0, 0, 0, 0, 0], l: 0 }); r.n++; e.sec === 'n' ? r.nav++ : r.mil++; [...U.lossKeys].forEach((c, j) => r.v[j] += e[c] || 0); r.l += e.loss; });
    const rows = [...by.values()].filter(r => r.code);
    whenTable(T => {
      const t = T.mount(rt, { id: 'regions', noun: ['state or region', 'states and regions'], rows, defaultSort: '-n', description: intro, label: 'States and regions', paged: false,
        search: { placeholder: 'Search states and regions…', text: r => U.reg(r.code) + ' ' + r.code },
        columns: [{ key: 'name', label: 'State or region', primary: true, value: r => U.reg(r.code), render: r => link('region', r.code, U.reg(r.code)) },
          { key: 'n', label: 'Engagements', align: 'num', width: '120px', value: r => r.n, priority: 2 },
          { key: 'mil', label: 'Military', align: 'num', width: '96px', value: r => r.mil || null, priority: 3 },
          { key: 'nav', label: 'Naval', align: 'num', width: '84px', value: r => r.nav || null, priority: 3 },
          ...['Killed', 'Wounded', 'Captured'].map((l, j) => ({ key: 'v' + j, label: l, align: 'num', width: '100px', value: r => r.v[j] || null, priority: j ? 3 : 2 })),
          { key: 'loss', label: 'All losses', align: 'num', width: '110px', value: r => r.l || null, text: r => r.l ? nf(r.l) + ' lost' : '', priority: 2 }],
        onRow: r => CW.openDetail('region', r.code) });
      CW.data.regions().then(() => t.refresh());
      const p = T.mount(pt, { id: 'places', noun: ['place', 'places'], rows: [], loading: true, defaultSort: 'name', label: 'Places in the index',
        search: { placeholder: 'Search places…', text: r => [r.n, r.h, U.reg(r.rc), r.st].join(' ') },
        filters: [{ key: 'st', id: 'lst', label: 'Region', all: 'All regions', options: [], test: (r, v) => r.rc === v }],
        columns: [{ key: 'name', label: 'Place', primary: true, value: r => r.n || r.h, render: r => link('place', r.id, r.n || r.h) },
          { key: 'st', label: 'Region', width: '150px', value: r => U.reg(r.rc) || r.st, render: r => r.rc ? link('region', r.rc, U.reg(r.rc)) : esc(r.st || ''), text: r => esc(r.rc || r.st || ''), priority: 2 }, ...commonCols()],
        empty: 'No places match these filters, or the index has not been published yet.', onRow: r => CW.openDetail('place', r.id) });
      CW.data.places().then(a => { a = Array.isArray(a) ? a : []; a.forEach(r => { if (r.rc == null) r.rc = placeRegion(r); }); p.setFilterOptions('st', T.counts(a, r => r.rc, k => U.reg(k))); p.setRows(a); });
    });
  }
  /* ---------- sources ---------- */
  const ABOUT_L = { intro: 'The introduction', naval: 'The naval list', naval_intro: 'The naval list', summ: 'Summations and implications', summations: 'Summations and implications', method: 'Method', methods: 'Method' };
  function aboutHtml(a) {
    if (!a) return '';
    if (typeof a === 'string') return `<p>${esc(a)}</p>`;
    if (Array.isArray(a)) return a.map(x => typeof x === 'string' ? `<p>${esc(x)}</p>` : `${x.h ? `<h4>${esc(x.h)}</h4>` : ''}<p>${esc(x.p || x.t || '')}${x.pg ? ` <span class="rw-pgref">${U.cite([x.pg], 1)}</span>` : ''}</p>`).join('');
    return Object.entries(a).map(([k, v]) => `<h4>${esc(ABOUT_L[k] || k)}</h4>${typeof v === 'string' ? `<p>${esc(v)}</p>` : aboutHtml(v)}`).join('');
  }
  function sources(el) {
    el.innerHTML = `<div class="ab rw-src"><h2 class="v-title">Sources</h2><p class="ab-lead">Every figure and sentence on this site comes from Howard H. Peckham, ed., <i>The Toll of Independence: Engagements &amp; Battle Casualties of the American Revolution</i> (Chicago: University of Chicago Press, 1974). Below is the book’s own bibliography of the records its compilers searched, grouped under its headings.</p><div class="rw-src-b"><p class="note">Loading…</p></div></div>`;
    const box = el.querySelector('.rw-src-b');
    CW.data.book().then(b => {
      if (!b) { box.innerHTML = `<section class="ab-sec"><h3>The book</h3><p>${esc('Howard H. Peckham, ed., The Toll of Independence: Engagements & Battle Casualties of the American Revolution. Chicago: University of Chicago Press, 1974.')} <a href="${U.scan}" target="_blank" rel="noopener">Scan at the Internet Archive</a>.</p><p class="note">The bibliography has not been published here yet.</p></section>`; return; }
      const groups = []; let cur = null;
      (b.bib || []).forEach(x => { if (x.h) { cur = { h: x.h, sub: [], items: [] }; groups.push(cur); } else if (x.li) { if (!cur) { cur = { h: 'Sources', items: [] }; groups.push(cur); } cur.items.push(x); } });
      const n = groups.reduce((s, g) => s + g.items.length, 0);
      box.innerHTML = `<section class="ab-sec"><h3>The book</h3><p>${esc(b.ed || 'Howard H. Peckham')}, ed., <i>${esc(b.title || 'The Toll of Independence')}: ${esc(b.sub || '')}</i> (${esc(b.pub || 'University of Chicago Press, 1974')}). <a href="${esc(b.scan || U.scan)}" target="_blank" rel="noopener">Scan at the Internet Archive</a>.</p></section>` +
        (b.about ? `<section class="ab-sec rw-about"><h3>What the book says about its method</h3><p class="note">Short summaries, not the book’s text.</p>${aboutHtml(b.about)}</section>` : '') +
        (groups.length ? `<nav class="seg rw-bibnav" aria-label="Bibliography sections">${groups.map((g, i) => `<a class="seg-i" href="#sources" data-bib="${i}">${esc(g.h)} <span class="dt-n">${nf(g.items.length)}</span></a>`).join('')}</nav>` +
          groups.map((g, i) => { let last = null; return `<section class="ab-sec rw-bib" id="rw-bib-${i}"><h3>${esc(g.h)} <span class="dt-n">${nf(g.items.length)}</span></h3><ul class="rw-bib-l">${g.items.map(x => { const sh = x.sub && x.sub !== g.h && x.sub !== last; last = x.sub; return `${sh ? `<li class="rw-bib-sub">${esc(x.sub)}</li>` : ''}<li>${esc(x.li)}</li>`; }).join('')}</ul></section>`; }).join('') +
          `<p class="note">${nf(n)} entries in the bibliography (book pp. 135 ff.).</p>` : '<p class="note">The bibliography has not been published here yet.</p>');
      box.querySelectorAll('[data-bib]').forEach(a => a.onclick = ev => { ev.preventDefault(); const t = document.getElementById('rw-bib-' + a.dataset.bib); if (t) t.scrollIntoView({ block: 'start', behavior: 'smooth' }); });
    });
  }

  /* About: the figures in its fact row come from the data, not the markup */
  function about(sec) {
    const set = (k, v) => { const d = sec && sec.querySelector(`[data-stat="${k}"]`); if (d) d.textContent = v == null ? '—' : nf(v); };
    const ev = CW.data.ev(); set('mil', ev.filter(e => e.sec !== 'n').length); set('nav', ev.filter(e => e.sec === 'n').length); set('idx', null);
    Promise.all([CW.data.people(), CW.data.ships(), CW.data.places()]).then(a => { const n = a.reduce((s, x) => s + (Array.isArray(x) ? x.length : 0), 0); set('idx', n || null);
      const d = sec && sec.querySelector('[data-stat="idx"]'); if (d && n) d.title = a.map((x, i) => `${nf((x || []).length)} ${['commanders', 'ships', 'places'][i]}`).join(', '); });
  }
  const done = {};
  const once = (v, f) => { if (done[v]) return; done[v] = 1; try { f(document.getElementById('v-' + v)); } catch (e) { console.error(v, e); } };
  const MAP = { people, ships, places, sources, data: about };
  const onTab = v => { if (MAP[v]) CW.onReady(() => once(v, MAP[v])); };
  CW.on('tab', onTab);
  CW.onReady(() => onTab(CW.currentTab()));
  /* the router restores filters (q, selects) only once the table exists: build a view as soon as its route is applied */
  CW.on('route', r => onTab(r.tab));
})();
