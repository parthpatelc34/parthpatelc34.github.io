/* the submarine war */
async function loadSubs() { if (D.SB) return D.SB; const s = await getJSON('data/subs.json').catch(() => ({boats: [], aces: [], monthly: []}));
  s.boats.forEach(b => { b.t0 = d2t(b.comm && b.comm.length >= 7 ? b.comm : null); b.tf = d2t(b.fd && b.fd.length >= 7 ? b.fd : null); });
  s.byId = Object.fromEntries(s.boats.map(b => [b.id, b])); s.byName = Object.fromEntries(s.boats.map(b => [b.n, b])); return D.SB = s; }
/* helpers other views can use: link a boat by name ("U-47", "USS Tang") or by fleet.json Wikidata id */
const subHref = (s, n) => { const b = s?.byName[n] || s?.boats.find(x => x.fl === n); return b ? '#subs/' + b.id : null; };
const SUBNAT = ['DEU', 'USA', 'GBR', 'ITA', 'JPN', 'FRA', 'SUN'];
const FK = {sunk: 'Sunk', scuttled: 'Scuttled', missing: 'Missing', captured: 'Captured', surrendered: 'Surrendered', decommissioned: 'Paid off or survived', other: 'Other or not recorded'};
const subCol = c => ['DEU', 'ITA', 'JPN'].includes(c) ? 'var(--x)' : 'var(--a)';
function subMonthChart(box, M) {
  box.classList.add('chartbox'); const W = box.clientWidth || 640, H = 320, m = {t: 14, r: 44, b: 26, l: 54}, mid0 = m.t + (H - m.t - m.b) * .64;
  const x = d3.scaleBand().domain(M.map(r => r.m)).range([m.l, W - m.r]).padding(.12);
  const yg = d3.scaleLinear().domain([0, d3.max(M, r => r.allied_lost_grt)]).nice().range([mid0, m.t]);
  const yu = d3.scaleLinear().domain([0, d3.max(M, r => r.uboats_lost)]).nice().range([mid0, H - m.b]);
  const yc = d3.scaleLinear().domain([0, d3.max(M, r => r.uboats_operational) || 1]).nice().range([mid0, m.t]);
  const svg = d3.select(box).append('svg').attr('class', 'chart').attr('viewBox', `0 0 ${W} ${H}`).style('height', H + 'px').attr('role', 'img').attr('aria-label', 'Allied tonnage sunk by U-boats and U-boats lost, by month');
  svg.append('g').selectAll('line').data(yg.ticks(4)).join('line').attr('class', 'gl').attr('x1', m.l).attr('x2', W - m.r).attr('y1', yg).attr('y2', yg);
  svg.append('g').selectAll('text').data(yg.ticks(4)).join('text').attr('x', m.l - 6).attr('y', d => yg(d) + 4).attr('text-anchor', 'end').text(d3.format('~s'));
  svg.append('g').selectAll('text').data(yu.ticks(3).filter(d => d)).join('text').attr('x', m.l - 6).attr('y', d => yu(d) + 4).attr('text-anchor', 'end').text(d => d);
  svg.append('g').selectAll('text').data(yc.ticks(4)).join('text').attr('x', W - m.r + 6).attr('y', d => yc(d) + 4).attr('fill', 'var(--ink)').attr('opacity', .6).text(d => d);
  svg.append('g').selectAll('rect').data(M).join('rect').attr('x', r => x(r.m)).attr('width', x.bandwidth()).attr('y', r => yg(r.allied_lost_grt)).attr('height', r => mid0 - yg(r.allied_lost_grt)).attr('fill', 'var(--a)');
  svg.append('g').selectAll('rect').data(M).join('rect').attr('x', r => x(r.m)).attr('width', x.bandwidth()).attr('y', mid0).attr('height', r => yu(r.uboats_lost) - mid0).attr('fill', 'var(--x)');
  svg.append('path').attr('d', d3.line().x(r => x(r.m) + x.bandwidth() / 2).y(r => yc(r.uboats_operational))(M)).attr('fill', 'none').attr('stroke', 'var(--ink)').attr('stroke-width', 1.5).attr('stroke-dasharray', '4 3').attr('opacity', .7);
  svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', mid0).attr('y2', mid0).attr('stroke', 'var(--ink)');
  svg.append('g').selectAll('text').data(M.filter(r => r.m.endsWith('-01'))).join('text').attr('x', r => x(r.m)).attr('y', H - 6).text(r => r.m.slice(0, 4));
  svg.append('text').attr('x', m.l + 4).attr('y', m.t + 10).attr('font-size', 11).text('Allied tonnage sunk by U-boats (GRT)');
  svg.append('text').attr('x', m.l + 4).attr('y', H - m.b - 4).attr('font-size', 11).text('U-boats lost');
  const tip = chartTip(box);
  svg.on('pointermove', ev => { const [px] = d3.pointer(ev); const r = M[Math.floor((px - m.l) / x.step())]; if (!r) { tip.hidden = true; return; }
    placeTip(tip, box, (x(r.m) + x.bandwidth()) * box.clientWidth / W, 10, `<b>${MONTHS[+r.m.slice(5) - 1]} ${r.m.slice(0, 4)}</b><br>${fmt(r.allied_lost_ships)} ships sunk, ${fmt(r.allied_lost_grt)} GRT<br>${fmt(r.uboats_lost)} U-boats lost<br>${fmt(r.uboats_operational)} U-boats in commission<br>${r.uboats_lost ? fmt(r.allied_lost_grt / r.uboats_lost) + ' GRT sunk per U-boat lost' : 'No U-boats lost'}`); })
    .on('pointerleave', () => tip.hidden = true);
}
VIEWS.subs = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading the submarine war…</p>';
  const S = await loadSubs(), B = S.boats, MO = S.monthly; const sel = arg && S.byId[arg];
  const de = B.filter(b => b.c === 'DEU'), deLost = de.filter(b => ['sunk', 'missing', 'captured'].includes(b.fk));
  const yr = y => MO.filter(r => r.m.startsWith(y)); const peak = [...MO].sort((a, b) => b.allied_lost_grt - a.allied_lost_grt)[0];
  const nat = SUBNAT.map(c => { const bs = B.filter(b => b.c === c); return {c, n: bs.length, lost: bs.filter(b => ['sunk', 'missing', 'captured', 'scuttled'].includes(b.fk)).length, grt: sum(bs, b => b.grt), sunk: sum(bs, b => b.sunk), pos: bs.filter(b => b.la != null).length}; }).filter(r => r.n);
  const pts = B.filter(b => b.la != null);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The war under the sea</p><h2>${fmt(B.length)} submarines, from the U-boat packs to the American war on Japanese shipping</h2>
  <p>Germany's U-boats came close to cutting Britain's lifeline in 1941 and 1942, and then lost the Battle of the Atlantic in a few weeks in May 1943. In the Pacific, American submarines sank most of Japan's merchant fleet. This page follows every boat it can: when it was commissioned, what it sank, who commanded it and how it was lost.</p>
  ${figs([[fmt(de.length), 'German U-boats'], [fmt(deLost.length), 'U-boats sunk, missing or captured'], [fmtM(sum(MO, r => r.allied_lost_grt)), 'tons (GRT) of shipping sunk by U-boats'], [fmt(sum(MO, r => r.allied_lost_ships)), 'ships sunk by U-boats']], 'figs')}</div></section>
  ${section('sbv', `${sel ? '<div id="sbd"></div>' : ''}
  <h3>The Atlantic exchange, month by month</h3><div id="sbm"></div>${legend([{n: 'Allied tonnage sunk by U-boats', c: 'var(--a)'}, {n: 'U-boats lost', c: 'var(--x)'}, {n: 'U-boats in commission (dashed, right scale)', c: 'var(--ink)'}])}
  <p class="note">The worst month was ${MONTHS[+peak.m.slice(5) - 1]} ${peak.m.slice(0, 4)}, when U-boats sank ${fmt(peak.allied_lost_ships)} ships of ${fmt(peak.allied_lost_grt)} tons. In May 1943 ${fmt(MO.find(r => r.m === '1943-05')?.uboats_lost)} U-boats were lost, and Dönitz pulled his packs out of the North Atlantic. Ships sunk counts every ship sunk or written off by U-boats in all seas, warships included; damaged ships are left out. "In commission" counts boats commissioned and not yet lost, including training boats, so it is far higher than the number at sea.</p>
  <h3 class="mt-l">Where the boats were lost</h3><div id="sbmap" class="mapbox" style="aspect-ratio:2/1"></div><p class="note">${fmt(pts.length)} boats with a known loss position. Red-brown for Axis boats, blue for Allied. Click one for its story.</p>
  <div class="two mt-l"><div><h3>The U-boat aces</h3><div id="sbace"></div><p class="note">Merchant tonnage sunk, as listed by Wikipedia from uboat.net. Warships and damaged ships are not counted.</p></div>
  <div><h3>The deadliest boats</h3><div id="sbtop"></div><p class="note">German boats by ships sunk and written off; American boats by the postwar JANAC assessment, which is lower than wartime claims.</p></div></div>
  <h3 class="mt-l">By navy</h3><div id="sbnat"></div>
  <h3 class="mt-l">Every boat</h3><div class="ctl m-ctl"><input id="sbq" type="search" placeholder="Filter by boat, type or commander" aria-label="Filter boats"><select id="sbc" aria-label="Navy"><option value="">Every navy</option>${nat.map(r => `<option value="${r.c}">${esc(cName(r.c))} (${r.n})</option>`).join('')}</select><select id="sbf" aria-label="Fate"><option value="">Every fate</option>${Object.entries(FK).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></div><div id="sbt"></div>
  ${cites(['Wikipedia: List of German U-boats in World War II (1–599 and 600–4712); List of World War II U-boat commanders; List of submarines of World War II; List of most successful American submarines in World War II (JANAC figures); individual boat articles for patrols and loss positions', 'Wikidata: commissioning dates and positions', 'uboat.net (Guðmundur Helgason): Ships hit by U-boats, by month; Chart of U-boat losses 1939–1945', 'https://uboat.net/fates/losses/chart.htm'])}`)}`;
  subMonthChart($('#sbm'), MO);
  $('#sbace').innerHTML = bars(S.aces.slice(0, 15).map(a => ({n: a.n, v: a.grt, vt: fmt(a.grt) + ' GRT', c: 'var(--x)', h: a.boats?.[0] && S.byName[a.boats[0]] ? '#subs/' + S.byName[a.boats[0]].id : null, html: `${esc(a.n)} <small>${esc((a.boats || []).join(', '))}</small>`}))); wireBars($('#sbace'));
  $('#sbtop').innerHTML = bars([...B].filter(b => b.grt).sort((a, b) => b.grt - a.grt).slice(0, 15).map(b => ({n: b.n, v: b.grt, vt: fmt(b.grt) + ' GRT', c: subCol(b.c), h: '#subs/' + b.id}))); wireBars($('#sbtop'));
  const nt = $('#sbnat'); sortable(nt, nat, [{t: 'Navy', k: 'c', h: r => cLink(r.c), f: r => cName(r.c)}, {t: 'Boats listed', k: 'n', n: 1}, {t: 'Lost', k: 'lost', n: 1}, {t: 'Ships sunk (where known)', k: 'sunk', n: 1}, {t: 'Tonnage sunk (where known)', k: 'grt', n: 1}, {t: 'Loss positions', k: 'pos', n: 1}], {sort: 1, per: 20});
  // map
  const box = $('#sbmap'), bb = box.getBoundingClientRect(), W = bb.width || 900, H = bb.height || 450;
  const proj = d3.geoNaturalEarth1().fitExtent([[0, 0], [W, H]], {type: 'MultiPoint', coordinates: [[-95, 72], [150, -40], [-60, -40], [160, 60]]}), path = d3.geoPath(proj);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;background:var(--sea)"><path d="${D.world ? path(D.landF ??= topojson.feature(D.world, D.world.objects.countries)) : ''}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>${pts.map(b => { const p = proj([b.lo, b.la]); return p ? `<circle data-id="${b.id}" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${b === sel ? 7 : 2.6 + Math.sqrt(b.grt || 0) / 120}" fill="${subCol(b.c)}" fill-opacity="${sel ? (b === sel ? 1 : .15) : .5}" stroke="${b === sel ? 'var(--ink)' : 'var(--bg)'}" stroke-width="${b === sel ? 2 : .4}" style="cursor:pointer"><title>${esc(b.n)}${b.fd ? ', ' + esc(b.fd) : ''}</title></circle>` : ''; }).join('')}</svg>`;
  $$('#sbmap circle').forEach(c => c.onclick = () => go('subs/' + c.dataset.id));
  if (sel) { const a = S.aces.filter(x => (x.boats || []).includes(sel.n));
    $('#sbd').innerHTML = `<div class="mb-l"><p class="kick">${esc(cName(sel.c))} · ${esc(sel.type || 'submarine')}</p><h3>${esc(sel.n)}</h3>
    <p>${sel.comm ? 'Commissioned ' + esc(sel.comm.length >= 10 ? dstr(d2t(sel.comm)) : sel.comm) + '. ' : ''}${sel.fate ? esc(sel.fate) + (sel.fd && !sel.fate.includes(sel.fd.slice(0, 4)) ? ', ' + esc(sel.fd.length >= 10 ? dstr(d2t(sel.fd)) : sel.fd) : '') + '.' : sel.fd ? 'Out of service ' + esc(sel.fd) + '.' : ''}${sel.la != null ? ` Lost at ${sel.la.toFixed(2)}, ${sel.lo.toFixed(2)}.` : ''}</p>
    ${figs([[sel.sunk != null ? fmt(sel.sunk) : '—', 'ships sunk'], [sel.grt != null ? fmt(sel.grt) : '—', 'tons sunk (GRT and warship tons)'], [sel.pat != null ? fmt(sel.pat) : '—', 'patrols'], [sel.dam != null ? fmt(sel.dam) : '—', 'ships damaged']])}
    ${sel.cmd ? `<p><b>Commanders:</b> ${sel.cmd.map(esc).join(', ')}</p>` : ''}${a.length ? `<p><b>Aces who commanded her:</b> ${a.map(x => `${esc(x.n)} (${fmt(x.grt)} GRT in all${x.kia ? ', killed in action' : ''})`).join('; ')}</p>` : ''}
    <p class="note">${esc(sel.src)}${sel.v ? '' : ' (from memory, unchecked)'}</p>
    <p>${wlink('https://en.wikipedia.org/wiki/' + encodeURIComponent(sel.w.replace(/ /g, '_')), 'Wikipedia ↗')}${sel.fd && sel.fd.length >= 10 ? ` · <a href="#war/${sel.fd}">See the day on the war map</a>` : ''} · <a href="#subs">All boats</a></p></div>`; }
  const draw = () => { const q = snorm($('#sbq').value), c = $('#sbc').value, f = $('#sbf').value;
    sortable($('#sbt'), B.filter(b => (!c || b.c === c) && (!f || b.fk === f) && (!q || snorm([b.n, b.type, ...(b.cmd || [])].join(' ')).includes(q))), [
      {t: 'Boat', k: 'n', h: b => `<a href="#subs/${b.id}">${esc(b.n)}</a>`, f: b => b.n.replace(/\d+/, d => d.padStart(5, '0'))}, {t: 'Navy', f: b => cName(b.c)}, {t: 'Type', k: 'type'},
      {t: 'Commissioned', k: 'comm'}, {t: 'Fate', f: b => FK[b.fk] || ''}, {t: 'Date', k: 'fd'}, {t: 'Ships sunk', k: 'sunk', n: 1}, {t: 'Tonnage', k: 'grt', n: 1}, {t: 'Patrols', k: 'pat', n: 1}],
      {sort: 7, href: b => '#subs/' + b.id, per: 60, csv: 'submarines'}); };
  for (const id of ['sbq', 'sbc', 'sbf']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
  if (sel) $('#sbd').scrollIntoView({block: 'start'});
};
