/* minute-by-minute battle maps */
async function loadTacIndex() { return D.TX ??= await getJSON('data/tactical/index.json').catch(() => []); }
const tms = s => Date.parse(s + (s.length <= 16 ? ':00Z' : 'Z'));
const tfmt = ms => { const d = new Date(ms); return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}, ${String(d.getUTCHours()).padStart(2, '0')}:${String(d.getUTCMinutes()).padStart(2, '0')}`; };
VIEWS.tactical = async (M, id) => {
  const X = await loadTacIndex();
  if (!id) { M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Battle maps</p><h2>${X.length} battles, hour by hour</h2><p>Divisions, corps, fleets and task forces moving across the battlefield, with the front lines and a running account of each phase. Pick a battle, then press Play or drag the slider.</p></div></section>${section('tx', `<div class="cards">${X.map(x => `<a class="card" href="#tactical/${x.id}"><h3>${esc(x.n)}</h3><p>${esc(x.start.slice(0, 10))} to ${esc(x.end.slice(0, 10))}</p></a>`).join('')}</div>`)}`; return; }
  M.innerHTML = '<p class="loading band">Loading battle map…</p>';
  const T = await getJSON(`data/tactical/${id}.json`).catch(() => null); if (!T) return VIEWS.notfound(M);
  const t0 = tms(T.start), t1 = tms(T.end), ph = T.phases.map(p => ({...p, ms: tms(p.t)})); const U = T.units.map(u => ({...u, tr: u.track.map(s => ({...s, ms: tms(s.t)}))}));
  const L = T.lines.map(l => ({...l, ms: tms(l.t)})); const b = D.BI[id];
  M.innerHTML = `<section class="band"><div class="wrap"><p class="kick"><a href="#tactical">Battle maps</a>${b ? ` · <a href="#battle/${id}">${esc(b.n)}</a>` : ''}</p><h2>${esc(T.n)}</h2>
  <div class="tacbar"><button id="tplay">Play</button><input id="tsl" type="range" min="${t0}" max="${t1}" step="60000" value="${t0}" aria-label="Time"><b id="ttime"></b></div>
  <div class="tacgrid"><div><div id="tmap" style="border:1px solid var(--line);border-radius:6px;overflow:hidden"></div>${legend([{n: 'Allied', c: 'var(--a)'}, {n: 'Axis', c: 'var(--x)'}])}<p class="note">Positions are headquarters or main lines of advance, not full frontages. Dashed lines are each side's front. Faded units have been destroyed, routed or sunk; a bar under a unit shows its remaining strength where known. Thick borders mark units in action. Scroll or pinch to zoom; drag to pan.</p></div>
  <div><ol class="tph" id="tph">${ph.map((p, i) => `<li data-i="${i}"><b>${esc(tfmt(p.ms))}</b><h4>${esc(p.h)}</h4><p>${esc(p.txt)}</p></li>`).join('')}</ol></div></div>${cites([T.src].flat())}</div></section>`;
  const box = $('#tmap'); const W = box.clientWidth || 700, H = Math.round(W * .72);
  const [w, s, e, n] = T.box, pad = .06 * Math.max(e - w, n - s), cx = (w + e) / 2;
  const proj = d3.geoMercator().rotate([-cx, 0]).fitExtent([[0, 0], [W, H]], {type: 'MultiPoint', coordinates: [[w - pad, s - pad], [e + pad, n + pad]]});
  let ZT = d3.zoomIdentity; const P = (lo, la) => ZT.apply(proj([lo, la])); const land = D.landF ??= topojson.feature(D.world, D.world.objects.countries);
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="display:block;width:100%;height:auto;background:var(--sea);cursor:grab"><g id="tz"><path d="${d3.geoPath(proj)(land)}" fill="var(--land)" stroke="var(--line)" stroke-width=".6" vector-effect="non-scaling-stroke"/></g><g id="tlines"></g><g id="tplaces"></g><g id="tunits"></g></svg>`;
  const places = () => $('#tplaces').innerHTML = T.places.map(p => { const [x, y] = P(p.lo, p.la); return `<circle cx="${x}" cy="${y}" r="2.2" fill="var(--ink)" opacity=".6"/><text x="${x + 4}" y="${y - 3}" font-size="10" fill="var(--ink)" opacity=".75" paint-order="stroke" stroke="var(--bg)" stroke-width="2.5">${esc(p.n)}</text>`; }).join('');
  places(); { const svg = d3.select(box).select('svg'); svg.call(d3.zoom().scaleExtent([1, 40]).on('zoom', ev => { ZT = ev.transform; svg.select('#tz').attr('transform', ZT); places(); draw(+$('#tsl').value); })); }
  const pos = (u, ms) => { const tr = u.tr; if (ms < tr[0].ms) return null; const i = d3.bisector(q => q.ms).right(tr, ms) - 1; const a = tr[i], c = tr[i + 1]; let st = null, str = null;
    for (let j = 0; j <= i; j++) { if (typeof tr[j].s === 'string') st = tr[j].s; else if (typeof tr[j].s === 'number') str = tr[j].s; else st = null; }
    if (!c) return {la: a.la, lo: a.lo, st, str}; const k = (ms - a.ms) / (c.ms - a.ms); return {la: a.la + (c.la - a.la) * k, lo: a.lo + (c.lo - a.lo) * k, st, str}; };
  const labs = ms => { const bx = []; let out = '';
    for (const u of [...U].sort((a, b) => (/army|corps|fleet|carrier|front/.test(b.kind) ? 1 : 0) - (/army|corps|fleet|carrier|front/.test(a.kind) ? 1 : 0))) { const p = pos(u, ms); if (!p) continue; const [x, y] = P(p.lo, p.la); const nm = u.n.replace(/\s*\(.*?\)/, ''); const kk = 1, w2 = nm.length * 5.6 / kk, r = [x + 12 / kk, y - 6 / kk, w2, 12 / kk];
      if (bx.some(b => r[0] < b[0] + b[2] && b[0] < r[0] + r[2] && r[1] < b[1] + b[3] && b[1] < r[1] + r[3])) continue; bx.push(r, [x - 10 / kk, y - 7 / kk, 20 / kk, 14 / kk]);
      out += `<text x="${x + 12}" y="${y + 4}" font-size="10.5" font-weight="600" fill="${u.side === 'X' ? 'var(--x)' : 'var(--a)'}" paint-order="stroke" stroke="var(--bg)" stroke-width="3" opacity="${/sunk|destroyed|routed/.test(p.st || '') ? .45 : 1}">${esc(nm)}</text>`; }
    return out; };
  const draw = ms => { $('#ttime').textContent = tfmt(ms);
    const cur = {}; for (const l of L) if (l.ms <= ms) cur[l.side] = l;
    $('#tlines').innerHTML = Object.values(cur).map(l => `<path d="${d3.line()(l.pts.map(([lo, la]) => P(lo, la)))}" fill="none" stroke="${l.side === 'X' ? 'var(--x)' : 'var(--a)'}" stroke-width="2.5" stroke-dasharray="7 4" opacity=".85"/>`).join('');
    $('#tunits').innerHTML = U.map(u => { const p = pos(u, ms); if (!p) return ''; const [x, y] = P(p.lo, p.la); const col = u.side === 'X' ? 'var(--x)' : 'var(--a)', dead = /sunk|destroyed|routed|surrender/.test(p.st || ''), sw = 9, sh = 6;
      const trail = u.tr.filter(q => q.ms <= ms).map(q => P(q.lo, q.la)); trail.push([x, y]);
      const naval = /ship|carrier|battleship|cruiser|destroyer|submarine|task|fleet/.test(u.kind);
      return `<path d="${d3.line()(trail)}" fill="none" stroke="${col}" stroke-width="1.2" opacity=".35"/><g opacity="${dead ? .35 : 1}" transform="translate(${x},${y})"><title>${esc(u.n)}${u.cmd ? ' (' + esc(u.cmd) + ')' : ''}${p.st ? ' — ' + esc(p.st) : ''}</title><rect x="${-sw}" y="${-sh}" width="${2 * sw}" height="${2 * sh}" fill="var(--bg)" stroke="${col}" stroke-width="${p.st === 'engaged' ? 2.4 : 1.4}"/>${naval ? `<path d="M${-sw + 2} 0 Q0 ${sh + 1} ${sw - 2} 0" fill="none" stroke="${col}"/>` : `<path d="M${-sw} ${-sh}L${sw} ${sh}M${sw} ${-sh}L${-sw} ${sh}" stroke="${col}"/>`}${p.str != null ? `<rect x="${-sw}" y="${sh + 2}" width="${2 * sw * p.str}" height="2.5" fill="${col}"/>` : ''}</g>`; }).join('') + labs(ms);
    let pi = -1; ph.forEach((q, i) => { if (q.ms <= ms) pi = i; }); $$('#tph li').forEach((li, i) => li.classList.toggle('on', i === pi)); if (pi !== lastPi) { lastPi = pi; const li = $$('#tph li')[pi], ol = $('#tph'); if (li && ol) ol.scrollTo({top: li.offsetTop - ol.offsetTop - 8, behavior: 'smooth'}); } };
  let lastPi = -2;
  const sl = $('#tsl'); sl.oninput = () => draw(+sl.value);
  $$('#tph li').forEach(li => li.onclick = () => { sl.value = ph[+li.dataset.i].ms; draw(+sl.value); });
  let timer = null; const stopP = () => { clearInterval(timer); timer = null; const b = $('#tplay'); if (b) b.textContent = 'Play'; };
  $('#tplay').onclick = () => { if (timer) return stopP(); if (+sl.value >= t1) sl.value = t0; $('#tplay').textContent = 'Pause'; const step = (t1 - t0) / 600; timer = setInterval(() => { const v = Math.min(t1, +sl.value + step); sl.value = v; draw(v); if (v >= t1) stopP(); }, 50); };
  cleanup.push(stopP); draw(t0);
};
