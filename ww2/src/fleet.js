/* warship registry (Wikidata) */
const NAVX = /Kriegsmarine|Imperial Japanese|Royal Italian|Regia Marina|Romanian|Hungarian|Bulgarian|Finnish|Thai|Manchukuo|Reichsmarine/;
async function loadFleet() { if (D.FL) return D.FL; D.FL = await getJSON('data/fleet.json').catch(() => []);
  D.FLI = {}; D.FLN = {};
  for (const s of D.FL) { s.nv = (s.op || s.fl || [''])[0]; s.sd = NAVX.test(s.nv) ? 'X' : s.nv ? 'A' : ''; s.ya = s.a ? +s.a.slice(0, 4) : null; D.FLI[s.id] = s; D.FLN[fleetKey(s.n)] = s; }
  return D.FL; }
const fleetKey = n => snorm(String(n).replace(/^(German|Japanese|Italian|French|Soviet|Romanian|Finnish|Dutch|Greek|Polish|Norwegian|Yugoslav|Thai) (submarine|destroyer|cruiser|battleship|aircraft carrier|escort carrier|light cruiser|heavy cruiser|torpedo boat|minesweeper|patrol boat|gunboat|corvette|frigate|escort ship|seaplane tender|minelayer|auxiliary cruiser|ship) /i, '').replace(/\s*\(.*?\)$/, '').replace(/^(USS|HMS|HMAS|HMCS|HMNZS|HNLMS|HNoMS|ORP|FS|SS|MV|HMT|USAT) /, '$1 '));
VIEWS.fleet = async M => {
  M.innerHTML = '<p class="loading band">Loading 7,800 ships…</p>';
  const F = await loadFleet(); const R = ['Battleship', 'Aircraft carrier', 'Cruiser', 'Destroyer', 'Escort', 'Submarine', 'Amphibious', 'Mine warfare', 'Merchant', 'Other'];
  const navies = d3.rollups(F, v => v.length, s => s.nv || 'Unknown').sort((a, b) => b[1] - a[1]);
  const yrs = d3.range(1930, 1946).map(y => Object.assign({x: String(y)}, ...['A', 'X'].map(sd => ({[sd]: F.filter(s => s.ya === y && s.sd === sd).length}))));
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The fleets</p><h2>${F.length.toLocaleString()} warships and vessels of the Second World War</h2>
  <p>Every battleship, carrier, cruiser, destroyer, escort, submarine and landing ship that Wikidata ties to the war, with its navy, class, dates of service, the battles it fought and, for ${F.filter(s => s.la != null).length.toLocaleString()} of them, where its wreck or final position lies.</p>
  ${figs(R.slice(0, 6).map(r => [F.filter(s => s.r === r).length.toLocaleString(), r.toLowerCase() + (r.endsWith('s') ? '' : 's')]), 'figs')}</div></section>
  ${section('flv', `<div class="two"><div><h3>Ships entering service, by year</h3><div id="fly"></div>${legend([{n: 'Allied', c: 'var(--a)'}, {n: 'Axis', c: 'var(--x)'}])}<p class="note">By commissioning date, where recorded. The American building programme dwarfs every other.</p></div><div><h3>Navies</h3><div id="fln"></div></div></div>
  <h3 class="mt-l">Wrecks and final positions</h3><div id="flm" class="mapbox" style="aspect-ratio:2/1"></div><p class="note">Each point is a ship with a position in Wikidata, usually where it sank. Hover for its name; click to open it.</p>
  <h3 class="mt-l">Every ship</h3><div class="ctl m-ctl"><input id="flq" type="search" placeholder="Filter by name, class or battle" aria-label="Filter ships"><select id="flr" aria-label="Type"><option value="">Every type</option>${R.map(r => `<option>${r}</option>`).join('')}</select><select id="fln2" aria-label="Navy"><option value="">Every navy</option>${navies.slice(0, 30).map(([n]) => `<option>${esc(n)}</option>`).join('')}</select></div><div id="flt"></div>
  ${cites(['Wikidata: vessels with a Second World War conflict (P607) or part of one; operator, class, service dates, wreck coordinates.'])}`)}`;
  colChart($('#fly'), yrs, [{k: 'A', n: 'Allied', c: 'var(--a)'}, {k: 'X', n: 'Axis', c: 'var(--x)'}], {});
  $('#fln').innerHTML = bars(navies.slice(0, 14).map(([n, v]) => ({n, v, c: NAVX.test(n) ? 'var(--x)' : 'var(--a)'})));
  { const box = $('#flm'); const cv = document.createElement('canvas'); box.append(cv); const r = box.getBoundingClientRect(), W = r.width, H = r.height, dpr = Math.min(2, devicePixelRatio); cv.width = W * dpr; cv.height = H * dpr; cv.style.width = '100%'; cv.style.height = '100%';
    const g = cv.getContext('2d'); g.scale(dpr, dpr); const proj = d3.geoNaturalEarth1().rotate([-150, 0]).fitExtent([[0, 0], [W, H]], {type: 'Sphere'}), path = d3.geoPath(proj, g); readCols();
    g.beginPath(); path(D.landF ??= topojson.feature(D.world, D.world.objects.countries)); g.fillStyle = COL.land; g.fill();
    const pts = F.filter(s => s.la != null).map(s => { const p = proj([s.lo, s.la]); return p && {s, x: p[0], y: p[1]}; }).filter(Boolean);
    for (const p of pts) { g.globalAlpha = .7; g.fillStyle = p.s.sd === 'X' ? COL.x : COL.a; g.beginPath(); g.arc(p.x, p.y, 2, 0, 7); g.fill(); }
    const tip = document.createElement('div'); tip.className = 'tipb'; tip.hidden = true; box.style.position = 'relative'; box.append(tip);
    const near = ev => { const b = cv.getBoundingClientRect(), x = ev.clientX - b.left, y = ev.clientY - b.top; let best = null, bd = 64; for (const p of pts) { const d = (p.x - x) ** 2 + (p.y - y) ** 2; if (d < bd) { bd = d; best = p; } } return [best, x, y]; };
    cv.onmousemove = ev => { const [p, x, y] = near(ev); cv.style.cursor = p ? 'pointer' : ''; if (p) placeTip(tip, box, x, y, `<b>${esc(p.s.n)}</b><br>${esc(p.s.nv)}${p.s.b ? '<br>' + esc(p.s.b) : ''}`); else tip.hidden = true; };
    cv.onclick = ev => { const [p] = near(ev); if (p) go('vessel/' + p.s.id); }; }
  const draw = () => { const q = snorm($('#flq').value), r = $('#flr').value, n = $('#fln2').value;
    sortable($('#flt'), F.filter(s => (!r || s.r === r) && (!n || s.nv === n) && (!q || snorm([s.n, s.cl, ...(s.war || [])].join(' ')).includes(q))), [{t: 'Ship', k: 'n', h: s => `${SDOT(s.sd)}<a href="#vessel/${s.id}">${esc(s.n)}</a>`}, {t: 'Type', f: s => s.r}, {t: 'Class', f: s => s.cl || ''}, {t: 'Navy', f: s => s.nv}, {t: 'In service', f: s => s.a || ''}, {t: 'Out of service', f: s => s.b || ''}, {t: 'Battles', n: 1, f: s => (s.war || []).length}], {sort: 6, href: s => '#vessel/' + s.id, per: 50}); };
  for (const id of ['flq', 'flr', 'fln2']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
};
VIEWS.vessel = async (M, id) => {
  await loadFleet(); const s = D.FLI[id]; if (!s) return VIEWS.notfound(M);
  const SH = await loadShips().catch(() => []); const k = fleetKey(s.n); const loss = SH.find(x => fleetKey(x.n) === k && (!s.b || Math.abs(d2t(s.b) - x.t0) < 400));
  const sisters = s.cq ? D.FL.filter(x => x.cq === s.cq && x !== s) : [];
  const wars = (s.war || []).map(w => { const m = markOf(slug(w)); return m ? `<a href="${m.h}">${esc(w)}</a>` : esc(w); });
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick"><a href="#fleet">The fleets</a> · ${esc(s.r)}</p><h2>${SDOT(s.sd)}${esc(s.n)}</h2><p>${esc(s.d || '')}${s.cl ? ' · ' + esc(s.cl) : ''}</p>
  ${figs([[esc(s.nv || '—'), 'navy'], [s.a ? esc(s.a.slice(0, 4)) : '?', 'entered service'], [s.b ? esc(s.b.slice(0, 4)) : '—', 'left service'], [s.t ? fmt(s.t) + ' t' : '—', 'displacement']], 'figs')}<p class="note" style="color:inherit;opacity:.8">${s.a ? 'In service ' + esc(dstr(d2t(s.a) ?? null) === '—' ? s.a : s.a) : ''}${s.b ? ' · out of service ' + esc(s.b) : ''}</p>
  <p>${s.w ? `<a href="https://en.wikipedia.org/wiki/${encodeURIComponent(s.w.replace(/ /g, '_'))}" target="_blank" rel="noopener">Wikipedia ↗</a> · ` : ''}<a href="https://www.wikidata.org/wiki/${s.id}" target="_blank" rel="noopener">Wikidata ↗</a></p></div></section>
  ${section('vs', `<div class="two"><div>${s.img ? `<img class="thumb" src="${esc(commons(s.img, 500))}" alt="${esc(s.n)}" loading="lazy" onerror="this.remove()">` : ''}${s.la != null ? `<h3>Final position</h3><div id="vmap"></div>` : ''}
  ${loss ? `<h3 class="mt-m">Loss</h3><p><a href="#ship/${loss.i}">${esc(dstr(loss.t0))}: ${esc(CAUSE[loss.c] || 'lost')}${loss.by ? ' by ' + esc(loss.by) : ''}</a></p><p class="fs-m">${esc(loss.desc || '')}</p>` : ''}</div>
  <div>${wars.length ? `<h3>Battles and operations</h3><ul>${wars.map(w => `<li>${w}</li>`).join('')}</ul>` : ''}${(s.ev || []).length ? `<h3 class="mt-m">Events</h3><p>${s.ev.map(esc).join(' · ')}</p>` : ''}
  ${sisters.length ? `<h3 class="mt-m">${esc(s.cl)}: ${sisters.length + 1} ships in this list</h3><p>${sisters.slice(0, 80).map(x => `<a href="#vessel/${x.id}">${esc(x.n)}</a>`).join(' · ')}</p>` : ''}</div></div>`)}`;
  if (s.la != null) miniMap($('#vmap'), [{la: s.la, lo: s.lo, r: 6, c: s.sd === 'X' ? 'var(--x)' : 'var(--a)', lab: s.n}], {pad: 12, labels: 1, h: 300});
};
