/* the war economy: production, GDP, resources, Lend-Lease */
async function loadEconomy() { return D.EC ??= await getJSON('data/economy.json'); }
const ECAT = {aircraft: 'Aircraft', tanks: 'Tanks and self-propelled guns', artillery: 'Artillery pieces', 'major warships': 'Major warships', submarines: 'Submarines (U-boats)', 'merchant tonnage': 'Merchant shipping (million GRT)', munitions: 'Munitions output ($ billion, 1944 prices)'};
const ecSide = c => c === 'FRA' ? 'A' : D.C[c]?.side === 'X' ? 'X' : 'A';
const ecUnit = r => r.unit || ({aircraft: 'aircraft', tanks: 'tanks', artillery: 'guns', 'major warships': 'ships', submarines: 'boats'}[r.cat] || '');
const ecVal = v => v < 100 && v % 1 ? v.toFixed(v < 10 ? 2 : 1).replace(/0$/, '') : fmt(v);
/* for country pages: a short html summary of one country's war output, or '' */
async function econSummary(c) { const E = await loadEconomy(); const P = E.prod.filter(r => r.c === c && ['aircraft', 'tanks', 'artillery'].includes(r.cat));
  if (!P.length) return ''; const t = k => sum(P.filter(r => r.cat === k), r => r.v);
  return figs([[fmt(t('aircraft')), 'aircraft built 1939–45'], [fmt(t('tanks')), 'tanks and SP guns'], [fmt(t('artillery')), 'artillery pieces']].filter(f => f[0] !== '0')) + `<p class="note"><a href="#economy">More on the war economy</a></p>`; }
VIEWS.economy = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading the war economy…</p>';
  const E = await loadEconomy(); const P = E.prod, YR = d3.range(1939, 1946), LL = E.lendlease;
  const cats = Object.keys(ECAT).filter(k => P.some(r => r.cat === k)); const cat = cats.includes(arg) ? arg : 'aircraft';
  const tot = (k, s) => sum(P.filter(r => r.cat === k && ecSide(r.c) === s), r => r.v);
  const gdp44 = s => sum(E.gdp.filter(r => r.y === 1944 && ecSide(r.c) === s && r.c !== 'ITA' && r.c !== 'FRA'), r => r.v);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The war economy</p><h2>Factories, oil and steel: how the Allies outbuilt the Axis</h2>
  <p>Battles were won at the front, but the war was decided in the shipyards of California, the tank plants beyond the Urals and the coal mines of Britain and the Ruhr. These are the standard figures for what each power produced, how large its economy was, the raw materials it could draw on, and the flow of American aid to its allies.</p>
  ${figs([[fmt(tot('aircraft', 'A')) + ' v ' + fmt(tot('aircraft', 'X')), 'aircraft built, Allies v Axis, 1939–45'], [fmt(tot('tanks', 'A')) + ' v ' + fmt(tot('tanks', 'X')), 'tanks and SP guns'], ['$' + gdp44('A').toLocaleString() + 'bn v $' + gdp44('X').toLocaleString() + 'bn', 'GDP in 1944, US, UK, USSR v Germany, Japan (1990 $)'], ['$' + LL.total_bn + ' billion', 'in American Lend-Lease aid']], 'figs')}</div></section>
  ${section('ecp', `<h3>Output by year</h3><p class="note">One panel per weapon. Each line is a country; blue shades are Allied powers, warm shades Axis. Hover for values.</p><div id="ecsm" class="ecsm"></div>${legend([...new Set(P.map(r => r.c))].map((c, i) => ({n: cName(c), c: natCol(c, i)})))}
  <div class="two mt-l"><div><h3>Allies against Axis</h3><div class="ctl"><select id="ecc" aria-label="Category">${cats.map(k => `<option value="${k}"${k === cat ? ' selected' : ''}>${esc(ECAT[k])}</option>`).join('')}</select></div><div id="ecax"></div>${legend([{n: 'Allies', c: 'var(--a)'}, {n: 'Axis', c: 'var(--x)'}])}<p class="note">Totals of the countries listed, so smaller producers are missing. France counts for the Allies.</p></div>
  <div><h3>Gross domestic product</h3><div id="ecgdp"></div><p class="note">Billions of international dollars at 1990 prices (Harrison). Home territory only; Germany's figure leaves out what it took from occupied Europe, which at its height in 1941–42 nearly tripled the economy at its disposal.</p></div></div>`)}
  ${section('ecr', `<h3>Raw materials</h3><p class="note">Coal, steel and oil were the foundations of every war economy. Germany made up its lack of oil with synthetic fuel from coal, and the Allied bombing of those plants in 1944 crippled it.</p><div class="two"><div><h4>Steel, million tonnes a year</h4><div id="ecst"></div></div><div><h4>Oil, million tonnes a year</h4><div id="ecoil"></div></div></div>
  <h4 class="mt-l">Whole-war totals, million tonnes</h4><div id="ecrt"></div>
  <h4 class="mt-l">Women at work</h4><p class="note">Women as a share of the civilian labour force, before and during the war.</p><div id="eclab"></div>`)}
  ${section('ecll', `<h3>Lend-Lease</h3><p>From March 1941 the United States supplied its allies with $${LL.total_bn} billion of weapons, vehicles, food and fuel, about 17% of its war spending. Some 17.5 million tons went to the Soviet Union by five routes, half of it across the North Pacific in Soviet ships.</p>
  <div id="eclm" class="mapbox" style="aspect-ratio:2/1"></div><div id="eclr" class="mt-m"></div>
  <div class="two mt-l"><div><h3>Who received it</h3><div id="ecrec"></div><p class="note">Billions of US dollars. Reverse Lend-Lease, mostly from the British Empire, came to $${LL.reverse_bn} billion.</p></div><div><h3>Tons shipped to the USSR by year</h3><div id="ecly"></div></div></div>
  <h3 class="mt-l">What went to the Soviet Union</h3><div id="ecit"></div>`)}
  ${section('ect', `<h3>Every figure</h3><div class="ctl"><input id="ecq" type="search" placeholder="Filter by country or category" aria-label="Filter figures"></div><div id="ectab"></div>
  ${cites(['Wikipedia: "World War II aircraft production", "Military production during World War II", "Lend-Lease" (fetched December 2026; these figures are marked checked).', 'Harrison (ed.), The Economics of World War II (1998); Overy, Why the Allies Won (1995); Ellis, The World War II Databook (1993); USSBS Oil Division Final Report (1945); Motter, The Persian Corridor and Aid to Russia (1952). Tank, artillery, warship, shipping, resource-by-year and labour figures were compiled from these standard works and not checked line by line; sources often differ by 10% or more.'])}`)}`;
  // small multiples
  const sm = $('#ecsm'); sm.style.cssText = 'display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px';
  for (const k of cats) { const d = document.createElement('div'); d.innerHTML = `<h4><a href="#economy/${encodeURIComponent(k)}">${esc(ECAT[k])}</a></h4><div></div>`; sm.append(d);
    const R = P.filter(r => r.cat === k), cs = [...new Set(R.map(r => r.c))], xs = k === 'munitions' ? d3.range(1940, 1945) : YR;
    lineChart($('div', d), xs, cs.map(c => ({n: cName(c), c: natCol(c, [...new Set(P.map(r => r.c))].indexOf(c)), v: xs.map(y => R.find(r => r.c === c && r.y === y)?.v ?? null)})), {h: 190, tf: ecVal, label: ECAT[k]}); }
  const drawAx = k => { $('#ecax').innerHTML = ''; const R = P.filter(r => r.cat === k); const xs = [...new Set(R.map(r => r.y))].sort();
    colChart($('#ecax'), xs.map(y => ({x: String(y), A: sum(R.filter(r => r.y === y && ecSide(r.c) === 'A'), r => r.v), X: sum(R.filter(r => r.y === y && ecSide(r.c) === 'X'), r => r.v)})), [{k: 'A', n: 'Allies', c: 'var(--a)'}, {k: 'X', n: 'Axis', c: 'var(--x)'}], {tf: ecVal, label: ECAT[k]}); };
  drawAx(cat); $('#ecc').onchange = e => drawAx(e.target.value);
  const gx = d3.range(1938, 1946), gc = [...new Set(E.gdp.filter(r => r.y > 1938).map(r => r.c))];
  lineChart($('#ecgdp'), gx, gc.map((c, i) => ({n: cName(c), c: natCol(c, i), v: gx.map(y => E.gdp.find(r => r.c === c && r.y === y)?.v ?? null)})), {label: 'GDP'});
  const resLine = (box, k) => { const R = E.res.filter(r => k.includes(r.k)), cs = [...new Set(R.map(r => r.c + '|' + r.k))];
    lineChart(box, YR, cs.map((ck, i) => { const [c, kk] = ck.split('|'); return {n: cName(c) + (kk !== k[0] ? ' (' + kk + ')' : ''), c: natCol(c, i), v: YR.map(y => R.find(r => r.c === c && r.k === kk && r.y === y)?.v ?? null)}; }), {h: 220, tf: ecVal}); };
  resLine($('#ecst'), ['steel']); resLine($('#ecoil'), ['oil', 'synthetic oil']);
  $('#ecst').insertAdjacentHTML('afterend', legend([...new Set(E.res.filter(r => r.k === 'steel').map(r => r.c))].map((c, i) => ({n: cName(c), c: natCol(c, i)}))));
  $('#ecoil').insertAdjacentHTML('afterend', legend([...new Set(E.res.filter(r => /oil/.test(r.k)).map(r => r.c + '|' + r.k))].map((ck, i) => ({n: cName(ck.split('|')[0]) + (/synth/.test(ck) ? ' (synthetic)' : ''), c: natCol(ck.split('|')[0], i)}))) + '<p class="note">US output dwarfs everyone else: in 1944 it pumped about twelve times the Soviet total and some sixty times Germany\'s synthetic production.</p>');
  const rc = [...new Set(E.restot.map(r => r.c))], rk = ['coal', 'iron ore', 'oil', 'steel'];
  sortable($('#ecrt'), rc.map(c => Object.assign({c, s: ecSide(c)}, ...rk.map(k => ({[k]: E.restot.find(r => r.c === c && r.k === k)?.v ?? null})))), [{t: 'Country', k: 'c', f: r => cName(r.c), h: r => cLink(r.c)}, {t: 'Side', f: r => SIDE[r.s]}, ...rk.map(k => ({t: k[0].toUpperCase() + k.slice(1), k, n: 1, h: r => r[k] == null ? '—' : ecVal(r[k])}))], {sort: 2});
  $('#eclab').innerHTML = bars(E.labour.map(r => ({n: cName(r.c) + ', ' + r.y, v: r.v, vt: r.v + '%', c: ecSide(r.c) === 'X' ? 'var(--x)' : 'var(--a)', h: '#country/' + r.c})), {max: 60}); wireBars($('#eclab'));
  // Lend-Lease map
  const box = $('#eclm'), bb = box.getBoundingClientRect(), W = bb.width || 900, H = bb.height || 450;
  const proj = d3.geoNaturalEarth1().rotate([-100, 0]).fitExtent([[0, 0], [W, H]], {type: 'MultiPoint', coordinates: [[-79, 72], [-79, -40], [-121, 72], [-121, -40]]}), path = d3.geoPath(proj);
  const lw = d3.scaleSqrt([0, d3.max(LL.routes, r => r.tons)], [1.5, 11]), RC = ['var(--a)', 'var(--cat2)', 'var(--cat1)', 'var(--cat4)', 'var(--cat5)'];
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;background:var(--sea)"><path d="${path(D.landF ??= topojson.feature(D.world, D.world.objects.countries))}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>${LL.routes.map((r, i) => `<path data-i="${i}" d="${path({type: 'LineString', coordinates: r.pts})}" fill="none" stroke="${RC[i]}" stroke-width="${lw(r.tons)}" stroke-linecap="round" stroke-linejoin="round" opacity=".8" style="cursor:pointer"><title>${esc(r.n)}: ${fmt(r.tons)} tons (${Math.round(r.share * 100)}%)</title></path>`).join('')}</svg>`;
  $('#eclr').innerHTML = bars(LL.routes.map((r, i) => ({n: r.n, v: r.tons, vt: fmt(r.tons) + ' tons · ' + Math.round(r.share * 100) + '%', c: RC[i]}))) + `<p class="note">${LL.routes.map(r => `<b>${esc(r.n)}.</b> ${esc(r.note)}`).join(' ')} Line width shows tonnage. Route lines are schematic.</p>`;
  $('#ecrec').innerHTML = bars(LL.recip.map(r => ({n: r.n, v: r.usd_bn, vt: '$' + r.usd_bn + 'bn', c: 'var(--a)', h: r.c ? '#country/' + r.c : null}))); wireBars($('#ecrec'));
  colChart($('#ecly'), LL.years.map(r => ({x: String(r.y), t: r.tons})), [{k: 't', n: 'Tons', c: 'var(--a)'}], {h: 220});
  sortable($('#ecit'), LL.items, [{t: 'Item', k: 'n'}, {t: 'Quantity', k: 'v', n: 1}, {t: 'Unit', k: 'unit'}], {sort: 1});
  // all figures
  const ALL = [...P.map(r => ({...r, kind: ECAT[r.cat] || r.cat})), ...E.gdp.map(r => ({...r, kind: 'GDP ($ billion, 1990)'})), ...E.res.map(r => ({...r, kind: r.k[0].toUpperCase() + r.k.slice(1) + ' (' + r.unit + ')'}))];
  const draw = () => { const q = snorm($('#ecq').value); sortable($('#ectab'), ALL.filter(r => !q || snorm(cName(r.c) + ' ' + r.kind).includes(q)), [{t: 'Country', f: r => cName(r.c), h: r => cLink(r.c)}, {t: 'Year', k: 'y', n: 1, h: r => String(r.y)}, {t: 'Figure', k: 'kind'}, {t: 'Value', k: 'v', n: 1, h: r => ecVal(r.v)}, {t: 'Checked', f: r => r.ver ? 'yes' : 'no'}, {t: 'Source', k: 'src', h: r => `<small>${esc(r.src)}</small>`}], {sort: 1, dir: 1, per: 60, csv: 'ww2-economy'}); };
  $('#ecq').addEventListener('input', debounce(draw, 120)); draw();
  if (arg && cats.includes(arg)) $('#ecp').scrollIntoView({block: 'start'});
};
