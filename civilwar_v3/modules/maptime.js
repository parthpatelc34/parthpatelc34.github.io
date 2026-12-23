/* maptime: (a) tiered battle labels on the map, (b) date navigator (intensity strip, date picker, presets), (c) "This week in the war" card. */
(() => {
  const PRESETS = [
    ['Fort Sumter', '1861-04-12', /sumter/i], ['Bull Run', '1861-07-21', /bull run/i], ['Shiloh', '1862-04-06', /shiloh/i],
    ['Antietam', '1862-09-17', /antietam/i], ['Gettysburg', '1863-07-01', /gettysburg/i], ['Vicksburg', '1863-07-04', /vicksburg/i],
    ['Chickamauga', '1863-09-19', /chickamauga/i], ['Atlanta', '1864-07-22', /atlanta/i], ['Appomattox', '1865-04-09', /appomattox/i]];
  const MIN = '1861-04-12', MAX = '1865-06-30';
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  CW.onReady(cw => {
    const U = cw.util, esc = U.esc;
    const EVM = cw.data.mapEvents();

    /* ---------------- (a) battle labels ---------------- */
    let LBL = [];
    fetch('x/labels.json').then(r => r.json()).then(j => {
      const c = j.cols, ix = n => c.indexOf(n);
      const I = { id: ix('event_id'), l: ix('label'), n: ix('name'), lon: ix('lon'), lat: ix('lat'), d0: ix('d0'), d1: ix('d1'), tier: ix('tier'), ua: ix('union_aggregate'), nu: ix('n_units'), src: ix('src') };
      LBL = j.rows.map(r => {
        const o = { id: r[I.id], text: r[I.l], name: r[I.n], lon: r[I.lon], lat: r[I.lat], d0: r[I.d0], d1: r[I.d1] || r[I.d0], tier: r[I.tier] || 3, ua: r[I.ua] || 0, nu: r[I.nu] || 0, src: r[I.src] || '' };
        o.t0 = U.d2t(o.d0); o.t1 = U.d2t(o.d1) ?? o.t0;
        const html = `<b>${esc(o.name)}</b><br>${U.range(o.d0, o.d1)}${o.ua ? ` · ${o.ua.toLocaleString()} Union losses` : ''}${o.nu ? ` · ${o.nu} units` : ''}<br><span class="mt-cite">${U.cite(o.src)}</span>`;
        o.hit = { box: null, html, onClick: () => cw.openDetail('event', o.id) };
        return o;
      }).filter(o => o.t0 != null && o.lon != null).sort((a, b) => a.tier - b.tier || b.ua - a.ua);
      cw.map.redraw();
    }).catch(e => console.warn('maptime: labels.json', e));

    const FONT = ['', '700 13px "Libre Franklin",sans-serif', '700 12px "Libre Franklin",sans-serif', '600 11px "Libre Franklin",sans-serif'];
    const FS = [0, 13, 12, 11];
    const mctx = document.createElement('canvas').getContext('2d');
    const widths = new Map();
    const textW = (s, tier) => { const k = tier + s; let w = widths.get(k); if (w == null) { mctx.font = FONT[tier]; w = mctx.measureText(s).width; widths.set(k, w); } return w; };
    let cache = { key: '', items: [] };

    function layout(tf, tierMax, bucket) {
      const key = tf.k.toFixed(4) + ',' + tf.x0.toFixed(2) + ',' + tf.y0.toFixed(2) + ',' + tf.width + ',' + tierMax + ',' + bucket + ',' + LBL.length;
      if (cache.key === key) return cache.items;
      const lim = (bucket + 1) * 7, boxes = [], items = [];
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
    const wkLoss = new Float64Array(NW), wkN = new Float64Array(NW);
    for (const o of EVM) { const w = Math.floor((o.s - T0) / 7); if (w >= 0 && w < NW) { wkLoss[w] += o.loss || 0; wkN[w]++; } }
    const years = [];
    for (let y = 1861; y <= 1865; y++) years.push(y);
    const panel = cw.ui.add('map-below', `<div class="mt-nav">
      <div class="mt-row">
        <b class="mt-title">Jump to</b>
        <input type="date" id="mt-date" min="${MIN}" max="${MAX}" aria-label="Pick a date">
        <select id="mt-mon" aria-label="Month">${MON.map((m, i) => `<option value="${i + 1}">${m}</option>`).join('')}</select>
        <select id="mt-yr" aria-label="Year">${years.map(y => `<option>${y}</option>`).join('')}</select>
        <label class="mt-chk"><input type="checkbox" id="mt-lbl"${showLabels ? ' checked' : ''}> battle names</label>
        <span class="mt-metric">Strip: <select id="mt-metric" aria-label="Strip shows"><option value="loss">Union losses / week</option><option value="n">engagements / week</option></select></span>
      </div>
      <div class="mt-presets">${PRESETS.map((p, i) => `<button class="mt-pre" data-i="${i}" title="${U.fmt(p[1])}">${p[0]}</button>`).join('')}</div>
      <div class="mt-strip-wrap"><canvas id="mt-strip" tabindex="0" role="slider" aria-label="War intensity by week; click or drag to move to a date"></canvas><div class="mt-tip" id="mt-tip" hidden></div></div>
      <p class="note fs-s mt-note">Strip: Union losses (or engagements) per week, from the engagements on the map (Dyer Pt. II–III). Square-root scale.</p>
    </div>`, { id: 'maptime-nav' });
    const $ = s => panel.querySelector(s);
    const inp = $('#mt-date'), selM = $('#mt-mon'), selY = $('#mt-yr'), cv = $('#mt-strip'), tip = $('#mt-tip'), selMet = $('#mt-metric');
    const clampIso = iso => iso < MIN ? MIN : iso > MAX ? MAX : iso;
    const go = iso => cw.map.setDate(clampIso(iso));
    inp.onchange = () => { if (inp.value) go(inp.value); };
    const monthGo = () => go(`${selY.value}-${String(selM.value).padStart(2, '0')}-01`);
    selM.onchange = monthGo; selY.onchange = monthGo;
    $('#mt-lbl').onchange = e => { showLabels = e.target.checked; localStorage.setItem('mt-labels', showLabels ? '1' : '0'); cw.map.redraw(); };
    panel.querySelector('.mt-presets').onclick = e => {
      const b = e.target.closest('.mt-pre'); if (!b) return;
      const [, iso, re] = PRESETS[+b.dataset.i], t = U.d2t(iso);
      let best = null;
      for (const o of EVM) { if (Math.abs(o.s - t) > 20 || !re.test(o.e[1])) continue; if (!best || (o.loss || 0) + o.e[12] * 10 > (best.loss || 0) + best.e[12] * 10) best = o; }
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
      // out-of-range shading (before Fort Sumter)
      g.globalAlpha = 0.12; g.fillStyle = C.mute; g.fillRect(0, 0, xOf(U.d2t(MIN)), sh - PAD);
      g.globalAlpha = 1; g.fillStyle = C.mute; g.font = '600 10px "Libre Franklin",sans-serif'; g.textBaseline = 'bottom';
      for (let yr = 1861; yr <= 1865; yr++) { const x = xOf(U.d2t(yr + '-01-01')); g.fillRect(x, sh - PAD, 1, 4); g.fillText(String(yr), x + 3, sh); }
      g.fillStyle = C.ink; g.globalAlpha = 0.6;
      for (const p of PRESETS) { const x = xOf(U.d2t(p[1])); g.fillRect(x - 0.5, sh - PAD - 3, 1, 3); }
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
      tip.textContent = `Week of ${U.dateShort(T0 + w * 7)}: ${wkN[w]} engagements, ${wkLoss[w].toLocaleString()} Union losses`;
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
      let n = 0, loss = 0;
      for (const o of EVM) { if (o.s > we) break; if (o.end < ws) continue; n++; if (o.s >= ws) loss += o.loss || 0; evs.push(o); }
      evs.sort((a, b) => (b.loss || 0) - (a.loss || 0) || b.e[12] - a.e[12] || b.size - a.size);
      const cs = [];
      camps.forEach((c, i) => { const [a, b] = CT[i]; if (a != null && b != null && a <= we && b >= ws && c[3] !== 'record') cs.push(i); });
      cs.sort((a, b) => (camps[b][9] || 0) - (camps[a][9] || 0));
      const top = evs.slice(0, 5);
      wkEl.innerHTML = `<p class="mt-wk-h">${U.dateShort(ws)} – ${U.dateShort(we)}</p>` +
        (n ? `<p class="fs-s">${n} engagement${n > 1 ? 's' : ''} under way${loss ? `; ${loss.toLocaleString()} Union losses in those that began this week` : ''}.</p>` : '<p class="fs-s">No engagements recorded on the map this week.</p>') +
        (top.length ? `<ol class="mt-top">${top.map(o => `<li>${U.link('event', o.e[0], o.e[1])} <span class="mt-mute">${U.range(o.e[3], o.e[4])}${o.loss ? ' · ' + o.loss.toLocaleString() + ' losses' : ''}</span> <span class="mt-cite" data-ev="${esc(o.e[0])}"></span></li>`).join('')}</ol>` : '') +
        (cs.length ? `<p class="mt-sub">Campaigns active</p><ul class="mt-camps">${cs.slice(0, 12).map(i => { const c = camps[i]; const rec = (c[11] || []).find(j => events[j] && events[j][14] === 3); return `<li>${U.link('campaign', c[0], c[1])} <span class="mt-mute">${U.range(c[4], c[5])}</span> <span class="mt-cite"${rec != null ? ` data-ev="${esc(events[rec][0])}"` : ''}></span></li>`; }).join('')}${cs.length > 12 ? `<li class="mt-mute">and ${cs.length - 12} more</li>` : ''}</ul>` : '');
      clearTimeout(citeTimer);
      citeTimer = setTimeout(loadCites, cw.map.isPlaying() ? 900 : 50);
    }
    function loadCites() {
      for (const s of wkEl.querySelectorAll('.mt-cite[data-ev]')) {
        const id = s.dataset.ev; s.removeAttribute('data-ev');
        cw.data.eventDetail(id).then(x => { if (x && x.src) { s.innerHTML = U.cite(x.src); s.title = s.textContent; } }).catch(() => {});
      }
    }

    /* ---------------- sync ---------------- */
    function sync(iso) {
      if (document.activeElement !== inp) inp.value = clampIso(iso);
      const [y, m] = iso.split('-');
      if (document.activeElement !== selY) selY.value = String(Math.max(1861, Math.min(1865, +y)));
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
