/* home.js: the landing page (#home): masthead, search, headline figures, On this day, the costliest engagements
   (mini maps) and entry points into the views. Built from data/engagements.json only. */
(() => {
  const CW = window.CW; if (!CW) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => (n == null ? '—' : Number(n).toLocaleString());
  const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  let built = false, el = null;

  /* tiny map around one engagement: land and state lines, the engagement and its neighbours that month */
  function miniMap(box, e, others) {
    if (!window.d3 || e.la == null) { box.classList.add('hm-mm-none'); return; }
    CW.data.geo().then(g => {
      const W = 320, H = 180, proj = d3.geoConicConformal().parallels([30, 45]).rotate([-e.lo, 0]).center([0, e.la]).scale(2600).translate([W / 2, H / 2]);
      proj.clipExtent([[-10, -10], [W + 10, H + 10]]);
      const P = d3.geoPath(proj), q = proj([e.lo, e.la]);
      const dots = others.map(o => { const p = proj([o.lo, o.la]); return p ? `<circle class="hm-mm-ev" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="1.8"/>` : ''; }).join('');
      box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        ${g.land ? `<path class="hm-mm-land" d="${P(g.land) || ''}" stroke-width="0.8"/>` : ''}${g.mesh ? `<path class="hm-mm-land" d="${P(g.mesh) || ''}" fill="none" stroke-width="0.6"/>` : ''}
        ${dots}${q ? `<circle class="hm-mm-ev" cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="${(3.4 + Math.min(10, Math.sqrt(e.loss || 0) / 6)).toFixed(1)}"/>` : ''}</svg>`;
    }).catch(() => box.classList.add('hm-mm-none'));
  }

  function build() {
    if (built || !CW.data) return; built = true;
    const U = CW.util, ev = CW.data.ev(), summ = CW.data.summ();
    const mil = ev.filter(e => e.sec !== 'n'), nav = ev.filter(e => e.sec === 'n');
    const sum = k => ev.reduce((s, e) => s + (e[k] || 0), 0);
    const grand = summ.find(r => /grand total/i.test(r.t || ''));
    const gv = i => grand && grand.v && grand.v[i] != null ? grand.v[i] : sum('kwcmd'[i]);
    const route = (p, q) => CW.route && CW.route.href ? CW.route.href(p, q) : '#' + p;
    const now = new Date(), mm = now.getMonth() + 1, dd = now.getDate();
    const md = (m, d) => `${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const pick = days => { const keys = new Set(days); return ev.filter(e => (e.dp === 'day' || !e.dp) && e.s && keys.has(e.s.slice(5, 10))); };
    let otd = pick([md(mm, dd)]), widened = false;
    if (otd.length < 3) { const ks = []; for (let o = -3; o <= 3; o++) { const t = new Date(2001, mm - 1, dd + o); ks.push(md(t.getMonth() + 1, t.getDate())); } otd = pick(ks); widened = true; }
    otd = otd.sort((a, b) => (b.loss + (b.major ? 500 : 0)) - (a.loss + (a.major ? 500 : 0))).slice(0, 6).sort((a, b) => a.s.localeCompare(b.s));
    const costly = ev.filter(e => e.loss).sort((a, b) => b.loss - a.loss).slice(0, 6);
    const lossLine = e => U.lossNames.map((n, j) => [n, e[U.lossKeys[j]]]).filter(x => x[1]).map(([n, v]) => `${nf(v)} ${n.toLowerCase()}`).join(', ');
    const ENTRY = [
      ['map', 'Map', 'Play the war day by day from Lexington: every engagement placed where it was fought, sized by American losses.'],
      ['timeline', 'Timeline', 'Every week from 1775 to 1783, with the engagements of each week ranked by their cost.'],
      ['events', 'Military engagements', `All ${nf(mil.length)} land engagements, sortable by date, place, type, result and each loss column.`],
      ['naval', 'Naval actions', `The ${nf(nav.length)} actions involving a ship of the Continental Navy or a state navy.`],
      ['people', 'Commanders', 'Officers on both sides named in the entries, each with the engagements the index cites.'],
      ['losses', 'Losses', 'American losses by year, region and type, and the book’s printed totals beside the sums of its rows.']];

    el.innerHTML = `
    <div class="hm">
      <section class="hm-mast">
        <div class="hm-kick">The Toll of Independence · Howard H. Peckham, 1974</div>
        <h1 class="hm-h1">Every engagement, every American loss</h1>
        <p class="hm-lede">The register of the Revolution’s engagements compiled by Peckham and his team, as open data: ${nf(ev.length)} military and naval actions from Lexington to 1783, each with its American killed, wounded and captured, on a day-by-day map and cited to the page.</p>
        <div class="hm-cta">
          <a class="btn btn-primary hm-go" href="${route('map', { date: '1775-04-19' })}">Open the map</a>
          <a class="btn btn-quiet" href="#timeline">Browse the timeline</a>
        </div>
        <label class="hm-search"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5l3.5 3.5"/></svg><input type="search" placeholder="Find an engagement, commander, ship or place…" aria-label="Search the engagements" autocomplete="off"><kbd>/</kbd></label>
      </section>
      <dl class="hm-stats">
        ${[[mil.length, 'military engagements', 'events'], [nav.length, 'naval actions', 'naval'], [gv(0), 'Americans killed', 'losses'], [gv(1), 'wounded', 'losses'], [gv(2), 'captured', 'losses']]
          .map(([n, l, v]) => `<a class="hm-stat" href="#${v}" data-k="${v}"><dt>${esc(l)}</dt><dd>${nf(n)}</dd></a>`).join('')}
      </dl>
      <section class="hm-sec" aria-labelledby="hm-otd-h">
        <div class="hm-sh"><h2 id="hm-otd-h">On this day</h2><span class="hm-sub">${widened ? 'The week of ' : ''}${MON[mm - 1]} ${dd}, 1775–1783</span></div>
        ${otd.length ? `<div class="hm-grid hm-grid-otd">${otd.map(e => `
          <article class="card hm-card hm-otd">
            <div class="hm-yr">${esc(e.s.slice(0, 4))}<span>${esc(U.fmt(e.s).replace(/, \d{4}$/, ''))}</span></div>
            <h3><a href="#event/${encodeURIComponent(e.id)}?tab=home" data-dt="event" data-id="${esc(e.id)}">${esc(e.nm)}</a></h3>
            <p class="hm-meta">${esc(U.types[e.ty] || '')}${e.st ? ' · ' + esc(U.reg(e.st)) : ''}${e.loss ? ` · ${nf(e.loss)} American loss${e.loss === 1 ? '' : 'es'}` : ''}</p>
            <a class="hm-lnk" href="${route('map', { date: e.s })}">See it on the map →</a>
          </article>`).join('')}</div>` : '<p class="empty">No engagements recorded around this date.</p>'}
      </section>
      <section class="hm-sec" aria-labelledby="hm-camp-h">
        <div class="hm-sh"><h2 id="hm-camp-h">The costliest engagements</h2><a class="hm-more" href="#events?sort=-loss">All ${nf(ev.length)} engagements →</a></div>
        <div class="hm-grid hm-grid-camp">${costly.map(e => `
          <article class="card hm-card hm-camp">
            <a class="hm-mm" data-ev="${esc(e.id)}" href="#event/${encodeURIComponent(e.id)}?tab=home" aria-label="${esc(e.nm)}" tabindex="-1"></a>
            <div class="hm-cb">
              <h3><a href="#event/${encodeURIComponent(e.id)}?tab=home" data-dt="event" data-id="${esc(e.id)}">${esc(e.nm)}</a></h3>
              <p class="hm-meta">${esc(U.dateP(e))} · ${esc(U.types[e.ty] || '')} · ${nf(e.loss)} American loss${e.loss === 1 ? '' : 'es'}</p>
              <p class="hm-blurb">${esc(lossLine(e))}.</p>
              <a class="hm-lnk" href="${route('map', { date: e.s })}">Play on the map →</a>
            </div>
          </article>`).join('')}</div>
      </section>
      <section class="hm-sec" aria-labelledby="hm-reg-h">
        <div class="hm-sh"><h2 id="hm-reg-h">Explore the record</h2><a class="hm-more" href="#data">How it was made →</a></div>
        <div class="hm-grid hm-grid-reg">${ENTRY.map(([v, t, b]) => `
          <article class="card hm-card hm-reg">
            <h3><a href="#${v}">${esc(t)}</a></h3>
            <p class="hm-blurb">${esc(b)}</p>
          </article>`).join('')}</div>
      </section>
      <section class="hm-foot">
        <div><h2>How this was built</h2><p>The engagement tables, notes, summary table, bibliography and index of the book (176 pages) were read from the scan at the Internet Archive, parsed row by row, dated, placed on the map and classified, and checked against the book’s printed yearly totals. Every entry cites its page.</p></div>
        <a class="btn" href="#data">About the data</a>
      </section>
    </div>`;

    const draw = a => { const e = CW.data.event(a.dataset.ev); if (!e) return; const t = CW.util.d2t(e.s); miniMap(a, e, ev.filter(o => o !== e && o.la != null && Math.abs(CW.util.d2t(o.s) - t) <= 30)); };
    const mms = [...el.querySelectorAll('.hm-mm')];
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { io.unobserve(x.target); draw(x.target); } }), { rootMargin: '200px' }); mms.forEach(a => io.observe(a)); }
    else mms.forEach(draw);
    el.querySelectorAll('.hm-mm').forEach(a => a.addEventListener('click', ev2 => { if (ev2.metaKey || ev2.ctrlKey) return; ev2.preventDefault(); CW.openDetail('event', a.dataset.ev); }));

    /* the inline search hands off to the header search (one result list, one keyboard model) */
    const hs = el.querySelector('.hm-search input');
    const handoff = () => { const g = document.querySelector('#cw-search input, .srch input'); if (!g) return; const v = hs.value; hs.value = ''; g.value = v; g.focus(); if (v) g.dispatchEvent(new Event('input', { bubbles: true })); };
    hs.addEventListener('input', handoff);
    hs.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); handoff(); } });
    hs.addEventListener('focus', () => { if (matchMedia('(max-width: 767px)').matches) handoff(); });
  }

  const onShow = () => { el = document.getElementById('v-home'); if (!el) return; CW.onReady(build); };
  CW.on('tab', v => { if (v === 'home') onShow(); });
  CW.onReady(() => { if (CW.currentTab() === 'home') onShow(); });
})();
