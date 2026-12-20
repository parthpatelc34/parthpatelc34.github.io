/* military units (Wikidata) */
const AXC = /Nazi Germany|^Germany|Kingdom of Italy|Italian Social|Empire of Japan|Japan|Hungary|Romania|Bulgaria|Slovak|Croatia|Manchukuo|Thailand|Vichy/;
const NEUC = /Sweden|Switzerland|Spain|Portugal|Turkey|Ireland/;
const uSide = u => { const c = (u.c || [])[0] || ''; return AXC.test(c) ? 'X' : NEUC.test(c) ? 'N' : c ? 'A' : ''; };
const uEche = u => { const t = (u.ty || []).join(' ') + ' ' + u.n; for (const [re, l] of [[/army group|^front$| Front\b/i, 'Army group / front'], [/field army|\barmy\b|tank army|shock army|air army|area army|general army|Fleet/i, 'Army / fleet'], [/corps/i, 'Corps'], [/division|divizion/i, 'Division'], [/brigade/i, 'Brigade'], [/regiment|geschwader/i, 'Regiment / wing'], [/battalion|squadron|flotilla/i, 'Battalion / squadron']]) if (re.test(t)) return l; return 'Other unit'; };
async function loadUnits() { if (D.U) return D.U; D.U = await getJSON('data/units.json').catch(() => []); D.UI = Object.fromEntries(D.U.map(u => [u.id, u])); for (const u of D.U) { u.sd = uSide(u); u.ech = uEche(u); } return D.U; }
const uLink = (id, n) => D.UI?.[id] ? `<a href="#unit/${id}">${esc(n || D.UI[id].n)}</a>` : esc(n || id);
const SDOT = s => `<span class="dot" style="background:${s === 'X' ? 'var(--x)' : s === 'A' ? 'var(--a)' : 'var(--neut)'}"></span>`;

VIEWS.units = async M => {
  M.innerHTML = '<p class="loading band">Loading military units…</p>';
  const U = await loadUnits();
  const ECH = ['Army group / front', 'Army / fleet', 'Corps', 'Division', 'Brigade', 'Regiment / wing', 'Battalion / squadron', 'Other unit'];
  const byC = d3.rollups(U, v => v.length, u => (u.c || ['Unknown'])[0]).sort((a, b) => b[1] - a[1]);
  const fought = U.filter(u => (u.war || []).length);
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Orders of battle</p><h2>${U.length.toLocaleString()} military units of the Second World War</h2>
  <p>Every army group, army, corps, division, brigade, regiment, squadron and flotilla that Wikidata ties to the war, with its country, branch, parent formation, commanders and the battles it fought in. Click a unit to see its place in the chain of command.</p>
  ${figs([[U.filter(u => u.sd === 'A').length.toLocaleString(), 'Allied units'], [U.filter(u => u.sd === 'X').length.toLocaleString(), 'Axis units'], [U.filter(u => u.ech === 'Division').length.toLocaleString(), 'divisions'], [fought.length.toLocaleString(), 'with recorded battles'], [U.filter(u => u.cmd).length.toLocaleString(), 'with named commanders']], 'figs')}</div></section>
  ${section('uv', `<div class="two"><div><h3>Units by country</h3><div id="uc"></div></div><div><h3>Units by size</h3><div id="ue"></div><h3 class="mt-m">The most-travelled units</h3><p class="note">By the number of battles and campaigns recorded.</p><div id="utop"></div></div></div>
  <h3 class="mt-l">Every unit</h3><div class="ctl m-ctl"><input id="uq" type="search" placeholder="Filter by name, battle or commander" aria-label="Filter units"><select id="us" aria-label="Side"><option value="">Both sides</option><option value="A">Allies</option><option value="X">Axis</option></select><select id="ue2" aria-label="Size"><option value="">Every size</option>${ECH.map(e => `<option>${e}</option>`).join('')}</select><select id="uc2" aria-label="Country"><option value="">Every country</option>${byC.slice(0, 40).map(([c]) => `<option>${esc(c)}</option>`).join('')}</select></div><div id="utab"></div>
  ${cites(['Wikidata: items whose instance-of is a military unit class and that took part in a Second World War conflict (P607).'])}`)}`;
  $('#uc').innerHTML = bars(byC.slice(0, 16).map(([c, n]) => ({n: c, v: n, c: AXC.test(c) ? 'var(--x)' : 'var(--a)'})));
  $('#ue').innerHTML = bars(ECH.map(e => ({n: e, v: U.filter(u => u.ech === e).length, c: 'var(--ink2, #666)'})));
  $('#utop').innerHTML = bars(fought.slice(0, 12).map(u => ({n: u.n, v: u.war.length, c: u.sd === 'X' ? 'var(--x)' : 'var(--a)', h: '#unit/' + u.id}))); wireBars($('#utop'));
  const draw = () => { const q = snorm($('#uq').value), s = $('#us').value, e = $('#ue2').value, c = $('#uc2').value;
    const L = U.filter(u => (!s || u.sd === s) && (!e || u.ech === e) && (!c || (u.c || [])[0] === c) && (!q || snorm([u.n, u.d, ...(u.war || []), ...(u.cmd || [])].join(' ')).includes(q)));
    sortable($('#utab'), L, [{t: 'Unit', k: 'n', h: u => `${SDOT(u.sd)}<a href="#unit/${u.id}">${esc(u.n)}</a>`}, {t: 'Size', f: u => u.ech}, {t: 'Country', f: u => (u.c || [])[0] || ''}, {t: 'Branch', f: u => (u.br || [])[0] || ''}, {t: 'Formed', f: u => u.f || ''}, {t: 'Disbanded', f: u => u.x || ''}, {t: 'Battles', n: 1, f: u => (u.war || []).length}], {sort: 6, href: u => '#unit/' + u.id, per: 50}); };
  for (const id of ['uq', 'us', 'ue2', 'uc2']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
};

VIEWS.unit = async (M, id) => {
  await loadUnits(); await loadPeople().catch(() => {}); const u = D.UI[id]; if (!u) return VIEWS.notfound(M);
  const chain = []; for (let p = u, k = 0; p && p.p && k < 8; k++) { const [pid, pn] = p.p[0]; chain.unshift([pid, pn]); p = D.UI[pid]; }
  const pplId = n => { const k = snorm(n); const p = (D.P || []).find(p => snorm(p.n) === k); return p ? `<a href="#person/${p.id}">${esc(n)}</a>` : esc(n); };
  const wars = (u.war || []).map(w => { const m = markOf(slug(w)); return m ? `<a href="${m.h}">${esc(w)}</a>` : esc(w); });
  const sibs = u.p ? D.U.filter(x => x !== u && x.p && x.p[0][0] === u.p[0][0]) : [];
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick"><a href="#units">Units</a> · ${esc(u.ech)}</p><h2>${SDOT(u.sd)}${esc(u.n)}</h2><p>${esc(u.d || '')}</p>
  ${figs([[esc((u.c || ['—'])[0]), 'country'], [esc((u.br || ['—'])[0]), 'branch'], [esc(u.f || '?') + '–' + esc(u.x || ''), 'formed – disbanded'], [(u.war || []).length, 'battles and campaigns'], [(u.k || []).length, 'subordinate units']], 'figs')}
  ${u.w ? `<p><a href="https://en.wikipedia.org/wiki/${encodeURIComponent(u.w.replace(/ /g, '_'))}" target="_blank" rel="noopener">Wikipedia: ${esc(u.w)} ↗</a> · <a href="https://www.wikidata.org/wiki/${u.id}" target="_blank" rel="noopener">Wikidata ↗</a></p>` : ''}</div></section>
  ${section('ud', `<div class="two"><div>${chain.length ? `<h3>Chain of command</h3><ol class="chain">${chain.map(([i, n]) => `<li>${uLink(i, n)}</li>`).join('')}<li><b>${esc(u.n)}</b></li></ol>` : ''}
  ${u.k ? `<h3 class="mt-m">Subordinate units</h3><ul>${u.k.map(k => `<li>${uLink(k)}</li>`).join('')}</ul>` : ''}
  ${u.cmd ? `<h3 class="mt-m">Commanders</h3><ul>${u.cmd.map(c => `<li>${pplId(c)}</li>`).join('')}</ul>` : ''}
  ${u.hq ? `<h3 class="mt-m">Headquarters</h3><p>${u.hq.map(esc).join(', ')}</p>` : ''}</div>
  <div>${wars.length ? `<h3>Battles and campaigns</h3><ul>${wars.map(w => `<li>${w}</li>`).join('')}</ul>` : '<p class="note">Wikidata records no battles for this unit.</p>'}
  ${sibs.length ? `<h3 class="mt-m">Sister units</h3><p>${sibs.slice(0, 40).map(s => uLink(s.id)).join(' · ')}</p>` : ''}</div></div>`)}`;
};
