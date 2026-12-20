/* ---------- list views ---------- */
const thSel = (id, v = '') => `<select id="${id}" aria-label="Theater"><option value="">All theaters</option>${Object.entries(TH).map(([k, n]) => `<option value="${k}"${k === v ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select>`;
const bTot = (b, s) => { const L = s === 'A' ? b.losA : b.losX; if (!L) return null; const t = hi(L.t); if (t != null) return t; const v = (hi(L.k) || 0) + (hi(L.w) || 0) + (hi(L.m) || 0) + (hi(L.c) || 0); return v || null; };
const bAll = b => { const a = bTot(b, 'A'), x = bTot(b, 'X'); return a == null && x == null ? null : (a || 0) + (x || 0); };
const sideIs = (c, t) => { const C = D.C[c]; if (!C) return null; return C.sw && d2t(C.sw.d) <= t ? C.sw.to : C.side; };

VIEWS.battles = async M => {
  const B = D.B;
  const turn = B.filter(b => b.turn);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The battles</p><h2>${B.length} battles and operations, from Shanghai to Berlin</h2>
  <p>The battles and operations that decided the war, in every theater, with both sides' commanders, strengths and losses as the standard histories give them. Rings on the war map mark them.</p>
  ${figs([[B.length, 'principal battles and operations'], [fmtM(sum(B, b => bTot(b, 'A'))), 'Allied losses in them'], [fmtM(sum(B, b => bTot(b, 'X'))), 'Axis losses in them'], [B.filter(b => b.w === 'A').length + ' – ' + B.filter(b => b.w === 'X').length, 'Allied – Axis victories'], [turn.length, 'widely held turning points']], 'figs')}</div></section>
  ${section('bl', `<div class="ctl m-ctl"><input id="bq" type="search" placeholder="Filter by name, commander or campaign" aria-label="Filter battles">${thSel('bth', S.th)}<select id="bw" aria-label="Result"><option value="">Any result</option><option value="A">Allied victories</option><option value="X">Axis victories</option><option value="I">Inconclusive</option></select><select id="bk" aria-label="Kind"><option value="">Every kind</option>${['battle', 'operation', 'siege', 'naval', 'air', 'amphibious', 'bombing', 'uprising'].map(k => `<option>${k}</option>`).join('')}</select><label class="ilabel"><input type="checkbox" id="bturn"> Turning points only</label></div>
  <div class="two"><div><div id="bmap"></div><p class="note">Each circle is one principal battle, sized by the two sides' combined losses and coloured by who won. Click one to open it.</p></div><div><h3>Costliest, by both sides' losses</h3><div id="bbars"></div></div></div>
  <h3 class="mt-l" id="bn"></h3><div id="btab"></div>`)}`;
  const draw = () => {
    const q = snorm($('#bq').value), th = $('#bth').value, w = $('#bw').value, k = $('#bk').value, tu = $('#bturn').checked;
    const rows = B.filter(b => (!th || b.th === th) && (!w || b.w === w) && (!k || b.kind === k) && (!tu || b.turn) && (!S.yr || bOK(b)) && (!q || snorm([b.n, b.camp, ...(b.cA || []), ...(b.cX || [])].join(' ')).includes(q)));
    $('#bn').textContent = `${rows.length} of ${B.length} battles`;
    $('#bmap').innerHTML = ''; miniMap($('#bmap'), rows.map(b => ({la: b.la, lo: b.lo, c: winCol(b.w), r: Math.max(3, Math.min(16, Math.sqrt(bAll(b) || 4e3) / 60)), n: b.n + ' (' + dyr(b.t0) + ')', h: '#battle/' + b.id})), {box: th ? ZOOMS[{W: 'west', E: 'east', M: 'med', A: 'atl', G: 'europe', P: 'pac', C: 'china', B: 'china'}[th] || 'world'][1] : [-130, -40, 180, 70], h: 330});
    $('#bbars').innerHTML = bars(rows.filter(bAll).sort((a, b) => bAll(b) - bAll(a)).slice(0, 15).map(b => ({n: b.n, h: '#battle/' + b.id, v: bAll(b), segs: [[bTot(b, 'A') || 0, 'var(--a)'], [bTot(b, 'X') || 0, 'var(--x)']]}))); wireBars($('#bbars'));
    sortable($('#btab'), rows, [
      {t: 'Battle', k: 'n', h: b => `${bLink(b)}${b.turn ? ' <span class="pill">turning point</span>' : ''}`},
      {t: 'Began', k: 't0', h: b => esc(dshort(b.t0))}, {t: 'Theater', f: b => THS[b.th]}, {t: 'Result', f: b => WIN[b.w] || '', h: b => `<span class="dot" style="background:${winCol(b.w)}"></span>${esc(WIN[b.w] || '—')}`},
      {t: 'Allied strength', n: 1, f: b => hi(b.strA)}, {t: 'Axis strength', n: 1, f: b => hi(b.strX)}, {t: 'Allied losses', n: 1, f: b => bTot(b, 'A')}, {t: 'Axis losses', n: 1, f: b => bTot(b, 'X')}], {sort: 1, dir: 1, href: b => '#battle/' + b.id, csv: 'ww2-principal-battles'});
  };
  for (const id of ['bq', 'bth', 'bw', 'bk', 'bturn']) $('#' + id).addEventListener('input', debounce(draw, 100));
  draw();
};

VIEWS.campaigns = async M => {
  const by = d3.group(D.B.filter(b => b.camp), b => b.camp);
  const camps = [...by].map(([n, bs]) => ({n, bs, t0: d3.min(bs, b => b.t0), t1: d3.max(bs, b => b.t1), th: d3.rollups(bs, v => v.length, b => b.th).sort((a, b) => b[1] - a[1])[0][0], A: sum(bs, b => bTot(b, 'A')), X: sum(bs, b => bTot(b, 'X')), ev: D.E.filter(e => !e.b && e.camp === n).length})).filter(c => bOK({th: c.th, t0: c.t0, t1: c.t1})).sort((a, b) => a.t0 - b.t0);
  M.innerHTML = section('cmp', `<h2>Campaigns</h2><p>The principal battles grouped into ${camps.length} campaigns. Each bar runs from the campaign's first battle to its last; rows are grouped by theater. Click a bar or a row to open the campaign.</p><div id="gantt" class="chartbox"></div><h3 class="mt-l">Every campaign</h3><div id="ctab"></div>`);
  // gantt by theater lanes
  const box = $('#gantt'); const W = box.clientWidth || 900; const ths = Object.keys(TH).filter(k => camps.some(c => c.th === k));
  const lanes = []; const laneOf = {}; for (const th of ths) { const L = []; for (const c of camps.filter(c => c.th === th)) { let i = L.findIndex(e => e < c.t0 - 10); if (i < 0) { i = L.length; L.push(0); } L[i] = c.t1; c.lane = lanes.length + i; } laneOf[th] = [lanes.length, L.length]; for (const _ of L) lanes.push(th); }
  const rh = 15, H = lanes.length * rh + 30, x = d3.scaleLinear().domain([0, TEND]).range([150, W - 8]);
  const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).style('height', H + 'px');
  for (let y = 1938; y <= 1945; y++) { const xx = x(d2t(y + '-01-01')); svg.append('line').attr('class', 'gl').attr('x1', xx).attr('x2', xx).attr('y1', 0).attr('y2', H - 20); svg.append('text').attr('x', xx + 3).attr('y', H - 6).text(y); }
  for (const th of ths) { const [a, n] = laneOf[th]; svg.append('text').attr('x', 4).attr('y', a * rh + 11).text(THS[th]).attr('font-weight', 700); svg.append('line').attr('class', 'gl').attr('x1', 0).attr('x2', W).attr('y1', a * rh).attr('y2', a * rh); }
  const tip = chartTip(box);
  svg.append('g').selectAll('rect').data(camps).join('rect').attr('x', c => x(c.t0)).attr('width', c => Math.max(3, x(c.t1) - x(c.t0))).attr('y', c => c.lane * rh + 2).attr('height', rh - 4).attr('rx', 2)
    .attr('fill', c => { const a = c.bs.filter(b => b.w === 'A').length, z = c.bs.filter(b => b.w === 'X').length; return a > z ? 'var(--a)' : z > a ? 'var(--x)' : 'var(--inc)'; }).style('cursor', 'pointer')
    .on('pointermove', (ev, c) => { const r = box.getBoundingClientRect(); placeTip(tip, box, ev.clientX - r.left, ev.clientY - r.top, `<b>${esc(c.n)}</b><br>${esc(dRange(c.t0, c.t1, {month: true}))}<br>${c.bs.length} principal battle${c.bs.length > 1 ? 's' : ''}`); })
    .on('pointerleave', () => tip.hidden = true).on('click', (ev, c) => go('campaign/' + encodeURIComponent(c.n)));
  sortable($('#ctab'), camps, [{t: 'Campaign', k: 'n', h: c => `<a href="#campaign/${encodeURIComponent(c.n)}">${esc(c.n)}</a>`}, {t: 'Theater', f: c => THS[c.th]}, {t: 'From', k: 't0', h: c => esc(dstr(c.t0, {month: true}))}, {t: 'To', k: 't1', h: c => esc(dstr(c.t1, {month: true}))},
    {t: 'Principal battles', n: 1, f: c => c.bs.length}, {t: 'Allied losses', n: 1, f: c => c.A || null}, {t: 'Axis losses', n: 1, f: c => c.X || null}], {sort: 2, dir: 1, href: c => '#campaign/' + encodeURIComponent(c.n), csv: 'ww2-campaigns'});
};

const CMET = {tot: ['Total dead', c => (hi(c.mil) || 0) + (hi(c.civ) || 0) || null], pct: ['Dead as a share of the 1939 population', c => hi(c.pctPop)], mil: ['Military dead', c => hi(c.mil)], civ: ['Civilian dead', c => hi(c.civ)], jew: ['Jewish victims of the Holocaust', c => hi(c.jew)], mob: ['Men and women mobilized', c => hi(c.mob)], pop: ['Population, 1939', c => c.pop39]};
VIEWS.countries = async M => {
  const C = D.countries;
  const totMil = [sum(C, c => c.mil?.[0]), sum(C, c => c.mil?.[1])], totCiv = [sum(C, c => c.civ?.[0]), sum(C, c => c.civ?.[1])];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Countries</p><h2>${C.filter(c => c.side !== 'N').length} nations went to war; the Soviet Union, China, Poland and Germany lost the most</h2>
  <p>Every belligerent and the main neutrals, with when they joined, which side they fought on, and what the war cost them. Figures are ranges where the standard sources disagree.</p>
  ${figs([[(totMil[0] / 1e6).toFixed(0) + '–' + (totMil[1] / 1e6).toFixed(0) + ' million', 'military dead'], [(totCiv[0] / 1e6).toFixed(0) + '–' + (totCiv[1] / 1e6).toFixed(0) + ' million', 'civilian dead'], [C.filter(c => c.side === 'A').length, 'Allied nations'], [C.filter(c => c.side === 'X').length, 'Axis nations and states']], 'figs')}</div></section>
  ${section('cv', `<div class="ctl m-ctl"><select id="cmet" aria-label="Measure">${Object.entries(CMET).map(([k, [n]]) => `<option value="${k}">${esc(n)}</option>`).join('')}</select><span class="note">Shading uses the high end of each range; modern borders.</span></div>
  <div id="cmap" class="chartbox"></div><div class="two mt-m"><div><h3 id="cbh"></h3><div id="cbars"></div></div><div><h3>When they went to war</h3><div id="cjoin" class="chartbox"></div><p class="note">Each dot is one country's entry into the war, by side; switches of side (Italy, Romania, Bulgaria, Finland) are drawn as a second dot.</p></div></div>
  <h3 class="mt-l">Every country</h3><div id="ctab"></div>`)}`;
  const feats = D.featC ??= topojson.feature(D.world, D.world.objects.countries).features;
  const byNum = {}; for (const c of C) for (const n of c.num || []) byNum[String(n).padStart(3, '0')] = c;
  const draw = () => { const k = $('#cmet').value, [nm, f] = CMET[k];
    const box = $('#cmap'); box.innerHTML = ''; const W = box.clientWidth || 900, H = Math.round(W * .5);
    const proj = d3.geoNaturalEarth1().fitExtent([[0, 0], [W, H]], {type: 'Sphere'}), path = d3.geoPath(proj);
    const vals = C.map(f).filter(v => v); const col = d3.scaleSequentialLog(d3.interpolateYlOrRd).domain([Math.max(1, d3.min(vals)), d3.max(vals)]);
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).style('width', '100%').style('height', 'auto');
    svg.append('path').attr('d', path({type: 'Sphere'})).attr('fill', 'var(--sea)');
    const tip = chartTip(box);
    svg.append('g').selectAll('path').data(feats).join('path').attr('d', path).attr('stroke', 'var(--bg)').attr('stroke-width', .4)
      .attr('fill', d => { const c = byNum[d.id]; const v = c && f(c); return v ? col(v) : 'var(--land)'; }).style('cursor', d => byNum[d.id] ? 'pointer' : null)
      .on('pointermove', (ev, d) => { const c = byNum[d.id]; const r = box.getBoundingClientRect(); placeTip(tip, box, ev.clientX - r.left, ev.clientY - r.top, c ? `<b>${esc(c.n)}</b><br>${esc(nm)}: ${k === 'pct' ? (f(c) ?? '—') + '%' : fmt(f(c))}` : esc(d.properties.name)); })
      .on('pointerleave', () => tip.hidden = true).on('click', (ev, d) => byNum[d.id] && go('country/' + byNum[d.id].c));
    $('#cbh').textContent = nm;
    $('#cbars').innerHTML = bars(C.filter(f).sort((a, b) => f(b) - f(a)).slice(0, 20).map(c => ({n: c.n, h: '#country/' + c.c, v: f(c), c: c.side === 'X' ? 'var(--x)' : c.side === 'A' ? 'var(--a)' : 'var(--neut)', vt: k === 'pct' ? f(c).toFixed(1) + '%' : fmt(k === 'pct' ? f(c) : f(c))}))); wireBars($('#cbars'));
  };
  $('#cmet').onchange = draw; draw();
  // join timeline
  { const box = $('#cjoin'); const W = box.clientWidth || 440, J = C.filter(c => c.join && c.side !== 'N').sort((a, b) => d2t(a.join) - d2t(b.join)); const H = 34 + J.length * 0;
    const x = d3.scaleLinear().domain([-30, TEND + 30]).range([10, W - 10]); const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} 170`).style('height', '170px');
    for (let y = 1938; y <= 1945; y++) { svg.append('line').attr('class', 'gl').attr('x1', x(d2t(y + '-01-01'))).attr('x2', x(d2t(y + '-01-01'))).attr('y1', 0).attr('y2', 150); svg.append('text').attr('x', x(d2t(y + '-01-01')) + 2).attr('y', 166).text(y); }
    const placed = []; const tip = chartTip(box);
    const dot = (c, t, s, lab) => { let y = s === 'X' ? 110 : 40; while (placed.some(p => Math.abs(p[0] - x(t)) < 7 && Math.abs(p[1] - y) < 7)) y += s === 'X' ? -8 : 8; placed.push([x(t), y]);
      svg.append('circle').attr('cx', x(Math.max(0, t))).attr('cy', y).attr('r', 3.6).attr('fill', s === 'X' ? 'var(--x)' : 'var(--a)').style('cursor', 'pointer').on('pointermove', ev => { const r = box.getBoundingClientRect(); placeTip(tip, box, ev.clientX - r.left, ev.clientY - r.top, `<b>${esc(c.n)}</b><br>${esc(lab)} ${esc(dstr(t))}`); }).on('pointerleave', () => tip.hidden = true).on('click', () => go('country/' + c.c)); };
    for (const c of J) { dot(c, d2t(c.join), c.side, c.side === 'X' ? 'Axis from' : 'Allied from'); if (c.sw) dot(c, d2t(c.sw.d), c.sw.to, 'Changed sides'); }
    svg.append('text').attr('x', 10).attr('y', 14).text('Allies ↓').attr('fill', 'var(--a)'); svg.append('text').attr('x', 10).attr('y', 146).text('Axis ↑').attr('fill', 'var(--x)'); }
  sortable($('#ctab'), C, [{t: 'Country', k: 'n', h: c => `<a href="#country/${c.c}">${esc(c.n)}</a>`}, {t: 'Side', f: c => SIDE[c.side] + (c.sw ? ' → ' + SIDE[c.sw.to] : '')}, {t: 'Entered the war', k: 'join', h: c => c.join ? esc(dstr(d2t(c.join))) : '—'},
    {t: 'Population 1939', n: 1, f: c => c.pop39}, {t: 'Mobilized', n: 1, f: c => hi(c.mob), h: c => fmt(c.mob)}, {t: 'Military dead', n: 1, f: c => hi(c.mil), h: c => fmt(c.mil)}, {t: 'Civilian dead', n: 1, f: c => hi(c.civ), h: c => fmt(c.civ)}, {t: '% of population', n: 1, f: c => hi(c.pctPop), h: c => c.pctPop ? (Array.isArray(c.pctPop) ? c.pctPop.map(v => v?.toFixed(1)).join('–') : c.pctPop) + '%' : '—'}], {sort: 5, href: c => '#country/' + c.c, csv: 'ww2-countries'});
};

VIEWS.people = async M => {
  M.innerHTML = '<p class="loading band">Loading people…</p>';
  const P = await loadPeople(); const cur = P.filter(p => p.cur);
  M.innerHTML = section('pv', `<h2>The people</h2><p>${cur.length} leaders and commanders with short biographies, and ${(P.length - cur.length).toLocaleString()} more people whose Wikidata entries tie them to the war, ranked by how many Wikipedias write about them.</p>
  <div class="ctl m-ctl"><input id="pq" type="search" placeholder="Filter by name or role" aria-label="Filter people"><select id="pside" aria-label="Side"><option value="">Both sides and neutrals</option><option value="A">Allies</option><option value="X">Axis</option><option value="N">Neutral</option></select><select id="pc" aria-label="Country"><option value="">Every country</option>${[...new Set(cur.map(p => p.c))].sort().map(c => `<option value="${c}">${esc(cName(c))}</option>`).join('')}</select></div>
  <div class="cards" id="pcards"></div><h3 class="mt-l">Everyone else</h3><div id="ptab"></div>`);
  const draw = () => { const q = snorm($('#pq').value), s = $('#pside').value, c = $('#pc').value;
    const L = cur.filter(p => (!s || p.side === s) && (!c || p.c === c) && (!q || snorm(p.n + ' ' + p.role).includes(q)));
    $('#pcards').innerHTML = L.map(p => `<a class="card" href="#person/${p.id}"><h3>${esc(p.n)}</h3><p><span class="dot" style="background:${p.side === 'X' ? 'var(--x)' : p.side === 'A' ? 'var(--a)' : 'var(--neut)'}"></span>${esc(cName(p.c))} · ${esc(p.role || '')}</p><p>${esc((p.born || '').slice(0, 4))}–${esc((p.died || '').slice(0, 4))}${p.fate ? ' · ' + esc(p.fate) : ''}</p></a>`).join('') || '<p class="note">No one matches.</p>';
    const W = P.filter(p => !p.cur && (!q || snorm(p.n + ' ' + (p.desc || '')).includes(q)));
    sortable($('#ptab'), W, [{t: 'Name', k: 'n', h: p => `<a href="#person/${p.id}">${esc(p.n)}</a>`}, {t: 'Description', f: p => p.desc || ''}, {t: 'Country', f: p => p.cn || ''}, {t: 'Born', f: p => (p.born || '').slice(0, 4)}, {t: 'Died', f: p => (p.died || '').slice(0, 4)}, {t: 'Wikipedias', n: 1, k: 'sl'}], {sort: 5, href: p => '#person/' + p.id, per: 50}); };
  for (const id of ['pq', 'pside', 'pc']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
};

/* the war at sea */
VIEWS.navy = async M => {
  M.innerHTML = '<p class="loading band">Loading 19,000 ship losses…</p>';
  const SH = await loadShips(); const ser = await loadSeries(); const at = ser.atlantic;
  const war = SH.filter(s => (!S.th || s.th === S.th) && yrOK(s.t0));
  const byC = d3.rollups(war, v => v.length, s => s.c).sort((a, b) => b[1] - a[1]);
  const uboat = war.filter(s => /^U-\d/.test(s.by || ''));
  const months = d3.rollups(war, v => [v.length, sum(v, s => s.grt)], s => tISO(s.t0).slice(0, 7)).sort();
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The war at sea</p><h2>${war.length.toLocaleString()} ships lost, ${fmtM(sum(war, s => s.grt))} gross tons of shipping</h2>
  <p>Every wartime loss in Wikipedia's monthly lists of shipwrecks, September 1939 to September 1945: merchant ships, warships, submarines, trawlers and small craft of every navy, each with its date, flag, cause and, where the list gives one, its position and the attacker.</p>
  ${figs([[war.filter(s => s.c === 'T').length.toLocaleString(), 'torpedoed'], [war.filter(s => s.c === 'B').length.toLocaleString(), 'bombed from the air'], [war.filter(s => s.c === 'M').length.toLocaleString(), 'mined'], [uboat.length.toLocaleString(), 'sunk by named U-boats'], [fmt(sum(war, s => s.dead)), 'deaths recorded in the lists']], 'figs')}</div></section>
  ${section('nv', `<div class="two"><div><h3>Ships lost each month</h3><div id="nmon"></div>${legend([{n: 'Ships, by the lists', c: 'var(--ship)'}])}<p class="note">Click a month to see it on the war map.</p></div><div><h3>The Battle of the Atlantic: Allied tonnage lost against U-boats sunk</h3><div id="natl"></div>${legend([{n: 'Allied and neutral merchant tonnage lost (thousand GRT)', c: 'var(--ship)'}, {n: 'U-boats lost (×10)', c: 'var(--x)'}])}<p class="note">Monthly merchant tonnage lost to all causes in all theaters (Roskill); U-boat losses by month are approximate.</p></div></div>
  <div class="two mt-l"><div><h3>Where they went down</h3><div id="nmap" class="mapbox" style="aspect-ratio:16/9"></div><p class="note">Every ship with a position, coloured by flag side (blue Allied, red-brown Axis, grey neutral). Positions taken from a place named in the text, not coordinates, are faded.</p></div>
  <div><h3>How they were lost</h3><div id="ncause"></div><h3 class="mt-m">Flags</h3><div id="nflag"></div></div></div>
  <div class="two mt-l"><div><h3>The most destructive submarines</h3><p class="note">By ships sunk in these lists.</p><div id="nsub"></div></div><div><h3>The deadliest sinkings</h3><div id="ndead"></div></div></div>
  <h3 class="mt-l">Every ship lost</h3><div class="ctl m-ctl"><input id="nq" type="search" placeholder="Filter by ship, flag or attacker" aria-label="Filter ships"><select id="ncs" aria-label="Cause"><option value="">Any cause</option>${Object.entries(CAUSE).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select></div><div id="ntab"></div>${cites(at?.src)}`)}`;
  colChart($('#nmon'), months.map(([m, [n, g]]) => ({x: m, n})), [{k: 'n', n: 'Ships', c: 'var(--ship)'}], {every: 1, xf: (m, l) => l ? MONTHS[+m.slice(5) - 1] + ' ' + m.slice(0, 4) : m.slice(5) === '01' ? m.slice(0, 4) : '', pad: .05, click: r => go('war/' + r.x + '-15')});
  if (at) lineChart($('#natl'), at.months, [{n: 'Tonnage lost (thousand GRT)', c: 'var(--ship)', v: at.sunk_grt.map(v => v == null ? null : v / 1000)}, {n: 'U-boats lost ×10', c: 'var(--x)', v: (at.uboats_lost || []).map(v => v == null ? null : v * 10)}], {every: 1, xf: (m, l) => l ? MONTHS[+m.slice(5) - 1] + ' ' + m.slice(0, 4) : m.slice(5) === '01' ? m.slice(0, 4) : '', tf: v => fmt(v), area: 1});
  // map of sinkings
  { const box = $('#nmap'); const cv = document.createElement('canvas'); box.append(cv); const r = box.getBoundingClientRect(), W = r.width, H = r.height, dpr = Math.min(2, devicePixelRatio); cv.width = W * dpr; cv.height = H * dpr; cv.style.width = '100%'; cv.style.height = '100%';
    const g = cv.getContext('2d'); g.scale(dpr, dpr); const proj = d3.geoNaturalEarth1().fitExtent([[0, 0], [W, H]], {type: 'Sphere'}), path = d3.geoPath(proj, g); readCols();
    g.beginPath(); path(D.landF ??= topojson.feature(D.world, D.world.objects.countries)); g.fillStyle = COL.land; g.fill();
    for (const s of war) { if (s.la == null) continue; const p = proj([s.lo, s.la]); if (!p) continue; g.globalAlpha = s.ap ? .18 : .55; g.fillStyle = s.sd === 'X' ? COL.x : s.sd === 'N' ? COL.inc : COL.a; g.fillRect(p[0] - 1, p[1] - 1, 2.2, 2.2); } }
  $('#ncause').innerHTML = bars(byC.map(([c, n]) => ({n: CAUSE[c], v: n, c: 'var(--ship)'})));
  $('#nflag').innerHTML = bars(d3.rollups(war, v => v.length, s => s.f || 'Unknown').sort((a, b) => b[1] - a[1]).slice(0, 14).map(([f, n]) => ({n: f, v: n, c: AXF(f) ? 'var(--x)' : 'var(--a)'})));
  const subs = d3.rollups(war.filter(s => /^(U|I|RO|Ro)-\d+$/.test(s.by || '') || /^(USS|HMS|HNLMS) /.test(s.by || '') && s.c === 'T'), v => [v.length, sum(v, s => s.grt)], s => s.by).sort((a, b) => b[1][0] - a[1][0]).slice(0, 15);
  $('#nsub').innerHTML = bars(subs.map(([n, [c, g]]) => ({n, v: c, vt: c + ' ships', c: /^U-|^I-|^RO-|^Ro-/.test(n) ? 'var(--x)' : 'var(--a)'})));
  $('#ndead').innerHTML = bars(war.filter(s => s.dead).sort((a, b) => b.dead - a.dead).slice(0, 15).map(s => ({n: s.n + ' (' + dyr(s.t0) + ')', v: s.dead, h: '#ship/' + s.i, c: 'var(--red)'}))); wireBars($('#ndead'));
  const draw = () => { const q = snorm($('#nq').value), c = $('#ncs').value; const L = war.filter(s => (!c || s.c === c) && (!q || snorm(s.n + ' ' + (s.f || '') + ' ' + (s.by || '')).includes(q)));
    sortable($('#ntab'), L, [{t: 'Ship', k: 'n', h: s => `<a href="#ship/${s.i}">${esc(s.n)}</a>`}, {t: 'Date', k: 't0', h: s => esc(dshort(s.t0))}, {t: 'Flag', k: 'f'}, {t: 'Type', k: 'ty'}, {t: 'Cause', f: s => CAUSE[s.c]}, {t: 'By', k: 'by'}, {t: 'GRT', n: 1, k: 'grt'}, {t: 'Dead', n: 1, k: 'dead'}], {sort: 1, dir: 1, href: s => '#ship/' + s.i, per: 50, csv: 'ww2-ships-lost'}); };
  $('#nq').addEventListener('input', debounce(draw, 150)); $('#ncs').onchange = draw; draw();
};
const AXF = f => /Germany|Italy|Japan|Vichy|Romania|Bulgaria|Hungary|Finland|Croatia|Thailand|Manchukuo/.test(f || '');

/* the air war */
VIEWS.air = async M => {
  const ser = await loadSeries(); const bo = ser.bombing, pr = ser.prod;
  const raids = D.E.filter(e => e.k === 'A' && evOK(e));
  const bb = D.B.filter(b => (b.kind === 'air' || b.kind === 'bombing' || b.th === 'G') && bOK(b));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The air war</p><h2>${fmtM(sum(bo.total_t))} tons of bombs on Europe, and ${fmt(bo.japan_total_t)} on Japan</h2><p>The strategic bombing of cities, factories and oil; the air battles over Britain, Germany and the Pacific; and the aircraft each country built.</p>
  ${figs([[fmtM(sum(bo.raf_t)), 'tons dropped by the RAF'], [fmtM(sum(bo.usaaf_t)), 'tons dropped by the USAAF'], [fmt(sum(Object.values(pr.aircraft), v => sum(v))), 'military aircraft built by the six great powers'], [raids.length, 'air raids on the map']], 'figs')}</div></section>
  ${section('av', `<div class="two"><div><h3>Bomb tonnage on Europe by year</h3><div id="abomb"></div>${legend([{n: 'RAF', c: 'var(--cat6)'}, {n: 'USAAF', c: 'var(--u)'}])}<p class="note">${esc(bo.note || '')}</p></div><div><h3>Aircraft built each year</h3><div id="aprod"></div>${legend(Object.keys(pr.aircraft).map((c, i) => ({n: cName(c), c: natCol(c, i)})))}</div></div>
  <div class="two mt-l"><div><h3>Air battles and bombing campaigns</h3><div id="abat"></div></div><div><h3>Raids on the map</h3><div id="amap"></div><p class="note">Every air raid and bombing in the event list; click one to open it.</p></div></div>
  <h3 class="mt-l">Every air raid</h3><div id="atab"></div>${cites([...(bo.src || []), ...(pr.src || [])])}`)}`;
  colChart($('#abomb'), bo.years.map((y, i) => ({x: y, raf: bo.raf_t[i], us: bo.usaaf_t[i]})), [{k: 'raf', n: 'RAF', c: 'var(--cat6)'}, {k: 'us', n: 'USAAF', c: 'var(--u)'}]);
  lineChart($('#aprod'), pr.years, Object.entries(pr.aircraft).map(([c, v], i) => ({n: cName(c), c: natCol(c, i), v})));
  $('#abat').innerHTML = bars(bb.sort((a, b) => a.t0 - b.t0).map(b => ({n: b.n, h: '#battle/' + b.id, v: bAll(b) || 0, vt: dyr(b.t0), segs: [[bTot(b, 'A') || 0, 'var(--a)'], [bTot(b, 'X') || 0, 'var(--x)']]}))); wireBars($('#abat'));
  miniMap($('#amap'), raids.map(e => ({la: e.la, lo: e.lo, c: 'var(--sk)', r: Math.max(3, Math.min(12, Math.sqrt(e.dead || 100) / 12)), n: e.n, h: '#event/' + e.q})), {box: [-15, 0, 145, 62], h: 300});
  sortable($('#atab'), raids, [{t: 'Raid', k: 'n', h: e => evLink(e)}, {t: 'Date', k: 't0', h: e => esc(dshort(e.t0))}, {t: 'Theater', f: e => THS[e.th]}, {t: 'Dead', n: 1, k: 'dead'}], {sort: 1, dir: 1, href: e => '#event/' + e.q, csv: 'ww2-air-raids'});
};

/* the Holocaust */
VIEWS.holocaust = async M => {
  const [ser, camps] = await Promise.all([loadSeries(), loadCamps()]); const H = ser.holocaust;
  const mass = D.E.filter(e => e.k === 'M' && evOK(e));
  const jew = D.countries.filter(c => c.jew).sort((a, b) => hi(b.jew) - hi(a.jew));
  const K = d3.rollup(camps, v => v.length, c => c.k);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The Holocaust</p><h2>About six million Jews were murdered</h2><p>Nazi Germany and its collaborators murdered about six million European Jews, two of every three, along with Roma, disabled people, Soviet prisoners of war, Poles and others, in killing centres, camps and ghettos and in mass shootings across the occupied East.</p>
  ${figs([[(H.total[0] / 1e6).toFixed(1) + '–' + (H.total[1] / 1e6).toFixed(0) + ' million', 'Jewish victims'], [K.get('E') || 0, 'extermination camps'], [K.get('C') || 0, 'concentration camps and subcamps'], [(K.get('G') || 0).toLocaleString(), 'ghettos'], [mass.length, 'massacres on the map']], 'figs')}</div></section>
  ${section('hv', `<div class="two"><div><h3>Jewish victims by year</h3><div id="hyr"></div><h3 class="mt-m">How they were killed</h3><div id="hmeth"></div></div><div><h3>The killing centres</h3><div id="hcamp"></div><p class="note">${esc(H.note || '')}</p></div></div>
  <div class="two mt-l"><div><h3>The camps and ghettos</h3><div id="hmap"></div>${legend([{n: 'Extermination camp', c: 'var(--camp)'}, {n: 'Concentration camp', c: 'var(--red)'}, {n: 'Ghetto', c: 'var(--sk)'}, {n: 'Prisoner-of-war camp', c: 'var(--ex)'}])}<p class="note">Positions from Wikidata. Most ghettos have no dates there; on the war map they show for 1941–43.</p></div><div><h3>Jewish victims by country</h3><div id="hctry"></div></div></div>
  <h3 class="mt-l">Massacres and atrocities</h3><p class="note">Every massacre, mass murder and war crime in the event list, on every side and in every theater.</p><div id="hmas"></div>
  <h3 class="mt-l">Every camp and ghetto</h3><div class="ctl m-ctl"><input id="hq" type="search" placeholder="Filter by name or country" aria-label="Filter camps"><select id="hk" aria-label="Kind"><option value="">Every kind</option>${Object.entries(CAMPK).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select></div><div id="htab"></div>${cites(H.src)}`)}`;
  colChart($('#hyr'), Object.entries(H.by_year).sort((a, b) => a[0].slice(0, 4) - b[0].slice(0, 4)).map(([x, v]) => ({x, v})), [{k: 'v', n: 'Jewish victims', c: 'var(--camp)'}], {h: 220});
  $('#hmeth').innerHTML = bars(H.by_method.map(m => ({n: m.k, v: hi(m.n), vt: fmt(m.n), c: 'var(--camp)'})));
  $('#hcamp').innerHTML = bars(H.by_camp.map(m => ({n: m.k, v: hi(m.n), vt: fmt(m.n), c: 'var(--camp)'})));
  const KC = {E: 'var(--camp)', C: 'var(--red)', G: 'var(--sk)', P: 'var(--ex)', I: 'var(--neu)'};
  miniMap($('#hmap'), camps.slice().reverse().map(c => ({la: c.la, lo: c.lo, c: KC[c.k], r: c.k === 'E' ? 6 : c.k === 'C' ? 3.5 : 2.2, n: c.n, h: '#camp/' + c.q})), {box: [-2, 40, 36, 58], h: 360});
  $('#hctry').innerHTML = bars(jew.map(c => ({n: c.n, h: '#country/' + c.c, v: hi(c.jew), vt: fmt(c.jew), c: 'var(--camp)'}))); wireBars($('#hctry'));
  sortable($('#hmas'), mass, [{t: 'Event', k: 'n', h: e => evLink(e)}, {t: 'Date', k: 't0', h: e => esc(dshort(e.t0))}, {t: 'Theater', f: e => THS[e.th]}, {t: 'Dead', n: 1, k: 'dead'}], {sort: 3, href: e => '#event/' + e.q, per: 25, csv: 'ww2-massacres'});
  const draw = () => { const q = snorm($('#hq').value), k = $('#hk').value; const L = camps.filter(c => (!k || c.k === k) && (!q || snorm(c.n + ' ' + (c.c || '')).includes(q)));
    sortable($('#htab'), L, [{t: 'Name', k: 'n', h: c => `<a href="#camp/${esc(c.q)}">${esc(c.n)}</a>`}, {t: 'Kind', f: c => CAMPK[c.k]}, {t: 'Country today', k: 'c'}, {t: 'Opened', k: 'a', h: c => c.dg === 1 ? '—' : esc(c.a)}, {t: 'Closed', k: 'b', h: c => c.dg ? '—' : esc(c.b)}, {t: 'Deaths', n: 1, k: 'dead'}], {sort: 5, href: c => '#camp/' + c.q, per: 50, csv: 'ww2-camps'}); };
  $('#hq').addEventListener('input', debounce(draw, 150)); $('#hk').onchange = draw; draw();
};

/* arsenals: production */
VIEWS.arsenal = async M => {
  const ser = await loadSeries(); const pr = ser.prod, ar = ser.armies;
  const metrics = Object.keys(pr).filter(k => !['years', 'units', 'src'].includes(k) && typeof pr[k] === 'object');
  const side = c => ['DEU', 'JPN', 'ITA'].includes(c) ? 'X' : 'A';
  const tot = (m, s) => pr.years.map((y, i) => sum(Object.entries(pr[m]).filter(([c]) => side(c) === s), ([, v]) => v[i]));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Arsenals</p><h2>The Allies out-built the Axis in almost everything</h2><p>What the six great powers produced each year: aircraft, tanks, steel, coal, oil, and the size of their economies and armed forces. Choose a measure; click a country in the key to hide it.</p>
  ${figs([[fmt(sum(tot('aircraft', 'A'))), 'Allied aircraft'], [fmt(sum(tot('aircraft', 'X'))), 'Axis aircraft'], [fmt(sum(tot('tanks', 'A'))), 'Allied tanks'], [fmt(sum(tot('tanks', 'X'))), 'Axis tanks']], 'figs')}</div></section>
  ${section('arv', `<div class="ctl m-ctl"><select id="am" aria-label="Measure">${metrics.map(m => `<option value="${m}">${esc(m[0].toUpperCase() + m.slice(1))}${pr.units?.[m] ? ' (' + esc(pr.units[m]) + ')' : ''}</option>`).join('')}</select></div>
  <div class="two"><div><h3 id="amh"></h3><div id="aline"></div><div id="aleg" class="leg"></div></div><div><h3>Allies against Axis</h3><div id="aside"></div>${legend([{n: 'Allies (US, UK, USSR)', c: 'var(--a)'}, {n: 'Axis (Germany, Japan, Italy)', c: 'var(--x)'}])}</div></div>
  <div class="two mt-l"><div><h3>Men and women in uniform, in millions</h3><div id="aarm"></div>${legend(Object.keys(ar).filter(k => !['dates', 'unit', 'src'].includes(k)).map((c, i) => ({n: cName(c), c: natCol(c, i)})))}</div><div><h3>The war's totals</h3><div id="atot"></div></div></div>${cites([...(pr.src || []), ...(ar.src || [])])}`)}`;
  const hidden = new Set();
  const draw = () => { const m = $('#am').value; $('#amh').textContent = m[0].toUpperCase() + m.slice(1) + ' by country'; $('#aline').innerHTML = ''; $('#aside').innerHTML = '';
    const E = Object.entries(pr[m]); lineChart($('#aline'), pr.years, E.filter(([c]) => !hidden.has(c)).map(([c, v]) => ({n: cName(c), c: natCol(c, Object.keys(pr[m]).indexOf(c)), v})), {tf: v => fmt(v)});
    $('#aleg').innerHTML = E.map(([c], i) => `<span data-c="${c}" style="cursor:pointer;${hidden.has(c) ? 'opacity:.35' : ''}"><i style="background:${natCol(c, i)}"></i>${esc(cName(c))}</span>`).join('');
    $$('#aleg span').forEach(s => s.onclick = () => { hidden.has(s.dataset.c) ? hidden.delete(s.dataset.c) : hidden.add(s.dataset.c); draw(); });
    colChart($('#aside'), pr.years.map((y, i) => ({x: y, a: tot(m, 'A')[i], x2: tot(m, 'X')[i]})), [{k: 'a', n: 'Allies', c: 'var(--a)'}, {k: 'x2', n: 'Axis', c: 'var(--x)'}], {group: 1});
    $('#atot').innerHTML = bars(E.map(([c, v], i) => ({n: cName(c), v: sum(v), c: natCol(c, i)}))); };
  $('#am').onchange = draw; draw();
  lineChart($('#aarm'), ar.dates, Object.keys(ar).filter(k => !['dates', 'unit', 'src'].includes(k)).map((c, i) => ({n: cName(c), c: natCol(c, i), v: ar[c]})), {tf: v => v + ' million', yf: v => v + 'm'});
};

/* losses */
VIEWS.losses = async M => {
  const ser = await loadSeries(); const C = D.countries;
  const mil = [sum(C, c => c.mil?.[0]), sum(C, c => c.mil?.[1])], civ = [sum(C, c => c.civ?.[0]), sum(C, c => c.civ?.[1])];
  const top = C.filter(c => c.mil || c.civ).sort((a, b) => ((hi(b.mil) || 0) + (hi(b.civ) || 0)) - ((hi(a.mil) || 0) + (hi(a.civ) || 0)));
  const bb = D.B.filter(b => bAll(b) && bOK(b)).sort((a, b) => bAll(b) - bAll(a));
  const sv = ser.sov_losses;
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Losses</p><h2>Between ${((mil[0] + civ[0]) / 1e6).toFixed(0)} and ${((mil[1] + civ[1]) / 1e6).toFixed(0)} million dead, most of them civilians</h2><p>The deadliest war in history: soldiers killed in battle and dead of wounds, disease and captivity; civilians killed by bombing, massacre, genocide, famine and disease. Ranges are the low and high estimates in the standard sources.</p>
  ${figs([[(mil[0] / 1e6).toFixed(0) + '–' + (mil[1] / 1e6).toFixed(0) + 'm', 'military dead'], [(civ[0] / 1e6).toFixed(0) + '–' + (civ[1] / 1e6).toFixed(0) + 'm', 'civilian dead'], [pc(sum(C, c => mid(c.civ)), sum(C, c => mid(c.civ)) + sum(C, c => mid(c.mil))), 'of the dead were civilians'], [cName(top[0]?.c), 'lost the most people']], 'figs')}</div></section>
  ${section('lv', `<div class="two"><div><h3>Dead by country</h3>${legend([{n: 'Military', c: 'var(--red)'}, {n: 'Civilian', c: 'var(--wnd)'}])}<div id="lc"></div></div><div><h3>Dead as a share of the population</h3><div id="lp"></div><h3 class="mt-l">Soviet military losses by year</h3><div id="lsov"></div><p class="note">${esc(sv?.note || '')}</p></div></div>
  <div class="two mt-l"><div><h3>The costliest principal battles</h3>${legend([{n: 'Allied losses', c: 'var(--a)'}, {n: 'Axis losses', c: 'var(--x)'}])}<div id="lb"></div><p class="note">Killed, wounded, missing and captured, high end of the range.</p></div><div><h3>Losses in the principal battles, year by year</h3><div id="ly"></div>${legend([{n: 'Allied', c: 'var(--a)'}, {n: 'Axis', c: 'var(--x)'}])}<p class="note">Each battle's losses are counted in the year it began.</p></div></div>${cites(sv?.src)}`)}`;
  $('#lc').innerHTML = bars(top.slice(0, 25).map(c => ({n: c.n, h: '#country/' + c.c, v: (hi(c.mil) || 0) + (hi(c.civ) || 0), segs: [[hi(c.mil) || 0, 'var(--red)'], [hi(c.civ) || 0, 'var(--wnd)']], vt: fmtM((hi(c.mil) || 0) + (hi(c.civ) || 0))}))); wireBars($('#lc'));
  $('#lp').innerHTML = bars(C.filter(c => c.pctPop).sort((a, b) => hi(b.pctPop) - hi(a.pctPop)).slice(0, 15).map(c => ({n: c.n, h: '#country/' + c.c, v: hi(c.pctPop), vt: hi(c.pctPop).toFixed(1) + '%', c: c.side === 'X' ? 'var(--x)' : 'var(--a)'}))); wireBars($('#lp'));
  if (sv) colChart($('#lsov'), sv.periods.map((p, i) => ({x: p.slice(0, 4), v: sv.irrecoverable[i]})), [{k: 'v', n: 'Irrecoverable losses', c: 'var(--red)'}], {h: 200});
  $('#lb').innerHTML = bars(bb.slice(0, 20).map(b => ({n: b.n, h: '#battle/' + b.id, v: bAll(b), segs: [[bTot(b, 'A') || 0, 'var(--a)'], [bTot(b, 'X') || 0, 'var(--x)']], vt: fmtM(bAll(b))}))); wireBars($('#lb'));
  const yrs = d3.range(1937, 1946); colChart($('#ly'), yrs.map(y => ({x: y, a: sum(D.B.filter(b => dyr(b.t0) === y), b => bTot(b, 'A')), x2: sum(D.B.filter(b => dyr(b.t0) === y), b => bTot(b, 'X'))})), [{k: 'a', n: 'Allied', c: 'var(--a)'}, {k: 'x2', n: 'Axis', c: 'var(--x)'}], {group: 1});
};

/* who won, and why */
VIEWS.patterns = async M => {
  const B = D.B.filter(bOK);
  const ratio = B.filter(b => hi(b.strA) && hi(b.strX) && b.w);
  const bigWin = ratio.filter(b => (hi(b.strA) > hi(b.strX)) === (b.w === 'A') && b.w !== 'I').length;
  const decided = ratio.filter(b => b.w !== 'I').length;
  M.innerHTML = section('pt', `<h2>Who won, and why</h2><p>The Axis won most of the principal battles of 1939–41 and almost none after 1943. Bigger armies usually won, but not always; attackers did better early in the war, defenders later.</p>
  ${figs([[pc(bigWin, decided), 'of decided battles were won by the side with more men'], [D.B.filter(b => b.w === 'X' && dyr(b.t0) <= 1941).length + ' / ' + D.B.filter(b => dyr(b.t0) <= 1941).length, 'Axis wins, 1937–41'], [D.B.filter(b => b.w === 'X' && dyr(b.t0) >= 1943).length + ' / ' + D.B.filter(b => dyr(b.t0) >= 1943).length, 'Axis wins, 1943–45']])}
  <div class="two"><div><h3>Results by year</h3><div id="py"></div>${legend([{n: 'Allied victory', c: 'var(--a)'}, {n: 'Axis victory', c: 'var(--x)'}, {n: 'Inconclusive', c: 'var(--inc)'}])}</div><div><h3>Results by theater</h3><div id="pth"></div></div></div>
  <div class="two mt-l"><div><h3>Did the bigger army win?</h3><div id="psc" class="chartbox"></div><p class="note">Each dot is a battle: across, how many times larger the Allied force was than the Axis one (log scale); up, the loss ratio, Axis losses per Allied loss. Colour is the winner.</p></div><div><h3>The turning points</h3><div id="pturn"></div></div></div>
  <h3 class="mt-l">Results by kind of battle</h3><div id="pk"></div>`);
  const yr = d3.range(1937, 1946).map(y => { const bs = B.filter(b => dyr(b.t0) === y); return {x: y, a: bs.filter(b => b.w === 'A').length, x2: bs.filter(b => b.w === 'X').length, i: bs.filter(b => b.w === 'I').length}; });
  colChart($('#py'), yr, [{k: 'a', n: 'Allied', c: 'var(--a)'}, {k: 'x2', n: 'Axis', c: 'var(--x)'}, {k: 'i', n: 'Inconclusive', c: 'var(--inc)'}], {click: r => { S.yr = String(r.x); $('#gyr').value = S.yr; filterNote(); go('battles'); }});
  const segs = bs => [[bs.filter(b => b.w === 'A').length, 'var(--a)'], [bs.filter(b => b.w === 'X').length, 'var(--x)'], [bs.filter(b => b.w === 'I').length, 'var(--inc)']];
  $('#pth').innerHTML = bars(Object.keys(TH).map(k => { const bs = B.filter(b => b.th === k); return {n: TH[k], v: bs.length, segs: segs(bs), vt: bs.length ? pc(bs.filter(b => b.w === 'A').length, bs.length) + ' Allied' : ''}; }).filter(r => r.v));
  $('#pk').innerHTML = bars([...d3.group(B, b => b.kind)].map(([k, bs]) => ({n: k, v: bs.length, segs: segs(bs), vt: pc(bs.filter(b => b.w === 'A').length, bs.length) + ' Allied'})).sort((a, b) => b.v - a.v));
  { const box = $('#psc'); const W = box.clientWidth || 440, H = 300, m = {l: 44, r: 10, t: 10, b: 30}; const pts = ratio.filter(b => bTot(b, 'A') && bTot(b, 'X'));
    const x = d3.scaleLog().domain([.05, 20]).range([m.l, W - m.r]).clamp(true), y = d3.scaleLog().domain([.02, 50]).range([H - m.b, m.t]).clamp(true);
    const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).style('height', H + 'px');
    for (const v of [.1, 1, 10]) { svg.append('line').attr('class', 'gl').attr('x1', x(v)).attr('x2', x(v)).attr('y1', m.t).attr('y2', H - m.b); svg.append('text').attr('x', x(v)).attr('y', H - 12).attr('text-anchor', 'middle').text(v === 1 ? 'equal' : v + '×'); }
    for (const v of [.1, 1, 10]) { svg.append('line').attr('class', 'gl').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(v)).attr('y2', y(v)); svg.append('text').attr('x', m.l - 4).attr('y', y(v) + 4).attr('text-anchor', 'end').text(v + '×'); }
    const tip = chartTip(box);
    svg.append('g').selectAll('circle').data(pts).join('circle').attr('cx', b => x(hi(b.strA) / hi(b.strX))).attr('cy', b => y(bTot(b, 'X') / bTot(b, 'A'))).attr('r', 5).attr('fill', b => winCol(b.w)).attr('opacity', .8).style('cursor', 'pointer')
      .on('pointermove', (ev, b) => { const r = box.getBoundingClientRect(); placeTip(tip, box, ev.clientX - r.left, ev.clientY - r.top, `<b>${esc(b.n)}</b><br>Allied ${fmt(b.strA)} vs Axis ${fmt(b.strX)}<br>${esc(WIN[b.w])}`); }).on('pointerleave', () => tip.hidden = true).on('click', (ev, b) => go('battle/' + b.id)); }
  $('#pturn').innerHTML = `<ul class="ticker">${D.B.filter(b => b.turn).sort((a, b) => a.t0 - b.t0).map(b => `<li data-h="#battle/${b.id}"><i style="background:${winCol(b.w)}"></i><span>${esc(b.n)}</span><b>${esc(dstr(b.t0, {month: true}))}</b></li>`).join('')}</ul>`;
  $$('#pturn li').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};

/* how sure are we? */
VIEWS.sources = async M => {
  const B = D.B.filter(b => b.figs && b.figs.length > 1 && bOK(b));
  const spread = (b, s) => { const v = b.figs.map(f => hi(f[s])).filter(v => v); if (v.length < 2) return null; return [d3.min(v), d3.max(v)]; };
  const rows = B.map(b => ({b, A: spread(b, 'A'), X: spread(b, 'X')})).filter(r => r.A || r.X);
  const ratio = r => Math.max(r.A ? r.A[1] / r.A[0] : 1, r.X ? r.X[1] / r.X[0] : 1);
  rows.sort((a, b) => ratio(b) - ratio(a));
  const countries = D.countries.filter(c => c.mil && c.mil[1] && c.mil[0] && c.mil[1] / c.mil[0] > 1.15).sort((a, b) => b.mil[1] / b.mil[0] - a.mil[1] / a.mil[0]);
  M.innerHTML = section('sv', `<h2>How sure are we? The sources often disagree</h2><p>Casualty figures for the Second World War are estimates. Records burned or were never kept; armies counted their own losses differently (some include the lightly wounded, some only the dead); and post-war politics pushed numbers up or down. For ${rows.length} principal battles the data give two or more estimates; here is how far apart they are.</p>
  <div class="why"><h4>Why the numbers differ</h4><ul><li><b>What is counted.</b> "Losses" may mean killed only, killed and missing, or every man out of action including the sick and captured. Soviet "irrecoverable" losses include the missing and captured.</li><li><b>Which dates.</b> A battle's limits are drawn differently: Kursk alone, or Kursk with the counter-offensives that followed.</li><li><b>Who counted.</b> Each side's own records were usually best for its own losses and worst for the enemy's; the Soviet totals were revised several times after 1989.</li></ul></div>
  <div class="two mt-m"><div><h3>Where the estimates disagree most</h3><div id="sbars"></div><p class="note">Each bar runs from the lowest to the highest estimate for one side, as a multiple of the lowest.</p></div><div><h3>Countries' military dead: low and high estimates</h3><div id="sct"></div></div></div>
  <h3 class="mt-l">Every battle with more than one estimate</h3><div id="stab"></div>`);
  $('#sbars').innerHTML = bars(rows.slice(0, 20).map(r => ({n: r.b.n, h: '#battle/' + r.b.id, v: ratio(r), vt: ratio(r).toFixed(1) + '×', c: 'var(--hl)'}))); wireBars($('#sbars'));
  $('#sct').innerHTML = bars(countries.slice(0, 20).map(c => ({n: c.n, h: '#country/' + c.c, v: c.mil[1], segs: [[c.mil[0], 'var(--red)'], [c.mil[1] - c.mil[0], 'var(--wnd)']], vt: fmt(c.mil)}))); wireBars($('#sct'));
  sortable($('#stab'), rows, [{t: 'Battle', f: r => r.b.n, h: r => bLink(r.b)}, {t: 'Estimates', n: 1, f: r => r.b.figs.length}, {t: 'Allied range', f: r => r.A?.[0], h: r => r.A ? fmt(r.A) : '—'}, {t: 'Axis range', f: r => r.X?.[0], h: r => r.X ? fmt(r.X) : '—'}, {t: 'Spread', n: 1, f: ratio, h: r => ratio(r).toFixed(1) + '×'}], {sort: 4, href: r => '#battle/' + r.b.id});
};

/* all events */
VIEWS.events = async M => {
  M.innerHTML = section('ev', `<h2>Every recorded event</h2><p>${D.E.length.toLocaleString()} battles, operations, sieges, air raids, massacres and uprisings with a date and a place, from Wikidata, plus the principal battles. Use the side menu to filter by theater or year.</p>
  <div class="ctl m-ctl"><input id="eq" type="search" placeholder="Filter by name" aria-label="Filter events"><select id="ek" aria-label="Kind"><option value="">Every kind</option>${Object.entries(KINDP).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select></div>
  <div class="two"><div><h3>Events by kind</h3><div id="ekb"></div></div><div><h3>Events by month</h3><div id="emon"></div></div></div><div id="etab" class="mt-m"></div>`);
  const draw = () => { const q = snorm($('#eq').value), k = $('#ek').value; const L = D.E.filter(e => evOK(e) && (!k || e.k === k) && (!q || snorm(e.n).includes(q)));
    $('#ekb').innerHTML = bars(d3.rollups(L, v => v.length, e => e.k).sort((a, b) => b[1] - a[1]).map(([k, n]) => ({n: KINDP[k], v: n, c: `var(${KCOLV[k]})`})));
    $('#emon').innerHTML = ''; const mo = d3.rollups(L.filter(e => e.t0 >= 0), v => v.length, e => tISO(e.t0).slice(0, 7)).sort(); colChart($('#emon'), mo.map(([x, v]) => ({x, v})), [{k: 'v', n: 'Events', c: 'var(--red)'}], {h: 200, pad: .05, every: 1, xf: (m, l) => l ? MONTHS[+m.slice(5) - 1] + ' ' + m.slice(0, 4) : m.slice(5) === '01' ? m.slice(0, 4) : '', click: r => go('war/' + r.x + '-15')});
    sortable($('#etab'), L, [{t: 'Event', k: 'n', h: e => evLink(e)}, {t: 'Began', k: 't0', h: e => esc(dshort(e.t0))}, {t: 'Ended', k: 't1', h: e => e.t1 !== e.t0 ? esc(dshort(e.t1)) : ''}, {t: 'Kind', f: e => KIND[e.k]}, {t: 'Theater', f: e => THS[e.th]}, {t: 'Dead', n: 1, f: e => e.dead || (e.b ? bAll(e.b) : null)}], {sort: 1, dir: 1, href: e => e.b ? '#battle/' + e.b.id : '#event/' + e.q, per: 50, csv: 'ww2-events'}); };
  $('#eq').addEventListener('input', debounce(draw, 150)); $('#ek').onchange = draw; draw();
};

/* on this day */
VIEWS.day = async (M, arg) => {
  const now = new Date(); let md = /^\d\d-\d\d$/.test(arg) ? arg : String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  const [ch, sh] = await Promise.all([loadChron().catch(() => []), loadShips()]);
  const m = +md.slice(0, 2), d = +md.slice(3);
  const isDay = t => { const x = tDate(t); return x.getUTCMonth() + 1 === m && x.getUTCDate() === d; };
  const ev = D.E.filter(e => e.t0 != null && isDay(e.t0)); const news = ch.filter(c => isDay(c.t)); const ships = sh.filter(s => !s.dp && isDay(s.t0));
  const ongoing = D.B.filter(b => { for (let y = 1937; y <= 1945; y++) { const t = d2t(`${y}-${md}`); if (t != null && b.t0 < t && b.t1 >= t) return true; } return false; });
  M.innerHTML = section('dv', `<h2 id="dayh">On this day: ${d} ${MONTHS[m - 1]}</h2><div class="ctl m-ctl"><button id="dprev">← Day before</button><input type="date" id="dpick" value="1942-${md}" min="1937-01-01" max="1945-12-31" aria-label="Pick a day"><button id="dnext">Day after →</button></div>
  <div class="two"><div><h3>What began on ${d} ${MONTHS[m - 1]}</h3>${ev.length ? `<ul class="ticker">${ev.map(e => `<li data-h="#${e.b ? 'battle/' + e.b.id : 'event/' + e.q}"><i style="background:var(${KCOLV[e.k]})"></i><span>${esc(e.n)}</span><b>${dyr(e.t0)}</b></li>`).join('')}</ul>` : '<p class="note">No battles began on this day.</p>'}
  <h3 class="mt-m">Under way on ${d} ${MONTHS[m - 1]}</h3><ul class="ticker">${ongoing.map(b => `<li data-h="#battle/${b.id}"><i style="background:${winCol(b.w)}"></i><span>${esc(b.n)}</span><b>${dyr(b.t0)}</b></li>`).join('') || '<li class="nocur"><span class="note">None.</span></li>'}</ul></div>
  <div><h3>The day's news, year by year</h3><ul class="news ticker chron">${news.map(c => `<li data-h="#war/${tISO(c.t)}"><span><b>${dyr(c.t)}</b> ${esc(c.x)}</span></li>`).join('') || '<li class="nocur"><span class="note">Nothing in the chronology.</span></li>'}</ul>
  <h3 class="mt-m">${ships.length} ships lost on ${d} ${MONTHS[m - 1]}</h3><ul class="ticker">${ships.slice(0, 40).map(s => `<li data-h="#ship/${s.i}"><i style="background:var(--ship)"></i><span>${esc(s.n)} <small>${esc(s.f || '')}, ${esc(CAUSE[s.c])}</small></span><b>${dyr(s.t0)}</b></li>`).join('')}</ul>${ships.length > 40 ? `<p class="note">and ${ships.length - 40} more.</p>` : ''}</div></div>`);
  $$('#dv li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
  const step = k => { const x = new Date(Date.UTC(2000, m - 1, d + k)); go('day/' + String(x.getUTCMonth() + 1).padStart(2, '0') + '-' + String(x.getUTCDate()).padStart(2, '0')); };
  $('#dprev').onclick = () => step(-1); $('#dnext').onclick = () => step(1); $('#dpick').onchange = e => go('day/' + e.target.value.slice(5));
};

/* places today */
VIEWS.today = async M => {
  const s = await loadSites(); const K = {G: 'War cemetery', R: 'Memorial', U: 'Museum or museum ship', F: 'Fortification, base or airfield', W: 'Wreck'};
  const KC = {G: 'var(--cat4)', R: 'var(--hl)', U: 'var(--u)', F: 'var(--ex)', W: 'var(--ship)'};
  M.innerHTML = section('tv', `<h2>The war today: cemeteries, wrecks, bunkers and museums</h2><p>${s.length.toLocaleString()} places with coordinates that Wikidata ties to the war: Commonwealth War Graves and other cemeteries, memorials, museum ships, the bunkers of the Atlantic Wall and the wrecks that divers still visit.</p>
  <div id="tmap"></div>${legend(Object.entries(K).map(([k, n]) => ({n, c: KC[k]})))}<div id="ttab" class="mt-m"></div>`);
  const pts = s.map(r => ({q: r[0], n: r[1], k: r[2], la: r[3], lo: r[4], wiki: r[5], desc: r[6], ty: r[7]}));
  miniMap($('#tmap'), pts.map(p => ({la: p.la, lo: p.lo, c: KC[p.k], r: 2.6, n: p.n})), {box: [-130, -45, 180, 70], h: 420});
  sortable($('#ttab'), pts, [{t: 'Place', k: 'n', h: p => p.wiki ? wlink(p.wiki, p.n) : esc(p.n)}, {t: 'Kind', f: p => K[p.k]}, {t: 'Wikidata type', k: 'ty'}, {t: 'Description', k: 'desc'}], {sort: 1, dir: 1, per: 50, csv: 'ww2-places-today'});
};

/* data library */
VIEWS.library = async M => {
  const L = [
    ['events.json', 'Events', `${D.E.length.toLocaleString()} dated, geolocated battles, operations, sieges, air raids, massacres and uprisings`, 'Wikidata items that are part of, or whose conflict is, the Second World War, plus items of those kinds dated July 1937–September 1945 with coordinates; lead paragraphs from English Wikipedia.', 'q (Wikidata id), n name, s/e start/end date, la/lo position, k kind, th theater, dead (Wikidata number of deaths), wiki, desc, camp (part of), img'],
    ['battles.json', 'Principal battles', `${D.B.length} principal battles and operations`, 'Compiled for this site from the standard histories (Wikipedia infoboxes and their sources: Krivosheev, Glantz, Frieser, Frank, Ellis, Clodfelter and others); each record cites its sources.', 'id, n, s/e, la/lo, th, camp, w winner, kind, allies/axis country codes, cA/cX commanders, strA/strX strengths, tanks, aircraft, losA/losX {k killed, w wounded, m missing, c captured, t total}, figs (other estimates), res, sig, turn, src'],
    ['ships.json', 'Ships lost', '19,000+ ships sunk, wrecked, scuttled or captured, Sept 1939–Sept 1945', 'Parsed from Wikipedia\'s monthly "List of shipwrecks in …" pages; entries flagged as war losses. Positions from the coordinates given, or estimated from the first place or sea named.', 'd date, n ship, f flag, la/lo, ap (0 exact, 1 from a named place, 2 from a sea), grt tonnage, c cause, by attacker, dead, desc, ty ship type, sd flag side, th theater'],
    ['camps.json', 'Camps and ghettos', '1,800+ extermination, concentration and prisoner-of-war camps and ghettos', 'Wikidata; dates and death tolls of the principal camps from the USHMM Holocaust Encyclopedia. dg marks dates assumed by type.', 'q, n, la/lo, k kind, a opened, b closed, dg, dead, c country today, wiki, desc'],
    ['countries.json', 'Countries', `${D.countries.length} belligerents and neutrals`, 'Population, mobilization, military and civilian dead, Holocaust victims, entry into the war (Wikipedia "World War II casualties" and its sources: Ellis, Overmans, Krivosheev, USHMM, Harrison).', 'c code, n, num ISO numeric, side, join, sw switch, end, pop39, mob, mil, civ, jew, wia, pow, pctPop, gdp38, note, src'],
    ['control.json', 'Who held what, and the fronts', 'Status of every country by date; front lines on six fronts; outlines of the Axis-held areas', 'Hand-digitised for this site from standard campaign atlases (Wikipedia campaign maps, the West Point atlas). Approximate.', 'countries[{num, n, st[{a, b, s}]}], fronts{eastern, italy, west, nafrica, china, burma: [{d, line}]}, japan[{d, poly}], axisEurope[{d, poly}]'],
    ['series.json', 'Numbers over time', 'Production, the Battle of the Atlantic, bombing, Soviet losses, the Holocaust, armed forces', 'Harrison (1998), Ellis (1993), Roskill, USSBS, Krivosheev (1997), Hilberg (2003).', 'prod{years, aircraft, tanks, steel, coal, oil, gdp}, atlantic{months, sunk_grt, uboats_lost}, bombing, sov_losses, holocaust, armies'],
    ['chron.json', 'Chronology', '10,000+ dated entries', 'Wikipedia "Timeline of World War II (1939)"–"(1945)" and the month-by-month pages "July 1937"–"September 1945" (war-related entries only).', '[date, text]'],
    ['battles2.json', 'More battles', '500+ further battles, sieges, landings, naval actions and raids', 'Compiled for this site from standard histories, written from memory and not checked item by item; figures only where standard.', 'same fields as battles.json'],
    ['units.json', 'Military units', '5,600+ army groups, armies, corps, divisions, brigades, regiments and squadrons', 'Wikidata: military-unit items with a Second World War conflict (P607); country, branch, parent, commanders, battles.', 'id, n, d, ty, c, br, f, x, p[[id, n]], k, cmd, war, hq, w, img'],
    ['moves.json', 'Troop movements', '360+ army groups, fronts, armies, fleets, corps and divisions with dated positions', 'Compiled for this site from the official histories and campaign atlases; positions approximate and not checked one by one.', 'forces[{id, n, side, c, kind, parent, cmd[{n, a, b}], st[{d, la, lo, note}], src}]'],
    ['tactical/*.json', 'Battle maps', '10 battles hour by hour: units, tracks, front lines, phases', 'Compiled for this site from the standard battle histories cited in each file; coordinates approximate.', 'id, n, box, start, end, phases[{t, h, txt}], units[{id, n, side, kind, cmd, track[{t, la, lo, s}]}], lines, places, src'],
    ['politics.json', 'Politics, diplomacy and the home front', '550+ dated entries, 1933–1946', 'Written for this site from standard references (Dear & Foot, USHMM); not checked item by item.', 'id, n, d, la, lo, k, c[], txt, wiki, src'],
    ['equipment.json', 'Weapons and equipment', '418 tanks, guns, aircraft and warships', 'Standard published figures written for this site, not checked item by item; ranges where sources disagree.', 'id, n, c, cat, first, built, crew, weight_t, speed_kmh, range_km, armour_mm, armament, note, wiki, src'],
    ['people.json, wpeople.json', 'People', 'Curated leaders and commanders, plus everyone Wikidata ties to the war with 25+ Wikipedia articles', 'Biographies written for this site; Wikidata.', 'id, n, wiki, c, side, role, born, died, battles, bio, fate'],
    ['stories.json', 'Stories and the guided tour', '15 scroll-driven stories and a 25-stop tour', 'Written for this site.', 'stories[{id, t, when, dek, ch[{h, a, b, box, mark, txt}]}], tour[{d, box, mark, txt}]'],
    ['fronts.json', 'Front lines over time', '490+ front lines on eight fronts, every two weeks while they moved', 'Hand-drawn from campaign atlases, from memory; in-between frames are straight-line blends.', 'note, src, lines[{d, th, k, pts, v, i}]'],
    ['oob.json', 'Orders of battle', 'Both sides of the 20 mapped battles, 360+ formations', 'Compiled for this site from the battle histories, from memory.', '{battle id: {sides[{side, name, cmdr, str, units[{n, kind, cmd, parent, uq, fid}]}], src}}'],
    ['awards.json', 'Gallantry awards', '15,500 awards of the Medal of Honor, Victoria Cross, George Cross, Knight\'s Cross, Hero of the Soviet Union, Virtuti Militari and others', 'Wikidata (award received, P166).', 'awards[{id, q, n, c, grade}], rec[{q, n, a, w, d, c, br}]'],
    ['subs.json', 'Submarines', '2,180 submarines of every navy, 50 U-boat aces, monthly Atlantic losses', 'Wikipedia lists of U-boats and submarines, Wikidata, uboat.net monthly figures.', 'boats[{id, n, c, type, comm, fate, fd, la, lo, cmd, sunk, grt, pat, w, fl}], aces, monthly[{m, allied_lost_ships, allied_lost_grt, uboats_lost, uboats_operational}]'],
    ['economy.json', 'The war economy', 'Production by country and year, GDP, resources, Lend-Lease', 'Wikipedia (Harrison; Military production during WWII; Lend-Lease); tanks, artillery, ships and resources by year from Overy and Ellis, from memory (ver:0).', 'prod[{c, y, cat, v, unit}], gdp, gdpx, res, restot, labour, lendlease{routes, recip, items}'],
    ['casualties.json, aces.json', 'Casualties over time; air aces', 'German and Soviet dead by year, month and front, Japanese dead by area, civilian deaths in 34 cities; 1,070 aces of 15 nations', 'Wikipedia (Overmans, Krivosheev, Japanese Ministry of Health; lists of WWII aces).', 'byYear, byFront, monthly, cities, branch; aces[{n, c, kills, unit, ac, fate, w}], strength, losses'],
    ['homefront.json, intel.json, documents.json', 'Home fronts, intelligence, documents', 'Rations, mobilisation, women at work, internment camps, 82 posters; 39 codebreaking, spy and deception items; 23 key documents and 119 photographs', 'Written for this site from standard histories (v:0); posters and photographs from Wikimedia Commons.', 'rations, mob, women, intern, evac, posters; items[{id, n, k, d, e, txt, w}]; docs[{id, n, d, txt, ex, w, ws}], photos[{f, thumb, d, desc, by, lic, th}]'],
    ['occupation.json, pows.json', 'Occupation, the Holocaust and prisoners of war', 'Jewish victims by country, Holocaust shootings, deportations, occupation regimes, resistance, reprisals; prisoner totals and death rates, camps and death marches', 'Written for this site from standard references (Dawidowicz, USHMM, Overmans, Krivosheev); 21 records checked against Wikipedia (v:1), the rest from memory.', 'victims, massacres, transports, reinhard, liberation, regimes, resistance, reprisals; totals[{captor, captive, taken, died}], camps, marches'],
    ['sites.json', 'Places today', 'War cemeteries, memorials, museums, fortifications and wrecks', 'Wikidata.', '[q, n, kind, la, lo, wiki, desc, type]'],
  ];
  M.innerHTML = section('lib', `<h2>Every table in the collection</h2><p>All the data behind this site, as JSON files you can download and use. Each table's source and fields are listed; see <a href="#about">About the data</a> for how they were made.</p>
  <div class="scroll"><table class="data"><thead><tr><th>File</th><th>Contents</th><th>Source</th><th>Fields</th></tr></thead><tbody>${L.map(([f, t, n, s, fl]) => `<tr><td>${f.split(', ').map(x => `<a href="data/${x}" download>${esc(x)}</a>`).join('<br>')}<br><b>${esc(t)}</b></td><td>${esc(n)}</td><td>${esc(s)}</td><td class="fs-s">${esc(fl)}</td></tr>`).join('')}</tbody></table></div>`);
};

VIEWS.about = async M => {
  M.innerHTML = section('ab', `<h2>How this was built</h2>
  <p><b>Events.</b> ${D.E.length.toLocaleString()} dated events with coordinates come from <a href="https://www.wikidata.org/">Wikidata</a>: every item that is part of the Second World War or one of its campaigns, or whose conflict is the war, plus every battle, military operation, siege, air raid, massacre and uprising with a place and a date between July 1937 and September 1945. Their kinds come from Wikidata's classes; the theater is assigned from the position and date. Descriptions are the lead paragraphs of the English Wikipedia articles (CC BY-SA 4.0).</p>
  <p><b>Principal battles.</b> ${D.B.length} battles and operations compiled for this site with both sides' commanders, strengths and losses from the standard histories, each citing its sources, and with other estimates where they disagree (see <a href="#sources">How sure are we?</a>). The war map links them to the Wikidata events by their Wikipedia articles. Losses are killed, wounded, missing and captured unless a note says otherwise; Soviet figures are usually Krivosheev's "irrecoverable" and "sanitary" losses.</p>
  <p><b>Ships.</b> Every war loss in Wikipedia's monthly <i>List of shipwrecks</i> pages from September 1939 to September 1945. Where the entry gives coordinates they are used; otherwise the ship is placed at the first port, cape or island named, or failing that the middle of the sea named, with a small scatter so ships at the same place do not hide each other. The detail panel and "Fade guessed positions" switch mark these. Cause, attacker, tonnage and deaths are read from the text and will sometimes be wrong.</p>
  <p><b>Who held what.</b> The map's shading shows each country's status (Axis, occupied, partly occupied, Allied, liberated, neutral) by date on modern borders. The dashed red lines are the fronts and the hatched areas the Axis-held parts of the Soviet Union, China and the Pacific, hand-digitised from campaign atlases at key dates and interpolated between them. They are approximate and leave out pockets and beachheads.</p>
  <p><b>Camps.</b> Wikidata's extermination camps, Nazi concentration camps and subcamps, ghettos and prisoner-of-war camps. Most ghettos have no dates in Wikidata, so on the map they are shown from 1941 to 1943; the principal camps' dates and death tolls are from the USHMM.</p>
  <p><b>Countries, production and series.</b> Population, mobilization and dead from Wikipedia's <i>World War II casualties</i> table and its sources; production from Harrison and Ellis; the Battle of the Atlantic from Roskill; bombing from the US Strategic Bombing Survey; Soviet losses from Krivosheev; the Holocaust from Hilberg and the USHMM.</p>
  <p><b>Chronology.</b> The day's news on the map is from Wikipedia's <i>Timeline of World War II</i> pages, year by year.</p>
  <p><b>Base map.</b> Natural Earth 1:50m countries via <a href="https://github.com/topojson/world-atlas">world-atlas</a>, on modern borders.</p>
  <p><b>Caveats.</b> Curated figures were compiled from the standard sources but not every one has been checked against the original; treat them as the commonly cited values, and see each record's sources. Wikidata coverage is uneven: the Eastern Front and the Pacific are well covered, China much less so.</p>
  <p>Built in the same way as the <a href="../civilwar/">Civil War explorer</a>. The scripts that build the data are in the <a href="https://github.com/parthpatelc34/parthpatelc34.github.io/tree/main/ww2/tools">tools folder</a>.</p>`);
};
