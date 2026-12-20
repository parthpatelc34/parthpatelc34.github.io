/* politics, diplomacy, home front */
const PK = {P: ['Politics', '#6b5ca5'], D: ['Diplomacy', '#2f7d8c'], G: ['Holocaust and genocide', '#7a2e2e'], H: ['Home front', '#b07a2a'], R: ['Resistance and espionage', '#3d7a3d'], C: ['Surrenders and armistices', '#555'], S: ['Science and intelligence', '#8a4f8a']};
async function loadPolitics() { return D.POL ??= await getJSON('data/politics.json').catch(() => []); }
VIEWS.politics = async M => {
  M.innerHTML = '<p class="loading band">Loading…</p>';
  const L = await loadPolitics(); const yrs = [...new Set(L.map(p => p.d.slice(0, 4)))].sort();
  M.innerHTML = `<section class="hero"><div class="wrap"><p class="kick">Beyond the battlefield</p><h2>${L.length} turning points in politics, diplomacy and the home front</h2>
  <p>Treaties and declarations of war, conferences, coups, armistices, the machinery of genocide, resistance networks, codebreaking and the bomb, rationing and conscription, from Hitler's appointment in 1933 to the trials of 1946.</p>
  ${figs(Object.entries(PK).map(([k, [n]]) => [L.filter(p => p.k === k).length, n.toLowerCase()]), 'figs')}</div></section>
  ${section('pol', `<h3>Year by year</h3><div id="pyr"></div>${legend(Object.values(PK).map(([n, c]) => ({n, c})))}
  <div class="ctl m-ctl mt-m"><input id="plq" type="search" placeholder="Filter by name, country or text" aria-label="Filter"><select id="plk" aria-label="Kind"><option value="">Every kind</option>${Object.entries(PK).map(([k, [n]]) => `<option value="${k}">${n}</option>`).join('')}</select><select id="ply" aria-label="Year"><option value="">Every year</option>${yrs.map(y => `<option>${y}</option>`).join('')}</select></div>
  <ol class="ptl" id="plist"></ol>${cites(['Dear & Foot (eds.), The Oxford Companion to World War II', 'United States Holocaust Memorial Museum', 'Wikipedia articles linked on each entry'])}`)}`;
  colChart($('#pyr'), yrs.map(y => Object.assign({x: y}, ...Object.keys(PK).map(k => ({[k]: L.filter(p => p.k === k && p.d.startsWith(y)).length})))), Object.entries(PK).map(([k, [n, c]]) => ({k, n, c})), {click: r => { $('#ply').value = r.x; draw(); }});
  const draw = () => { const q = snorm($('#plq').value), k = $('#plk').value, y = $('#ply').value;
    const R = L.filter(p => (!k || p.k === k) && (!y || p.d.startsWith(y)) && (!q || snorm(p.n + ' ' + p.txt + ' ' + p.c.map(cName).join(' ')).includes(q)));
    $('#plist').innerHTML = R.map(p => `<li><span class="dot" style="background:${PK[p.k][1]}"></span><b>${dstr(d2t(p.d))}</b> — ${p.wiki ? `<a href="${esc(p.wiki)}" target="_blank" rel="noopener">${esc(p.n)}</a>` : esc(p.n)} <span class="note">${p.c.map(c => cLink(c)).join(', ')}</span><br>${esc(p.txt)} <a href="#war/${p.d}" class="note">on the map →</a></li>`).join('') || '<p class="note">Nothing matches.</p>'; };
  for (const id of ['plq', 'plk', 'ply']) $('#' + id).addEventListener('input', debounce(draw, 120));
  draw();
};
