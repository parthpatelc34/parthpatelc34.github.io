/* timeline.js: #timeline view. Full-width weekly histogram of the engagements (battles and sieges,
   skirmishes and raids, captures and bombardments, naval actions stacked) and a week-by-week chronicle for the chosen year. */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => Number(n || 0).toLocaleString();
  const W0 = Date.UTC(1775, 0, 2); // a Monday: weeks run Monday–Sunday
  const YEARS = [1775, 1776, 1777, 1778, 1779, 1780, 1781, 1782, 1783];
  const GL = ['Battles & sieges', 'Skirmishes & raids', 'Captures & bombardments', 'Naval actions'];
  const NG = [0, 1, 2, 3];
  let el = null, weeks = null, year = 1775, built = false;

  function bin() {
    const ev = CW.data.ev(), byW = new Map();
    ev.forEach((e, i) => {
      if (!e.s || e.s.length < 10) return;
      const t = Date.UTC(+e.s.slice(0, 4), +e.s.slice(5, 7) - 1, +e.s.slice(8, 10)); const w = Math.floor((t - W0) / 864e5 / 7);
      if (w < 0) return;
      let b = byW.get(w); if (!b) byW.set(w, b = { w, n: [0, 0, 0, 0], ev: [] });
      b.n[e.g]++; b.ev.push(i);
    });
    const ks = [...byW.keys()]; if (!ks.length) return [];
    const lo = Math.min(...ks), hi = Math.max(...ks);
    const out = []; for (let w = lo; w <= hi; w++) out.push(byW.get(w) || { w, n: [0, 0, 0, 0], ev: [] });
    return out;
  }
  const wDate = w => new Date(W0 + w * 7 * 864e5);
  const iso = d => d.toISOString().slice(0, 10);
  const wLabel = w => { const a = wDate(w), b = new Date(a.getTime() + 6 * 864e5); const m = { month: 'short', day: 'numeric', timeZone: 'UTC' };
    return `${a.toLocaleDateString('en-US', m)} – ${b.toLocaleDateString('en-US', a.getUTCMonth() === b.getUTCMonth() ? { day: 'numeric', timeZone: 'UTC' } : m)}`; };
  const score = e => (e.loss || 0) + (e.major ? 1000 : 0);
  const tot = b => b.n[0] + b.n[1] + b.n[2] + b.n[3];

  function hist() {
    const max = Math.max(...weeks.map(tot), 1), n = weeks.length, H = 120, bw = 1000 / n;
    let bars = '';
    weeks.forEach((b, j) => { let y = H; const x = (j * bw).toFixed(2), w = Math.max(bw - 0.6, 0.6).toFixed(2);
      NG.forEach(g => { if (!b.n[g]) return; const h = b.n[g] / max * (H - 8); y -= h; bars += `<rect class="tl-b tl-g${g}" x="${x}" y="${y.toFixed(2)}" width="${w}" height="${h.toFixed(2)}"/>`; }); });
    const yrs = YEARS.map(Y => { const j = weeks.findIndex(b => wDate(b.w).getUTCFullYear() === Y); return j < 0 ? '' : `<line class="tl-yl" x1="${(j * bw).toFixed(1)}" x2="${(j * bw).toFixed(1)}" y1="0" y2="${H}"/>`; }).join('');
    const ylab = YEARS.map(Y => { const j = weeks.findIndex(b => wDate(b.w).getUTCFullYear() === Y); return j < 0 ? '' : `<span class="tl-yt" style="left:${(j / n * 100).toFixed(2)}%">${Y}</span>`; }).join('');
    return `<div class="tl-hw"><svg class="tl-h" viewBox="0 0 1000 ${H}" preserveAspectRatio="none" role="img" aria-label="Engagements per week, 1775 to 1783">${yrs}${bars}<rect class="tl-sel" x="0" y="0" width="${bw.toFixed(2)}" height="${H}" visibility="hidden"/></svg>${ylab}<div class="tl-tip" hidden></div></div>`;
  }

  const CHEV = '<svg class="tl-chev" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5 10.5 8 6 12.5"/></svg>';
  const evItem = (ev, i) => { const e = ev[i], l = e.loss || 0;
    return `<li><a href="#event/${encodeURIComponent(e.id)}?tab=timeline">${esc(e.nm)}</a><span class="tl-m">${esc(CW.util.dateP(e).replace(/,? \d{4}$/, ''))}${e.st ? ' · ' + esc(e.st) : ''}${l ? ' · ' + nf(l) + ' lost' : ''}</span></li>`; };
  const ranked = b => { const ev = CW.data.ev(); return b.ev.slice().sort((a, c) => score(ev[c]) - score(ev[a])); };
  // the rest of a week, shown in place: the listed events first, then a count of the minor skirmishes not listed
  function expand(w) {
    const b = weeks.find(x => x.w === w), row = el.querySelector('#tl-w' + w); if (!b || !row) return;
    const ev = CW.data.ev(), all = ranked(b), tt = tot(b), rest = tt - all.length;
    const ul = row.querySelector('.tl-ev');
    ul.innerHTML = all.map(i => evItem(ev, i)).join('') + (rest > 0 ? `<li class="tl-rest">Plus ${nf(rest)} minor ${rest === 1 ? 'engagement' : 'engagements'}</li>` : '');
    const first = ul.querySelectorAll('li a')[5]; if (first) first.focus({ preventScroll: true });
  }
  function list() {
    const rows = weeks.filter(b => wDate(b.w).getUTCFullYear() === year);
    const ev = CW.data.ev(); let lastM = -1;
    const ymax = Math.max(1, ...rows.map(tot));
    return rows.map(b => {
      const d = wDate(b.w), m = d.getUTCMonth(), tt = tot(b);
      const head = m !== lastM ? `<h3 class="tl-mh">${d.toLocaleDateString('en-US', { month: 'long', year: 'numeric', timeZone: 'UTC' })}</h3>` : ''; lastM = m;
      const top = ranked(b).slice(0, 5);
      return `${head}<div class="tl-w${tt ? '' : ' tl-quiet'}" id="tl-w${b.w}" data-w="${b.w}">
        <div class="tl-wd"><b>${esc(wLabel(b.w))}</b><span class="tl-wn">${tt ? `${nf(tt)} ${tt === 1 ? 'engagement' : 'engagements'}` : 'Quiet'}</span><span class="tl-spark" aria-hidden="true" style="--tl-f:${(tt / ymax).toFixed(3)}">${NG.map(g => b.n[g] ? `<i class="tl-g${g}" style="flex-grow:${b.n[g]}"></i>` : '').join('')}</span></div>
        <ul class="tl-ev">${top.map(i => evItem(ev, i)).join('')}${b.ev.length > 5 ? `<li class="tl-more"><button type="button" class="tl-morebtn" data-more="${b.w}" aria-label="Show ${nf(tt - top.length)} more engagements in the week of ${esc(wLabel(b.w))}">Show ${nf(tt - top.length)} more</button></li>` : ''}</ul>
        ${tt ? `<a class="tl-map" href="${CW.route.href('map', { date: iso(d) })}" title="Open the map at this week">Map${CHEV}</a>` : ''}
      </div>`;
    }).join('');
  }

  function render() {
    el.innerHTML = `<div class="tl">
      <div class="tl-top"><div><h1 class="tl-h1">Timeline</h1><p class="meta">Every week of the war, 1775–1783: what was fought, where, and at what cost in American lives. Pick a bar or a year.</p></div>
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
    const Y = wDate(w).getUTCFullYear(); setYear(Y);
    const row = el.querySelector('#tl-w' + w); if (!row) return;
    el.querySelectorAll('.tl-w.on').forEach(r => r.classList.remove('on')); row.classList.add('on');
    row.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  function show() {
    el = document.getElementById('v-timeline'); if (!el) return;
    CW.onReady(() => {
      const qy = +(CW.route.get && CW.route.get('year')); if (YEARS.includes(qy)) year = qy;
      if (!built) { weeks = bin(); built = true; if (!weeks.length) { el.innerHTML = '<div class="tl"><div class="tl-top"><div><h1 class="tl-h1">Timeline</h1><p class="meta">No engagements are loaded yet.</p></div></div></div>'; return; } render(); }
      else if (qy && YEARS.includes(qy)) setYear(qy);
    });
  }
  CW.on('tab', v => { if (v === 'timeline') show(); });
  CW.onReady(() => { if (CW.currentTab() === 'timeline') show(); });
})();
