/* fleet.js: Navy enhancement. Adds a sub-navigation to the Navy tab (squadrons over time,
   vessels, naval events, British opponents) and two record types: #vessel/<V id|index>
   (overrides the built-in vessel drawer) and #opponent/<P|N id>. Data: x/s/navy.json, x/s/csa.json. */
(() => {
  const cache = {};
  const getJSON = url => cache[url] || (cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }).catch(e => { delete cache[url]; throw e; }));
  const navy = () => getJSON('x/s/navy.json');
  const csa = () => getJSON('x/s/csa.json');
  const shardOf = id => ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const nf = n => n.toLocaleString('en-US');
  const cap = s => { s = String(s || '').replace(/_/g, ' '); return s ? s[0].toUpperCase() + s.slice(1) : ''; };
  const fmt = d => (d ? CW.util.fmt(d) : '');
  const range = (a, b) => (a && b && a !== b ? `${fmt(a)} – ${fmt(b)}` : fmt(a || b));

  /* Citations: '1:15;2:107,108;CURATED:historical'. Book parts (CW.util.SRC: 1 Wright, 2 Peckham) get TAG:pN chips; anything else is labelled a curated reference. */
  function cite(src, max = 6) {
    if (!src) return '';
    const chips = [];
    String(src).split(';').forEach(part => {
      const i = part.indexOf(':'); if (i < 0) return;
      const k = part.slice(0, i).trim(), v = part.slice(i + 1);
      const b = /^\d$/.test(k) && (CW.util.SRC || {})[k];
      if (b) v.split(',').forEach(p => p.trim() && chips.push([`${b.tag}:p${p.trim()}`, `${b.title}, p. ${p.trim()}`]));
      else chips.push([`${k.toLowerCase()}`, `${k}: ${v} (not from Wright or Peckham; curated reference)`]);
    });
    if (!chips.length) return '';
    const shown = chips.slice(0, max).map(c => `<span class="cite-chip" title="${esc(c[1])}">${esc(c[0])}</span>`).join('');
    const more = chips.length > max ? `<span class="cite-chip dt-more" title="${esc(chips.slice(max).map(c => c[0]).join(' '))}">+${chips.length - max}</span>` : '';
    return `<span class="dt-cites" title="Source citation">${shown}${more}</span>`;
  }
  const L = (type, id, label) => `<a class="dt-a" href="${CW.route.href(type + '/' + id)}">${esc(label)}</a>`;
  const ev = id => (id && CW.data.event(id)) || null;
  const evLink = id => { const e = ev(id); return e ? L('event', id, e.name) : esc(id || ''); };
  const SIDE = { USA: ['American (Continental Navy)', 'u'], A: ['American', 'u'], CSA: ['British (Royal Navy)', 'c'], B: ['British', 'c'], OTHER: ['Other / civilian', ''] };
  /* side codes: USA / CSA, STATE-XX (state navies, e.g. STATE-MA Massachusetts State Navy), OTHER:<text> (e.g. French) */
  const sideI = sd => {
    if (SIDE[sd]) return SIDE[sd];
    const m = /^STATE-([A-Z]{2,3})$/.exec(sd || ''); if (m) return [((CW.util.states || {})[m[1]] || m[1]) + ' State Navy', 'u'];
    const o = /^OTHER:(.+)$/i.exec(sd || ''); if (o) return [cap(o[1]), /french|spanish|dutch/i.test(o[1]) ? 'u' : ''];
    return [sd || 'Unknown', ''];
  };
  const sideBadge = sd => { const s = sideI(sd); return `<span class="badge ${s[1]}">${esc(s[0])}</span>`; };
  const FATE = { captured: 'Captured', destroyed: 'Destroyed', sunk: 'Sunk', burned: 'Burned', scuttled: 'Scuttled', damaged: 'Damaged', wrecked: 'Wrecked', surrendered: 'Surrendered' };

  /* Person links: only when the person has a page (x/person shard). Upgrades spans after render. */
  function linkPersons(root) {
    root.querySelectorAll('span[data-fl-p]').forEach(el => {
      const id = el.dataset.flP;
      if (!/^P[0-9a-f]{4,}$/i.test(id)) return;
      getJSON(`x/person/${shardOf(id)}.json`).then(o => { if (o && o[id] && el.isConnected) el.outerHTML = L('person', id, el.textContent); }).catch(() => {});
    });
  }

  /* ---------- derived indexes (built once) ---------- */
  let IDX = null;
  async function index() {
    if (IDX) return IDX;
    const [n0, c0] = await Promise.all([navy().catch(() => ({})), csa().catch(() => ({}))]);
    const n = { sq: {}, as: [], ve: {}, ...(n0 || {}) }, c = { ref: {}, person: {}, node: {}, ...(c0 || {}) };
    const asBySq = {}, asByV = {};
    for (const a of n.as || []) { (asBySq[a[1]] = asBySq[a[1]] || []).push(a); (asByV[a[0]] = asByV[a[0]] || []).push(a); }
    // naval events: vessel participations grouped by army event
    const evs = {};
    for (const [vid, v] of Object.entries(n.ve)) for (const x of v.ev || []) {
      const e = evs[x[0]] || (evs[x[0]] = { id: x[0], v: [] }); e.v.push([vid, x[2] || '', x[3] || '']);
    }
    const navalEv = Object.values(evs).map(o => { const e = ev(o.id); o.e = e; o.d = e ? e.start : ''; return o; }).sort((a, b) => (a.d || '9').localeCompare(b.d || '9'));
    // opponents
    const opp = {}; let nRef = 0, nRaw = 0, nAmb = 0;
    for (const [eid, refs] of Object.entries(c.ref)) for (const r of refs) {
      nRef++;
      if (r[3] === 'ambiguous') nAmb++;
      const key = r[4] || r[5];
      if (!key) { nRaw++; continue; }
      const name = r[4] ? (c.person[r[4]] || r[2] || r[1]) : ((c.node[r[5]] || [])[0] || r[2] || r[1]);
      const o = opp[key] || (opp[key] = { id: key, name, kinds: {}, refs: [], d0: '', d1: '' });
      o.kinds[r[0]] = (o.kinds[r[0]] || 0) + 1;
      o.refs.push([eid, r]);
      const e = ev(eid);
      if (e && e.start) { if (!o.d0 || e.start < o.d0) o.d0 = e.start; const end = e.end || e.start; if (!o.d1 || end > o.d1) o.d1 = end; }
    }
    const opps = Object.values(opp).map(o => { o.kind = Object.entries(o.kinds).sort((a, b) => b[1] - a[1])[0][0]; o.nEv = new Set(o.refs.map(x => x[0]).filter(Boolean)).size; return o; })
      .sort((a, b) => b.nEv - a.nEv || a.name.localeCompare(b.name));
    return (IDX = { n, c, asBySq, asByV, navalEv, opp, opps, nRef, nRaw, nAmb });
  }

  /* ---------- Navy tab: sub-navigation ---------- */
  const VIEWS = [['sq', 'Squadrons'], ['ships', 'Vessels'], ['actions', 'Naval events', 'Events'], ['opp', 'Opponents'], ['tables', 'All ships & actions', 'All']];
  let root = null, cur = null;
  const rendered = {};

  function mount() {
    const sec = document.getElementById('v-navy'); if (!sec || root) return;
    root = document.createElement('div'); root.className = 'fl-root';
    root.innerHTML = `<div class="fl-head"><h2>Navy &amp; opponents</h2>
      <p class="fl-gap" role="note"><b>Coverage:</b> the naval actions are Peckham's naval list (<i>The Toll of Independence</i>, pp. 107–127), which records only actions in which Americans suffered losses; ships appear only where his one-line descriptions name them, Continental, state and privateer alike, and British ships only as the opponents he names. Wright's <i>The Continental Army</i> does not cover the navy. Treat counts here as a floor, not a census.</p>
      <div class="fl-seg seg" role="tablist" aria-label="Navy views">${VIEWS.map(([k, l, sh]) => `<button type="button" role="tab" data-fv="${k}" aria-selected="false"${sh ? ` aria-label="${l}"` : ''}>${sh ? `<span class="fl-long">${l}</span><span class="fl-short" aria-hidden="true">${sh}</span>` : l}</button>`).join('')}</div></div>
      ${VIEWS.slice(0, 4).map(([k]) => `<div class="fl-pane" id="fl-${k}" role="tabpanel" hidden></div>`).join('')}`;
    sec.insertBefore(root, sec.firstChild);
    root.querySelector('.fl-seg').addEventListener('click', e => { const b = e.target.closest('button[data-fv]'); if (b) show(b.dataset.fv, true); });
    root.querySelector('.fl-seg').addEventListener('keydown', e => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const i = VIEWS.findIndex(v => v[0] === cur), j = (i + (e.key === 'ArrowRight' ? 1 : VIEWS.length - 1)) % VIEWS.length;
      show(VIEWS[j][0], true); root.querySelector(`[data-fv="${VIEWS[j][0]}"]`).focus(); e.preventDefault();
    });
  }

  async function show(k, push) {
    if (!VIEWS.some(v => v[0] === k)) k = 'sq';
    mount(); if (!root) return;
    cur = k;
    root.querySelectorAll('.fl-seg button').forEach(b => { const on = b.dataset.fv === k; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
    root.querySelectorAll('.fl-pane').forEach(p => { p.hidden = p.id !== 'fl-' + k; });
    const tables = document.querySelector('#v-navy > .two'); if (tables) tables.hidden = k !== 'tables';
    if (push) CW.route.set({ fv: k === 'sq' ? null : k });
    if (k === 'tables' || rendered[k]) return;
    rendered[k] = true;
    const pane = document.getElementById('fl-' + k);
    pane.innerHTML = '<p class="dt-load">Loading…</p>';
    try { const I = await index(); ({ sq: renderSq, ships: renderShips, actions: renderActions, opp: renderOpp })[k](pane, I); }
    catch (e) { rendered[k] = false; pane.innerHTML = `<p class="dt-note">Could not load navy data (${esc(e.message)}).</p>`; }
  }

  /* Squadrons over time */
  const T0 = 1775 * 12, T1 = 1784 * 12; // Jan 1775 .. Dec 1783
  const mon = s => { const m = /^(\d{4})-(\d{2})/.exec(s || ''); return m ? +m[1] * 12 + (+m[2] - 1) : null; };
  const pct = m => ((Math.min(Math.max(m, T0), T1) - T0) / (T1 - T0) * 100).toFixed(2);
  function renderSq(pane, I) {
    const sq = Object.entries(I.n.sq).map(([id, s]) => ({ id, s })).sort((a, b) => (a.s[2] === b.s[2] ? 0 : a.s[2] === 'USA' ? -1 : 1) || (mon(a.s[4]) ?? T0) - (mon(b.s[4]) ?? T0) || a.s[0].localeCompare(b.s[0]));
    const years = [1775, 1776, 1777, 1778, 1779, 1780, 1781, 1782, 1783];
    if (!sq.length) { pane.innerHTML = `<div class="fl-card"><p class="dt-note">No squadrons: neither book organizes ships into squadrons or fleets. See <a class="dt-a" href="#navy?fv=ships">Vessels</a> for every ship Peckham names, and <a class="dt-a" href="#navy?fv=actions">Naval events</a> for the actions.</p></div>`; return; }
    const row = ({ id, s }) => {
      const a = mon(s[4]) ?? T0, b = (mon(s[5]) ?? T1 - 1) + 1, n = (I.asBySq[id] || []).length;
      const side = s[2] === 'USA' ? 'u' : 'c';
      return `<li class="fl-sq-row"><button type="button" class="fl-sq-btn" aria-expanded="false" data-sq="${id}">
          <span class="fl-sq-name">${esc(s[0])}<span class="fl-sq-meta">${esc(cap(s[1]))} · ${esc(s[3] === 'Army' ? 'Army-operated' : s[3])}${n ? ` · ${n} ship${n === 1 ? '' : 's'} assigned in source` : ''}</span></span>
          <span class="fl-track" aria-hidden="true"><i class="fl-bar fl-${side}${s[3] === 'Army' ? ' fl-army' : ''}" style="left:${pct(a)}%;width:${(pct(b) - pct(a)).toFixed(2)}%"></i></span>
          <span class="fl-sr">${esc(range(s[4], s[5]) || 'dates unknown')}</span></button>
        <div class="fl-sq-x" hidden></div></li>`;
    };
    const grp = (lbl, list) => list.length ? `<h3 class="fl-gh">${lbl} <span class="dt-n">${list.length}</span></h3><ul class="fl-sq">${list.map(row).join('')}</ul>` : '';
    pane.innerHTML = `<div class="fl-card"><p class="dt-note">Navies by service, ${years[0]}–${years.at(-1)}: the Continental Navy, each state navy and the Royal Navy, grouped from the ship prefixes in Peckham’s descriptions (Peckham gives no squadron assignments). Bars run from the first to the last naval action naming one of its ships. Select a row for those ships.</p>
      <div class="fl-axis" aria-hidden="true"><span></span><span class="fl-ticks">${years.map(y => `<b style="left:${pct(y * 12)}%">${y}</b>`).join('')}</span></div>
      ${grp('American', sq.filter(x => x.s[2] === 'USA'))}${grp('British', sq.filter(x => x.s[2] !== 'USA'))}</div>`;
    pane.addEventListener('click', e => {
      const b = e.target.closest('.fl-sq-btn'); if (!b) return;
      const x = b.nextElementSibling, open = b.getAttribute('aria-expanded') !== 'true';
      b.setAttribute('aria-expanded', open); x.hidden = !open;
      if (open && !x.innerHTML) {
        const s = I.n.sq[b.dataset.sq], as = I.asBySq[b.dataset.sq] || [];
        x.innerHTML = (s[7] ? `<p class="dt-note">${esc(s[7])} ${cite(s[8])}</p>` : '') + (as.length
          ? `<ul class="dt-list">${as.map(a => `<li>${L('vessel', a[0], I.n.ve[a[0]] ? I.n.ve[a[0]].n : a[0])} <span class="dt-d">${esc(range(a[2], a[3]))}</span> <q class="fl-q">${esc(a[6])}</q> ${cite(a[5])}</li>`).join('')}</ul>`
          : '<p class="dt-note">No ship is tied to this squadron in the sources read. This is a gap in the source, not evidence that it had no ships.</p>');
      }
    });
  }

  /* Vessels */
  function renderShips(pane, I) {
    const rows = Object.entries(I.n.ve).map(([id, v]) => ({ id, v, s: [v.n, v.t, v.tr, v.sv, (v.al || []).map(a => a[0]).join(' ')].join(' ').toLowerCase() })).sort((a, b) => a.v.n.localeCompare(b.v.n));
    if (CW.table) {
      const cnt = (vals, lab) => { const m = new Map(); vals.forEach(v => v && m.set(v, (m.get(v) || 0) + 1)); return [...m].sort((x, y) => String(x[0]).localeCompare(String(y[0]))).map(([v, n]) => [v, lab ? lab(v) : cap(v), n]); };
      CW.table.mount(pane, { id: 'ships', url: false, noun: ['ship', 'ships'], rows, defaultSort: 'name',
        columns: [
          { key: 'name', label: 'Ship', primary: true, value: r => r.v.n, render: r => L('vessel', r.id, r.v.n) },
          { key: 'side', label: 'Side', width: '150px', value: r => sideI(r.v.sd)[0], render: r => sideBadge(r.v.sd), text: r => esc(sideI(r.v.sd)[0]), priority: 2 },
          { key: 'type', label: 'Type', width: '140px', value: r => r.v.t || r.v.tr || null, render: r => esc(cap(r.v.t || r.v.tr || '')), text: r => esc(cap(r.v.t || '')), priority: 2 },
          { key: 'sv', label: 'Service', value: r => r.v.sv || null, render: r => esc(cap(r.v.sv)), priority: 3 },
          { key: 'fate', label: 'Fate', width: '180px', value: r => r.v.f || null, render: r => r.v.f ? `${esc(FATE[r.v.f] || cap(r.v.f))}${r.v.fd ? ` <span class="dt-d">${esc(fmt(r.v.fd))}</span>` : ''}` : '', text: r => r.v.f ? esc(FATE[r.v.f] || cap(r.v.f)) : '', priority: 2 },
          { key: 'ev', label: 'Events', align: 'num', width: '80px', value: r => (r.v.ev || []).length || null, priority: 3 },
          { key: 'src', label: 'Source', width: '170px', sort: false, render: r => cite(r.v.src, 1), priority: 3 }],
        filters: [
          { key: 'sd', label: 'Side', all: 'All sides', options: cnt(rows.map(r => r.v.sd), v => sideI(v)[0]), test: (r, v) => r.v.sd === v },
          { key: 't', label: 'Type', all: 'All types', options: cnt(rows.map(r => r.v.t)), test: (r, v) => r.v.t === v },
          { key: 'f', label: 'Fate', all: 'Any fate', options: cnt(rows.map(r => r.v.f), v => FATE[v] || cap(v)), test: (r, v) => r.v.f === v }],
        search: { placeholder: 'Search ships…', text: r => r.s }, empty: 'No ships match these filters.', onRow: r => CW.openDetail('vessel', r.id) });
      return;
    }
    const opts = (vals, lab) => [...new Set(vals.filter(Boolean))].sort().map(v => `<option value="${esc(v)}">${esc(lab ? lab(v) : cap(v))}</option>`).join('');
    pane.innerHTML = `<div class="tblbar"><input type="search" placeholder="Search ships…" aria-label="Search ships" class="fl-q-in">
      <select class="fl-f-sd" aria-label="Side"><option value="">All sides</option>${opts(rows.map(r => r.v.sd), v => sideI(v)[0])}</select>
      <select class="fl-f-t" aria-label="Type"><option value="">All types</option>${opts(rows.map(r => r.v.t))}</select>
      <select class="fl-f-f" aria-label="Fate"><option value="">Any fate</option><option value="*">Fate recorded</option>${opts(rows.map(r => r.v.f))}</select>
      <span class="count" aria-live="polite"></span></div>
      <div class="tw fl-tw"><table><thead><tr><th scope="col">Ship</th><th scope="col">Side</th><th scope="col">Type</th><th scope="col">Service</th><th scope="col">Fate</th><th scope="col" class="n">Events</th><th scope="col">Source</th></tr></thead><tbody></tbody></table></div>`;
    const tb = pane.querySelector('tbody'), cnt = pane.querySelector('.count');
    const [q, fs, ft, ff] = ['.fl-q-in', '.fl-f-sd', '.fl-f-t', '.fl-f-f'].map(s => pane.querySelector(s));
    const draw = () => {
      const t = q.value.trim().toLowerCase();
      const out = rows.filter(r => (!t || r.s.includes(t)) && (!fs.value || r.v.sd === fs.value) && (!ft.value || r.v.t === ft.value) && (!ff.value || (ff.value === '*' ? r.v.f : r.v.f === ff.value)));
      cnt.textContent = `${nf(out.length)} of ${nf(rows.length)} ships`;
      tb.innerHTML = out.map(({ id, v }) => `<tr><td>${L('vessel', id, v.n)}</td><td>${sideBadge(v.sd)}</td><td>${esc(cap(v.t || v.tr || '—'))}</td><td>${esc(cap(v.sv))}</td>
        <td>${v.f ? `${esc(FATE[v.f] || cap(v.f))}${v.fd ? ` <span class="dt-d">${esc(fmt(v.fd))}</span>` : ''}` : '<span class="dt-note">—</span>'}</td>
        <td class="n">${(v.ev || []).length || ''}</td><td>${cite(v.src, 2)}</td></tr>`).join('') || '<tr><td colspan="7" class="dt-note">No ships match.</td></tr>';
    };
    let tm; q.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(draw, 120); });
    [fs, ft, ff].forEach(s => s.addEventListener('change', draw));
    draw();
  }

  /* Naval events: Army events where named ships took part */
  function renderActions(pane, I) {
    const nCore = CW.data.naval().length;
    const byYear = {};
    for (const o of I.navalEv) (byYear[(o.d || '????').slice(0, 4)] = byYear[(o.d || '????').slice(0, 4)] || []).push(o);
    const vName = id => (I.n.ve[id] || {}).n || id;
    if (!I.navalEv.length) { pane.innerHTML = `<p class="dt-note">No engagement in the current data names a ship and its role. ${nf(nCore)} naval actions are listed under <a class="dt-a" href="#navy?fv=tables">All ships &amp; actions</a>.</p>`; return; }
    pane.innerHTML = `<p class="dt-note">${nf(I.navalEv.length)} engagements in which Peckham names a ship and its part (engaged, captured, destroyed…). Dates are Peckham's. ${nf(nCore)} naval actions are listed under <a class="dt-a" href="#navy?fv=tables">All ships &amp; actions</a>.</p>
      <div class="fl-card">${Object.keys(byYear).sort().map(y => `<div class="dt-year"><div class="dt-yl">${esc(y === '????' ? 'Undated' : y)}</div><ul class="dt-tl">${byYear[y].map(o => `<li${o.e && o.e.cls === 0 ? ' class="dt-cls0"' : ''}><span class="dt-d">${esc(o.e ? CW.util.range(o.e.start, o.e.end) : '')}</span>${evLink(o.id)}
        <div class="fl-vs">${o.v.map(([vid, role, src]) => `${L('vessel', vid, vName(vid))}${role ? ` <span class="fl-role">${esc(cap(role))}</span>` : ''} ${cite(src, 2)}`).join('<span class="dt-sep"> · </span>')}</div></li>`).join('')}</ul></div>`).join('')}</div>`;
  }

  /* Opponents */
  const KIND = { commander: 'Commander', force: 'Force', indian_nation: 'Indian nation', guerrilla_band: 'Loyalist band', raid: 'Raid', army: 'Army', unit: 'Unit', ship: 'Ship' };
  function renderOpp(pane, I) {
    const res = I.nRef - I.nRaw;
    pane.innerHTML = `<p class="fl-gap" role="note"><b>Partial by design:</b> these are the British, Loyalist, German and Indian commanders and forces that Peckham's engagement descriptions name. ${nf(res)} of ${nf(I.nRef)} opposing references resolve to a named person or force (${nf(I.nAmb)} ambiguous); the other ${nf(I.nRaw)} stay as raw text on their event pages. There is no British order of battle here: neither book gives one.</p>`;
    if (!I.nRef) { pane.innerHTML = `<p class="fl-gap" role="note">No opposing commanders or forces are linked in the current data. Peckham names British, Loyalist, German and Indian commanders in his descriptions; they appear as text on each engagement's page. Neither book gives a British order of battle.</p>`; return; }
    if (CW.table) {
      const tw = document.createElement('div'); pane.appendChild(tw);
      const kinds = Object.keys(KIND).filter(k => I.opps.some(o => o.kind === k)).map(k => [k, KIND[k], I.opps.filter(o => o.kind === k).length]);
      CW.table.mount(tw, { id: 'opps', url: false, noun: ['opponent', 'opponents'], rows: I.opps, defaultSort: '-ev',
        columns: [
          { key: 'name', label: 'Opponent', primary: true, value: r => r.name, render: r => L('opponent', r.id, r.name) },
          { key: 'kind', label: 'Kind', width: '160px', value: r => KIND[r.kind] || r.kind, render: r => esc(KIND[r.kind] || cap(r.kind)), text: r => esc(KIND[r.kind] || cap(r.kind)), priority: 2 },
          { key: 'ev', label: 'Events', align: 'num', width: '90px', value: r => r.nEv, priority: 2 },
          { key: 'act', label: 'Active (in the records)', align: 'date', width: '220px', value: r => r.d0 || null, render: r => esc(range(r.d0, r.d1)), priority: 3 }],
        filters: [{ key: 'k', label: 'Kind', all: 'All kinds', options: kinds, test: (r, v) => r.kind === v }],
        search: { placeholder: 'Search opponents…', text: r => r.name.toLowerCase() }, empty: 'No opponents match.', onRow: r => CW.openDetail('opponent', r.id) });
      return;
    }
    pane.innerHTML += `<div class="tblbar"><input type="search" placeholder="Search opponents…" aria-label="Search opponents" class="fl-q-in">
      <select class="fl-f-k" aria-label="Kind"><option value="">All kinds</option>${Object.keys(KIND).filter(k => I.opps.some(o => o.kind === k)).map(k => `<option value="${k}">${KIND[k]}</option>`).join('')}</select>
      <span class="count" aria-live="polite"></span></div>
      <div class="tw fl-tw"><table><thead><tr><th scope="col">Opponent</th><th scope="col">Kind</th><th scope="col" class="n">Events</th><th scope="col">Active (in the records)</th></tr></thead><tbody></tbody></table></div>`;
    const tb = pane.querySelector('tbody'), cnt = pane.querySelector('.count'), q = pane.querySelector('.fl-q-in'), fk = pane.querySelector('.fl-f-k');
    const draw = () => {
      const t = q.value.trim().toLowerCase();
      const out = I.opps.filter(o => (!t || o.name.toLowerCase().includes(t)) && (!fk.value || o.kind === fk.value));
      cnt.textContent = `${nf(out.length)} of ${nf(I.opps.length)} opponents`;
      tb.innerHTML = out.map(o => `<tr><td>${L('opponent', o.id, o.name)}</td><td>${esc(KIND[o.kind] || cap(o.kind))}</td><td class="n">${o.nEv}</td><td><span class="dt-d">${esc(range(o.d0, o.d1))}</span></td></tr>`).join('') || '<tr><td colspan="4" class="dt-note">No opponents match.</td></tr>';
    };
    let tm; q.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(draw, 120); });
    fk.addEventListener('change', draw);
    draw();
  }

  /* ---------- detail: vessel ---------- */
  const kv = rows => { rows = rows.filter(r => r[1]); return rows.length ? `<dl class="dt-kv">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>` : ''; };
  CW.registerDetail('vessel', (box, id) => {
    let vid = String(id);
    if (/^\d+$/.test(vid)) { const r = CW.data.vessels()[+vid]; if (!r || !r[4]) return false; vid = r[4]; }
    if (!/^V[0-9a-f]{4,}$/i.test(vid)) return false;
    box.innerHTML = '<div class="dt-wrap"><p class="dt-load">Loading…</p></div>';
    index().then(I => {
      const v = I.n.ve[vid];
      if (!v) { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">No vessel record ${esc(vid)}.</p></div>`; return; }
      const as = I.asByV[vid] || [];
      const evs = (v.ev || []).map(x => ({ x, e: ev(x[0]) })).sort((a, b) => ((a.e && a.e.start) || '9').localeCompare((b.e && b.e.start) || '9'));
      const D = CW.detail, S = [];
      S.push({ g: 'overview', title: 'Overview', html: kv([['Service', esc(cap(v.sv))], ['Type as written', v.tr && v.tr !== v.t ? esc(cap(v.tr)) : ''], ['Guns', esc(v.g || '')], ['Tonnage', esc(v.tn || '')], ['Commander as named', esc(v.cm || '')],
          ['Fate', v.f ? `${esc(FATE[v.f] || cap(v.f))}${v.fd ? ', ' + esc(fmt(v.fd)) : ''}` : '']]) });
      if ((v.al || []).length) S.push({ g: 'overview', title: 'Names', n: v.al.length, html: `<ul class="dt-list">${v.al.map(a => `<li>${esc(a[0])} <span class="dt-d">${esc(cap(a[1]))}${a[2] || a[3] ? ', ' + esc(range(a[2], a[3])) : ''}</span> ${cite(a[4])}</li>`).join('')}</ul>` });
      if (evs.length) S.push({ g: 'timeline', title: 'Events', n: evs.length, html: `<ol class="dt-tl">${evs.map(({ x, e }) => `<li${e && e.cls === 0 ? ' class="dt-cls0"' : ''}><span class="dt-d">${esc(e ? CW.util.range(e.start, e.end) : '')}</span>${evLink(x[0])}${x[2] ? ` <span class="fl-role">${esc(cap(x[2]))}</span>` : ''} ${cite(x[3])}</li>`).join('')}</ol>` });
      const ge = evs.map(o => o.e).filter(e => e && e.lat != null);
      if (ge.length && D.miniSvg) { const svg = D.miniSvg({ events: ge.map(e => [e.lon, e.lat, e.name, 0, e.cls === 0, e.id]), label: 'Events of ' + v.n }); if (svg) S.push({ g: 'map', title: 'Map', html: `<figure class="dt-map">${svg}<figcaption><span class="dt-note">Places of the events that name this vessel.</span></figcaption></figure>` }); }
      if ((v.co || []).length) S.push({ g: 'command', title: 'Commanders', n: v.co.length, html: `<ul class="dt-list">${v.co.map(c => `<li><span data-fl-p="${esc(c[0])}">${esc(c[1])}</span>${c[2] ? ` <span class="dt-d">${esc(c[2])}</span>` : ''} <span class="dt-d">${esc(range(c[3], c[4]))}</span> ${cite(c[5])}</li>`).join('')}</ul>` });
      S.push({ g: 'command', title: 'Squadron assignments', n: as.length, html: as.length ? `<ul class="dt-list">${as.map(a => `<li>${esc((I.n.sq[a[1]] || [a[1]])[0])} <span class="dt-d">${esc(range(a[2], a[3]))}</span> <q class="fl-q">${esc(a[6])}</q> ${cite(a[5])}</li>`).join('')}</ul>` : '<p class="dt-note">None recorded. Neither book names a ship\'s squadron.</p>' });
      S.push({ g: 'sources', title: 'Sources', html: `<p class="dt-src-l">Vessel record</p>${cite(v.src, 16)}` });
      box.innerHTML = D.shell({ type: 'vessel', kind: 'Vessel' + (v.t ? ' · ' + esc(cap(v.t)) : ''), title: v.n, sub: esc(cap(v.sv)),
        badges: [sideBadge(v.sd), v.f ? `<span class="badge fl-fate">${esc(FATE[v.f] || cap(v.f))}</span>` : ''],
        facts: [['Class', esc(cap(v.t || '') || '—')], ['Tonnage', esc(v.tn || '—')], ['Guns', esc(v.g || '—')], ['Squadron', as.length ? esc(String((I.n.sq[as[0][1]] || [as[0][1]])[0])) : '—'], ['Events', String(evs.length)]],
        sections: S });
      linkPersons(box);
    }).catch(e => { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">Could not load navy data (${esc(e.message)}).</p></div>`; });
  }, { override: true });

  /* ---------- detail: opponent ---------- */
  CW.registerDetail('opponent', (box, id) => {
    box.innerHTML = '<div class="dt-wrap"><p class="dt-load">Loading…</p></div>';
    index().then(I => {
      const o = I.opp[id];
      if (!o) { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">No opponent record ${esc(id)}.</p></div>`; return; }
      const refs = o.refs.slice().sort((a, b) => ((ev(a[0]) || {}).start || '9').localeCompare((ev(b[0]) || {}).start || '9'));
      const node = I.c.node[id];
      const kinds = Object.entries(o.kinds).map(([k, n]) => `${KIND[k] || cap(k)}${Object.keys(o.kinds).length > 1 ? ` (${n})` : ''}`).join(', ');
      const evHtml = `<ol class="dt-tl">${refs.map(([eid, r]) => { const e = ev(eid);
          return `<li${e && e.cls === 0 ? ' class="dt-cls0"' : ''}><span class="dt-d">${esc(e ? CW.util.range(e.start, e.end) : 'undated')}</span>${eid ? evLink(eid) : '<span class="dt-note">No event</span>'}
          <div class="dt-note">As ${esc((KIND[r[0]] || cap(r[0])).toLowerCase())}: “${esc(r[1])}”${r[3] === 'ambiguous' ? ' <span class="badge">Ambiguous</span>' : ''}${r[6] ? ` · ${esc(r[6])} confidence` : ''} ${cite(r[8], 4)}</div></li>`; }).join('')}</ol>`;
      const ys = refs.map(([eid]) => (ev(eid) || {}).start).filter(Boolean).sort();
      box.innerHTML = CW.detail.shell({ type: 'opponent', kind: 'Opponent · ' + esc(kinds), title: o.name,
        sub: `Named in ${o.nEv} engagement record${o.nEv === 1 ? '' : 's'}${o.d0 ? ', ' + esc(range(o.d0, o.d1)) : ''}`, badges: [sideBadge('CSA')],
        facts: [['Kind', esc(kinds)], ['Records', String(o.nEv)], ['Years', ys.length ? esc(ys[0].slice(0, 4) + (ys.at(-1).slice(0, 4) !== ys[0].slice(0, 4) ? '–' + ys.at(-1).slice(2, 4) : '')) : '—']],
        sections: [{ g: 'overview', title: 'Overview', html: `<p class="fl-gap" role="note">Known only from how Peckham's engagement descriptions name it. Dates are those of the events, not of a command.${node ? ` Listed in the opposing organization (${esc(node[1])}).` : ''}</p>` },
          { g: 'timeline', title: 'Events', n: refs.length, html: evHtml }] });
      if (id[0] === 'P') { const t = box.querySelector('.dt-title'); if (t) t.innerHTML = `<span data-fl-p="${esc(id)}">${esc(o.name)}</span>`; }
      linkPersons(box);
    }).catch(e => { box.innerHTML = `<div class="dt-wrap"><p class="dt-note">Could not load opponent data (${esc(e.message)}).</p></div>`; });
  });

  /* ---------- wiring ---------- */
  CW.route.addGlobal('fv'); // otherwise the table-filter rule drops it on load
  CW.route.on('navy', (p, q) => show(q.get('fv') || 'sq'));
  CW.on('tab', id => { if (id === 'navy') show(CW.route.get('fv') || cur || 'sq'); });
  CW.onReady(cw => { if (cw.currentTab() === 'navy') show(cw.route.get('fv') || 'sq'); });
})();
