/* side-by-side comparisons, one force's whole war, and "on this day" */
const CMP_DEF_B = ['battle-of-stalingrad', 'battle-of-kursk'], CMP_DEF_C = ['DEU', 'SUN'];
const cmpDays = b => b.t0 == null ? null : (b.t1 ?? b.t0) - b.t0 + 1;
/* mirrored bars: rows [{n, a, b, f?}] — a grows left, b grows right, each row on its own scale */
function mirror(rows, ca = 'var(--cat1)', cb = 'var(--cat2)') {
  rows = rows.filter(r => r.a != null || r.b != null);
  if (!rows.length) return '<p class="note">No comparable figures recorded.</p>';
  return `<div class="mir">${rows.map(r => { const a = mid(r.a), b = mid(r.b), mx = Math.max(a || 0, b || 0) || 1, f = r.f || fmt;
    return `<div class="mr"><span class="vl">${r.a == null ? '—' : f(r.a)}</span><span class="mt l"><i style="width:${100 * (a || 0) / mx}%;background:${ca}"></i></span><b>${esc(r.n)}</b><span class="mt"><i style="width:${100 * (b || 0) / mx}%;background:${cb}"></i></span><span class="vr">${r.b == null ? '—' : f(r.b)}</span></div>`; }).join('')}</div>`;
}
const cmpPick = (id, lab, val, list) => `<div><label for="${id}">${esc(lab)}</label><input id="${id}" type="search" list="${id}l" value="${esc(val)}" placeholder="Type to search" autocomplete="off"><datalist id="${id}l">${list.map(x => `<option value="${esc(x)}">`).join('')}</datalist></div>`;
const ratio = (x, y) => x && y ? (x / y >= 10 ? Math.round(x / y) : (x / y).toFixed(1)) + ' : 1' : '—';
const pcf = v => v == null ? '—' : (+v).toFixed(v < 10 ? 1 : 0) + '%';

VIEWS.compare = async (M, arg) => {
  let [a, b] = (arg || '').split('/');
  const isC = x => x && D.C[x], isB = x => x && D.BI[x];
  const mode = isC(a) && isC(b) ? 'c' : 'b';
  if (mode === 'b') { if (!isB(a)) a = CMP_DEF_B[0]; if (!isB(b)) b = CMP_DEF_B[1]; }
  const head = `<section class="hero"><div class="wrap"><p class="kick">Compare</p><h2>Two ${mode === 'b' ? 'battles' : 'countries'}, side by side</h2><p>Pick any two ${mode === 'b' ? 'battles' : 'countries'} to set their dates, strengths, losses and results against each other. Each pair of bars shares a scale, so the longer bar is the bigger number.</p>
  <p><a class="herobtn" href="#compare/${mode === 'b' ? CMP_DEF_C.join('/') : CMP_DEF_B.join('/')}">Compare ${mode === 'b' ? 'countries' : 'battles'} instead →</a></p></div></section>`;
  if (mode === 'b') return cmpBattles(M, D.BI[a], D.BI[b], head);
  return cmpCountries(M, D.C[a], D.C[b], head);
};

function cmpWire(names, map, a, b, path) {
  const set = (k, v) => { const id = map[v]; if (!id) return; go('compare/' + (k ? [a, id] : [id, b]).join('/')); };
  $('#cpa').onchange = e => set(0, e.target.value); $('#cpb').onchange = e => set(1, e.target.value);
}

function cmpBattles(M, A, B, head) {
  const list = D.B.slice().sort((x, y) => (y.P - x.P) || x.n.localeCompare(y.n));
  const lab = x => `${x.n} (${dyr(x.t0)})`; const map = Object.fromEntries(list.map(x => [lab(x), x.id]));
  const losP = (x, s) => { const st = mid(s === 'A' ? x.strA : x.strX), l = bTot(x, s); return st && l ? Math.min(100, 100 * l / st) : null; };
  const tot = x => (bTot(x, 'A') || 0) + (bTot(x, 'X') || 0) || null;
  const row = (n, f) => `<tr><th scope="row">${esc(n)}</th><td>${f(A)}</td><td>${f(B)}</td></tr>`;
  const ppl = l => (l || []).map(n => typeof personLink === 'function' ? personLink(n) : esc(n)).join(', ') || '—';
  M.innerHTML = head + section('cmp', `<div class="cmpk">${cmpPick('cpa', 'First battle', lab(A), list.map(lab))}${cmpPick('cpb', 'Second battle', lab(B), list.map(lab))}</div>
  <div class="tw mt-m"><table class="cmpt"><thead><tr><th></th><th>${bLink(A)}</th><th>${bLink(B)}</th></tr></thead><tbody>
  ${row('Dates', x => esc(dRange(x.t0, x.t1)))}${row('Length', x => fmt(cmpDays(x)) + ' days')}${row('Theatre', x => esc(TH[x.th] || '—'))}${row('Campaign', x => x.camp ? `<a href="#campaign/${encodeURIComponent(x.camp)}">${esc(x.camp)}</a>` : '—')}
  ${row('Result', x => badge(x.w) + (x.res ? `<br><span class="note">${esc(x.res)}</span>` : ''))}${row('Allies', x => (x.allies || []).map(cLink).join(', ') || '—')}${row('Axis', x => (x.axis || []).map(cLink).join(', ') || '—')}
  ${row('Allied commanders', x => ppl(x.cA))}${row('Axis commanders', x => ppl(x.cX))}</tbody></table></div>
  <div class="mirh"><span>${esc(A.n)}</span><span>${esc(B.n)}</span></div>
  <h3 class="mt-m">Size and cost</h3>${mirror([{n: 'Days', a: cmpDays(A), b: cmpDays(B)}, {n: 'Allied strength', a: A.strA, b: B.strA}, {n: 'Axis strength', a: A.strX, b: B.strX}, {n: 'Allied tanks', a: A.tanksA, b: B.tanksA}, {n: 'Axis tanks', a: A.tanksX, b: B.tanksX}, {n: 'Allied aircraft', a: A.aircraftA, b: B.aircraftA}, {n: 'Axis aircraft', a: A.aircraftX, b: B.aircraftX}])}
  <h3 class="mt-m">Losses</h3>${mirror([{n: 'Allied losses', a: bTot(A, 'A'), b: bTot(B, 'A')}, {n: 'Axis losses', a: bTot(A, 'X'), b: bTot(B, 'X')}, {n: 'Allied killed', a: A.losA?.k, b: B.losA?.k}, {n: 'Axis killed', a: A.losX?.k, b: B.losX?.k}, {n: 'Captured (Axis)', a: A.losX?.c, b: B.losX?.c}, {n: 'Civilians', a: A.civ, b: B.civ}, {n: 'All losses', a: tot(A), b: tot(B)}, {n: 'Losses per day', a: tot(A) && tot(A) / cmpDays(A), b: tot(B) && tot(B) / cmpDays(B)}])}
  <h3 class="mt-m">Share of each army lost</h3>${mirror([{n: 'Allied', a: losP(A, 'A'), b: losP(B, 'A'), f: pcf}, {n: 'Axis', a: losP(A, 'X'), b: losP(B, 'X'), f: pcf}])}
  <p class="note">Loss ratio, Allied to Axis: <b>${ratio(bTot(A, 'A'), bTot(A, 'X'))}</b> at ${esc(A.n)}; <b>${ratio(bTot(B, 'A'), bTot(B, 'X'))}</b> at ${esc(B.n)}. Losses include killed, wounded, missing and captured where the sources give them; where they disagree the higher figure of a range is used for totals and the middle for bars. ${[A, B].filter(x => x.note).map(x => esc(x.n + ': ' + x.note)).join(' ')}</p>
  <div class="two mt-m"><div><h3>${esc(A.n)}</h3><div id="cma"></div></div><div><h3>${esc(B.n)}</h3><div id="cmb"></div></div></div>${cites([...new Set([...(A.src || []), ...(B.src || [])])])}`);
  for (const [x, el] of [[A, '#cma'], [B, '#cmb']]) if (x.la != null) miniMap($(el), [{la: x.la, lo: x.lo, r: 7, c: winCol(x.w), n: x.n}], {pad: 9, h: 240});
  cmpWire(null, map, A.id, B.id);
}

async function cmpCountries(M, A, B, head) {
  const list = D.countries.slice().sort((x, y) => x.n.localeCompare(y.n)); const map = Object.fromEntries(list.map(x => [x.n, x.c]));
  const E = await getJSON('data/economy.json').catch(() => null);
  const fought = c => D.B.filter(b => (b.allies || []).includes(c.c) || (b.axis || []).includes(c.c));
  const won = c => fought(c).filter(b => (b.allies || []).includes(c.c) ? b.w === 'A' : b.w === 'X');
  const dead = c => c.mil == null && c.civ == null ? null : (mid(c.mil) || 0) + (mid(c.civ) || 0);
  const pct = c => c.pctPop == null ? null : mid(c.pctPop);
  const bl = x => fought(x).reduce((s, b) => s + ((b.allies || []).includes(x.c) ? bTot(b, 'A') : bTot(b, 'X')) || 0, 0) || null;
  const er = cmpEcon(E, A.c, B.c);
  M.innerHTML = head + section('cmp', `<div class="cmpk">${cmpPick('cpa', 'First country', A.n, list.map(x => x.n))}${cmpPick('cpb', 'Second country', B.n, list.map(x => x.n))}</div>
  <div class="tw mt-m"><table class="cmpt"><thead><tr><th></th><th>${cLink(A.c)}</th><th>${cLink(B.c)}</th></tr></thead><tbody>
  ${[['Side', x => esc(SIDE[x.side] || '—')], ['Entered the war', x => x.join ? esc(dstr(d2t(x.join))) : '—'], ['Left the war', x => x.end ? esc(dstr(d2t(x.end))) : '—'], ['Note', x => `<span class="note">${esc(x.note || '')}</span>`]].map(([n, f]) => `<tr><th scope="row">${n}</th><td>${f(A)}</td><td>${f(B)}</td></tr>`).join('')}</tbody></table></div>
  <div class="mirh"><span>${esc(A.n)}</span><span>${esc(B.n)}</span></div>
  <h3 class="mt-m">People</h3>${mirror([{n: 'Population, 1939', a: A.pop39, b: B.pop39, f: fmtM}, {n: 'Mobilised', a: A.mob, b: B.mob, f: fmtM}, {n: 'Military dead', a: A.mil, b: B.mil}, {n: 'Civilian dead', a: A.civ, b: B.civ}, {n: 'All dead', a: dead(A), b: dead(B), f: fmtM}, {n: 'Share of people who died', a: pct(A), b: pct(B), f: pcf}, {n: 'Jewish victims', a: A.jew, b: B.jew}, {n: 'Prisoners taken from it', a: A.pow, b: B.pow}])}
  <h3 class="mt-m">Battles in this atlas</h3>${mirror([{n: 'Battles fought', a: fought(A).length, b: fought(B).length}, {n: 'Battles won', a: won(A).length, b: won(B).length}, {n: 'Win rate', a: fought(A).length ? 100 * won(A).length / fought(A).length : null, b: fought(B).length ? 100 * won(B).length / fought(B).length : null, f: pcf}, {n: 'Losses with its side', a: bl(A), b: bl(B)}])}
  <p class="note">A battle counts for a country if it is listed among the combatants; "won" means its side won. "Losses with its side" adds up the whole Allied or Axis loss in those battles, not only that country's own.</p>
  <h3 class="mt-m">Economy</h3>${mirror([{n: 'GDP 1938 ($bn, 1990 prices)', a: A.gdp38, b: B.gdp38}, ...er])}${E ? '' : '<p class="note">Wartime production figures are not loaded yet.</p>'}
  ${cites([...new Set([...(A.src || []), ...(B.src || [])])])}`);
  cmpWire(null, map, A.c, B.c);
}
/* economy.json shape is not fixed yet: accept [{c,...}], {countries:[...]}, or {CODE:{...}}; numbers or per-year series (summed) */
function cmpEcon(E, a, b) {
  if (!E) return [];
  const arr = Array.isArray(E) ? E : Array.isArray(E.countries) ? E.countries : Array.isArray(E.rows) ? E.rows : null;
  const get = c => arr ? arr.find(r => r.c === c || r.code === c) : E[c];
  const A = get(a), B = get(b); if (!A && !B) return [];
  const num = v => typeof v === 'number' ? v : Array.isArray(v) && v.every(x => x == null || typeof x === 'number') ? (v.length === 2 && v[0] <= v[1] ? mid(v) : sum(v)) : v && typeof v === 'object' && Object.values(v).every(x => x == null || typeof x === 'number') ? sum(Object.values(v)) : null;
  const L = {tanks: 'Tanks built', aircraft: 'Aircraft built', planes: 'Aircraft built', ships: 'Warships built', steel: 'Steel (million t)', coal: 'Coal (million t)', oil: 'Oil (million t)', gdp: 'GDP', artillery: 'Artillery built', trucks: 'Trucks built', guns: 'Guns built', mil: 'Military spending'};
  const keys = [...new Set([...Object.keys(A || {}), ...Object.keys(B || {})])].filter(k => !/^(c|code|n|name|src|v|note|side)$/.test(k) && (num(A?.[k]) != null || num(B?.[k]) != null));
  return keys.slice(0, 12).map(k => ({n: L[k] || L[k.replace(/\d+$/, '')] || k, a: num(A?.[k]), b: num(B?.[k])}));
}

/* ---------- one force's whole war ---------- */
VIEWS.journey = async (M, id) => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const F = await loadMoves(); if (!F.length) return VIEWS.notfound(M);
  const f = D.MVI[id] || D.MVI['us-3rd-army'] || F[0];
  const col = f.side === 'X' ? 'var(--x)' : 'var(--a)';
  /* battles: the force was within 150 km of the battle while it was going on */
  const pAt = t => { const st = f.st; if (t < f.t0 || t > f.t1) return null; let i = d3.bisector(s => s.t).right(st, t) - 1; if (i < 0) i = 0; const a = st[i], b = st[i + 1]; if (!b || b.t === a.t) return a; const k = (t - a.t) / (b.t - a.t); return {la: a.la + (b.la - a.la) * k, lo: a.lo + (b.lo - a.lo) * k}; };
  const BT = D.B.filter(b => b.la != null && b.t0 != null && b.t0 <= f.t1 && b.t1 >= f.t0).filter(b => { const s = Math.max(b.t0, f.t0), e = Math.min(b.t1, f.t1), step = Math.max(1, Math.ceil((e - s) / 30));
    for (let t = s; t <= e; t += step) { const p = pAt(t); if (p && hav(b, p) < 150) return true; } const p = pAt(e); if (p && hav(b, p) < 150) return true;
    return f.st.some(q => q.t >= b.t0 - 3 && q.t <= b.t1 + 3 && hav(b, q) < 150); }).sort((a, b) => a.t0 - b.t0);
  const opts = () => { const g = {}; for (const x of F) (g[cName(x.c) + ' — ' + x.kind] ??= []).push(x); return Object.keys(g).sort().map(k => `<optgroup label="${esc(k)}">${g[k].sort((a, b) => a.t0 - b.t0).map(x => `<option value="${x.id}"${x === f ? ' selected' : ''}>${esc(x.n)}</option>`).join('')}</optgroup>`).join(''); };
  const cmd = f.cmd || [];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick"><a href="#forces">Troop movements</a> · Journey</p><h2>${SDOT(f.side)}${esc(f.n)}</h2><p>${esc(cName(f.c))} · ${esc(f.kind)} · ${esc(dRange(f.t0, f.t1))}</p>
  ${figs([[fmt(f.t1 - f.t0 + 1), 'days followed'], [f.st.length, 'dated positions'], [fmt(Math.round(d3.sum(f.st.slice(1), (q, i) => hav(f.st[i], q)))), 'km between headquarters'], [BT.length, 'battles nearby']], 'figs')}
  <p><a class="herobtn" href="#force/${f.id}">Full record of this force →</a></p></div></section>
  ${section('jv', `<div class="ctl m-ctl"><input id="jq" type="search" placeholder="Find a force by name" aria-label="Find a force"><select id="jf" aria-label="Force" style="max-width:100%">${opts()}</select></div>
  <div class="tacbar mt-m"><button id="jplay">Play</button><input id="jsl" type="range" min="${f.t0}" max="${f.t1}" step="1" value="${f.t0}" aria-label="Date"><b id="jtime"></b></div>
  <div class="jgrid"><div><div id="jmap" style="border:1px solid var(--line);border-radius:6px;overflow:hidden"></div>${legend([{n: 'Route so far', c: col}, {n: 'Battle fought nearby', c: 'var(--red)'}])}<p class="note">Headquarters positions joined in date order; the route between them is a straight line, not the road taken. Scroll or pinch to zoom.</p>
  ${cmd.length ? `<h3 class="mt-m">Commanders</h3><ul class="ticker jcmd">${cmd.map((c, i) => `<li data-i="${i}"><i style="background:${col}"></i><span>${typeof personLink === 'function' ? personLink(c.n) : esc(c.n)}</span><b>${esc(c.a ? dshort(d2t(c.a)) : '')} – ${esc(c.b ? dshort(d2t(c.b)) : '')}</b></li>`).join('')}</ul>` : ''}</div>
  <div><h3>Stops</h3><ol class="jst" id="jst">${f.st.map((s, i) => `<li data-i="${i}"><b>${esc(dstr(s.t))}</b> — ${esc(s.note || '')}</li>`).join('')}</ol></div></div>
  <h3 class="mt-m">Battles it was near</h3>${BT.length ? `<div id="jbt"></div><p class="note">Battles whose dates overlap the force's presence within about 150 km of the battle. Losses are for the whole ${f.side === 'X' ? 'Axis' : 'Allied'} side in that battle, not this force alone.</p>` : '<p class="note">No battles in this atlas fall on its route.</p>'}${cites(f.src)}`)}`;
  if (BT.length) sortable($('#jbt'), BT, [{t: 'Battle', k: 'n', h: b => bLink(b)}, {t: 'Dates', k: 't0', h: b => esc(dRange(b.t0, b.t1))}, {t: 'Result', k: 'w', h: b => badge(b.w)}, {t: 'Side strength', n: 1, f: b => mid(f.side === 'X' ? b.strX : b.strA)}, {t: 'Side losses', n: 1, f: b => bTot(b, f.side)}, {t: 'Enemy losses', n: 1, f: b => bTot(b, f.side === 'X' ? 'A' : 'X')}], {sort: 1, dir: 1, href: b => '#battle/' + b.id, per: 40});
  /* picker */
  $('#jf').onchange = e => go('journey/' + e.target.value);
  $('#jq').oninput = debounce(() => { const q = snorm($('#jq').value); $$('#jf option').forEach(o => o.hidden = q && !snorm(o.textContent).includes(q)); const m = $$('#jf option').find(o => !o.hidden); if (q && m && m.value !== f.id) { $('#jf').value = m.value; } }, 150);
  $('#jq').onkeydown = e => { if (e.key === 'Enter') go('journey/' + $('#jf').value); };
  /* map */
  const box = $('#jmap'), W = box.clientWidth || 700, H = Math.round(W * .7), pts = f.st;
  const ref = pts[0].lo, adj = lo => { let d = lo - ref; while (d > 180) d -= 360; while (d < -180) d += 360; return d + ref; };
  const lo = d3.extent(pts, p => adj(p.lo)), la = d3.extent(pts, p => p.la), sp = Math.max(1.5, (lo[1] - lo[0]) * .12, (la[1] - la[0]) * .12);
  const cx = (lo[0] + lo[1]) / 2, proj = d3.geoMercator().rotate([-cx, 0]).fitExtent([[6, 6], [W - 6, H - 6]], {type: 'MultiPoint', coordinates: [[lo[0] - sp, la[0] - sp], [lo[1] + sp, la[1] + sp]]});
  let ZT = d3.zoomIdentity; const P = (lo, la) => ZT.apply(proj([lo, la])); const land = D.landF ??= topojson.feature(D.world, D.world.objects.countries);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="display:block;width:100%;height:auto;background:var(--sea);cursor:grab"><g id="jz"><path d="${d3.geoPath(proj)(land)}" fill="var(--land)" stroke="var(--line)" stroke-width=".6" vector-effect="non-scaling-stroke"/></g><g id="jall"></g><g id="jbat"></g><g id="jrt"></g></svg>`;
  const svg = d3.select(box).select('svg'); svg.call(d3.zoom().scaleExtent([1, 30]).on('zoom', ev => { ZT = ev.transform; svg.select('#jz').attr('transform', ZT); draw(+$('#jsl').value); }));
  const LI = $$('#jst li'), CI = $$('.jcmd li'); let lastI = -2;
  const draw = t => { $('#jtime').textContent = dstr(t);
    const done = pts.filter(q => q.t <= t).map(q => P(q.lo, q.la)), cur = pAt(t) || pts.filter(q => q.t <= t).at(-1) || pts[0], [x, y] = P(cur.lo, cur.la); done.push([x, y]);
    $('#jall').innerHTML = `<path d="${d3.line()(pts.map(q => P(q.lo, q.la)))}" fill="none" stroke="${col}" stroke-width="1.2" stroke-dasharray="3 4" opacity=".35"/>`;
    const bx0 = [[x - 12, y - 14, 220, 20]]; $("#jbat").innerHTML = BT.filter(b => b.t0 <= t).map(b => { const [bx, by] = P(b.lo, b.la), lb = [bx + 8, by - 17, b.n.length * 5, 14], free = !bx0.some(q => lb[0] < q[0] + q[2] && q[0] < lb[0] + lb[2] && lb[1] < q[1] + q[3] && q[1] < lb[1] + lb[3]), on = b.t1 >= t, sh = on && free; if (sh) bx0.push(lb); return `<a href="#battle/${b.id}"><circle cx="${bx}" cy="${by}" r="${on ? 7 : 4.5}" fill="var(--red)" opacity="${on ? .9 : .45}" stroke="var(--bg)"><title>${esc(b.n)}, ${esc(dRange(b.t0, b.t1))}</title></circle>${sh ? `<text x="${bx + 9}" y="${by - 6}" font-size="11" font-weight="600" fill="var(--ink)" paint-order="stroke" stroke="var(--bg)" stroke-width="3">${esc(b.n.replace(/^(First |Second |Third )?(Battle|Siege|Operation) (of|for) (the )?/, ''))}</text>` : ''}</a>`; }).join('');
    $('#jrt').innerHTML = `<path d="${d3.line()(done)}" fill="none" stroke="${col}" stroke-width="2.6" stroke-linejoin="round" opacity=".9"/>${pts.filter(q => q.t <= t).map(q => { const [qx, qy] = P(q.lo, q.la); return `<circle cx="${qx}" cy="${qy}" r="2.6" fill="${col}"/>`; }).join('')}<g transform="translate(${x},${y})"><rect x="-9" y="-6" width="18" height="12" fill="var(--bg)" stroke="${col}" stroke-width="2"/><path d="M-9 -6L9 6M9 -6L-9 6" stroke="${col}"/></g><text x="${x + 12}" y="${y + 4}" font-size="11.5" font-weight="700" fill="${col}" paint-order="stroke" stroke="var(--bg)" stroke-width="3">${esc(f.ab || f.n)}</text>`;
    let si = -1; pts.forEach((q, i) => { if (q.t <= t) si = i; }); LI.forEach((li, i) => { li.classList.toggle('on', i === si); li.classList.toggle('fut', i > si); });
    if (si !== lastI) { lastI = si; const li = LI[si], ol = $('#jst'); if (li && ol) ol.scrollTo({top: li.offsetTop - ol.offsetTop - 8, behavior: 'smooth'}); }
    CI.forEach((li, i) => { const c = cmd[i], a = d2t(c.a) ?? -1e9, b = d2t(c.b) ?? 1e9; li.classList.toggle('on', t >= a && t <= b); }); };
  const sl = $('#jsl'); sl.oninput = () => draw(+sl.value);
  LI.forEach(li => li.onclick = () => { stopP(); sl.value = pts[+li.dataset.i].t; draw(+sl.value); });
  let timer = null; const stopP = () => { clearInterval(timer); timer = null; const b = $('#jplay'); if (b) b.textContent = 'Play'; };
  $('#jplay').onclick = () => { if (timer) return stopP(); if (+sl.value >= f.t1) sl.value = f.t0; $('#jplay').textContent = 'Pause'; const step = Math.max(.25, (f.t1 - f.t0) / 500); let v = +sl.value; timer = setInterval(() => { v = Math.min(f.t1, v + step); sl.value = Math.round(v); draw(Math.round(v)); if (v >= f.t1) stopP(); }, 40); };
  cleanup.push(stopP); draw(f.t0);
};

/* ---------- on this day: a compact card list for the landing page ---------- */
async function todayHTML(date = new Date(), max = 9) {
  const m = date.getMonth() + 1, d = date.getDate(), md = String(m).padStart(2, '0') + '-' + String(d).padStart(2, '0');
  const ch = await loadChron().catch(() => []);
  const isDay = t => { const x = tDate(t); return x.getUTCMonth() + 1 === m && x.getUTCDate() === d; };
  const items = [];
  for (const b of D.B) if (b.t0 != null && isDay(b.t0)) items.push({t: b.t0, w: (b.P ? 3 : 2) + (b.turn ? 1 : 0), h: '#battle/' + b.id, x: 'Starts: ' + b.n, c: winCol(b.w)});
  for (const b of D.B) if (b.t1 != null && b.t1 !== b.t0 && isDay(b.t1) && b.P) items.push({t: b.t1, w: 2.5 + (b.turn ? 1 : 0), h: '#battle/' + b.id, x: 'Ends: ' + b.n + (b.w ? ' (' + WIN[b.w].toLowerCase() + ')' : ''), c: winCol(b.w)});
  for (const e of D.E) if (!e.b && e.t0 != null && isDay(e.t0) && e.wiki) items.push({t: e.t0, w: 1, h: '#event/' + e.q, x: e.n, c: `var(${KCOLV[e.k] || '--ex'})`});
  for (const c of ch) if (isDay(c.t) && c.t >= d2t('1937-01-01') && c.t <= d2t('1945-12-31')) items.push({t: c.t, w: 1.5, h: '#war/' + tISO(Math.max(0, c.t)), x: c.x.length > 150 ? c.x.slice(0, 147).replace(/\s\S*$/, '') + '…' : c.x, c: 'var(--mute)'});
  // one or two per year first, then fill by weight
  items.sort((a, b) => b.w - a.w); const pick = [], yrs = new Set();
  for (const it of items) { const y = dyr(it.t); if (!yrs.has(y) && pick.length < max) { yrs.add(y); pick.push(it); } }
  for (const it of items) if (pick.length < max && !pick.includes(it)) pick.push(it);
  pick.sort((a, b) => a.t - b.t);
  return `<div class="otdw"><h3>On this day: ${d} ${MONTHS[m - 1]}</h3>${pick.length ? `<ul class="otd">${pick.map(it => `<li><b>${dyr(it.t)}</b><i style="background:${it.c}"></i><a href="${esc(it.h)}">${esc(it.x)}</a></li>`).join('')}</ul>` : '<p class="note">Nothing recorded for this date.</p>'}<p class="note mt-s"><a href="#day/${md}">Everything that happened on ${d} ${MONTHS[m - 1]} →</a></p></div>`;
}
