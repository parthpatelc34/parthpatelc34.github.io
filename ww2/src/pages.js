/* ---------- detail pages ---------- */
const hav = (a, b) => { const R = 6371, r = Math.PI / 180, dLa = (b.la - a.la) * r, dLo = (b.lo - a.lo) * r; const x = Math.sin(dLa / 2) ** 2 + Math.cos(a.la * r) * Math.cos(b.la * r) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); };
const commons = (f, w = 320) => f ? `https://commons.wikimedia.org/wiki/Special:FilePath/${encodeURIComponent(decodeURIComponent(f))}?width=${w}` : null;
function personLink(name) { const id = slug(name); const P = D.PI?.[id]; return P ? `<a href="#person/${id}">${esc(name)}</a>` : esc(name); }
function nearby(o, km = 250, days = 0) { const t0 = o.t0 - days, t1 = (o.t1 ?? o.t0) + days; return D.E.filter(e => e !== o.ev && e !== o && e.la != null && e.t0 != null && e.t0 <= t1 && (e.t1 ?? e.t0) >= t0 && hav(o, e) < km); }
function lossTable(b) {
  const rows = [['Strength', b.strA, b.strX], ['Tanks', b.tanksA, b.tanksX], [/aircraft[^.]*lost/i.test(b.note || '') ? 'Aircraft lost' : 'Aircraft', b.aircraftA, b.aircraftX], ['Killed', b.losA?.k, b.losX?.k], ['Wounded', b.losA?.w, b.losX?.w], ['Missing', b.losA?.m, b.losX?.m], ['Captured', b.losA?.c, b.losX?.c], ['Total losses', b.losA?.t ?? (bTot(b, 'A') || null), b.losX?.t ?? (bTot(b, 'X') || null)]].filter(r => r[1] != null || r[2] != null);
  return `<div class="tw"><table><thead><tr><th></th><th class="n cu">Allies</th><th class="n cc">Axis</th></tr></thead><tbody>${rows.map(([n, a, x]) => `<tr><th>${n}</th><td class="n">${fmt(a)}</td><td class="n">${fmt(x)}</td></tr>`).join('')}</tbody></table></div>`;
}
VIEWS.battle = async (M, id) => { const _r = await battleCore(M, id); if (_r !== false) battleExtra(M, id); };
const battleCore = async (M, id) => {
  const b = D.BI[id]; if (!b) return VIEWS.notfound(M); const tac = (await loadTacIndex()).some(x => x.id === id);
  await loadPeople().catch(() => {}); const st = await loadStories(); const sh = await loadShips().catch(() => []);
  const near = nearby(b, 300, 3).slice(0, 40);
  const sunk = sh.filter(s => s.la != null && s.t0 >= b.t0 && s.t0 <= b.t1 && hav(b, s) < 400);
  const inStories = st.stories.filter(s => s.ch.some(c => markKeys(c.mark).has(b.id)));
  const sibs = D.B.filter(x => x.camp && x.camp === b.camp && x !== b).sort((a, c) => a.t0 - c.t0);
  const desc = b.ev?.desc;
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">${esc(TH[b.th] || '')}${b.camp ? ' · <a href="#campaign/' + encodeURIComponent(b.camp) + '">' + esc(b.camp) + '</a>' : ''}</p><h2>${esc(b.n)}</h2>${tac ? `<p><a class="herobtn" href="#tactical/${id}">Watch the battle hour by hour →</a></p>` : ''}<p>${badge(b.w)} ${esc(dRange(b.t0, b.t1))}${b.turn ? ' · <b>a turning point</b>' : ''}</p><p class="big">${esc(b.res || '')}</p>
  <p><a class="btnlink" style="margin:0" href="#war/${tISO(b.t0)}">See it on the war map</a> ${b.wiki ? ' &nbsp;' + wlink(b.wiki, 'Wikipedia article') : ''}</p></div></section>
  ${section('bp', `<div class="two"><div><h3>What happened</h3><p>${esc(b.sig || '')}</p>${desc ? `<p class="note">${esc(desc)}</p>` : ''}${b.note && !/^aircraft fields/i.test(b.note) ? `<p class="warn">${esc(b.note)}</p>` : ''}
  <h3 class="mt-m">The two sides</h3><dl><dt>Allies</dt><dd>${(b.allies || []).map(cLink).join(', ') || '—'}</dd><dt>Axis</dt><dd>${(b.axis || []).map(cLink).join(', ') || '—'}</dd><dt>Allied commanders</dt><dd>${(b.cA || []).map(personLink).join(', ') || '—'}</dd><dt>Axis commanders</dt><dd>${(b.cX || []).map(personLink).join(', ') || '—'}</dd></dl>
  <h3 class="mt-m">Forces and losses</h3>${lossTable(b)}
  ${b.figs?.length ? `<h3 class="mt-m">What different sources say</h3><div class="tw"><table><thead><tr><th>Source</th><th class="n">Allied losses</th><th class="n">Axis losses</th><th>Note</th></tr></thead><tbody>${b.figs.map(f => `<tr><th>${esc(f.src)}</th><td class="n">${fmt(f.A)}</td><td class="n">${fmt(f.X)}</td><td class="fs-s">${esc(f.note || '')}</td></tr>`).join('')}</tbody></table></div><p class="note"><a href="#sources">Why the sources disagree</a></p>` : ''}
  </div><div><div id="bmap"></div><p class="note">The battle (ringed) and the other recorded actions within 300 km while it was fought${sunk.length ? `; triangles are the ${sunk.length} ships sunk nearby` : ''}.</p>
  ${near.length ? `<h3 class="mt-m">Actions around it</h3><ul class="ticker">${near.slice(0, 20).map(e => `<li data-h="#${e.b ? 'battle/' + e.b.id : 'event/' + e.q}"><i style="background:var(${KCOLV[e.k]})"></i><span>${esc(e.n)}</span><b>${esc(dshort(e.t0))}</b></li>`).join('')}</ul>` : ''}
  ${sunk.length ? `<h3 class="mt-m">Ships lost nearby</h3><ul class="ticker">${sunk.slice(0, 20).map(s => `<li data-h="#ship/${s.i}"><i style="background:var(--ship)"></i><span>${esc(s.n)} <small>${esc(s.f || '')}</small></span><b>${esc(dshort(s.t0))}</b></li>`).join('')}</ul>${sunk.length > 20 ? `<p class="note">and ${sunk.length - 20} more.</p>` : ''}` : ''}
  ${inStories.length ? `<h3 class="mt-m">Read it in a story</h3><ul>${inStories.map(s => `<li><a href="#story/${s.id}">${esc(s.t)}</a></li>`).join('')}</ul>` : ''}
  ${sibs.length ? `<h3 class="mt-m">Elsewhere in the campaign</h3><ul class="ticker">${sibs.map(x => `<li data-h="#battle/${x.id}"><i style="background:${winCol(x.w)}"></i><span>${esc(x.n)}</span><b>${esc(dstr(x.t0, {month: true}))}</b></li>`).join('')}</ul>` : ''}
  </div></div>${cites(b.src)}`)}`;
  const pts = [{la: b.la, lo: b.lo, c: winCol(b.w), r: 9, n: b.n, lab: shortName(b.n)}, ...near.map(e => ({la: e.la, lo: e.lo, c: `var(${KCOLV[e.k]})`, r: 4, n: e.n, h: '#' + (e.b ? 'battle/' + e.b.id : 'event/' + e.q)})), ...sunk.map(s => ({la: s.la, lo: s.lo, c: 'var(--ship)', r: 3, n: s.n, h: '#ship/' + s.i}))];
  miniMap($('#bmap'), pts, {pad: 2.5, labels: 1, h: 340});
  $$('#bp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};
VIEWS.event = async (M, q) => { await loadImages();
  const e = D.EI[q]; if (!e) return VIEWS.notfound(M); if (e.b) return go('battle/' + e.b.id);
  const near = nearby(e, 200, 7).slice(0, 30);
  M.innerHTML = section('ep', `<p class="kick">${esc(KIND[e.k] || 'Event')} · ${esc(TH[e.th] || '')}</p><h2 class="fs-hero">${esc(e.n)}</h2><p class="big">${esc(dRange(e.t0, e.t1))}${e.camp ? ` · part of ${esc(e.camp)}` : ''}</p>
  <div class="two"><div>${(e.img ||= D.IMG[wtitle(e.wiki)]) ? `<img class="thumb" src="${esc(commons(e.img.replace(/^.*FilePath\//, ''), 500))}" alt="" loading="lazy" onerror="this.remove()">` : ''}<p>${esc(e.desc || 'No description.')}</p>${e.dead ? `<p><b>${fmt(e.dead)}</b> dead, according to Wikidata.</p>` : ''}
  <p><a class="btnlink" style="margin:0" href="#war/${tISO(e.t0)}">See it on the war map</a> &nbsp;${wlink(e.wiki, 'Wikipedia article')} · <a href="https://www.wikidata.org/wiki/${esc(e.q)}" target="_blank" rel="noopener">Wikidata ${esc(e.q)}</a></p>
  ${near.length ? `<h3 class="mt-m">Other actions nearby at the time</h3><ul class="ticker">${near.map(x => `<li data-h="#${x.b ? 'battle/' + x.b.id : 'event/' + x.q}"><i style="background:${x.b ? winCol(x.b.w) : `var(${KCOLV[x.k]})`}"></i><span>${esc(x.n)}</span><b>${esc(dshort(x.t0))}</b></li>`).join('')}</ul>` : ''}</div><div><div id="emap"></div></div></div>`);
  miniMap($('#emap'), [{la: e.la, lo: e.lo, c: `var(${KCOLV[e.k]})`, r: 8, n: e.n, lab: shortName(e.n)}, ...near.map(x => ({la: x.la, lo: x.lo, c: 'var(--neu)', r: 4, n: x.n, h: '#' + (x.b ? 'battle/' + x.b.id : 'event/' + x.q)}))], {pad: 3, labels: 1, h: 320});
  $$('#ep li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};
VIEWS.campaign = async (M, n) => {
  const bs = D.B.filter(b => b.camp === n).sort((a, b) => a.t0 - b.t0); if (!bs.length) return VIEWS.notfound(M);
  const t0 = bs[0].t0, t1 = d3.max(bs, b => b.t1); const ev = D.E.filter(e => !e.b && (e.camp === n || (e.t0 >= t0 && e.t0 <= t1 && bs.some(b => hav(b, e) < 120))));
  M.innerHTML = section('cp', `<p class="kick">Campaign · ${esc(TH[bs[0].th] || '')}</p><h2 class="fs-hero">${esc(n)}</h2><p class="big">${esc(dRange(t0, t1))}</p>
  ${figs([[bs.length, 'principal battles'], [ev.length, 'other recorded actions'], [fmt(sum(bs, b => bTot(b, 'A'))), 'Allied losses'], [fmt(sum(bs, b => bTot(b, 'X'))), 'Axis losses']])}
  <div class="two"><div><div id="cmap"></div><p class="note">The line joins the principal battles in date order; it is not a route.</p></div><div><h3>Principal battles</h3><ul class="ticker">${bs.map(b => `<li data-h="#battle/${b.id}"><i style="background:${winCol(b.w)}"></i><span>${esc(b.n)}</span><b>${esc(dshort(b.t0))}</b></li>`).join('')}</ul>
  ${ev.length ? `<h3 class="mt-m">Other actions</h3><ul class="ticker">${ev.slice(0, 40).map(e => `<li data-h="#event/${e.q}"><i style="background:var(${KCOLV[e.k]})"></i><span>${esc(e.n)}</span><b>${esc(dshort(e.t0))}</b></li>`).join('')}</ul>` : ''}</div></div>`);
  miniMap($('#cmap'), [...ev.map(e => ({la: e.la, lo: e.lo, c: 'var(--neu)', r: 3, n: e.n, h: '#event/' + e.q})), ...bs.map(b => ({la: b.la, lo: b.lo, c: winCol(b.w), r: 7, n: b.n, h: '#battle/' + b.id, lab: shortName(b.n)}))], {pad: 2, labels: bs.length < 14, h: 380});
  // line through battles
  $$('#cp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};
VIEWS.country = async (M, c) => {
  const C = D.C[c]; if (!C) return VIEWS.notfound(M);
  const P = await loadPeople().catch(() => []);
  const bs = D.B.filter(b => (b.allies || []).includes(c) || (b.axis || []).includes(c)).sort((a, b) => a.t0 - b.t0);
  const ppl = P.filter(p => p.c === c && p.cur);
  const ser = await loadSeries(); const pr = ser.prod;
  const prodRows = pr && pr.aircraft[c] ? Object.keys(pr).filter(k => pr[k]?.[c]) : [];
  const sh = await loadShips().catch(() => []); const lost = sh.filter(s => s.f && s.f.startsWith(C.n.split(' ')[0]));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">${esc(SIDE[C.side])}${C.sw ? ' → ' + esc(SIDE[C.sw.to]) + ' from ' + esc(dstr(d2t(C.sw.d))) : ''}</p><h2>${esc(C.n)}</h2><p>${esc(C.note || '')}</p>
  ${figs([[fmtM(C.pop39), 'population in 1939'], [fmt(C.mob), 'mobilized'], [fmt(C.mil), 'military dead', 1], [fmt(C.civ), 'civilian dead', 1], ...(C.jew ? [[fmt(C.jew), 'Jewish victims of the Holocaust', 1]] : []), ...(C.pctPop ? [[(Array.isArray(C.pctPop) ? C.pctPop.map(v => v?.toFixed(1)).join('–') : C.pctPop) + '%', 'of the population died']] : [])], 'figs')}</div></section>
  ${section('ctp', `<div class="two"><div><dl><dt>Entered the war</dt><dd>${C.join ? esc(dstr(d2t(C.join))) : '—'}</dd>${C.sw ? `<dt>Changed sides</dt><dd>${esc(dstr(d2t(C.sw.d)))}: ${esc(C.sw.note || '')}</dd>` : ''}${C.end ? `<dt>War ended</dt><dd>${esc(dstr(d2t(C.end)))}</dd>` : ''}${C.wia ? `<dt>Wounded</dt><dd>${fmt(C.wia)}</dd>` : ''}${C.pow ? `<dt>Prisoners of war</dt><dd>${fmt(C.pow)}</dd>` : ''}${C.gdp38 ? `<dt>GDP 1938</dt><dd>$${fmt(C.gdp38)} billion (1990 dollars)</dd>` : ''}${lost.length ? `<dt>Ships lost under its flag</dt><dd>${fmt(lost.length)}, ${fmtM(sum(lost, s => s.grt))} GRT</dd>` : ''}</dl>
  ${prodRows.length ? `<h3 class="mt-m">War production</h3><div class="tw"><table><thead><tr><th></th>${pr.years.map(y => `<th class="n">${y}</th>`).join('')}</tr></thead><tbody>${prodRows.map(k => `<tr><th>${esc(k)}</th>${pr[k][c].map(v => `<td class="n">${fmt(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : ''}
  ${ppl.length ? `<h3 class="mt-m">Leaders and commanders</h3><ul>${ppl.map(p => `<li><a href="#person/${p.id}">${esc(p.n)}</a> <span class="note">${esc(p.role || '')}</span></li>`).join('')}</ul>` : ''}</div>
  <div><div id="ctmap"></div><h3 class="mt-m">${bs.length} principal battles</h3><ul class="ticker">${bs.map(b => `<li data-h="#battle/${b.id}"><i style="background:${winCol(b.w)}"></i><span>${esc(b.n)}</span><b>${dyr(b.t0)}</b></li>`).join('') || '<li class="nocur"><span class="note">None in the list.</span></li>'}</ul></div></div>${cites(C.src)}`)}`;
  miniMap($('#ctmap'), bs.map(b => ({la: b.la, lo: b.lo, c: winCol(b.w), r: 5, n: b.n, h: '#battle/' + b.id})), {box: bs.length ? null : [-170, -50, 180, 75], pad: 4, h: 300});
  $$('#ctp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};
VIEWS.person = async (M, id) => {
  const P = await loadPeople(); const p = D.PI[id]; if (!p) return VIEWS.notfound(M);
  const pm = (p.battles || []).map(markOf).filter(Boolean); const bs = pm.filter(m => m.b).map(m => m.b); const pev = pm.filter(m => !m.b);
  const cmd = D.B.filter(b => [...(b.cA || []), ...(b.cX || [])].some(n => slug(n) === id) && !bs.includes(b));
  const all = [...bs, ...cmd].sort((a, b) => a.t0 - b.t0);
  const W = all.filter(b => b.w === (p.side === 'X' ? 'X' : 'A')).length, L = all.filter(b => b.w && b.w !== 'I' && b.w !== (p.side === 'X' ? 'X' : 'A')).length;
  M.innerHTML = section('pp', `<p class="kick">${esc(p.c ? cName(p.c) : p.cn || '')}${p.side ? ' · ' + esc(SIDE[p.side]) : ''}</p><h2 class="fs-hero">${esc(p.n)}</h2><p class="big">${esc(p.role || p.desc || '')}</p>
  <div class="two"><div>${p.img ? `<img class="thumb" src="${esc(commons(p.img, 300))}" alt="${esc(p.n)}" loading="lazy" onerror="this.remove()">` : ''}<dl>${p.rank ? `<dt>Rank</dt><dd>${p.rank.map(esc).join(', ')}</dd>` : ''}${p.br ? `<dt>Service</dt><dd>${p.br.map(esc).join(', ')}</dd>` : ''}${p.war?.length ? `<dt>Fought in</dt><dd>${p.war.map(w => { const m = markOf(slug(w)); return m ? `<a href="${m.h}">${esc(w)}</a>` : esc(w); }).join(', ')}</dd>` : ''}<dt>Born</dt><dd>${esc(p.born || '—')}</dd><dt>Died</dt><dd>${esc(p.died || '—')}</dd>${(await loadAwards().catch(() => null)) ? awardsFor(id) || (p.q ? awardsFor(p.q) : '') : ''}${p.fate ? `<dt>Fate</dt><dd>${esc(p.fate)}</dd>` : ''}</dl><p>${esc(p.bio || '')}</p>
  <p>${wlink(p.wiki, 'Wikipedia article')}</p>${all.length ? `<p>In the principal battles listed: <b>${W}</b> won, <b>${L}</b> lost.</p>` : ''}</div>
  <div>${all.length ? `<div id="pmap"></div><h3 class="mt-m">Battles</h3><ul class="ticker">${all.map(b => `<li data-h="#battle/${b.id}"><i style="background:${winCol(b.w)}"></i><span>${esc(b.n)}</span><b>${dyr(b.t0)}</b></li>`).join('')}${pev.map(m => `<li data-h="${m.h}"><i style="background:var(--red)"></i><span>${esc(m.n)}</span><b>${m.e.t0 != null ? dyr(m.e.t0) : ''}</b></li>`).join('')}</ul>` : ''}</div></div>`);
  if (all.length) miniMap($('#pmap'), all.map(b => ({la: b.la, lo: b.lo, c: winCol(b.w), r: 6, n: b.n, h: '#battle/' + b.id, lab: shortName(b.n)})), {pad: 4, line: 1, labels: all.length < 10, h: 300});
  $$('#pp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
  const [U, F] = await Promise.all([loadUnits(), loadMoves()]); const k = snorm(p.n);
  const uc = U.filter(u => (u.cmd || []).some(c => snorm(c) === k)), fc = F.filter(f => (f.cmd || []).some(c => snorm(c.n) === k));
  if ((uc.length || fc.length) && location.hash.startsWith('#person/' + id)) M.insertAdjacentHTML('beforeend', section('pu', `<h3>Commands</h3>${fc.length ? `<p><b>On the map:</b> ${fc.map(f => `<a href="#force/${f.id}">${esc(f.n)}</a> <span class="note">(${esc((f.cmd.find(c => snorm(c.n) === k) || {}).a || '')} – ${esc((f.cmd.find(c => snorm(c.n) === k) || {}).b || '')})</span>`).join(', ')}</p>` : ''}${uc.length ? `<p><b>Units:</b> ${uc.map(u => `<a href="#unit/${u.id}">${esc(u.n)}</a>`).join(' · ')}</p>` : ''}`));
};
VIEWS.ship = async (M, i) => {
  const sh = await loadShips(); const s = sh[+i]; if (!s) return VIEWS.notfound(M);
  const same = sh.filter(x => x !== s && Math.abs(x.t0 - s.t0) <= 2 && x.la != null && s.la != null && hav(x, s) < 300);
  const byAtt = s.by ? sh.filter(x => x.by === s.by) : [];
  M.innerHTML = section('sp', `<p class="kick">Ship lost · ${esc(s.f || '')}</p><h2 class="fs-hero">${esc(s.n)}</h2><p class="big">${esc(CAUSE[s.c])}, ${esc(s.dp ? dstr(s.t0, {month: true}) : dstr(s.t0))}</p>
  <div class="two"><div><dl>${s.ty ? `<dt>Type</dt><dd>${esc(s.ty)}</dd>` : ''}${s.grt ? `<dt>Tonnage</dt><dd>${fmt(s.grt)} GRT</dd>` : ''}${s.by ? `<dt>Attacker</dt><dd>${esc(s.by)}</dd>` : ''}${s.dead ? `<dt>Dead</dt><dd>${fmt(s.dead)}</dd>` : ''}<dt>Position</dt><dd>${s.la == null ? 'Not known' : s.ap ? `Approximate, from ${s.ap === 1 ? 'the place' : 'the sea'} named` : `${s.la.toFixed(2)}, ${s.lo.toFixed(2)}`}</dd></dl>
  <p>${esc(s.desc)}</p><p class="note">From Wikipedia, <a href="https://en.wikipedia.org/wiki/List_of_shipwrecks_in_${MONTHS[tDate(s.t0).getUTCMonth()]}_${dyr(s.t0)}" target="_blank" rel="noopener">List of shipwrecks in ${MONTHS[tDate(s.t0).getUTCMonth()]} ${dyr(s.t0)}</a> (CC BY-SA 4.0).</p>
  <p><a class="btnlink" style="margin:0" href="#war/${tISO(s.t0)}">See the day on the war map</a></p>
  ${byAtt.length > 1 ? `<h3 class="mt-m">Every ship sunk by ${esc(s.by)} (${byAtt.length})</h3><ul class="ticker">${byAtt.map(x => `<li data-h="#ship/${x.i}"><i style="background:var(--ship)"></i><span>${esc(x.n)} <small>${esc(x.f || '')}${x.grt ? ', ' + fmt(x.grt) + ' GRT' : ''}</small></span><b>${esc(dshort(x.t0))}</b></li>`).join('')}</ul>` : ''}</div>
  <div>${s.la != null ? '<div id="smap"></div>' : ''}${same.length ? `<h3 class="mt-m">Lost nearby within two days</h3><ul class="ticker">${same.slice(0, 30).map(x => `<li data-h="#ship/${x.i}"><i style="background:var(--ship)"></i><span>${esc(x.n)}</span><b>${esc(dshort(x.t0))}</b></li>`).join('')}</ul>` : ''}</div></div>`);
  if (s.la != null) miniMap($('#smap'), [...byAtt.filter(x => x.la != null && x !== s).map(x => ({la: x.la, lo: x.lo, c: 'var(--neu)', r: 3, n: x.n, h: '#ship/' + x.i})), {la: s.la, lo: s.lo, c: 'var(--ship)', r: 8, n: s.n, lab: s.n}], {pad: 6, labels: 1, line: false, h: 320});
  $$('#sp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
  loadFleet().then(() => { const v = D.FLN[fleetKey(D.S[i]?.n || '')]; if (v && location.hash === '#ship/' + i) M.insertAdjacentHTML('beforeend', section('sv', `<p>This ship's full service record: <a href="#vessel/${v.id}">${esc(v.n)} — ${esc(v.cl || v.r)}, ${esc(v.nv)}</a></p>`)); });
};
VIEWS.camp = async (M, q) => {
  const camps = await loadCamps(); const c = camps.find(x => x.q === q); if (!c) return VIEWS.notfound(M);
  const near = camps.filter(x => x !== c && hav(x, c) < 60).slice(0, 30);
  M.innerHTML = section('cmp', `<p class="kick">${esc(CAMPK[c.k])}${c.c ? ' · ' + esc(c.c) : ''}</p><h2 class="fs-hero">${esc(c.n)}</h2><p class="big">${c.dg === 1 ? 'Dates not recorded' : esc(dRange(c.t0, c.t1))}</p>
  <div class="two"><div>${c.dead ? figs([[fmt(c.dead), 'deaths']]) : ''}${c.note ? `<p class="warn">${esc(c.note)}</p>` : ''}<p>${esc(c.desc || '')}</p><p>${wlink(c.wiki, 'Wikipedia article')} · <a href="https://www.wikidata.org/wiki/${esc(c.q)}" target="_blank" rel="noopener">Wikidata</a> · <a href="#holocaust">The Holocaust</a></p></div>
  <div><div id="cpmap"></div>${near.length ? `<h3 class="mt-m">Camps and ghettos within 60 km</h3><ul class="ticker">${near.map(x => `<li data-h="#camp/${x.q}"><i style="background:var(--camp)"></i><span>${esc(x.n)}</span><b>${esc(CAMPK[x.k].split(' ')[0])}</b></li>`).join('')}</ul>` : ''}</div></div>`);
  miniMap($('#cpmap'), [...near.map(x => ({la: x.la, lo: x.lo, c: 'var(--neu)', r: 3, n: x.n, h: '#camp/' + x.q})), {la: c.la, lo: c.lo, c: 'var(--camp)', r: 8, n: c.n, lab: c.n}], {pad: 5, labels: 1, h: 300});
  $$('#cmp li[data-h]').forEach(li => li.onclick = () => location.hash = li.dataset.h);
};

async function loadImages() { return D.IMG ??= await getJSON('data/images.json').catch(() => ({})); }
const wtitle = u => u ? decodeURIComponent(u.split('/wiki/').pop()).replace(/_/g, ' ') : '';
async function battleExtra(M, id) {
  const b = D.BI[id]; if (!b) return;
  { const im = (await loadImages())[wtitle(b.wiki)]; const col = M.querySelector('.two > div'); if (im && col && location.hash.startsWith('#battle/' + id)) col.insertAdjacentHTML('afterbegin', `<figure class="bimg"><img src="${esc(commons(im, 640))}" alt="${esc(b.n)}" loading="lazy" onerror="this.parentNode.remove()"><figcaption class="note">Wikipedia's lead image for this article (Wikimedia Commons).</figcaption></figure>`); } const [U, F] = await Promise.all([loadUnits(), loadMoves()]);
  const keys = new Set([snorm(b.n), b.wiki ? snorm(decodeURIComponent(b.wiki.split('/wiki/').pop()).replace(/_/g, ' ')) : '', snorm(id.replace(/-/g, ' '))].filter(Boolean));
  const us = U.filter(u => (u.war || []).some(w => keys.has(snorm(w))));
  const near = F.map(f => { let best = null; for (const s of f.st) { if (s.t < b.t0 - 10 || s.t > b.t1 + 10) continue; const d = Math.hypot(s.la - b.la, (s.lo - b.lo) * Math.cos(b.la * Math.PI / 180)) * 111; if (d < 450 && (!best || d < best)) best = d; } return best == null ? null : [f, best]; }).filter(Boolean).sort((a, c) => a[1] - c[1]);
  { const oh = await oobHTML(id).catch(() => ''); if (oh && location.hash.startsWith('#battle/' + id)) M.insertAdjacentHTML('beforeend', section('oob', `<h3>Order of battle</h3>${oh}`)); }
  if (location.hash.startsWith('#battle/' + id)) M.insertAdjacentHTML('beforeend', section('bcmp', `<p><a href="#compare/${id}/${id === 'battle-of-kursk' ? 'battle-of-stalingrad' : 'battle-of-kursk'}">Compare this battle with another →</a></p>`));
  if ((!us.length && !near.length) || !location.hash.startsWith('#battle/' + id)) return;
  M.insertAdjacentHTML('beforeend', section('bu', `<h3>Who fought here</h3>${near.length ? `<p><b>Armies, fronts and fleets nearby at the time:</b> ${near.map(([f]) => `${SDOT(f.side)}<a href="#force/${f.id}">${esc(f.n)}</a>`).join(' · ')}</p>` : ''}${us.length ? `<p><b>Units recorded as taking part</b> (${us.length}): ${us.slice(0, 150).map(u => `${SDOT(u.sd)}<a href="#unit/${u.id}">${esc(u.n)}</a>`).join(' · ')}</p>` : ''}`));
}
