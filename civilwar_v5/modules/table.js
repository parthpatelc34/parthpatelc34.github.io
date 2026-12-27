/* CW.table: the shared table component (REDESIGN.md section 4).
   CW.table.mount(el, {id, columns, rows, filters, search, defaultSort, density, onRow, rowHref, empty, noun, url, loading, compact})
   column: {key, label, align:'num'|'text'|'date'|'badge', value:r=>sortable, render:r=>html, text:r=>plain (mobile meta),
            sort:true|false|fn(a,b), width:'120px'|'18%', priority:1..3, primary:true, title}
   filter: {key, id (select id, also the URL key), label, all:'All states', options:[[value,label,count]], test:(row,value)=>bool}
   search: {placeholder, text:r=>string}  (the input carries data-t=<id>, so the router keeps it in the URL as q / q-<id>)
   Sort is kept in a hidden <select id="sort"> so the router persists it as ?sort=-losses. */
(function () {
  'use strict';
  const CW = window.CW;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = n => (n == null || n === '' ? '' : Number(n).toLocaleString());
  const VIRT = 500, OVER = 30, CHUNK = 10, SIZES = [25, 50, 100, 250, 0];
  const RH = { comfortable: 44, compact: 32, mobile: 62 };
  const mqMobile = matchMedia('(max-width: 639px)');
  const mqNarrow = matchMedia('(max-width: 1023px)');
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  let DENS = 'comfortable';
  try { const d = localStorage.getItem('cw-density'); if (d === 'compact' || d === 'comfortable') DENS = d; } catch (e) {}
  const all = new Set();
  let seq = 0;

  const ICON = {
    up: '<svg class="cwt-ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M5 2 9 8H1z"/></svg>',
    down: '<svg class="cwt-ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M5 8 1 2h8z"/></svg>',
    both: '<svg class="cwt-ic cwt-ic-n" viewBox="0 0 10 10" aria-hidden="true"><path d="M5 0 8.5 4h-7zM5 10 1.5 6h7z"/></svg>',
    filter: '<svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M1 2h14l-5.5 6.5V14l-3-1.5V8.5z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    comf: '<svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 3h12M2 8h12M2 13h12" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>',
    comp: '<svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2h12M2 5.5h12M2 9h12M2 12.5h12" stroke="currentColor" stroke-width="1.4" fill="none"/></svg>'
  };

  function mount(el, o) {
    o = Object.assign({ columns: [], rows: [], filters: [], url: true, noun: ['row', 'rows'], empty: 'Nothing matches these filters.' }, o || {});
    /* thin data: drop filters with no options and sortable columns with no value in any row (never the primary column) */
    if (!o.loading && (o.rows || []).length) {
      o.filters = (o.filters || []).filter(f => !Array.isArray(f.options) || f.options.length);
      o.columns = o.columns.filter(c => c.primary || c.sort === false || c.keepEmpty || !c.value || o.rows.some(r => { const v = c.value(r); return v != null && v !== ''; }));
    }
    const id = o.id || 'cwt' + (++seq);
    const cols = o.columns.map((c, i) => Object.assign({ i, align: 'text', sort: true, priority: 1 }, c));
    cols.forEach(c => { if (!c.value) c.value = r => r[c.key]; if (!c.render) c.render = c.align === 'num' ? r => nf(c.value(r)) || '' : r => esc(c.value(r)); });
    const primary = cols.find(c => c.primary) || cols.find(c => c.align === 'text') || cols[0];
    const compact = !!o.compact;
    /* pagination: on by default for full tables (100 a page), opt-in for compact ones (pageSize:25). size 0 = show all */
    const paged = o.paged != null ? !!o.paged : !compact;
    let size0 = o.pageSize || (compact ? 25 : 100);
    try { const zs = localStorage.getItem('cw-psize-' + id), z = +zs; if (zs != null && zs !== '' && paged && !compact && SIZES.includes(z)) size0 = z; } catch (e) {}
    const st = { rows: o.rows || [], view: [], sort: [], q: '', fv: {}, loading: !!o.loading, active: -1, range: [-1, -1], mode: '', page: 1, size: paged ? size0 : 0 };
    const urlPg = paged && o.url && !compact;
    const keyCache = new Map();
    el.classList.add('cwt-host');
    el.innerHTML = '';
    const root = document.createElement('div');
    root.className = 'cwt' + (compact ? ' cwt-compact-only' : '');
    root.dataset.table = id;
    el.appendChild(root);

    /* toolbar */
    const fl = o.filters || [];
    const bar = document.createElement('div');
    bar.className = 'cwt-bar';
    if (o.bar !== false && (!compact || o.search)) {
      bar.innerHTML =
        (o.search ? `<label class="cwt-search"><span class="sr-only">Search</span><svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m10.5 10.5 4 4" stroke="currentColor" stroke-width="1.6"/></svg><input type="search" data-t="${esc(id)}" placeholder="${esc(o.search.placeholder || 'Search…')}" autocomplete="off" spellcheck="false"></label>` : '') +
        (fl.length ? `<button type="button" class="cwt-fbtn" aria-expanded="false">${ICON.filter}<span>Filters</span><b class="cwt-fn" hidden></b></button><div class="cwt-filters" role="group" aria-label="Filters">${fl.map(f => `<label class="cwt-chip" data-f="${esc(f.key)}"><span class="cwt-chip-l">${esc(f.label)}</span><select ${f.id ? `id="${esc(f.id)}"` : ''} data-f="${esc(f.key)}" aria-label="${esc(f.label)}"><option value="">${esc(f.all || 'All')}</option></select></label>`).join('')}</div>` : '') +
        /* count and density switch travel together: they stay on one line and wrap, if they must, as a group */
        `<span class="cwt-end"><span class="cwt-count" aria-live="polite"></span>` +
        (compact ? '' : `<span class="cwt-dens" role="group" aria-label="Row density"><button type="button" data-d="comfortable" title="Comfortable rows" aria-label="Comfortable rows">${ICON.comf}</button><button type="button" data-d="compact" title="Compact rows" aria-label="Compact rows">${ICON.comp}</button></span>`) + `</span>` +
        (o.url && !compact ? `<select class="cwt-sortsel" id="sort" hidden tabindex="-1" aria-hidden="true"><option value=""></option></select>` : '');
      root.appendChild(bar);
    }
    const desc = document.createElement('div');
    root.appendChild(desc);
    const wrap = document.createElement('div');
    wrap.className = 'cwt-wrap';
    wrap.tabIndex = 0;
    wrap.setAttribute('role', 'region');
    wrap.setAttribute('aria-label', o.label || (o.noun[1][0].toUpperCase() + o.noun[1].slice(1)));
    root.appendChild(wrap);
    const az = document.createElement('nav');
    az.className = 'cwt-az'; az.hidden = true; az.setAttribute('aria-label', 'Jump to letter');
    if (paged) root.insertBefore(az, wrap);
    const pgEl = document.createElement('nav');
    pgEl.className = 'cwt-pager'; pgEl.hidden = true; pgEl.setAttribute('aria-label', 'Pages');
    if (paged) root.appendChild(pgEl);
    /* hidden select keeps the page in the URL (router: <selectId>=value) */
    const pgSel = urlPg ? Object.assign(document.createElement('select'), { id: 'pg-' + id, hidden: true, tabIndex: -1, className: 'cwt-pgsel' }) : null;
    if (pgSel) { pgSel.setAttribute('aria-hidden', 'true'); root.appendChild(pgSel); }
    /* o.azBy(row) -> the string whose first letter files the row (e.g. a unit's state), independent of the sort */
    const AZB = o.azBy ? { value: o.azBy, by: true } : null;
    /* A–Z letter filter, kept in the hash as az-<id> (same mechanism as the page select) */
    const AZ = ['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
    const azSel = urlPg ? Object.assign(document.createElement('select'), { id: 'az-' + id, hidden: true, tabIndex: -1, className: 'cwt-pgsel', innerHTML: '<option value=""></option>' + AZ.map(L => `<option>${L}</option>`).join('') }) : null;
    if (azSel) { azSel.setAttribute('aria-hidden', 'true'); root.appendChild(azSel); }

    const $ = s => root.querySelector(s);
    const inp = $('.cwt-search input'), sortSel = $('.cwt-sortsel'), fbtn = $('.cwt-fbtn'), fbox = $('.cwt-filters');
    const sels = [...root.querySelectorAll('.cwt-filters select')];

    function setFilterOptions(key, options) {
      const f = fl.find(x => x.key === key); if (!f) return;
      f.options = options;
      const s = sels.find(x => x.dataset.f === key); if (!s) return;
      const v = s.value;
      s.innerHTML = `<option value="">${esc(f.all || 'All')}</option>` + options.map(([val, lab, n]) => `<option value="${esc(val)}">${esc(lab)}${n != null ? ` (${nf(n)})` : ''}</option>`).join('');
      s.value = v;
    }
    fl.forEach(f => f.options && setFilterOptions(f.key, f.options));
    if (sortSel) {
      sortSel.innerHTML = '<option value=""></option>' + cols.filter(c => c.sort).map(c => `<option value="${esc(c.key)}">${esc(c.key)}</option><option value="-${esc(c.key)}">-${esc(c.key)}</option>`).join('');
    }

    /* sorting */
    const parseSort = s => String(s || '').split(',').filter(Boolean).map(t => { const d = t[0] === '-' ? -1 : 1, k = t.replace(/^-/, ''); return cols.find(c => c.key === k && c.sort) ? { k, d } : null; }).filter(Boolean);
    const sortStr = () => st.sort.map(s => (s.d < 0 ? '-' : '') + s.k).join(',');
    const defSort = parseSort(o.defaultSort);
    st.sort = defSort.slice();
    function keysFor(c) {
      let k = keyCache.get(c.key);
      if (k && k.n === st.rows) return k.a;
      const a = new Array(st.rows.length);
      for (let i = 0; i < st.rows.length; i++) {
        let v = c.value(st.rows[i]);
        if (v == null || v === '' || (typeof v === 'number' && isNaN(v))) v = null;
        else if (typeof v !== 'number') v = String(v).toLowerCase();
        a[i] = v;
      }
      keyCache.set(c.key, { n: st.rows, a });
      return a;
    }
    function applySort(idx) {
      if (!st.sort.length) return idx;
      const specs = st.sort.map(s => { const c = cols.find(x => x.key === s.k); return { c, d: s.d, k: typeof c.sort === 'function' ? null : keysFor(c) }; });
      const rows = st.rows;
      return idx.sort((a, b) => {
        for (const s of specs) {
          let r;
          if (!s.k) r = s.c.sort(rows[a], rows[b]) * s.d;
          else {
            const x = s.k[a], y = s.k[b];
            if (x === y) r = 0;
            else if (x === null) return 1; /* empty values always last */
            else if (y === null) return -1;
            else r = (x < y ? -1 : 1) * s.d;
          }
          if (r) return r;
        }
        return a - b;
      });
    }
    function setSort(s, fromUrl) {
      st.sort = s; st.page = 1;
      if (sortSel && !fromUrl) {
        const v = sortStr() === defSortStr ? '' : sortStr();
        if (v && ![...sortSel.options].some(op => op.value === v)) sortSel.add(new Option(v, v));
        if (sortSel.value !== v) { sortSel.value = v; sortSel.dispatchEvent(new Event('change', { bubbles: true })); }
      }
      compute(); paint(true);
    }
    const defSortStr = defSort.map(s => (s.d < 0 ? '-' : '') + s.k).join(',');
    if (sortSel) sortSel.addEventListener('change', ev => {
      if (ev.isTrusted === false && sortSel.value === (sortStr() === defSortStr ? '' : sortStr())) return;
      const s = parseSort(sortSel.value); st.sort = s.length ? s : defSort.slice(); st.page = 1; compute(); paint(true);
    });

    /* filtering */
    let tq = 0;
    function textOf(r) { if (r._cwts == null) r._cwts = (o.search && o.search.text ? o.search.text(r) : cols.map(c => c.value(r)).join(' ')).toLowerCase(); return r._cwts; }
    if (inp) inp.addEventListener('input', () => { clearTimeout(tq); tq = setTimeout(() => { const q = inp.value.trim().toLowerCase(); if (q !== st.q) st.page = 1; st.q = q; compute(); paint(true); }, 120); });
    if (inp) inp.addEventListener('keydown', ev => { if (ev.key === 'ArrowDown' && st.view.length) { ev.preventDefault(); wrap.focus(); setActive(0); } });
    sels.forEach(s => s.addEventListener('change', () => { if ((st.fv[s.dataset.f] || '') !== s.value) st.page = 1; st.fv[s.dataset.f] = s.value; s.closest('.cwt-chip').classList.toggle('is-on', !!s.value); compute(); paint(true); }));
    if (fbtn) {
      fbtn.addEventListener('click', ev => { ev.stopPropagation(); const on = !root.classList.contains('cwt-fopen'); root.classList.toggle('cwt-fopen', on); fbtn.setAttribute('aria-expanded', on); if (on) { const f = fbox.querySelector('select'); f && f.focus(); } });
      document.addEventListener('click', ev => { if (root.classList.contains('cwt-fopen') && !fbox.contains(ev.target)) { root.classList.remove('cwt-fopen'); fbtn.setAttribute('aria-expanded', 'false'); } });
      fbox.addEventListener('keydown', ev => { if (ev.key === 'Escape') { root.classList.remove('cwt-fopen'); fbtn.setAttribute('aria-expanded', 'false'); fbtn.focus(); } });
    }
    function activeFilters() { return fl.filter(f => st.fv[f.key]); }
    function clearAll() {
      if (inp && inp.value) { inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles: true })); }
      sels.forEach(s => { if (s.value) { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      st.q = ''; st.fv = {}; st.page = 1; compute(); paint(true);
    }
    function setLetter(L) { st.letter = L || ''; st.page = 1; compute(); paint(true); }
    function compute() {
      const qs = st.q.split(/\s+/).filter(Boolean), af = activeFilters(), rows = st.rows;
      let idx = [];
      for (let i = 0; i < rows.length; i++) {
        const r = rows[i];
        if (qs.length) { const s = textOf(r); let ok = true; for (const q of qs) if (!s.includes(q)) { ok = false; break; } if (!ok) continue; }
        let ok = true;
        for (const f of af) if (!(f.test ? f.test(r, st.fv[f.key]) : String(r[f.key]) === st.fv[f.key])) { ok = false; break; }
        if (ok) idx.push(i);
      }
      const ac = paged && !compact ? (AZB || alphaCol()) : null;
      st.have = {}; st.preN = idx.length;
      if (ac) {
        for (const i of idx) st.have[letterOf(ac.value(rows[i]))] = 1;
        if (st.letter) idx = idx.filter(i => letterOf(ac.value(rows[i])) === st.letter);
      }
      st.view = applySort(idx);
      st.active = -1;
    }

    /* rendering */
    const mode = () => (compact ? 'compact' : mqMobile.matches ? 'mobile' : DENS);
    const vis = () => cols.filter(c => !(c.priority >= 3 && mqNarrow.matches && !compact) && !c.hidden && !drop.has(c.key));
    /* keep the primary (name) column readable: when the other columns' content widths leave it less than
       ~30% of the table, drop the lowest-priority columns (3, then 2, from the right) instead of crushing it */
    let drop = new Set();
    function fit() {
      const before = [...drop].join();
      drop = new Set();
      const W = wrap.clientWidth;
      if (compact || mode() === 'mobile' || !W) return before !== '';
      if (!mins && st.rows.length) calcMins();
      const want = c => { const m = (mins && mins.get(c.key)) || 0, w = parseFloat(c.width) || 0; return Math.max(m, /%$/.test(c.width || '') ? W * w / 100 : w); };
      const cand = cols.filter(c => c !== primary && !c.hidden && !(c.priority >= 3 && mqNarrow.matches));
      const need = Math.min(340, W * 0.3);
      let tot = cand.reduce((a, c) => a + want(c), 0);
      for (const p of [3, 2]) for (const c of cand.slice().reverse()) {
        if (tot + need <= W) break;
        if (c.priority === p) { drop.add(c.key); tot -= want(c); }
      }
      return [...drop].join() !== before;
    }
    function head() {
      return `<thead><tr>${vis().map(c => {
        const s = st.sort.find(x => x.k === c.key), n = st.sort.length > 1 && s ? `<sup>${st.sort.indexOf(s) + 1}</sup>` : '';
        const as = s ? (s.d > 0 ? 'ascending' : 'descending') : 'none';
        return `<th scope="col" class="cwt-${c.align}" ${c.sort ? `aria-sort="${as}"` : ''}>${c.sort ? `<button type="button" class="cwt-sort" data-k="${esc(c.key)}" title="${esc(c.title || 'Sort by ' + c.label)} (shift-click to add a second sort)"><span>${esc(c.label)}</span>${s ? (s.d > 0 ? ICON.up : ICON.down) : ICON.both}${n}</button>` : `<span${c.title ? ` title="${esc(c.title)}"` : ''}>${esc(c.label)}</span>`}</th>`;
      }).join('')}</tr></thead>`;
    }
    /* content-aware minimum widths: short enum values and date ranges never truncate; the primary column absorbs the rest */
    let mins = null;
    const measurer = (() => { let cx; return (txt, font) => { cx = cx || document.createElement('canvas').getContext('2d'); cx.font = font; return cx.measureText(txt).width; }; })();
    function calcMins() {
      const cs = getComputedStyle(document.documentElement), v = n => cs.getPropertyValue(n).trim();
      const px = n => parseFloat(v(n)) * (/rem$/.test(v(n)) ? parseFloat(cs.fontSize) : 1) || 14;
      const F = { date: `500 ${px('--fs-sm')}px ${v('--ff-ui')}`, num: `500 ${px('--fs-m')}px ${v('--ff-ui')}`, text: `400 ${px('--fs-m')}px ${v('--ff-text')}`, badge: `600 ${px('--fs-s')}px ${v('--ff-ui')}` };
      const tmp = document.createElement('div'), plain = h => { tmp.innerHTML = h; return tmp.textContent; };
      const rows = st.rows.length > 20000 ? st.rows.slice(0, 20000) : st.rows;
      mins = new Map();
      cols.forEach(c => {
        if (c === primary || c.hidden) return;
        /* cheap pass: keep the longest few rendered strings, then measure only those */
        const top = []; let dot = false;
        for (const r of rows) {
          const h = c.render(r); if (h == null || h === '') continue;
          const hs = String(h), len = hs.replace(/<[^>]*>/g, '').length; if (len > 48) continue;
          if (top.length < 6 || len > top[top.length - 1][0]) { top.push([len, hs]); top.sort((x, y) => y[0] - x[0]); if (top.length > 6) top.pop(); }
          if (!dot && hs.includes('cwt-k')) dot = true;
        }
        const f = F[c.align] || F.text;
        const w = Math.max(0, ...top.map(([, h]) => measurer(plain(h), f)));
        /* header labels are small caps: never let a sortable heading truncate on wide screens */
        const hw = mqNarrow.matches || !c.label ? 0 : Math.ceil(measurer(String(c.label).toUpperCase(), `600 ${px('--fs-s')}px ${v('--ff-ui')}`) * 0.84 + String(c.label).length * 0.6 + 22 + (c.sort ? 14 : 0));
        if (w || hw) mins.set(c.key, Math.max(hw, Math.min(300, Math.ceil(w + 24 + (dot ? 14 : 0)))));
      });
    }
    function colgroup() {
      if (!mins && st.rows.length) calcMins();
      return `<colgroup>${vis().map(c => { const m = mins && mins.get(c.key); const w = c === primary ? '' : m ? (c.width ? `max(${c.width},${m}px)` : `${m}px`) : c.width; return `<col${w ? ` style="width:${w}"` : ''}>`; }).join('')}</colgroup>`;
    }
    function rowHtml(vi) {
      const r = st.rows[st.view[vi]], v = vis();
      return `<tr data-vi="${vi}"${vi === st.active ? ' class="is-active"' : ''}>${v.map(c => `<td class="cwt-${c.align}${c === primary ? ' cwt-pri' : ''}" data-k="${esc(c.key)}">${c.render(r) ?? ''}</td>`).join('')}</tr>`;
    }
    function liHtml(vi) {
      const r = st.rows[st.view[vi]];
      const meta = cols.filter(c => c !== primary && c.priority <= 2 && !c.hidden).map(c => { const t = c.text ? c.text(r) : c.render(r); return t === '' || t == null ? '' : `<span class="cwt-m-${c.align}" data-k="${esc(c.key)}">${t}</span>`; }).filter(Boolean).join('<i>·</i>');
      return `<tr data-vi="${vi}" class="cwt-li${vi === st.active ? ' is-active' : ''}"><td><div class="cwt-l1">${primary.render(r)}</div><div class="cwt-l2">${meta}</div></td></tr>`;
    }
    let table, tbody, thead;
    function shell() {
      fit();
      const m = mode();
      st.mode = m;
      root.dataset.mode = m;
      if (st.loading) {
        wrap.innerHTML = `<table class="cwt-t">${colgroup()}${m === 'mobile' ? '' : head()}<tbody>${Array.from({ length: 5 }, () => `<tr class="cwt-skel">${(m === 'mobile' ? [1] : vis()).map(() => '<td><span></span></td>').join('')}</tr>`).join('')}</tbody></table>`;
        table = tbody = null; return;
      }
      wrap.innerHTML = `<table class="cwt-t">${m === 'mobile' ? '' : colgroup() + head()}<tbody></tbody></table>`;
      table = wrap.firstChild; tbody = table.querySelector('tbody'); thead = table.querySelector('thead');
    }
    function count() {
      const c = $('.cwt-count'); if (!c) return;
      if (st.loading) { c.textContent = 'Loading…'; return; }
      const n = st.view.length, t = st.rows.length, af = activeFilters().length + (st.q ? 1 : 0), noun = (t === 1 ? o.noun[0] : o.noun[1]);
      const [a, b] = pageSpan(), part = st.size && n > st.size ? `${nf(a + 1)}–${nf(b)} of ` : '';
      c.innerHTML = (n === t ? `${part}<b>${nf(t)}</b> ${esc(noun)}` : `${part}<b>${nf(n)}</b>${part ? '' : ` of ${nf(t)}`} ${esc(n === 1 ? o.noun[0] : o.noun[1])}${part ? ` <span class="cwt-of">(of ${nf(t)})</span>` : ''}`) + (af ? ` <i>·</i> ${af} filter${af > 1 ? 's' : ''} <i>·</i> <button type="button" class="cwt-clear">Clear</button>` : '');
      const fn = $('.cwt-fn'); if (fn) { const k = activeFilters().length; fn.hidden = !k; fn.textContent = k; }
    }
    function rowH() { return RH[st.mode] || 44; }
    function paint(reset) {
      if (!root.isConnected) return;
      if (reset || mode() !== st.mode || !tbody) shell();
      count();
      if (!tbody) return;
      st.range = [-1, -1];
      if (!st.view.length) {
        /* no rows: no pager or A–Z strip left over from the previous result */
        if (paged) { pgEl.hidden = true; az.hidden = true; }
        tbody.innerHTML = `<tr class="cwt-empty"><td colspan="${st.mode === 'mobile' ? 1 : vis().length}"><p>${esc(st.rows.length ? o.empty : (o.emptyAll || 'No records.'))}</p>${st.rows.length && (st.q || activeFilters().length) ? '<button type="button" class="cwt-clear btn">Clear filters</button>' : ''}</td></tr>`;
        return;
      }
      pager();
      root.classList.toggle('cwt-virtual', !st.size && st.view.length > VIRT);
      if (st.size || st.view.length <= VIRT) {
        const f = st.mode === 'mobile' ? liHtml : rowHtml; let h = '';
        const [a, b] = pageSpan();
        for (let i = a; i < b; i++) h += f(i);
        tbody.innerHTML = h; st.range = [a, b];
        if (o.onPaint) o.onPaint(tbody);
      } else windowRows(true);
    }
    /* ---- pagination ---- */
    const pages = () => st.size ? Math.max(1, Math.ceil(st.view.length / st.size)) : 1;
    function pageSpan() {
      if (!st.size) return [0, st.view.length];
      st.page = Math.max(1, Math.min(pages(), st.page || 1));
      const a = (st.page - 1) * st.size; return [a, Math.min(st.view.length, a + st.size)];
    }
    const alphaCol = () => { const k = st.sort[0]; if (!k || st.sort.length > 1) return null; const c = cols.find(x => x.key === k.k); return c && (c.alpha || (o.alpha ? o.alpha === c.key : c === primary && c.align === 'text')) ? c : null; };
    const letterOf = v => { const ch = String(v == null ? '' : v).replace(/^[^A-Za-z0-9]+/, '').charAt(0).toUpperCase(); return /[A-Z]/.test(ch) ? ch : '#'; };
    function pager() {
      if (!paged) return;
      const n = st.view.length, P = pages();
      if (pgSel) { const want = st.page > 1 ? String(st.page) : ''; if (pgSel.options.length !== P) pgSel.innerHTML = '<option value=""></option>' + Array.from({ length: P - 1 }, (_, i) => `<option>${i + 2}</option>`).join(''); pgSel.value = want; }
      pgEl.hidden = !n || (P === 1 && (compact || (st.size !== 0 && n <= 25)));
      if (!pgEl.hidden) pgEl.innerHTML = CW.table.pagerHtml({ page: st.page, pages: P, total: n, size: st.size, sizes: compact ? null : SIZES, noun: o.noun });
      /* A–Z jump on name sorts */
      const ac = !compact && (st.letter || (st.preN || n) > (st.size || 1e9)) ? (AZB || alphaCol()) : null;
      az.hidden = !ac;
      if (o.azHint) azHint(az, ac && ac.by ? o.azHint : '');
      if (azSel) azSel.value = st.letter || '';
      if (ac) {
        const desc = !ac.by && st.sort[0].d < 0, cur = st.letter || '';
        az.innerHTML = `<span class="cwt-az-l">${ac.by && o.azLabel ? o.azLabel : 'Show'}</span><button type="button" data-l=""${!cur ? ' aria-current="true"' : ''} class="cwt-az-all">All</button>` + (desc ? AZ.slice().reverse() : AZ).map(L => L in st.have ? `<button type="button" data-l="${L}"${L === cur ? ' aria-current="true"' : ''} title="${L === '#' ? 'Numbers and other' : (ac.by && o.azTitle ? o.azTitle(L) : 'Only entries starting with ' + L)}">${L}</button>` : `<span class="cwt-az-off" aria-hidden="true">${L}</span>`).join('');
      }
    }
    function goPage(p, opts = {}) {
      const P = pages(); p = Math.max(1, Math.min(P, p));
      if (p === st.page && !opts.force) return;
      st.page = p; st.active = -1; paint(true);
      if (pgSel && !opts.fromUrl && CW.route && CW.route.set) CW.route.set({ [pgSel.id]: p > 1 ? p : null }, { push: true });
      if (!opts.keep) { const top = parseFloat(getComputedStyle(root).getPropertyValue('--cwt-top')) || 0, b = root.getBoundingClientRect(); if (compact) { if (b.top < 0) root.scrollIntoView({ block: 'start' }); } else if (b.top < top) scrollBy({ top: b.top - top - 8 }); }
    }
    function setSize(z) {
      st.size = z; st.page = 1;
      try { localStorage.setItem('cw-psize-' + id, String(z)); } catch (e) {}
      paint(true);
      if (pgSel && CW.route && CW.route.set) CW.route.set({ [pgSel.id]: null }, { push: false });
    }
    if (paged) {
      pgEl.addEventListener('click', ev => { const b = ev.target.closest('button[data-p]'); if (b && !b.disabled) goPage(+b.dataset.p); });
      pgEl.addEventListener('change', ev => { if (ev.target.matches('.cwt-psize')) setSize(+ev.target.value); });
      az.addEventListener('click', ev => {
        const b = ev.target.closest('button[data-l]'); if (!b) return;
        setLetter(b.dataset.l);
        if (azSel && CW.route && CW.route.set) CW.route.set({ [azSel.id]: st.letter || null, ['pg-' + id]: null }, { push: true });
        const nb = az.querySelector(`button[data-l="${st.letter}"]`); if (nb) nb.focus({ preventScroll: true });
      });
      if (azSel) azSel.addEventListener('change', () => { if ((azSel.value || '') !== (st.letter || '')) setLetter(azSel.value); });
    }
    if (pgSel) pgSel.addEventListener('change', () => { const p = +pgSel.value || 1; if (p !== st.page) goPage(p, { fromUrl: true, keep: true }); });
    function windowRows(force) {
      if (!tbody || st.size || st.view.length <= VIRT) return;
      const rh = rowH(), n = st.view.length;
      const r = tbody.getBoundingClientRect(), vh = innerHeight || 800;
      let first = Math.floor(Math.max(0, -r.top) / rh);
      if (!r.height && !force) return;
      first = Math.max(0, Math.floor((first - OVER) / CHUNK) * CHUNK);
      const last = Math.min(n, first + Math.ceil(vh / rh) + OVER * 2 + CHUNK);
      if (!force && first === st.range[0] && last === st.range[1]) return;
      st.range = [first, last];
      const f = st.mode === 'mobile' ? liHtml : rowHtml, span = st.mode === 'mobile' ? 1 : vis().length;
      let h = first ? `<tr class="cwt-pad" aria-hidden="true"><td colspan="${span}" style="height:${first * rh}px"></td></tr>` : '';
      for (let i = first; i < last; i++) h += f(i);
      if (last < n) h += `<tr class="cwt-pad" aria-hidden="true"><td colspan="${span}" style="height:${(n - last) * rh}px"></td></tr>`;
      tbody.innerHTML = h;
      if (o.onPaint) o.onPaint(tbody);
    }
    let rafS = 0;
    const hiddenView = () => { const v = root.closest('.view'); return v && !v.classList.contains('on'); };
    const onScroll = () => { if (rafS || st.size || st.view.length <= VIRT || hiddenView()) return; rafS = requestAnimationFrame(() => { rafS = 0; windowRows(false); }); };

    /* interaction */
    wrap.addEventListener('click', ev => {
      const sb = ev.target.closest('.cwt-sort');
      if (sb) {
        const k = sb.dataset.k, cur = st.sort.find(s => s.k === k), c = cols.find(x => x.key === k);
        const first = c.align === 'num' ? -1 : 1; /* numbers start descending, text and dates ascending */
        let next;
        if (ev.shiftKey && st.sort.length && st.sort[0].k !== k) {
          next = st.sort.filter(s => s.k !== k);
          if (!cur) next.push({ k, d: first }); else if (cur.d === first) next.push({ k, d: -first });
        } else if (!cur || st.sort.length > 1 && st.sort[0].k !== k) next = [{ k, d: first }];
        else if (cur.d === first) next = [{ k, d: -first }];
        else next = [];
        setSort(next.length ? next : []);
        const nb = wrap.querySelector(`.cwt-sort[data-k="${CSS.escape(k)}"]`); nb && nb.focus({ preventScroll: true });
        return;
      }
      if (ev.target.closest('.cwt-clear')) { clearAll(); return; }
      const da = ev.target.closest('a[href="#"]'), dtr = da && da.closest('tr[data-vi]');
      if (dtr) { ev.preventDefault(); openRow(+dtr.dataset.vi); return; }
      if (ev.target.closest('a,button,input,select,label')) return;
      const tr = ev.target.closest('tr[data-vi]'); if (!tr) return;
      if (getSelection && String(getSelection()).length > 2) return;
      openRow(+tr.dataset.vi);
    });
    root.addEventListener('click', ev => { if (ev.target.closest('.cwt-bar .cwt-clear')) clearAll(); });
    function openRow(vi) {
      const r = st.rows[st.view[vi]]; if (!r) return;
      if (o.onRow) o.onRow(r);
      else if (o.rowHref) location.hash = o.rowHref(r);
      else { const a = wrap.querySelector(`tr[data-vi="${vi}"] a`); a && a.click(); }
    }
    function setActive(vi) {
      vi = Math.max(0, Math.min(st.view.length - 1, vi));
      if (st.size) { const p = Math.floor(vi / st.size) + 1; if (p !== st.page) { goPage(p, { keep: true }); } }
      st.active = vi;
      wrap.querySelectorAll('tr.is-active').forEach(t => t.classList.remove('is-active'));
      const rh = rowH();
      let tr = wrap.querySelector(`tr[data-vi="${vi}"]`);
      if (!tr && tbody) { const top = tbody.getBoundingClientRect().top + scrollY + vi * rh; scrollTo({ top: top - innerHeight / 2, behavior: 'auto' }); windowRows(true); tr = wrap.querySelector(`tr[data-vi="${vi}"]`); }
      if (tr) {
        tr.classList.add('is-active');
        const b = tr.getBoundingClientRect(), top = parseFloat(getComputedStyle(root).getPropertyValue('--cwt-top')) || 100;
        if (b.top < top + rh) scrollBy({ top: b.top - top - rh, behavior: 'auto' });
        else if (b.bottom > innerHeight - 8) scrollBy({ top: b.bottom - innerHeight + 8, behavior: 'auto' });
      }
    }
    wrap.addEventListener('keydown', ev => {
      if (ev.target !== wrap) return;
      const k = ev.key;
      if (k === 'ArrowDown' || k === 'j') { ev.preventDefault(); setActive(st.active + 1); }
      else if (k === 'ArrowUp' || k === 'k') { ev.preventDefault(); if (st.active <= 0 && inp) { inp.focus(); st.active = -1; wrap.querySelectorAll('tr.is-active').forEach(t => t.classList.remove('is-active')); } else setActive(st.active - 1); }
      else if (k === 'Home') { ev.preventDefault(); setActive(0); }
      else if (k === 'End') { ev.preventDefault(); setActive(st.view.length - 1); }
      else if (k === 'PageDown') { ev.preventDefault(); setActive(st.active + Math.floor(innerHeight / rowH()) - 2); }
      else if (k === 'PageUp') { ev.preventDefault(); setActive(st.active - Math.floor(innerHeight / rowH()) + 2); }
      else if (k === 'Enter' && st.active >= 0) { ev.preventDefault(); openRow(st.active); }
    });
    root.querySelectorAll('.cwt-dens button').forEach(b => b.addEventListener('click', () => setDensity(b.dataset.d)));
    /* a cell clipped with an ellipsis shows its full text on hover */
    wrap.addEventListener('mouseover', ev => { const td = ev.target.closest && ev.target.closest('td'); if (td && !td.title && td.scrollWidth > td.clientWidth + 1) td.title = td.textContent.trim(); });

    const api = {
      id, el: root,
      setRows(rows) { st.rows = rows || []; st.loading = false; keyCache.clear(); mins = null; compute(); paint(true); return api; },
      /* hide or show a column (e.g. one with no values on the current page); takes effect on the next paint */
      setHidden(key, on) { const c = cols.find(x => x.key === key); if (c && !!c.hidden !== !!on) { c.hidden = !!on; mins = null; } return api; },
      setLoading(on) { st.loading = !!on; paint(true); return api; },
      setFilterOptions(key, options) { setFilterOptions(key, options); return api; },
      setDescription(html) { desc.className = html ? 'cwt-desc meta' : ''; desc.innerHTML = html || ''; desc.title = desc.textContent; return api; },
      setSort(s) { setSort(parseSort(s)); return api; },
      refresh() { compute(); paint(true); return api; },
      relayout() { if (mode() !== st.mode || fit()) paint(true); else windowRows(true); return api; },
      get rows() { return st.rows; }, get view() { return st.view.map(i => st.rows[i]); },
      get state() { return { q: st.q, filters: Object.assign({}, st.fv), sort: sortStr(), density: mode(), count: st.view.length, total: st.rows.length, page: st.page, pages: pages(), pageSize: st.size }; },
      page(p) { goPage(p, { keep: true }); return api; },
      clear: clearAll,
      destroy() { all.delete(api); root.remove(); },
      _scroll: onScroll, _dens() { if (!compact) paint(true); }
    };
    if (o.description) api.setDescription(o.description);
    all.add(api);
    root.querySelectorAll('.cwt-dens button').forEach(b => b.setAttribute('aria-pressed', b.dataset.d === DENS));
    compute(); paint(true);
    return api;
  }

  function setDensity(d) {
    if (d !== 'compact' && d !== 'comfortable') return;
    DENS = d;
    try { localStorage.setItem('cw-density', d); } catch (e) {}
    document.documentElement.dataset.density = d;
    document.querySelectorAll('.cwt-dens button').forEach(b => b.setAttribute('aria-pressed', b.dataset.d === d));
    all.forEach(t => t._dens());
  }
  document.documentElement.dataset.density = DENS;
  addEventListener('scroll', () => all.forEach(t => t._scroll()), { passive: true });
  let rz = 0;
  const relayout = () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(() => all.forEach(t => t.relayout())); };
  addEventListener('resize', relayout, { passive: true });
  mqMobile.addEventListener && mqMobile.addEventListener('change', relayout);
  mqNarrow.addEventListener && mqNarrow.addEventListener('change', relayout);
  if (CW && CW.on) { CW.on('tab', relayout); CW.on('route', relayout); }

  /* helpers for callers */
  const counts = (rows, f, label) => { const m = new Map(); rows.forEach(r => { const k = f(r); if (k != null && k !== '') m.set(k, (m.get(k) || 0) + 1); }); return [...m].sort((a, b) => b[1] - a[1]).map(([k, n]) => [k, label ? label(k) : k, n]); };

  /* pager markup, shared with the data browser: {page, pages, total, size, sizes, noun, offset} */
  function pagerHtml(p) {
    const P = p.pages, c = p.page, z = p.size, n = p.total;
    const a = z ? (c - 1) * z + 1 : 1, b = z ? Math.min(n, c * z) : n;
    const nums = [];
    /* always the same number of slots (9 once there are more than 9 pages: first, gap, five pages, gap, last),
       so paging never changes the control's width and Prev/Next stay put */
    const win = new Set([1, P]);
    if (P <= 9) for (let x = 2; x < P; x++) win.add(x);
    else if (c <= 5) for (let x = 2; x <= 7; x++) win.add(x);
    else if (c >= P - 4) for (let x = P - 6; x < P; x++) win.add(x);
    else for (let x = c - 2; x <= c + 2; x++) win.add(x);
    let last = 0;
    [...win].filter(x => x >= 1 && x <= P).sort((x, y) => x - y).forEach(x => { if (x - last > 1) nums.push('<span class="cwt-pg-gap" aria-hidden="true">…</span>'); nums.push(`<button type="button" class="cwt-pg-n" data-p="${x}"${x === c ? ' aria-current="page"' : ''} aria-label="Page ${x}">${nf(x)}</button>`); last = x; });
    const B = (pg, lab, txt, dis) => `<button type="button" class="cwt-pg-b" data-p="${pg}" aria-label="${lab}" title="${lab}"${dis ? ' disabled' : ''}>${txt}</button>`;
    const noun = p.noun ? ' ' + esc(n === 1 ? p.noun[0] : p.noun[1]) : '';
    return `<span class="cwt-pg-info" aria-live="polite">Showing <b>${nf(a)}–${nf(b)}</b> of ${nf(n)}${noun}</span>` +
      (P > 1 ? `<span class="cwt-pg-ctl">${B(1, 'First page', '«', c === 1)}${B(c - 1, 'Previous page', '‹<span class="cwt-pg-t"> Prev</span>', c === 1)}<span class="cwt-pg-nums">${nums.join('')}</span><span class="cwt-pg-of">Page ${nf(c)} of ${nf(P)}</span>${B(c + 1, 'Next page', '<span class="cwt-pg-t">Next </span>›', c === P)}${B(P, 'Last page', '»', c === P)}</span>` : '') +
      (p.sizes ? `<label class="cwt-pg-size"><span>Per page</span><select class="cwt-psize" aria-label="Rows per page">${p.sizes.map(s => `<option value="${s}"${s === z ? ' selected' : ''}>${s ? s : 'All'}</option>`).join('')}</select></label>` : '');
  }

  /* readable labels for raw slugs: west_virginia → West Virginia, md:mississippi → Military Division of the Mississippi */
  const SMALL = new Set(['of', 'the', 'and', 'to', 'in', 'on', 'at', 'a']);
  const title = s => String(s).split(/\s+/).filter(Boolean).map((w, i) => i && SMALL.has(w) ? w : w === 'st' ? 'St.' : w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
  function label(s) { if (s == null || s === '') return ''; s = String(s); return /[A-Z]/.test(s) ? s.replace(/_/g, ' ') : title(s.replace(/_/g, ' ')); }
  let stSlugs = null;
  function theater(s) {
    if (s == null || s === '') return '';
    s = String(s).trim();
    if (/[A-Z]/.test(s)) return s.replace(/_/g, ' ');
    if (/^division[_ ]/.test(s)) return 'Division of the ' + title(s.slice(9).replace(/_/g, ' '));
    if (/^md:/.test(s)) return 'Military Division of the ' + title(s.slice(3).replace(/_/g, ' '));
    if (!stSlugs) { stSlugs = new Set(); const S = (CW.util && CW.util.states) || {}; Object.values(S).forEach(n => stSlugs.add(String(n).toLowerCase().replace(/\s+/g, '_'))); }
    const parts = s.split(/\s+/);
    if (parts.length > 1 && parts.every(p => stSlugs.has(p))) return parts.map(p => title(p.replace(/_/g, ' '))).join(' & ');
    return title(s.replace(/_/g, ' '));
  }
  if (CW.util) { CW.util.label = label; CW.util.theater = theater; }

  /* letter under which a unit is filed: its state name, or for stateless units (U.S. forces etc.) its service name, skipping leading numbers/companies */
  /* one-line note above an A–Z bar (kept outside the bar so it does not scroll away on phones) */
  function azHint(az, txt) {
    let h = az.previousElementSibling;
    if (!h || !h.classList.contains('cwt-az-hint')) { if (!txt) return; h = document.createElement('p'); h.className = 'cwt-az-hint'; az.before(h); }
    h.textContent = txt || ''; h.hidden = !txt || az.hidden;
  }
  function unitLetter(name, stateName) {
    const n = String(name || ''), s = String(stateName || '');
    if (s) return s;
    if (/\bU\.\s?S\.|United States/.test(n)) return 'U';
    if (/Veteran Reserve|Invalid Corps/i.test(n)) return 'V';
    if (/Corps d'Afrique/i.test(n)) return 'C';
    return n.replace(/^(?:(?:\d+(?:st|nd|rd|th|d)?|Battery [A-Z]|Company [A-Z]|\d+\w* (?:Company|Battalion|Regiment))[,\s]+)+/i, '');
  }
  CW.table = { mount, unitLetter, azHint, setDensity, get density() { return DENS; }, counts, all: () => [...all], pagerHtml };
  if (CW._tq) CW._tq.splice(0).forEach(f => { try { f(CW.table); } catch (e) { console.error('table', e); } });
})();
