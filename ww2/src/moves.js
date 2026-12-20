/* armies and fleets on the move */
VIEWS.forces = async M => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const F = await loadMoves(); const kinds = [...new Set(F.map(f => f.kind))];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Troop movements</p><h2>${F.length} armies, fronts, fleets, corps and divisions, tracked across the map</h2>
  <p>The headquarters positions of every army group, Soviet front, field army and main fleet, dated through the war, with what each was doing. On the war map they move day by day (zoom in to see corps and divisions); here you can follow any one of them from start to finish.</p>
  ${figs([[F.filter(f => f.side === 'X').length, 'Axis forces'], [F.filter(f => f.side === 'A').length, 'Allied forces'], [fmt(sum(F, f => f.st.length)), 'dated positions']], 'figs')}<p><a class="herobtn" href="#war/1941-07-15">See them move on the war map →</a></p></div></section>
  ${section('fv', `<div class="ctl m-ctl"><input id="fq" type="search" placeholder="Filter by name or commander" aria-label="Filter"><select id="fs" aria-label="Side"><option value="">Both sides</option><option value="A">Allies</option><option value="X">Axis</option></select><select id="fk" aria-label="Kind"><option value="">Every kind</option>${kinds.map(k => `<option>${esc(k)}</option>`).join('')}</select></div><div id="ftab"></div>`)}`;
  const draw = () => { const q = snorm($('#fq').value), s = $('#fs').value, k = $('#fk').value;
    sortable($('#ftab'), F.filter(f => (!s || f.side === s) && (!k || f.kind === k) && (!q || snorm(f.n + ' ' + (f.cmd || []).map(c => c.n).join(' ')).includes(q))), [{t: 'Force', k: 'n', h: f => `${SDOT(f.side)}<a href="#force/${f.id}">${esc(f.n)}</a>`}, {t: 'Kind', f: f => f.kind}, {t: 'Country', f: f => cName(f.c)}, {t: 'From', k: 't0', h: f => dshort(f.t0)}, {t: 'To', k: 't1', h: f => dshort(f.t1)}, {t: 'Positions', n: 1, f: f => f.st.length}, {t: 'Commanders', f: f => (f.cmd || []).map(c => c.n).join(', ')}], {sort: 3, href: f => '#force/' + f.id, per: 60}); };
  for (const id of ['fq', 'fs', 'fk']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
};
VIEWS.force = async (M, id) => {
  await loadMoves(); const f = D.MVI[id]; if (!f) return VIEWS.notfound(M);
  const par = f.parent && D.MVI[f.parent], kids = D.MV.filter(x => x.parent === f.id);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick"><a href="#forces">Troop movements</a> · ${esc(f.kind)}</p><h2>${SDOT(f.side)}${esc(f.n)}</h2><p>${esc(cName(f.c))}, ${esc(dstr(f.t0))} to ${esc(dstr(f.t1))}${par ? ` · part of <a href="#force/${par.id}">${esc(par.n)}</a>` : ''}</p>
  ${(f.cmd || []).length ? `<p>Commanded by ${f.cmd.map(c => `${esc(c.n)} <span class="note">(${esc(c.a || '')} – ${esc(c.b || '')})</span>`).join(', ')}</p>` : ''}</div></section>
  ${section('fd', `<div class="two"><div><div id="fmap"></div><p class="note">Headquarters positions joined in date order. Click a stop to see that day on the war map.</p>${kids.length ? `<h3 class="mt-m">Subordinate forces</h3><p>${kids.map(k => `<a href="#force/${k.id}">${esc(k.n)}</a>`).join(' · ')}</p>` : ''}</div>
  <div><h3>Route</h3><ol class="ptl">${f.st.map(s => `<li><a href="#war/${s.d}"><b>${esc(dstr(s.t))}</b></a> — ${esc(s.note || '')}</li>`).join('')}</ol></div></div>${cites(f.src)}`)}`;
  miniMap($('#fmap'), f.st.map((s, i) => ({la: s.la, lo: s.lo, r: i === 0 || i === f.st.length - 1 ? 6 : 3.5, c: f.side === 'X' ? 'var(--x)' : 'var(--a)', h: '#war/' + s.d, lab: i === 0 ? 'Start' : i === f.st.length - 1 ? 'End' : ''})), {line: 1, labels: 1, h: 420});
};
