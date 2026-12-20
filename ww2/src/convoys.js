/* convoys */
async function loadConvoys() { if (D.CV) return D.CV; D.CV = (await getJSON('data/convoys.json').catch(() => [])).map(c => ({...c, t0: d2t(c.d), t1: d2t(c.e) ?? d2t(c.d)})); return D.CV; }
const cvSeries = c => (c.n.match(/Convoy ([A-Z]+)[ -]?\d/) || [])[1] || (c.side === 'X' ? 'Axis' : /Malta|Pedestal|Harpoon|Vigorous|Halberd|Substance|Excess|Tiger|Collar|Stoneage|MW/.test(c.n) ? 'Malta' : 'Other');
VIEWS.convoys = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading convoys…</p>';
  const C = await loadConvoys(); const sel = arg ? C.find(c => c.id === arg) : null;
  const ser = d3.rollups(C, v => [v.length, sum(v, c => c.sunk || 0)], cvSeries).sort((a, b) => b[1][0] - a[1][0]);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">The war at sea</p><h2>${C.length} convoys and the battles fought over them</h2>
  <p>The Atlantic convoys that met the wolf packs, every Arctic convoy to Murmansk and Archangel that saw action, the Malta relief convoys and the Axis supply convoys of the Mediterranean and the Pacific, each with its route, size and losses.</p>
  ${figs([[fmt(sum(C, c => c.ships || 0)), 'merchant ships sailed'], [fmt(sum(C, c => c.sunk || 0)), 'sunk'], [C.filter(c => c.side === 'X').length, 'Axis convoys'], [ser.length, 'series']], 'figs')}</div></section>
  ${section('cvv', `<div class="two"><div><div id="cvmap" class="mapbox" style="aspect-ratio:16/10"></div><p class="note">Routes are the usual tracks for each series, not each convoy's exact course. Thicker, redder lines lost more ships. Click a route.</p><div id="cvd" class="mt-m"></div></div>
  <div><h3>Losses by series</h3><div id="cvs"></div><h3 class="mt-m">The costliest convoys</h3><div id="cvtop"></div></div></div>
  <h3 class="mt-l">Every convoy</h3><div id="cvt"></div>${cites(['Roskill, The War at Sea; Rohwer, Chronology of the War at Sea; Blair, Hitler\'s U-boat War; Woodman, Arctic Convoys and Malta Convoys; Wikipedia. Compiled for this site and not checked item by item.'])}`)}`;
  $('#cvs').innerHTML = bars(ser.map(([s, [n, k]]) => ({n: `${s} (${n})`, v: k, c: 'var(--ship)'})));
  const top = [...C].sort((a, b) => (b.sunk || 0) - (a.sunk || 0)).slice(0, 12);
  $('#cvtop').innerHTML = bars(top.map(c => ({n: c.n, v: c.sunk || 0, c: c.side === 'X' ? 'var(--x)' : 'var(--ship)', h: '#convoys/' + c.id}))); wireBars($('#cvtop'));
  const box = $('#cvmap'), r = box.getBoundingClientRect(), W = r.width, H = r.height;
  const proj = d3.geoNaturalEarth1().fitExtent([[4, 4], [W - 4, H - 4]], {type: 'MultiPoint', coordinates: C.flatMap(c => c.pts)}); const path = d3.geoPath(proj);
  const mx = d3.max(C, c => c.sunk || 0) || 1;
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;background:var(--sea)"><path d="${path(D.landF ??= topojson.feature(D.world, D.world.objects.countries))}" fill="var(--land)" stroke="var(--line)" stroke-width=".5"/>${C.map(c => `<path data-id="${c.id}" d="${path({type: 'LineString', coordinates: c.pts})}" fill="none" stroke="${c.side === 'X' ? 'var(--x)' : (c.sunk || 0) > 3 ? 'var(--red)' : 'var(--a)'}" stroke-width="${1 + 5 * (c.sunk || 0) / mx}" opacity="${sel ? (c === sel ? 1 : .12) : .45}" style="cursor:pointer"><title>${esc(c.n)}: ${c.sunk ?? '?'} sunk</title></path>`).join('')}</svg>`;
  $$('#cvmap path[data-id]').forEach(p => p.onclick = () => go('convoys/' + p.dataset.id));
  if (sel) $('#cvd').innerHTML = `<h3>${esc(sel.n)}</h3><p class="note">${esc(sel.route || '')} · ${esc(dstr(sel.t0))} – ${esc(dstr(sel.t1))}</p><p>${esc(sel.txt || '')}</p>${figs([[sel.ships ?? '—', 'merchant ships'], [sel.sunk ?? '—', 'sunk'], [sel.lost_esc ?? '—', 'escorts lost']])}<p>${esc(sel.attackers || '')}</p><p>${sel.wiki ? `<a href="${esc(sel.wiki)}" target="_blank" rel="noopener">Wikipedia ↗</a> · ` : ''}<a href="#war/${sel.d}">See it on the war map</a></p>`;
  sortable($('#cvt'), C, [{t: 'Convoy', k: 'n', h: c => `<a href="#convoys/${c.id}">${esc(c.n)}</a>`}, {t: 'Route', f: c => c.route || ''}, {t: 'Sailed', k: 't0', h: c => dshort(c.t0)}, {t: 'Ships', n: 1, f: c => c.ships ?? null}, {t: 'Sunk', n: 1, f: c => c.sunk ?? null}, {t: 'Attacked by', f: c => c.attackers || ''}], {sort: 2, href: c => '#convoys/' + c.id, per: 60});
};
