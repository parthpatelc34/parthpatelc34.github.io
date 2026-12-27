/* chain.js: structure data (x/s/) on detail pages.
   Unit: chain-of-command bands. Event: "Part of" breadcrumb, child engagements, casualty rollup, order of battle.
   Person: commands held + rank history. Campaign: drill-down tree. Links go to #formation/<C id> (oob.js).
   Hooks: watches the drawer for detail.js pages (.dt-wrap.dt-<type>) and appends sections. */
(() => {
  const RK_AB = { 'Major General': 'Maj. Gen.', 'Brigadier General': 'Brig. Gen.', 'Lieutenant General': 'Lt. Gen.', 'Lieutenant Colonel': 'Lt. Col.', 'Colonel': 'Col.', 'Major': 'Maj.', 'Captain': 'Capt.', 'General': 'Gen.' };
  const rkAbbr = r => (r && RK_AB[r.trim()]) || r || '';
  const CW = window.CW;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = n => n == null || n === '' ? '' : (+n).toLocaleString();
  const fmt = d => (d && CW.util.fmt ? CW.util.fmt(d) : d) || '';
  const rng = (a, b) => (CW.util && CW.util.range ? CW.util.range(a, b) : a && b && a !== b ? fmt(a) + ' – ' + fmt(b) : fmt(a || b));
  const cache = {};
  const J = url => cache[url] || (cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }).catch(e => { delete cache[url]; throw e; }));
  const sh = id => ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
  const B = 'x/s/';
  /* generic source chips (x/sources.json keys, any key) via detail.js, else app.js */
  const cite = (src, max) => src ? (CW.detail ? CW.detail.cite(String(src), max || 3) : CW.util.cite(String(src), max || 3)) : '';
  const sideL = k => k === 'USA' ? 'Union' : k === 'CSA' ? 'Confederate' : CW.util.sideLabel ? CW.util.sideLabel(k) : k;
  const L = (type, id, label) => `<a class="dt-a" href="${CW.route.href(type + '/' + id)}" data-dt="${type}" data-id="${esc(id)}">${esc(label)}</a>`;
  const sec = (title, html, n, cls) => html ? `<section class="dt-sec ${cls || ''}"><h3>${title}${n != null ? ` <span class="dt-n">${num(n)}</span>` : ''}</h3>${html}</section>` : '';
  const frag = html => { const t = document.createElement('template'); t.innerHTML = html; return t.content; };

  const form = id => id && id[0] === 'C' ? J(`${B}form/${sh(id)}.json`).then(o => o[id] || null).catch(() => null) : Promise.resolve(null);
  const chainOf = id => J(`${B}chain/${sh(id)}.json`).then(o => o[id] || null).catch(() => null);
  const events = () => J(`${B}events.json`).catch(() => null);
  const oob = id => J(`${B}oob/${sh(id)}.json`).then(o => o[id] || null).catch(() => null);
  async function names(ids) {
    const out = {}; const fs = await Promise.all([...new Set(ids)].map(async i => [i, await form(i)]));
    for (const [i, f] of fs) out[i] = f; return out;
  }

  /* months */
  /* month span of the data window (CW.util.window), else 1861-04 .. 1865-06 */
  let M0 = 1861 * 12 + 3, M1 = 1865 * 12 + 5;
  const setSpan = () => { try { const w = CW.util.window && CW.util.window(); const a = w && mi(w.start), b = w && mi(w.end); if (a != null && b != null && b >= a) { M0 = a; M1 = b; } } catch (e) { } };
  const mi = s => { if (!s) return null; const m = /^(\d{4})(?:-(\d\d))?/.exec(s); return m ? +m[1] * 12 + (m[2] ? +m[2] - 1 : 0) : null; };
  const pct = m => Math.max(0, Math.min(100, (m - M0) / (M1 - M0 + 1) * 100));
  const nowMark = () => { let d = null; try { d = CW.map && CW.map.getDate && CW.map.getDate(); } catch (e) { } const m = mi(d); if (m == null || m < M0 || m > M1) return ''; const dd = d.length >= 10 ? (+d.slice(8, 10) - 1) / 31 : 0; return `<i class="ch-now" style="left:${pct(m + dd).toFixed(2)}%" title="Map date: ${esc(fmt(d))}"><b>${esc(fmt(d))}</b></i>`; };
  const axis = () => { setSpan(); const y0 = Math.floor(M0 / 12), y1 = Math.floor(M1 / 12), L = [];
    if (y1 - y0 >= 1) { for (let y = y0 + (M0 % 12 ? 1 : 0); y <= y1; y++) L.push([y * 12, String(y)]); if (M0 % 12) L.unshift([M0, '']); }
    if (L.filter(x => x[1]).length < 2) { L.length = 0; const MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']; const st = M1 - M0 > 12 ? 3 : 1; for (let m = M0; m <= M1; m += st) L.push([m, MN[m % 12] + (m % 12 === 0 || m === M0 ? ' ' + Math.floor(m / 12) : '')]); }
    return `<div class="ch-axis">${L.filter(x => x[1]).map(([m, t]) => `<span style="left:${pct(m).toFixed(2)}%">${t}</span>`).join('')}</div>`; };
  const ROWS = [['Brigade', /brigade/], ['Division', /^division$/], ['Corps', /corps|wing/], ['Army / Dept.', /army|department|military_division|district|defenses|post|nation/]];
  const rowOf = ec => { for (let i = 0; i < ROWS.length; i++) if (ROWS[i][1].test(ec || '')) return i; return -1; };

  /* ---------------- unit: chain of command ---------------- */
  async function unitChain(id) {
    const ch = await chainOf(id);
    if (!ch || !ch.length) return '';
    const nm = await names(ch.flatMap(r => r[2] || []));
    const bands = ROWS.map(() => []);
    for (const r of ch) {
      const a = mi(r[0]), b = mi(r[1] || r[0]);
      (r[2] || []).forEach(n => {
        const f = nm[n]; const ri = rowOf(f && f.ec); if (ri < 0) return;
        const row = bands[ri]; const last = row[row.length - 1];
        if (last && last.n === n && last.b >= a - 1) { last.b = Math.max(last.b, b); last.src += ';' + r[3]; }
        else if (!row.some(x => x.n === n && x.a === a)) row.push({ n, a, b, src: r[3] || '', f });
      });
    }
    const label = x => (x.f && (x.f.sn || x.f.n)) || x.n;
    const bar = x => { const l = pct(x.a), w = Math.max(0.8, pct(x.b + 1) - l); const ttl = `${(x.f && x.f.n) || x.n}\n${x.a === x.b ? m2s(x.a) : m2s(x.a) + ' – ' + m2s(x.b)}`;
      return `<a class="ch-band" style="left:${l.toFixed(2)}%;width:${w.toFixed(2)}%" href="${CW.route.href('formation/' + x.n)}" data-dt="formation" data-id="${esc(x.n)}" title="${esc(ttl)}"><span>${esc(label(x))}</span></a>`; };
    const rows = bands.map((row, i) => row.length ? `<div class="ch-row"><div class="ch-rl">${ROWS[i][0]}</div><div class="ch-track">${row.map(bar).join('')}</div></div>` : '').join('');
    if (!rows) return '';
    const list = ch.map(r => `<li><span class="dt-d">${esc(rng(r[0], r[1]))}</span> ${(r[2] || []).map(n => nm[n] ? L('formation', n, nm[n].n) : esc(n)).join(' <span class="dt-sep">›</span> ')} ${cite(r[3], 3)}</li>`);
    return sec('Chain of command', `<div class="ch-strip">${axis()}${rows}<div class="ch-nowl">${nowMark()}</div></div><details class="dt-moreitems"><summary>Periods and sources (${list.length})</summary><ol class="dt-chainlist">${list.join('')}</ol></details>`, null, 'ch-sec');
  }
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const m2s = m => MON[m % 12] + ' ' + Math.floor(m / 12);

  /* ---------------- events ---------------- */
  const LOSS = (r, side) => { const x = r && r[side]; return x ? x : null; };
  const lossTxt = x => x ? `${num(x[3] || (+x[0] || 0) + (+x[1] || 0) + (+x[2] || 0))}` : '';
  function crumbs(E, id) {
    const out = []; let p = E.ev[id] && E.ev[id][4], guard = 0;
    while (p && E.ev[p] && guard++ < 8) { out.unshift(p); p = E.ev[p][4]; }
    return out;
  }
  async function eventStruct(id) {
    const [E, O] = await Promise.all([events(), oob(id)]);
    const r = E && E.ev[id];
    const res = { crumb: '', body: '' };
    if (r) {
      const cr = crumbs(E, id);
      if (cr.length) res.crumb = `<nav class="ch-crumb" aria-label="Part of"><span class="dt-note">Part of</span> ${cr.map(p => `${L('event', p, E.ev[p][0])} <span class="ch-lv">${esc(E.levels[E.ev[p][1]] || '')}</span>`).join(' <span class="dt-sep">›</span> ')} ${cite(r[9], 1)}</nav>`;
      // casualty rollup
      const ro = r[8] || {};
      const sides = Object.keys(ro).filter(k => Array.isArray(ro[k]));
      if (sides.length && (!CW.util.hasLosses || CW.util.hasLosses())) {
        const t = `<div class="dt-tw"><table class="dt-t"><thead><tr><th>Side</th><th>Killed</th><th>Wounded</th><th>Capt./missing</th><th>Total</th><th>Basis</th><th>Source</th></tr></thead><tbody>${sides.map(s => { const x = ro[s]; return `<tr><td>${esc(sideL(s))} losses</td>${[0, 1, 2, 3].map(i => `<td>${num(x[i])}</td>`).join('')}<td class="ch-basis">${x[4] === 'children_sum' ? `sum of ${num(x[5])} engagements` : 'own total'}</td><td>${cite(x[6], 2)}</td></tr>`; }).join('')}</tbody></table></div><p class="dt-note">A parent's own total is never added to its engagements' totals.</p>`;
        res.body += sec('Casualty rollup', t, null, 'ch-sec');
      }
      const kids = (r[7] || []).filter(k => E.ev[k]);
      if (kids.length) res.body += sec('Engagements within', tree(E, kids, 1, 2), kids.length, 'ch-sec');
    }
    if (O && O.p && O.p.length) res.body += oobHtml(O);
    return res;
  }
  function tree(E, kids, depth, maxDepth) {
    const items = kids.map(k => {
      const x = E.ev[k]; const ro = x[8] || {}; const u = LOSS(ro, 'USA'), c = LOSS(ro, 'CSA');
      const sub = (x[7] || []).filter(q => E.ev[q]);
      const line = `<span class="dt-d">${esc(rng(x[2], x[3]))}</span> ${L('event', k, x[0])} <span class="ch-lv">${esc(E.levels[x[1]] || '')}</span>${u ? ` <span class="dt-note">${lossTxt(u)} Union losses</span>` : ''}${c ? ` <span class="dt-note">${lossTxt(c)} Confederate losses</span>` : ''} ${cite((u && u[6]) || x[9], 1)}`;
      if (sub.length && depth < maxDepth) return `<li><details class="ch-node"><summary>${line} <span class="dt-n">${sub.length}</span></summary>${tree(E, sub, depth + 1, maxDepth)}</details></li>`;
      return `<li class="ch-leaf">${line}${sub.length ? ` <span class="dt-n">${sub.length} within</span>` : ''}</li>`;
    });
    const k = 60;
    return `<ul class="ch-tree">${items.length <= k ? items.join('') : items.slice(0, k).join('') + `<li><details class="dt-moreitems"><summary>Show ${items.length - k} more</summary><ul class="ch-tree">${items.slice(k).join('')}</ul></details></li>`}</ul>`;
  }
  const ROLES = ['demonstration', 'detachment', 'engaged', 'garrison', 'pursuit', 'reserve', 'support', 'unknown'];
  function oobHtml(O) {
    const up = O.up || {}, nm = O.nm || {};
    const mk = (id) => ({ id, kids: new Map(), units: [] });
    const roots = { u: new Map(), c: new Map(), n: new Map() };
    const sg = sd => (CW.util.sideOf ? CW.util.sideOf(sd) : (sd === 'USA' ? 'u' : sd ? 'c' : '')) || '';
    let n = 0;
    for (const p of O.p) {
      /* p[3]: side of the participation; blank = the unit's own side (v5) or Union (v4 convention) */
      const cu = CW.data.unit(p[0]);
      const side = p[3] ? (sg(p[3]) || 'n') : cu && cu.side ? (sg(cu.side) || 'n') : 'u';
      const path = []; let a = p[1], g = 0;
      while (a && g++ < 8) { path.unshift(a); a = up[a] && up[a][0]; }
      let lvl = roots[side], node = null;
      for (const x of path) { if (!lvl.has(x)) lvl.set(x, mk(x)); node = lvl.get(x); lvl = node.kids; }
      if (!node) { if (!roots[side].has('')) roots[side].set('', mk('')); node = roots[side].get(''); }
      node.units.push(p); n++;
    }
    const count = nd => nd.units.length + [...nd.kids.values()].reduce((s, k) => s + count(k), 0);
    const uname = u => { const c = CW.data.unit(u); return c ? c.name : u; };
    const unitLi = p => { const c = CW.data.unit(p[0]); const role = ROLES[p[2]];
      return `<li>${c ? L('unit', p[0], c.name) : esc(p[0])}${role && role !== 'engaged' ? ` <span class="dt-tag">${esc(role)}</span>` : ''}${p[4] ? ' <span class="dt-tag">detachment</span>' : ''} ${cite(p[5], 1)}</li>`; };
    const node = (nd, depth) => {
      const name = nd.id ? (nm[nd.id] ? nm[nd.id][0] : nd.id) : 'Not placed in a formation';
      const short = nd.id ? name.split(',')[0] : name;
      const units = nd.units.slice().sort((a, b) => uname(a[0]).localeCompare(uname(b[0]), undefined, { numeric: true }));
      const kids = [...nd.kids.values()].sort((a, b) => ((nm[a.id] || [''])[0]).localeCompare((nm[b.id] || [''])[0], undefined, { numeric: true }));
      return `<details class="ch-node"${depth < 1 ? ' open' : ''}><summary>${nd.id ? `<a class="dt-a" href="${CW.route.href('formation/' + nd.id)}" data-dt="formation" data-id="${esc(nd.id)}" title="${esc(name)}">${esc(short)}</a>` : esc(name)} <span class="dt-n">${count(nd)}</span>${nd.id && up[nd.id] ? ' ' + cite(up[nd.id][1], 1) : ''}</summary>${kids.map(k => node(k, depth + 1)).join('')}${units.length ? `<ul class="dt-list ch-units">${units.map(unitLi).join('')}</ul>` : ''}</details>`;
    };
    const side = (k, lab, cls) => roots[k].size ? `<div class="ch-oob-side ${cls}"><h4>${lab}</h4>${[...roots[k].values()].map(r => node(r, 0)).join('')}</div>` : '';
    return sec('Order of battle', side('u', 'Union', 'dt-su') + side('c', 'Confederate &amp; state forces', 'dt-sc') + side('n', 'Neutral &amp; other', '') + `<p class="dt-note">Units folded into brigade, division, corps and army as of ${esc(fmt(O.d))}. Each line cites the unit's attachment.</p>`, n, 'ch-sec ch-oob');
  }

  /* ---------------- campaign tree ---------------- */
  async function campaignStruct(id) {
    const [E, cps] = await Promise.all([events(), CW.detail ? CW.detail.campaigns() : {}]);
    if (!E) return '';
    const c = cps[id], core = CW.data.campaign(id);
    let root = null;
    for (const r of (c && c.rec) || []) if (E.ev[r]) { root = r; break; }
    if (!root) {
      const set = new Set((c && c.ev) || (core && core.events) || []);
      if (set.size) { let best = 0;
        for (const rid of E.roots) { const x = E.ev[rid]; if (!x) continue; let o = 0; for (const k of x[7] || []) if (set.has(k)) o++; if (o > best) { best = o; root = rid; } }
        if (best < 3) root = null; }
    }
    if (!root) return '';
    const x = E.ev[root]; const kids = (x[7] || []).filter(k => E.ev[k]);
    if (!kids.length) return '';
    const u = LOSS(x[8], 'USA');
    return sec('Battles and engagements', `<p class="dt-note">From the event hierarchy under ${L('event', root, x[0])}${u && (!CW.util.hasLosses || CW.util.hasLosses()) ? ` · ${lossTxt(u)} Union losses (${u[4] === 'children_sum' ? 'summed from engagements' : 'own total'}) ` + cite(u[6], 2) : ''}</p>${tree(E, kids, 1, 3)}`, kids.length, 'ch-sec');
  }

  /* ---------------- person ---------------- */
  let pIdx = null, searchIdx = null;
  const norm = s => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
  async function personIndex() {
    if (pIdx) return pIdx;
    const all = await Promise.all(Array.from({ length: 64 }, (_, i) => J(`${B}form/${('0' + i.toString(16)).slice(-2)}.json`).catch(() => ({}))));
    const idx = {};
    for (const o of all) for (const cid in o) for (const r of o[cid].cmd || []) if (r[0]) (idx[r[0]] = idx[r[0]] || []).push([cid, o[cid], r]);
    return (pIdx = idx);
  }
  async function personId(id) {
    if (/^P[0-9a-f]{10}$/.test(id)) return id;
    if (!/^P\d+$/.test(id)) return null;
    const org = await CW.data.orgs(); const p = org.persons[+id.slice(1)]; if (!p) return null;
    if (!searchIdx) { const s = await J('x/search.json').catch(() => null); searchIdx = {}; if (s) for (const r of s.rows) if (r[0] === 'p' && !searchIdx[norm(r[2])]) searchIdx[norm(r[2])] = r[1]; }
    return searchIdx[norm(p[0])] || null;
  }
  async function personStruct(id) {
    const pid = await personId(id); if (!pid) return '';
    const rows = (await personIndex())[pid] || [];
    if (!rows.length) return '';
    rows.sort((a, b) => (mi(a[2][4]) || 99999) - (mi(b[2][4]) || 99999));
    const dated = rows.filter(r => mi(r[2][4]) != null);
    const bars = dated.map(([cid, f, r]) => { const a = mi(r[4]), b = mi(r[5]) || a; const l = pct(a), w = Math.max(0.8, pct(b + 1) - l);
      return `<div class="ch-row"><div class="ch-rl" title="${esc(f.n)}">${esc(f.sn || f.n)}</div><div class="ch-track"><a class="ch-band ch-r-${esc((r[2] || '').replace(/[^a-z]/gi, ''))}${r[6] ? ' ch-inf' : ''}" style="left:${l.toFixed(2)}%;width:${w.toFixed(2)}%" href="${CW.route.href('formation/' + cid)}" data-dt="formation" data-id="${esc(cid)}" title="${esc(`${f.n}\n${r[2] || ''} ${r[3] || ''}\n${rng(r[4], r[5])}${r[6] ? ' (dates inferred)' : ''}`)}"><span>${esc(rkAbbr(r[3]) || r[2] || '')}</span></a></div></div>`; }).join('');
    const ranks = []; for (const [, , r] of rows) if (r[3] && (!ranks.length || ranks[ranks.length - 1][0] !== r[3])) ranks.push([r[3], r[4], r[7]]);
    const rk = ranks.length ? `<ol class="ch-ranks">${ranks.map(x => `<li><b>${esc(x[0])}</b>${x[1] ? ` <span class="dt-d">from ${esc(fmt(x[1]))}</span>` : ''} ${cite(x[2], 1)}</li>`).join('<li class="dt-sep" aria-hidden="true">›</li>')}</ol>` : '';
    const list = rows.map(([cid, f, r]) => `<li><span class="dt-d">${esc(rng(r[4], r[5]) || 'date unknown')}</span> ${L('formation', cid, f.n)}${r[2] ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''}${r[3] ? ` <span class="dt-note">${esc(r[3])}</span>` : ''}${r[6] ? ' <span class="dt-tag" title="Dates inferred">inferred</span>' : ''}${r[8] ? ' <span class="dt-tag" title="Sources disagree">conflict</span>' : ''} ${cite(r[7], 2)}</li>`);
    return sec('Commands held', (rk ? `<div class="ch-rk"><span class="dt-note">Rank as recorded</span>${rk}</div>` : '') + (bars ? `<div class="ch-strip ch-person">${axis()}${bars}<div class="ch-nowl">${nowMark()}</div></div>` : '') + `<details class="dt-moreitems"${bars ? '' : ' open'}><summary>All ${list.length} commands with sources</summary><ol class="dt-chainlist">${list.join('')}</ol></details>`, rows.length, 'ch-sec');
  }

  /* Formation pages (#formation/<C id>) are rendered by oob.js; this module only links to them. */

  /* ---------------- hook into detail.js pages ---------------- */
  let last = null;
  CW.on('detail', d => { last = d; });
  document.addEventListener('click', ev => { const b = ev.target.closest && ev.target.closest('.dt-full'); if (b) last = { type: 'event', id: b.dataset.id }; }, true);
  const placeholder = () => { const s = document.createElement('div'); s.className = 'ch-slot'; return s; };
  async function enrich(wrap) {
    const type = (wrap.className.match(/dt-(unit|event|campaign|person)\b/) || [])[1];
    if (!type || !last || last.type !== type) return;
    const id = last.id; wrap.dataset.ch = id;
    const ok = () => wrap.isConnected && wrap.dataset.ch === id;
    const add = (html, g, first) => { if (html && ok()) { if (CW.detail && CW.detail.addSection && wrap.querySelector(':scope > .dt-body')) CW.detail.addSection(wrap, html, g, first); else wrap.appendChild(frag(html)); } };
    setSpan();
    try {
      if (type === 'unit') add(await unitChain(id), 'command', true);
      else if (type === 'event') {
        const r = await eventStruct(id);
        const hd = wrap.querySelector(':scope > .dt-head');
        if (r.crumb && hd && ok()) { const act = hd.querySelector('.dt-actions'); act ? hd.insertBefore(frag(r.crumb), act) : hd.appendChild(frag(r.crumb)); }
        add(r.body, 'command');
      } else if (type === 'campaign') add(await campaignStruct(id), 'command');
      else if (type === 'person') { const h = await personStruct(id); if (h && ok()) { const old = wrap.querySelector('.dt-cmds'); if (old) old.remove(); } add(h, 'command', true); }
    } catch (e) { console.warn('[chain]', e); }
  }
  function scan(root) { root.querySelectorAll('.dt-wrap:not([data-ch]):not(.dt-loading)').forEach(w => { if (/dt-(unit|event|campaign|person)\b/.test(w.className)) enrich(w); }); }
  function attach() {
    const d = document.getElementById('drawer'); if (!d) return false;
    new MutationObserver(() => scan(d)).observe(d, { childList: true, subtree: true });
    scan(d); return true;
  }
  if (!attach()) CW.onReady(attach);
  CW.chain = { unitChain, eventStruct, campaignStruct, personStruct, events, oob, form };
})();
