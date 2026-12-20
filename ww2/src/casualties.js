/* casualties over time, civilian deaths by city, and air aces */
async function loadCas() { return D.cas ??= await getJSON('data/casualties.json'); }
async function loadAces() { return D.aces ??= await getJSON('data/aces.json'); }
const CAUSEC = {bombing: ['Bombing', '--sk'], atomic: ['Atomic bomb', '--red'], siege: ['Siege and famine', '--wnd'], massacre: ['Massacre', '--camp'], battle: ['Battle for the city', '--cat4']};
const FATE = {KIA: 'Killed in action', KIFA: 'Killed in a flying accident', MIA: 'Missing in action', POW: 'Taken prisoner', Survived: 'Survived the war'};
const wikiU = t => 'https://en.wikipedia.org/wiki/' + encodeURIComponent(String(t).replace(/ /g, '_'));
// Link to an ace: the person page when the site has one, otherwise Wikipedia. Other views may call this.
function aceLink(a) { const id = slug(a.w || a.n); if (D.PI?.[id]) return `<a href="#person/${id}">${esc(a.n)}</a>`; if (D.PI?.[slug(a.n)]) return `<a href="#person/${slug(a.n)}">${esc(a.n)}</a>`; return a.w ? `<a href="${esc(wikiU(a.w))}" target="_blank" rel="noopener">${esc(a.n)}</a>` : esc(a.n); }
// Civilian deaths in a city, for other views: casualtiesFor('Hamburg') -> [{n, dead, cause, d, src}]
async function casualtiesFor(q) { const C = await loadCas(); const k = slug(q); return C.cities.filter(c => slug(c.n).includes(k)); }

VIEWS.casualties = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading casualty figures…</p>';
  const C = await loadCas(); const cs = [...C.cities].sort((a, b) => mid(b.dead) - mid(a.dead)); const sel = arg && cs.find(c => slug(c.n) === arg);
  const yr = c => C.byYear.filter(r => r.c === c).sort((a, b) => a.y - b.y);
  const deM = C.monthly.filter(r => r.c === 'DEU' && r.kind === 'dead').sort((a, b) => a.m < b.m ? -1 : 1);
  const okw = C.monthly.filter(r => r.c === 'DEU' && r.kind.startsWith('okw-'));
  const suQ = [...new Set(C.monthly.filter(r => r.c === 'SUN').map(r => r.m))].sort().map(m => ({x: m.slice(0, 4) + ' Q' + ((+m.slice(5) + 2) / 3), ir: C.monthly.find(r => r.c === 'SUN' && r.m === m && r.kind === 'irrecoverable')?.v, wd: C.monthly.find(r => r.c === 'SUN' && r.m === m && r.kind === 'wounded-sick')?.v}));
  const fronts = [...new Set(C.byFront.map(r => r.c))];
  const peak = deM.reduce((a, b) => b.v > a.v ? b : a, deM[0]);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Losses over time</p><h2>When and where the dead fell</h2>
  <p>The country totals on the <a href="#losses">losses page</a> hide when the killing happened. Here are the German and Soviet military dead year by year and month by month, as their own archives counted them; Japan's dead by the place they died; and the civilian toll in the cities that were bombed, besieged or massacred.</p>
  ${figs([[fmt(peak?.v), `German military dead in ${MONTHS[+peak?.m.slice(5) - 1]} ${peak?.m.slice(0, 4)}, the worst month`], [fmtM(sum(yr('SUN').filter(r => r.y === 1941), r => r.mil)), 'Soviet irrecoverable losses in the six months of 1941'], [fmt(C.byFront.find(r => r.c === 'JPN' && /Philippines/.test(r.front))?.mil), 'Japanese servicemen died in the Philippines'], [cs.length, 'cities with civilian tolls']], 'figs')}</div></section>
  ${section('csv', `<h3>Military dead by year</h3><div class="two"><div><h4>Germany (Overmans)</h4><div id="cyDEU"></div></div><div><h4>Soviet Union (Krivosheev)</h4><div id="cySUN"></div></div></div>
  <p class="note">German figures are Rüdiger Overmans's count of dead from all causes by year of death, including prisoners who died in captivity after the war. Soviet figures are the sums of Krivosheev's quarterly field reports of irrecoverable losses (killed, died of wounds and disease, missing and captured), before missing men later re-conscripted and prisoners who came home are taken off; the net total is 8,668,400.</p>
  <h3 class="mt-l">Germany, month by month</h3><div id="cmDEU"></div>${legend([{n: 'Dead, all causes (Overmans)', c: 'var(--x)'}, {n: 'Dead reported by the OKW at the time', c: 'var(--inc)'}])}<p class="note">The OKW's own reports, compiled during the war, fell further and further behind the real toll; Overmans worked from the personnel records after the war. The spikes are Stalingrad (January 1943), the collapse of Army Group Centre and the battle of Normandy (summer 1944) and the last battles of 1945.</p>
  <h3 class="mt-l">Soviet Union, quarter by quarter</h3><div id="cqSUN"></div>${legend([{n: 'Irrecoverable losses', c: 'var(--red)'}, {n: 'Wounded and sick', c: 'var(--wnd)'}])}
  <h3 class="mt-l">Where they died</h3><div class="ctl m-ctl"><select id="cfr" aria-label="Country">${fronts.map(c => `<option value="${c}">${esc(cName(c))}</option>`).join('')}</select></div><div id="cfront"></div><p class="note" id="cfrn"></p>
  <h3 class="mt-l">Killed and missing by branch of service</h3><div class="ctl m-ctl"><select id="cbr" aria-label="Country">${[...new Set(C.branch.map(r => r.c))].map(c => `<option value="${c}">${esc(cName(c))}</option>`).join('')}</select></div><div id="cbranch"></div>
  <h3 class="mt-l">Civilian dead in the cities</h3><div id="cmap" class="mapbox" style="aspect-ratio:2/1"></div>${legend(Object.values(CAUSEC).map(([n, c]) => ({n, c: `var(${c})`})))}<p class="note">Circles are sized by the midpoint of the range. Click one for details.</p><div id="cdet" class="mt-m"></div>
  <div class="two mt-l"><div><h3>The deadliest</h3><div id="ctop"></div></div><div><h3>Every city</h3><div id="ctab"></div></div></div>
  ${cites([...new Set([...C.byYear, ...C.byFront, ...C.monthly].map(r => r.src.replace(/ \(sum of.*$/, ''))), 'Civilian tolls: the infoboxes of the Wikipedia article on each raid, siege or massacre (December 2026), or the standard estimates where marked.'])}`)}`;
  for (const c of ['DEU', 'SUN']) colChart($('#cy' + c), yr(c).map(r => ({x: String(r.y), v: r.mil})), [{k: 'v', n: 'Military dead', c: c === 'DEU' ? 'var(--x)' : 'var(--red)'}], {h: 200});
  const okwD = Object.fromEntries(okw.filter(r => r.kind === 'okw-dead').map(r => [r.m, r.v]));
  lineChart($('#cmDEU'), deM.map(r => r.m), [{n: 'Overmans', c: 'var(--x)', v: deM.map(r => r.v)}, {n: 'OKW reports', c: 'var(--inc)', v: deM.map(r => okwD[r.m] ?? null)}], {xf: (m, full) => full ? MONTHS[+m.slice(5) - 1] + ' ' + m.slice(0, 4) : m.slice(5) === '01' ? m.slice(0, 4) : '', every: 1});
  colChart($('#cqSUN'), suQ, [{k: 'ir', n: 'Irrecoverable', c: 'var(--red)'}, {k: 'wd', n: 'Wounded and sick', c: 'var(--wnd)'}], {xf: (x, full) => full ? x : x.endsWith('Q1') || x === '1941 Q3' ? x.slice(0, 4) : '', every: 1});
  const drawFront = () => { const c = $('#cfr').value; const rs = C.byFront.filter(r => r.c === c).sort((a, b) => b.mil - a.mil);
    $('#cfront').innerHTML = bars(rs.map(r => ({n: r.front, v: r.mil, segs: r.army != null ? [[r.army, 'var(--cat4)'], [r.navy, 'var(--u)']] : null, c: c === 'DEU' ? 'var(--x)' : 'var(--red)'})));
    $('#cfrn').textContent = (rs[0]?.army != null ? 'Army (brown) and navy (blue) dead. ' : '') + 'Total ' + fmt(sum(rs, r => r.mil)) + '. Source: ' + (rs[0]?.src || ''); };
  $('#cfr').onchange = drawFront; drawFront();
  const drawBr = () => { const rs = C.branch.filter(r => r.c === $('#cbr').value); $('#cbranch').innerHTML = bars(rs.map(r => ({n: r.b, v: hi(r.dead), vt: fmt(r.dead), c: /total/i.test(r.b) ? 'var(--ink)' : 'var(--red)'}))); };
  $('#cbr').onchange = drawBr; drawBr();
  const box = $('#cmap'), bb = box.getBoundingClientRect(), W = bb.width || 900, H = bb.height || 450;
  const proj = d3.geoNaturalEarth1().rotate([-60, 0]).fitExtent([[0, 0], [W, H]], {type: 'MultiPoint', coordinates: [[-12, 60], [150, -15], [140, 45]]}), path = d3.geoPath(proj);
  const rr = d3.scaleSqrt().domain([0, d3.max(cs, c => mid(c.dead))]).range([3, 34]); const col = c => `var(${CAUSEC[c.cause][1]})`;
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;background:var(--sea)">${D.world ? `<path d="${path(D.landF ??= topojson.feature(D.world, D.world.objects.countries))}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>` : ''}${cs.map(c => { const p = proj([c.lo, c.la]); return p ? `<circle data-id="${slug(c.n)}" cx="${p[0]}" cy="${p[1]}" r="${rr(mid(c.dead))}" fill="${col(c)}" fill-opacity="${sel ? (c === sel ? .9 : .15) : .45}" stroke="${c === sel ? 'var(--ink)' : 'var(--bg)'}" stroke-width="${c === sel ? 2 : .6}" style="cursor:pointer"><title>${esc(c.n)}: ${fmt(c.dead)} dead</title></circle>` : ''; }).join('')}</svg>`;
  $$('#cmap circle').forEach(c => c.onclick = () => go('casualties/' + c.dataset.id));
  if (sel) { $('#cdet').innerHTML = `<h3>${esc(sel.n)}</h3><p class="note">${cLink(sel.c)} · ${esc(CAUSEC[sel.cause][0])} · from ${esc(dstr(d2t(sel.d)))}</p>${figs([[fmt(sel.dead), 'civilians killed']])}<p class="note">${esc(sel.src)}${sel.v ? '' : ' (not checked against a fetched source)'}. ${wlink(sel.wiki, 'Wikipedia ↗')}</p>`; $('#cdet').scrollIntoView({block: 'center'}); }
  $('#ctop').innerHTML = bars(cs.slice(0, 16).map(c => ({n: c.n, v: mid(c.dead), vt: fmt(c.dead), c: col(c), h: '#casualties/' + slug(c.n)}))); wireBars($('#ctop'));
  sortable($('#ctab'), cs, [{t: 'City', k: 'n', h: c => `<a href="#casualties/${slug(c.n)}">${esc(c.n)}</a>`}, {t: 'Cause', f: c => CAUSEC[c.cause][0]}, {t: 'From', k: 'd', h: c => esc(dshort(d2t(c.d)))}, {t: 'Dead', n: 1, f: c => mid(c.dead), h: c => fmt(c.dead)}], {sort: 3, per: 40, href: c => '#casualties/' + slug(c.n), csv: 'ww2-civilian-dead-by-city'});
};

VIEWS.aces = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading aces…</p>';
  const [A] = await Promise.all([loadAces(), loadPeople().catch(() => {})]); const all = A.aces;
  const nat = d3.rollups(all, v => v.length, a => a.c).sort((a, b) => d3.max(all.filter(x => x.c === b[0]), x => x.kills) - d3.max(all.filter(x => x.c === a[0]), x => x.kills));
  const f = arg && nat.some(([c]) => c === arg) ? arg : '';
  const top1 = nat.map(([c]) => all.filter(a => a.c === c).sort((a, b) => b.kills - a.kills)[0]);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The air war</p><h2>The aces: ${fmt(all.length)} fighter pilots from ${nat.length} nations</h2>
  <p>An ace shot down five or more enemy aircraft. The Germans, fighting for years on end against huge numbers on the Eastern Front, ran up totals no Allied pilot came near: more than a hundred Luftwaffe pilots claimed over a hundred victories. Allied pilots flew a tour and went home to teach. Claims were counted differently by every air force and are disputed; these are the totals the standard lists give.</p>
  ${figs([[fmt(all[0].kills), esc(all[0].n) + ', the highest-scoring ace in history'], [all.filter(a => a.kills >= 100).length, 'pilots here with 100 or more'], [fmt(top1.find(a => a.c === 'SUN')?.kills), 'for ' + esc(top1.find(a => a.c === 'SUN')?.n || '') + ', the top Allied ace'], [fmt(top1.find(a => a.c === 'USA')?.kills), 'for ' + esc(top1.find(a => a.c === 'USA')?.n || '') + ', the top American']], 'figs')}</div></section>
  ${section('acv', `<div class="ctl m-ctl"><select id="acn" aria-label="Nation"><option value="">Every nation</option>${nat.map(([c, n]) => `<option value="${c}"${c === f ? ' selected' : ''}>${esc(cName(c))} (${n})</option>`).join('')}</select><input id="acq" type="search" placeholder="Filter by name, unit or aircraft" aria-label="Filter aces"></div>
  <div class="two"><div><h3 id="act">Top aces</h3><div id="actop"></div></div><div><h3>How many victories</h3><div id="achist"></div><p class="note">Number of aces in each band of victories, for the nation chosen.</p><h3 class="mt-l">Each nation's top ace</h3><div id="acnat"></div></div></div>
  <div class="two mt-l"><div><h3>Air force strength</h3><div id="acstr"></div><div id="acstrl"></div><p class="note">Strength is counted differently in every source: the whole inventory (trainers and transports too), combat aircraft only, or operational first-line machines. Only figures with a clear definition are shown; the aircraft each country built are on the <a href="#air">air war page</a>.</p></div><div><h3>Soviet aircraft lost each year</h3><div id="acloss"></div><p class="note">Combat and non-combat losses (Krivosheev); not checked against a fetched source.</p></div></div>
  <h3 class="mt-l">Every ace</h3><div id="actab"></div>
  ${cites([...new Set(all.map(a => a.src))].sort().concat([...new Set([...A.strength, ...A.losses].map(r => r.src))]))}`)}`;
  const tm = all.filter(a => a.v === 0).length;
  const draw = () => { const c = $('#acn').value, q = $('#acq').value.trim().toLowerCase();
    const rs = all.filter(a => (!c || a.c === c) && (!q || [a.n, a.unit, a.ac].some(s => s && s.toLowerCase().includes(q))));
    $('#act').textContent = c ? `The top aces of ${cName(c)}` : 'The top aces of the war';
    $('#actop').innerHTML = bars(rs.slice(0, 25).map(a => ({n: a.n, html: aceLink(a) + (c ? '' : ` <span class="note">${esc(cName(a.c))}</span>`), v: a.kills, vt: String(a.kills), c: natCol(a.c, 0)})));
    const B = [[5, 10], [10, 20], [20, 40], [40, 70], [70, 100], [100, 150], [150, 200], [200, 400]];
    $('#achist').innerHTML = ''; colChart($('#achist'), B.map(([a, b]) => ({x: b >= 400 ? a + '+' : a + '–' + (b - 1), v: rs.filter(r => r.kills >= a && r.kills < b).length})), [{k: 'v', n: 'Aces', c: c ? natCol(c, 0) : 'var(--sk)'}], {h: 200, every: 1});
    $('#actab').innerHTML = ''; $$('.csvb', $('#actab').parentNode).forEach(b => b.remove());
    sortable($('#actab'), rs, [{t: 'Pilot', k: 'n', h: aceLink}, {t: 'Nation', f: a => cName(a.c)}, {t: 'Victories', n: 1, k: 'kills'}, {t: 'Unit or service', k: 'unit'}, {t: 'Aircraft', k: 'ac'}, {t: 'Fate', f: a => FATE[a.fate] || ''}], {sort: 2, per: 50, csv: 'ww2-aces'});
    history.replaceState(null, '', '#aces' + (c ? '/' + c : '')); };
  $('#acn').onchange = draw; $('#acq').oninput = debounce(draw); draw();
  $('#acnat').innerHTML = bars(top1.map(a => ({n: a.n, html: aceLink(a) + ` <span class="note">${esc(cName(a.c))}</span>`, v: a.kills, vt: String(a.kills), c: natCol(a.c, 0)})));
  const yrs = d3.range(1939, 1946), S = d3.groups(A.strength, r => r.c + '|' + r.kind).filter(([, v]) => v.length > 1);
  const KN = {inventory: 'all aircraft', combat: 'combat aircraft', operational: 'operational', 'first-line': 'first-line'};
  lineChart($('#acstr'), yrs, S.map(([k, v], i) => ({n: cName(v[0].c) + ', ' + KN[v[0].kind], c: i ? 'var(--cat1)' : natCol(v[0].c, i), v: yrs.map(y => v.find(r => r.y === y)?.v ?? null)})), {h: 220});
  $('#acstrl').innerHTML = legend(S.map(([k, v], i) => ({n: cName(v[0].c) + ', ' + KN[v[0].kind], c: i ? 'var(--cat1)' : natCol(v[0].c, i)}))) + `<p class="note">Single readings: ${A.strength.filter(r => !S.some(([k]) => k === r.c + '|' + r.kind)).map(r => `${esc(cName(r.c))} ${r.y}, ${fmt(r.v)} ${KN[r.kind]}${r.ok ? '' : ' (approximate)'}`).join('; ')}.</p>`;
  colChart($('#acloss'), A.losses.map(r => ({x: String(r.y), v: r.v})), [{k: 'v', n: 'Aircraft lost', c: 'var(--red)'}], {h: 200});
  if (tm) $('#actab').insertAdjacentHTML('beforebegin', `<p class="note">${tm} pilots (the leading German aces, whom the fetched list does not total, and the French) are entered from the standard references and not checked against a fetched source.</p>`);
};
