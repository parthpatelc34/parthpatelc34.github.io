// Global search: header box, "/" or Ctrl/Cmd-K. Lazily loads x/search.json on first focus.
(() => {
  const GROUPS = [['u', 'Units'], ['e', 'Battles & events'], ['c', 'Campaigns'], ['p', 'People'], ['o', 'Governments & offices'], ['l', 'Places']];
  const PER_GROUP = 6;
  let IX = null, loading = null;

  // ---------- normalization (same as prep_detail.py norm) ----------
  function norm(s) {
    s = String(s).toLowerCase().replace(/&/g, ' and ').replace(/['\u2019]/g, '');
    s = s.replace(/\b([a-z])\.(?=[a-z]\.?)/g, '$1 ');   // N.Y. -> n y
    return s.replace(/[^a-z0-9]+/g, ' ').trim();
  }
  const toks = s => { const n = norm(s); return n ? n.split(' ') : []; };

  // ---------- index ----------
  function build(d) {
    const rows = d.rows, n = rows.length;
    const vocab = new Map();            // token -> array of row indices
    const add = (t, i) => { let a = vocab.get(t); if (!a) vocab.set(t, a = []); if (a[a.length - 1] !== i) a.push(i); };
    const nameTok = new Array(n);
    for (let i = 0; i < n; i++) {
      const r = rows[i], nt = toks(r[2]);
      nameTok[i] = new Set(nt);
      for (const t of nt) add(t, i);
      // joined initials: "u s c t" -> "usct", "n y" -> "ny"
      for (let a = 0; a < nt.length; a++) {
        if (nt[a].length !== 1) continue;
        let b = a; while (b < nt.length && nt[b].length === 1) b++;
        if (b - a >= 2) add(nt.slice(a, b).join(''), i);
        a = b;
      }
      if (r[3]) for (const t of r[3].split(' ')) if (t) add(t, i);
    }
    const words = [...vocab.keys()].sort();
    const post = words.map(w => Int32Array.from(vocab.get(w)));
    const lw = new Float32Array(n);
    for (let i = 0; i < n; i++) lw[i] = Math.log2(2 + (rows[i][5] || 0));
    const ord = Object.assign({}, d.ord);
    // reverse ordinals for 11th..: let "first" also match "1st" by expanding queries both ways
    const rev = {}; for (const k in ord) rev[ord[k]] = rev[ord[k]] || k;
    return { rows, n, words, post, lw, nameTok, abbr: d.abbr, ord, rev,
      score: new Float32Array(n), hits: new Uint8Array(n), stamp: new Uint32Array(n), gen: 0,
      tscore: new Float32Array(n), tstamp: new Uint32Array(n), tgen: 0 };
  }

  function load() {
    if (!loading) loading = fetch('x/search.json').then(r => r.json()).then(d => { IX = build(d); return IX; })
      .catch(e => { loading = null; throw e; });
    return loading;
  }

  // ---------- matching ----------
  function lowerBound(a, x) { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] < x) lo = m + 1; else hi = m; } return lo; }

  // bounded Damerau-Levenshtein (optimal string alignment); returns > k if over
  const rowA = new Int32Array(64), rowB = new Int32Array(64), rowC = new Int32Array(64);
  function dl(a, b, k) {
    const la = a.length, lb = b.length;
    if (Math.abs(la - lb) > k || la > 60 || lb > 60) return k + 1;
    let p2 = rowC, p1 = rowA, cur = rowB;
    for (let j = 0; j <= lb; j++) p1[j] = j;
    for (let i = 1; i <= la; i++) {
      cur[0] = i; let mn = i; const ca = a.charCodeAt(i - 1);
      for (let j = 1; j <= lb; j++) {
        const cb = b.charCodeAt(j - 1);
        let v = Math.min(p1[j] + 1, cur[j - 1] + 1, p1[j - 1] + (ca === cb ? 0 : 1));
        if (i > 1 && j > 1 && ca === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === cb) v = Math.min(v, p2[j - 2] + 1);
        cur[j] = v; if (v < mn) mn = v;
      }
      if (mn > k) return k + 1;
      const t = p2; p2 = p1; p1 = cur; cur = t;
    }
    return p1[lb];
  }

  // matches for one query token: [[wordIndex, quality]]
  function matchToken(ix, q, isLast) {
    const out = [], W = ix.words;
    let i = lowerBound(W, q);
    if (i < W.length && W[i] === q) out.push([i, 3]);
    // prefix matches (always for last token; for earlier tokens only if short query word is a prefix)
    const pref = isLast || q.length >= 3;
    if (pref) for (let j = (W[i] === q ? i + 1 : i); j < W.length && W[j].startsWith(q); j++) out.push([j, q.length >= 3 ? 2 : 1.5]);
    // fuzzy
    if (q.length >= 4 && out.length < 40 && !/^\d+$/.test(q)) {
      const k = q.length >= 8 ? 2 : 1, c0 = q.charCodeAt(0), c1 = q.charCodeAt(1);
      for (let j = 0; j < W.length; j++) {
        const w = W[j];
        if (w.charCodeAt(0) !== c0 && w.charCodeAt(1) !== c1) continue;
        if (w.length < q.length - k) continue;
        // compare against whole word, and (last token) against its same-length prefix
        let d = dl(q, w, k);
        if (d > k && isLast && w.length > q.length) d = dl(q, w.slice(0, q.length), k) + 0.5;
        if (d > 0 && d <= k) out.push([j, d <= 1 ? 1 : 0.6]);
      }
    }
    return out;
  }

  // Query -> list of terms; each term = list of alternatives; alternative = list of tokens
  function parse(ix, q) {
    const t = toks(q), terms = [];
    for (let i = 0; i < t.length; i++) {
      // multi single-letter abbr: "n y", "u s c t"
      let took = 0;
      for (let L = 4; L >= 2 && !took; L--) {
        if (i + L > t.length) continue;
        const seg = t.slice(i, i + L);
        if (!seg.every(s => s.length === 1)) continue;
        const k = seg.join(' ');
        if (ix.abbr[k]) { terms.push([ix.abbr[k].split(' '), [seg.join('')]]); took = L; }
      }
      if (took) { i += took - 1; continue; }
      const w = t[i], alts = [[w]];
      if (ix.abbr[w]) alts.push(ix.abbr[w].split(' '));
      if (ix.ord[w]) alts.push([ix.ord[w]]);
      if (ix.rev[w]) alts.push([ix.rev[w]]);
      const m = /^(\d+)(st|nd|rd|d|th)$/.exec(w); if (m && !ix.ord[w]) alts.push([m[1] + 'th'], [m[1]]);
      terms.push(alts);
    }
    return terms;
  }

  function search(q) {
    const ix = IX; if (!ix) return null;
    const terms = parse(ix, q); if (!terms.length) return null;
    const gen = ++ix.gen, score = ix.score, hits = ix.hits, stamp = ix.stamp;
    const cache = new Map();
    const mt = (tok, last) => { const key = tok + (last ? '|' : ''); let r = cache.get(key); if (!r) cache.set(key, r = matchToken(ix, tok, last)); return r; };
    for (let ti = 0; ti < terms.length; ti++) {
      const isLastTerm = ti === terms.length - 1;
      const tg = ++ix.tgen, ts = ix.tscore, tst = ix.tstamp;
      // term score per row = max over alternatives; alternative score = min over its tokens
      for (const alt of terms[ti]) {
        // rows matching every token of alt (intersection via small map)
        let acc = null;
        for (let k = 0; k < alt.length; k++) {
          const m = mt(alt[k], isLastTerm && k === alt.length - 1), cur = new Map();
          for (const [wi, qual] of m) {
            const p = ix.post[wi];
            for (let r = 0; r < p.length; r++) {
              const row = p[r];
              if (ti > 0 && (stamp[row] !== gen || hits[row] !== ti)) continue;   // must have matched all previous terms
              if (acc && !acc.has(row)) continue;
              const pv = cur.get(row); if (pv === undefined || qual > pv) cur.set(row, qual);
            }
          }
          if (acc) for (const [row, v] of cur) cur.set(row, Math.min(v, acc.get(row)));
          acc = cur;
          if (!acc.size) break;
        }
        if (acc) for (const [row, v] of acc) {
          const sc = alt.length > 1 ? v + 0.5 : v;    // expansions slightly favored
          if (tst[row] !== tg) { tst[row] = tg; ts[row] = sc; } else if (sc > ts[row]) ts[row] = sc;
        }
      }
      // fold
      let any = false;
      for (let row = 0; row < ix.n; row++) {
        if (tst[row] !== tg) continue;
        if (ti === 0) { stamp[row] = gen; hits[row] = 1; score[row] = ts[row]; any = true; }
        else if (stamp[row] === gen && hits[row] === ti) { hits[row] = ti + 1; score[row] += ts[row]; any = true; }
      }
      if (!any) return { groups: {}, total: 0 };
    }
    const need = terms.length, groups = {}, qw = toks(q), nt = qw.join(' ');
    let total = 0;
    for (let row = 0; row < ix.n; row++) {
      if (stamp[row] !== gen || hits[row] !== need) continue;
      const r = ix.rows[row];
      let s = score[row] / need * 4 + ix.lw[row];
      const nn = norm(r[2]);
      if (nn === nt) s += 6; else if (nn.startsWith(nt)) s += 3;
      // query words present in the display name itself beat words only in variant tokens
      const ns = ix.nameTok[row];
      for (const w of qw) if (ns.has(w)) s += 1.2;
      (groups[r[0]] || (groups[r[0]] = [])).push([s, row]);
      total++;
    }
    for (const g in groups) { const a = groups[g]; a.sort((x, y) => y[0] - x[0]); a.n = a.length; groups[g] = Object.assign(a.slice(0, PER_GROUP), { n: a.length, best: a[0][0] }); }
    return { groups, total };
  }

  // ---------- UI ----------
  const esc = s => CW.util.esc(s);
  let box, inp, list, sel = -1, items = [], timer = 0;

  function hintFor(r) {
    const parts = [];
    if (r[0] === 'u') { const u = CW.data.unit && CW.data.unit(r[1]); if (u && u.side && CW.util.sideText) parts.push(CW.util.sideText(u.side)); if (u && u.state) parts.push(CW.util.states[u.state] || u.state); }
    else if (r[0] === 'e') { const e = CW.data.event && CW.data.event(r[1]); if (e && e.state) parts.push(e.state); }
    else if (r[0] === 'l') { const m = /, ([A-Z]{2})$/.exec(r[2]); if (m) parts.push(CW.util.states[m[1]] || m[1]); }
    else if (r[0] === 'c') { const c = CW.data.campaign && CW.data.campaign(r[1]); if (c && c.states && c.states.length) parts.push(c.states.join(', ')); }
    if (r[4]) parts.push(r[4]);
    return parts.map(p => String(p).split(/\s*[;,]\s*/).filter(Boolean).join(', ')).join(' · ');
  }

  function hl(name, q) {
    const qt = toks(q).filter(t => t.length > 1 || toks(q).length === 1);
    let h = esc(name);
    if (!qt.length) return h;
    const re = new RegExp('\\b(' + qt.map(t => t.replace(/[^a-z0-9]/g, '')).filter(Boolean).join('|') + ')', 'ig');
    return h.replace(re, '<mark>$1</mark>');
  }

  function render(res, q) {
    items = []; sel = -1;
    if (!res) { list.hidden = true; list.innerHTML = ''; return; }
    if (!res.total) { list.innerHTML = '<div class="srch-empty">No matches</div>'; list.hidden = false; return; }
    const order = GROUPS.filter(([t]) => res.groups[t]).sort((a, b) => res.groups[b[0]].best - res.groups[a[0]].best);
    let html = '';
    for (const [t, label] of order) {
      const g = res.groups[t];
      html += `<div class="srch-g"><div class="srch-gh">${label}<span>${g.n > g.length ? g.length + ' of ' + g.n : g.n}</span></div>`;
      for (const [, row] of g) {
        const r = IX.rows[row], k = items.length;
        items.push(r);
        html += `<div class="srch-it" role="option" id="srch-o${k}" data-k="${k}"><span class="srch-n">${hl(r[2], q)}</span><span class="srch-h">${esc(hintFor(r))}</span></div>`;
      }
      html += '</div>';
    }
    list.innerHTML = html; list.hidden = false;
    move(0);
  }

  function move(k) {
    if (!items.length) return;
    sel = (k + items.length) % items.length;
    list.querySelectorAll('.srch-it.on').forEach(e => e.classList.remove('on'));
    const el = list.querySelector(`#srch-o${sel}`);
    if (el) { el.classList.add('on'); el.scrollIntoView({ block: 'nearest' }); inp.setAttribute('aria-activedescendant', el.id); }
  }

  async function openPerson(id, name) {
    try {
      const o = await CW.data.orgs();
      const P = o.persons || [];
      let idx = P.findIndex(p => p[0] === name);
      if (idx < 0) { const nn = norm(name); idx = P.findIndex(p => norm(p[0]) === nn); }
      if (idx >= 0) return CW.openDetail('person', 'P' + idx);
    } catch (e) { /* fall through */ }
    // fallback: the person's own record page (x/person shard), else a bare drawer
    if (/^P[0-9a-f]{10}$/.test(id)) return CW.openDetail('person', id);
    const sh = ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
    let d = null; try { d = (await (await fetch(`x/person/${sh}.json`)).json())[id]; } catch (e) { d = null; }
    if (!d) return;
    const cmd = (d.cmd || []).map(c => `<li>${esc(c[3] || '')} ${esc(c[1])} <small>${esc(CW.util.range(c[4] || '', c[5] || ''))}</small> ${CW.util.cite(c[6] || '')}</li>`).join('');
    CW.ui.drawer.open(`<h2>${esc(d.n)}</h2><p>${esc([d.sd ? (CW.util.sideText ? CW.util.sideText(d.sd) : d.sd) : '', d.f].filter(Boolean).join(' · '))}</p><ul>${cmd}</ul><p>${CW.util.cite(d.src || '')}</p>`, { title: d.n });
  }

  function choose(r) {
    if (!r) return;
    close(true);
    const [t, id, name] = r;
    if (t === 'u') CW.openDetail('unit', id);
    else if (t === 'e') CW.openDetail('event', id);
    else if (t === 'c') CW.openDetail('campaign', id);
    else if (t === 'p') openPerson(id, name);
    else if (t === 'o') CW.openDetail('gov', id);
    else if (t === 'l') {
      const l = CW.data.loc(id);
      if (CW.currentTab() !== 'map') CW.showTab('map');
      if (l && l.lat != null) setTimeout(() => { CW.map.focus(`${l.lon},${l.lat},6`); }, 30);
    }
  }

  function close(blur) { list.hidden = true; if (blur) { inp.value = ''; inp.blur(); } }

  function run() {
    const q = inp.value;
    if (!norm(q)) return render(null);
    if (!IX) { list.innerHTML = '<div class="srch-empty">Loading index…</div>'; list.hidden = false; load().then(run, () => { list.innerHTML = '<div class="srch-empty">Search index failed to load</div>'; }); return; }
    render(search(q), q);
  }

  function mount() {
    box = document.createElement('div');
    box.className = 'srch';
    box.innerHTML = `<input type="search" class="srch-i" placeholder="Search  ( / )" title="Search units, events, campaigns, people, governments, places" aria-label="Search" role="combobox" aria-expanded="false" aria-controls="srch-l" autocomplete="off" spellcheck="false"><div class="srch-l" id="srch-l" role="listbox" hidden></div>`;
    CW.ui.add('tabs-end', box, { order: -10, id: 'cw-search' });
    window.addEventListener('hashchange', () => close(true));
    inp = box.querySelector('input'); list = box.querySelector('.srch-l');
    inp.addEventListener('focus', () => { load().catch(() => {}); if (inp.value) run(); });
    inp.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => requestAnimationFrame(run), 80); });
    inp.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(sel + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(sel - 1); }
      else if (e.key === 'Enter') { e.preventDefault(); if (list.hidden) run(); else choose(items[sel]); }
      else if (e.key === 'Escape') { e.preventDefault(); if (!list.hidden && inp.value) { inp.value = ''; render(null); } else close(true); }
      e.stopPropagation();   // keep map shortcuts (space, arrows) from firing
    });
    list.addEventListener('mousedown', e => { const it = e.target.closest('.srch-it'); if (it) { e.preventDefault(); choose(items[+it.dataset.k]); } });
    list.addEventListener('mousemove', e => { const it = e.target.closest('.srch-it'); if (it && +it.dataset.k !== sel) move(+it.dataset.k); });
    // the list is position:fixed so the scrolling tab row cannot clip it; place it under the input when it opens
    const place = () => { const r = inp.getBoundingClientRect(); list.style.top = Math.round(r.bottom + 4) + 'px'; if (innerWidth < 600) { list.style.left = '8px'; list.style.right = '8px'; list.style.width = 'auto'; } else { list.style.left = 'auto'; list.style.width = ''; list.style.right = Math.max(8, Math.round(innerWidth - r.right)) + 'px'; } };
    new MutationObserver(() => { inp.setAttribute('aria-expanded', String(!list.hidden)); if (!list.hidden) place(); }).observe(list, { attributes: true, attributeFilter: ['hidden'] });
    addEventListener('resize', () => { if (!list.hidden) place(); }); addEventListener('scroll', () => { if (!list.hidden) place(); }, { passive: true });
    document.addEventListener('mousedown', e => { if (!box.contains(e.target)) list.hidden = true; });
    document.addEventListener('keydown', e => {
      const tgt = e.target, typing = tgt && (tgt.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(tgt.tagName));
      if ((e.key === 'k' || e.key === 'K') && (e.metaKey || e.ctrlKey)) { e.preventDefault(); inp.focus(); inp.select(); }
      else if (e.key === '/' && !typing && !e.metaKey && !e.ctrlKey && !e.altKey) { e.preventDefault(); inp.focus(); inp.select(); }
    }, true);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();

  // exposed for benchmarking / other modules
  CW.search = { load, query: q => search(q), norm, open: choose };
  if (CW.onReady) CW.onReady(() => { const ric = window.requestIdleCallback || (f => setTimeout(f, 1500)); ric(() => load().catch(() => {}), { timeout: 4000 }); });
})();
