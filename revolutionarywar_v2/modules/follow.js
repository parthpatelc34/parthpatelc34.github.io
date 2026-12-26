// modules/follow.js: "Follow a regiment" on the map (up to 3 at once).
// API: CW.on('follow', unitId) / CW.emit('follow', unitId) adds a regiment; CW.follow = {add, remove, clear, list}.
// URL: #map?fw=U1,U2 (global param).
(() => {
  const MAX = 3, PULSE_DAYS = 4;
  const sh = id => ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
  const shardCache = {};
  const loadShard = id => shardCache[sh(id)] || (shardCache[sh(id)] = fetch('x/unit/' + sh(id) + '.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }));
  const F = [];          // followed: {id, name, slot, t:Float64Array, ll:[[lon,lat]], ev:[], battles:[{t,t1,i,ev,name,src}], xy:Float32Array, key}
  let cw, U, panel, legendEl, card, listEl, inp, camOn = true, lastCardEv = null, searchP = null;

  const fmtDay = (a, b) => {           // 'Sept 19-20, 1777'
    const M = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'];
    const p = s => (s || '').split('-').map(Number);
    const [y0, m0, d0] = p(a), [y1, m1, d1] = p(b || a);
    if (!m0) return String(y0);
    if (!d0) return M[m0 - 1] + ' ' + y0;
    if (!b || b === a || !m1 || !d1) return `${M[m0 - 1]} ${d0}, ${y0}`;
    if (y0 === y1 && m0 === m1) return `${M[m0 - 1]} ${d0}–${d1}, ${y0}`;
    if (y0 === y1) return `${M[m0 - 1]} ${d0} – ${M[m1 - 1]} ${d1}, ${y0}`;
    return `${M[m0 - 1]} ${d0}, ${y0} – ${M[m1 - 1]} ${d1}, ${y1}`;
  };
  const color = (tf, slot) => (tf ? tf.colors : cw.theme.colors()).cat[[0, 2, 4][slot] % 6];
  const cssColor = slot => `var(--cat${[1, 3, 5][slot]})`;

  // ---------- data ----------
  async function add(id) {
    if (!id) return;
    if (F.some(f => f.id === id)) { focusUnit(F.find(f => f.id === id)); return; }
    if (F.length >= MAX) { flash(`You can compare up to ${MAX} regiments. Remove one first.`); return; }
    let rec;
    try { rec = (await loadShard(id))[id]; } catch (e) { flash('Could not load that regiment.'); return; }
    if (!rec) { flash('Regiment not found.'); return; }
    const tk = (rec.tk || []).filter(p => p && p[1] != null && p[2] != null);
    if (!tk.length) { flash(`${rec.n}: no mapped route in Wright's lineage and command assignments.`); return; }
    if (F.some(f => f.id === id) || F.length >= MAX) return;
    const used = new Set(F.map(f => f.slot)); let slot = 0; while (used.has(slot)) slot++;
    const n = tk.length, t = new Float64Array(n), ll = [], ev = [];
    for (let i = 0; i < n; i++) { t[i] = U.d2t(tk[i][0]); ll.push([tk[i][1], tk[i][2]]); ev.push(tk[i][3] || null); }
    // service rows carry the per-event citation
    const svSrc = {};
    for (const r of rec.sv || []) if (r[3] && r[5] && !svSrc[r[3]]) svSrc[r[3]] = r[5];
    const battles = [], seen = new Set();
    for (let i = 0; i < n; i++) {
      const e = ev[i]; if (!e || seen.has(e)) continue;
      const E = cw.data.event(e); if (!E || E.cls !== 0) continue;
      seen.add(e);
      const t0 = U.d2t(E.start || tk[i][0]), t1 = E.end ? U.d2t(E.end) : t0;
      battles.push({ t: Math.min(t[i], t0), t1: Math.max(t1, t[i]), i, ev: e, name: E.name, start: E.start, end: E.end, src: svSrc[e] || rec.src, major: E.major });
    }
    battles.sort((a, b) => a.t - b.t);
    const f = { id, name: rec.n, slot, t, ll, ev, battles, xy: new Float32Array(n * 2), key: '', src: rec.src };
    F.push(f);
    syncUrl(); renderLegend();
    const st = cw.map.state;
    if (F.length === 1 && (st.t < t[0] || st.t > t[n - 1])) cw.map.setDate(U.t2iso(Math.floor(t[0])));
    if (cw.currentTab() !== 'map') cw.showTab('map');
    focusUnit(f);
    cw.map.redraw();
  }
  function remove(id) {
    const i = F.findIndex(f => f.id === id); if (i < 0) return;
    F.splice(i, 1); syncUrl(); renderLegend(); if (!F.length) hideCard(); cw.map.redraw();
  }
  function clear() { F.length = 0; syncUrl(); renderLegend(); hideCard(); cw.map.redraw(); }
  function syncUrl() { cw.route.set({ fw: F.map(f => f.id).join(',') || null }); }

  // index of last station with t <= T (binary search), -1 if before start
  function idxAt(f, T) {
    const t = f.t; let lo = 0, hi = t.length - 1;
    if (T < t[0]) return -1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (t[m] <= T) lo = m; else hi = m - 1; }
    return lo;
  }
  // position [lon,lat] at day T, interpolated between stations
  const tmpLL = [0, 0];
  function posAt(f, T, out = tmpLL) {
    const i = idxAt(f, T), n = f.t.length;
    if (i < 0) { out[0] = f.ll[0][0]; out[1] = f.ll[0][1]; return out; }
    if (i >= n - 1) { out[0] = f.ll[n - 1][0]; out[1] = f.ll[n - 1][1]; return out; }
    const a = f.ll[i], b = f.ll[i + 1], span = f.t[i + 1] - f.t[i];
    const u = span > 0 ? Math.min(1, (T - f.t[i]) / span) : 1;
    out[0] = a[0] + (b[0] - a[0]) * u; out[1] = a[1] + (b[1] - a[1]) * u; return out;
  }

  // ---------- map layer ----------
  function project(f, tf) {
    const key = tf.k + ',' + tf.x0 + ',' + tf.y0 + ',' + tf.width;
    if (f.key === key) return;
    f.key = key;
    for (let i = 0; i < f.ll.length; i++) {
      const p = tf.project(f.ll[i]);
      f.xy[2 * i] = p ? p[0] : NaN; f.xy[2 * i + 1] = p ? p[1] : NaN;
    }
  }
  function draw(ctx, tf, st) {
    if (!F.length) return;
    const T = st.t, now = performance.now();
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const f of F) {
      project(f, tf);
      const col = color(tf, f.slot), xy = f.xy, i = idxAt(f, T);
      // faint full route
      ctx.globalAlpha = 0.18; ctx.strokeStyle = col; ctx.lineWidth = 1.5; ctx.setLineDash([3, 4]);
      ctx.beginPath(); let pen = false;
      for (let j = 0; j < f.t.length; j++) { const x = xy[2 * j], y = xy[2 * j + 1]; if (x !== x) { pen = false; continue; } if (pen) ctx.lineTo(x, y); else { ctx.moveTo(x, y); pen = true; } }
      ctx.stroke(); ctx.setLineDash([]);
      if (i < 0) continue;
      const m = posAt(f, T), mp = tf.project(m);
      // travelled route: halo + line
      ctx.beginPath(); pen = false;
      for (let j = 0; j <= i; j++) { const x = xy[2 * j], y = xy[2 * j + 1]; if (x !== x) { pen = false; continue; } if (pen) ctx.lineTo(x, y); else { ctx.moveTo(x, y); pen = true; } }
      if (mp && pen) ctx.lineTo(mp[0], mp[1]);
      ctx.globalAlpha = 0.9; ctx.strokeStyle = tf.colors.bg; ctx.lineWidth = 5.5; ctx.stroke();
      ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.stroke();
      // battles reached so far: small diamonds; pulse the recent one
      for (const b of f.battles) {
        if (b.t > T) break;
        const x = xy[2 * b.i], y = xy[2 * b.i + 1]; if (x !== x) continue;
        const r = b.major ? 5 : 3.5;
        ctx.globalAlpha = 1; ctx.fillStyle = col; ctx.strokeStyle = tf.colors.bg; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath(); ctx.fill(); ctx.stroke();
        const age = T - b.t1;
        if (T >= b.t && age < PULSE_DAYS) {
          const ph = (now % 1200) / 1200, fade = age > 0 ? 1 - age / PULSE_DAYS : 1;
          ctx.globalAlpha = (1 - ph) * 0.9 * fade; ctx.strokeStyle = col; ctx.lineWidth = 2.5;
          ctx.beginPath(); ctx.arc(x, y, 6 + ph * 22, 0, 6.2832); ctx.stroke();
          if (!st.playing) cw.map.redraw();       // keep pulsing while paused
        }
        tf.addHit({ x, y, r: 7, html: () => `${U.esc(fmtDay(b.start, b.end))} — ${U.esc(b.name)}<br><small>${U.esc(f.name)}</small>`, onClick: () => cw.openDetail('event', b.ev) });
      }
    }
  }
  // Markers and their name labels go in a layer above everything else (engagements, battle and campaign
  // labels, cities), so a battle circle never covers them. Each label takes the first free spot (right,
  // left, above, below) that stays inside the map and clear of other labels and of the floating cards;
  // long names are shortened with an ellipsis rather than clipped at either end.
  const LFONT = '700 12px -apple-system,system-ui,sans-serif', LFS = 12;
  function fitText(ctx, s, max) {
    if (ctx.measureText(s).width <= max) return s;
    let lo = 0, hi = s.length;
    while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (ctx.measureText(s.slice(0, mid).trimEnd() + '…').width <= max) lo = mid; else hi = mid - 1; }
    return s.slice(0, lo).trimEnd() + '…';
  }
  function placeLabel(ctx, tf, text, x, y, r, col, obst) {
    ctx.font = LFONT; ctx.textBaseline = 'middle';
    const s = fitText(ctx, text, Math.max(80, Math.min(260, tf.width * 0.45))), w = ctx.measureText(s).width, h = LFS * 0.62, g = 5;
    const cands = [[x + r + g, y], [x - r - g - w, y], [x - w / 2, y - r - g - h], [x - w / 2, y + r + g + h]];
    const boxOf = ([lx, ly]) => [lx - 2, ly - h - 1, lx + w + 2, ly + h + 1];
    const inside = b => b[0] >= 2 && b[2] <= tf.width - 2 && b[1] >= 2 && b[3] <= tf.height - 2;
    const hitO = b => obst.some(q => b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1]);
    let pick = cands.find(c => { const b = boxOf(c); return inside(b) && !hitO(b) && !tf.collides(b); });
    if (!pick) pick = cands.find(c => inside(boxOf(c))) || [Math.max(4, Math.min(tf.width - w - 4, x + r + g)), y];
    tf.reserve(boxOf(pick));
    ctx.textAlign = 'left'; ctx.lineJoin = 'round'; ctx.lineWidth = 4; ctx.strokeStyle = tf.colors.bg; ctx.globalAlpha = 1;
    ctx.strokeText(s, pick[0], pick[1]); ctx.fillStyle = col; ctx.fillText(s, pick[0], pick[1]);
  }
  function drawTop(ctx, tf, st) {
    if (!F.length) return;
    const T = st.t, obst = CW.maptimeOverlays ? CW.maptimeOverlays() : [];
    for (const f of F) {
      if (idxAt(f, T) < 0) continue;
      const col = color(tf, f.slot), m = posAt(f, T), mp = tf.project(m);
      if (!mp) continue;
      ctx.globalAlpha = 1; ctx.fillStyle = col; ctx.strokeStyle = tf.colors.bg; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc(mp[0], mp[1], 7, 0, 6.2832); ctx.fill(); ctx.stroke();
      ctx.fillStyle = tf.colors.bg; ctx.font = '700 9px -apple-system,system-ui,sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(String(f.slot + 1), mp[0], mp[1] + 0.5);
      placeLabel(ctx, tf, f.name, mp[0], mp[1], 9, col, obst);
      tf.addHit({ x: mp[0], y: mp[1], r: 9, html: () => `<b>${U.esc(f.name)}</b><br>${U.esc(U.dateShort(T))} ${U.cite(f.src)}`, onClick: () => cw.openDetail('unit', f.id) });
    }
    ctx.textAlign = 'start'; ctx.globalAlpha = 1;
  }

  // ---------- camera + captions (once per day) ----------
  function onDate(iso, info) {
    if (!F.length) return;
    const T = info.t;
    if (info.playing && camOn) follow(T, 1000 / Math.max(1, cw.map.getSpeed()));
    // caption: most recent battle reached within the window by any followed unit
    let best = null, bf = null;
    for (const f of F) for (const b of f.battles) { if (b.t > T) break; if (T - b.t1 < PULSE_DAYS + 2 && (!best || (b.major ? 1 : 0) > (best.major ? 1 : 0) || ((b.major ? 1 : 0) === (best.major ? 1 : 0) && b.t > best.t))) { best = b; bf = f; } }
    if (best && best.ev !== lastCardEv) showCard(best, bf);
  }
  // Camera: pan only when a marker leaves the central "dead zone". Every view change makes the app
  // re-project its cached stations, so continuous panning would cost ~40% of the frame budget.
  let flying = 0;
  function follow(T, ms) {
    const pts = [];
    for (const f of F) if (idxAt(f, T) >= 0) pts.push(posAt(f, T + 2, [0, 0]));
    if (!pts.length || performance.now() < flying) return;
    const c = cw.map.canvas, W = c.clientWidth, H = c.clientHeight, v = cw.map.getView();
    const inside = (p, m) => { const q = cw.map.project(p); return q && q[0] > W * m && q[0] < W * (1 - m) && q[1] > H * m && q[1] < H * (1 - m); };
    const dur = Math.max(450, Math.min(900, ms * 4));
    if (pts.length === 1) {
      if (inside(pts[0], 0.28) && v.k >= 3) return;
      flying = performance.now() + dur;
      cw.map.flyTo(pts[0][0], pts[0][1], Math.max(v.k, 3), { duration: dur }); return;
    }
    if (pts.every(p => inside(p, 0.12))) return;
    let a = 180, b = 90, cc = -180, d = -90;
    for (const p of pts) { a = Math.min(a, p[0]); b = Math.min(b, p[1]); cc = Math.max(cc, p[0]); d = Math.max(d, p[1]); }
    const pad = 1.5; a -= pad; cc += pad; b -= pad; d += pad;
    flying = performance.now() + dur;
    cw.map.fitBounds([[a, b], [cc, d]], { padding: 1.3, duration: dur });
  }
  function focusUnit(f) {
    const T = cw.map.state.t, p = posAt(f, idxAt(f, T) < 0 ? f.t[0] : T, [0, 0]);
    cw.map.flyTo(p[0], p[1], Math.max(cw.map.getView().k, 3.5));
  }
  function showCard(b, f) {
    lastCardEv = b.ev;
    // every followed unit at this battle, the triggering one first
    const at = [[f, b]];
    for (const g of F) if (g !== f) { const gb = g.battles.find(x => x.ev === b.ev); if (gb) at.push([g, gb]); }
    const MAX = 4, li = ([g, gb]) => `<li style="--fw-c:${cssColor(g.slot)}"><span class="fw-sw" aria-hidden="true">${g.slot + 1}</span><span class="fw-cn">${U.esc(g.name)}</span>${gb.src ? `<span class="fw-cs">${U.cite(gb.src, 2)}</span>` : ''}</li>`;
    card.style.setProperty('--fw-c', cssColor(f.slot));
    card.innerHTML = `<button type="button" class="btn btn-icon btn-quiet fw-x" aria-label="Close"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="m4 4 8 8M12 4l-8 8"/></svg></button>
      <div class="fw-cd">${U.esc(fmtDay(b.start, b.end))}</div>
      <h3 class="fw-ct"><a href="${cw.route.href('event/' + b.ev)}" data-ev="${U.esc(b.ev)}">${U.esc(b.name)}</a></h3>
      <ul class="fw-cl" aria-label="Followed units engaged">${at.slice(0, MAX).map(li).join('')}</ul>${at.length > MAX ? `<div class="fw-cm">+${at.length - MAX} more</div>` : ''}`;
    card.hidden = false;
    card.classList.remove('fw-pop-in'); void card.offsetWidth; card.classList.add('fw-pop-in');
  }
  function hideCard() { card.hidden = true; lastCardEv = null; }

  // ---------- search picker ----------
  const norm = s => ' ' + String(s || '').toLowerCase().replace(/&/g, ' and ').replace(/['’]/g, '').replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
  function loadSearch() {
    return searchP || (searchP = fetch('x/search.json').then(r => r.json()).then(j => {
      const rows = (j.rows || []).filter(r => r[0] === 'u').map(r => ({ id: r[1], name: r[2], w: r[5], sc: null, tok: norm(r[2] + ' ' + (r[3] || '')) }));
      return { rows, abbr: j.abbr || {}, ord: j.ord || {} };
    }).catch(() => { searchP = null; return { rows: [], abbr: {}, ord: {} }; }));
  }
  function query(S, q) {
    let toks = norm(q).trim().split(' ').filter(Boolean);
    const out = [];
    for (let i = 0; i < toks.length; i++) {          // expand 'n y' and 'ny', ordinals
      const two = toks[i] + ' ' + (toks[i + 1] || ''), three = two + ' ' + (toks[i + 2] || '');
      if (S.abbr[three.trim()] && toks[i + 2]) { out.push(...S.abbr[three].split(' ')); i += 2; continue; }
      if (S.abbr[two.trim()] && toks[i + 1] && toks[i].length === 1) { out.push(...S.abbr[two].split(' ')); i++; continue; }
      if (S.abbr[toks[i]]) { out.push(...S.abbr[toks[i]].split(' ')); continue; }
      if (S.ord[toks[i]]) { out.push(S.ord[toks[i]]); continue; }
      out.push(toks[i]);
    }
    if (!out.length) return [];
    const pats = out.map(t => ' ' + t), res = [];
    for (const r of S.rows) { if (pats.every(p => r.tok.includes(p))) { res.push(r); if (res.length > 400) break; } }
    const sc = r => { if (r.sc == null) { const nn = ' ' + norm(r.name).trim().split(' ').map(w => S.ord[w] || w).join(' ') + ' '; r.sc = 0; for (const t of out) if (nn.includes(' ' + t + ' ')) r.sc++; } return r.sc; };
    for (const r of res) r.sc = null;
    res.sort((a, b) => sc(b) - sc(a) || b.w - a.w);
    return res.slice(0, 12);
  }
  let selIdx = -1, cur = [];
  async function onInput() {
    const S = await loadSearch(); const q = inp.value;
    cur = q.trim().length < 2 ? [] : query(S, q); selIdx = cur.length ? 0 : -1;
    listEl.innerHTML = cur.map((r, i) => `<li data-id="${U.esc(r.id)}" class="${i === selIdx ? 'on' : ''}">${U.esc(r.name)}</li>`).join('') || (q.trim().length >= 2 ? '<li class="fw-none">No regiment found</li>' : '');
    listEl.hidden = !listEl.innerHTML;
  }
  function pick(id) { inp.value = ''; listEl.hidden = true; listEl.innerHTML = ''; add(id); }

  // ---------- UI ----------
  function flash(msg) { const m = panel.querySelector('.fw-msg'); m.textContent = msg; m.hidden = false; clearTimeout(flash.t); flash.t = setTimeout(() => (m.hidden = true), 4000); }
  const svg = d => `<svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const ICO = { start: svg('<path d="M4 3.5v9M12 3.5 6.5 8l5.5 4.5z"/>'), x: svg('<path d="m4.5 4.5 7 7M11.5 4.5l-7 7"/>') };
  function renderLegend() {
    legendEl.innerHTML = F.map(f => `<li style="--fw-c:${cssColor(f.slot)}"><span class="fw-sw">${f.slot + 1}</span>
      <a href="${cw.route.href('unit/' + f.id)}" data-unit="${U.esc(f.id)}">${U.esc(f.name)}</a>
      <span class="fw-n">${f.battles.length} battles</span>
      <button type="button" class="fw-go fw-ib" data-go="${U.esc(f.id)}" title="Jump to start of route" aria-label="Jump to the start of ${U.esc(f.name)}'s route">${ICO.start}</button>
      <button type="button" class="fw-rm fw-ib" data-rm="${U.esc(f.id)}" title="Stop following" aria-label="Stop following ${U.esc(f.name)}">${ICO.x}</button></li>`).join('');
    panel.classList.toggle('fw-active', F.length > 0);
    panel.querySelector('.fw-ctl').hidden = !F.length;
    inp.placeholder = F.length >= MAX ? `Comparing ${MAX} (max)` : F.length ? 'Compare another regiment…' : 'Follow a regiment…';
    inp.disabled = F.length >= MAX;
    updSpeed();
  }
  function updSpeed() {
    const s = cw.map.getSpeed();
    panel.querySelectorAll('[data-sp]').forEach(b => b.classList.toggle('on', +b.dataset.sp === s));
    const pb = panel.querySelector('.fw-play'); if (pb) pb.textContent = cw.map.isPlaying() ? '❚❚' : '▶';
  }

  function build() {
    const el = html => { const d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstElementChild; };
    panel = cw.ui.add('map-overlay', el(`<div class="fw-panel">
      <div class="fw-row"><input class="fw-in" type="search" placeholder="Follow a regiment…" aria-label="Follow a regiment" autocomplete="off"><ul class="fw-list" hidden></ul></div>
      <div class="fw-msg" hidden></div>
      <ul class="fw-legend"></ul>
      <div class="fw-ctl" hidden>
        <label class="fw-camw" title="Keep the followed regiments in view while the map plays"><input type="checkbox" class="fw-cam" role="switch" checked> Follow with camera</label>
        <button type="button" class="fw-clr" title="Stop following all">Clear</button>
      </div></div>`), { id: 'fw-panel' });
    card = cw.ui.add('map-overlay', el('<div class="fw-card" hidden></div>'), { id: 'fw-card' });
    legendEl = panel.querySelector('.fw-legend'); listEl = panel.querySelector('.fw-list'); inp = panel.querySelector('.fw-in');
    inp.addEventListener('focus', loadSearch, { once: true });
    inp.addEventListener('input', onInput);
    inp.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!cur.length) return; selIdx = (selIdx + (e.key === 'ArrowDown' ? 1 : cur.length - 1)) % cur.length; listEl.querySelectorAll('li').forEach((li, i) => li.classList.toggle('on', i === selIdx)); }
      else if (e.key === 'Enter' && cur[selIdx]) { e.preventDefault(); pick(cur[selIdx].id); }
      else if (e.key === 'Escape') { listEl.hidden = true; inp.blur(); }
      e.stopPropagation();                       // keep map shortcuts (space, arrows) out of the box
    });
    inp.addEventListener('blur', () => setTimeout(() => (listEl.hidden = true), 150));
    listEl.addEventListener('mousedown', e => { const li = e.target.closest('li[data-id]'); if (li) { e.preventDefault(); pick(li.dataset.id); } });
    panel.addEventListener('click', e => {
      const t = e.target.closest('[data-rm],[data-go],[data-unit],.fw-clr') || e.target;
      if (t.dataset.rm) remove(t.dataset.rm);
      else if (t.dataset.go) { const f = F.find(f => f.id === t.dataset.go); if (f) { cw.map.setDate(U.t2iso(Math.floor(f.t[0]))); focusUnit(f); } }
      else if (t.dataset.unit) { e.preventDefault(); cw.openDetail('unit', t.dataset.unit); }
      else if (t.dataset.sp) { cw.map.setSpeed(+t.dataset.sp); updSpeed(); }
      else if (t.classList.contains('fw-play')) { cw.map.toggle(); }
      else if (t.classList.contains('fw-clr')) clear();
    });
    panel.querySelector('.fw-cam').onchange = e => { camOn = e.target.checked; };
    card.addEventListener('click', e => {
      if (e.target.closest('.fw-x')) { card.hidden = true; return; }
      const a = e.target.closest('a[data-ev]'); if (a) { e.preventDefault(); cw.openDetail('event', a.dataset.ev); }
    });
  }

  // Follow button on unit records
  let btnEl = null;
  function onDetail(d) {
    if (btnEl) { const ob = btnEl.querySelector && btnEl.querySelector('button'); btnEl.remove(); btnEl = null; document.querySelectorAll('#dbody .dt-actions > button:not([data-act])').forEach(x => x.remove()); }
    if (!d || d.type !== 'unit') return;
    const id = d.id;
    const ICON = (CW.detail && CW.detail.icon) ? CW.detail.icon('follow') : '';
    btnEl = cw.ui.add('drawer-top', `<div class="fw-dbtn"><button type="button" class="btn btn-s btn-primary dt-btn" title="Route, battles and camera, up to ${MAX} regiments">${ICON}<span>${F.length ? 'Compare on map' : 'Follow on map'}</span></button></div>`, { id: 'fw-dbtn' });
    const b = btnEl.querySelector('button'); b.onclick = () => { cw.closeDetail(); add(id); };
    // place the action in the row with 'Copy link' below the title once the record has rendered
    const body = document.getElementById('dbody'), mine = btnEl;
    const dock = () => { const row = body && body.querySelector('.dt-actions'); if (row && mine === btnEl) { row.prepend(b); mine.hidden = true; return true; } return false; };
    if (!dock() && body) { const mo = new MutationObserver(() => { if (dock() || mine !== btnEl) mo.disconnect(); }); mo.observe(body, { childList: true, subtree: true }); setTimeout(() => mo.disconnect(), 5000); }
  }

  CW.on('follow', id => (cw ? add(id) : CW.onReady(() => add(id))));
  CW.follow = { add: id => CW.onReady(() => add(id)), remove: id => remove(id), clear: () => clear(), list: () => F.map(f => f.id) };
  CW.route.addGlobal('fw');

  CW.onReady(c => {
    cw = c; U = cw.util;
    build();
    cw.map.addLayer('follow', draw, { zIndex: 25 });
    cw.map.addLayer('follow-top', drawTop, { zIndex: 60 });
    cw.map.onDateChange(onDate);
    cw.on('play', updSpeed);
    cw.on('detail', onDetail);
    cw.on('detailclose', () => { if (btnEl) { const ob = btnEl.querySelector && btnEl.querySelector('button'); btnEl.remove(); btnEl = null; document.querySelectorAll('#dbody .dt-actions > button:not([data-act])').forEach(x => x.remove()); } });
    const d = cw.route.current().detail; if (d) onDetail(d);
    const fw = cw.route.get('fw');
    if (fw) (async () => { for (const id of fw.split(',').slice(0, MAX)) await add(id); })();
  });
})();
