/* ---------- stories ---------- */
VIEWS.stories = async M => {
  const st = await loadStories();
  M.innerHTML = section('stv', `<h2>Stories from the data</h2><p>${st.stories.length} guided tours of the war. Scroll through each chapter and the map follows: the date moves, the fronts shift, and the battles, sinkings and camps of those weeks appear.</p><div class="stories" id="scards"></div>`);
  $('#scards').innerHTML = st.stories.map(s => `<div class="story-card"><div class="mini" data-id="${s.id}"></div><h3>${esc(s.t)}</h3><p class="note">${esc(s.when || '')} · ${s.ch.length} chapters</p><p class="fs-m">${esc(s.dek || '')}</p><a class="btnlink" href="#story/${s.id}">Read the story</a></div>`).join('');
  for (const s of st.stories) { const box = $(`.mini[data-id="${s.id}"]`); const bb = [d3.min(s.ch, c => c.box[0]), d3.min(s.ch, c => c.box[1]), d3.max(s.ch, c => c.box[2]), d3.max(s.ch, c => c.box[3])];
    const pts = s.ch.flatMap(c => (c.mark || []).map(markOf).filter(Boolean)).map(m => { const o = m.b || m.e; return {la: o.la, lo: o.lo, c: m.b ? winCol(m.b.w) : 'var(--red)', r: 4, n: m.n, h: m.h}; }); miniMap(box, pts, {box: bb, h: 170}); }
};
VIEWS.story = async (M, id) => {
  const st = await loadStories(); const s = st.stories.find(x => x.id === id); if (!s) return VIEWS.notfound(M);
  const i0 = st.stories.indexOf(s), nx = st.stories[i0 + 1];
  document.body.classList.add('story');
  M.innerHTML = `<section class="band" id="stage"><div class="wrap stage" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
  <div class="mapcol"><div class="dhead"><div class="date" id="sdate"></div></div><div id="smap"></div><div class="keys mt-s"><span><i class="bg-red"></i>Battle or operation</span><span><i style="background:var(--ship)"></i>Ship sunk</span><span><i style="background:var(--camp)"></i>Massacre, camp</span><span><i class="swatch-line"></i>Front</span><span><i style="background:var(--occ);border-radius:2px"></i>Axis-held</span></div></div>
  <div><div class="stprog"><i id="sprog"></i></div><p class="kick"><a href="#stories">Stories</a></p><h2>${esc(s.t)}</h2><p class="note">${esc(s.when || '')}</p><p class="big">${esc(s.dek || '')}</p>
  ${s.ch.map((c, i) => `<section class="chap" data-k="${i}" aria-labelledby="ch${i}"><p class="when">${esc(dRange(d2t(c.a), d2t(c.b)))}</p><h3 id="ch${i}">${esc(c.h)}</h3><p>${esc(c.txt)}</p><div class="facts" id="cf${i}"></div>${(c.mark || []).map(markOf).filter(Boolean).length ? `<p class="fs-m">${c.mark.map(markOf).filter(Boolean).map(m => `<a href="${m.h}">${esc(m.n)}</a>`).join(' · ')}</p>` : ''}</section>`).join('')}
  <section class="chap" style="min-height:40vh"><h3>The end of the story</h3><p><a href="#war/${esc(s.ch[s.ch.length - 1].b)}">Carry on from here on the war map</a>${nx ? ` or read the next story, <a href="#story/${nx.id}">${esc(nx.t)}</a>` : ''}.</p></section></div></div></section>`;
  readCols(); ctrlIndex(); loadShips().then(() => map.draw()); loadCamps().then(() => map.draw());
  const map = new WorldMap($('#smap'), {box: s.ch[0].box, noWheel: 1, onPick: v => { if (v.ty === 'ev') location.hash = v.o.b ? '#battle/' + v.o.b.id : '#event/' + v.o.q; else if (v.ty === 'ship') location.hash = '#ship/' + v.o.i; else location.hash = '#camp/' + v.o.q; }});
  cleanup.push(() => map.destroy());
  // chapter facts
  loadShips().then(sh => s.ch.forEach((c, i) => { const a = d2t(c.a), b = d2t(c.b), pd = Math.max(.6, (c.box[2] - c.box[0]) * .15), [w, so, e, n] = [c.box[0] - pd, c.box[1] - pd, c.box[2] + pd, c.box[3] + pd]; const own = markKeys(c.mark); const inb = o => (o.la >= so && o.la <= n && o.lo >= w && o.lo <= e) || own.has(o.id) || own.has(o.q) || (o.b && own.has(o.b.id));
    const bs = D.B.filter(x => x.t0 <= b && x.t1 >= a && inb(x)), ev = D.E.filter(x => x.t0 != null && x.t0 <= b && (x.t1 ?? x.t0) >= a && inb(x)), sk = sh.filter(x => x.t0 >= a && x.t0 <= b && x.la != null && inb(x));
    const la = sum(bs, x => bTot(x, 'A')), lx = sum(bs, x => bTot(x, 'X'));
    $('#cf' + i).innerHTML = `<p>${ev.length} recorded actions on the map${bs.length ? `, ${bs.length} of them principal battles` : ''}${sk.length ? `; ${sk.length} ships sunk (${fmt(sum(sk, x => x.grt))} GRT)` : ''}.</p>${la || lx ? `<p>Losses in those battles, over their whole course: <span class="cu">${fmt(la)} Allied</span>, <span class="cc">${fmt(lx)} Axis</span>.</p>` : ''}`; }));
  let cur = -1; const chaps = $$('.chap[data-k]');
  const setChap = (k, f = 0) => { const c = s.ch[k]; const a = d2t(c.a), b = d2t(c.b); const t = a + (b - a) * Math.max(0, Math.min(1, f)); S.t = t; map.setT(t); $('#sdate').innerHTML = `${esc(dstr(Math.floor(t)))}<small>${esc(c.h)}</small>`;
    if (k !== cur) { cur = k; map.hl = markKeys(c.mark); map.fit(c.box, 900); chaps.forEach(x => x.classList.toggle('on', +x.dataset.k === k)); } };
  const onScroll = () => { const vh = innerHeight; let best = 0; for (const el of chaps) { const r = el.getBoundingClientRect(); if (r.top < vh * .55) best = +el.dataset.k; }
    const el = chaps[best], r = el.getBoundingClientRect(); const f = (vh * .55 - r.top) / Math.max(1, r.height); setChap(best, f);
    const tot = document.documentElement.scrollHeight - vh; $('#sprog').style.width = (100 * scrollY / Math.max(1, tot)) + '%'; };
  addEventListener('scroll', onScroll, {passive: true}); cleanup.push(() => removeEventListener('scroll', onScroll));
  setChap(0, 0);
};
