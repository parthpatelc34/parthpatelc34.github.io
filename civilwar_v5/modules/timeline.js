/* timeline.js: #timeline view. Full-width weekly histogram of the fighting (battles,
   skirmishes, expeditions stacked) and a week-by-week chronicle for the chosen year. */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => Number(n || 0).toLocaleString();
  /* weeks run Monday–Sunday from the Monday on or before the start of the data window (CW.util.window) to its end */
  let W0 = Date.UTC(1860, 11, 31), WN = 0, YEARS = [];
  const GL = ['Battles & engagements', 'Skirmishes & affairs', 'Expeditions & raids'];
  let el = null, weeks = null, year = 0, built = false;
  function setWindow() {
    const W = CW.util.window ? CW.util.window() : { start: '1861-01-01', end: '1865-12-31' };
    const a = Date.UTC(+W.start.slice(0, 4), +W.start.slice(5, 7) - 1, +W.start.slice(8, 10) || 1), b = Date.UTC(+W.end.slice(0, 4), +W.end.slice(5, 7) - 1, +W.end.slice(8, 10) || 28);
    W0 = a - ((new Date(a).getUTCDay() + 6) % 7) * 864e5; WN = Math.max(0, Math.floor((b - W0) / 864e5 / 7));
    YEARS = []; for (let y = new Date(a).getUTCFullYear(); y <= new Date(b).getUTCFullYear(); y++) YEARS.push(y);
  }

  function bin() {
    const ev = CW.data.events(), byW = new Map();
    const group = e => e[14] === 1 ? 2 : (/skirmish|affair/i.test(e[2] || '') ? 1 : 0);
    ev.forEach((e, i) => {
      if ((e[14] !== 0 && e[14] !== 1) || !e[3] || e[3].length < 10) return;
      const t = Date.UTC(+e[3].slice(0, 4), +e[3].slice(5, 7) - 1, +e[3].slice(8, 10)); const w = Math.floor((t - W0) / 864e5 / 7);
      if (w < 0) return;
      let b = byW.get(w); if (!b) byW.set(w, b = { w, n: [0, 0, 0], ev: [] });
      const g = group(e); b.n[g]++; if (g !== 1 || (e[12] || 0) > 3) b.ev.push(i);
    });
    const out = []; for (let w = 0; w <= WN; w++) out.push(byW.get(w) || { w, n: [0, 0, 0], ev: [] });
    return out;
  }
  const wDate = w => new Date(W0 + w * 7 * 864e5);
  const wYear = w => Math.max(YEARS[0] || 0, wDate(w).getUTCFullYear());
  const iso = d => d.toISOString().slice(0, 10);
  const wLabel = w => { const a = wDate(w), b = new Date(a.getTime() + 6 * 864e5); const m = { month: 'short', day: 'numeric', timeZone: 'UTC' };
    return `${a.toLocaleDateString('en-US', m)} – ${b.toLocaleDateString('en-US', a.getUTCMonth() === b.getUTCMonth() ? { day: 'numeric', timeZone: 'UTC' } : m)}`; };
  const score = e => (e[12] || 0) * 20 + ((CW.util.unionLoss && CW.util.unionLoss(e)) || e[10] || 0) + ((CW.util.confedLoss && CW.util.confedLoss(e)) || 0);

  function hist() {
    const max = Math.max(...weeks.map(b => b.n[0] + b.n[1] + b.n[2]), 1), n = weeks.length, H = 120, bw = 1000 / n;
    let bars = '';
    weeks.forEach((b, j) => { let y = H; const x = (j * bw).toFixed(2), w = Math.max(bw - 0.6, 0.6).toFixed(2);
      [0, 1, 2].forEach(g => { if (!b.n[g]) return; const h = b.n[g] / max * (H - 8); y -= h; bars += `<rect class="tl-b tl-g${g}" x="${x}" y="${y.toFixed(2)}" width="${w}" height="${h.toFixed(2)}"/>`; }); });
    const yrs = YEARS.map(Y => { const j = weeks.findIndex(b => wYear(b.w) === Y); return j <= 0 ? '' : `<line class="tl-yl" x1="${(j * bw).toFixed(1)}" x2="${(j * bw).toFixed(1)}" y1="0" y2="${H}"/>`; }).join('');
    const yj = YEARS.map(Y => weeks.findIndex(b => wYear(b.w) === Y));
    const ylab = YEARS.map((Y, k) => { const j = yj[k], nx = yj.slice(k + 1).find(x => x >= 0); return j < 0 || (nx != null && (nx - j) / n < 0.045) ? '' : `<span class="tl-yt" style="left:${(j / n * 100).toFixed(2)}%">${Y}</span>`; }).join('');
    return `<div class="tl-hw"><svg class="tl-h" viewBox="0 0 1000 ${H}" preserveAspectRatio="none" role="img" aria-label="Engagements per week, ${YEARS[0]} to ${YEARS[YEARS.length - 1]}">${yrs}${bars}<rect class="tl-sel" x="0" y="0" width="${bw.toFixed(2)}" height="${H}" visibility="hidden"/></svg>${ylab}<div class="tl-tip" hidden></div></div>`;
  }

  const CHEV = '<svg class="tl-chev" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5 10.5 8 6 12.5"/></svg>';
  const evItem = (ev, i) => { const e = ev[i], l = CW.util.lossTip ? CW.util.lossTip(e) : '';
    return `<li><a href="#event/${encodeURIComponent(e[0])}?tab=timeline">${esc(e[1])}</a><span class="tl-m">${esc(CW.util.fmt(e[3]).replace(/, \d{4}$/, ''))}${e[5] ? ' · ' + esc(e[5]) : ''}${l ? ' · ' + esc(l) : ''}</span></li>`; };
  const ranked = b => { const ev = CW.data.events(); return b.ev.slice().sort((a, c) => score(ev[c]) - score(ev[a])); };
  // the rest of a week, shown in place: the listed events first, then a count of the minor skirmishes not listed
  function expand(w) {
    const b = weeks.find(x => x.w === w), row = el.querySelector('#tl-w' + w); if (!b || !row) return;
    const ev = CW.data.events(), all = ranked(b), tot = b.n[0] + b.n[1] + b.n[2], rest = tot - all.length;
    const ul = row.querySelector('.tl-ev');
    ul.innerHTML = all.map(i => evItem(ev, i)).join('') + (rest > 0 ? `<li class="tl-rest">Plus ${nf(rest)} minor ${rest === 1 ? 'skirmish' : 'skirmishes'}</li>` : '');
    const first = ul.querySelectorAll('li a')[5]; if (first) first.focus({ preventScroll: true });
  }
  function list() {
    const rows = weeks.filter(b => wYear(b.w) === year);
    const ev = CW.data.events(); let lastM = -1;
    const ymax = Math.max(1, ...rows.map(b => b.n[0] + b.n[1] + b.n[2]));
    return rows.map(b => {
      const d = wDate(b.w), m = d.getUTCMonth(), tot = b.n[0] + b.n[1] + b.n[2];
      const head = m !== lastM ? `<h3 class="tl-mh">${d.toLocaleDateString('en-US', { month: 'long', year: 'numeric', timeZone: 'UTC' })}</h3>` : ''; lastM = m;
      const top = ranked(b).slice(0, 5);
      return `${head}<div class="tl-w${tot ? '' : ' tl-quiet'}" id="tl-w${b.w}" data-w="${b.w}">
        <div class="tl-wd"><b>${esc(wLabel(b.w))}</b><span class="tl-wn">${tot ? `${nf(tot)} ${tot === 1 ? 'event' : 'events'}` : 'Quiet'}</span><span class="tl-spark" aria-hidden="true" style="--tl-f:${(tot / ymax).toFixed(3)}">${[0, 1, 2].map(g => b.n[g] ? `<i class="tl-g${g}" style="flex-grow:${b.n[g]}"></i>` : '').join('')}</span></div>
        <ul class="tl-ev">${top.map(i => evItem(ev, i)).join('')}${b.ev.length > 5 ? `<li class="tl-more"><button type="button" class="tl-morebtn" data-more="${b.w}" aria-label="Show ${nf(tot - top.length)} more events in the week of ${esc(wLabel(b.w))}">Show ${nf(tot - top.length)} more</button></li>` : ''}</ul>
        ${tot ? `<a class="tl-map" href="${CW.route.href('map', { date: iso(d) })}" title="Open the map at this week">Map${CHEV}</a>` : ''}
      </div>`;
    }).join('');
  }

  function render() {
    el.innerHTML = `<div class="tl">
      <div class="tl-top"><div><h1 class="tl-h1">Timeline</h1><p class="meta">Every week of ${YEARS.length > 1 ? `${YEARS[0]}–${YEARS[YEARS.length - 1]}` : YEARS[0]} in the records read so far: what was fought, where${CW.util.hasLosses && !CW.util.hasLosses() ? '' : ', and at what cost'}. Pick a bar${YEARS.length > 1 ? ' or a year' : ''}.</p></div>
        <div class="tl-key">${GL.map((l, g) => `<span><i class="tl-g${g}"></i>${l}</span>`).join('')}</div></div>
      ${hist()}
      <div class="seg tl-years" role="tablist" aria-label="Year">${YEARS.map(Y => `<button type="button" role="tab" data-y="${Y}" aria-selected="${Y === year}">${Y}</button>`).join('')}</div>
      <div class="tl-list"></div></div>`;
    paintList();
    const svg = el.querySelector('.tl-h'), tip = el.querySelector('.tl-tip'), sel = el.querySelector('.tl-sel');
    const at = e => { const r = svg.getBoundingClientRect(); const j = Math.max(0, Math.min(weeks.length - 1, Math.floor((e.clientX - r.left) / r.width * weeks.length))); return { j, b: weeks[j], r }; };
    svg.addEventListener('pointermove', e => { const { j, b, r } = at(e); const bw = 1000 / weeks.length;
      sel.setAttribute('x', (j * bw).toFixed(2)); sel.setAttribute('visibility', 'visible');
      tip.hidden = false; tip.innerHTML = `<b>${esc(wLabel(b.w))}, ${wDate(b.w).getUTCFullYear()}</b>${GL.map((l, g) => b.n[g] ? `<span><i class="tl-g${g}"></i>${nf(b.n[g])} ${esc(l.toLowerCase())}</span>` : '').join('') || '<span>Quiet week</span>'}`;
      const x = e.clientX - r.left; tip.style.transform = `translateX(${Math.round(Math.min(Math.max(x - 90, 0), r.width - 190))}px)`; });
    svg.addEventListener('pointerleave', () => { tip.hidden = true; sel.setAttribute('visibility', 'hidden'); });
    svg.addEventListener('click', e => { const { b } = at(e); jump(b.w); });
    el.querySelector('.tl-list').addEventListener('click', e => { const b = e.target.closest('[data-more]'); if (b) expand(+b.dataset.more); });
    el.querySelector('.tl-years').addEventListener('click', e => { const b = e.target.closest('button[data-y]'); if (!b) return; setYear(+b.dataset.y); el.querySelector('.tl-list').scrollIntoView({ block: 'start', behavior: 'smooth' }); });
  }
  function setYear(Y) { if (Y === year) return; year = Y; el.querySelectorAll('.tl-years button').forEach(b => b.setAttribute('aria-selected', String(+b.dataset.y === Y))); paintList(); try { CW.route.set({ year: Y }); } catch (e) {} }
  function paintList() { el.querySelector('.tl-list').innerHTML = list(); }
  function jump(w) {
    const Y = wYear(w); setYear(Y);
    const row = el.querySelector('#tl-w' + w); if (!row) return;
    el.querySelectorAll('.tl-w.on').forEach(r => r.classList.remove('on')); row.classList.add('on');
    row.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  function show() {
    el = document.getElementById('v-timeline'); if (!el) return;
    CW.onReady(() => {
      const qy = +(CW.route.get && CW.route.get('year')); if (built && YEARS.includes(qy)) year = qy;
      if (!built) { setWindow(); weeks = bin(); if (!YEARS.includes(year)) { const f = weeks.find(b => b.n[0] + b.n[1] + b.n[2]); year = f ? wYear(f.w) : YEARS[0]; } if (YEARS.includes(qy)) year = qy; built = true; render(); }
      else if (qy && YEARS.includes(qy)) setYear(qy);
    });
  }
  CW.on('tab', v => { if (v === 'timeline') show(); });
  CW.onReady(() => { if (CW.currentTab() === 'timeline') show(); });
})();
