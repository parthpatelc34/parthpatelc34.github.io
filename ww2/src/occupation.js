/* occupation, resistance, reprisals, Holocaust detail; prisoners of war */
async function loadOcc() { return D.occ ??= await getJSON('data/occupation.json'); }
async function loadPows() { return D.pows ??= await getJSON('data/pows.json'); }
const REGK = {A: 'Annexed', O: 'Military occupation', C: 'Client state', P: 'Puppet government'};
const REGC = {A: 'var(--x)', O: 'var(--axl)', C: 'var(--sk)', P: 'var(--camp)'};
const oDate = (a, b) => dRange(d2t(a), b ? d2t(b) : null);
const oWiki = r => r.w ? `<a href="${esc(r.w)}" target="_blank" rel="noopener">Wikipedia ↗</a>` : '';
const oChk = r => r.v ? ' <span class="note" title="Figure checked against a fetched Wikipedia summary">✓</span>' : '';
// svg point map; pts [{la, lo, r, c, n, h, op}], lines [{a:[lo,la], b:[lo,la], c, n}]
function occMap(box, pts, lines = [], opt = {}) {
  const W = box.clientWidth || 640, H = opt.h || Math.round(W * .55);
  const all = [...pts.map(p => [p.lo, p.la]), ...lines.flatMap(l => [l.a, l.b])];
  const proj = (opt.proj || d3.geoNaturalEarth1()).fitExtent([[10, 10], [W - 10, H - 10]], {type: 'MultiPoint', coordinates: opt.fit || all}), path = d3.geoPath(proj);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block;background:var(--sea);border:1px solid var(--line);border-radius:6px">${D.world ? `<path d="${path(D.landF ??= topojson.feature(D.world, D.world.objects.countries))}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>` : ''}
  ${lines.map(l => { const a = proj(l.a), b = proj(l.b); return a && b ? `<path d="M${a}Q${(a[0] + b[0]) / 2},${Math.min(a[1], b[1]) - 25} ${b}" fill="none" stroke="${l.c}" stroke-width="2.5" stroke-dasharray="5 3" marker-end=""><title>${esc(l.n)}</title></path>` : ''; }).join('')}
  ${pts.map(p => { const q = proj([p.lo, p.la]); return q ? `<circle cx="${q[0]}" cy="${q[1]}" r="${p.r}" fill="${p.c}" fill-opacity="${p.op ?? .55}" stroke="var(--bg)" stroke-width=".8"${p.h ? ` data-h="${esc(p.h)}" style="cursor:pointer"` : ''}><title>${esc(p.n)}</title></circle>` : ''; }).join('')}</svg>`;
  $$('circle[data-h]', box).forEach(c => c.onclick = () => { const h = c.dataset.h; if (/^https?:/.test(h)) window.open(h, '_blank', 'noopener'); else location.hash = h; });
}
// gantt-like rows: [{label, segs:[{a,b,c,n}]}]
function occGantt(box, rows, y0 = 1938, y1 = 1946) {
  const W = box.clientWidth || 800, rh = 18, L = Math.min(260, W * .38), H = rows.length * rh + 26;
  const x = d3.scaleUtc().domain([Date.UTC(y0, 0, 1), Date.UTC(y1, 0, 1)]).range([L, W - 8]);
  const X = d => x(Math.max(Date.UTC(y0, 0, 1), Math.min(Date.UTC(y1, 0, 1), Date.parse(d))));
  box.innerHTML = `<div class="scroll"><svg viewBox="0 0 ${W} ${H}" style="width:100%;min-width:560px;display:block;font-size:11px">
  ${d3.range(y0, y1 + 1).map(y => `<line x1="${x(Date.UTC(y, 0, 1))}" x2="${x(Date.UTC(y, 0, 1))}" y1="0" y2="${H - 18}" stroke="var(--line)"/><text x="${x(Date.UTC(y, 0, 1))}" y="${H - 4}" text-anchor="middle" fill="var(--ink)" opacity=".7">${y}</text>`).join('')}
  ${rows.map((r, i) => `<text x="${L - 6}" y="${i * rh + 13}" text-anchor="end" fill="var(--ink)">${esc(r.label.length > 44 ? r.label.slice(0, 42) + '…' : r.label)}</text>${r.segs.map(s => `<rect x="${X(s.a)}" y="${i * rh + 3}" width="${Math.max(2, X(s.b) - X(s.a))}" height="${rh - 6}" rx="2" fill="${s.c}"><title>${esc(s.n)}</title></rect>`).join('')}`).join('')}</svg></div>`;
}

VIEWS.occupation = async M => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const O = await loadOcc(); const V = O.victims.slice().sort((a, b) => b.dead - a.dead);
  const REP = O.reprisals, MAS = O.massacres;
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Occupation and resistance</p><h2>Most of Europe and East Asia lived under Axis rule</h2>
  <p>How each country was ruled after it fell, from outright annexation to puppet governments; the resistance movements that fought back and the reprisals that answered them; and the shootings and deportations that made up the Holocaust outside the killing centres. See also <a href="#holocaust">the Holocaust</a> and <a href="#pows">prisoners of war</a>.</p>
  ${figs([[O.regimes.length, 'occupation regimes'], [O.resistance.length, 'resistance movements'], [REP.length, 'reprisals'], [fmt(sum(V, v => v.dead)), 'Jews murdered in the countries listed'], [fmt(O.reinhard.total), 'deported to the Reinhard camps by the end of 1942']], 'figs')}</div></section>
  ${section('ocv', `<div class="two"><div><h3>Jews murdered, by country</h3><div id="ovd"></div></div><div><h3>Share of the pre-war Jewish population murdered</h3><div id="ovp"></div><p class="note">Estimates from Lucy Dawidowicz (1975); the Soviet republics are within their 1941 borders. Other estimates differ by up to a fifth.</p></div></div>
  <h3 class="mt-l">Massacres and reprisals</h3><div id="omap"></div>${legend([{n: 'Holocaust mass shooting or pogrom', c: 'var(--camp)'}, {n: 'Reprisal against civilians or hostages', c: 'var(--red)'}])}<p class="note">Circles sized by the number killed; click one to read more. Sook Ching (Singapore) and the Manila massacre are in the table below but off this map.</p>
  <div class="two mt-m"><div><h3>Mass shootings of the Holocaust</h3><div id="omas"></div></div><div><h3>Reprisals</h3><div id="orep"></div></div></div>
  <h3 class="mt-l">Deportation transports</h3><p class="note">Jews deported from each country to the camps in the East, and how many came back.</p><div id="otr"></div>
  <div class="two mt-l"><div><h3>Aktion Reinhard, arrivals to 31 December 1942</h3><div id="orh"></div><p class="note">From the Höfle telegram, an SS radio message decoded by British intelligence: ${fmt(O.reinhard.total)} in all.</p></div><div><h3>When the camps were liberated</h3><div id="olib"></div></div></div>
  <h3 class="mt-l">Who ruled where</h3>${legend(Object.entries(REGK).map(([k, n]) => ({n, c: REGC[k]})))}<div id="ogantt"></div><p class="note">Hover a bar for the occupying power and dates. Manchukuo (1932) starts before the left edge.</p>
  <h3 class="mt-l">Resistance movements</h3><div id="ores"></div>
  ${cites(['Dawidowicz, The War Against the Jews (1975); Hilberg, The Destruction of the European Jews (2003); USHMM Holocaust Encyclopedia; Wikipedia articles linked from each row. A ✓ marks a figure checked against the Wikipedia summary; the rest are standard published figures compiled for this site.'])}`)}`;
  $('#ovd').innerHTML = bars(V.map(v => ({n: v.n, v: v.dead, c: 'var(--camp)', h: v.c ? '#country/' + v.c : null}))); wireBars($('#ovd'));
  $('#ovp').innerHTML = bars(V.slice().sort((a, b) => b.pct - a.pct).map(v => ({n: v.n, v: v.pct, vt: v.pct + '% of ' + fmt(v.pre), c: 'var(--camp)'})), {max: 100});
  const rr = d3.scaleSqrt([0, 50000], [3, 24]).clamp(true), eu = [...MAS, ...REP].filter(r => r.lo > -12 && r.lo < 45);
  occMap($('#omap'), [...MAS.map(m => ({...m, c: 'var(--camp)'})), ...REP.map(m => ({...m, c: 'var(--red)'}))].filter(r => r.lo < 45).sort((a, b) => mid(b.dead) - mid(a.dead)).map(r => ({la: r.la, lo: r.lo, r: rr(mid(r.dead) || 0), c: r.c, n: `${r.n}, ${oDate(r.d0, r.d1)}: ${fmt(r.dead)} killed`, h: r.w})), [], {fit: eu.map(r => [r.lo, r.la]), proj: d3.geoConicConformal().rotate([-15, 0]).parallels([40, 60]), h: 460});
  sortable($('#omas'), MAS, [{t: 'Massacre', k: 'n', h: r => `<a href="${esc(r.w)}" target="_blank" rel="noopener" title="${esc(r.txt)}">${esc(r.n)}</a>`}, {t: 'Date', k: 'd0', h: r => esc(oDate(r.d0, r.d1))}, {t: 'Place', k: 'place'}, {t: 'Killed', n: 1, f: r => mid(r.dead), h: r => fmt(r.dead) + oChk(r)}], {sort: 1, dir: 1, csv: 'ww2-holocaust-shootings'});
  sortable($('#orep'), REP, [{t: 'Reprisal', k: 'n', h: r => `<a href="${esc(r.w)}" target="_blank" rel="noopener" title="${esc(r.why + ' · ' + r.unit)}">${esc(r.n)}</a>`}, {t: 'Date', k: 'd0', h: r => esc(oDate(r.d0, r.d1))}, {t: 'Country', f: r => cName(r.c)}, {t: 'Killed', n: 1, f: r => mid(r.dead), h: r => fmt(r.dead) + oChk(r)}], {sort: 1, dir: 1, csv: 'ww2-reprisals'});
  sortable($('#otr'), O.transports, [{t: 'From', k: 'n', h: r => `<a href="${esc(r.w)}" target="_blank" rel="noopener">${esc(r.n)}</a>`}, {t: 'Dates', k: 'd0', h: r => esc(oDate(r.d0, r.d1))}, {t: 'Leaving from', k: 'frm'}, {t: 'To', k: 'to'}, {t: 'Trains', n: 1, k: 'trains'}, {t: 'Deported', n: 1, f: r => mid(r.dep), h: r => fmt(r.dep) + oChk(r)}, {t: 'Survived', n: 1, k: 'surv'}], {sort: 5, csv: 'ww2-deportations'});
  $('#orh').innerHTML = bars(O.reinhard.camps.map(c => ({n: c.n, v: c.v, c: 'var(--camp)'})));
  $('#olib').innerHTML = `<div class="scroll"><table class="data"><tbody>${O.liberation.map(l => `<tr><td>${esc(dstr(d2t(l.d)))}</td><td>${l.q ? `<a href="#camp/${esc(l.q)}">${esc(l.n)}</a>` : esc(l.n)}</td><td>${esc(cName(l.by))}</td></tr>`).join('')}</tbody></table></div>`;
  const byC = d3.groups(O.regimes, r => r.c);
  occGantt($('#ogantt'), O.regimes.slice().sort((a, b) => byC.findIndex(g => g[0] === a.c) - byC.findIndex(g => g[0] === b.c) || a.d0.localeCompare(b.d0)).map(r => ({label: r.n, segs: [{a: r.d0, b: r.d1, c: REGC[r.k], n: `${r.n}: ${REGK[r.k]} by ${cName(r.by)}, ${oDate(r.d0, r.d1)}`}]})), 1938, 1946);
  sortable($('#ores'), O.resistance, [{t: 'Movement', k: 'n', h: r => `<a href="${esc(r.w)}" target="_blank" rel="noopener" title="${esc(r.txt)}">${esc(r.n)}</a>`}, {t: 'Country', f: r => cName(r.c), h: r => cLink(r.c)}, {t: 'Active', k: 'd0', h: r => esc(dyr(d2t(r.d0)) + '–' + dyr(d2t(r.d1)))}, {t: 'Peak strength', n: 1, f: r => mid(r.peak), h: r => fmt(r.peak) + ' (' + r.py + ')' + oChk(r)}, {t: 'About', k: 'txt'}], {sort: 3, csv: 'ww2-resistance'});
};

VIEWS.pows = async M => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const P = await loadPows(); const T = P.totals.map(t => ({...t, rate: t.died != null ? 100 * mid(t.died) / mid(t.taken) : null}));
  const pair = t => `${cName(t.captive)} held by ${cName(t.captor)}`;
  const sideC = c => ['DEU', 'JPN', 'ITA', 'FIN'].includes(c) ? 'var(--x)' : 'var(--a)';
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Prisoners of war</p><h2>Whose prisoner you were decided whether you lived</h2>
  <p>Allied soldiers taken by Germany mostly came home; Soviet soldiers taken by Germany mostly did not. Prisoners of Japan died at seven times the rate of those held by Germany, worked to death on railways and marched through jungle. Germans and Japanese held by the Soviet Union stayed for years.</p>
  ${figs([[fmtM(mid(T[0].died)), 'Soviet prisoners died in German hands'], [Math.round(T[0].rate) + '%', 'of all Soviet prisoners'], [Math.round(T.find(t => t.captor === 'JPN' && t.captive === 'USA').rate) + '%', 'of Americans held by Japan died'], [Math.round(T.find(t => t.captor === 'DEU' && t.captive === 'USA').rate * 10) / 10 + '%', 'of Americans held by Germany died']], 'figs')}</div></section>
  ${section('pwv', `<div class="two"><div><h3>Share of prisoners who died</h3><div id="pwr"></div><p class="note">Bar colour shows the captor: red-brown for the Axis and Finland, blue for the Allies. Where sources differ the midpoint is used.</p></div><div><h3>Prisoners taken and dead</h3><div id="pwn"></div>${legend([{n: 'Died', c: 'var(--red)'}, {n: 'Survived', c: 'var(--ex)'}])}</div></div>
  <h3 class="mt-l">Camps and death marches</h3><div id="pwmap"></div>${legend([{n: 'Camp run by the Axis', c: 'var(--x)'}, {n: 'Camp run by the Allies', c: 'var(--a)'}, {n: 'Death march or forced-labour route', c: 'var(--red)'}])}
  <h3 class="mt-l">Death marches</h3><div id="pwm"></div>
  <h3 class="mt-l">Camps</h3><div id="pwc"></div>
  <h3 class="mt-l">The totals</h3><div id="pwt"></div>
  ${cites(['Streit, Keine Kameraden (1978); Krivosheev (1997); Overmans (2000); US Army, Battle Casualties and Non-battle Deaths (1953); Australian War Memorial; Tokyo war crimes tribunal; Wikipedia articles linked from each row. A ✓ marks a figure checked against the Wikipedia summary; the rest are standard published figures compiled for this site.'])}`)}`;
  const R = T.filter(t => t.rate != null).sort((a, b) => b.rate - a.rate);
  $('#pwr').innerHTML = bars(R.map(t => ({n: pair(t), v: t.rate, vt: t.rate.toFixed(t.rate < 5 ? 1 : 0) + '%', c: sideC(t.captor)})), {max: 100});
  $('#pwn').innerHTML = bars(T.slice().sort((a, b) => mid(b.taken) - mid(a.taken)).map(t => ({n: pair(t), v: mid(t.taken), vt: fmt(t.taken) + (t.died != null ? ', ' + fmt(t.died) + ' died' : ''), segs: t.died != null ? [[mid(t.died), 'var(--red)'], [mid(t.taken) - mid(t.died), 'var(--ex)']] : [[mid(t.taken), 'var(--ex)']]})));
  occMap($('#pwmap'), P.camps.map(c => ({la: c.la, lo: c.lo, r: 4 + Math.sqrt(c.held || 2000) / 40, c: sideC(c.by), op: .8, n: `${c.n}: ${CN(c.who)} prisoners held by ${CN(c.by)}`, h: c.w})), P.marches.map(m => ({a: [m.lo0, m.la0], b: [m.lo1, m.la1], c: 'var(--red)', n: `${m.n}, ${fmt(m.dead)} dead`})), {proj: d3.geoNaturalEarth1().rotate([-75, 0]), h: 420});
  function CN(c) { return c ? cName(c) : 'Mixed'; }
  $('#pwm').innerHTML = P.marches.map(m => `<div class="mt-m"><h4>${wlink(m.w, m.n)}</h4><p class="note">${esc(oDate(m.d, m.e))} · ${esc(m.frm)} to ${esc(m.to)} · ${fmt(m.dead)} dead${oChk(m)}</p><p>${esc(m.txt)}</p></div>`).join('');
  sortable($('#pwc'), P.camps, [{t: 'Camp', k: 'n', h: c => `<a href="${esc(c.w)}" target="_blank" rel="noopener" title="${esc(c.txt)}">${esc(c.n)}</a>`}, {t: 'Run by', f: c => cName(c.by)}, {t: 'Prisoners mostly', f: c => CN(c.who)}, {t: 'Open', k: 'd0', h: c => esc(dyr(d2t(c.d0)) + '–' + dyr(d2t(c.d1)))}, {t: 'Held', n: 1, k: 'held', h: c => fmt(c.held) + oChk(c)}, {t: 'About', k: 'txt'}], {sort: 4, csv: 'ww2-pow-camps'});
  sortable($('#pwt'), T, [{t: 'Prisoners', f: t => cName(t.captive)}, {t: 'Held by', f: t => cName(t.captor)}, {t: 'Taken', n: 1, f: t => mid(t.taken), h: t => fmt(t.taken)}, {t: 'Died', n: 1, f: t => mid(t.died), h: t => fmt(t.died)}, {t: 'Death rate', n: 1, k: 'rate', h: t => t.rate == null ? '—' : t.rate.toFixed(1) + '%'}, {t: 'Source', k: 'src'}], {sort: 4, csv: 'ww2-pow-totals'});
};
