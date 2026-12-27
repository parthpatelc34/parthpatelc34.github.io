/* maptime: (a) tiered battle labels on the map, (b) date navigator (intensity strip, date picker, presets), (c) "This week in the war" card. */
(() => {
  /* famous dates: shown only when the data has the event inside the window; topped up from the data (most-recorded events) */
  const FAMOUS = [
    ['Fort Sumter', '1861-04-12', /sumter/i], ['Bull Run', '1861-07-21', /bull run/i], ['Shiloh', '1862-04-06', /shiloh/i],
    ['Antietam', '1862-09-17', /antietam/i], ['Gettysburg', '1863-07-01', /gettysburg/i], ['Vicksburg', '1863-07-04', /vicksburg/i],
    ['Chickamauga', '1863-09-19', /chickamauga/i], ['Atlanta', '1864-07-22', /atlanta/i], ['Appomattox', '1865-04-09', /appomattox/i]];
  let PRESETS = [], MIN = '1861-01-01', MAX = '1865-12-31';
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  CW.onReady(cw => {
    const U = cw.util, esc = U.esc;
    const EVM = cw.data.mapEvents();
    { const R0 = cw.map.range(); MIN = R0.start; MAX = R0.end; }
    const t0w = U.d2t(MIN), t1w = U.d2t(MAX), inW = o => o.s >= t0w && o.s <= t1w;
    const ul = e => (U.unionLoss ? U.unionLoss(e) : 0) || 0, cl = e => (U.confedLoss ? U.confedLoss(e) : 0) || 0;
    const HASL = U.hasLosses ? U.hasLosses() : true;
    const shortName = n => { n = String(n).replace(/^(Battle|Engagement|Action|Siege|Assault|Bombardment|Capture|Surrender|Evacuation|Seizure|Skirmish(es)?|Reconnaissance|Expedition|Affair|Attack|Occupation|Raid|Scout|Operations)\s+(of|at|to|on|near|from|in|upon|against)\s+(the\s+)?/i, '').replace(/,\s*[A-Z][a-z]{0,4}\.(\s*[A-Z][a-z]{0,4}\.)*$/, '').replace(/\s*\(.*\)$/, ''); return n.length > 20 ? n.slice(0, 19).replace(/\s+\S*$/, '') + '…' : n; };
    const bestNear = (t, re) => { let best = null; for (const o of EVM) { if (Math.abs(o.s - t) > 20 || !re.test(o.e[1])) continue; if (!best || (o.loss || 0) + o.e[12] * 10 > (best.loss || 0) + best.e[12] * 10) best = o; } return best; };
    PRESETS = FAMOUS.filter(p => { const t = U.d2t(p[1]); return t >= t0w && t <= t1w && bestNear(t, p[2]); }).map(p => ({ label: p[0], iso: p[1], re: p[2] }));
    if (PRESETS.length < 6) {
      const have = new Set(PRESETS.map(p => p.iso)), cand = EVM.filter(o => inW(o) && o.g <= 2).slice().sort((a, b) => (b.key - a.key) || (b.e[12] - a.e[12]) || ((b.loss || 0) - (a.loss || 0)));
      const seen = new Set(PRESETS.map(p => p.label));
      for (const o of cand) { if (PRESETS.length >= 8) break; const iso = U.t2iso(o.s), lab = shortName(o.e[1]); if (have.has(iso) || seen.has(lab)) continue; have.add(iso); seen.add(lab); PRESETS.push({ label: lab, iso, id: o.e[0] }); }
      PRESETS.sort((a, b) => a.iso.localeCompare(b.iso));
    }
    const SUMTER = (() => { const p = FAMOUS[0], t = U.d2t(p[1]); return t > t0w && t <= t1w && bestNear(t, p[2]) ? p[1] : null; })();

    /* ---------------- (a) battle labels ---------------- */
    let LBL = [];
    fetch('x/labels.json').then(r => r.ok ? r.json() : { cols: [], rows: [] }).then(j => {
      const c = j.cols || [], ix = n => c.indexOf(n);
      const I = { id: ix('event_id'), l: ix('label'), n: ix('name'), lon: ix('lon'), lat: ix('lat'), d0: ix('d0'), d1: ix('d1'), tier: ix('tier'), ua: ix('union_aggregate'), nu: ix('n_units'), src: ix('src') };
      LBL = (j.rows || []).map(r => {
        const o = { id: r[I.id], text: r[I.l], name: r[I.n], lon: r[I.lon], lat: r[I.lat], d0: r[I.d0], d1: r[I.d1] || r[I.d0], tier: r[I.tier] || 3, ua: r[I.ua] || 0, nu: r[I.nu] || 0, src: r[I.src] || '' };
        o.t0 = U.d2t(o.d0); o.t1 = U.d2t(o.d1) ?? o.t0;
        const html = `<b>${esc(o.name)}</b><br>${U.range(o.d0, o.d1)}${o.ua && HASL ? ` · ${o.ua.toLocaleString()} Union losses` : ''}${o.nu ? ` · ${o.nu} units` : ''}<br><span class="mt-cite">${U.cite(o.src)}</span>`;
        o.hit = { box: null, html, onClick: () => cw.openDetail('event', o.id) };
        return o;
      }).filter(o => o.t0 != null && o.lon != null).sort((a, b) => a.tier - b.tier || b.ua - a.ua);
      cw.map.redraw();
    }).catch(e => console.warn('maptime: labels.json', e));

    const FONT = ['', '700 13px -apple-system,system-ui,sans-serif', '700 12px -apple-system,system-ui,sans-serif', '600 11px -apple-system,system-ui,sans-serif'];
    const FS = [0, 13, 12, 11];
    const mctx = document.createElement('canvas').getContext('2d');
    const widths = new Map();
    const textW = (s, tier) => { const k = tier + s; let w = widths.get(k); if (w == null) { mctx.font = FONT[tier]; w = mctx.measureText(s).width; widths.set(k, w); } return w; };
    let cache = { key: '', items: [] };

    // floating cards over the map (follow pill/card, filters, legend): labels keep clear of them
    const overlayBoxes = () => {
      const cv0 = document.getElementById('cv'); if (!cv0) return [];
      const c = cv0.getBoundingClientRect(), out = [];
      for (const el of document.querySelectorAll('#mapbox .fw-panel, #mapbox .fw-card:not([hidden]), #mapbox .mt-mapf, #mapbox .mt-legend')) {
        if (!el.offsetParent) continue;
        const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
        out.push([r.left - c.left - 6, r.top - c.top - 6, r.right - c.left + 6, r.bottom - c.top + 6]);
      }
      return out;
    };
    CW.maptimeOverlays = overlayBoxes;
    function layout(tf, tierMax, bucket) {
      const ob = overlayBoxes();
      const key = tf.k.toFixed(4) + ',' + tf.x0.toFixed(2) + ',' + tf.y0.toFixed(2) + ',' + tf.width + ',' + tierMax + ',' + bucket + ',' + LBL.length + ',' + ob.map(b => b.map(Math.round).join(':')).join(';');
      if (cache.key === key) return cache.items;
      const lim = (bucket + 1) * 7, boxes = ob.slice(), items = [];
      const hitB = b => { for (const q of boxes) if (b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1]) return true; return false; };
      for (const o of LBL) {
        if (o.tier > tierMax || o.t0 > lim) continue;
        const p = tf.project([o.lon, o.lat]); if (!p) continue;
        if (p[0] < -40 || p[1] < -20 || p[0] > tf.width + 40 || p[1] > tf.height + 20) continue;
        const fs = FS[o.tier], w = textW(o.text, o.tier), r = 4, h = fs * 0.62;
        const cands = [[p[0] + r + 3, p[1], 'left'], [p[0] - r - 3 - w, p[1], 'left'], [p[0] - w / 2, p[1] - fs - 2, 'left'], [p[0] - w / 2, p[1] + fs + 2, 'left']];
        for (const [x, y] of cands) {
          const b = [x - 2, y - h - 1, x + w + 2, y + h + 1];
          if (b[0] < 0 || b[2] > tf.width || b[1] < 0 || b[3] > tf.height || hitB(b)) continue;
          boxes.push(b);
          items.push({ o, x, y, box: b, px: p[0], py: p[1] });
          break;
        }
      }
      cache = { key, items };
      return items;
    }

    cw.map.addLayer('maptime-labels', (ctx, tf, st) => {
      if (!LBL.length || !showLabels) return;
      const zoom = 975 / tf.viewBox[2];
      const tierMax = zoom < 1.7 ? 1 : zoom < 3.5 ? 2 : 3;
      const t = st.t, items = layout(tf, tierMax, Math.floor(t / 7));
      const C = tf.colors;
      ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round'; ctx.lineWidth = 3; ctx.strokeStyle = C.bg;
      let cur = 0;
      for (let i = 0; i < items.length; i++) {
        const it = items[i], o = it.o;
        if (o.t0 > t) continue;
        if (t <= o.t1 + 4) continue;                     // the app labels it while it is being fought
        if (!tf.reserve(it.box)) continue;
        const a = Math.min(1, (t - o.t0) / 10);          // fade in over ~10 days
        if (cur !== o.tier) { ctx.font = FONT[o.tier]; cur = o.tier; }
        ctx.globalAlpha = a * (o.tier === 1 ? 0.9 : 0.75);
        ctx.fillStyle = C.ink;
        ctx.beginPath(); ctx.arc(it.px, it.py, 1.8, 0, 6.3); ctx.fill();
        ctx.fillStyle = o.tier === 1 ? C.ink : C.mute;
        ctx.strokeText(o.text, it.x, it.y); ctx.fillText(o.text, it.x, it.y);
        o.hit.box = it.box; tf.addHit(o.hit);
      }
      ctx.globalAlpha = 1;
    }, { zIndex: 35 });

    let showLabels = localStorage.getItem('mt-labels') !== '0';

    /* ---------------- (b) date navigator ---------------- */
    const R = cw.map.range(), T0 = U.d2t(R.start), T1 = U.d2t(R.end);
    const NW = Math.ceil((T1 - T0) / 7) + 1;
    const wkLoss = new Float64Array(NW), wkN = new Float64Array(NW), wkU = new Float64Array(NW), wkC = new Float64Array(NW);
    for (const o of EVM) { const w = Math.floor((o.s - T0) / 7); if (w >= 0 && w < NW) { wkLoss[w] += o.loss || 0; wkU[w] += ul(o.e); wkC[w] += cl(o.e); wkN[w]++; } }
    const years = [], Y0 = +MIN.slice(0, 4), Y1 = +MAX.slice(0, 4);
    for (let y = Y0; y <= Y1; y++) years.push(y);
    const panel = cw.ui.add('map-below', `<div class="mt-nav">
      <div class="mt-row">
        <b class="mt-title">Jump to</b>
        <input type="date" id="mt-date" min="${MIN}" max="${MAX}" aria-label="Pick a date">
        <select id="mt-mon" aria-label="Month">${MON.map((m, i) => `<option value="${i + 1}">${m}</option>`).join('')}</select>
        <select id="mt-yr" aria-label="Year">${years.map(y => `<option>${y}</option>`).join('')}</select>
        <label class="mt-chk"><input type="checkbox" id="mt-lbl"${showLabels ? ' checked' : ''}> Battle names</label>
        <span class="mt-metric"${HASL ? '' : ' hidden style="display:none"'}><select id="mt-metric" aria-label="Strip shows">${HASL ? '<option value="loss">Losses per week</option>' : ''}<option value="n">Engagements per week</option></select></span>
      </div>
      <div class="mt-presets">${PRESETS.map((p, i) => `<button class="mt-pre" data-i="${i}" title="${esc(U.fmt(p.iso))}">${esc(p.label)}</button>`).join('')}</div>
      <div class="mt-strip-wrap"><canvas id="mt-strip" tabindex="0" role="slider" aria-label="War intensity by week; click or drag to move to a date"></canvas><div class="mt-tip" id="mt-tip" hidden></div></div>
      <p class="note fs-s mt-note">Strip: ${HASL ? 'losses printed in the records (Union and Confederate), or engagements,' : 'engagements'} per week, from the events on the map. Square-root scale.</p>
    </div>`, { id: 'maptime-nav' });
    const $ = s => panel.querySelector(s);
    /* fit: keep the map's aspect ratio but cap its width so the map, the date histogram and the
       intensity strip all fit in the window (dvh). --map-chrome = page height used by everything
       above the map plus everything down to the bottom of the intensity strip. */
    let fitT = 0, lastChrome = -1;
    const fitMap = () => {
      const mb = document.getElementById('mapbox'), end = panel.querySelector('.mt-strip-wrap');
      if (!mb || !end || !mb.offsetParent) return;
      // everything that is not the map: from the top of the page to the bottom of the map column, plus the
      // page's bottom padding (the footer is gone, so this is what keeps the page from scrolling at all)
      const col = mb.closest('.mapcol') || end, main = mb.closest('main');
      const padB = main ? parseFloat(getComputedStyle(main).paddingBottom) || 0 : 12;
      const chrome = Math.round(col.getBoundingClientRect().bottom - mb.getBoundingClientRect().height + scrollY + padB);
      if (Math.abs(chrome - lastChrome) < 2) return;
      lastChrome = chrome; document.documentElement.style.setProperty('--map-chrome', chrome + 'px');
    };
    const fitSoon = () => { clearTimeout(fitT); fitT = setTimeout(fitMap, 120); };
    addEventListener('resize', fitSoon);
    if (window.visualViewport) visualViewport.addEventListener('resize', fitSoon);
    if (window.ResizeObserver) { const ro = new ResizeObserver(fitSoon); ro.observe(panel); const dh = document.querySelector('#v-map .dhead'); if (dh) ro.observe(dh); }
    cw.on && cw.on('view', fitSoon);
    requestAnimationFrame(fitMap); setTimeout(fitMap, 600);
    const inp = $('#mt-date'), selM = $('#mt-mon'), selY = $('#mt-yr'), cv = $('#mt-strip'), tip = $('#mt-tip'), selMet = $('#mt-metric');
    const clampIso = iso => iso < MIN ? MIN : iso > MAX ? MAX : iso;
    const go = iso => cw.map.setDate(clampIso(iso));
    inp.onchange = () => { if (inp.value) go(inp.value); };
    const monthGo = () => go(`${selY.value}-${String(selM.value).padStart(2, '0')}-01`);
    selM.onchange = monthGo; selY.onchange = monthGo;
    $('#mt-lbl').onchange = e => { showLabels = e.target.checked; localStorage.setItem('mt-labels', showLabels ? '1' : '0'); cw.map.redraw(); };
    panel.querySelector('.mt-presets').onclick = e => {
      const b = e.target.closest('.mt-pre'); if (!b) return;
      const P = PRESETS[+b.dataset.i], iso = P.iso, t = U.d2t(iso);
      const best = P.id ? EVM.find(o => o.e[0] === P.id) : bestNear(t, P.re);
      if (cw.map.isPlaying()) cw.map.pause();
      if (best) { cw.map.focus('event/' + best.e[0]); if (U.d2t(cw.map.getDate()) !== t) go(iso); } else go(iso);
    };

    // strip
    let bg = null, sw = 0, sh = 0, dpr = 1;
    const PAD = 14;
    const xOf = t => (t - T0) / (T1 - T0) * sw;
    const tOf = x => T0 + Math.max(0, Math.min(1, x / sw)) * (T1 - T0);
    function renderBg() {
      sw = cv.clientWidth; sh = cv.clientHeight; dpr = window.devicePixelRatio || 1; if (!sw) return;
      cv.width = Math.round(sw * dpr); cv.height = Math.round(sh * dpr);
      bg = document.createElement('canvas'); bg.width = cv.width; bg.height = cv.height;
      const g = bg.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const C = cw.theme.colors(), arr = selMet.value === 'n' ? wkN : wkLoss;
      let mx = 1; for (const v of arr) if (v > mx) mx = v;
      const ch = sh - PAD - 2, y = v => sh - PAD - Math.sqrt(v / mx) * ch;
      g.beginPath(); g.moveTo(0, sh - PAD);
      for (let i = 0; i < NW; i++) { const x = xOf(T0 + i * 7 + 3.5); g.lineTo(x, y(arr[i])); }
      g.lineTo(sw, sh - PAD); g.closePath();
      g.globalAlpha = 0.35; g.fillStyle = selMet.value === 'n' ? C.cat[0] : C.r; g.fill();
      g.globalAlpha = 0.9; g.lineWidth = 1; g.strokeStyle = selMet.value === 'n' ? C.cat[0] : C.r; g.stroke();
      // shading before Fort Sumter, when the data has it inside the window
      if (SUMTER) { g.globalAlpha = 0.12; g.fillStyle = C.mute; g.fillRect(0, 0, xOf(U.d2t(SUMTER)), sh - PAD); }
      g.globalAlpha = 1; g.fillStyle = C.mute; g.font = '600 10px -apple-system,system-ui,sans-serif'; g.textBaseline = 'bottom';
      if (years.length > 1 && T1 - T0 > 548) { for (const yr of years) { const t = U.d2t(yr + '-01-01'), x = xOf(Math.max(T0, t)); g.fillRect(x, sh - PAD, 1, 4); if (t >= T0 || xOf(U.d2t((yr + 1) + '-01-01')) > 40) g.fillText(String(yr), x + 3, sh); } }
      else { let first = true; for (let k = 0; k < 12 * years.length; k++) { const y = Y0 + Math.floor(k / 12), m = k % 12, t = U.d2t(`${y}-${String(m + 1).padStart(2, '0')}-01`); if (t < T0 || t > T1) continue; const x = xOf(t); g.fillRect(x, sh - PAD, 1, 4); g.fillText(m === 0 || first ? (m === 0 ? String(y) : MON[m] + ' ' + y) : MON[m], x + 3, sh); first = false; } }
      g.fillStyle = C.ink; g.globalAlpha = 0.6;
      for (const p of PRESETS) { const x = xOf(U.d2t(p.iso)); g.fillRect(x - 0.5, sh - PAD - 3, 1, 3); }
      g.globalAlpha = 1;
      drawCursor();
    }
    function drawCursor() {
      if (!bg) return; const c = cv.getContext('2d');
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height); c.drawImage(bg, 0, 0);
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      const C = cw.theme.colors(), x = xOf(cw.map.getTime());
      c.fillStyle = C.hl; c.globalAlpha = 0.25; c.fillRect(x - xOf(T0 + 7) / 2 + xOf(T0) / 2 - 2, 0, Math.max(4, xOf(T0 + 7) - xOf(T0)), sh - PAD);
      c.globalAlpha = 1; c.fillStyle = C.ink; c.fillRect(x - 1, 0, 2, sh - PAD);
      c.beginPath(); c.moveTo(x - 5, 0); c.lineTo(x + 5, 0); c.lineTo(x, 6); c.closePath(); c.fill();
    }
    let drag = false;
    const evX = e => e.clientX - cv.getBoundingClientRect().left;
    const seek = e => { const iso = U.t2iso(Math.round(tOf(evX(e)))); go(iso); };
    cv.addEventListener('pointerdown', e => { drag = true; cv.setPointerCapture(e.pointerId); if (cw.map.isPlaying()) cw.map.pause(); seek(e); });
    cv.addEventListener('pointermove', e => {
      if (drag) seek(e);
      const t = tOf(evX(e)), w = Math.max(0, Math.min(NW - 1, Math.floor((t - T0) / 7)));
      tip.hidden = false; tip.style.left = Math.max(0, Math.min(sw - 170, evX(e) - 80)) + 'px';
      tip.textContent = `Week of ${U.dateShort(T0 + w * 7)}: ${wkN[w]} engagement${wkN[w] === 1 ? '' : 's'}${wkU[w] ? `, ${wkU[w].toLocaleString()} Union losses` : ''}${wkC[w] ? `, ${wkC[w].toLocaleString()} Confederate losses` : ''}`;
    });
    cv.addEventListener('pointerup', () => { drag = false; });
    cv.addEventListener('pointerleave', () => { tip.hidden = true; });
    cv.addEventListener('keydown', e => {
      const d = e.key === 'ArrowLeft' ? -7 : e.key === 'ArrowRight' ? 7 : e.key === 'PageUp' ? -30 : e.key === 'PageDown' ? 30 : 0;
      if (d) { e.preventDefault(); e.stopPropagation(); go(U.t2iso(Math.round(cw.map.getTime()) + d)); }
    });
    selMet.onchange = renderBg;
    new ResizeObserver(() => { if (cv.clientWidth !== sw) renderBg(); }).observe(cv);
    cw.on('theme', () => { cache.key = ''; renderBg(); });

    /* ---------------- (c) this week card ---------------- */
    const card = cw.ui.add('side-top', `<div class="panel mt-week"><h3>This week in the war</h3><div id="mt-wk"></div></div>`, { id: 'maptime-week' });
    const wkEl = card.querySelector('#mt-wk');
    const camps = cw.data.camps(), events = cw.data.events();
    const CT = camps.map(c => [U.d2t(c[4]), U.d2t(c[5])]);
    let lastWeek = null, citeTimer = 0;
    function weekCard(t) {
      const ws = Math.floor(t) - ((new Date(U.t2iso(Math.floor(t)) + 'T12:00:00Z').getUTCDay() + 6) % 7), we = ws + 6;
      if (ws === lastWeek) return; lastWeek = ws;
      const evs = [];
      let n = 0, lu = 0, lc = 0;
      for (const o of EVM) { if (o.s > we) break; if (o.end < ws) continue; n++; if (o.s >= ws) { lu += ul(o.e); lc += cl(o.e); } evs.push(o); }
      const lt = [lu ? `${lu.toLocaleString()} Union` : '', lc ? `${lc.toLocaleString()} Confederate` : ''].filter(Boolean).join(' and ');
      evs.sort((a, b) => (b.loss || 0) - (a.loss || 0) || b.e[12] - a.e[12] || b.size - a.size);
      const cs = [];
      camps.forEach((c, i) => { const [a, b] = CT[i]; if (a != null && b != null && a <= we && b >= ws && c[3] !== 'record') cs.push(i); });
      cs.sort((a, b) => (camps[b][9] || 0) - (camps[a][9] || 0));
      const top = evs.slice(0, 5);
      wkEl.innerHTML = `<p class="mt-wk-h">${U.dateShort(ws)} – ${U.dateShort(we)}</p>` +
        (n ? `<p class="fs-s">${n} engagement${n > 1 ? 's' : ''} under way${lt ? `; ${lt} losses in those that began this week` : ''}.</p>` : '<p class="fs-s">No engagements recorded on the map this week.</p>') +
        (top.length ? `<ol class="mt-top">${top.map(o => `<li><i class="mt-dot" style="--s:${(5 + 9 * Math.sqrt((o.loss || 0) / Math.max(1, top[0].loss || 1))).toFixed(1)}px" aria-hidden="true"></i>${U.link('event', o.e[0], o.e[1])} <span class="mt-mute">${U.range(o.e[3], o.e[4])}${U.lossTip && U.lossTip(o.e) ? ' · ' + esc(U.lossTip(o.e)) : ''}</span> <span class="mt-cite" data-ev="${esc(o.e[0])}"></span></li>`).join('')}</ol>` : '') +
        (cs.length ? `<p class="mt-sub">Campaigns active <span class="mt-n">${cs.length}</span></p><ul class="mt-camps">${cs.slice(0, 20).map(i => { const c = camps[i]; const rec = (c[11] || []).find(j => events[j] && events[j][14] === 3); return `<li>${U.link('campaign', c[0], c[1])} <span class="mt-mute">${U.range(c[4], c[5])}</span> <span class="mt-cite"${rec != null ? ` data-ev="${esc(events[rec][0])}"` : ''}></span></li>`; }).join('')}</ul>${Math.min(cs.length, 20) > 5 ? `<button type="button" class="mt-more" aria-expanded="false" data-l="Show ${Math.min(cs.length, 20) - 5} more">Show ${Math.min(cs.length, 20) - 5} more</button>` : ''}` : '');
      clearTimeout(citeTimer);
      citeTimer = setTimeout(loadCites, cw.map.isPlaying() ? 900 : 50);
    }
    function loadCites() {
      for (const s of wkEl.querySelectorAll('.mt-cite[data-ev]')) {
        const id = s.dataset.ev; s.removeAttribute('data-ev');
        cw.data.eventDetail(id).then(x => { if (x && x.src) { s.innerHTML = U.cite(x.src); s.title = s.textContent; } }).catch(() => {});
      }
    }


    /* ---------------- (d) map chrome (spec §6): top bar, on-map legend card, rail card ---------------- */
    const IC = {
      cal: '<path d="M2.5 4h11v9.5h-11zM2.5 7h11M5.5 2.5v3M10.5 2.5v3"/>',
      prev: '<path d="M10 3.5 5.5 8l4.5 4.5"/>', next: '<path d="M6 3.5 10.5 8 6 12.5"/>',
      play: '<path d="M5 3.2v9.6L12.8 8z" fill="currentColor"/>', pause: '<path d="M5 3.5v9M11 3.5v9" stroke-width="2.2"/>',
      filter: '<path d="M2 3.5h12M4.5 8h7M7 12.5h2"/>', legend: '<path d="M3 4h1M3 8h1M3 12h1M6.5 4H13M6.5 8H13M6.5 12H13"/>', help: '<circle cx="8" cy="8" r="6"/><path d="M6.3 6.2a1.8 1.8 0 1 1 2.4 1.7c-.5.2-.7.6-.7 1.1v.4M8 11.3v.2"/>',
      chev: '<path d="m4.5 6 3.5 3.5L11.5 6"/>', close: '<path d="m4 4 8 8M12 4l-8 8"/>'
    };
    const ic = (k, sz = 16) => `<svg class="mt-ic" viewBox="0 0 16 16" width="${sz}" height="${sz}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${IC[k]}</svg>`;
    const vmap = document.getElementById('v-map');
    const dhead = vmap && vmap.querySelector('.dhead'), ctl = dhead && dhead.querySelector('.ctl');
    const playB = document.getElementById('play'), speed = document.getElementById('speed');
    if (dhead && ctl && playB && !dhead.classList.contains('mt-bar')) {
      dhead.classList.add('mt-bar');
      // date + calendar picker
      const bd = document.getElementById('date');
      const calW = document.createElement('span'); calW.className = 'mt-calw';
      calW.innerHTML = `<button type="button" class="btn btn-icon btn-quiet mt-cal" aria-label="Pick a date" title="Pick a date">${ic('cal', 18)}</button><input type="date" class="mt-cal-in" min="${MIN}" max="${MAX}" tabindex="-1" aria-hidden="true">`;
      bd.after(calW);
      const calIn = calW.querySelector('.mt-cal-in');
      calW.querySelector('.mt-cal').onclick = () => { calIn.value = clampIso(cw.map.getDate()); try { calIn.showPicker(); } catch (e) { calIn.focus(); calIn.click(); } };
      calIn.onchange = () => { if (calIn.value) { if (cw.map.isPlaying()) cw.map.pause(); go(calIn.value); } };
      // transport
      const tr = document.createElement('div'); tr.className = 'mt-transport btn-group';
      tr.innerHTML = `<button type="button" class="btn btn-icon mt-step" data-d="-7" aria-label="Back one week" title="Back one week (←)">${ic('prev')}</button>`;
      const nx = document.createElement('button'); nx.type = 'button'; nx.className = 'btn btn-icon mt-step'; nx.dataset.d = '7'; nx.setAttribute('aria-label', 'Forward one week'); nx.title = 'Forward one week (→)'; nx.innerHTML = ic('next');
      ctl.prepend(tr); tr.appendChild(playB); tr.appendChild(nx);
      // the calendar is a date control: it leads the transport group, so nothing sits in the date's slot
      calW.querySelector('.mt-cal').classList.remove('btn-quiet'); tr.prepend(calW);
      // the date slot is as wide as the widest date it can show, so the controls never move during playback
      const sizeDate = () => {
        const pr = bd.cloneNode(false); pr.removeAttribute('id'); pr.setAttribute('aria-hidden', 'true');
        pr.style.cssText = 'position:absolute;visibility:hidden;left:-9999px;top:0;width:auto;max-width:none;flex:none;white-space:nowrap';
        dhead.appendChild(pr);
        let w = 0;
        for (const m of ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']) { pr.textContent = m + ' 30, 1864'; w = Math.max(w, pr.getBoundingClientRect().width); }
        pr.remove();
        if (w) dhead.style.setProperty('--mt-date-w', Math.ceil(w + 2) + 'px');
      };
      sizeDate(); addEventListener('resize', () => { clearTimeout(sizeDate.t); sizeDate.t = setTimeout(sizeDate, 100); });
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(sizeDate);
      // the caption is one line with an ellipsis inside the slot; the full text stays available as a tooltip
      const dn = document.getElementById('dnote');
      if (dn) { const tt = () => { dn.title = dn.textContent; }; tt(); new MutationObserver(tt).observe(dn, { childList: true, characterData: true, subtree: true }); }
      playB.classList.add('mt-play', 'btn-primary');
      playB.insertAdjacentHTML('afterbegin', `<span class="mt-pi" aria-hidden="true">${ic('play')}${ic('pause')}</span>`);
      // app.js rewrites the button's text on play/pause: keep the icon by restoring it
      const fixPlay = () => { if (!playB.querySelector('.mt-pi')) { const t = playB.textContent; playB.innerHTML = `<span class="mt-pi" aria-hidden="true">${ic('play')}${ic('pause')}</span><span class="mt-pl">${t}</span>`; } };
      new MutationObserver(fixPlay).observe(playB, { childList: true });
      const t0 = playB.lastChild; if (t0 && t0.nodeType === 3) { const sp = document.createElement('span'); sp.className = 'mt-pl'; sp.textContent = t0.nodeValue; t0.replaceWith(sp); }
      tr.addEventListener('click', e => { const b = e.target.closest('.mt-step'); if (!b) return; if (cw.map.isPlaying()) cw.map.pause(); go(U.t2iso(Math.round(cw.map.getTime()) + +b.dataset.d)); });
      // speed as a segmented control (the select stays for the router)
      if (speed) {
        const seg = document.createElement('div'); seg.className = 'seg-pill mt-speed'; seg.setAttribute('role', 'group'); seg.setAttribute('aria-label', 'Playback speed');
        const LBL = { 1: '1d', 3: '3d', 7: '1w', 30: '1m', 90: '3m' };
        // 3 months/sec (90 days, matching 1m = 30): added here so body.html stays untouched. If the router already
        // created a generic "90 days/sec" option from a shared URL, reuse it and give it the proper name.
        let o90 = [...speed.options].find(o => o.value === '90');
        if (!o90) { o90 = document.createElement('option'); o90.value = '90'; const o30 = [...speed.options].find(o => o.value === '30'); if (o30) o30.after(o90); else speed.appendChild(o90); }
        o90.textContent = '3 months/sec';
        seg.innerHTML = [...speed.options].map(o => `<button type="button" data-v="${o.value}" title="${esc(o.textContent)}" aria-pressed="${o.value === speed.value}">${LBL[o.value] || esc(o.textContent)}</button>`).join('');
        seg.onclick = e => { const b = e.target.closest('button'); if (!b) return; speed.value = b.dataset.v; speed.dispatchEvent(new Event('change', { bubbles: true })); syncSpeed(); };
        const syncSpeed = () => seg.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === speed.value));
        speed.addEventListener('change', syncSpeed); speed.classList.add("mt-hidden"); speed.style.display = "none";
        tr.after(seg);
        cw.route && cw.route.on && cw.route.on('map', syncSpeed);
      }
      // filters: equal-width selects, a sheet on phones
      const fl = document.createElement('div'); fl.className = 'mt-filters';
      ['zoom', 'chap', 'campsel'].forEach(i => { const el = document.getElementById(i); if (el) { el.classList.add('mt-sel'); fl.appendChild(el); } });
      const slot = ctl.querySelector('.cw-slot'); if (slot) fl.prepend(slot);
      ctl.appendChild(fl);
      // tablets and desktops: the filters scope the map, so they float on it (top trailing corner, opposite the
      // Follow field) as one group of pop-up buttons; phones keep the toolbar button that opens them as a sheet
      const mbx = document.getElementById('mapbox'), wide = matchMedia('(min-width:768px)');
      const placeFilters = () => {
        if (wide.matches && mbx) { if (fl.parentElement !== mbx) { fl.classList.remove('on'); fl.classList.add('mt-mapf'); mbx.appendChild(fl); } }
        else if (fl.parentElement !== ctl) { fl.classList.remove('mt-mapf'); ctl.insertBefore(fl, fb); }
        cache.key = ''; cw.map.redraw && cw.map.redraw();
      };
      if (mbx) ['pointerdown', 'wheel', 'dblclick'].forEach(t => fl.addEventListener(t, e => { if (fl.classList.contains('mt-mapf')) e.stopPropagation(); }, { passive: true }));
      const fb = document.createElement('button'); fb.type = 'button'; fb.className = 'btn mt-fbtn'; fb.setAttribute('aria-expanded', 'false'); fb.innerHTML = `${ic('filter')}<span>Filters</span>`;
      ctl.appendChild(fb);
      fl.insertAdjacentHTML('afterbegin', `<div class="mt-fhead"><b>Map filters</b><button type="button" class="btn btn-icon btn-quiet mt-fx" aria-label="Close filters">${ic('close')}</button></div>`);
      const fOpen = on => { fl.classList.toggle('on', on); fb.setAttribute('aria-expanded', on); document.body.classList.toggle('mt-sheet-on', on); };
      fb.onclick = () => fOpen(!fl.classList.contains('on'));
      fl.querySelector('.mt-fx').onclick = () => fOpen(false);
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && fl.classList.contains('on')) fOpen(false); });
      // size each floating select to its current label (not its longest option), in every browser: field-sizing
      // is not available everywhere, and without it a select is as wide as its longest campaign name
      const fsel = [...fl.querySelectorAll('select.mt-sel')], mcv = document.createElement('canvas').getContext('2d');
      const sizeSel = () => {
        for (const s of fsel) {
          if (!fl.classList.contains('mt-mapf')) { s.style.width = ''; continue; }
          const cs = getComputedStyle(s), o = s.options[s.selectedIndex];
          mcv.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
          const w = Math.ceil(mcv.measureText(o ? o.text : '').width + parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight) + 2);
          s.style.width = w + 'px';
        }
      };
      fsel.forEach(s => s.addEventListener('change', () => requestAnimationFrame(sizeSel)));
      cw.route && cw.route.on && cw.route.on('map', () => requestAnimationFrame(sizeSel));
      const placeAndSize = () => { placeFilters(); sizeSel(); };
      placeAndSize(); wide.addEventListener('change', placeAndSize);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(sizeSel);
      // the app sets the selects' values itself (URL, campaign picks): resize when an option is (de)selected
      new MutationObserver(() => requestAnimationFrame(sizeSel)).observe(fl, { subtree: true, attributes: true, attributeFilter: ['selected'], childList: true });
      setTimeout(sizeSel, 800);
      // the app also changes values in code (e.g. "Custom view" after a pan), which fires no event: check cheaply
      let selKey = '';
      setInterval(() => { if (!fl.classList.contains('mt-mapf') || !fl.offsetParent) return; const k = fsel.map(x => x.selectedIndex).join(','); if (k !== selKey) { selKey = k; sizeSel(); } }, 400);
    }
    // on-map collapsible legend card
    const mapbox = document.getElementById('mapbox');
    if (mapbox && !mapbox.querySelector('.mt-legend')) {
      const lg = document.createElement('section'); lg.className = 'mt-legend'; lg.setAttribute('aria-label', 'Map legend');
      const open0 = localStorage.getItem('mt-legend') != null ? localStorage.getItem('mt-legend') === '1' : matchMedia('(min-width:1280px) and (min-height:760px)').matches;
      lg.innerHTML = `<div class="mt-lg-h"><button type="button" class="mt-lg-t" aria-expanded="${open0}">${ic('legend')}<span>Legend</span>${ic('chev')}</button></div><div class="mt-lg-b"></div>`;
      lg.classList.toggle('open', open0);
      const body = lg.querySelector('.mt-lg-b');
      const mapcol = mapbox.parentElement;
      const keys = [...mapcol.querySelectorAll(':scope > .keys')];
      const mv = document.getElementById('mvkey');
      const notes = [...mapcol.querySelectorAll(':scope > p.note')];
      keys.filter(k => k !== mv).forEach(k => body.appendChild(k));
      const lblChk = panel.querySelector('.mt-chk'); if (lblChk) { const k = body.querySelector('.keys.mt') || body.lastElementChild; if (k) k.appendChild(lblChk); }
      if (mv) body.appendChild(mv);
      // section labels, and the map notes as a quiet footnote at the end (not an overlay over the list)
      const ks = [...body.querySelectorAll(':scope > .keys')];
      if (ks[0]) ks[0].insertAdjacentHTML('beforebegin', '<h4 class="mt-lg-sec">Show</h4>');
      const lay = body.querySelector(':scope > .keys.mt'); if (lay) lay.insertAdjacentHTML('beforebegin', '<h4 class="mt-lg-sec">Layers</h4>');
      body.insertAdjacentHTML('beforeend', '<div class="mt-lg-foot">' + notes.map(n => `<p>${n.innerHTML}</p>`).join('') + '<p>Battle labels appear after a battle ends; campaign areas are shaded while a campaign is under way.</p></div>');
      notes.forEach(n => n.remove());
      mapbox.appendChild(lg);
      lg.querySelector('.mt-lg-t').onclick = e => { const on = !lg.classList.contains('open'); lg.classList.toggle('open', on); e.currentTarget.setAttribute('aria-expanded', on); localStorage.setItem('mt-legend', on ? '1' : '0'); };
      // keep map clicks from passing through
      ['pointerdown', 'wheel', 'dblclick'].forEach(t => lg.addEventListener(t, e => e.stopPropagation(), { passive: true }));
    }
    // the redundant date/month/year row of the navigator gives way to the calendar in the top bar
    panel.classList.add('mt-compact');
    const pre = panel.querySelector('.mt-presets'); if (pre) { pre.insertAdjacentHTML('afterbegin', `<b class="mt-title"${PRESETS.length ? '' : ' hidden'}>${PRESETS.some(p => p.id) ? 'Key dates' : 'Famous dates'}</b>`); const met = panel.querySelector('.mt-metric'); if (met) pre.appendChild(met); }
    // rail card: "+N more" for campaigns
    wkEl.addEventListener('click', e => { const b = e.target.closest('.mt-more'); if (!b) return; const ul = b.previousElementSibling; const on = !ul.classList.contains('all'); ul.classList.toggle('all', on); b.textContent = on ? 'Show fewer' : b.dataset.l; b.setAttribute('aria-expanded', on); });

    /* ---------------- sync ---------------- */
    function sync(iso) {
      if (document.activeElement !== inp) inp.value = clampIso(iso);
      const [y, m] = iso.split('-');
      if (document.activeElement !== selY) selY.value = String(Math.max(Y0, Math.min(Y1, +y)));
      if (document.activeElement !== selM) selM.value = String(+m);
      drawCursor();
      weekCard(U.d2t(iso));
    }
    cw.map.onDateChange(sync);
    cw.on('play', p => { if (!p) loadCites(); });
    renderBg();
    sync(cw.map.getDate());
    CW.maptime = { layout: () => cache, labels: () => LBL };
  });
})();
