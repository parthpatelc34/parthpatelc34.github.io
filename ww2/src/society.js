/* home fronts, intelligence and deception, documents and photographs */
const loadHomefront = () => D.HF ??= getJSON('data/homefront.json');
const loadIntel = () => D.INT ??= getJSON('data/intel.json').then(d => d.items.map(x => ({...x, t0: d2t(x.d), t1: d2t(x.e) ?? d2t(x.d)})));
const loadDocs = () => D.DOC ??= getJSON('data/documents.json').then(d => ({...d, docs: d.docs.map(x => ({...x, t0: d2t(x.d)}))}));
const SOC_C = ['GBR', 'DEU', 'SUN', 'JPN', 'USA'];
function lightbox(p) {
  let L = $('#soclb'); if (!L) { L = document.createElement('div'); L.id = 'soclb'; L.className = 'soc-lb'; document.body.append(L); L.onclick = e => { if (e.target === L || e.target.closest('.soc-x')) L.hidden = true; }; document.addEventListener('keydown', e => { if (e.key === 'Escape') L.hidden = true; }); }
  L.innerHTML = `<figure><button class="soc-x" aria-label="Close">×</button><img src="${esc(p.thumb.replace(/\/400px-/, '/1024px-'))}" onerror="this.onerror=null;this.src='${esc(p.thumb)}'" alt="${esc(p.desc || p.f)}"><figcaption><b>${esc(p.art || p.desc || p.f)}</b>${p.art && p.desc ? `<br>${esc(p.desc)}` : ''}<br><span class="note">${esc([p.d || p.y, p.by, p.lic].filter(Boolean).join(' · '))} · <a href="${esc(p.url)}" target="_blank" rel="noopener">Wikimedia Commons ↗</a>${p.w ? ` · <a href="${esc(p.w)}" target="_blank" rel="noopener">Wikipedia ↗</a>` : ''}</span></figcaption></figure>`;
  L.hidden = false;
}
const socGrid = (list, cap) => `<div class="soc-grid">${list.map((p, i) => `<button class="soc-ph" data-i="${i}" title="${esc(p.desc || p.f)}"><img loading="lazy" src="${esc(p.thumb)}" alt="${esc(p.desc || p.f)}"><span>${cap(p)}</span></button>`).join('')}</div>`;
const wireGrid = (el, list) => $$('.soc-ph', el).forEach(b => b.onclick = () => lightbox(list[+b.dataset.i]));
function socWorld(box, pts, opt) {
  const bb = box.getBoundingClientRect(), W = bb.width, H = bb.height;
  const proj = d3.geoNaturalEarth1().fitExtent([[4, 4], [W - 4, H - 4]], {type: 'Sphere'}), path = d3.geoPath(proj);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;background:var(--sea)"><path d="${path(D.landF ??= topojson.feature(D.world, D.world.objects.countries))}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>${pts.map(p => { const q = proj([p.lo, p.la]); return q ? `<circle data-id="${p.id}" cx="${q[0]}" cy="${q[1]}" r="${opt.r(p)}" fill="${opt.c(p)}" fill-opacity="${opt.sel ? (p.id === opt.sel ? .95 : .2) : .6}" stroke="${p.id === opt.sel ? 'var(--ink)' : 'var(--bg)'}" stroke-width="${p.id === opt.sel ? 2 : .8}" style="cursor:pointer"><title>${esc(opt.t(p))}</title></circle>` : ''; }).join('')}</svg>`;
  $$('circle', box).forEach(c => c.onclick = () => opt.click(c.dataset.id));
}

VIEWS.homefront = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading home fronts…</p>';
  const H = await loadHomefront();
  const totI = sum(H.internTotals, x => x.v);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Home fronts</p><h2>Ration books, call-up papers and camps behind the wire</h2>
  <p>Total war reached every kitchen and factory. Governments rationed food, called up tens of millions of men, drew women into work on a scale never seen before, moved children and whole industries out of danger, and locked up people they decided were enemies.</p>
  ${figs([[fmtM(sum(H.mob, m => mid(m.n)) * 1e6), 'men and women mobilised by the countries shown'], [H.women.find(w => w.c === 'SUN').b + '%', 'of Soviet civilian workers were women by 1943'], [fmt(totI), 'civilians interned in four Allied countries'], [H.posters.length, 'posters from seven countries']], 'figs')}</div></section>
  ${section('hfr', `<h3>What a ration bought</h3><div class="ctl"><select id="hfk" aria-label="Item">${[['kcal', 'Calories a day (average intake)'], ['meat', 'Meat, grams a week'], ['fat', 'Fats, grams a week'], ['sugar', 'Sugar, grams a week'], ['bread', 'Bread or staple grain, grams a week']].map(([k, n]) => `<option value="${k}">${n}</option>`).join('')}</select></div>
  <div id="hfch"></div>${legend(SOC_C.map((c, i) => ({n: cName(c), c: natCol(c, i)})))}<p class="note">Ordinary adult civilian; heavy workers, soldiers and children got different rations. A missing bar means the item was not rationed or the figure is unknown. Britain never rationed bread during the war, and the US ration was generous by any standard. Soviet ration cards often could not be honoured.</p>
  <div id="hfnotes" class="note"></div>
  <h3 class="mt-l">Bread in the Soviet Union and besieged Leningrad</h3><div id="hfsg"></div><p class="note">Grams of bread a week. In Leningrad in November 1941 most people got 125 g a day, mixed with sawdust and cellulose.</p>
  ${cites([H.src.rations])}`)}
  ${section('hfm', `<div class="two"><div><h3>Who was called up</h3><p class="note">Men and women mobilised into the armed forces during the war, as a share of the 1939 population.</p><div id="hfmob"></div>${cites([H.src.mob])}</div>
  <div><h3>Women in the workforce</h3><p class="note">Women as a share of the civilian labour force, before the war and at its height.</p><div id="hfw"></div>${legend([{n: 'About 1939', c: 'var(--inc)'}, {n: 'About 1944', c: 'var(--cat1)'}])}<div id="hfwn" class="note"></div>${cites([H.src.women])}</div></div>`)}
  ${section('hfi', `<h3>Internment</h3><p>After Pearl Harbor the United States removed ${fmt(120000)} people of Japanese descent, two-thirds of them American citizens, from the West Coast to camps inland. Canada did the same to its Japanese Canadians; Britain and Australia interned 'enemy aliens', many of them refugees from Nazism.</p>
  <div id="hfmap" class="mapbox" style="aspect-ratio:2/1"></div><p class="note">Circles sized by peak population. Click one for details.</p><div id="hfid" class="mt-m"></div>
  <div class="mt-m">${bars(H.internTotals.map(x => ({n: x.n, v: x.v, c: 'var(--camp)'})))}</div><div id="hfit" class="mt-m"></div>${cites([H.src.intern])}`)}
  ${section('hfe', `<h3>Evacuations</h3><div class="cards">${H.evac.map(e => `<div class="card" style="cursor:default"><h3>${esc(e.n)}</h3><p class="note">${esc(cName(e.c))} · ${esc(dRange(d2t(e.d), d2t(e.e)))} · ${fmt(e.people)} people</p><p>${esc(e.txt)}</p><p>${wlink(e.w, 'Wikipedia ↗')}</p></div>`).join('')}</div>${cites([H.src.evac])}`)}
  ${section('hfp', `<h3>Posters</h3><div class="ctl"><select id="hfpc" aria-label="Country"><option value="">Every country</option>${[...new Set(H.posters.map(p => p.c))].map(c => `<option value="${c}">${esc(cName(c))}</option>`).join('')}</select></div><div id="hfpg"></div><p class="note">Click a poster to enlarge it. Years come from Commons metadata and are often approximate.</p>${cites([H.src.posters])}`)}`;
  const yrs = d3.range(1939, 1946);
  const drawR = () => { const k = $('#hfk').value, box = $('#hfch'); box.innerHTML = '';
    const rows = yrs.map(y => Object.assign({x: String(y)}, ...SOC_C.map(c => { const r = H.rations.find(r => r.c === c && r.y === y); return {[c]: r ? mid(r[k]) : null}; }))).filter(r => SOC_C.some(c => r[c]));
    colChart(box, rows, SOC_C.map((c, i) => ({k: c, n: cName(c), c: natCol(c, i)})), {group: 1, yf: d3.format(','), tf: v => v == null ? 'not rationed or unknown' : fmt(v) + (k === 'kcal' ? ' kcal' : ' g')});
    $('#hfnotes').innerHTML = H.rations.filter(r => r.note).map(r => `<p><b>${esc(cName(r.c))} ${r.y}:</b> ${esc(r.note)}</p>`).join(''); };
  $('#hfk').onchange = drawR; drawR();
  $('#hfsg').innerHTML = bars(H.siege.map(s => ({n: s.n, v: s.bread, vt: fmt(s.bread) + ' g', c: /Leningrad/.test(s.n) ? 'var(--x)' : 'var(--red)'})));
  $('#hfmob').innerHTML = bars([...H.mob].sort((a, b) => mid(b.n) / b.pop - mid(a.n) / a.pop).map((m, i) => ({n: cName(m.c), v: 100 * mid(m.n) / m.pop, vt: `${(100 * mid(m.n) / m.pop).toFixed(1)}%`, html: `${esc(cName(m.c))} <small class="note">${Array.isArray(m.n) ? m.n.join('–') : m.n}m</small>`, c: natCol(m.c, i), h: '#country/' + m.c})), {max: 25}); wireBars($('#hfmob'));
  colChart($('#hfw'), H.women.map(w => ({x: cName(w.c), a: w.a, b: w.b})), [{k: 'a', n: 'About 1939', c: 'var(--inc)'}, {k: 'b', n: 'About 1944', c: 'var(--cat1)'}], {group: 1, ymax: 60, yf: v => v + '%', tf: v => v + '%', every: 1});
  $('#hfwn').innerHTML = H.women.filter(w => w.note).map(w => `${esc(cName(w.c))}: ${esc(w.note)}.`).join(' ');
  const IN = H.intern, sel = IN.find(x => x.id === arg), rr = d3.scaleSqrt([0, d3.max(IN, x => x.pop)], [3, 18]);
  socWorld($('#hfmap'), IN, {extent: [[-125, 55], [150, -38], [-3, 56]], r: x => rr(x.pop), c: x => ({USA: 'var(--u)', CAN: 'var(--cat1)', GBR: 'var(--cat6)', AUS: 'var(--ex)'})[x.c] || 'var(--camp)', sel: sel?.id, t: x => `${x.n}: ${fmt(x.pop)}`, click: id => go('homefront/' + id)});
  if (sel) { $('#hfid').innerHTML = `<h3>${esc(sel.n)}</h3><p class="note">${esc(sel.k)} · ${esc(cName(sel.c))} · ${esc(dRange(d2t(sel.d), d2t(sel.e)))} · peak ${fmt(sel.pop)}</p><p>${esc(sel.txt)}</p><p>${wlink(sel.w, 'Wikipedia ↗')}</p>`; $('#hfi').scrollIntoView(); }
  sortable($('#hfit'), IN, [{t: 'Camp', k: 'n', h: x => `<a href="#homefront/${x.id}">${esc(x.n)}</a>`}, {t: 'Kind', k: 'k'}, {t: 'Country', f: x => cName(x.c)}, {t: 'Opened', k: 'd'}, {t: 'Closed', k: 'e'}, {t: 'Peak population', n: 1, k: 'pop', h: x => fmt(x.pop)}], {sort: 5});
  const drawP = () => { const c = $('#hfpc').value, L = H.posters.filter(p => !c || p.c === c); $('#hfpg').innerHTML = socGrid(L, p => esc(cName(p.c)) + (p.y ? ' · ' + p.y : '')); wireGrid($('#hfpg'), L); };
  $('#hfpc').onchange = drawP; drawP();
};

const INTK = {codebreaking: ['Codebreaking', 'var(--cat1)'], 'spy ring': ['Spies and spy rings', 'var(--x)'], deception: ['Deception', 'var(--cat4)'], agency: ['Agencies', 'var(--inc)']};
VIEWS.intel = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const R = await loadIntel(), sel = R.find(x => x.id === arg);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The secret war</p><h2>Codebreakers, spies and the art of deception</h2>
  <p>Bletchley Park read Hitler's signals, American codebreakers found the Japanese fleet at Midway, a Soviet agent in Tokyo told Stalin Japan would not attack, and a dead man carrying fake letters sent German divisions to Greece. This is the war fought with ciphers, double agents, rubber tanks and radio noise.</p>
  ${figs(Object.entries(INTK).map(([k, [n]]) => [R.filter(x => x.k === k).length, n.toLowerCase()]), 'figs')}</div></section>
  ${section('intl', `<div id="intt"></div>${legend(Object.values(INTK).map(([n, c]) => ({n, c})))}<p class="note">Bars span the years an operation or network was active. Click one to read about it.</p><div id="intd" class="mt-m"></div>
  ${Object.entries(INTK).map(([k, [n]]) => `<h3 class="mt-l">${n}</h3><div class="cards">${R.filter(x => x.k === k).sort((a, b) => a.t0 - b.t0).map(x => `<a class="card" id="int-${x.id}" href="#intel/${x.id}"${x === sel ? ' style="border-color:var(--sel)"' : ''}><h3>${esc(x.n)}</h3><p>${esc(cName(x.c))} · ${esc(dRange(x.t0, x.t1, {month: 1}))}</p></a>`).join('')}</div>`).join('')}
  ${cites([R[0]?.src, 'Compiled for this site from standard histories; not checked line by line against a fetched source.'])}`)}`;
  const box = $('#intt'), W = box.clientWidth || 800, lanes = Object.keys(INTK), rows = [];
  const x = d3.scaleTime().domain([new Date(Date.UTC(1932, 0, 1))]).clamp(true).domain([new Date(Date.UTC(1932, 0, 1)), new Date(Date.UTC(1946, 0, 1))]).range([110, W - 10]);
  const T = d => new Date(T0 + d * 864e5);
  const items = [...R].sort((a, b) => a.t0 - b.t0).map(it => { const L = lanes.indexOf(it.k); rows[L] ??= []; let r = rows[L].findIndex(e => e < x(T(it.t0)) - 4); if (r < 0) { r = rows[L].length; rows[L].push(0); } rows[L][r] = Math.max(x(T(it.t1)), x(T(it.t0)) + 8); return {...it, L, r}; });
  const off = lanes.map((_, i) => 20 + lanes.slice(0, i).reduce((s, l, j) => s + (rows[j]?.length || 1) * 12 + 14, 0)), Ht = off[lanes.length - 1] + (rows[lanes.length - 1]?.length || 1) * 12 + 24;
  box.innerHTML = `<svg viewBox="0 0 ${W} ${Ht}" style="width:100%;height:${Ht}px" class="chart">${x.ticks(d3.timeYear.every(2)).map(t => `<line class="gl" x1="${x(t)}" x2="${x(t)}" y1="10" y2="${Ht - 16}"/><text x="${x(t)}" y="${Ht - 4}" text-anchor="middle">${t.getUTCFullYear()}</text>`).join('')}
  ${lanes.map((l, i) => `<text x="0" y="${off[i] + 9}">${INTK[l][0]}</text>`).join('')}
  ${items.map(it => { const x0 = x(T(it.t0)), x1 = Math.max(x(T(it.t1)), x0 + 6); return `<rect data-id="${it.id}" x="${x0}" y="${off[it.L] + it.r * 12}" width="${x1 - x0}" height="9" rx="3" fill="${INTK[it.k][1]}" opacity="${sel && sel !== R.find(z => z.id === it.id) ? .35 : 1}" style="cursor:pointer"><title>${esc(it.n)}: ${esc(dRange(it.t0, it.t1))}</title></rect>`; }).join('')}</svg>`;
  $$('rect[data-id]', box).forEach(r => r.onclick = () => go('intel/' + r.dataset.id));
  if (sel) { $('#intd').innerHTML = `<h3>${esc(sel.n)}</h3><p class="note">${esc(INTK[sel.k][0])} · ${cLink(sel.c)} · ${esc(dRange(sel.t0, sel.t1))}</p><p>${esc(sel.txt)}</p><p>${wlink(sel.w, 'Wikipedia ↗')}${sel.la != null ? ` · <a href="#war/${sel.d < '1937-07-07' ? '1937-07-07' : sel.d}">See the war on this date</a>` : ''}</p>`; }
};

const DOCK = {speech: 'Speeches and broadcasts', treaty: 'Treaties and declarations', order: 'Orders and directives'};
VIEWS.documents = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const {docs, photos} = await loadDocs(), sel = docs.find(x => x.id === arg);
  const ths = Object.keys(TH).filter(t => photos.some(p => p.th === t));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Primary sources</p><h2>The words and pictures of the war</h2>
  <p>The speeches that rallied nations, the pacts that started and ended the war, the orders that unleashed invasions and atrocities, and the photographs that fixed the war in memory.</p>
  ${figs([[docs.filter(d => d.k === 'speech').length, 'speeches'], [docs.filter(d => d.k === 'treaty').length, 'treaties and declarations'], [docs.filter(d => d.k === 'order').length, 'orders'], [photos.length, 'photographs']], 'figs')}</div></section>
  ${section('docd', `${Object.entries(DOCK).map(([k, n]) => `<h3 class="mt-l">${n}</h3><div class="soc-docs">${docs.filter(d => d.k === k).sort((a, b) => a.t0 - b.t0).map(d => `<article class="soc-doc${d === sel ? ' sel' : ''}" id="doc-${d.id}"><h4>${esc(d.n)}</h4><p class="note">${esc(dstr(d.t0))} · ${esc(d.place)} · ${esc(d.by)}</p><blockquote>${esc(d.q)}</blockquote><p>${esc(d.txt)}</p><p class="note">${wlink(d.w, 'Wikipedia ↗')}${d.ws ? ' · ' + wlink(d.ws, 'Full text on Wikisource ↗') : ''} · <a href="#war/${d.d < '1937-07-07' ? '1937-07-07' : d.d}">The war that day</a></p></article>`).join('')}</div>`).join('')}
  ${cites([docs[0]?.src, 'Summaries written for this site; excerpts are the widely quoted English versions.'])}`)}
  ${section('docp', `<h3>Photographs</h3><div class="ctl"><select id="dpth" aria-label="Theatre"><option value="">Every theatre</option>${ths.map(t => `<option value="${t}">${esc(TH[t] === 'Elsewhere' ? 'Politics and home fronts' : TH[t])}</option>`).join('')}</select><select id="dpy" aria-label="Year"><option value="">Every year</option>${[...new Set(photos.map(p => p.y))].sort().map(y => `<option>${y}</option>`).join('')}</select></div><div id="dpg"></div>
  <p class="note">The lead photograph of each Wikipedia article, with its Commons description, author and licence. Click to enlarge.</p>${cites(['Wikimedia Commons and English Wikipedia (fetched via their APIs)'])}`)}`;
  const draw = () => { const t = $('#dpth').value, y = $('#dpy').value; const L = photos.filter(p => (!t || p.th === t) && (!y || p.y == y)).sort((a, b) => a.y - b.y);
    $('#dpg').innerHTML = (t ? [t] : ths).map(th => { const G = L.filter(p => p.th === th); return G.length ? `<h4 class="mt-m">${esc(TH[th] === 'Elsewhere' ? 'Politics and home fronts' : TH[th])}</h4>` + socGrid(G, p => esc(p.art) + ' · ' + p.y) : ''; }).join('');
    $$('.soc-grid', $('#dpg')).forEach((g, i) => { const th = (t ? [t] : ths).filter(h => L.some(p => p.th === h))[i]; wireGrid(g, L.filter(p => p.th === th)); }); };
  for (const id of ['dpth', 'dpy']) $('#' + id).onchange = draw; draw();
  if (sel) $('#doc-' + sel.id)?.scrollIntoView({block: 'center'});
};
/* helpers other views can call: intelFor(battleId-ish words), docsOn(iso date) */
async function docsOn(iso) { const {docs} = await loadDocs(); return docs.filter(d => d.d === iso); }
async function intelAt(t) { const R = await loadIntel(); return R.filter(x => x.t0 <= t && x.t1 >= t); }
