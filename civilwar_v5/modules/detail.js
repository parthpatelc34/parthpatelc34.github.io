/* detail.js: the detail-page family (spec §5).
   One layout for every record type: detailShell({type, kind, title, sub, badges, facts, actions, sections, src}).
     hero (kicker with coloured dot, display title, subtitle, badges, actions) → fact strip (3–6 cells)
     → sticky section nav (Overview · Timeline · Map · Command · Related · Sources, only groups that have data, scroll-spy)
     → sections in canonical order, each tagged data-g=<group>.
   Other modules use CW.detail.shell(spec) for their own types (oob.js formation, fleet.js vessel/opponent)
   and CW.detail.addSection(wrap, html, group) to insert late sections (chain.js) at the canonical position.
   Presentation: ≥1024 a wide panel min(880px,62vw) over a dimmed scrim; below 1024 a full-screen page with a back bar.
   Routes: #unit/<id>, #event/<id>, #campaign/<id>, #person/<id>, #loc/<id>, #cmd/<id>.
   Data: x/unit, x/event, x/person shards, x/campaigns.json (see DETAIL_DATA.md). */
(() => {
  const CW = window.CW;
  const cap1 = t => { t = String(t || ''); return t ? t[0].toUpperCase() + t.slice(1) : t; };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = d => (CW.util && CW.util.fmt ? CW.util.fmt(d) : d) || '';
  const TAGS = { GARRISON_ACTION: 'Garrison', MUSTERED_OUT: 'Mustered out', DISCHARGED: 'Discharged', MUSTERED_IN: 'Mustered in', ORGANIZING: 'Organizing', ORGANIZED: 'Organized' };
  const tag = c => TAGS[c] || String(c || '').replace(/_/g, ' ').toLowerCase().replace(/^./, m => m.toUpperCase());
  const rngF = (a, b) => a && b && a !== b ? fmt(a) + ' – ' + fmt(b) : fmt(a || b);
  const rngC = (a, b) => { if (!(a && b && a !== b) || a.length !== 10 || b.length !== 10) return rngF(a, b); const fa = fmt(a), fb = fmt(b); if (a.slice(0, 4) !== b.slice(0, 4)) return fa + ' – ' + fb; const ya = ', ' + a.slice(0, 4), da = fa.replace(ya, ''); return a.slice(0, 7) === b.slice(0, 7) ? da + '–' + (+b.slice(8)) + ya : da + ' – ' + fb; };
  const rng = rngC;
  const LREC = { regiments_50_killed: 'Regiments with 50+ killed', unit_total_losses: 'Total losses', event_losses: 'Event losses' };
  const num = n => n == null || n === '' ? '' : (+n).toLocaleString();
  const yr = s => s ? String(s).slice(0, 4) : '';
  const yrs = (a, b) => { const x = yr(a), y = yr(b); return x && y && x !== y ? x + '–' + y.slice(x.slice(0, 2) === y.slice(0, 2) ? 2 : 0) : x || y; };
  const days = (a, b) => { if (!a || !b || a.length < 10 || b.length < 10) return null; const d = Math.round((Date.parse(b) - Date.parse(a)) / 864e5) + 1; return d > 0 ? d : null; };
  const KINDDIR = { U: 'unit', E: 'event', P: 'person' };
  const cache = {};
  const getJSON = url => cache[url] || (cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }).catch(e => { delete cache[url]; throw e; }));
  const shardOf = id => ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
  const rec = id => { const k = KINDDIR[id[0]]; if (!k || !/^[UEP][0-9a-f]{4,}$/i.test(id)) return Promise.resolve(null); return getJSON(`x/${k}/${shardOf(id)}.json`).then(o => o[id] || null).catch(() => null); };
  const campaigns = () => getJSON('x/campaigns.json').catch(() => ({}));

  /* ---------------- icons (1.5px stroke, currentColor) ---------------- */
  const IC = {
    map: '<path d="M2 4.5 6 3l4 1.5L14 3v8.5L10 13l-4-1.5L2 13z"/><path d="M6 3v8.5M10 4.5V13"/>',
    follow: '<circle cx="8" cy="8" r="5"/><circle cx="8" cy="8" r="1.6"/><path d="M8 1v2M8 13v2M1 8h2M13 8h2"/>',
    link: '<path d="M6.5 9.5 9.5 6.5"/><path d="M7 4.5 8.6 2.9a2.6 2.6 0 0 1 3.7 3.7L10.7 8.2M9 11.5l-1.6 1.6a2.6 2.6 0 0 1-3.7-3.7l1.6-1.6"/>',
    cite: '<path d="M3 4h4v4c0 2-1 3-3 4M9 4h4v4c0 2-1 3-3 4"/>',
    back: '<path d="M10 3 5 8l5 5"/>',
    tree: '<path d="M3 3h4v3H3zM9 10h4v3H9zM5 6v5.5h4"/>',
    check: '<path d="m3 8.5 3 3 7-7"/>',
    close: '<path d="M4.5 4.5l7 7M11.5 4.5l-7 7"/>'
  };
  const icon = k => `<svg class="dt-ic" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${IC[k] || ''}</svg>`;

  /* citations: '<key>:<p>,<p>;<key>:<p>' -> one chip per page, labels from x/sources.json (CW.util.citeList); any key accepted */
  const citeList = src => (CW.util && CW.util.citeList ? CW.util.citeList(src) : []);
  function cite(src, max = 6) {
    const L = citeList(src);
    if (!L.length) return '';
    const chip = c => `<span class="cite-chip" title="${esc(c.title)}">${esc(c.text)}</span>`;
    const shown = L.slice(0, max).map(chip).join('');
    const more = L.length > max ? `<span class="cite-chip dt-more" title="${esc(L.slice(max).map(c => c.text).join('; '))}">+${L.length - max}</span>` : '';
    return `<span class="dt-cites">${shown}${more}</span>`;
  }
  const L = (type, id, label) => `<a class="dt-a" href="${CW.route.href(type + '/' + id)}" data-dt="${type}" data-id="${esc(id)}">${esc(label)}</a>`;
  const evName = id => { const e = id && CW.data.event(id); return e ? e.name : ''; };
  const evLink = id => { const n = evName(id); return n ? L('event', id, n) : esc(id || ''); };
  const cpLink = id => { const c = id && CW.data.campaign(id); return c ? L('campaign', id, c.name) : esc(id || ''); };
  const kv = rows => { rows = rows.filter(r => r && r[1] != null && r[1] !== ''); return rows.length ? '<dl class="dt-kv">' + rows.map(([k, v, s]) => `<dt>${k}</dt><dd>${v}${s ? ' ' + cite(s, 3) : ''}</dd>`).join('') + '</dl>' : ''; };
  const more = (items, k = 40) => items.length <= k ? items.join('') : items.slice(0, k).join('') + `<details class="dt-moreitems"><summary>Show ${num(items.length - k)} more</summary>${items.slice(k).join('')}</details>`;
  const lossCells = a => [0, 1, 2, 3].map(i => `<td>${num(a && a[i])}</td>`).join('');
  const parseJ = s => { try { return typeof s === 'string' ? JSON.parse(s) : s; } catch (e) { return null; } };
  const stName = s => (CW.util.states && CW.util.states[s]) || s || '';
  const sideBadge = sd => sd && CW.util.sideBadges ? CW.util.sideBadges(sd) : '';
  const sideTxt = sd => sd && CW.util.sideText ? CW.util.sideText(sd) : '';
  const hasL = () => !CW.util.hasLosses || CW.util.hasLosses();
  const evLoss = e => { if (!e || !hasL()) return ''; const u = +e.unionLoss || ((+e.killed || 0) + (+e.wounded || 0) + (+e.missing || 0)), c = +e.opposingLoss || 0; return [u ? num(u) + ' Union losses' : '', c ? num(c) + ' Confederate losses' : ''].filter(Boolean).join(' · '); };
  const evLossN = e => e ? (+e.unionLoss || ((+e.killed || 0) + (+e.wounded || 0) + (+e.missing || 0))) + (+e.opposingLoss || 0) : 0;
  const SG = { u: 'Union', c: 'Confederate & state forces', n: 'Neutral & other' };
  const grpOf = sd => (CW.util.sideOf ? CW.util.sideOf(sd) : '') || '';
  /* units list, grouped by side when the units carry sides */
  function unitsBySide(units, title, note) {
    const byName = (a, b) => stName(a.state).localeCompare(stName(b.state)) || a.name.localeCompare(b.name, undefined, { numeric: true });
    const li = u => `<li>${L('unit', u.id, u.name)}</li>`;
    if (!units.some(u => u.side)) return units.length ? [{ g: 'related', title, n: units.length, html: `<ul class="dt-list dt-cols">${more(units.sort(byName).map(li), 60)}</ul>${note ? `<p class="dt-note">${note}</p>` : ''}` }] : [];
    const by = { u: [], c: [], n: [] }; units.forEach(u => by[grpOf(u.side) || 'n'].push(u));
    return ['u', 'c', 'n'].filter(g => by[g].length).map(g => ({ g: 'related', title: `${SG[g]} ${title.toLowerCase()}`, n: by[g].length, html: `<ul class="dt-list dt-cols">${more(by[g].sort(byName).map(li), 60)}</ul>` }));
  }

  /* companies: unit shard `co` = [[company, [[kind, d0, d1, place, event_id, text, src], ...]], ...] (pipeline/companies.py) */
  const CO_ORD = 'ABCDEFGHIKLMN';
  const CO_KIND = { organized: 'Organized', mustered_in: 'Mustered in', mustered_out: 'Mustered out', service: 'Service', event: 'Engagement', attached: 'Attached', transferred: 'Transferred', consolidated: 'Consolidated' };
  const coShort = c => CO_ORD.includes(c) || /^\d+$/.test(c) ? 'Co.\u00a0' + c : ({ detachment: 'Detachments', section: 'Sections', veterans: 'Veterans', 'non-veterans': 'Non-veterans', recruits: 'Recruits', 'right wing': 'Right wing', 'left wing': 'Left wing' })[c] || c.replace(/^battalion (\d)$/, (m, n) => n + (['st', 'nd', 'rd'][n - 1] || 'th') + ' Bn.').replace(/^./, m => m.toUpperCase());
  const coLong = c => CO_ORD.includes(c) || /^\d+$/.test(c) ? 'Company ' + c : c.replace(/^battalion (\d)$/, (m, n) => n + (['st', 'nd', 'rd'][n - 1] || 'th') + ' Battalion').replace(/^./, m => m.toUpperCase());
  /* a service row's detachment text -> companies it names ('Cos. "B," "D"' -> ['B','D']); '' when none */
  function coOf(det) {
    const m = String(det || '').match(/\b(?:Compan(?:y|ies)|Co(?:'s|s)?\.?|Cos\.?)\s*((?:["'\u201c\u201d]?[A-IK-N]\b[.,]?["'\u201c\u201d]?(?:\s*(?:,|and|&|to)\s*)*)+)/);
    if (!m) return [];
    const out = []; let rg = false;
    m[1].replace(/([A-IK-N])\b|\bto\b/g, (t, l) => {
      if (!l) { rg = out.length > 0; return t; }
      if (rg) { const a = CO_ORD.indexOf(out[out.length - 1]), b = CO_ORD.indexOf(l); for (let k = a + 1; k <= b; k++) out.push(CO_ORD[k]); rg = false; } else if (!out.includes(l)) out.push(l);
      return t;
    });
    return out;
  }
  function companiesHtml(co) {
    if (!co || !co.length) return '';
    const lettered = co.filter(c => CO_ORD.includes(c[0]) || /^\d+$/.test(c[0]));
    const btns = co.map(([c, es], i) => `<button type="button" class="dt-cobtn${CO_ORD.includes(c) || /^\d+$/.test(c) ? '' : ' dt-cogrp'}" role="tab" id="dt-cob-${esc(c.replace(/\W/g, '_'))}" aria-selected="${i ? 'false' : 'true'}" data-co="${esc(c)}" title="${esc(coLong(c))}: ${es.length} ${es.length === 1 ? 'entry' : 'entries'}"><span class="dt-col">${esc(coShort(c))}</span><span class="dt-coc" aria-label="${es.length} ${es.length === 1 ? 'entry' : 'entries'}">${num(es.length)}</span></button>`).join('');
    const panels = co.map(([c, es], i) => {
      const first = k => es.find(e => e[0] === k);
      const o = first('organized') || first('mustered_in'), m = first('mustered_out');
      const head = [o && `${CO_KIND[o[0]].toLowerCase()} ${fmt(o[1])}${o[3] ? ' at ' + o[3] : ''}`, m && `mustered out ${fmt(m[1])}`].filter(Boolean).map(esc).join(' · ');
      const items = es.map(e => {
        const t = e[4] && evName(e[4]) ? L('event', e[4], e[5] || evName(e[4])) : esc(e[5] || '');
        return `<li class="dt-co-${esc(e[0])}"><span class="dt-d">${esc(rng(e[1], e[2]) || 'Undated')}</span> <span class="dt-tag dt-cok">${esc(CO_KIND[e[0]] || tag(e[0]))}</span> ${t}${e[3] && !(e[5] || '').includes(e[3].split(',')[0]) ? ` <span class="dt-note">${esc(e[3])}</span>` : ''} ${cite(e[6], 2)}</li>`;
      }).join('');
      return `<div class="dt-copanel" role="tabpanel" data-co="${esc(c)}" aria-labelledby="dt-cob-${esc(c.replace(/\W/g, '_'))}"${i ? ' hidden' : ''}><h4 class="dt-coh">${esc(coLong(c))}${head ? ` <span class="dt-note">${head}</span>` : ''}</h4><ol class="dt-tl">${items}</ol></div>`;
    }).join('');
    const grp = co.length > lettered.length;
    const note = lettered.length ? `${num(lettered.length)} ${lettered.length === 1 ? 'company is' : 'companies are'} named in the record${grp ? ', plus detachments or other groups' : ''}. Choose one to see its own timeline; the badge counts its entries.` : `No lettered companies are named in the record, only detachments or other groups.${co.length > 1 ? ' Choose one to see its timeline;' : ''} The badge counts entries.`.replace('; The', '; the');
    return `<p class="dt-note dt-conote">${note}</p><div class="dt-cogrid" role="tablist" aria-label="Companies">${btns}</div>${panels}`;
  }

  /* ================= the shell ================= */
  const G = ['overview', 'timeline', 'map', 'command', 'related', 'sources'];
  const GL = { overview: 'Overview', timeline: 'Timeline', map: 'Map', command: 'Command', related: 'Related', sources: 'Sources' };
  const DOT = { unit: 'u', event: 'blood', campaign: 'accent', person: 'ink', loc: 'slate', cmd: 'u', formation: 'u', vessel: 'verdigris', naval: 'verdigris', opponent: 'c', gov: 'slate' };
  const secHtml = s => s && s.html ? `<section class="dt-sec${s.cls ? ' ' + s.cls : ''}" data-g="${s.g || 'related'}"${s.id ? ` id="${esc(s.id)}"` : ''}>${s.title ? `<h3>${s.title}${s.n != null ? ` <span class="dt-n">${num(s.n)}</span>` : ''}</h3>` : ''}${s.html}</section>` : '';
  function sourcesHtml(spec) {
    const c = spec.src ? cite(spec.src, 24) : '';
    if (!c && !spec.srcHtml) return '';
    const keys = [...new Set(citeList(spec.src).map(x => x.k))], S = (CW.util.sources && CW.util.sources()) || {};
    const titles = keys.map(k => S[k] && S[k].title ? `<i>${esc(S[k].title)}</i>${S[k].short ? ` (${esc(S[k].short)})` : ''}` : '').filter(Boolean);
    return `<p class="dt-src-l">${esc(spec.srcLabel || (spec.kind || 'Record') + ' record')}</p>${c}${spec.srcHtml || ''}<p class="dt-note">Chips give the volume and book page${titles.length ? ' of ' + titles.join('; ') : ''}. Hover a chip for the full reference.</p>`;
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
    if (spec.src || spec.citeText) acts.push(`<button type="button" class="btn btn-s dt-btn" data-act="cite" data-cite="${esc(spec.citeText || citeText(spec))}">${icon('cite')}<span>Cite</span></button>`);
    return `<div class="dt-wrap dt-${esc(type)} dt-shell" data-type="${esc(type)}">
<div class="dt-mbar"><i class="dt-grab" aria-hidden="true"></i><span class="dt-mtitle" title="${esc(spec.title)}">${esc(spec.title)}</span><button type="button" class="dt-back dt-close" data-act="back" aria-label="Close">${icon('close')}</button></div>
<header class="dt-hero dt-head"><div class="dt-kind"><i class="dt-dot dt-dot-${DOT[type] || 'ink'}" aria-hidden="true"></i>${spec.kind || ''}</div><h2 class="dt-title">${esc(spec.title)}</h2>${spec.sub ? `<div class="dt-sub">${spec.sub}</div>` : ''}${spec.crumb || ''}${(spec.badges || []).filter(Boolean).length ? `<div class="dt-badges">${spec.badges.filter(Boolean).join('')}</div>` : ''}<div class="dt-actions">${acts.join('')}</div></header>
${facts.length ? `<dl class="dt-facts" style="--n:${facts.length}">${facts.map(([l, v, t]) => `<div class="dt-fact"${t ? ` title="${esc(t)}"` : ''}><dt>${esc(l)}</dt><dd>${v}</dd></div>`).join('')}</dl>` : ''}
<nav class="dt-snav seg" aria-label="Sections"></nav>
<div class="dt-body">${secs.map(secHtml).join('')}${spec.empty ? `<p class="dt-empty">${spec.empty}</p>` : ''}</div></div>`;
  }
  function citeText(spec) {
    const t = CW.util.citeText ? CW.util.citeText(spec.src) : '';
    return `${t ? t + '. ' : ''}Record: “${spec.title}”. ${location.href}`;
  }

  /* section nav + scroll-spy, run whenever a shell lands in the DOM or gains a section */
  const scroller = wrap => wrap.closest('#drawer') || wrap.closest('.dt-scroll') || document.scrollingElement;
  function refreshNav(wrap) {
    const nav = wrap.querySelector(':scope > .dt-snav'); if (!nav) return;
    const have = new Set([...wrap.querySelectorAll(':scope > .dt-body > .dt-sec[data-g]')].map(s => s.dataset.g));
    const gs = G.filter(g => have.has(g));
    const sig = gs.join(',');
    if (nav.dataset.sig === sig) return;
    nav.dataset.sig = sig;
    nav.hidden = gs.length < 2;
    const cur = nav.querySelector('[aria-current]'); const keep = cur && cur.dataset.g;
    nav.innerHTML = `<span class="dt-seg">${gs.map(g => `<a href="#" class="seg-i dt-sn" data-g="${g}"${g === (keep || gs[0]) ? ' aria-current="true"' : ''}>${GL[g]}</a>`).join('')}</span>`;
    moveBar(nav);
  }
  function moveBar(nav) {
    const a = nav.querySelector('[aria-current]'); if (!a) return;
    if (nav.scrollWidth > nav.clientWidth + 1 && a.offsetLeft < nav.scrollLeft || a.offsetLeft + a.offsetWidth > nav.scrollLeft + nav.clientWidth) nav.scrollTo({ left: a.offsetLeft - 16, behavior: 'smooth' });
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
    const sc = scroller(w); const top = nav.getBoundingClientRect().bottom + 8;
    let g = null;
    for (const s of w.querySelectorAll(':scope > .dt-body > .dt-sec[data-g]')) { if (s.getBoundingClientRect().top <= top) g = s.dataset.g; else break; }
    if (sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 4) { const l = nav.querySelector('.dt-sn:last-of-type'); if (l) g = l.dataset.g; }
    setCurrent(nav, g || (nav.querySelector('.dt-sn') || {}).dataset?.g);
  }
  function enhance(wrap) {
    if (wrap.dataset.enh) { refreshNav(wrap); return; }
    wrap.dataset.enh = '1';
    refreshNav(wrap);
    spyWrap = wrap;
    const sc = scroller(wrap);
    if (sc && !sc._dtSpy) { sc._dtSpy = 1; (sc === document.scrollingElement ? window : sc).addEventListener('scroll', () => { if (!spyRaf) spyRaf = requestAnimationFrame(spy); }, { passive: true }); }
  }
  // late sections (chain.js) go to their canonical place
  function addSection(wrap, html, g, first) {
    if (!html || !wrap || !wrap.isConnected) return;
    const body = wrap.querySelector(':scope > .dt-body') || wrap;
    const t = document.createElement('template'); t.innerHTML = html;
    const nodes = [...t.content.children];
    nodes.forEach(n => { if (n.classList.contains('dt-sec') && !n.dataset.g) n.dataset.g = g || 'related'; });
    const gi = G.indexOf(g || 'related');
    const before = [...body.querySelectorAll(':scope > .dt-sec[data-g]')].find(s => first ? G.indexOf(s.dataset.g) >= gi : G.indexOf(s.dataset.g) > gi) || body.querySelector(':scope > .dt-empty');
    nodes.forEach(n => body.insertBefore(n, before || null));
    refreshNav(wrap);
  }

  /* ================= mini-map ================= */
  let statesTopo = null;
  function miniSvg(o) {
    const W = o.w || 520, H = o.h || 300;
    const route = (o.route || []).filter(p => p && p[0] != null && p[1] != null);
    const evs = (o.events || []).filter(p => p && p[0] != null && p[1] != null);
    const pts = route.concat(evs).map(p => [+p[0], +p[1]]);
    if (o.point) pts.push(o.point);
    if (!pts.length || !window.d3) return '';
    const proj = d3.geoAlbersUsa();
    let fit = pts;
    const ext = d3.extent(pts, p => p[0]), eyt = d3.extent(pts, p => p[1]);
    if (ext[1] - ext[0] < 1.6 && eyt[1] - eyt[0] < 1.2) { const cx = (ext[0] + ext[1]) / 2, cy = (eyt[0] + eyt[1]) / 2; fit = pts.concat([[cx - 1.2, cy - .8], [cx + 1.2, cy + .8]]); }
    try { proj.fitExtent([[22, 22], [W - 22, H - 22]], { type: 'Feature', geometry: { type: 'MultiPoint', coordinates: fit } }); } catch (e) { return ''; }
    const path = d3.geoPath(proj);
    let bg = '';
    if (statesTopo && window.topojson) { const ob = statesTopo.objects[Object.keys(statesTopo.objects)[0]]; bg = `<path class="dt-mm-land" d="${path(topojson.feature(statesTopo, ob)) || ''}"/><path class="dt-mm-st" d="${path(topojson.mesh(statesTopo, ob, (a, b) => a !== b)) || ''}"/>`; }
    const P = p => { const q = proj([+p[0], +p[1]]); return q ? [+q[0].toFixed(1), +q[1].toFixed(1)] : null; };
    let r = '';
    const xy = route.map(P).filter(Boolean);
    if (xy.length > 1) r = `<path class="dt-mm-r" d="M${xy.map(p => p.join(',')).join('L')}"/>`;
    const mx = Math.max(1, ...evs.map(e => +e[3] || 0));
    const dots = evs.map(e => { const q = P(e); if (!q) return ''; const rr = e[3] ? 2.4 + 5 * Math.sqrt((+e[3]) / mx) : 2.6;
      const inner = `<circle class="dt-mm-ev${e[4] ? ' dt-mm-hi' : ''}" cx="${q[0]}" cy="${q[1]}" r="${rr.toFixed(1)}"><title>${esc(e[2] || '')}</title></circle>`;
      return e[5] ? `<a href="${CW.route.href('event/' + e[5])}" data-dt="event" data-id="${esc(e[5])}">${inner}</a>` : inner; }).join('');
    let ends = '';
    if (xy.length > 1) { const a = xy[0], b = xy[xy.length - 1]; ends = `<circle class="dt-mm-a" cx="${a[0]}" cy="${a[1]}" r="4.5"><title>${esc(o.startLabel || 'Start')}</title></circle><circle class="dt-mm-b" cx="${b[0]}" cy="${b[1]}" r="4.5"><title>${esc(o.endLabel || 'End')}</title></circle>`; }
    let pt = '';
    if (o.point) { const q = P(o.point); if (q) pt = `<g class="dt-mm-pt" transform="translate(${q[0]},${q[1]})"><circle r="11" class="dt-mm-halo"/><circle r="5"/></g>${o.pointLabel ? `<text class="dt-mm-lbl" x="${q[0] + 10}" y="${q[1] - 9}">${esc(o.pointLabel)}</text>` : ''}`; }
    return `<svg class="dt-mm" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.label || 'Map')}">${bg}${r}${dots}${ends}${pt}</svg>`;
  }
  function mapSection(o, note, openHtml) {
    let svg = ''; try { svg = miniSvg(o); } catch (e) { console.warn('[detail] map', e); }
    if (!svg) return null;
    return { g: 'map', title: 'Map', html: `<figure class="dt-map">${svg}<figcaption><span class="dt-note">${note || ''}</span>${openHtml || ''}</figcaption></figure>` };
  }
  // for Home cards and other modules: draws into el; opts as miniSvg {route:[[lon,lat]], events:[[lon,lat,title,weight,hi,eventId]], point:[lon,lat]}
  function miniMap(el, opts = {}) {
    const go = () => { el.innerHTML = miniSvg(opts) || ''; return el; };
    if (statesTopo || !CW.data.states) return Promise.resolve(go());
    return CW.data.states().then(t => { statesTopo = t; return go(); }, () => go());
  }
  const openBtn = (act, id, date, label) => `<button type="button" class="btn btn-s btn-quiet dt-btn" data-act="${act}" data-id="${esc(id)}"${date ? ` data-date="${esc(date)}"` : ''}>${icon('map')}<span>${label || 'Open on main map'}</span></button>`;

  /* ================= rendering ================= */
  let token = 0;
  const loadingHtml = () => `<div class="dt-wrap dt-shell dt-loading" aria-busy="true"><header class="dt-hero"><div class="dt-kind"><i class="dt-dot dt-dot-ink"></i>Loading</div><div class="dt-skel dt-skel-t"></div><div class="dt-skel dt-skel-s"></div></header><div class="dt-facts dt-skel-f">${'<div class="dt-fact"><div class="dt-skel"></div></div>'.repeat(4)}</div><div class="dt-body">${'<div class="dt-skel dt-skel-l"></div>'.repeat(6)}</div></div>`;
  function render(type, id, box) {
    const my = ++token;
    box.innerHTML = loadingHtml();
    const done = spec => { if (my !== token) return; box.innerHTML = typeof spec === 'string' ? spec : shell(Object.assign({ type }, spec)); afterRender(box); };
    const fail = e => { if (my !== token) return; console.warn('[detail]', e); done({ kind: 'Record', title: 'Record not found', sub: `<span class="cite-chip">${esc(id)}</span>`, empty: 'This record could not be loaded. The link may be out of date.' }); };
    const fn = { unit: unitPage, event: eventPage, campaign: campaignPage, person: personPage, loc: locPage, cmd: cmdPage, gov: govPage }[type];
    Promise.resolve().then(() => fn(id)).then(done, fail);
  }
  const notFound = (kind, id) => ({ kind, title: 'No record', sub: `<span class="cite-chip">${esc(id)}</span>`, empty: `No ${kind.toLowerCase()} record has this id.` });

  /* ---------------- unit ---------------- */
  async function unitPage(id) {
    const [x, cps] = await Promise.all([rec(id), campaigns()]);
    const core = CW.data.unit(id);
    if (!x && !core) return notFound('Unit', id);
    const u = x || {};
    const name = u.n || core.name;
    const arm = (u.a || (core && core.arm) || '').replace(/_/g, ' ');
    const capF = x => (x ? String(x).replace(/_/g, ' ').replace(/^./, m => m.toUpperCase()) : x);
    const sub = [stName(u.s || (core && core.state)), capF(arm), capF(u.ec), u.td].filter(Boolean).map(esc).join(' · ');
    const lt = u.lt || {};
    const dcs = (parseJ(u.dc) || []).map(d => { const nm = d.to || d.new || d.new_designation_raw || d.unit_raw || d.designation; return nm ? esc([d.date && fmt(d.date), nm + (d.notes ? ` (${d.notes})` : '')].filter(Boolean).join(': ')) : ''; }).filter(Boolean);
    const cws = (parseJ(u.cw) || []).map(d => esc([d.date && fmt(d.date), d.unit_raw].filter(Boolean).join(': ')));
    const hasTrack = (u.tk && u.tk.length > 1) || (core && core.hasTrack);
    const deaths = lt.total != null ? lt.total : core && core.deaths;
    const ev = (u.ev || []).filter(r => { const e = CW.data.event(r[0]); return e && e.cls === 0; });
    const org = u.od || (core && core.organized), mo = u.mo || (core && core.musteredOut);
    const sd = (core && core.side) || u.sd || u.side || '';
    const S = [];
    S.push({ g: 'overview', title: 'Overview', html: kv([
      ['Side', esc(sideTxt(sd))],
      ['Organized', [u.op, u.od && fmt(u.od)].filter(Boolean).map(esc).join(', '), u.ops || null],
      ['Term', esc(u.tm || '')],
      ['Mustered in', esc(u.mi ? fmt(u.mi) : '')],
      ['Mustered out', [u.mo && fmt(u.mo), u.mop].filter(Boolean).map(esc).join(', ')],
      ['Fate', esc(u.f || '')],
      ['Designations', dcs.join('<br>')],
      ['Consolidated', cws.join('<br>')],
      ['Deaths', lt.total != null ? `${num(lt.total)} total` + [lt.officers_killed != null && `officers killed ${num(lt.officers_killed)}`, lt.enlisted_killed != null && `enlisted killed ${num(lt.enlisted_killed)}`, (lt.officers_disease != null || lt.enlisted_disease != null) && `disease ${num((+lt.officers_disease || 0) + (+lt.enlisted_disease || 0))}`].filter(Boolean).map(s => ' · ' + s).join('') : (core && core.deaths ? num(core.deaths) : ''), lt.src || null]
    ]) });
    const ls = u.ls || [];
    if (ls.length) S.push({ g: 'overview', title: 'Losses', n: ls.length, html: `<div class="dt-tw"><table class="dt-t"><thead><tr><th>Record</th><th>Killed</th><th>Wounded</th><th>Capt./missing</th><th>Total</th><th>Off. killed</th><th>Enl. killed</th><th>Disease</th><th>Source</th></tr></thead><tbody>${ls.map(r => `<tr><td>${r[8] ? evLink(r[8]) : esc(LREC[r[0]] || (r[0] || '').replace(/_/g, ' ').replace(/^./, m => m.toUpperCase()))}${r[10] ? ` <span class="dt-tag" title="${esc(r[10])}">${r[10] === 'sum_mismatch' ? 'sum differs' : 'editor total'}</span>` : ''}</td>${[1, 2, 3, 4, 5, 6, 7].map(i => `<td>${num(r[i])}</td>`).join('')}<td>${cite(r[9], 2)}</td></tr>`).join('')}</tbody></table></div>` });
    const sv = u.sv || [];
    if (sv.length) {
      const by = {};
      sv.forEach(r => { const y = String(r[0] || r[1] || '').slice(0, 4) || '—'; (by[y] = by[y] || []).push(r); });
      const html = Object.keys(by).sort((a, b) => a === '—' ? -1 : b === '—' ? 1 : a.localeCompare(b)).map(y => `<div class="dt-year"><div class="dt-yl${y === '—' ? ' dt-yl-u' : ''}">${esc(y === '—' ? 'Undated' : y)}</div><ol class="dt-tl">${by[y].map(r => {
        const txt = r[2] || evName(r[3]) || '';
        const t = r[3] && evName(r[3]) ? L('event', r[3], txt) : esc(txt);
        return `<li class="dt-tl-${esc((r[6] || '').replace(/[^a-z]/gi, ''))}">${r[8] && r[0] ? `<span class="dt-d dt-est" title="Approximate date, estimated from neighbouring entries">c.\u00a0${esc(rng(r[0].slice(0, 7), r[1] && r[1].slice(0, 7) > r[0].slice(0, 7) ? r[1] : ''))}</span>` : `<span class="dt-d">${esc(rng(r[0], r[1]))}</span>`} ${t}${r[7] ? (cl => cl.length ? ` <button type="button" class="dt-tag dt-cotag" data-co="${esc(cl[0])}" title="${esc(r[7])}">${cl.length > 1 ? 'Cos.' : 'Co.'} ${esc(cl.join(', '))}</button>` : ` <span class="dt-tag">${esc(tag(r[7]))}</span>`)(coOf(r[7])) : ''}${r[6] ? ` <span class="dt-tag">${esc(tag(r[6]))}</span>` : ''} ${cite(r[5], 2)}</li>`;
      }).join('')}</ol></div>`).join('');
      const est = sv.some(r => r[8] && r[0]);
      S.push({ g: 'timeline', title: 'Service', n: sv.length, html: html + (est ? '<p class="dt-note dt-estnote"><span class="dt-d dt-est">c.</span> Approximate: the record gives no date, so it is estimated from the neighbouring entries.</p>' : '') });
    }
    if (u.co && u.co.length) S.push({ g: 'timeline', title: 'Companies', n: u.co.length, cls: 'dt-cos', id: 'dt-companies', html: companiesHtml(u.co) });
    if (u.tk && u.tk.length > 1) {
      const tk = u.tk;
      const m = mapSection({ route: tk.map(p => [p[1], p[2]]), events: tk.filter(p => p[3] && p[1] != null).map(p => [p[1], p[2], fmt(p[0]) + ' · ' + evName(p[3]), 0, 0, p[3]]), label: 'Route of ' + name, startLabel: 'Start ' + fmt(tk[0][0]), endLabel: 'End ' + fmt(tk[tk.length - 1][0]) },
        `${num(tk.length)} stops, ${esc(fmt(tk[0][0]))} to ${esc(fmt(tk[tk.length - 1][0]))}. Positions are drawn from the service record.`, hasTrack ? openBtn('follow', id, '', 'Follow on main map') : '');
      if (m) S.push(m);
    }
    const at = (u.at || []).slice().sort((a, b) => String(a[0] || a[1] || '').localeCompare(String(b[0] || b[1] || '')));
    if (at.length) {
      const items = at.map(r => {
        const chain = [r[2], r[3], r[4], r[5]].filter(Boolean).map(esc).join(' <span class="dt-sep">›</span> ');
        const other = [r[6] && 'Dept. of ' + r[6], r[7], r[8]].filter(Boolean).map(esc).join('; ');
        return `<li><span class="dt-d">${esc(rng(r[0], r[1]))}</span><span class="dt-chain">${chain || other}${chain && other ? ` <span class="dt-note">(${other})</span>` : ''}${r[11] ? ` <span class="dt-tag">${esc(tag(r[11]))}</span>` : ''}</span> ${cite(r[10], 2)}</li>`;
      });
      S.push({ g: 'command', title: 'Attachments as printed', n: at.length, html: `<ol class="dt-chainlist">${more(items, 25)}</ol>` });
    }
    if (ev.length) {
      const items = ev.map(r => { const e = CW.data.event(r[0]); return `<li><span class="dt-d">${esc(rng(e.start, e.end))}</span> ${L('event', e.id, e.name)}${r[1] ? ` <span class="dt-tag">${esc(r[1])}</span>` : ''}${r[2] ? ` <span class="dt-tag" title="Corroborated by: ${esc(r[2])}">${esc(r[2])}</span>` : ''}${evLoss(e) ? ` <span class="dt-note">${evLoss(e)}</span>` : ''}</li>`; });
      S.push({ g: 'related', title: 'Battles and engagements', n: ev.length, html: `<ul class="dt-list dt-rel">${more(items, 30)}</ul>` });
    }
    const cp = u.cp || [];
    if (cp.length) S.push({ g: 'related', title: 'Campaigns', n: cp.length, html: `<ul class="dt-list dt-cols">${cp.map(c => `<li>${cps[c] ? L('campaign', c, cps[c].n) : cpLink(c)} <span class="dt-note">${esc(cps[c] ? rng(cps[c].d0, cps[c].d1) : '')}</span></li>`).join('')}</ul>` });
    return {
      kind: arm ? 'Unit · ' + esc(cap1(arm)) : 'Unit', title: name, sub, badges: [sideBadge(sd)],
      facts: [org ? ['Organized', esc(fmt(org))] : null, mo ? ['Mustered out', esc(fmt(mo))] : null, ['Engagements', num(ev.length) || '0'], deaths != null ? ['Deaths', num(deaths)] : null, ['Service entries', num(sv.length)]],
      actions: [hasTrack && !CW.follow ? `<button type="button" class="btn btn-s btn-primary dt-btn" data-act="follow" data-id="${esc(id)}">${icon('follow')}<span>Follow on map</span></button>` : ''],
      sections: S, src: u.src,
      empty: !sv.length && !at.length && !ev.length ? `The records give no service record for this unit.${cws.length ? ' See the consolidation above.' : ''}` : ''
    };
  }

  /* ---------------- event ---------------- */
  function otherNames(nv, name) {
    const list = [].concat(nv || []).join(';').split(';').map(s => s.trim().replace(/[.;,]+$/, '')).filter(Boolean);
    const key = s => s.toLowerCase().replace(/^(the )?(battle|action|engagement|skirmish|siege|assault)( of| at| on| near)? /, '').replace(/,? ?(pa|penna|va|tenn|ga|md|miss|ky|mo|la|ark|n\.? ?c|s\.? ?c|ala|fla|tex|w\.? ?va)\b\.?/g, '').replace(/\b(jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)\w*\.? [\d\- ,'to]+$/, '').replace(/[^a-z0-9]/g, '');
    const seen = new Set([key(name)]), out = [];
    const inv = s => { const m = /^([A-Za-z ]+?),\s*(.+)$/.exec(s); return m && /^(skirmish|skirmishes|raid|action|engagement|affair|battle|siege|expedition|scout|reconnaissance|attack|assault|demonstration|operations?)$/i.test(m[1].trim()); };
    for (const s of list) { if (inv(s)) continue; const k = key(s); if (k && !seen.has(k)) { seen.add(k); out.push(s); } }
    return out.slice(0, 8).join('; ');
  }
  const CLS = ['Engagement', 'Operation', 'Movement', 'Campaign record', 'Proceeding'];
  async function eventPage(id) {
    const [x, cps, old] = await Promise.all([rec(id), campaigns(), CW.data.eventDetail ? Promise.resolve(CW.data.eventDetail(id)).catch(() => null) : null]);
    const core = CW.data.event(id);
    if (!x && !core) return notFound('Event', id);
    const e = x || {};
    const name = e.n || core.name;
    const d0 = e.d0 || (core && core.start), d1 = e.d1 || (core && core.end);
    const typ = e.t || (core && core.type) || '';
    const st = stName(e.st || (core && core.state));
    const sub = [esc(rng(d0, d1)), esc(st)].filter(Boolean).join(' · ');
    const onMap = core && core.lat != null;
    const plSeen = new Set(); const plRaw = (e.pl || []).filter(p => { const k = String(p[1] || '').toLowerCase().trim(); if (plSeen.has(k)) return false; plSeen.add(k); return true; });
    const places = plRaw.map(p => p[0] ? L('loc', p[0], p[1]) : esc(p[1]));
    const o = old || {};
    const cpHtml = (e.cp || []).map(c => cps[c] ? L('campaign', c, cps[c].n) : cpLink(c)).join(', ') || (core && core.campaignId ? cpLink(core.campaignId) : esc(e.cpn || ''));
    const S = [];
    S.push({ g: 'overview', title: 'Overview', html: kv([
      ['Date', esc(rng(d0, d1)), e.src],
      ['Type', esc(cap1(String(typ).replace(/_/g, ' ')))],
      ['Sides', esc(sideTxt(core && core.sides))],
      ['Places', places.join(', ')],
      ['Other names', esc(otherNames(o.nv, name))],
      ['Campaign', cpHtml],
      ['Result', esc(e.r || o.r || ''), e.r ? e.src : null],
      ['Summary', esc(String(o.sm || '').split(';').map(x => x.trim()).filter(Boolean).join('; ')), o.sm ? o.src : null]
    ]) });
    const uc = o.uc ? (Array.isArray(o.uc) ? o.uc.join('; ') : o.uc) : '';
    const oc = o.oc ? (Array.isArray(o.oc) ? o.oc.join('; ') : o.oc) : '';
    const of = (e.of || []).map(r => `<li>${esc(r[1])}${r[2] ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''} ${cite(r[3], 2)}</li>`);
    const uu = (core && core.units && core.units.length ? core.units : e.uu) || [];
    const opName = !e.ops || /^(csa|c\.s\.a\.?|confederates?|rebels?)$/i.test(e.ops) || /^state[:\-_]/i.test(e.ops) ? 'Confederate' : (CW.util.sideLabel ? CW.util.sideLabel(e.ops) : e.ops);
    const uuU = uu.map(u => CW.data.unit(u)).filter(Boolean), uS = uuU.some(u => u.side);
    const nU = uS ? uuU.filter(u => grpOf(u.side) === 'u').length : uu.length, nC = uS ? uuU.filter(u => grpOf(u.side) === 'c').length : 0;
    const uKv = kv([['Strength', num(e.us), e.us ? e.src : null], ['Commanders', esc(uc), uc ? o.src : null], ['Units', nU ? num(nU) + ' named in the records' : '']]);
    const cKv = kv([['Strength', num(e.os), e.os ? e.src : null], ['Commanders', esc(oc), oc ? o.src : null], ['Units', nC ? num(nC) + ' named in the records' : '']]);
    /* v5: x/event fo = every participant, both sides: [id, name, kind, side, roles, src] */
    const FOK = { U: 'unit', C: 'cmd', V: 'vessel', P: 'person', O: 'gov' };
    const foLi = r => { const id = r[0] || '', k = FOK[id[0]], ok2 = k && (k !== 'unit' || CW.data.unit(id)) && (k !== 'cmd' || !CW.data.orgsLoaded() || CW.data.command(id));
      return `<li>${ok2 ? L(k, id, r[1] || id) : esc(r[1] || id)}${r[2] ? ` <span class="dt-tag">${esc(cap1(r[2]))}</span>` : ''}${r[3] && CW.util.sideList(r[3]).length > 1 || (r[3] && /^state/i.test(r[3])) ? ` <span class="dt-note">${esc(sideTxt(r[3]))}</span>` : ''}${r[4] ? ` <span class="dt-note">${esc(String(r[4]).split(';').filter(Boolean).join(', '))}</span>` : ''} ${cite(r[5], 2)}</li>`; };
    const fo = Array.isArray(e.fo) ? e.fo : null;
    if (fo && fo.length) {
      const G = { u: [], c: [], n: [] }; fo.forEach(r => G[grpOf(r[3]) || 'n'].push(r));
      const col = (g, h, cls, extra) => `<div class="dt-side ${cls}"><h4>${h}</h4>${extra || ''}${G[g].length ? `<ul class="dt-list">${more(G[g].map(foLi), 15)}</ul>` : (!extra ? '<p class="dt-note">None recorded.</p>' : '')}</div>`;
      /* persons are already in fo, so the d/e commander lists are not repeated here */
      const uX = kv([['Strength', num(e.us), e.us ? e.src : null]]), cX = kv([['Strength', num(e.os), e.os ? e.src : null]]);
      S.push({ g: 'overview', title: 'Forces', n: fo.length, html: `<div class="dt-sides">${col('u', 'Union', 'dt-su', uX)}${col('c', 'Confederate', 'dt-sc', cX)}</div>${G.n.length ? `<div class="dt-side"><h4>Neutral, other or side not given</h4><ul class="dt-list">${more(G.n.map(foLi), 15)}</ul></div>` : ''}` });
    } else if (uKv || cKv || of.length) S.push({ g: 'overview', title: 'Forces', html: `<div class="dt-sides"><div class="dt-side dt-su"><h4>Union</h4>${uKv || '<p class="dt-note">None recorded.</p>'}</div>
      <div class="dt-side dt-sc"><h4>${esc(opName)}</h4>${cKv}${of.length ? `<ul class="dt-list">${more(of, 15)}</ul>` : (!cKv ? '<p class="dt-note">None recorded.</p>' : '')}</div></div>` });
    const uk = e.uk || (core ? [core.killed, core.wounded, core.missing, core.unionLoss] : null), ok = e.ok || (core && core.opposingLoss ? [null, null, null, core.opposingLoss] : null);
    const lr = e.lr || [];
    if ((uk && uk.some(v => v)) || (ok && ok.some(v => v)) || lr.length) {
      let t = `<div class="dt-tw"><table class="dt-t"><thead><tr><th></th><th>Killed</th><th>Wounded</th><th>Capt./missing</th><th>Total</th><th>Source</th></tr></thead><tbody>`;
      if (uk && uk.some(v => v)) t += `<tr><td>Union losses</td>${lossCells(uk)}<td>${cite(e.src, 2)}</td></tr>`;
      if (ok && ok.some(v => v)) t += `<tr><td>${esc(opName)} losses</td>${lossCells(ok)}<td>${cite(e.src, 2)}</td></tr>`;
      lr.forEach(r => { const lab0 = r[0] && /^(usa|csa|state[:\-_]|neutral|unknown)/i.test(r[0]) ? sideTxt(r[0]) + ' losses (as printed)' : String(r[0] || 'loss record').replace(/_/g, ' '); t += `<tr class="dt-lr"><td>${esc(lab0)}${r[6] ? ` <span class="dt-tag">${esc(r[6] === 'sum_mismatch' ? 'sum differs' : 'editor total')}</span>` : ''}</td>${lossCells([r[1], r[2], r[3], r[4]])}<td>${cite(r[5], 2)}</td></tr>`; });
      S.push({ g: 'overview', title: 'Casualties', html: t + '</tbody></table></div>' });
    }
    const dd = d => d === 0 ? 'same day' : `${Math.abs(d)} day${Math.abs(d) === 1 ? '' : 's'} ${d < 0 ? 'earlier' : 'later'}`;
    const nb = (e.nb || []).filter(r => Math.abs(r[2] || 0) <= 7 && CW.data.event(r[0])).sort((a, b) => (a[2] || 0) - (b[2] || 0) || a[1] - b[1]);
    if (nb.length) S.push({ g: 'timeline', title: 'The same week nearby', n: nb.length, html: `<ol class="dt-tl">${nb.map(r => { const n = CW.data.event(r[0]); return `<li class="dt-cls${n.cls}"><span class="dt-d">${esc(fmt(n.start))}</span> ${L('event', n.id, n.name)} <span class="dt-note">${dd(r[2] || 0)}${r[1] * 0.621 >= 1 ? ` · ${Math.round(r[1] * 0.621)} mi away` : ''}</span></li>`; }).join('')}</ol>` });
    if (e.nv && e.nv.length) S.push({ g: 'timeline', title: 'Naval actions', html: `<ul class="dt-list">${e.nv.map(r => `<li>${esc(r[1])} <span class="dt-tag">${esc(r[2] || '')}</span> ${cite(r[3], 2)}</li>`).join('')}</ul>` });
    if (onMap) {
      const nbe = nb.map(r => CW.data.event(r[0])).filter(n => n && n.lat != null).map(n => [n.lon, n.lat, n.name + ' · ' + fmt(n.start), 0, 0, n.id]);
      const m = mapSection({ point: [core.lon, core.lat], pointLabel: (plRaw[0] && plRaw[0][1]) || '', events: nbe, label: 'Location of ' + name },
        nbe.length ? `Smaller dots are other events within a week and nearby.` : 'Location as geocoded from the place name.', openBtn('showev', id, d0, 'Show on map at this date'));
      if (m) S.push(m);
    }
    S.push(...unitsBySide(uuU, 'Units engaged', 'From the records of the units.'));
    const ul = uk ? (+uk[3] || (+uk[0] || 0) + (+uk[1] || 0) + (+uk[2] || 0)) : 0;
    const cl = ok ? (+ok[3] || (+ok[0] || 0) + (+ok[1] || 0) + (+ok[2] || 0)) : 0;
    const cls = e.c != null ? e.c : core && core.cls;
    const k17 = core && core.klass ? cap1(core.klass) : '';
    return {
      kind: esc(k17 || CLS[cls] || 'Event'), title: name, sub,
      badges: [typ ? `<span class="badge dt-b-${cls === 0 ? 'blood' : 'slate'}">${esc(cap1(String(typ).replace(/_/g, ' ')))}</span>` : '', core && core.major ? '<span class="badge dt-b-blood">Major battle</span>' : '', sideBadge(core && core.sides)],
      facts: [['Dates', esc(rngC(d0, d1) || '—'), rng(d0, d1)], ['Place', esc((plRaw[0] && plRaw[0][1]) || st || '—')], ul ? ['Union losses', num(ul)] : null, cl ? ['Confederate losses', num(cl)] : null, ['Units engaged', num(uu.length) || '—'], e.us ? ['Union strength', num(e.us)] : null, e.os ? ['Confederate strength', num(e.os)] : null],
      actions: [onMap || e.xy ? `<button type="button" class="btn btn-s btn-primary dt-btn" data-act="showev" data-id="${esc(id)}" data-date="${esc(d0 || '')}">${icon('map')}<span>Show on map</span></button>` : ''],
      sections: S, src: e.src || o.src
    };
  }

  /* ---------------- campaign ---------------- */
  async function campaignPage(id) {
    const cps = await campaigns();
    const c = cps[id], core = CW.data.campaign(id);
    if (!c && !core) return notFound('Campaign', id);
    const evIds = core ? core.events || [] : [];
    const unFromEv = () => { const s = new Set(); evIds.forEach(i => { const e = CW.data.event(i); (e && e.units || []).forEach(u => s.add(u)); }); return [...s]; };
    const k = Object.assign({}, c || { n: core.name, th: core.theater, k: core.kind, d0: core.start, d1: core.end, st: (core.states || []).join(';'), ev: evIds });
    if (!Array.isArray(k.ev)) k.ev = evIds; if (!Array.isArray(k.un)) k.un = unFromEv(); if (!Array.isArray(k.rec)) k.rec = [];
    const cLoss = k.ev.reduce((s, i) => { const e = CW.data.event(i); return s + (e && e.cls === 0 ? +e.opposingLoss || 0 : 0); }, 0);
    const recs = await Promise.all((k.rec || []).slice(0, 4).map(rec));
    const srcs = recs.filter(Boolean).map(r => r.src).filter(Boolean).join(';');
    const S = [];
    const loss = Array.isArray(k.uk) ? (k.uk[3] || (+k.uk[0] || 0) + (+k.uk[1] || 0) + (+k.uk[2] || 0)) : 0;
    S.push({ g: 'overview', title: 'Overview', html: kv([
      ['Span', esc(rng(k.d0, k.d1))],
      ['Theater', esc(k.th || '')],
      ['States', esc((k.st || '').split(';').filter(Boolean).map(stName).join(', '))],
      ['Part of', k.par ? (cps[k.par] ? L('campaign', k.par, cps[k.par].n) : cpLink(k.par)) : ''],
      ['Also called', esc((k.al || '').split(';').filter(s => s && s !== k.n).join('; '))],
      ['Sides', esc(sideTxt(core && core.sides))],
      ['Confederate losses', cLoss ? `${num(cLoss)} <span class="dt-note">summed from the events below</span>` : ''],
      ['Union losses', loss ? `${num(loss)} (killed ${num(k.uk[0])}, wounded ${num(k.uk[1])}, captured/missing ${num(k.uk[2])}) <span class="dt-note">summed from the events below</span>` : ''],
      ['Campaign record', (k.rec || []).map(evLink).join(', '), srcs]
    ]) });
    const ev = (k.ev || []).map(i => CW.data.event(i)).filter(Boolean);
    if (ev.length) {
      const items = ev.map(e => `<li class="dt-cls${e.cls}"><span class="dt-d">${esc(rng(e.start, e.end))}</span> ${L('event', e.id, e.name)}${evLoss(e) ? ` <span class="dt-note">${evLoss(e)}</span>` : ''}</li>`);
      S.push({ g: 'timeline', title: 'Events in order', n: ev.length, html: `<ol class="dt-tl dt-evl">${more(items, 80)}</ol>` });
      const ge = ev.filter(e => e.lat != null);
      const szd = ge.some(e => evLossN(e));
      const m = mapSection({ events: ge.map(e => [e.lon, e.lat, e.name + ' · ' + fmt(e.start), evLossN(e), e.cls === 0, e.id]), label: 'Events of ' + k.n },
        `${num(ge.length)} of ${num(ev.length)} events placed${szd ? '; dots are sized by losses' : ''}.`, openBtn('showcamp', id, '', 'Show campaign on map'));
      if (m) S.push(m);
    }
    const subs = Object.entries(cps).filter(([, v]) => v.par === id);
    if (subs.length) S.push({ g: 'related', title: 'Sub-campaigns', n: subs.length, html: `<ul class="dt-list">${subs.map(([cid, v]) => `<li>${L('campaign', cid, v.n)} <span class="dt-note">${esc(rng(v.d0, v.d1))}</span></li>`).join('')}</ul>` });
    const un = (k.un || []).map(u => CW.data.unit(u)).filter(Boolean);
    S.push(...unitsBySide(un, 'Units'));
    const dn = days(k.d0, k.d1);
    return {
      kind: k.k === 'campaign' || !k.k ? 'Campaign' : esc(tag(k.k)), title: k.n,
      sub: [esc(rng(k.d0, k.d1)), esc(k.th ? k.th + ' theater' : '')].filter(Boolean).join(' · '),
      facts: [['Dates', esc(yrs(k.d0, k.d1) || '—'), rng(k.d0, k.d1)], ['Days', dn ? num(dn) : '—'], ['Events', num(ev.length) || '—'], loss ? ['Union losses', num(loss)] : null, cLoss ? ['Confederate losses', num(cLoss)] : null, ['Units', num(un.length) || '—']],
      badges: [sideBadge(core && core.sides)],
      actions: [`<button type="button" class="btn btn-s btn-primary dt-btn" data-act="showcamp" data-id="${esc(id)}">${icon('map')}<span>Show on map</span></button>`],
      sections: S, src: srcs, srcLabel: 'Campaign record'
    };
  }

  /* ---------------- person ---------------- */
  let personIdx = null;
  const norm = s => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
  async function masterPersonId(id) {
    if (/^\d+$/.test(id)) id = 'P' + id;
    if (!/^P\d+$/.test(id) || id.length >= 11) return id;
    const org = await CW.data.orgs(); const p = org.persons[+id.slice(1)];
    if (!p) return null;
    if (!personIdx) { const s = await getJSON('x/search.json').catch(() => null); personIdx = {}; if (s) for (const r of s.rows) if (r[0] === 'p') { const n = norm(r[2]); if (!personIdx[n]) personIdx[n] = r[1]; } }
    return personIdx[norm(p[0])] || { orgRow: p };
  }
  /* v5: ev (E-ids) and wh (where-rows [d0, d1, passage, E-id|null, [lon,lat]|null, src, kind, place, L-id]) on persons, formations, vessels */
  function evWhSections(evIds, wh, label) {
    const out = [];
    const evs = (evIds || []).map(i => CW.data.event(i)).filter(Boolean).sort((a, b) => String(a.start || '9').localeCompare(String(b.start || '9')));
    if (evs.length) out.push({ g: 'timeline', title: 'Events', n: evs.length, html: `<ol class="dt-tl">${more(evs.map(e => `<li class="dt-cls${e.cls}"><span class="dt-d">${esc(rng(e.start, e.end) || 'undated')}</span> ${L('event', e.id, e.name)}</li>`), 40)}</ol>` });
    const W = (wh || []).filter(r => Array.isArray(r)).slice().sort((a, b) => String(a[0] || '9').localeCompare(String(b[0] || '9')));
    const WK = { station: 'At', moved: 'Moved to', moved_from: 'Left' };
    if (W.length) out.push({ g: 'timeline', title: 'Where the records put ' + (label || 'it'), n: W.length, html: `<ol class="dt-tl">${more(W.map(r => { const place = r[8] && CW.data.loc(r[8]) ? L('loc', r[8], r[7] || CW.data.loc(r[8]).name) : esc(r[7] || ''); const ev = r[3] && CW.data.event(r[3]);
      return `<li><span class="dt-d">${esc(rng(r[0], r[1]) || 'undated')}</span> ${WK[r[6]] ? `<span class="dt-tag">${WK[r[6]]}</span> ` : ''}${place}${ev ? ` · ${L('event', ev.id, ev.name)}` : ''}${r[2] ? ` <span class="dt-note">${esc(String(r[2]).slice(0, 220))}</span>` : ''} ${cite(r[5], 2)}</li>`; }), 30)}</ol>` });
    return out;
  }

  async function personPage(id) {
    const m = await masterPersonId(id);
    if (!m) return notFound('Person', id);
    if (m.orgRow) {
      const p = m.orgRow, org = CW.data.orgsLoaded(), sur = p[0], psd = CW.util.personSide ? CW.util.personSide(p) : '';
      const cmds = org ? Object.entries(org.cmd).filter(([, c]) => (c.cc || []).some(r => r[0] === sur)) : [];
      return {
        kind: 'Person', title: p[0], sub: esc([String(p[1] || '').split(';').map(t => t.trim()).filter(Boolean).join(', '), p[2]].filter(Boolean).join(' · ')), badges: [sideBadge(psd)],
        facts: [['Rank', esc(String(p[1] || '—').split(/[;,]/).pop().trim())], ['Commands held', num(cmds.length) || '0']],
        sections: [{ g: 'overview', title: 'Overview', html: kv([['Side', esc(sideTxt(psd))], ['Ranks', esc(String(p[1] || '').split(';').map(t => t.trim()).filter(Boolean).join(', ')), p[3]], ['Fate', esc(p[2] || ''), p[2] ? p[3] : null]]) },
          { g: 'command', title: 'Commands', n: cmds.length, html: cmds.length ? `<ol class="dt-tl">${cmds.map(([cid, c]) => { const r = c.cc.find(r => r[0] === sur); return `<li><span class="dt-d">${esc(rng(r[2], r[3]) || 'date unknown')}</span> ${L('cmd', cid, c.n)} <span class="dt-note">${esc(r[1] || '')}</span> ${cite(c.src, 2)}</li>`; }).join('')}</ol>` : '' }],
        src: p[3], srcLabel: 'Person record'
      };
    }
    const x = await rec(m);
    if (!x) return notFound('Person', id);
    const xsd = x.sd || x.side || '';
    const cmd = x.cmd || [];
    const dts = cmd.flatMap(r => [r[4], r[5]]).filter(Boolean).sort();
    const S = [{ g: 'overview', title: 'Overview', html: kv([['Side', esc(sideTxt(xsd))], ['Branch', esc(cap1(x.b || ''))], ['Ranks', esc(String(x.rk || '').split(';').map(t => t.trim()).filter(Boolean).join(', ')), x.src], ['Fate', esc(x.f || ''), x.f ? x.src : null], ['Also written', esc((x.va || '').split(';').filter(v => v && v !== x.n).join('; '))]]) }];
    if (cmd.length) S.push({ g: 'command', title: 'Commands', n: cmd.length, cls: 'dt-cmds', html: `<ol class="dt-tl">${cmd.map(r => `<li><span class="dt-d">${esc(rng(r[4], r[5]) || 'date unknown')}</span> ${r[0] ? L('cmd', r[0], r[1]) : esc(r[1])}${r[2] ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''}${r[3] ? ` <span class="dt-note">${esc(r[3])}</span>` : ''}${r[7] ? ' <span class="dt-tag" title="Dates inferred, not printed">inferred</span>' : ''} ${cite(r[6], 3)}</li>`).join('')}</ol>` });
    const ro = x.ro || [];
    S.push(...evWhSections(x.ev, x.wh, 'this person'));
    if (ro.length) S.push({ g: 'related', title: 'Roles as printed', n: ro.length, html: `<ul class="dt-list">${more(ro.map(r => `<li>${esc(r[0] || '')} ${esc(r[1] || '')} <span class="dt-note">${esc(rng(r[2], r[3]))}</span></li>`), 30)}</ul>` });
    const rk = String(x.rk || '').split(/[;,]/).map(s => s.trim()).filter(Boolean);
    return {
      kind: cmd.length ? 'Commander' : 'Person', title: x.n, sub: [esc(sideTxt(xsd)), esc(cap1(x.b || ''))].filter(Boolean).join(' · '),
      badges: [sideBadge(xsd)],
      facts: [['Rank', esc(rk[rk.length - 1] || '—')], ['Commands held', num(cmd.length) || '0'], ['Years', esc(dts.length ? yrs(dts[0], dts[dts.length - 1]) : '—')]],
      sections: S, src: x.src, srcLabel: 'Person record'
    };
  }

  /* ---------------- place ---------------- */
  function locPage(id) {
    const l = CW.data.loc(id); if (!l) return notFound('Place', id);
    const evs = l.events.map(i => CW.data.event(i)).filter(Boolean).sort((a, b) => (a.start || '').localeCompare(b.start || ''));
    const S = [{ g: 'overview', title: 'Overview', html: kv([['State', esc(stName(l.state))], ['Coordinates', l.lat != null ? `${(+l.lat).toFixed(3)}, ${(+l.lon).toFixed(3)} <span class="dt-note">(© OpenStreetMap contributors, ODbL)</span>${window.d3 && !d3.geoAlbersUsa()([+l.lon, +l.lat]) ? ' <span class="dt-note">· outside the map</span>' : ''}` : 'Not located']]) }];
    if (evs.length) S.push({ g: 'timeline', title: 'Events here', n: evs.length, html: `<ol class="dt-tl">${more(evs.map(e => `<li class="dt-cls${e.cls}"><span class="dt-d">${esc(rng(e.start, e.end))}</span> ${L('event', e.id, e.name)}${evLoss(e) ? ` <span class="dt-note">${evLoss(e)}</span>` : ''}</li>`), 60)}</ol>` });
    if (l.lat != null) { const m = mapSection({ point: [l.lon, l.lat], pointLabel: l.name, label: 'Location of ' + l.name }, 'Geocoded position.', ''); if (m) S.push(m); }
    const loss = hasL() ? evs.reduce((s, e) => s + (+e.unionLoss || 0), 0) : 0, lossCf = hasL() ? evs.reduce((s, e) => s + (+e.opposingLoss || 0), 0) : 0;
    const ys = evs.map(e => e.start).filter(Boolean);
    return { kind: 'Place', title: l.name, sub: esc(stName(l.state)), facts: [['State', esc(stName(l.state) || '—')], ['Events', num(evs.length)], loss ? ['Union losses', num(loss)] : null, lossCf ? ['Confederate losses', num(lossCf)] : null, ['Years', esc(ys.length ? yrs(ys[0], ys[ys.length - 1]) : '—')]], sections: S };
  }

  /* ---------------- command (orgs.json) ---------------- */
  const RANK_S = { 'Major General': 'Maj. Gen.', 'Brigadier General': 'Brig. Gen.', 'Lieutenant General': 'Lt. Gen.', 'Lieutenant Colonel': 'Lt. Col.', 'Colonel': 'Col.', 'Major': 'Maj.', 'Captain': 'Capt.', 'General': 'Gen.' };
  let PIDX = null;
  async function cmdPage(id) {
    const org = await CW.data.orgs();
    const c = CW.data.command(id); if (!c) return notFound('Command', id);
    if (!PIDX && org && org.persons) { PIDX = new Map(); org.persons.forEach((p, i) => { if (!PIDX.has(p[0])) PIDX.set(p[0], i); }); }
    const cc = c.cc || [];
    const who = x => { const i = PIDX && PIDX.get(x[0]); const r = x[1] ? `<span class="dt-note">${esc(RANK_S[x[1]] || x[1])}</span> ` : ''; return r + (i != null ? L('person', 'P' + i, x[0]) : esc(x[0])); };
    const ds = cc.flatMap(x => [x[2], x[3]]).filter(v => /^18\d\d/.test(v || '')).sort();
    const csd = CW.util.cmdSide ? CW.util.cmdSide(c) : (c.side || c.sd || '');
    const y0 = ds.length ? ds[0].slice(0, 4) : '', y1 = ds.length ? ds[ds.length - 1].slice(0, 4) : '';
    const period = y0 ? (y0 === y1 ? y0 : y0 + '–' + y1.slice(2)) : '';
    let inTree = false; try { const ix = await fetch('x/s/org/index.json').then(r => r.json()); inTree = !!(ix && ix.node && ix.node[id]); } catch (e) { }
    const S = [{ g: 'overview', title: 'Overview', html: kv([['Type', esc(tag(c.t || ''))], ['Side', esc(sideTxt(csd))], ['Part of', esc(c.p || '')], ['Created', esc(c.cr || '')], ['Discontinued', esc(c.dc || '')], ['Area', esc(c.b || '')], ['Commanded', esc(ds.length ? rng(ds[0], ds[ds.length - 1]) : '')], ['Units assigned', esc(c.tr || '')]]) }];
    if (cc.length) S.push({ g: 'command', title: 'Commanders', n: cc.length, html: `<ol class="dt-tl">${cc.map(x => `<li><span class="dt-d">${esc(rng(x[2], x[3]) || 'date unknown')}</span> ${who(x)}</li>`).join('')}</ol>` });
    const actions = inTree ? [`<a class="btn btn-s btn-primary dt-btn" href="#formation/${esc(id)}" data-dt="formation" data-id="${esc(id)}">${icon('tree')}<span>Formation &amp; order of battle</span></a>`] : undefined;
    const facts = [c.cr ? ['Created', esc(c.cr)] : null, c.dc ? ['Discontinued', esc(c.dc)] : null, !c.cr && !c.dc && period ? ['Period', esc(period)] : null, ['Commanders', num(cc.length) || '0'], c.tr ? ['Units', esc(c.tr)] : null].filter(Boolean);
    return { kind: esc(tag(c.t || 'Command')), title: c.n, sub: esc([c.p, c.b].filter(Boolean).join(' · ')), badges: [sideBadge(csd)], facts, actions, sections: S, src: c.src, srcLabel: 'Command record' };
  }

  /* ---------------- government / office (x/gov/<sh>.json, row from x/gov.json) ---------------- */
  const govRec = id => /^O[0-9a-f]{4,}$/i.test(id || '') ? getJSON(`x/gov/${shardOf(id)}.json`).then(o => (o && o[id]) || null).catch(() => null) : Promise.resolve(null);
  const govRows = () => (CW.data.gov ? Promise.resolve(CW.data.gov()).catch(() => null) : Promise.resolve(null)).then(g => (g && g.byId) || {});
  let pNames = null;
  const personNames = () => pNames || (pNames = getJSON('x/search.json').then(s => { const m = {}; (s && s.rows || []).forEach(r => { if (r[0] === 'p' && !m[r[1]]) m[r[1]] = r[2]; }); return m; }).catch(() => ({})));
  const kindL = k => cap1(String(k || '').replace(/_/g, ' '));
  async function govPage(id) {
    const [x, rows] = await Promise.all([govRec(id), govRows()]);
    const row = rows[id];
    if (!x && !row) return notFound('Government', id);
    const g = Object.assign({}, row || {}, x || {});
    const name = g.name || (row && row.name) || id, kind = g.kind || '', sd = g.side || '', st = g.state || '';
    const va = (Array.isArray(g.variants) ? g.variants : String(g.variants || g.va || '').split(';')).map(v => String(v).trim()).filter(v => v && v !== name);
    const S = [];
    const par = g.parent ? (rows[g.parent] ? rows[g.parent].name : '') : '';
    S.push({ g: 'overview', title: 'Overview', html: kv([['Kind', esc(kindL(kind))], ['Side', esc(sideTxt(sd))], ['State', esc(stName(st))],
      ['Part of', g.parent ? L('gov', g.parent, par || g.parent) : ''], ['Also written', esc(va.join('; '))], ['Note', esc(g.note || '')], ['Mentions', g.n ? num(g.n) : '']]) });
    const facts = (Array.isArray(g.facts) ? g.facts : []).filter(f => f && f[1]).slice().sort((a, b) => String(a[0] || '9999').localeCompare(String(b[0] || '9999')));
    if (facts.length) S.push({ g: 'timeline', title: 'Facts', n: facts.length, html: `<ol class="dt-tl">${more(facts.map(f => `<li><span class="dt-d">${esc(fmt(f[0]) || 'Undated')}</span> ${esc(f[1])} ${cite(f[2], 3)}</li>`), 40)}</ol>` });
    const evs = (Array.isArray(g.events) ? g.events : []).map(i => CW.data.event(i)).filter(Boolean).sort((a, b) => (a.start || '9999').localeCompare(b.start || '9999'));
    if (evs.length) S.push({ g: 'timeline', title: 'Events', n: evs.length, html: `<ol class="dt-tl">${more(evs.map(e => `<li class="dt-cls${e.cls}"><span class="dt-d">${esc(rng(e.start, e.end) || 'Undated')}</span> ${L('event', e.id, e.name)}</li>`), 60)}</ol>` });
    const ps = (Array.isArray(g.persons) ? g.persons : []).filter(r => r && r[0]);
    if (ps.length) {
      const names = await personNames();
      const known = await Promise.all(ps.map(r => rec(r[0]).then(p => p ? p.n || names[r[0]] || '' : '')));
      const items = ps.map((r, i) => { const nm = known[i] || names[r[0]] || ''; const who = known[i] ? L('person', r[0], nm) : nm ? esc(nm) : `<span class="dt-note">Unnamed (${esc(r[0])})</span>`;
        return `<li><span class="dt-d">${esc(rng(r[2], r[3]) || 'date unknown')}</span> ${who}${r[1] ? ` <span class="dt-tag">${esc(kindL(r[1]))}</span>` : ''} ${cite(r[4], 2)}</li>`; });
      S.push({ g: 'related', title: 'People', n: ps.length, html: `<ol class="dt-tl">${more(items, 40)}</ol>` });
    }
    const ys = evs.map(e => e.start).filter(Boolean).concat(facts.map(f => f[0]).filter(Boolean)).sort();
    return {
      kind: esc(kindL(kind) || 'Government'), title: name,
      sub: [esc(stName(st)), esc(sideTxt(sd))].filter(Boolean).join(' · '),
      badges: [sideBadge(sd)],
      facts: [['Kind', esc(kindL(kind) || '—')], g.n ? ['Mentions', num(g.n)] : null, ['Events', num(evs.length) || '0'], ['People', num(ps.length) || '0'], ys.length ? ['Years', esc(yrs(ys[0], ys[ys.length - 1]))] : null].filter(Boolean),
      sections: S, src: g.src, srcLabel: (kindL(kind) || 'Government') + ' record'
    };
  }

  /* ---------------- presentation ---------------- */
  const SHELL_TYPES = ['gov', 'csa', 'unit', 'event', 'campaign', 'person', 'loc', 'cmd', 'formation', 'vessel', 'naval', 'opponent'];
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
  ['unit', 'event', 'campaign', 'person'].forEach(t => CW.registerDetail(t, (box, id) => { render(t, id, box); }, { override: true }));
  ['loc', 'cmd'].forEach(t => CW.registerDetail(t, (box, id) => { render(t, id, box); }, { override: true }));
  CW.registerDetail('gov', (box, id) => { render('gov', id, box); });

  // any shell landing in the drawer (other modules) gets its nav and spy
  CW.onReady(() => {
    const d = drawer(); if (!d) return;
    new MutationObserver(() => d.querySelectorAll('.dt-shell').forEach(enhance)).observe(d, { childList: true, subtree: true });
  });

  document.addEventListener('click', ev => {
    const cb = ev.target.closest('.dt-cobtn, .dt-cotag');
    if (cb) {
      const wrap = cb.closest('.dt-shell'), sec = wrap && wrap.querySelector('.dt-cos'); if (!sec) return;
      const c = cb.dataset.co;
      if (!sec.querySelector(`.dt-copanel[data-co="${CSS.escape(c)}"]`)) return;
      sec.querySelectorAll('.dt-cobtn').forEach(b => b.setAttribute('aria-selected', b.dataset.co === c ? 'true' : 'false'));
      sec.querySelectorAll('.dt-copanel').forEach(p => { p.hidden = p.dataset.co !== c; });
      if (cb.classList.contains('dt-cotag')) { sec.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); const b = sec.querySelector(`.dt-cobtn[data-co="${CSS.escape(c)}"]`); if (b) b.focus({ preventScroll: true }); }
      return;
    }
    const sn = ev.target.closest('.dt-sn');
    if (sn) {
      ev.preventDefault();
      const wrap = sn.closest('.dt-shell'), s = wrap && wrap.querySelector(`:scope > .dt-body > .dt-sec[data-g="${sn.dataset.g}"]`);
      if (s) { const sc = scroller(wrap), nav = sn.parentElement; const y = s.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - nav.offsetHeight - 6;
        spyLock = performance.now() + 700; setCurrent(nav, sn.dataset.g);
        sc.scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
      return;
    }
    const a = ev.target.closest('a[data-dt]');
    if (a && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey && ev.button === 0) { ev.preventDefault(); CW.openDetail(a.dataset.dt, a.dataset.id); return; }
    const b = ev.target.closest('.dt-btn[data-act], .dt-back[data-act]');
    if (b) {
      const act = b.dataset.act, id = b.dataset.id;
      const lbl = b.querySelector('span');
      const flash = t => { if (!lbl) return; const o = lbl.textContent; lbl.textContent = t; b.classList.add('dt-ok'); setTimeout(() => { lbl.textContent = o; b.classList.remove('dt-ok'); }, 1400); };
      const copy = (txt, done) => (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(done, () => prompt('Copy', txt));
      if (act === 'follow') { CW.closeDetail(); CW.showTab('map'); CW.emit('follow', id); if (!CW.follow && CW.map.follow) CW.map.follow(id); }
      else if (act === 'showev') { const e = CW.data.event(id); CW.closeDetail(); CW.showTab('map'); if (b.dataset.date) CW.map.setDate(b.dataset.date); CW.map.focus('event/' + id); if (e && e.lon != null) CW.map.flyTo(e.lon, e.lat, 6); }
      else if (act === 'showcamp') { CW.closeDetail(); CW.showTab('map'); CW.map.showCampaign(id); const c = CW.data.campaign(id); if (c && c.start) CW.map.setDate(c.start); }
      else if (act === 'copy') copy(location.href, () => flash('Copied'));
      else if (act === 'cite') copy(b.dataset.cite || '', () => flash('Citation copied'));
      else if (act === 'back') CW.closeDetail();
      return;
    }
    const tr = ev.target.closest('.view table tbody tr');
    if (tr && !ev.target.closest('a,button,input,select,label')) {
      const l = tr.querySelector('td a[onclick*="openRec"], td a[data-dt], td a[onclick*="openDetail"]');
      if (l) l.click();
    }
  });

  CW.on('detail', d => setWide(SHELL_TYPES.includes(d.type)));
  CW.on('detailclose', w => { if (w === 'drawer') setWide(false); });

  // map side panel: "Full record" opens the shell in the drawer (no URL change: the URL already names the event)
  let pickId = null, mo = null;
  function addFull() {
    const el = CW.ui.panel.el && CW.ui.panel.el(); if (!el || !pickId || el.hidden || el.querySelector('.dt-full')) return;
    const b = document.createElement('button'); b.className = 'btn btn-s dt-full'; b.textContent = 'Full record ›'; b.dataset.id = pickId;
    b.onclick = () => { const body = CW.ui.drawer.open(''); setWide(true); render('event', b.dataset.id, body); };
    const h = el.querySelector('h2,h3'); if (h && h.nextSibling) el.insertBefore(b, h.nextSibling); else el.appendChild(b);
  }
  /* map side panel, Union box: app.js prints the loss-table row verbatim ("July 1-3 -- Gettysburg 3070 14497 5434 23001").
     Where the row parses as date -- place + killed, wounded, captured/missing, total (each a number or "...." for none)
     and the three parts add up to the total (or only the total is given), show it as labelled figures. The data is untouched;
     rows that don't parse keep their printed text. */
  const LT = /^(.+?)\s*--\s*(.+?)\s+(\d[\d,]*|\.{2,})\s+(\d[\d,]*|\.{2,})\s+(\d[\d,]*|\.{2,})\s+(\d[\d,]*|\.{2,})\s*$/;
  const ltN = t => /^\./.test(t) ? null : +t.replace(/,/g, '');
  function parseLossRow(txt) {
    const m = LT.exec(String(txt || '').trim()); if (!m) return null;
    const v = [m[3], m[4], m[5], m[6]].map(ltN), parts = v.slice(0, 3);
    const sum = parts.reduce((s, x) => s + (x || 0), 0);
    if (v[3] == null || (parts.some(x => x != null) && sum !== v[3])) return null;
    return { when: m[1].replace(/\s+/g, ' ').replace(/(\d)-(\d)/g, '$1–$2'), where: m[2].replace(/\s+/g, ' ').replace(/[\s.]+$/, ''), v };
  }
  const lossGrid = (v, cap) => `<dl class="dt-lossg">${['Killed', 'Wounded', 'Captured or missing', 'Total'].map((l, i) => `<div${i === 3 ? ' class="dt-lossg-t"' : ''}><dt>${l}</dt><dd>${v[i] == null ? '—' : num(v[i])}</dd></div>`).join('')}</dl>${cap ? `<p class="dt-lossg-c">${cap}</p>` : ''}`;
  function tidyPanelLosses(el) {
    const u = el.querySelector('.sides > .u'); if (!u || u.dataset.dtLoss) return;
    u.dataset.dtLoss = '1';
    const lossDiv = [...u.children].find(d => d.tagName === 'DIV' && d.firstElementChild && d.firstElementChild.tagName === 'B' && /^(Union )?losses/i.test(d.firstElementChild.textContent));
    const rowDiv = [...u.querySelectorAll(':scope > div.meta')].find(d => LT.test(d.textContent.trim()));
    const row = rowDiv && parseLossRow(rowDiv.textContent);
    let sum = null;
    if (lossDiv) { const t = lossDiv.textContent; const g = re => { const m = re.exec(t); return m ? +m[1].replace(/,/g, '') : null; };
      sum = [g(/killed ([\d,]+)/i), g(/wounded ([\d,]+)/i), g(/(?:missing\/captured|captured\/missing) ([\d,]+)/i), g(/total ([\d,]+)/i)];
      if (sum[3] == null && sum.slice(0, 3).some(x => x != null)) sum[3] = sum.slice(0, 3).reduce((s, x) => s + (x || 0), 0); }
    const same = row && sum && row.v.every((x, i) => (x || 0) === (sum[i] || 0));
    const cap = row ? `Loss table as printed: ${esc(row.when)}, ${esc(row.where)}` : '';
    if (lossDiv && sum && sum.some(x => x != null)) { const h = document.createElement('div'); h.className = 'dt-loss'; h.innerHTML = `<h5>Union losses</h5>${lossGrid(sum, same ? cap : '')}`; lossDiv.replaceWith(h); if (same && rowDiv) rowDiv.remove(); }
    if (row && rowDiv && rowDiv.isConnected) { const h = document.createElement('div'); h.className = 'dt-loss'; h.innerHTML = `<h5>Loss table as printed</h5>${lossGrid(row.v, `${esc(row.when)}, ${esc(row.where)}`)}`; rowDiv.replaceWith(h); }
  }
  CW.on('pick', p => {
    pickId = p.id; const el = CW.ui.panel.el && CW.ui.panel.el(); if (!el) return;
    const old = el.querySelector('.dt-full'); if (old) old.remove();
    if (!mo) { mo = new MutationObserver(() => { if (!el.querySelector('.dt-full')) addFull(); tidyPanelLosses(el); }); mo.observe(el, { childList: true }); }
    addFull(); tidyPanelLosses(el);
  });

  /* sheet (below 1024px): drag the header down to dismiss, as with a system sheet; a short drag springs back */
  (() => {
    let y0 = null, dy = 0, dr = null;
    const small = () => matchMedia('(max-width:1023px)').matches;
    document.addEventListener('touchstart', e => { const h = e.target.closest('#drawer.dt-wide .dt-mbar'); if (!h || !small() || e.target.closest('button')) return; dr = h.closest('#drawer'); y0 = e.touches[0].clientY; dy = 0; dr.style.transition = 'none'; }, { passive: true });
    document.addEventListener('touchmove', e => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); dr.style.transform = `translateY(${dy}px)`; }, { passive: true });
    document.addEventListener('touchend', () => { if (y0 == null) return; y0 = null; dr.style.transition = ''; dr.style.transform = ''; if (dy > Math.min(140, dr.clientHeight * .25)) CW.closeDetail(); });
  })();
  CW.on('detailclose', w => { if (w === 'event') pickId = null; });

  CW.onReady(() => { document.body.classList.add('dt-rows'); CW.data.states().then(t => { statesTopo = t; }).catch(() => {}); });

  CW.detail = { evWhSections, render, cite, otherNames, shell, addSection, enhance, miniMap, miniSvg, icon, kv, sideBadge, shard: (kind, id) => getJSON(`x/${kind}/${shardOf(id)}.json`), campaigns };
})();
