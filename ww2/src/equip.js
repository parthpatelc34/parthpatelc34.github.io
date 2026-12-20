/* weapons and equipment */
const EQC = {tank: 'Tanks', 'assault gun/SPG': 'Assault guns & SPGs', 'armoured car/APC': 'Armoured cars & APCs', vehicle: 'Vehicles', 'anti-tank gun': 'Anti-tank guns', artillery: 'Artillery', 'anti-aircraft gun': 'Anti-aircraft guns', 'rocket/missile': 'Rockets & missiles', 'rifle/small arm': 'Rifles & small arms', 'machine gun': 'Machine guns', fighter: 'Fighters', bomber: 'Bombers', 'attack/dive bomber': 'Attack & dive bombers', 'naval aircraft': 'Naval aircraft', 'transport/recon aircraft': 'Transport & recon aircraft', battleship: 'Battleships', carrier: 'Carriers', cruiser: 'Cruisers', destroyer: 'Destroyers', submarine: 'Submarines', 'escort/other ship': 'Escorts & other ships'};
const eqV = v => Array.isArray(v) ? (v[0] + v[1]) / 2 : v;
const eqF = (v, k) => v == null ? '' : k === 'first' ? String(v) : Array.isArray(v) ? fmt(v[0]) + '–' + fmt(v[1]) : fmt(v);
async function loadEquip() { return D.EQ ??= await getJSON('data/equipment.json').catch(() => []); }
VIEWS.equipment = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading equipment…</p>';
  const E = await loadEquip(); const cats = [...new Set(E.map(e => e.cat))];
  const lab = c => EQC[c] || c.replace(/_/g, ' ');
  const XS = ['DEU', 'ITA', 'JPN', 'HUN', 'ROU'];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Weapons and equipment</p><h2>${E.length} tanks, guns, aircraft and warships, compared</h2>
  <p>The main weapons of every major army, air force and navy, with production numbers and specifications. Pick a category, then compare them on the chart: each dot is one design, sized by how many were built.</p>
  ${figs([[fmt(sum(E.filter(e => e.cat === 'tank'), e => eqV(e.built) || 0)), 'tanks built, in these designs'], [fmt(sum(E.filter(e => /fighter|bomber|naval aircraft|transport/.test(e.cat)), e => eqV(e.built) || 0)), 'aircraft'], [fmt(sum(E.filter(e => /battleship|carrier|cruiser|destroyer|submarine|escort/.test(e.cat)), e => eqV(e.built) || 0)), 'warships'], [cats.length, 'categories']], 'figs')}</div></section>
  ${section('eqv', `<div class="ctl m-ctl"><select id="ecat" aria-label="Category">${cats.map(c => `<option value="${c}"${c === (arg ? decodeURIComponent(arg) : 'tank') ? ' selected' : ''}>${lab(c)} (${E.filter(e => e.cat === c).length})</option>`).join('')}</select>
  <label>Across <select id="ex"></select></label><label>Up <select id="ey"></select></label></div>
  <div class="two"><div><div id="esc"></div>${legend([{n: 'Allied', c: 'var(--a)'}, {n: 'Axis', c: 'var(--x)'}])}</div><div><h3>Most built</h3><div id="ebar"></div></div></div>
  <h3 class="mt-l">Every design in this category</h3><div id="etab"></div><p class="note">Figures are standard published values; where sources disagree a range is shown. Ships are counted by class.</p>${cites(E[0]?.src)}`)}`;
  const NUM = ['first', 'built', 'crew', 'weight_t', 'speed_kmh', 'range_km', 'armour_mm', 'ceiling_m', 'calibre_mm', 'rate_rpm', 'guns', 'speed_kn'];
  const NL = {first: 'Year introduced', built: 'Number built', crew: 'Crew', weight_t: 'Weight (t)', speed_kmh: 'Speed (km/h)', range_km: 'Range (km)', armour_mm: 'Armour (mm)', ceiling_m: 'Ceiling (m)', calibre_mm: 'Calibre (mm)', rate_rpm: 'Rate of fire (rpm)', speed_kn: 'Speed (knots)'};
  const draw = () => { const c = $('#ecat').value; const L = E.filter(e => e.cat === c);
    const ks = Object.keys(Object.assign({}, ...L)).filter(k => L.some(e => typeof eqV(e[k]) === 'number'));
    for (const [id, d] of [['ex', ks.includes('first') ? 'first' : ks[0]], ['ey', ['speed_kmh', 'armour_mm', 'weight_t', 'range_km'].find(k => ks.includes(k)) || ks.find(k => !/first|built/.test(k)) || ks[0]]]) { const el = $('#' + id), cur = el.value; el.innerHTML = ks.map(k => `<option value="${k}">${NL[k] || k.replace(/_/g, ' ')}</option>`).join(''); el.value = ks.includes(cur) ? cur : d; }
    const xk = $('#ex').value, yk = $('#ey').value; const P = L.filter(e => eqV(e[xk]) != null && eqV(e[yk]) != null);
    const box = $('#esc'), W = box.clientWidth || 600, H = 380, m = {l: 54, r: 12, t: 12, b: 40};
    const x = d3.scaleLinear().domain(d3.extent(P, e => eqV(e[xk]))).nice().range([m.l, W - m.r]), y = d3.scaleLinear().domain(d3.extent(P, e => eqV(e[yk]))).nice().range([H - m.b, m.t]);
    const r = d3.scaleSqrt([0, d3.max(L, e => eqV(e.built) || 0) || 1], [3, 22]);
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="display:block;width:100%;height:auto;max-height:none;overflow:visible;font-size:11px;fill:currentColor"><g transform="translate(0,${H - m.b})">${x.ticks(6).map(t => `<text x="${x(t)}" y="16" text-anchor="middle">${xk === 'first' ? t : fmt(t)}</text>`).join('')}<text x="${W - m.r}" y="34" text-anchor="end">${NL[xk] || xk}</text></g><g>${y.ticks(6).map(t => `<line x1="${m.l}" x2="${W - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="currentColor" opacity=".1"/><text x="${m.l - 6}" y="${y(t) + 4}" text-anchor="end">${fmt(t)}</text>`).join('')}<text x="${m.l}" y="${m.t - 2}">${NL[yk] || yk}</text></g>
    ${P.sort((a, b) => (eqV(b.built) || 0) - (eqV(a.built) || 0)).map(e => `<circle cx="${x(eqV(e[xk]))}" cy="${y(eqV(e[yk]))}" r="${r(eqV(e.built) || 0)}" fill="${XS.includes(e.c) ? 'var(--x)' : 'var(--a)'}" fill-opacity=".45" stroke="${XS.includes(e.c) ? 'var(--x)' : 'var(--a)'}"><title>${esc(e.n)} (${e.c})\n${NL[xk] || xk}: ${eqF(e[xk], xk)}\n${NL[yk] || yk}: ${eqF(e[yk])}\nBuilt: ${eqF(e.built)}</title></circle>`).join('')}
    ${P.slice(0, 10).map(e => `<text x="${x(eqV(e[xk])) + r(eqV(e.built) || 0) + 2}" y="${y(eqV(e[yk])) + 4}" font-size="11">${esc(e.n)}</text>`).join('')}</svg>`;
    $('#ebar').innerHTML = bars([...L].sort((a, b) => (eqV(b.built) || 0) - (eqV(a.built) || 0)).slice(0, 14).map(e => ({n: e.n + ' (' + e.c + ')', v: eqV(e.built) || 0, vt: eqF(e.built), c: XS.includes(e.c) ? 'var(--x)' : 'var(--a)'})));
    sortable($('#etab'), L, [{t: 'Design', k: 'n', h: e => e.wiki ? `<a href="${esc(e.wiki)}" target="_blank" rel="noopener">${esc(e.n)}</a>` : esc(e.n)}, {t: 'Country', f: e => e.c}, ...ks.map(k => ({t: NL[k] || k.replace(/_/g, ' '), n: 1, f: e => eqV(e[k]) ?? null, h: e => eqF(e[k], k)})), {t: 'Armament', f: e => e.armament || ''}, {t: 'Note', f: e => e.note || ''}], {sort: 0, per: 60}); };
  for (const id of ['ecat', 'ex', 'ey']) $('#' + id).addEventListener('change', draw);
  draw();
};
