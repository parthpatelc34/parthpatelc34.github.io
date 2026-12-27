// Order of battle tab (#oob?date=YYYY-MM-DD&root=<node>) and formation pages (#formation/<id>).
// Data: x/s/org/*.json (tree), x/s/form/<sh>.json (formation pages, commanders). All lazy.
(() => {
  const B = 'x/s/';
  const cache = {};
  const J = p => cache[p] || (cache[p] = fetch(B + p).then(r => { if (!r.ok) throw new Error(p + ' ' + r.status); return r.json(); }).catch(e => { delete cache[p]; throw e; }));
  const sh = id => (parseInt(id.slice(1, 3), 16) % 64).toString(16).padStart(2, '0');
  const esc = s => CW.util.esc(s == null ? '' : String(s));
  const cite = (s, n) => s ? CW.util.cite(s, n) : '';
  const fk = s => !s ? '' : s.length === 4 ? s + '-01' : s.slice(0, 7);
  const tk = s => !s ? '' : s.length === 4 ? s + '-12' : s.slice(0, 7);
  const okM = (vf, vt, M) => (!vf || fk(vf) <= M) && (!vt || tk(vt) >= M);
  const okD = (vf, vt, D) => (!vf || (vf.length === 10 ? vf <= D : fk(vf) <= D.slice(0, 7))) && (!vt || (vt.length === 10 ? vt >= D : tk(vt) >= D.slice(0, 7)));
  const rng = (a, b) => a || b ? CW.util.range(a || '?', b || '?') : '';
  const ROLES = ['demonstration', 'detachment', 'engaged', 'garrison', 'pursuit', 'reserve', 'support', 'unknown'];
  const ECH_ORDER = ['nation', 'army', 'military_division', 'department', 'district', 'sub_district', 'wing', 'corps', 'cavalry_corps', 'defenses', 'division', 'brigade', 'separate_brigade', 'artillery_reserve', 'post', 'legion', 'regiment', 'battalion', 'squadron', 'battery', 'independent_company', 'company', 'detachment', 'staff', 'band', 'ship_crew', 'establishment', 'other'];
  const RANK = { 'Major General': 'Maj. Gen.', 'Brigadier General': 'Brig. Gen.', 'Lieutenant General': 'Lt. Gen.', 'Colonel': 'Col.', 'Lieutenant Colonel': 'Lt. Col.', 'Major': 'Maj.', 'Captain': 'Capt.', 'General': 'Gen.' };
  const natural = (a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: 'base' });

  let IX = null;
  const index = () => J('org/index.json').then(x => (IX = x));
  const ech = i => (IX && IX.echelons && IX.echelons[i]) || '';
  const echLabel = i => ech(i).replace(/_/g, ' ');
  const echRank = i => { const k = ECH_ORDER.indexOf(ech(i)); return k < 0 ? 99 : k; };
  const orgShard = async id => { await index(); const s = IX.node && IX.node[id]; return s ? J('org/' + s + '.json') : null; };
  const form = async id => { if (id[0] !== 'C') return null; try { return (await J('form/' + sh(id) + '.json'))[id] || null; } catch (e) { return null; } };
  const formSync = id => { const p = cache['form/' + sh(id) + '.json']; return p && p._v ? p._v[id] : undefined; };
  const loadForms = ids => Promise.all([...new Set(ids.filter(i => i[0] === 'C').map(sh))].map(s => { const p = J('form/' + s + '.json'); return p.then(v => { p._v = v; }).catch(() => { p._v = {}; }); }));

  // Best edge rule (DETAIL_DATA.md): valid at month, highest confidence, dated before undated, non-detachment.
  const better = (a, b) => !b || a[5] > b[5] || (a[5] === b[5] && ((!!(a[2] || a[3])) > (!!(b[2] || b[3])) || ((!!(a[2] || a[3])) === (!!(b[2] || b[3])) && !a[6] && !!b[6])));
  const edgeIdx = o => o._byChild || (o._byChild = o.edges.reduce((m, e) => ((m[e[0]] || (m[e[0]] = [])).push(e), m), {}));
  async function parentAt(id, M) {
    const o = await orgShard(id); if (!o) return null;
    let best = null;
    for (const e of edgeIdx(o)[id] || []) if (okM(e[2], e[3], M) && better(e, best)) best = e;
    return best;
  }
  async function chainAt(id, M) {
    const out = []; const seen = new Set([id]); let cur = id;
    for (let i = 0; i < 10; i++) { const e = await parentAt(cur, M); if (!e || seen.has(e[1])) break; seen.add(e[1]); out.push(e); cur = e[1]; }
    return out;
  }
  async function nodeInfo(id) { const o = await orgShard(id); return o && o.nodes[id]; }

  // Tree for root R at month M, from the root's shard.
  function buildTree(o, R, M, undated) {
    const N = o.nodes, kids = {};
    for (const [c, es] of Object.entries(edgeIdx(o))) {
      const n = N[c]; if (!n) continue;
      if (n[8] && N[n[8]]) continue;                                   // duplicate of another row
      if ((n[5] || n[6]) && !okM(n[5], n[6], M)) continue;
      let best = null;
      for (const e of es) {
        if (!okM(e[2], e[3], M)) continue;
        if (!e[2] && !e[3]) { const p = N[e[1]]; if (p && (p[5] || p[6]) && !okM(p[5], p[6], M)) continue; if (!undated && !n[5] && !n[6]) continue; }
        if (better(e, best)) best = e;
      }
      if (best) { const p = (N[best[1]] && N[best[1]][8] && N[N[best[1]][8]]) ? N[best[1]][8] : best[1]; (kids[p] || (kids[p] = [])).push([c, best]); }
    }
    const seen = new Set();
    const mk = (id, edge, depth) => {
      seen.add(id);
      const n = N[id] || ['c', -1, '', id, id];
      const ch = depth > 9 ? [] : (kids[id] || []).filter(([c]) => !seen.has(c)).map(([c, e]) => mk(c, e, depth + 1));
      ch.sort((a, b) => (a.k === 'u') - (b.k === 'u') || echRank(a.ec) - echRank(b.ec) || natural(a.sn, b.sn));
      const units = ch.reduce((s, c) => s + (c.k === 'u' ? 1 : c.units), 0);
      return { id, k: n[0], ec: n[1], sd: n[2], name: n[3], sn: n[4] || n[3], src: n[7], vf: n[5], vt: n[6], edge, ch, units, size: ch.reduce((s, c) => s + 1 + c.size, 0) };
    };
    return mk(R, null, 0);
  }

  function commandersAt(f, D) {
    if (!f || !f.cmd) return [];
    return f.cmd.filter(r => (r[4] || r[5]) && okD(r[4], r[5], D)).sort((a, b) => (b[4] || '').localeCompare(a[4] || ''));
  }
  const cmdHtml = (rs) => { const r = rs[0]; return `${r[3] ? `<span class="oob-rk">${esc(RANK[r[3]] || r[3])}</span> ` : ''}${r[0] ? CW.util.link('person', r[0], r[1]) : esc(r[1])}${r[6] ? ' <span class="oob-inf" title="Dates inferred">~</span>' : ''} ${cite(r[7], 1)}` + (rs.length > 1 ? ` <span class="oob-rk" title="${esc(rs.slice(1).map(x => x[1] + ' (' + rng(x[4], x[5]) + ')').join('; '))}">(+${rs.length - 1} more)</span>` : ''); };

  // ------------------------------------------------------------------ tab
  let el, st = { root: (/[#&?]root=([A-Za-z0-9-]+)/.exec(location.hash) || [])[1] || '', side: '', date: null, q: '', undated: false, sync: true, open: new Set(), tree: null, M: '' }, rendering = 0, lastKey = '';
  const today = () => st.date || CW.map.getDate();

  /* Side group of a node from its side field (n[2] / form sd): u = Union, c = Confederate and state forces
     (CSA, state:XX / STATE-XX), n = neutral or other (Indian nations, guerrillas, unknown). */
  const sideOf = sd => CW.util.sideGroup ? (CW.util.sideOf(sd) || 'n') : (sd === 'USA' ? 'u' : (sd === 'CSA' || /^state[:-]/i.test(sd || '')) ? 'c' : 'n');
  const SIDEN = { u: 'Union', c: 'Confederate & state forces', n: 'Neutral & other' };
  const SDV = { u: 'USA', c: 'CSA', n: '' };
  const SYN = { 'all-u': ['u', 'All Union forces'], 'all-c': ['c', 'All Confederate forces'], 'all-n': ['n', 'All other forces'] };
  const ALIASR = { 'all-union': 'all-u', 'all-csa': 'all-c', 'all-confederate': 'all-c' };
  const synOf = k => SYN[ALIASR[k] || k];
  let ROOTS = null;
  async function allRoots() {
    if (ROOTS) return ROOTS;
    await index();
    const out = [];
    await Promise.all((IX.shards || []).map(async ([name, , roots]) => {
      let o = null; try { o = await J('org/' + name + '.json'); } catch (e) { return; }
      for (const [id, nm] of roots || []) { const n = o.nodes && o.nodes[id]; out.push({ id, nm, shard: name, o, side: sideOf(n ? n[2] : ''), misc: /^misc-/.test(name) }); }
    }));
    return (ROOTS = out);
  }
  async function rootOptions() {
    // the select lists the named roots (misc-* shards hold small stand-alone commands; they appear only inside the "All ..." trees)
    return (await allRoots()).filter(r => !r.misc).map(r => [r.id, r.nm, r.side]);
  }
  // synthetic root: every top-level root of one side that exists at month M, each as a first-level node
  async function synthTree(key, M, undated) {
    const [side, label] = synOf(key);
    const roots = (await allRoots()).filter(r => r.side === side);
    if (!roots.length) return null;
    const ch = [];
    for (const r of roots) {
      const n = r.o.nodes[r.id]; if (!n) continue;
      if ((n[5] || n[6]) && !okM(n[5], n[6], M)) continue;            // root not in existence that month
      const t = buildTree(r.o, r.id, M, undated);
      if (!t.ch.length && !(n[5] || n[6]) && side === 'u') continue;  // undated and empty at this month (other sides are listed even when they are leaves)
      ch.push(t);
    }
    ch.sort((a, b) => echRank(a.ec) - echRank(b.ec) || natural(a.sn, b.sn));
    return { id: key, k: 's', ec: -1, sd: SDV[side], name: label, sn: label, src: '', edge: null, ch, units: ch.reduce((s, c) => s + (c.k === 'u' ? 1 : c.units), 0), size: ch.reduce((s, c) => s + 1 + c.size, 0) };
  }

  async function show() {
    if (!el) return;
    const D = today(), M = D.slice(0, 7), key = st.root + '|' + M + '|' + st.undated;
    const my = ++rendering;
    const tw = el.querySelector('.oob-tree');
    if (key !== lastKey) {
      tw.classList.add('oob-busy');
      if (!st.root) { tw.innerHTML = `<p class="oob-note">${!ROOTS ? 'Loading…' : ROOTS.length ? 'Pick a root above.' : 'There is no order-of-battle data in this dataset yet. The <a href="#cmds">Commands</a> list names every command the records give.'}</p>`; el.querySelector('.oob-meta').innerHTML = ''; el.querySelector('.oob-bc').innerHTML = ''; tw.classList.remove('oob-busy'); return; }
      const syn = !!synOf(st.root);
      let o = null; if (!syn) { try { o = await orgShard(st.root); } catch (e) { o = null; } }
      const t0 = performance.now();
      const synT = syn ? await synthTree(st.root, M, st.undated).catch(() => null) : null;
      if (my !== rendering) return;
      if (syn ? !synT : (!o || !o.nodes[st.root])) { tw.innerHTML = `<p class="oob-note">This command is not in the current data; the link may be from an older version of the site. Pick another root above, or <a href="#browse?e=commands">browse all commands</a>.</p>`; tw.classList.remove('oob-busy'); return; }
      st.tree = syn ? synT : buildTree(o, st.root, M, st.undated); st.M = M; lastKey = key;
      if (!st.open.size || !st._openFor || st._openFor !== st.root) { st.open = new Set(syn ? [st.root] : [st.root, ...st.tree.ch.map(c => c.id)]); st._openFor = st.root; }
      st._ms = performance.now() - t0;
    }
    paint(D);
    tw.classList.remove('oob-busy');
    // breadcrumb: chain above the root at this month
    const bc = el.querySelector('.oob-bc');
    (synOf(st.root) ? Promise.resolve([]) : chainAt(st.root, M)).then(async ch => {
      if (my !== rendering) return;
      const parts = [];
      for (const e of ch.reverse()) { const n = await nodeInfo(e[1]); parts.push(`<a href="#oob?root=${esc(e[1])}" data-root="${esc(e[1])}">${esc(n ? n[4] || n[3] : e[1])}</a> ${cite(e[7], 1)}`); }
      bc.innerHTML = parts.length ? 'Part of: ' + parts.join(' <span class="oob-sep">›</span> ') : '';
    }).catch(() => { bc.innerHTML = ''; });
  }

  function match(n, q) { return n.name.toLowerCase().includes(q) || n.sn.toLowerCase().includes(q); }
  function paint(D) {
    const t = st.tree, q = st.q.trim().toLowerCase(), tw = el.querySelector('.oob-tree');
    let vis = null, hits = 0;
    if (q.length > 1) {
      vis = new Set();
      const walk = (n, path) => { let any = false; if (match(n, q)) { hits++; any = true; path.forEach(p => vis.add(p)); vis.add(n.id); } for (const c of n.ch) if (walk(c, path.concat(n.id))) any = true; return any; };
      walk(t, []);
    }
    const need = [];
    const row = (n, depth) => {
      if (vis && !vis.has(n.id)) return '';
      const isOpen = vis ? true : st.open.has(n.id);
      const hasCh = n.ch.length > 0;
      if (n.k === 'c') need.push(n.id);
      const nm = q.length > 1 && match(n, q) ? esc(n.name).replace(new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/[&<>"']/g, c => esc(c)), 'ig'), m => `<mark>${m}</mark>`) : esc(depth ? n.sn : n.name);
      const link = n.k === 's' ? `<span class="oob-nm oob-all">${nm}</span>` : n.k === 'u' ? `<a class="oob-nm" href="#unit/${esc(n.id)}" data-type="unit" data-id="${esc(n.id)}">${nm}</a>` : `<a class="oob-nm" href="#formation/${esc(n.id)}" data-type="formation" data-id="${esc(n.id)}" title="${esc(n.name)}">${nm}</a>`;
      const det = n.edge && n.edge[6] ? ` <span class="badge" title="Detachment">${esc(n.edge[6])}</span>` : '';
      const cnt = hasCh ? `<span class="oob-cnt" title="${n.units} units below, ${n.ch.length} direct">${n.units ? n.units.toLocaleString() : n.ch.length}</span>` : '';
      const es = n.k === 'c' && n.ec >= 0 ? `<span class="oob-ec oob-e-${esc(ech(n.ec))}">${esc(echLabel(n.ec))}</span>` : '';
      const focus = hasCh && depth ? `<button class="oob-fo" data-root="${esc(n.id)}" title="Show this formation as the root" aria-label="Focus on ${esc(n.sn)}">⤢</button>` : '';
      const sg = n.sd ? sideOf(n.sd) : '';
      const head = `<div class="oob-row${sg === 'c' ? ' oob-csa' : sg === 'n' ? ' oob-neu' : ''}" style="--d:${depth}">${hasCh ? `<button class="oob-tg" data-id="${esc(n.id)}" aria-expanded="${isOpen}" aria-label="${isOpen ? 'Collapse' : 'Expand'}">${isOpen ? '▾' : '▸'}</button>` : '<span class="oob-tg0"></span>'}${es}${link}${det}${cnt}${n.k === 'c' ? `<span class="oob-cmd" data-c="${esc(n.id)}"></span>` : ''}<span class="oob-src">${cite(n.edge ? n.edge[7] : n.src, 1)}</span>${focus}</div>`;
      let kids = '';
      if (hasCh && isOpen) {
        const list = n.ch; const lim = vis ? list.length : (st['more_' + n.id] ? list.length : 150);
        kids = list.slice(0, lim).map(c => row(c, depth + 1)).join('') + (list.length > lim ? `<div class="oob-row" style="--d:${depth + 1}"><span class="oob-tg0"></span><button class="btn ctl-sm oob-more" data-more="${esc(n.id)}">Show all ${list.length}</button></div>` : '');
      }
      return head + kids;
    };
    const html = row(t, 0);
    tw.innerHTML = html || `<p class="oob-note">No formation matches “${esc(st.q)}”.</p>`;
    el.querySelector('.oob-meta').innerHTML = `${t.size.toLocaleString()} formations and units on ${esc(CW.util.fmt(D))} · ${t.units.toLocaleString()} units${vis ? ` · ${hits} match${hits === 1 ? '' : 'es'}` : ''}`;
    fillCmd(need, D);
  }
  async function fillCmd(ids, D) {
    const my = rendering;
    await loadForms(ids);
    if (my !== rendering) return;
    for (const s of el.querySelectorAll('.oob-cmd')) {
      const f = formSync(s.dataset.c);
      const rs = commandersAt(f, D);
      s.innerHTML = rs.length ? cmdHtml(rs) : '';
    }
  }

  function setRoot(id, push = true) {
    if (!id || id === st.root) return;
    st.root = id; st.open = new Set(); st._openFor = null; lastKey = '';
    CW.route.set({ root: id }, { push });
    const sel = el && el.querySelector('.oob-root'); if (sel) sel.value = [...sel.options].some(o => o.value === id) ? id : '';
    show();
  }

  CW.registerTab('oob', 'Order of battle', async (sec) => {
    el = sec;
    sec.innerHTML = `<div class="oob-wrap"><div class="oob-top"><h2>Order of battle</h2><p class="oob-note">The command trees of both sides as they stood on a given date, from the organization the records give. Every link carries its source citation.</p>
      <div class="oob-ctl"><label>Root <select class="oob-root"><option value="" hidden>Focused formation</option></select></label><label>Side <select class="oob-side"><option value="">All sides</option></select></label>
      <label class="oob-dl">Date <span class="btn oob-dbtn"><span class="oob-dtx" aria-hidden="true"></span><input type="date" class="oob-date" aria-label="Date"></span></label>
      <span class="oob-steps"><button class="btn x oob-step" data-s="-1" title="Previous month" aria-label="Previous month">‹</button><button class="btn x oob-step" data-s="1" title="Next month" aria-label="Next month">›</button></span>
      <label class="oob-ck"><input type="checkbox" class="oob-sync" checked> Sync with map</label>
      <label class="oob-ck" title="Include organization links that carry no dates"><input type="checkbox" class="oob-und"> Undated links</label>
      <input type="search" class="oob-q" placeholder="Search this tree…" aria-label="Search the tree">
      <span class="oob-xs"><button class="btn oob-x" data-x="1">Expand all</button><button class="btn oob-x" data-x="0">Collapse all</button></span></div>
      <div class="oob-bc"></div><div class="oob-meta"></div></div>
      <div class="oob-tree" role="tree"><p class="oob-note">Loading…</p></div></div>`;
    const r = CW.map.range(), di = sec.querySelector('.oob-date');
    di.min = r.start; di.max = r.end; di.value = today();
    const dtx = sec.querySelector('.oob-dtx'), syncTx = () => { dtx.textContent = CW.util.fmt(di.value) || 'Pick a date'; };
    syncTx(); di.addEventListener('input', syncTx);
    di.addEventListener('click', () => { try { di.showPicker(); } catch (e) {} });
    const sel = sec.querySelector('.oob-root');
    const opts = await rootOptions().catch(() => []);
    const all = await allRoots().catch(() => (ROOTS = []));
    const sides = ['u', 'c', 'n'].filter(sd => all.some(r => r.side === sd));
    const ssel = sec.querySelector('.oob-side');
    ssel.insertAdjacentHTML('beforeend', sides.map(sd => `<option value="${sd}">${SIDEN[sd]}</option>`).join(''));
    if (sides.length < 2) ssel.closest('label').hidden = true;
    const fillRoots = () => {
      let og = '';
      for (const side of sides) {
        if (st.side && st.side !== side) continue;
        const l = opts.filter(o => o[2] === side).sort((a, b) => natural(a[1], b[1]));
        og += `<optgroup label="${SIDEN[side]}"><option value="all-${side}">${esc(SYN['all-' + side][1])}</option>${l.map(o => `<option value="${esc(o[0])}">${esc(o[1])}</option>`).join('')}</optgroup>`;
      }
      sel.innerHTML = '<option value="" hidden>Focused formation</option>' + og;
      sel.value = [...sel.options].some(o => o.value === st.root) ? st.root : '';
    };
    if (ALIASR[st.root]) st.root = ALIASR[st.root];
    if (!st.root || (synOf(st.root) && !sides.includes(synOf(st.root)[0]))) st.root = sides.length ? 'all-' + sides[0] : '';
    fillRoots();
    sel.disabled = !sides.length;
    sel.onchange = () => sel.value && setRoot(sel.value);
    ssel.onchange = () => { st.side = ssel.value; fillRoots(); const sy = synOf(st.root); if (st.side && sy && sy[0] !== st.side) setRoot('all-' + st.side); else if (st.side && !sy) { const r = all.find(x => x.id === st.root); if (r && r.side !== st.side) setRoot('all-' + st.side); } };
    const setDate = iso => {
      if (!iso) return;
      if (st.sync) { st.date = null; CW.map.setDate(iso); } else { st.date = iso; }
      di.value = iso; syncTx(); show();
    };
    di.onchange = () => setDate(di.value);
    sec.querySelectorAll('.oob-step').forEach(b => b.onclick = () => {
      const d = new Date(today() + 'T12:00:00Z'); d.setUTCMonth(d.getUTCMonth() + +b.dataset.s);
      let iso = d.toISOString().slice(0, 10); if (iso < r.start) iso = r.start; if (iso > r.end) iso = r.end; setDate(iso);
    });
    sec.querySelector('.oob-sync').onchange = e => { st.sync = e.target.checked; if (st.sync) { const v = di.value; st.date = null; CW.map.setDate(v); } else st.date = CW.map.getDate(); };
    sec.querySelector('.oob-und').onchange = e => { st.undated = e.target.checked; show(); };
    let qt; sec.querySelector('.oob-q').oninput = e => { clearTimeout(qt); qt = setTimeout(() => { st.q = e.target.value; if (st.tree) paint(today()); }, 120); };
    sec.querySelectorAll('.oob-x').forEach(b => b.onclick = () => {
      if (!st.tree) return;
      if (b.dataset.x === '1') { const all = new Set(); const w = n => { if (n.ch.length) { all.add(n.id); n.ch.forEach(w); } }; w(st.tree); st.open = all; }
      else st.open = new Set([st.root]);
      paint(today());
    });
    const tw = sec.querySelector('.oob-tree');
    tw.addEventListener('click', e => {
      const t = e.target.closest('button, a'); if (!t) return;
      if (t.classList.contains('oob-tg')) { const id = t.dataset.id; st.open.has(id) ? st.open.delete(id) : st.open.add(id); paint(today()); }
      else if (t.dataset.root) { e.preventDefault(); setRoot(t.dataset.root); }
      else if (t.dataset.more) { st['more_' + t.dataset.more] = 1; paint(today()); }
      else if (t.dataset.type) { e.preventDefault(); CW.openDetail(t.dataset.type, t.dataset.id); }
    });
    sec.querySelector('.oob-bc').addEventListener('click', e => { const a = e.target.closest('a[data-root]'); if (a) { e.preventDefault(); setRoot(a.dataset.root); } });
    let lastM = '';
    CW.map.onDateChange(iso => {
      if (!st.sync) return;
      if (document.activeElement !== di) { di.value = iso; syncTx(); }
      if (CW.currentTab() !== 'oob') return;
      if (iso.slice(0, 7) !== lastM || !CW.map.isPlaying()) { lastM = iso.slice(0, 7); show(); }
    });
    show();
  }, { before: 'data', onShow: () => { if (el) { onRoute(CW.route.current()); const di = el.querySelector('.oob-date'); if (di && st.sync) { di.value = CW.map.getDate(); const t = el.querySelector('.oob-dtx'); if (t) t.textContent = CW.util.fmt(di.value); } show(); } } });
  function onRoute(cur) { if (!cur || (cur.path !== 'oob' && cur.tab !== 'oob')) return; const r = (cur.params || {}).root; if (r && r !== st.root) { if (el) setRoot(r, false); else st.root = r; } }
  CW.on('route', onRoute);

  // ------------------------------------------------------------------ formation page
  const pos = (s, lo, hi) => { if (!s) return null; const y = +s.slice(0, 4), m = s.length >= 7 ? +s.slice(5, 7) - 1 : 0, d = s.length >= 10 ? +s.slice(8, 10) - 1 : 0; return Math.max(0, Math.min(1, ((y + (m + d / 30) / 12) - lo) / (hi - lo))); };
  const yr = s => s ? +s.slice(0, 4) + (s.length >= 7 ? (+s.slice(5, 7) - 1) / 12 : 0) : null;
  const L = (id, name) => id && id[0] === 'U' ? CW.util.link('unit', id, name) : id && id[0] === 'C' ? CW.util.link('formation', id, name) : esc(name);
  const sec = (title, html, n) => html ? `<section class="dt-sec"><h3>${title}${n != null ? ` <span class="dt-n">${Number(n).toLocaleString()}</span>` : ''}</h3>${html}</section>` : '';
  const more = (items, k) => items.length <= k ? items.join('') : items.slice(0, k).join('') + `<details class="dt-moreitems"><summary>${items.length - k} more</summary>${items.slice(k).join('')}</details>`;

  async function renderFormation(box, id) {
    box.innerHTML = '<div class="dt-wrap dt-shell dt-loading"><p class="dt-load">Loading formation…</p></div>';
    const dr = document.getElementById('drawer'); if (dr) dr.classList.add('dt-wide');
    if (id[0] === 'U') { CW.openDetail('unit', id); return; }
    let f, node, o;
    try { [f, o] = await Promise.all([form(id), orgShard(id)]); node = o && o.nodes[id]; } catch (e) { }
    if (!f && !node) { box.innerHTML = `<div class="dt-wrap"><h2>Formation not found</h2><p class="dt-note">This formation is not in the current data; the link may be from an older version of the site. <a href="#browse?e=commands">Browse all commands</a> or open the <a href="#oob">order of battle</a>.</p></div>`; return; }
    f = f || { n: node[3], sn: node[4], ec: (IX.echelons || [])[node[1]], sd: node[2], vf: node[5], vt: node[6], src: node[7], nm: (o.names || {})[id], par: (edgeIdx(o)[id] || []).map(e => [e[1], '', e[2], e[3], e[4], e[6], e[7]]), comp: o.edges.filter(e => e[1] === id).map(e => [e[0], (o.nodes[e[0]] || [])[3] || e[0], (o.nodes[e[0]] || [])[1], e[2], e[3], e[4], e[6], e[7]]) };
    const S = []; const X = (g, title, html, n) => { if (html) S.push({ g, title, html, n }); };
    const echelon = (f.ec || 'formation').replace(/_/g, ' ');
    const oobHref = `#oob?root=${esc(id)}${f.vf && f.vf.length >= 7 ? '&date=' + esc(fk(f.vf)) + '-15' : ''}`;
    const acts = [`<a class="btn btn-s btn-primary dt-btn" href="${oobHref}" onclick="event.preventDefault();CW.closeDetail();CW.route.go('${oobHref}')">${CW.detail.icon('tree')}<span>Order of battle</span></a>`];
    let pre = '';
    if (f.rep) pre += `<p class="dt-note">Duplicate row of ${L(f.rep, 'another formation record')}.</p>`;
    // names
    const nm = (f.nm || []).filter(r => r[0] !== f.n);
    if (nm.length) X('overview', 'Names over time', `<ul class="dt-list">${nm.map(r => `<li>${esc(r[0])} ${r[1] ? `<span class="dt-tag">${esc(String(r[1]).replace(/_/g, ' '))}</span>` : ''} <span class="dt-note">${esc(rng(r[2], r[3]))}</span> ${cite(r[4], 2)}</li>`).join('')}</ul>`, nm.length);
    // parents
    // fact strip and Command section share one source: fall back to the org-tree edges and orgs.json commanders
    if (!(f.par && f.par.length) && o && o.nodes) f.par = (edgeIdx(o)[id] || []).map(e => [e[1], (o.nodes[e[1]] || [])[3] || '', e[2], e[3], e[4], e[6], e[7]]);
    if (!(f.cmd && f.cmd.length) && CW.data.orgs) { try { const og = await CW.data.orgs(); const c = og && og.cmd && og.cmd[id]; if (c && c.cc && c.cc.length) f.cmd = c.cc.map(r => ['', r[0], 'commanding', r[1] || '', r[2] || '', r[3] || '', 0, c.src || '', 0]); } catch (e) { } }
    const par = (f.par || []).slice().sort((a, b) => (a[2] || '9').localeCompare(b[2] || '9'));
    if (par.length) {
      X('command', 'Parent chain over time', `<ul class="dt-chainlist oob-par">${par.map((r, i) => `<li><span class="dt-d">${esc(rng(r[2], r[3]) || 'undated')}</span> <span class="oob-pc" data-i="${i}">${L(r[0], r[1] || r[0])}</span>${r[5] ? ` <span class="dt-tag">${esc(r[5])}</span>` : ''} ${cite(r[6], 2)}</li>`).join('')}</ul>`, par.length);
    }
    // composition timeline
    const comp = f.comp || [];
    if (comp.length) {
      const ys = comp.flatMap(r => [yr(r[3]), yr(r[4])]).concat([yr(f.vf), yr(f.vt)]).filter(v => v != null);
      const wy = CW.util.window ? CW.util.window() : null, w0 = wy ? +wy.start.slice(0, 4) : 1861, w1 = wy ? +wy.end.slice(0, 4) : 1865;
      let lo = Math.floor(Math.min(...ys, w1)), hi = Math.ceil(Math.max(...ys, w0) + 1 / 12); if (hi - lo < 1) hi = lo + 1;
      const ticks = []; for (let y = lo; y <= hi; y++) ticks.push(`<span style="left:${((y - lo) / (hi - lo) * 100).toFixed(2)}%">${y}</span>`);
      const byId = new Map(); for (const r of comp) { const k = r[0] || r[1]; if (!byId.has(k)) byId.set(k, []); byId.get(k).push(r); }
      const rows = [...byId.values()].sort((a, b) => (a[0][3] || '9').localeCompare(b[0][3] || '9') || natural(a[0][1] || '', b[0][1] || '')).map(rs => {
        const bars = rs.map(r => { const a = pos(r[3], lo, hi), b = pos(r[4], lo, hi); if (a == null && b == null) return `<i class="oob-bar oob-und" style="left:0;width:100%" title="Undated"></i>`; const x = a ?? 0, w = Math.max(0.006, (b ?? 1) - x); return `<i class="oob-bar${r[6] ? ' oob-det' : ''}" style="left:${(x * 100).toFixed(2)}%;width:${(w * 100).toFixed(2)}%" title="${esc(rng(r[3], r[4]))}${r[6] ? ' · ' + esc(r[6]) : ''}"></i>`; }).join('');
        const r = rs[0]; const nmS = (r[1] || '').endsWith(', ' + f.n) ? r[1].slice(0, -(f.n.length + 2)) : r[1];
        return `<div class="oob-tr"><div class="oob-tn" title="${esc(r[1])}">${L(r[0], nmS)}${r[6] ? ` <span class="dt-tag">${esc(r[6])}</span>` : ''}</div><div class="oob-tb">${bars}</div><div class="oob-tc">${cite(r[7], 1)}</div></div>`;
      });
      X('command', 'Composition over time', `<div class="oob-tl"><div class="oob-tr oob-ax"><div class="oob-tn"></div><div class="oob-tb">${ticks.join('')}</div><div class="oob-tc"></div></div>${more(rows, 60)}</div><p class="dt-note">Bars show when each unit or sub-formation was attached; hatched bars are undated links.</p>`, byId.size);
    }
    // commanders
    const cmd = f.cmd || [];
    if (cmd.length) X('command', 'Commanders', `<ol class="dt-tl">${cmd.map(r => `<li><span class="dt-d">${esc(rng(r[4], r[5]) || 'date unknown')}</span> ${r[0] ? CW.util.link('person', r[0], r[1]) : esc(r[1])}${r[3] ? ` <span class="dt-note">${esc(r[3])}</span>` : ''}${r[2] && r[2] !== 'commanding' ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''}${r[6] ? ' <span class="dt-tag" title="Dates inferred from neighbouring entries">inferred</span>' : ''}${r[8] ? ' <span class="dt-tag" title="Sources disagree">conflict</span>' : ''} ${cite(r[7], 3)}</li>`).join('')}</ol>`, cmd.length);
    // lineage
    const lin = (rows, dir) => rows.map(r => `<li><span class="dt-d">${esc(r[2] ? CW.util.fmt(r[2]) : '')}</span> <span class="dt-tag">${esc(String(r[3] || '').replace(/_/g, ' '))}</span> ${dir} ${L(r[0], r[1] || r[4])}${r[5] && +r[5] ? ` <span class="dt-note">${esc(r[5])} unit${+r[5] === 1 ? '' : 's'}${r[6] && +r[6] < 1 ? ` · ${Math.round(r[6] * 100)}%` : ''}</span>` : ''} ${cite(r[7], 2)}</li>`);
    const lf = f.lf || [], lt = f.lt || [];
    if (lf.length || lt.length) X('timeline', 'Lineage', `<ul class="dt-list">${lin(lf, 'from').join('')}${more(lin(lt, 'into'), 20)}</ul>`, lf.length + lt.length);
    // battles of its units during membership
    const evs = new Map();
    for (const r of comp) {
      if (!r[0] || r[0][0] !== 'U') continue;
      const u = CW.data.unit(r[0]); if (!u) continue;
      const a = fk(r[3] || f.vf), b = tk(r[4] || f.vt);
      for (const eid of u.events) {
        const e = CW.data.event(eid); if (!e || e.cls !== 0 || !e.start) continue;
        const m = e.start.slice(0, 7); if ((a && m < a) || (b && m > b)) continue;
        if (!evs.has(eid)) evs.set(eid, { e, n: 0 }); evs.get(eid).n++;
      }
    }
    if (evs.size) {
      const list = [...evs.values()].sort((x, y) => (x.e.start || '').localeCompare(y.e.start || ''));
      const items = list.map(({ e, n }) => `<li class="${e.major ? 'dt-cls0' : ''}"><span class="dt-d">${esc(CW.util.fmt(e.start))}</span> ${CW.util.link('event', e.id, e.name)} <span class="dt-note">${n} of its unit${n === 1 ? '' : 's'}</span></li>`);
      X('timeline', 'Battles its units fought', `<ol class="dt-tl">${more(items, 40)}</ol><p class="dt-note">Engagements of the units above while they belonged to this formation, from their records; each engagement's page carries its source citation.</p>`, list.length);
    }
    if (CW.detail.evWhSections) CW.detail.evWhSections(f.ev, f.wh, 'this formation').forEach(x => S.push(x));
    const lastPar = par.length ? par[par.length - 1] : null;
    const nKids = comp.length ? new Set(comp.map(r => r[0] || r[1])).size : 0;
    S.unshift({ g: 'overview', title: 'Overview', html: pre + CW.detail.kv([['Echelon', esc(echelon.replace(/^./, c => c.toUpperCase()))], ['Side', CW.util.sideBadges ? CW.util.sideBadges(f.sd) : esc(f.sd || '')], ['Period', esc(rng(f.vf, f.vt))], ['Theater', esc(CW.util.theater(f.th))], ['Latest parent', lastPar ? L(lastPar[0], lastPar[1] || lastPar[0]) : '']]) });
    box.innerHTML = CW.detail.shell({ type: 'formation', kind: esc(echelon.replace(/^./, c => c.toUpperCase())), title: f.n,
      sub: [esc(rng(f.vf, f.vt)), esc(CW.util.theater(f.th))].filter(Boolean).join(' · '), badges: [CW.util.sideBadges ? CW.util.sideBadges(f.sd) : CW.detail.sideBadge(f.sd)],
      facts: [['Parent', lastPar ? esc(String(lastPar[1] || lastPar[0]).split(',')[0]) : (/^(army|military_division|department|nation)$/.test(f.ec || '') ? 'Top level' : 'Not recorded'), lastPar ? String(lastPar[1] || '') : ''], ['Sub-units', nKids ? nKids.toLocaleString() : '—'], ['Period', esc(f.vf ? (String(f.vf).slice(0, 4) + (f.vt && String(f.vt).slice(0, 4) !== String(f.vf).slice(0, 4) ? '–' + String(f.vt).slice(2, 4) : '')) : '—'), rng(f.vf, f.vt)], ['Commanders', cmd.length ? String(cmd.length) : 'Not recorded'], evs.size ? ['Battles', evs.size.toLocaleString()] : null],
      actions: acts, sections: S, src: f.src, srcLabel: 'Formation record' });
    // fill the full chain above each parent at that link's start month
    box.querySelectorAll('.oob-pc').forEach(async s => {
      const r = par[+s.dataset.i]; const M = fk(r[2] || f.vf); if (!M || !r[0]) return;
      try {
        const ch = await chainAt(r[0], M); if (!ch.length) return;
        const names = []; for (const e of ch) { const n = await nodeInfo(e[1]); names.push(`<span class="dt-sep">›</span> ${L(e[1], n ? n[4] || n[3] : e[1])}`); }
        s.insertAdjacentHTML('beforeend', ' ' + names.join(' '));
      } catch (e) { }
    });
  }
  CW.registerDetail('formation', renderFormation);
  CW.on('detail', d => { if (d && d.type === 'formation') { const dr = document.getElementById('drawer'); if (dr) dr.classList.add('dt-wide'); } });
  CW.oob = { parentAt, chainAt, form, setRoot: id => setRoot(id) };
})();
