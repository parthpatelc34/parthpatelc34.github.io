/* detail.js: the detail-page family, same layout as civilwar_v4design's detail.js.
   One shell for every record type: hero (kicker with coloured dot, title, subtitle, badges, actions) → fact strip
   → sticky section nav (Overview · Timeline · Map · Forces · Related · Sources, only groups with data, scroll-spy) → sections.
   Records: #event/<id> (engagement), #person/<id>, #ship/<id>, #place/<id> (index places), #region/<code> (state or region).
   Data: data/engagements.json (in memory), data/people.json, ships.json, places.json (lazy). */
(() => {
  const CW = window.CW, U = CW.util;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = n => n == null || n === '' ? '' : (+n).toLocaleString();
  const cap1 = t => { t = String(t || ''); return t ? t[0].toUpperCase() + t.slice(1) : t; };
  const SD = { A: 'American', B: 'British', L: 'Loyalist', F: 'French', I: 'Indian', G: 'German' };
  const sideBadge = sd => sd === 'A' ? '<span class="badge u">American</span>' : sd === 'F' ? '<span class="badge u">French</span>' : sd ? `<span class="badge c">${esc(SD[sd] || sd)}</span>` : '';
  const GDOT = ['blood', 'ochre', 'slate', 'accent'];

  /* ---------------- icons (1.5px stroke, currentColor) ---------------- */
  const IC = {
    map: '<path d="M2 4.5 6 3l4 1.5L14 3v8.5L10 13l-4-1.5L2 13z"/><path d="M6 3v8.5M10 4.5V13"/>',
    link: '<path d="M6.5 9.5 9.5 6.5"/><path d="M7 4.5 8.6 2.9a2.6 2.6 0 0 1 3.7 3.7L10.7 8.2M9 11.5l-1.6 1.6a2.6 2.6 0 0 1-3.7-3.7l1.6-1.6"/>',
    cite: '<path d="M3 4h4v4c0 2-1 3-3 4M9 4h4v4c0 2-1 3-3 4"/>',
    book: '<path d="M2.5 3.5c2-.8 4-.8 5.5.4v9c-1.5-1.2-3.5-1.2-5.5-.4zM13.5 3.5c-2-.8-4-.8-5.5.4v9c1.5-1.2 3.5-1.2 5.5-.4z"/>',
    prev: '<path d="M10 3 5 8l5 5"/>', next: '<path d="M6 3l5 5-5 5"/>',
    close: '<path d="M4.5 4.5l7 7M11.5 4.5l-7 7"/>'
  };
  const icon = k => `<svg class="dt-ic" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${IC[k] || ''}</svg>`;

  const L = (type, id, label) => `<a class="dt-a" href="${CW.route.href(type + '/' + id)}" data-dt="${type}" data-id="${esc(id)}">${esc(label)}</a>`;
  const kv = rows => { rows = rows.filter(r => r && r[1] != null && r[1] !== ''); return rows.length ? '<dl class="dt-kv">' + rows.map(([k, v, s]) => `<dt>${k}</dt><dd>${v}${s ? ' ' + U.cite(s, 3) : ''}</dd>`).join('') + '</dl>' : ''; };
  const evLi = e => `<li class="dt-cls${e.g}"><span class="dt-d">${esc(U.dateP(e))}</span> ${L('event', e.id, e.nm)} <span class="dt-note">${esc(U.types[e.ty] || '')}${e.loss ? ` · ${num(e.loss)} American loss${e.loss === 1 ? '' : 'es'}` : ''}</span></li>`;
  const byDate = (a, b) => (a.s || '').localeCompare(b.s || '') || a.i - b.i;
  const lossSum = evs => { const t = [0, 0, 0, 0, 0]; evs.forEach(e => [...U.lossKeys].forEach((k, j) => t[j] += e[k] || 0)); return t; };
  const yrs = evs => { const y = evs.map(e => e.y).filter(Boolean); if (!y.length) return ''; const a = Math.min(...y), b = Math.max(...y); return a === b ? String(a) : a + '–' + String(b).slice(2); };

  /* ================= the shell ================= */
  const G = ['overview', 'forces', 'timeline', 'map', 'related', 'sources'];
  const GL = { overview: 'Overview', forces: 'Forces', timeline: 'Timeline', map: 'Map', related: 'Related', sources: 'Sources' };
  const secHtml = s => s && s.html ? `<section class="dt-sec${s.cls ? ' ' + s.cls : ''}" data-g="${s.g || 'related'}"${s.id ? ` id="${esc(s.id)}"` : ''}>${s.title ? `<h3>${s.title}${s.n != null ? ` <span class="dt-n">${num(s.n)}</span>` : ''}</h3>` : ''}${s.html}</section>` : '';
  function sourcesHtml(spec) {
    const c = spec.pages && spec.pages.length ? U.cite(spec.pages, 24) : '';
    if (!c && !spec.srcHtml) return '';
    return `<p class="dt-src-l">${esc(spec.srcLabel || 'Printed on')}</p>${c}${spec.srcHtml || ''}<p class="dt-note">Page numbers of Howard H. Peckham, ed., <i>The Toll of Independence</i> (Chicago, 1974). Each chip opens that page of the <a href="${U.scan}" target="_blank" rel="noopener">scan at the Internet Archive</a>.</p>`;
  }
  function citeText(spec) {
    const p = spec.pages || [];
    return `Howard H. Peckham, ed., The Toll of Independence: Engagements & Battle Casualties of the American Revolution (Chicago: University of Chicago Press, 1974)${p.length ? `, p${p.length > 1 ? 'p' : ''}. ${p.slice(0, 10).join(', ')}` : ''}. Entry: “${spec.title}”. ${location.href}`;
  }
  function shell(spec) {
    const type = spec.type || 'record';
    const facts = (spec.facts || []).filter(f => f && f[1] != null && f[1] !== '').slice(0, 6);
    const secs = (spec.sections || []).filter(s => s && s.html);
    const sh = sourcesHtml(spec); if (sh) secs.push({ g: 'sources', title: 'Sources', html: sh, cls: 'dt-sources' });
    secs.forEach((s, i) => { s._i = i; if (!G.includes(s.g)) s.g = 'related'; });
    secs.sort((a, b) => G.indexOf(a.g) - G.indexOf(b.g) || a._i - b._i);
    const acts = (spec.actions || []).filter(Boolean);
    acts.push(`<button type="button" class="btn btn-s dt-btn" data-act="copy">${icon('link')}<span>Copy link</span></button>`);
    if (spec.pages && spec.pages.length) acts.push(`<button type="button" class="btn btn-s dt-btn" data-act="cite" data-cite="${esc(citeText(spec))}">${icon('cite')}<span>Cite</span></button>`);
    return `<div class="dt-wrap dt-${esc(type)} dt-shell" data-type="${esc(type)}">
<div class="dt-mbar"><i class="dt-grab" aria-hidden="true"></i><span class="dt-mtitle" title="${esc(spec.title)}">${esc(spec.title)}</span><button type="button" class="dt-back dt-close" data-act="back" aria-label="Close">${icon('close')}</button></div>
<header class="dt-hero dt-head"><div class="dt-kind"><i class="dt-dot dt-dot-${spec.dot || 'ink'}" aria-hidden="true"></i>${spec.kind || ''}</div><h2 class="dt-title">${esc(spec.title)}</h2>${spec.sub ? `<div class="dt-sub">${spec.sub}</div>` : ''}${(spec.badges || []).filter(Boolean).length ? `<div class="dt-badges">${spec.badges.filter(Boolean).join('')}</div>` : ''}<div class="dt-actions">${acts.join('')}</div></header>
${facts.length ? `<dl class="dt-facts" style="--n:${facts.length}">${facts.map(([l, v, t]) => `<div class="dt-fact"${t ? ` title="${esc(t)}"` : ''}><dt>${esc(l)}</dt><dd>${v}</dd></div>`).join('')}</dl>` : ''}
<nav class="dt-snav seg" aria-label="Sections"></nav>
<div class="dt-body">${secs.map(secHtml).join('')}${spec.empty ? `<p class="dt-empty">${spec.empty}</p>` : ''}</div>${spec.foot || ''}</div>`;
  }

  /* section nav + scroll-spy */
  const scroller = wrap => wrap.closest('#drawer') || document.scrollingElement;
  function refreshNav(wrap) {
    const nav = wrap.querySelector(':scope > .dt-snav'); if (!nav) return;
    const have = new Set([...wrap.querySelectorAll(':scope > .dt-body > .dt-sec[data-g]')].map(s => s.dataset.g));
    const gs = G.filter(g => have.has(g)), sig = gs.join(',');
    if (nav.dataset.sig === sig) return;
    nav.dataset.sig = sig; nav.hidden = gs.length < 2;
    nav.innerHTML = `<span class="dt-seg">${gs.map((g, i) => `<a href="#" class="seg-i dt-sn" data-g="${g}"${i === 0 ? ' aria-current="true"' : ''}>${GL[g]}</a>`).join('')}</span>`;
  }
  function moveBar(nav) {
    const a = nav.querySelector('[aria-current]'); if (!a) return;
    if (nav.scrollWidth > nav.clientWidth + 1 && (a.offsetLeft < nav.scrollLeft || a.offsetLeft + a.offsetWidth > nav.scrollLeft + nav.clientWidth)) nav.scrollTo({ left: a.offsetLeft - 16, behavior: 'smooth' });
  }
  function setCurrent(nav, g) {
    const was = nav.querySelector('[aria-current]'); if (was && was.dataset.g === g) return;
    if (was) was.removeAttribute('aria-current');
    const a = nav.querySelector(`[data-g="${g}"]`); if (a) { a.setAttribute('aria-current', 'true'); moveBar(nav); }
  }
  let spyWrap = null, spyRaf = 0, spyLock = 0;
  function spy() {
    spyRaf = 0; const w = spyWrap; if (!w || !w.isConnected) return;
    { const h = w.querySelector(':scope > .dt-hero .dt-title'), mb = w.querySelector(':scope > .dt-mbar'); if (h && mb) w.classList.toggle('dt-scrolled', h.getBoundingClientRect().bottom < mb.getBoundingClientRect().bottom); }
    if (performance.now() < spyLock) return;
    const nav = w.querySelector(':scope > .dt-snav'); if (!nav || nav.hidden) return;
    const sc = scroller(w), top = nav.getBoundingClientRect().bottom + 8;
    let g = null;
    for (const s of w.querySelectorAll(':scope > .dt-body > .dt-sec[data-g]')) { if (s.getBoundingClientRect().top <= top) g = s.dataset.g; else break; }
    if (sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 4) { const l = nav.querySelector('.dt-sn:last-of-type'); if (l) g = l.dataset.g; }
    setCurrent(nav, g || (nav.querySelector('.dt-sn') || {}).dataset?.g);
  }
  function enhance(wrap) {
    if (wrap.dataset.enh) { refreshNav(wrap); return; }
    wrap.dataset.enh = '1'; refreshNav(wrap); spyWrap = wrap;
    const sc = scroller(wrap);
    if (sc && !sc._dtSpy) { sc._dtSpy = 1; (sc === document.scrollingElement ? window : sc).addEventListener('scroll', () => { if (!spyRaf) spyRaf = requestAnimationFrame(spy); }, { passive: true }); }
  }

  /* ================= mini-map (same projection family as the main map, fitted to the points) ================= */
  let geo = null;
  function miniSvg(o) {
    const W = o.w || 520, H = o.h || 300;
    const evs = (o.events || []).filter(p => p && p[0] != null && p[1] != null);
    const pts = evs.map(p => [+p[0], +p[1]]); if (o.point) pts.push(o.point);
    if (!pts.length || !window.d3) return '';
    const ext = d3.extent(pts, p => p[0]), eyt = d3.extent(pts, p => p[1]);
    let fit = pts;
    if (ext[1] - ext[0] < 3 && eyt[1] - eyt[0] < 2) { const cx = (ext[0] + ext[1]) / 2, cy = (eyt[0] + eyt[1]) / 2; fit = pts.concat([[cx - 2.4, cy - 1.5], [cx + 2.4, cy + 1.5]]); }
    const cx = (ext[0] + ext[1]) / 2;
    const proj = d3.geoConicConformal().parallels([30, 45]).rotate([-cx, 0]);
    try { proj.fitExtent([[22, 22], [W - 22, H - 22]], { type: 'MultiPoint', coordinates: fit }); } catch (e) { return ''; }
    proj.clipExtent([[-W, -H], [2 * W, 2 * H]]); /* the svg is shown wider than its viewBox: keep land past the edges */
    const path = d3.geoPath(proj);
    let bg = '';
    if (geo) { if (geo.land) bg += `<path class="dt-mm-land" d="${path(geo.land) || ''}"/>`; if (geo.mesh) bg += `<path class="dt-mm-st" d="${path(geo.mesh) || ''}"/>`; }
    const P = p => { const q = proj([+p[0], +p[1]]); return q ? [+q[0].toFixed(1), +q[1].toFixed(1)] : null; };
    const mx = Math.max(1, ...evs.map(e => +e[3] || 0));
    const dots = evs.map(e => { const q = P(e); if (!q) return ''; const rr = e[3] ? 2.4 + 6 * Math.sqrt((+e[3]) / mx) : 2.6;
      const inner = `<circle class="dt-mm-ev${e[4] ? ' dt-mm-hi' : ''}" cx="${q[0]}" cy="${q[1]}" r="${rr.toFixed(1)}"><title>${esc(e[2] || '')}</title></circle>`;
      return e[5] ? `<a href="${CW.route.href('event/' + e[5])}" data-dt="event" data-id="${esc(e[5])}">${inner}</a>` : inner; }).join('');
    let pt = '';
    if (o.point) { const q = P(o.point); if (q) pt = `<g class="dt-mm-pt" transform="translate(${q[0]},${q[1]})"><circle r="11" class="dt-mm-halo"/><circle r="5"/></g>${o.pointLabel ? `<text class="dt-mm-lbl" x="${q[0] + 10}" y="${q[1] - 9}">${esc(o.pointLabel)}</text>` : ''}`; }
    return `<svg class="dt-mm" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.label || 'Map')}">${bg}${dots}${pt}</svg>`;
  }
  function mapSection(o, note, openHtml) {
    let svg = ''; try { svg = miniSvg(o); } catch (e) { console.warn('[detail] map', e); }
    if (!svg) return null;
    return { g: 'map', title: 'Map', html: `<figure class="dt-map">${svg}<figcaption><span class="dt-note">${note || ''}</span>${openHtml || ''}</figcaption></figure>` };
  }
  const evPts = evs => evs.filter(e => e.la != null).map(e => [e.lo, e.la, e.nm + ' · ' + U.dateP(e), e.loss || 0, e.major, e.id]);
  const GP = { p: 'a specific site', a: 'an area (county, river, bay or stretch of coast)', r: 'only a state or region: approximate', x: 'a guess: approximate' };

  /* ================= index lookups (people / ships / places) ================= */
  let IDX = null;
  function index() {
    return IDX || (IDX = Promise.all([CW.data.people(), CW.data.ships(), CW.data.places()]).then(([p, s, l]) => {
      const A = x => Array.isArray(x) ? x : [];
      const o = { people: A(p), ships: A(s), places: A(l), pEv: new Map(), sEv: new Map(), lEv: new Map(), p: new Map(), s: new Map(), l: new Map() };
      const add = (m, list, key) => list.forEach(x => { o[key].set(String(x.id), x); (x.ev || []).forEach(id => { let a = m.get(id); if (!a) m.set(id, a = []); a.push(x); }); });
      add(o.pEv, o.people, 'p'); add(o.sEv, o.ships, 's'); add(o.lEv, o.places, 'l');
      return o;
    }));
  }
  const surname = n => String(n || '').replace(/\(.*?\)/g, '').replace(/,.*$/, '').trim().split(/\s+/).pop().toLowerCase();
  /* link a commander named in the text to the index entry that cites this engagement and shares the surname */
  function personLink(name, cands, used) {
    const sn = surname(name);
    const hit = cands.find(p => !used.has(p.id) && (surname(p.n) === sn || String(p.h || '').toLowerCase().startsWith(sn + ',')));
    if (!hit) return esc(name);
    used.add(hit.id); return L('person', hit.id, name);
  }

  /* ================= pages ================= */
  const notFound = (kind, id) => ({ kind, title: 'No record', sub: `<span class="cite-chip">${esc(id)}</span>`, empty: `No ${kind.toLowerCase()} record has this id. The link may be out of date, or this part of the data has not been published yet.` });

  async function eventPage(id) {
    const e = CW.data.event(id); if (!e) return notFound('Engagement', id);
    const ix = await index().catch(() => null);
    const ev = CW.data.ev(), sec = ev.filter(x => x.sec === e.sec), k = sec.indexOf(e);
    const prev = sec[k - 1], next = sec[k + 1];
    const reg = U.reg(e.st);
    const approx = e.gp === 'r' || e.gp === 'x';
    const S = [];
    const pIn = ix ? ix.pEv.get(e.id) || [] : [], used = new Set();
    const acH = (e.ac || []).map(n => personLink(n, pIn, used)), ecH = (e.ec || []).map(n => personLink(n, pIn, used));
    const others = pIn.filter(p => !used.has(p.id));
    S.push({ g: 'overview', title: 'Overview', html: `<p class="rw-desc">${esc(e.text || '')}</p>` + kv([
      ['Date as printed', esc(U.printed(e))],
      ['Date', esc(U.range(e.s, e.e)) + (e.dp && e.dp !== 'day' ? ` <span class="dt-note">(${esc(e.dq || e.dp)}: the book gives no exact day)</span>` : '')],
      ['Place', esc(e.nm)],
      ['Region', e.st ? L('region', e.st, reg) : ''],
      ['Type', esc(U.types[e.ty] || cap1(e.ty))],
      ['Result', esc(U.results[e.out] || '')],
      ['Fought against', esc((e.foe || []).join(', '))],
      ['American forces', esc((e.am || []).map(cap1).join(', '))],
      ['Section', e.sec === 'n' ? 'Naval engagements (pp. 107–127)' : 'Military engagements (pp. 3–99)']
    ]) });
    const lossRow = (label, o, est) => `<tr><td>${label}</td>${[...U.lossKeys].map(k => { const v = o[k]; return `<td>${v ? (est && est.includes(k) ? `<span class="rw-est" title="In parentheses in the book: deduced, not reported">(${num(v)})</span>` : num(v)) : '—'}</td>`; }).join('')}<td>${num([...U.lossKeys].reduce((s, k) => s + (o[k] || 0), 0)) || '—'}</td></tr>`;
    const el = e.el || {}, hasEl = Object.values(el).some(v => v);
    S.push({ g: 'overview', title: 'Losses', html: `<div class="dt-tw"><table class="dt-t"><thead><tr><th></th>${U.lossNames.map(n => `<th>${n}</th>`).join('')}<th>Total</th></tr></thead><tbody>${lossRow('American', e, e.est)}${hasEl ? lossRow('Enemy (stated in the text)', el, []) : ''}</tbody></table></div>` +
      `<p class="dt-note">${e.est.length ? 'Figures in parentheses are printed so in the book: the compiler deduced them rather than finding them reported. ' : ''}${hasEl ? (e.elq ? `Enemy losses as the text gives them: “${esc(e.elq)}”; the lower figure is used. ` : 'Enemy losses are only those the description happens to state. ') : 'Peckham records American losses only; the description states no enemy losses. '}A blank in the book is shown as —.</p>` });
    const strength = n => n ? num(n) : '';
    S.push({ g: 'forces', title: 'Forces', html: `<div class="dt-sides"><div class="dt-side dt-su"><h4>American</h4>${kv([['Commanders', acH.join('; ')], ['Strength', strength(e.as)], ['Forces', esc((e.am || []).map(cap1).join(', '))]]) || '<p class="dt-note">The entry names no American commander.</p>'}</div>
      <div class="dt-side dt-sc"><h4>${esc((e.foe || []).length ? e.foe.join(', ') : 'Enemy')}</h4>${kv([['Commanders', ecH.join('; ')], ['Strength', strength(e.es)]]) || '<p class="dt-note">The entry names no enemy commander.</p>'}</div></div>` +
      (others.length ? `<p class="dt-note">Also indexed on this page: ${others.map(p => L('person', p.id, p.n || p.h)).join(', ')}.</p>` : '') });
    if ((e.ships || []).length) {
      const sIn = ix ? ix.sEv.get(e.id) || [] : [];
      const items = e.ships.map(s => { const hit = sIn.find(x => String(x.n || '').toLowerCase() === String(s.n).toLowerCase()); const nm = (s.p ? s.p + ' ' : '') + s.n;
        return `<li>${hit ? L('ship', hit.id, nm) : esc(nm)} ${sideBadge(s.sd)}</li>`; });
      S.push({ g: 'forces', title: 'Ships', n: items.length, html: `<ul class="dt-list">${items.join('')}</ul>` });
    }
    if ((e.fn || []).length || e.q) S.push({ g: 'overview', title: 'Notes', html: `${(e.fn || []).length ? `<ul class="dt-list">${e.fn.map(f => `<li>${esc(f)} <span class="dt-tag">footnote</span></li>`).join('')}</ul>` : ''}${e.q ? `<p class="dt-note">Transcription note: ${esc(e.q)}</p>` : ''}` });
    /* the same week: other engagements within 7 days and 150 miles */
    const t0 = U.d2t(e.s), near = t0 == null ? [] : ev.filter(x => x !== e && x.s && Math.abs(U.d2t(x.s) - t0) <= 7 && (e.la == null || x.la == null || U.distanceMiles([e.la, e.lo], [x.la, x.lo]) <= 150)).sort(byDate);
    if (near.length) S.push({ g: 'timeline', title: 'The same week nearby', n: near.length, html: `<ol class="dt-tl">${near.slice(0, 40).map(evLi).join('')}</ol>` });
    S.push({ g: 'timeline', title: 'In the book', html: `<div class="rw-pn">${prev ? `<a class="btn btn-s dt-btn rw-prev" href="${CW.route.href('event/' + prev.id)}" data-dt="event" data-id="${esc(prev.id)}">${icon('prev')}<span>${esc(U.dateP(prev))} · ${esc(prev.nm)}</span></a>` : '<span></span>'}${next ? `<a class="btn btn-s dt-btn rw-next" href="${CW.route.href('event/' + next.id)}" data-dt="event" data-id="${esc(next.id)}"><span>${esc(U.dateP(next))} · ${esc(next.nm)}</span>${icon('next')}</a>` : ''}</div><p class="dt-note">Previous and next ${e.sec === 'n' ? 'naval action' : 'military engagement'} in the book’s order.</p>` });
    if (e.la != null) {
      const m = mapSection({ point: [e.lo, e.la], pointLabel: U.placeShort(e), events: evPts(near.filter(x => x.la != null)), label: 'Location of ' + e.nm },
        `Position: ${esc(GP[e.gp] || 'located')}${near.length ? '. Smaller dots are other engagements that week nearby.' : '.'}`,
        `<button type="button" class="btn btn-s btn-quiet dt-btn" data-act="showev" data-id="${esc(e.id)}">${icon('map')}<span>Show on map at this date</span></button>`);
      if (m) S.push(m);
    }
    const plIn = ix ? ix.lEv.get(e.id) || [] : [];
    if (plIn.length) S.push({ g: 'related', title: 'Places in the index', html: `<ul class="dt-list">${plIn.map(p => `<li>${L('place', p.id, p.h || p.n)}</li>`).join('')}</ul>` });
    return {
      type: 'event', kind: esc(U.types[e.ty] || 'Engagement') + (e.sec === 'n' ? ' · naval' : ''), dot: GDOT[e.g], title: e.nm || e.id,
      sub: [esc(U.dateP(e)), e.st ? L('region', e.st, reg) : ''].filter(Boolean).join(' · '),
      badges: [e.out ? `<span class="badge${e.out === 'A' ? ' u' : e.out === 'B' ? ' c' : ''}">${esc(U.results[e.out])}</span>` : '', e.major ? '<span class="badge dt-b-blood">Major</span>' : '', approx ? '<span class="badge" title="The position is only a state or region, or a guess">Approximate position</span>' : '', e.dp && e.dp !== 'day' ? '<span class="badge">Approximate date</span>' : ''],
      facts: [['Date', esc(U.dateP(e))], ['Region', esc(reg || '—')], ['American losses', e.loss ? num(e.loss) : '—', U.lossNames.map((n, j) => `${n} ${e[U.lossKeys[j]] || 0}`).join(', ')], ['Book page', e.pg.length ? `<a href="${U.pageUrl(e.pg[0])}" target="_blank" rel="noopener">p. ${esc(e.pg.join(', '))}</a>` : '—']],
      actions: [e.la != null ? `<button type="button" class="btn btn-s btn-primary dt-btn" data-act="showev" data-id="${esc(e.id)}">${icon('map')}<span>Show on map</span></button>` : '',
        e.pg.length ? `<a class="btn btn-s dt-btn" href="${U.pageUrl(e.pg[0])}" target="_blank" rel="noopener">${icon('book')}<span>Book page</span></a>` : ''],
      sections: S, pages: e.pg, srcLabel: 'Printed on'
    };
  }

  function listPage(kind, type, x, evs, extra) {
    evs = evs.slice().sort(byDate);
    const t = lossSum(evs), tot = t.reduce((a, b) => a + b, 0);
    const S = [];
    S.push({ g: 'overview', title: 'Overview', html: kv(extra.kv || []) + (evs.length ? `<div class="dt-tw"><table class="dt-t"><thead><tr><th></th>${U.lossNames.map(n => `<th>${n}</th>`).join('')}<th>Total</th></tr></thead><tbody><tr><td>American losses in these engagements</td>${t.map(v => `<td>${num(v) || '—'}</td>`).join('')}<td>${num(tot) || '—'}</td></tr></tbody></table></div>` : '') });
    if (evs.length) S.push({ g: 'timeline', title: 'Engagements', n: evs.length, html: `<ol class="dt-tl">${evs.map(evLi).join('')}</ol>` });
    else S.push({ g: 'timeline', title: 'Engagements', html: '<p class="dt-note">No engagements are linked to this entry yet.</p>' });
    const pts = evPts(evs);
    if (pts.length) { const m = mapSection({ events: pts, label: 'Engagements of ' + x.title }, 'Dots are sized by American losses.', ''); if (m) S.push(m); }
    (extra.sections || []).forEach(s => S.push(s));
    return { type, kind, dot: extra.dot || 'ink', title: x.title, sub: x.sub, badges: extra.badges, facts: [['Engagements', num(evs.length) || '0'], ['American losses', tot ? num(tot) : '—'], ['Killed', t[0] ? num(t[0]) : '—'], ['Years', esc(yrs(evs) || '—')], ...(extra.facts || [])], sections: S, pages: extra.pages, srcLabel: extra.srcLabel || 'Index entry cites' };
  }
  const evsOf = ids => (ids || []).map(id => CW.data.event(id)).filter(Boolean);

  async function personPage(id) {
    const ix = await index(); const p = ix.p.get(String(id)); if (!p) return notFound('Commander', id);
    return listPage('Commander', 'person', { title: p.n || p.h, sub: esc([p.r, SD[p.sd], p.nv ? 'naval officer' : ''].filter(Boolean).join(' · ')) }, evsOf(p.ev), {
      dot: p.sd === 'A' || p.sd === 'F' ? 'accent' : 'ink', badges: [sideBadge(p.sd), p.nv ? '<span class="badge">Naval</span>' : ''],
      kv: [['Index heading', esc(p.h || '')], ['Rank when first named', esc(p.r || '')], ['Side', esc(SD[p.sd] || '')]], pages: p.p
    });
  }
  async function shipPage(id) {
    const ix = await index(); const s = ix.s.get(String(id)); if (!s) return notFound('Ship', id);
    return listPage('Ship', 'ship', { title: s.n || s.h, sub: esc([SD[s.sd]].filter(Boolean).join(' · ')) }, evsOf(s.ev), {
      dot: 'accent', badges: [sideBadge(s.sd)], kv: [['Index heading', esc(s.h || '')], ['Side', esc(SD[s.sd] || '')]], pages: s.p
    });
  }
  async function placePage(id) {
    const ix = await index(); const l = ix.l.get(String(id)); if (!l) return notFound('Place', id);
    const rc = CW.placeRegion ? CW.placeRegion(l) : U.regCode(l.st), rl = rc ? L('region', rc, U.reg(rc)) : esc(l.st || '');
    return listPage('Place', 'place', { title: l.n || l.h, sub: rl }, evsOf(l.ev), {
      dot: 'slate', kv: [['Index heading', esc(l.h || '')], ['Region', rl]], pages: l.p
    });
  }
  function regionPage(code) {
    const evs = CW.data.ev().filter(e => e.st === code);
    if (!evs.length && !U.states[code]) return notFound('Region', code);
    const mil = evs.filter(e => e.sec !== 'n').length, nav = evs.length - mil;
    const by = {}; evs.forEach(e => { const b = by[e.y] || (by[e.y] = { n: 0, l: 0 }); b.n++; b.l += e.loss; });
    const yrsT = Object.keys(by).sort();
    const yt = yrsT.length ? `<div class="dt-tw"><table class="dt-t"><thead><tr><th>Year</th><th>Engagements</th><th>American losses</th></tr></thead><tbody>${yrsT.map(y => `<tr><td>${y}</td><td>${num(by[y].n)}</td><td>${num(by[y].l) || '—'}</td></tr>`).join('')}</tbody></table></div>` : '';
    const pages = [...new Set(evs.flatMap(e => e.pg))].sort((a, b) => a - b);
    return listPage('State or region', 'region', { title: U.reg(code) || code, sub: esc(code) }, evs, {
      dot: 'slate', kv: [['Military engagements', num(mil)], ['Naval actions', num(nav)]],
      sections: yt ? [{ g: 'overview', title: 'By year', html: yt }] : [], facts: [['Naval', num(nav)]], pages: pages.slice(0, 60), srcLabel: 'Entries printed on'
    });
  }

  /* ================= rendering and presentation ================= */
  let token = 0;
  const loadingHtml = () => `<div class="dt-wrap dt-shell dt-loading" aria-busy="true"><header class="dt-hero"><div class="dt-kind"><i class="dt-dot dt-dot-ink"></i>Loading</div><div class="dt-skel dt-skel-t"></div><div class="dt-skel dt-skel-s"></div></header><div class="dt-facts dt-skel-f">${'<div class="dt-fact"><div class="dt-skel"></div></div>'.repeat(4)}</div><div class="dt-body">${'<div class="dt-skel dt-skel-l"></div>'.repeat(6)}</div></div>`;
  const PAGES = { event: eventPage, person: personPage, ship: shipPage, place: placePage, region: regionPage };
  function render(type, id, box) {
    const my = ++token;
    box.innerHTML = loadingHtml();
    const done = spec => { if (my !== token) return; box.innerHTML = shell(Object.assign({ type }, spec)); afterRender(box); };
    const fail = e => { if (my !== token) return; console.warn('[detail]', e); done(notFound('Record', id)); };
    const go = () => Promise.resolve().then(() => PAGES[type](id)).then(done, fail);
    if (!geo) CW.data.geo().then(g => { geo = g; }).catch(() => {}).then(go); else go();
  }
  const drawer = () => document.getElementById('drawer');
  let scrim = null;
  function setWide(on) {
    const dr = drawer(); if (!dr) return;
    dr.classList.toggle('dt-wide', on);
    if (!scrim) { scrim = document.createElement('div'); scrim.id = 'dt-scrim'; scrim.className = 'scrim'; scrim.addEventListener('click', () => CW.closeDetail()); document.body.appendChild(scrim); }
    scrim.classList.toggle('on', on);
    if (on) placeTop();
    document.body.classList.toggle('dt-open', on);
  }
  function placeTop() {
    const dr = drawer(), top = document.querySelector('.cw-top');
    const h = top && matchMedia('(min-width:1024px)').matches ? Math.max(0, Math.round(top.getBoundingClientRect().bottom)) : 0;
    if (dr) dr.style.setProperty('--dt-top', h + 'px'); if (scrim) scrim.style.top = h + 'px';
  }
  addEventListener('resize', () => { if (scrim && scrim.classList.contains('on')) placeTop(); }, { passive: true });
  function afterRender(box) { const d = drawer(); if (d) d.scrollTop = 0; box.querySelectorAll('.dt-shell').forEach(enhance); }
  Object.keys(PAGES).forEach(t => CW.registerDetail(t, (box, id) => { render(t, id, box); }));

  document.addEventListener('click', ev => {
    const sn = ev.target.closest('.dt-sn');
    if (sn) {
      ev.preventDefault();
      const wrap = sn.closest('.dt-shell'), s = wrap && wrap.querySelector(`:scope > .dt-body > .dt-sec[data-g="${sn.dataset.g}"]`);
      if (s) { const sc = scroller(wrap), nav = sn.closest('.dt-snav'); const y = s.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - nav.offsetHeight - 6;
        spyLock = performance.now() + 700; setCurrent(nav, sn.dataset.g);
        sc.scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
      return;
    }
    const a = ev.target.closest('a[data-dt]');
    if (a && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey && ev.button === 0) { ev.preventDefault(); CW.openDetail(a.dataset.dt, a.dataset.id); return; }
    const b = ev.target.closest('.dt-btn[data-act], .dt-back[data-act]');
    if (b) {
      const act = b.dataset.act, id = b.dataset.id, lbl = b.querySelector('span');
      const flash = t => { if (!lbl) return; const o = lbl.textContent; lbl.textContent = t; b.classList.add('dt-ok'); setTimeout(() => { lbl.textContent = o; b.classList.remove('dt-ok'); }, 1400); };
      const copy = (txt, done) => (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(done, () => prompt('Copy', txt));
      if (act === 'showev') { const e = CW.data.event(id); CW.closeDetail(); CW.showTab('map'); if (e && e.s) CW.map.setDate(e.s); CW.map.focus('event/' + id); }
      else if (act === 'copy') copy(location.href, () => flash('Copied'));
      else if (act === 'cite') copy(b.dataset.cite || '', () => flash('Citation copied'));
      else if (act === 'back') CW.closeDetail();
      return;
    }
    const tr = ev.target.closest('.view table tbody tr');
    if (tr && !ev.target.closest('a,button,input,select,label')) { const l = tr.querySelector('td a[data-dt], td.cwt-pri a'); if (l) l.click(); }
  });
  CW.on('detail', () => setWide(true));
  CW.on('detailclose', w => { if (w === 'drawer') setWide(false); });
  /* sheet (below 1024px): drag the header down to dismiss */
  (() => {
    let y0 = null, dy = 0, dr = null;
    const small = () => matchMedia('(max-width:1023px)').matches;
    document.addEventListener('touchstart', e => { const h = e.target.closest('#drawer.dt-wide .dt-mbar'); if (!h || !small() || e.target.closest('button')) return; dr = h.closest('#drawer'); y0 = e.touches[0].clientY; dy = 0; dr.style.transition = 'none'; }, { passive: true });
    document.addEventListener('touchmove', e => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); dr.style.transform = `translateY(${dy}px)`; }, { passive: true });
    document.addEventListener('touchend', () => { if (y0 == null) return; y0 = null; dr.style.transition = ''; dr.style.transform = ''; if (dy > Math.min(140, dr.clientHeight * .25)) CW.closeDetail(); });
  })();
  CW.onReady(() => { document.body.classList.add('dt-rows'); CW.data.geo().then(g => { geo = g; }).catch(() => {}); });
  CW.detail = { render, shell, enhance, miniSvg, icon, kv, sideBadge, index };
})();
