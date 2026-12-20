/* gallantry awards: recipients from Wikidata */
async function loadAwards() { if (D.AW) return D.AW; const j = await getJSON('data/awards.json').catch(() => ({awards: [], rec: []}));
  const A = Object.fromEntries(j.awards.map(a => [a.id, a])); const byP = {};
  for (const r of j.rec) { r.pid = r.w ? slug(r.w) : null; r.t0 = d2t(r.d); (byP[r.q] ??= []).push(r); if (r.pid) (byP[r.pid] ??= []).push(r); }
  return D.AW = {A, awards: j.awards, rec: j.rec, byP}; }
const awCol = a => `var(${NATCOL[a.c] || '--inc'})`;
const awPerson = r => r.pid && D.PI?.[r.pid] ? `<a href="#person/${r.pid}">${esc(r.n)}</a>` : r.w ? `<a href="https://en.wikipedia.org/wiki/${encodeURIComponent(r.w.replace(/ /g, '_'))}" target="_blank" rel="noopener">${esc(r.n)}</a>` : esc(r.n);
/* for person pages: key is the person id (slug of the Wikipedia title) or a Wikidata QID. Call `await loadAwards()` first. */
function awardsFor(key) { const L = D.AW?.byP[key]; if (!L?.length) return '';
  return `<dt>Awards</dt><dd>${[...new Set(L)].map(r => `<a href="#awards/${r.a}">${esc(D.AW.A[r.a].n)}</a>${r.d ? ' (' + esc(dstr(r.t0)) + ')' : ''}`).join('; ')}</dd>`; }
VIEWS.awards = async (M, arg) => {
  M.innerHTML = '<p class="loading band">Loading awards…</p>';
  const [W] = await Promise.all([loadAwards(), loadPeople().catch(() => [])]); const {A, awards, rec} = W;
  const cnt = d3.rollup(rec, v => v.length, r => r.a), dated = rec.filter(r => r.t0 != null);
  const yrs = d3.range(1937, 1947).map(y => Object.assign({x: String(y)}, ...awards.map(a => ({[a.id]: dated.filter(r => r.a === a.id && r.d.startsWith(y)).length}))));
  const nats = [...new Set(awards.map(a => a.c))];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Gallantry</p><h2>${fmt(rec.length)} awards for bravery, from the Victoria Cross to the Hero of the Soviet Union</h2>
  <p>Each warring nation had a highest decoration for courage in battle. Here are the recipients that Wikidata records for thirteen of them: the American Medal of Honor, Navy Cross and Distinguished Service Cross, the British Victoria Cross and George Cross, the Soviet Hero of the Soviet Union, the German Knight's Cross in its four grades, Italy's Gold Medal of Military Valour, Poland's Virtuti Militari and Japan's Order of the Golden Kite.</p>
  ${figs([[fmt(new Set(rec.map(r => r.q)).size), 'people'], [fmt(cnt.get('hsu') || 0), 'Heroes of the Soviet Union'], [fmt((cnt.get('rk') || 0) + (cnt.get('rke') || 0) + (cnt.get('rks') || 0) + (cnt.get('rkd') || 0)), "Knight's Cross awards, all grades"], [fmt((cnt.get('moh') || 0) + (cnt.get('vc') || 0)), 'Medals of Honor and Victoria Crosses']], 'figs')}</div></section>
  ${section('awv', `<div class="two"><div><h3>Recipients by award</h3><div id="awb"></div></div><div><h3>Dated awards by year</h3><div id="awy"></div>${legend(nats.map(c => ({n: cName(c), c: `var(${NATCOL[c] || '--inc'})`})))}<p class="note">Only ${fmt(dated.length)} of the records carry a date in Wikidata, so this shows the shape of what is dated, not the true totals.</p></div></div>
  <h3 class="mt-l">Every recipient</h3><div class="ctl m-ctl"><input id="awq" type="search" placeholder="Filter by name or service" aria-label="Filter recipients"><select id="aws" aria-label="Award"><option value="">Every award</option>${awards.map(a => `<option value="${a.id}"${a.id === arg ? ' selected' : ''}>${esc(a.n)} (${fmt(cnt.get(a.id) || 0)})</option>`).join('')}</select></div><div id="awt"></div>
  <p class="note">These lists are only as complete as Wikidata. Some awards are well covered; others, such as the Navy Cross, the Distinguished Service Cross and the Golden Kite, are far from complete. Undated awards are kept when the recipient was born between 1901 and 1928 or is recorded as serving in the war; a few pre-war or post-war awards may have slipped in.</p>
  ${cites(['Wikidata, property P166 (award received), queried December 2026.', 'https://www.wikidata.org/wiki/Property:P166'])}`)}`;
  $('#awb').innerHTML = bars(awards.map(a => ({n: a.n, v: cnt.get(a.id) || 0, c: awCol(a), h: '#awards/' + a.id})).sort((a, b) => b.v - a.v)); wireBars($('#awb'));
  const keys = nats.map(c => ({k: c, n: cName(c), c: `var(${NATCOL[c] || '--inc'})`}));
  colChart($('#awy'), yrs.map(y => Object.assign({x: y.x}, ...nats.map(c => ({[c]: sum(awards.filter(a => a.c === c), a => y[a.id])})))), keys, {label: 'Dated awards by year'});
  const draw = () => { const q = snorm($('#awq').value), s = $('#aws').value;
    sortable($('#awt'), rec.filter(r => (!s || r.a === s) && (!q || snorm([r.n, r.br, A[r.a].n].join(' ')).includes(q))), [{t: 'Recipient', k: 'n', h: awPerson}, {t: 'Award', f: r => A[r.a].n, h: r => `<a href="#awards/${r.a}">${esc(A[r.a].n)}</a>`}, {t: 'Date', k: 't0', h: r => r.d ? esc(dstr(r.t0)) : '—'}, {t: 'Country', f: r => r.c ? cName(r.c) : ''}, {t: 'Service', f: r => r.br || ''}], {sort: 0, dir: 1, per: 60}); };
  for (const id of ['awq', 'aws']) $('#' + id).addEventListener('input', debounce(draw, 150));
  draw();
};
