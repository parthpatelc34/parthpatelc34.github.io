/* Named in the records: the SlaveVoyages African Names Database.
   People taken off slave ships captured after abolition, registered by name at Freetown and Havana. */
'use strict';

let NM = null;
async function loadNames() {
  if (!NM) {
    const d = await fetch('data/names.json').then(r => r.json());
    const ids = new Set(V.map(v => v.id)), people = [], byV = new Map();
    for (const [k, vo] of Object.entries(d.voy)) {
      const id = +k, vv = ids.has(id) ? V.find(x => x.id === id) : null;
      const voy = {id, linked: !!vv, ship: vv?.ship || vo.sh, yr: vo.y || vv?.yr, at: vo.at, src: vo.s, n: vo.p.length};
      const ps = vo.p.map(([name, age, sex, o, ht]) => ({name, age, sex, orig: o < 0 ? '' : d.orig[o], ht, voy}));
      byV.set(id, {voy, ps}); people.push(...ps);
    }
    people.sort((a, b) => a.voy.yr - b.voy.yr || a.voy.id - b.voy.id);
    NM = {people, byV};
  }
  return NM;
}
const NM_SEX = ['man', 'woman', 'boy', 'girl', 'male', 'female', ''];
const NM_SEXL = ['Man', 'Woman', 'Boy', 'Girl', 'Male, age group not recorded', 'Female, age group not recorded'];
const nmMale = s => s === 0 || s === 2 || s === 4, nmChild = s => s === 2 || s === 3;
const nmShip = v => v.linked ? `<a href="#voyage/${v.id}">${esc(v.ship || 'Unnamed vessel')}</a>` : esc(v.ship || 'Unnamed vessel');

async function namesView(el, arg) {
  filterNote(V); $('#filters').hidden = true;
  head(el, 'Named in the records', 'The people behind the numbers',
    'After Britain and others outlawed the trade, naval patrols captured slave ships and brought them before courts at Freetown in Sierra Leone and Havana in Cuba. Clerks there wrote down the name, age, sex and sometimes the homeland of each African on board. These registers are the only large record of the captives as individuals.');
  el.insertAdjacentHTML('beforeend', '<p class="note" id="nload">Loading the registers…</p>');
  const {people, byV} = await loadNames();
  if (!el.isConnected) return;
  $('#nload').remove();
  const aged = people.filter(p => p.sex <= 3), yrs = d3.extent(people, p => p.voy.yr);
  const withO = people.filter(p => p.orig).length;
  el.insertAdjacentHTML('beforeend', `<div class="stats">
    <div class="stat"><b>${fmt(people.length)}</b><span>people named, ${yrs[0]}–${yrs[1]}</span></div>
    <div class="stat"><b>${fmt(byV.size)}</b><span>captured ships they were taken from</span></div>
    <div class="stat"><b>${pct(aged.filter(p => nmChild(p.sex)).length / aged.length, 0)}</b><span>were children, where the clerks noted it</span></div>
    <div class="stat"><b>${pct(withO / people.length, 0)}</b><span>have a recorded homeland or people</span></div></div>`);

  const g1 = document.createElement('div'); g1.className = 'grid2'; el.append(g1);
  const cols = [css('--c1'), css('--c3')];
  { const ys = d3.range(yrs[0], yrs[1] + 1).map(x => ({x, Freetown: 0, Havana: 0, Other: 0}));
    for (const p of people) { const r = ys[p.voy.yr - yrs[0]]; if (r) r[p.voy.at === 'Freetown' ? 'Freetown' : p.voy.at === 'Havana' ? 'Havana' : 'Other']++; }
    const pl = fig(g1, 'People registered, by year', 'By year the ship reached the court. A few ships were registered elsewhere (shown in grey).');
    pl.insertAdjacentHTML('beforebegin', legend([['Freetown', cols[0]], ['Havana', cols[1]], ['Elsewhere', css('--c8')]]));
    stackBars(pl, ys, ['Freetown', 'Havana', 'Other'], [...cols, css('--c8')], {step: 1, h: 240, w: 460, desc: 'People registered by year and court',
      tip: d => `<b>${d.data.x}</b><br>${esc(d.key === 'Other' ? 'Elsewhere' : d.key)}: ${fmt(d[1] - d[0])} people`}); }
  { const ag = people.filter(p => p.age != null && p.age < 80);
    const bins = d3.range(0, 60, 5).map(x => ({x, Male: 0, Female: 0}));
    for (const p of ag) { const b = bins[Math.min(11, Math.floor(p.age / 5))]; if (p.sex < 6) b[nmMale(p.sex) ? 'Male' : 'Female']++; }
    const pl = fig(g1, 'Ages as recorded', `${fmt(ag.length)} people with an age. The clerks estimated most ages by eye; the last bar includes everyone 55 and older.`);
    pl.insertAdjacentHTML('beforebegin', legend([['Male', css('--c5')], ['Female', css('--c4')]]));
    stackBars(pl, bins, ['Male', 'Female'], [css('--c5'), css('--c4')], {step: 5, h: 240, w: 460, desc: 'Ages of registered people by sex',
      tip: d => `<b>Aged ${d.data.x}–${d.data.x + 4}</b><br>${d.key}: ${fmt(d[1] - d[0])} people`}); }

  const oc = d3.rollups(people.filter(p => p.orig), v => v.length, p => p.orig).sort((a, b) => b[1] - a[1]).slice(0, 12);
  const sh = [...byV.values()].sort((a, b) => b.voy.n - a.voy.n).slice(0, 12);
  el.insertAdjacentHTML('beforeend', `<div class="grid2"><div><h3>Homelands and peoples most often recorded</h3>
    <p class="note">As the clerks spelled them, often Spanish or English renderings of African names for nations, towns or languages. Most of these come from the Havana registers.</p>
    ${barList(oc.map(([label, v]) => ({label, v})))}</div>
    <div><h3>Ships with the most people named</h3><p class="note">Open a ship to see everyone registered from it.</p>
    <div class="tablewrap"><table><thead><tr><th>Vessel</th><th class="n">Year</th><th>Court</th><th class="n">Named</th></tr></thead>
    <tbody>${sh.map(({voy: v}) => `<tr><td>${nmShip(v)}</td><td class="n">${v.yr}</td><td>${esc(v.at)}</td><td class="n">${fmt(v.n)}</td></tr>`).join('')}</tbody></table></div></div></div>`);

  const origins = [...new Set(people.map(p => p.orig).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  el.insertAdjacentHTML('beforeend', `<h2>Find a name</h2>
    <div class="ctl"><input id="nq" type="search" placeholder="Name, homeland or ship" aria-label="Search names, homelands and ships" style="min-width:min(100%,300px)">
    <select id="nsex" aria-label="Sex and age group"><option value="">Everyone</option>${NM_SEXL.map((l, i) => `<option value="${i}">${l}</option>`).join('')}</select>
    <select id="norig" aria-label="Recorded homeland"><option value="">Any homeland</option>${origins.map(o => `<option>${esc(o)}</option>`).join('')}</select></div>
    <div class="tablewrap"><table class="nt"><thead><tr><th>Name</th><th class="n">Age</th><th>Recorded as</th><th>Homeland or people</th><th>Vessel</th><th class="n">Year</th><th>Court</th></tr></thead><tbody id="ntb"></tbody></table></div>
    <div class="pager"><button type="button" id="nprev">Previous</button><span id="npg" class="note" aria-live="polite"></span><button type="button" id="nnext">Next</button></div>
    <p class="note prose">Names were written down by British and Spanish clerks, through interpreters, as they heard them; the spellings are theirs. Heights, in inches, are in the full records. Data: <a href="https://www.slavevoyages.org/" rel="noopener">African Names Database, SlaveVoyages</a>, from the registers of the Courts of Mixed Commission and other courts (British National Archives, FO 84 and FO 313).</p>`);
  const st = namesView.st || (namesView.st = {q: '', sex: '', orig: '', page: 0});
  $('#nq').value = st.q; $('#nsex').value = st.sex; $('#norig').value = st.orig;
  let list = [];
  const PG = 25;
  function build() {
    const q = st.q.trim().toLowerCase();
    list = people.filter(p => (st.sex === '' || p.sex === +st.sex) && (!st.orig || p.orig === st.orig)
      && (!q || p.name.toLowerCase().includes(q) || p.orig.toLowerCase().includes(q) || (p.voy.ship || '').toLowerCase().includes(q)));
    draw();
  }
  function draw() {
    const pages = Math.max(1, Math.ceil(list.length / PG)); st.page = Math.min(st.page, pages - 1);
    $('#ntb').innerHTML = list.slice(st.page * PG, st.page * PG + PG).map(p => `<tr><td><b>${esc(p.name)}</b></td><td class="n">${p.age ?? '–'}</td><td>${NM_SEX[p.sex] || '–'}</td>
      <td>${esc(p.orig) || '<span class="note">–</span>'}</td><td>${nmShip(p.voy)}</td><td class="n">${p.voy.yr}</td><td>${esc(p.voy.at)}</td></tr>`).join('')
      || '<tr><td colspan="7">No one matches. Try another spelling.</td></tr>';
    $('#npg').textContent = `${fmt(list.length)} people · page ${fmt(st.page + 1)} of ${fmt(pages)}`;
    $('#nprev').disabled = st.page === 0; $('#nnext').disabled = st.page >= pages - 1;
  }
  let tm;
  $('#nq').addEventListener('input', e => { clearTimeout(tm); tm = setTimeout(() => { st.q = e.target.value; st.page = 0; build(); }, 150); });
  $('#nsex').addEventListener('change', e => { st.sex = e.target.value; st.page = 0; build(); });
  $('#norig').addEventListener('change', e => { st.orig = e.target.value; st.page = 0; build(); });
  $('#nprev').addEventListener('click', () => { st.page--; draw(); });
  $('#nnext').addEventListener('click', () => { st.page++; draw(); });
  build();
}
VIEWS.names = namesView;

/* On a voyage page: the people registered from that ship, if any. */
async function voyageNames(v, el) {
  const {byV} = await loadNames();
  const r = byV.get(v.id);
  if (!r || !el.isConnected) return;
  const SHOW = 48, ps = r.ps;
  const li = p => `<li><b>${esc(p.name)}</b> <span class="note">${[NM_SEX[p.sex], p.age != null ? p.age : '', p.orig].filter(x => x !== '' && x != null).map(esc).join(', ')}</span></li>`;
  const box = document.createElement('section'); box.className = 'named';
  box.innerHTML = `<h3>Named in the court register: ${fmt(ps.length)} people</h3>
    <p class="note">This ship was captured and its captives registered at ${esc(r.voy.at)} in ${r.voy.yr}. Name, then as recorded: sex and age group, age, and homeland. <a href="#names">About these records</a>.</p>
    <ul class="nlist">${ps.slice(0, SHOW).map(li).join('')}</ul>
    ${ps.length > SHOW ? `<p><button type="button" id="nall">Show all ${fmt(ps.length)} names</button></p>` : ''}`;
  el.append(box);
  box.querySelector('#nall')?.addEventListener('click', e => { box.querySelector('.nlist').innerHTML = ps.map(li).join(''); e.target.remove(); });
}
