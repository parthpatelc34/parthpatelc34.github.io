'use strict';
let D, BYSLUG = {};
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const fmt = n => n.toLocaleString('en-US');
const CATS = { character: 'Characters', spell: 'Spells & Magic', place: 'Places', object: 'Objects & Potions', creature: 'Creatures & Plants', group: 'Groups & Houses', event: 'Events & Sport' };
const SHORT = ['Stone', 'Chamber', 'Prisoner', 'Goblet', 'Order', 'Prince', 'Hallows'];
const BOOKC = ['#7f0909', '#1a6b3c', '#5b3a8a', '#b8860b', '#1f3f8f', '#2f6f6f', '#4a4a4a'];
const tip = document.createElement('div'); tip.className = 'tip'; document.body.appendChild(tip);
document.addEventListener('mousemove', e => { const t = e.target.closest('[data-tip]'); if (t) { tip.style.display = 'block'; tip.textContent = t.dataset.tip; tip.style.left = e.clientX + 12 + 'px'; tip.style.top = e.clientY + 12 + 'px'; } else tip.style.display = 'none'; });

fetch('data.json?v=2').then(r => r.json()).then(d => {
  D = d; D.entities.forEach((e, ix) => { e.ix = ix; e.slug = slug(e.name); BYSLUG[e.slug] = e; e.books = [1, 2, 3, 4, 5, 6, 7].map(b => D.chapters.reduce((s, c, i) => s + (c.b === b ? e.per[i] : 0), 0)); });
  D.totalWords = D.books.reduce((s, b) => s + b.words, 0);
  window.addEventListener('hashchange', route); route();
  $('#q').addEventListener('input', e => { const v = e.target.value.trim(); location.hash = v ? '#/search/' + encodeURIComponent(v) : '#/'; });
});

function route() {
  const [, a, b] = location.hash.replace(/^#\/?/, '/').split('/').map(decodeURIComponent);
  const v = { '': home, books: books, book: book, ch: chapter, c: category, e: entity, network: network, map: hmap, writings: writings, search: search }[a || ''] || home;
  $('#app').innerHTML = ''; v(b); window.scrollTo(0, 0);
}
const h = html => $('#app').insertAdjacentHTML('beforeend', html);
const link = e => `<a href="#/e/${e.slug}">${esc(e.name)}</a>`;
const chName = i => `${SHORT[D.chapters[i].b - 1]} ${D.chapters.filter((c, j) => c.b === D.chapters[i].b && j <= i).length}: ${D.chapters[i].t}`;
const chNum = i => D.chapters.filter((c, j) => c.b === D.chapters[i].b && j <= i).length;

function hbars(rows, opt = {}) { // rows: [label, value, href, color]
  const max = Math.max(...rows.map(r => r[1])), W = 760, lh = 22, lw = opt.lw || 190;
  return `<svg viewBox="0 0 ${W} ${rows.length * lh + 6}" width="100%">${rows.map((r, i) => `<a href="${r[2] || '#'}"><text x="${lw - 6}" y="${i * lh + 15}" text-anchor="end">${esc(r[0])}</text><rect data-tip="${esc(r[0])}: ${fmt(r[1])}" x="${lw}" y="${i * lh + 4}" height="${lh - 8}" width="${Math.max(1, (W - lw - 70) * r[1] / max)}" rx="3" fill="${r[3] || 'var(--acc)'}"/><text x="${lw + 6 + (W - lw - 70) * r[1] / max}" y="${i * lh + 15}">${fmt(r[1])}</text></a>`).join('')}</svg>`;
}
function timeline(per, opt = {}) { // per-chapter values across all 199 chapters
  const W = 1000, H = opt.h || 150, max = Math.max(1, ...per), bw = W / per.length;
  let s = `<svg viewBox="0 0 ${W} ${H + 22}" width="100%">`, start = 0;
  D.books.forEach((b, bi) => { const n = b.chapters; s += `<rect x="${start * bw}" y="0" width="${n * bw}" height="${H}" fill="${BOOKC[bi]}" opacity=".06"/><text x="${(start + n / 2) * bw}" y="${H + 15}" text-anchor="middle">${SHORT[bi]}</text>`; start += n; });
  per.forEach((v, i) => { if (v) s += `<a href="#/ch/${i}"><rect data-tip="${esc(chName(i))}: ${fmt(v)}" x="${i * bw + .5}" y="${H - H * v / max}" width="${bw - 1}" height="${H * v / max}" fill="${BOOKC[D.chapters[i].b - 1]}"/></a>`; });
  return s + '</svg>';
}
function heat(ents) {
  const W = 760, lw = 170, cw = (W - lw) / 7, lh = 22, max = Math.max(...ents.flatMap(e => e.books.map((v, i) => v / D.books[i].words)));
  let s = `<svg viewBox="0 0 ${W} ${ents.length * lh + 24}" width="100%">` + SHORT.map((t, i) => `<text x="${lw + i * cw + cw / 2}" y="12" text-anchor="middle">${t}</text>`).join('');
  ents.forEach((e, r) => { s += `<a href="#/e/${e.slug}"><text x="${lw - 6}" y="${r * lh + 34}" text-anchor="end">${esc(e.name)}</text></a>`; e.books.forEach((v, i) => { const rate = v / D.books[i].words; s += `<rect data-tip="${esc(e.name)} · ${SHORT[i]}: ${fmt(v)} mentions (${(rate * 10000).toFixed(1)} per 10k words)" x="${lw + i * cw + 1}" y="${r * lh + 20}" width="${cw - 2}" height="${lh - 2}" fill="var(--acc)" opacity="${.06 + .94 * Math.sqrt(rate / max)}"/>`; }); });
  return s + '</svg>';
}
function table(cols, rows, id) { // cols [{k,label,num,fmt}]
  const tid = id || 't' + Math.random().toString(36).slice(2);
  setTimeout(() => { const t = document.getElementById(tid); if (!t) return; let st = { k: null, d: 1 };
    t.querySelectorAll('th').forEach((th, ci) => th.onclick = () => { st.d = st.k === ci ? -st.d : (cols[ci].num ? -1 : 1); st.k = ci; rows.sort((a, b) => (a[cols[ci].k] > b[cols[ci].k] ? 1 : a[cols[ci].k] < b[cols[ci].k] ? -1 : 0) * st.d); t.tBodies[0].innerHTML = body(); }); });
  const body = () => rows.map(r => '<tr>' + cols.map(c => `<td class="${c.num ? 'n' : ''}">${c.fmt ? c.fmt(r) : esc(r[c.k])}</td>`).join('') + '</tr>').join('');
  return `<table id="${tid}"><thead><tr>${cols.map(c => `<th>${c.label} ⇅</th>`).join('')}</tr></thead><tbody>${body()}</tbody></table>`;
}
const spark = bk => { const m = Math.max(1, ...bk); return `<svg width="84" height="18">${bk.map((v, i) => `<rect x="${i * 12}" y="${18 - 18 * v / m}" width="10" height="${18 * v / m}" fill="${BOOKC[i]}"/>`).join('')}</svg>`; };

function home() {
  const ents = D.entities, chars = ents.filter(e => e.cat === 'character').sort((a, b) => b.total - a.total);
  h(`<h1>The Wizarding World, by the numbers</h1><p class="muted">A data-rich encyclopedia of the Harry Potter universe: every chapter of the seven novels measured, ${ents.length} encyclopedia entries tracked across ${D.chapters.length} chapters, and ${D.works.length} other writings by J.K. Rowling catalogued.</p>
  <div class="kpis">${[[fmt(D.totalWords), 'words across 7 novels'], [D.chapters.length, 'chapters'], [ents.length, 'encyclopedia entries'], [fmt(chars[0].total), 'mentions of Harry'], [D.edges.length, 'character connections'], [D.works.length, 'Rowling writings indexed']].map(k => `<div class="card kpi"><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div>
  <h2>Explore</h2><div class="grid">${Object.entries(CATS).map(([k, v]) => `<a class="card" href="#/c/${k}"><b>${v}</b><div class="muted">${ents.filter(e => e.cat === k).length} entries</div></a>`).join('')}<a class="card" href="#/books"><b>The Seven Books</b><div class="muted">199 chapters, chapter by chapter</div></a><a class="card" href="#/network"><b>Character Network</b><div class="muted">Who shares chapters with whom</div></a><a class="card" href="#/writings"><b>Rowling's Other Writings</b><div class="muted">Pottermore, essays, forewords, The Ickabog…</div></a></div>
  <h2>The books grow up: words per novel</h2><div class="chart">${hbars(D.books.map((b, i) => [b.title.replace('Harry Potter and the ', ''), b.words, '#/book/' + b.n, BOOKC[i]]), { lw: 200 })}</div>
  <h2>Most-mentioned characters</h2><div class="chart">${hbars(chars.slice(0, 20).map(e => [e.name, e.total, '#/e/' + e.slug]))}</div>
  <h2>Who matters when: mentions per 10,000 words</h2><div class="chart">${heat(chars.slice(1, 26))}</div>
  <h2>Voldemort's presence across the saga</h2><div class="chart">${timeline(BYSLUG['lord-voldemort'].per)}</div>`);
}
function books() {
  h(`<h1>The Seven Books</h1><div class="grid">${D.books.map((b, i) => `<a class="card" href="#/book/${b.n}" style="border-top:4px solid ${BOOKC[i]}"><span class="muted">Book ${b.n}</span><br><b>${esc(b.title)}</b><div class="muted">${b.chapters} chapters · ${fmt(b.words)} words</div></a>`).join('')}</div>
  <h2>Chapter length across the saga (words)</h2><div class="chart">${timeline(D.chapters.map(c => c.words))}</div>`);
}
function book(n) {
  n = +n; const b = D.books[n - 1], idx = D.chapters.map((c, i) => i).filter(i => D.chapters[i].b === n);
  const top = D.entities.map(e => ({ e, v: e.books[n - 1] })).filter(x => x.v);
  const intro = D.entities.filter(e => e.first != null && D.chapters[e.first].b === n);
  h(`<p class="muted"><a href="#/books">Books</a> › Book ${n}</p><h1>${esc(b.title)}</h1>
  <div class="kpis">${[[fmt(b.words), 'words'], [b.chapters, 'chapters'], [fmt(Math.round(b.words / b.chapters)), 'avg words per chapter'], [intro.length, 'entries introduced']].map(k => `<div class="card kpi"><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div>
  <h2>Chapters</h2>${table([{ k: 'num', label: '#', num: 1 }, { k: 't', label: 'Chapter', fmt: r => `<a href="#/ch/${r.i}">${esc(r.t)}</a>` }, { k: 'words', label: 'Words', num: 1, fmt: r => fmt(r.words) }, { k: 'words', label: '', fmt: r => `<div class="bar" style="width:${100 * r.words / Math.max(...idx.map(i => D.chapters[i].words))}px"></div>` }, { k: 'top', label: 'Most present (excluding Harry)' }],
    idx.map(i => ({ ...D.chapters[i], i, num: chNum(i), top: D.entities.filter(e => e.cat === 'character' && e.name !== 'Harry Potter' && e.per[i]).sort((a, c) => c.per[i] - a.per[i]).slice(0, 4).map(e => e.name).join(', ') })))}
  ${Object.entries(CATS).map(([k, v]) => { const r = top.filter(x => x.e.cat === k).sort((a, c) => c.v - a.v).slice(0, 12); return r.length ? `<h2>${v} in this book</h2><div class="chart">${hbars(r.map(x => [x.e.name, x.v, '#/e/' + x.e.slug]))}</div>` : ''; }).join('')}
  <h2>First appearing in this book</h2><p>${intro.map(link).join(' · ')}</p>`);
}
function chapter(i) {
  i = +i; const c = D.chapters[i], b = D.books[c.b - 1];
  const ents = D.entities.filter(e => e.per[i]).sort((a, z) => z.per[i] - a.per[i]);
  h(`<p class="muted"><a href="#/books">Books</a> › <a href="#/book/${b.n}">${esc(b.title)}</a> › Chapter ${chNum(i)}</p><h1>Chapter ${chNum(i)}: ${esc(c.t)}</h1>
  <p>${i > 0 ? `<a href="#/ch/${i - 1}">← ${esc(chName(i - 1))}</a>` : ''} ${i < D.chapters.length - 1 ? ` &nbsp; <a href="#/ch/${i + 1}">${esc(chName(i + 1))} →</a>` : ''}</p>
  <div class="kpis">${[[fmt(c.words), 'words'], [fmt(c.dlg), 'approx. lines of dialogue'], [ents.length, 'entries present'], [ents.filter(e => e.first === i).length, 'first appearances']].map(k => `<div class="card kpi"><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div>
  ${Object.entries(CATS).map(([k, v]) => { const r = ents.filter(e => e.cat === k).slice(0, 15); return r.length ? `<h2>${v}</h2><div class="chart">${hbars(r.map(e => [e.name + (e.first === i ? ' ★' : ''), e.per[i], '#/e/' + e.slug]))}</div>` : ''; }).join('')}
  <p class="muted">★ first appearance in the series.</p>`);
}
function category(k) {
  const ents = D.entities.filter(e => e.cat === k);
  h(`<h1>${CATS[k]}</h1><p class="muted">${ents.length} entries. Click a column to sort. Mention counts come from the full text of the seven novels.</p>
  <div class="chart">${hbars(ents.slice().sort((a, b) => b.total - a.total).slice(0, 15).map(e => [e.name, e.total, '#/e/' + e.slug]))}</div>
  ${table([{ k: 'name', label: 'Name', fmt: link }, { k: 'aff', label: k === 'character' ? 'House / affiliation' : 'Type' }, { k: 'total', label: 'Mentions', num: 1, fmt: r => fmt(r.total) }, { k: 'total', label: 'By book', fmt: r => spark(r.books) }, { k: 'first', label: 'First appears', num: 1, fmt: r => r.first == null ? '—' : `<a href="#/ch/${r.first}">${esc(chName(r.first))}</a>` }, { k: 'desc', label: 'Summary' }], ents.slice().sort((a, b) => b.total - a.total))}`);
}
function related(e) {
  return D.entities.filter(o => o !== e).map(o => ({ o, s: e.per.reduce((s, v, i) => s + Math.min(v, o.per[i]), 0) })).filter(x => x.s).sort((a, b) => b.s - a.s);
}
function entity(s) {
  const e = BYSLUG[s]; if (!e) return h('<p>Not found.</p>');
  const chs = e.per.filter(v => v).length, peak = e.per.indexOf(Math.max(...e.per)), rel = related(e);
  h(`<p class="muted"><a href="#/c/${e.cat}">${CATS[e.cat]}</a> › ${esc(e.name)}</p><h1>${esc(e.name)}</h1>
  <p><span class="tag" style="border-color:var(--${e.aff},var(--line))">${esc(e.aff)}</span></p><p style="font-size:1.1rem;max-width:760px">${esc(e.desc)}</p>
  <div class="kpis">${[[fmt(e.total), 'mentions in the novels'], [chs, 'chapters present (of 199)'], [e.books.filter(v => v).length, 'books present'], [e.first == null ? '—' : `<a href="#/ch/${e.first}">${SHORT[D.chapters[e.first].b - 1]} ${chNum(e.first)}</a>`, 'first appearance'], [e.total ? `<a href="#/ch/${peak}">${SHORT[D.chapters[peak].b - 1]} ${chNum(peak)}</a>` : '—', 'peak chapter']].map(k => `<div class="card kpi"><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div>
  <h2>Mentions chapter by chapter</h2><div class="chart">${timeline(e.per)}</div>
  <h2>Per book</h2><div class="chart">${hbars(D.books.map((b, i) => [b.title.replace('Harry Potter and the ', ''), e.books[i], '#/book/' + b.n, BOOKC[i]]), { lw: 200 })}</div>
  <h2>Most connected entries</h2><p class="muted">Ranked by how often they share chapters with ${esc(e.name)}.</p>
  ${Object.entries(CATS).map(([k, v]) => { const r = rel.filter(x => x.o.cat === k).slice(0, 8); return r.length ? `<p><b>${v}:</b> ${r.map(x => link(x.o)).join(' · ')}</p>` : ''; }).join('')}
  <h2 id="mentions">Every mention (${fmt(e.total)})</h2><div id="mx" class="muted">Loading mentions…</div>`);
  fetch('m/' + e.ix + '.json?v=2').then(r => r.json()).then(d => mentions(e, d));
}
function mentions(e, d) {
  const st = { book: 0, with: -1, ch: -1, shown: 150 }, box = $('#mx'); if (!box) return;
  const cnt = {}; d.m.forEach(m => m[3].forEach(x => cnt[x] = (cnt[x] || 0) + 1));
  const co = Object.entries(cnt).sort((a, b) => b[1] - a[1]);
  function draw() {
    const rows = d.m.filter(m => (!st.book || D.chapters[m[0]].b === st.book) && (st.with < 0 || m[3].includes(st.with)) && (st.ch < 0 || m[0] === st.ch));
    const perCh = D.chapters.map(() => 0); rows.forEach(m => perCh[m[0]]++);
    let html = `<p class="muted" style="font-size:.85rem">Each mention below gives its chapter, the page within that chapter, where it falls on the page, and the other encyclopedia entries named in the same sentence. Click a chip to filter by that entry, or a bar to focus on one chapter. Passage text is not shown, to respect the books' copyright.</p>
    <div class="filters"><button class="${st.book ? '' : 'on'}" data-b="0">All books</button>${SHORT.map((t, i) => `<button class="${st.book === i + 1 ? 'on' : ''}" data-b="${i + 1}" style="border-left:4px solid ${BOOKC[i]}">${t}</button>`).join('')}</div>
    <div class="filters"><label>Mentioned in the same sentence as: <select id="mwith"><option value="-1">anyone</option>${co.slice(0, 120).map(([x, n]) => `<option value="${x}" ${+x === st.with ? 'selected' : ''}>${esc(D.entities[x].name)} (${n})</option>`).join('')}</select></label>
    ${st.ch >= 0 ? `<button class="on" data-clr="1">Chapter: ${esc(chName(st.ch))} ✕</button>` : ''}</div>
    <div class="chart" id="mtl">${timeline(perCh, { h: 90 })}</div>
    <p><b>${fmt(rows.length)}</b> mentions match.</p><div class="mlist">`;
    let last = -1;
    rows.slice(0, st.shown).forEach(m => {
      if (m[0] !== last) { html += `<h3><a href="#/ch/${m[0]}">${esc(chName(m[0]))}</a> <span class="muted">· ${perCh[m[0]]} mentions</span></h3>`; last = m[0]; }
      html += `<div class="mrow"><span class="pg">p. ${m[1]}/${d.pages[m[0]]}</span><span class="pos" data-tip="${Math.round(m[2] * 100)}% down the page"><i style="left:${m[2] * 100}%"></i></span><span>${m[3].length ? m[3].map(x => `<a class="chip" data-w="${x}">${esc(D.entities[x].name)}</a>`).join('') : '<span class="muted">mentioned alone</span>'}</span></div>`;
    });
    html += '</div>' + (rows.length > st.shown ? `<p><button class="more">Show ${Math.min(500, rows.length - st.shown)} more</button></p>` : '');
    box.innerHTML = html; box.classList.remove('muted');
    box.querySelectorAll('[data-b]').forEach(b => b.onclick = () => { st.book = +b.dataset.b; st.shown = 150; draw(); });
    box.querySelectorAll('[data-w]').forEach(b => b.onclick = ev => { ev.preventDefault(); st.with = +b.dataset.w; st.shown = 150; draw(); });
    box.querySelector('#mwith').onchange = ev => { st.with = +ev.target.value; st.shown = 150; draw(); };
    const c = box.querySelector('[data-clr]'); if (c) c.onclick = () => { st.ch = -1; draw(); };
    box.querySelectorAll('#mtl a').forEach(a => a.onclick = ev => { ev.preventDefault(); st.ch = +a.getAttribute('href').split('/').pop(); st.shown = 1e9; draw(); });
    const mo = box.querySelector('.more'); if (mo) mo.onclick = () => { st.shown += 500; draw(); };
  }
  draw();
}
function network() {
  const names = [...new Set(D.edges.flatMap(e => [e[0], e[1]]))], N = names.map(n => ({ e: D.entities.find(x => x.name === n) }));
  const W = 1000, H = 760, idx = Object.fromEntries(names.map((n, i) => [n, i]));
  N.forEach((n, i) => { const a = i / N.length * Math.PI * 2; n.x = W / 2 + 300 * Math.cos(a); n.y = H / 2 + 300 * Math.sin(a); });
  const maxw = Math.max(...D.edges.map(e => e[2]));
  for (let it = 0; it < 400; it++) {
    N.forEach(a => { a.fx = (W / 2 - a.x) * .003; a.fy = (H / 2 - a.y) * .004; });
    for (let i = 0; i < N.length; i++) for (let j = i + 1; j < N.length; j++) { const a = N[i], b = N[j], dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy + 1, f = 40000 / d2; a.fx += dx * f / Math.sqrt(d2); a.fy += dy * f / Math.sqrt(d2); b.fx -= dx * f / Math.sqrt(d2); b.fy -= dy * f / Math.sqrt(d2); }
    D.edges.forEach(([x, y, w]) => { const a = N[idx[x]], b = N[idx[y]], dx = b.x - a.x, dy = b.y - a.y, k = .0006 * Math.sqrt(w / maxw) * 10; a.fx += dx * k; a.fy += dy * k; b.fx -= dx * k; b.fy -= dy * k; });
    N.forEach(a => { a.x = Math.min(W - 60, Math.max(60, a.x + Math.max(-20, Math.min(20, a.fx)))); a.y = Math.min(H - 20, Math.max(20, a.y + Math.max(-20, Math.min(20, a.fy)))); });
  }
  const maxT = Math.max(...N.map(n => n.e.total));
  h(`<h1>Character Network</h1><p class="muted">The ${N.length} most-mentioned characters. A link means two characters both appear prominently (2+ mentions each) in the same chapters; thicker lines mean more shared chapters. Circle size reflects total mentions. Click a name to open it.</p>
  <div class="chart"><svg viewBox="0 0 ${W} ${H}" width="100%">${D.edges.map(([x, y, w]) => { const a = N[idx[x]], b = N[idx[y]]; return `<line data-tip="${esc(x)} ↔ ${esc(y)}: ${w}" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="var(--mute)" stroke-opacity="${.1 + .6 * w / maxw}" stroke-width="${.5 + 5 * w / maxw}"/>`; }).join('')}
  ${N.map(n => `<a href="#/e/${n.e.slug}"><circle data-tip="${esc(n.e.name)}: ${fmt(n.e.total)} mentions" cx="${n.x}" cy="${n.y}" r="${4 + 22 * Math.sqrt(n.e.total / maxT)}" fill="var(--${n.e.aff},#8a8073)" fill-opacity=".85"/><text x="${n.x}" y="${n.y - 8 - 22 * Math.sqrt(n.e.total / maxT)}" text-anchor="middle">${esc(n.e.name)}</text></a>`).join('')}</svg></div>
  <p class="muted">Colours: <span style="color:var(--Gryffindor)">Gryffindor</span> · <span style="color:var(--Slytherin)">Slytherin</span> · <span style="color:var(--Ravenclaw)">Ravenclaw</span> · <span style="color:var(--Hufflepuff)">Hufflepuff</span> · <span style="color:#8a8073">Other</span></p>`);
}
function writings(filter) {
  const W = D.works.map(w => ({ ...w, year: (w.date || '').slice(0, 4), type: w.type || 'other' }));
  const types = Object.entries(W.reduce((m, w) => (m[w.type] = (m[w.type] || 0) + 1, m), {})).sort((a, b) => b[1] - a[1]);
  const years = Object.entries(W.reduce((m, w) => (w.year && (m[w.year] = (m[w.year] || 0) + 1), m), {})).sort();
  const rows = W.filter(w => !filter || w.type === filter).sort((a, b) => (b.date > a.date ? 1 : -1));
  const maxY = Math.max(...years.map(y => y[1])), bw = 1000 / years.length;
  h(`<h1>J.K. Rowling's Writings</h1><p class="muted">Beyond the novels: ${W.length} works catalogued by <a href="https://www.rowlingindex.org/">The J.K. Rowling Index</a>, including Pottermore pieces, companion books, forewords, essays, screenplays and serialised fiction. Each links to its Index page.</p>
  <h2>Writings per year</h2><div class="chart"><svg viewBox="0 0 1000 180" width="100%">${years.map(([y, n], i) => `<rect data-tip="${y}: ${n}" x="${i * bw + 2}" y="${150 - 140 * n / maxY}" width="${bw - 4}" height="${140 * n / maxY}" fill="var(--acc)"/><text x="${i * bw + bw / 2}" y="168" text-anchor="middle">${i % 2 ? '' : y}</text>`).join('')}</svg></div>
  <h2>By type</h2><div class="filters"><button class="${filter ? '' : 'on'}" onclick="location.hash='#/writings'">All (${W.length})</button>${types.map(([t, n]) => `<button class="${filter === t ? 'on' : ''}" onclick="location.hash='#/writings/${encodeURIComponent(t)}'">${esc(t)} (${n})</button>`).join('')}</div>
  ${table([{ k: 'date', label: 'Date' }, { k: 'title', label: 'Title', fmt: r => `<a href="https://www.rowlingindex.org/work/${encodeURIComponent(r.slug)}/" target="_blank" rel="noopener">${esc(r.title)}</a>` }, { k: 'type', label: 'Type' }, { k: 'id', label: 'Index ID' }, { k: 'note', label: 'Note' }], rows)}`);
}
function search(q) {
  const t = q.toLowerCase(), ents = D.entities.filter(e => (e.name + ' ' + e.desc + ' ' + e.aff).toLowerCase().includes(t)).sort((a, b) => b.total - a.total);
  const chs = D.chapters.map((c, i) => i).filter(i => D.chapters[i].t.toLowerCase().includes(t));
  const ws = D.works.filter(w => w.title.toLowerCase().includes(t));
  h(`<h1>Search: “${esc(q)}”</h1><h2>Entries (${ents.length})</h2>${ents.map(e => `<p>${link(e)} <span class="tag">${CATS[e.cat]}</span> <span class="muted">${esc(e.desc)}</span></p>`).join('') || '<p class="muted">None</p>'}
  <h2>Chapters (${chs.length})</h2>${chs.map(i => `<p><a href="#/ch/${i}">${esc(chName(i))}</a></p>`).join('') || '<p class="muted">None</p>'}
  <h2>Writings (${ws.length})</h2>${ws.map(w => `<p><a href="https://www.rowlingindex.org/work/${encodeURIComponent(w.slug)}/" target="_blank" rel="noopener">${esc(w.title)}</a> <span class="muted">${esc(w.date)}</span></p>`).join('') || '<p class="muted">None</p>'}`);
}

// ---------- Hogwarts map ----------
const GROUNDS = [ // [entity name or label, shape, geometry, note]
  ['Forbidden Forest', 'poly', '0,0 330,0 360,120 300,260 330,420 250,560 0,600', 'Dark, ancient forest along the edge of the grounds; out of bounds to students.'],
  ['Black Lake', 'ellipse', '560,560,380,120', 'Lies below the castle cliff; first-years cross it by boat on arrival.'],
  ['Hogwarts', 'castle', '470,170', 'The castle stands on a rocky cliff above the lake; see the Castle tab for its floors.'],
  ['Hagrid\'s Hut', 'circle', '345,300,14', 'At the edge of the forest, downhill from the castle.'],
  ['Whomping Willow', 'circle', '440,390,13', 'Planted on the grounds over the secret passage to the Shrieking Shack.'],
  ['Greenhouses', 'rect', '640,110,90,36', 'Behind the castle, across the vegetable patches.'],
  ['Quidditch Pitch', 'ellipse', '820,250,95,50', 'Out on the grounds, reached across the lawns from the castle.'],
  ['Boathouse', 'rect', '520,410,46,20', 'Underground harbour beneath the cliff where the first-years land.'],
  ['Owlery', 'circle', '430,140,12', 'At the top of the West Tower.'],
  ['Hogsmeade', 'rect', '880,20,110,60', 'Village beyond the school gates, reached by a lane past the winged-boar gates.'],
  ['Shrieking Shack', 'rect', '930,110,50,30', 'Derelict house on a slope above Hogsmeade, linked to the Whomping Willow by tunnel.'],
];
const FLOORS = [
  ['Towers', [['Astronomy Tower', 'The tallest tower; night-time Astronomy lessons.'], ['Divination Tower', 'Top of the North Tower, via trapdoor.'], ['Gryffindor Tower', 'Reached through the Fat Lady\'s portrait.'], ['Ravenclaw Tower', 'West side; riddle-answering door knocker.'], ['Owlery', 'Top of the West Tower.'], ['Headmaster\'s Office', 'Behind the gargoyle, up a moving spiral stair.']]],
  ['Seventh floor', [['Fat Lady', 'Portrait guarding Gryffindor Tower.'], ['Room of Requirement', 'Opposite the tapestry of Barnabas the Barmy.']]],
  ['Third floor', [['Trophy Room', 'Awards and plaques.'], ['Third-floor corridor', 'Out of bounds in Harry\'s first year: Fluffy guarded the trapdoor here.', 1]]],
  ['Second floor', [['Moaning Myrtle\'s Bathroom', 'Hides the entrance to the Chamber.']]],
  ['First floor', [['Defence Against the Dark Arts Classroom', 'With an office up a short stair.'], ['Hospital Wing', 'Madam Pomfrey\'s infirmary.'], ['Library', 'Restricted Section at the back. The books don\'t give its exact floor.']]],
  ['Ground floor', [['Entrance Hall', 'Oak front doors, marble staircase, house-point hourglasses.'], ['Great Hall', 'Four house tables and the staff table; enchanted ceiling.'], ['Grand Staircase', 'Staircases that move and trick steps.']]],
  ['Basement', [['Kitchens', 'Directly below the Great Hall.'], ['Hufflepuff Basement', 'Near the kitchens.']]],
  ['Dungeons', [['Dungeons', 'Potions classroom; Snape\'s office.'], ['Slytherin Common Room', 'Under the lake.']]],
  ['Far below', [['Chamber of Secrets', 'Deep beneath the school, below the lake.']]],
];
function hmap(tab) {
  tab = tab || 'grounds';
  const E = n => D.entities.find(e => e.name === n);
  h(`<h1>Hogwarts Castle &amp; Grounds</h1><p class="muted">A schematic drawn from how the novels describe where things are. Distances are approximate: the books give directions and landmarks, not measurements. Click a location to see its details and how often it is mentioned.</p>
  <div class="filters"><button class="${tab === 'grounds' ? 'on' : ''}" onclick="location.hash='#/map/grounds'">Grounds</button><button class="${tab === 'castle' ? 'on' : ''}" onclick="location.hash='#/map/castle'">Castle, floor by floor</button></div>
  <div class="maplay"><div class="chart" id="mapsvg"></div><div class="card panel" id="mpanel"><b>Select a location</b><p class="muted">Locations shaded darker are mentioned more often.</p></div></div>`);
  const maxT = Math.max(...D.entities.filter(e => e.cat === 'place' && e.name !== 'Hogwarts').map(e => e.total));
  const shade = n => { const e = E(n); return e ? .25 + .65 * Math.sqrt(Math.min(1, e.total / maxT)) : .25; };
  let s;
  if (tab === 'grounds') {
    s = `<svg viewBox="0 0 1000 700" width="100%"><rect width="1000" height="700" fill="#8fae6b" opacity=".35"/><path d="M560,230 C640,260 760,240 880,90" stroke="#a08060" stroke-width="6" fill="none" stroke-dasharray="10 6" opacity=".6"/><text x="740" y="190" opacity=".7">lane to the gates</text><path d="M440,390 C650,300 850,200 950,125" stroke="#6b4a2a" stroke-width="2" fill="none" stroke-dasharray="3 5" opacity=".7"/><text x="640" y="320" opacity=".8">secret tunnel</text>`;
    GROUNDS.forEach(([n, sh, g, note], i) => {
      const op = shade(n), a = g.split(/[ ,]/).map(Number); let shape, lx, ly;
      const fill = n === 'Forbidden Forest' ? '#2e4a24' : n === 'Black Lake' ? '#2b5a7a' : 'var(--acc)';
      if (sh === 'poly') { shape = `<polygon points="${g}" fill="${fill}" fill-opacity=".75"/>`; lx = 150; ly = 280; }
      else if (sh === 'ellipse') { shape = `<ellipse cx="${a[0]}" cy="${a[1]}" rx="${a[2]}" ry="${a[3]}" fill="${fill}" fill-opacity="${n === 'Black Lake' ? .8 : op}"/>`; lx = a[0]; ly = a[1] + 4; }
      else if (sh === 'circle') { shape = `<circle cx="${a[0]}" cy="${a[1]}" r="${a[2]}" fill="${fill}" fill-opacity="${op}"/>`; lx = a[0]; ly = a[1] - a[2] - 5; }
      else if (sh === 'rect') { shape = `<rect x="${a[0]}" y="${a[1]}" width="${a[2]}" height="${a[3]}" rx="4" fill="${fill}" fill-opacity="${op}"/>`; lx = a[0] + a[2] / 2; ly = a[1] - 5; }
      else { const [x, y] = a; shape = `<path d="M${x - 90},${y + 200} L${x - 90},${y + 60} L${x - 70},${y + 60} L${x - 70},${y - 10} L${x - 60},${y - 40} L${x - 50},${y - 10} L${x - 50},${y + 40} L${x + 30},${y + 40} L${x + 30},${y - 50} L${x + 45},${y - 90} L${x + 60},${y - 50} L${x + 60},${y + 40} L${x + 130},${y + 40} L${x + 130},${y + 200} Z" fill="#6e6252" fill-opacity=".9"/>`; lx = x + 20; ly = y + 140; }
      s += `<g class="loc" data-i="${i}">${shape}<text x="${lx}" y="${ly}" text-anchor="middle" style="font-weight:600;${sh === 'poly' || n === 'Black Lake' || sh === 'castle' ? 'fill:#fff;font-size:15px' : ''}">${esc(n)}</text></g>`;
    });
    s += `<text x="20" y="690" opacity=".7">N ↑ (orientation approximate)</text></svg>`;
  } else {
    const rh = 70, W = 1000; s = `<svg viewBox="0 0 ${W} ${FLOORS.length * rh + 10}" width="100%">`;
    FLOORS.forEach(([fl, rooms], r) => {
      const y = r * rh + 5, cw = (W - 150) / rooms.length;
      s += `<rect x="0" y="${y}" width="${W}" height="${rh - 6}" fill="${r >= 6 ? '#4a4a55' : '#b9a98a'}" opacity="${r >= 6 ? .25 : .18}"/><text x="10" y="${y + rh / 2}" style="font-weight:600">${fl}</text>`;
      rooms.forEach(([n, note, noent], j) => { const x = 150 + j * cw; s += `<g class="loc" data-f="${r}" data-j="${j}"><rect x="${x + 4}" y="${y + 6}" width="${cw - 8}" height="${rh - 18}" rx="6" fill="var(--acc)" fill-opacity="${noent ? .2 : shade(n)}"/><text x="${x + cw / 2}" y="${y + rh / 2}" text-anchor="middle" style="fill:#fff;font-weight:600">${esc(n.length > 28 ? n.replace('Defence Against the Dark Arts', 'DADA') : n)}</text></g>`; });
    });
    s += '</svg>';
  }
  $('#mapsvg').innerHTML = s;
  $('#mapsvg').querySelectorAll('.loc').forEach(g => g.onclick = () => {
    $('#mapsvg').querySelectorAll('.loc').forEach(x => x.classList.remove('sel')); g.classList.add('sel');
    let n, note; if (g.dataset.i) [n, , , note] = GROUNDS[+g.dataset.i]; else [n, note] = FLOORS[+g.dataset.f][1][+g.dataset.j];
    const e = E(n);
    $('#mpanel').innerHTML = `<h3 style="margin-top:0">${esc(n)}</h3><p>${esc(note)}</p>` + (e ? `<p class="muted">${esc(e.desc)}</p><div class="kpi"><b>${fmt(e.total)}</b><span>mentions · ${e.per.filter(v => v).length} chapters</span></div><p>${spark(e.books)}</p>${e.first != null ? `<p class="muted">First appears in <a href="#/ch/${e.first}">${esc(chName(e.first))}</a></p>` : ''}<p><a href="#/e/${e.slug}">Open entry and all mentions →</a></p>` : '<p class="muted">No separate entry.</p>');
  });
}
