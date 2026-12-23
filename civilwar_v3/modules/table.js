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
  const VIRT = 500, OVER = 30, CHUNK = 10;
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
    const id = o.id || 'cwt' + (++seq);
    const cols = o.columns.map((c, i) => Object.assign({ i, align: 'text', sort: true, priority: 1 }, c));
    cols.forEach(c => { if (!c.value) c.value = r => r[c.key]; if (!c.render) c.render = c.align === 'num' ? r => nf(c.value(r)) || '' : r => esc(c.value(r)); });
    const primary = cols.find(c => c.primary) || cols.find(c => c.align === 'text') || cols[0];
    const compact = !!o.compact;
    const st = { rows: o.rows || [], view: [], sort: [], q: '', fv: {}, loading: !!o.loading, active: -1, range: [-1, -1], mode: '' };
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
    if (!compact || o.search) {
      bar.innerHTML =
        (o.search ? `<label class="cwt-search"><span class="sr-only">Search</span><svg class="cwt-ic" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m10.5 10.5 4 4" stroke="currentColor" stroke-width="1.6"/></svg><input type="search" data-t="${esc(id)}" placeholder="${esc(o.search.placeholder || 'Search…')}" autocomplete="off" spellcheck="false"></label>` : '') +
        (fl.length ? `<button type="button" class="cwt-fbtn" aria-expanded="false">${ICON.filter}<span>Filters</span><b class="cwt-fn" hidden></b></button><div class="cwt-filters" role="group" aria-label="Filters">${fl.map(f => `<label class="cwt-chip" data-f="${esc(f.key)}"><span class="cwt-chip-l">${esc(f.label)}</span><select ${f.id ? `id="${esc(f.id)}"` : ''} data-f="${esc(f.key)}" aria-label="${esc(f.label)}"><option value="">${esc(f.all || 'All')}</option></select></label>`).join('')}</div>` : '') +
        `<span class="cwt-count" aria-live="polite"></span>` +
        (compact ? '' : `<span class="cwt-dens" role="group" aria-label="Row density"><button type="button" data-d="comfortable" title="Comfortable rows" aria-label="Comfortable rows">${ICON.comf}</button><button type="button" data-d="compact" title="Compact rows" aria-label="Compact rows">${ICON.comp}</button></span>`) +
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
      st.sort = s;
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
      const s = parseSort(sortSel.value); st.sort = s.length ? s : defSort.slice(); compute(); paint(true);
    });

    /* filtering */
    let tq = 0;
    function textOf(r) { if (r._cwts == null) r._cwts = (o.search && o.search.text ? o.search.text(r) : cols.map(c => c.value(r)).join(' ')).toLowerCase(); return r._cwts; }
    if (inp) inp.addEventListener('input', () => { clearTimeout(tq); tq = setTimeout(() => { st.q = inp.value.trim().toLowerCase(); compute(); paint(true); }, 120); });
    if (inp) inp.addEventListener('keydown', ev => { if (ev.key === 'ArrowDown' && st.view.length) { ev.preventDefault(); wrap.focus(); setActive(0); } });
    sels.forEach(s => s.addEventListener('change', () => { st.fv[s.dataset.f] = s.value; s.closest('.cwt-chip').classList.toggle('is-on', !!s.value); compute(); paint(true); }));
    if (fbtn) {
      fbtn.addEventListener('click', ev => { ev.stopPropagation(); const on = !root.classList.contains('cwt-fopen'); root.classList.toggle('cwt-fopen', on); fbtn.setAttribute('aria-expanded', on); if (on) { const f = fbox.querySelector('select'); f && f.focus(); } });
      document.addEventListener('click', ev => { if (root.classList.contains('cwt-fopen') && !fbox.contains(ev.target)) { root.classList.remove('cwt-fopen'); fbtn.setAttribute('aria-expanded', 'false'); } });
      fbox.addEventListener('keydown', ev => { if (ev.key === 'Escape') { root.classList.remove('cwt-fopen'); fbtn.setAttribute('aria-expanded', 'false'); fbtn.focus(); } });
    }
    function activeFilters() { return fl.filter(f => st.fv[f.key]); }
    function clearAll() {
      if (inp && inp.value) { inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles: true })); }
      sels.forEach(s => { if (s.value) { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      st.q = ''; st.fv = {}; compute(); paint(true);
    }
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
      st.view = applySort(idx);
      st.active = -1;
    }

    /* rendering */
    const mode = () => (compact ? 'compact' : mqMobile.matches ? 'mobile' : DENS);
    const vis = () => cols.filter(c => !(c.priority >= 3 && mqNarrow.matches && !compact) && !c.hidden);
    function head() {
      return `<thead><tr>${vis().map(c => {
        const s = st.sort.find(x => x.k === c.key), n = st.sort.length > 1 && s ? `<sup>${st.sort.indexOf(s) + 1}</sup>` : '';
        const as = s ? (s.d > 0 ? 'ascending' : 'descending') : 'none';
        return `<th scope="col" class="cwt-${c.align}" ${c.sort ? `aria-sort="${as}"` : ''}>${c.sort ? `<button type="button" class="cwt-sort" data-k="${esc(c.key)}" title="${esc(c.title || 'Sort by ' + c.label)} (shift-click to add a second sort)"><span>${esc(c.label)}</span>${s ? (s.d > 0 ? ICON.up : ICON.down) : ICON.both}${n}</button>` : `<span>${esc(c.label)}</span>`}</th>`;
      }).join('')}</tr></thead>`;
    }
    function colgroup() { return `<colgroup>${vis().map(c => `<col${c.width ? ` style="width:${c.width}"` : ''}>`).join('')}</colgroup>`; }
    function rowHtml(vi) {
      const r = st.rows[st.view[vi]], v = vis();
      return `<tr data-vi="${vi}"${vi === st.active ? ' class="is-active"' : ''}>${v.map(c => `<td class="cwt-${c.align}${c === primary ? ' cwt-pri' : ''}">${c.render(r) ?? ''}</td>`).join('')}</tr>`;
    }
    function liHtml(vi) {
      const r = st.rows[st.view[vi]];
      const meta = cols.filter(c => c !== primary && c.priority <= 2 && !c.hidden).map(c => { const t = c.text ? c.text(r) : c.render(r); return t === '' || t == null ? '' : `<span class="cwt-m-${c.align}">${t}</span>`; }).filter(Boolean).join('<i>·</i>');
      return `<tr data-vi="${vi}" class="cwt-li${vi === st.active ? ' is-active' : ''}"><td><div class="cwt-l1">${primary.render(r)}</div><div class="cwt-l2">${meta}</div></td></tr>`;
    }
    let table, tbody, thead;
    function shell() {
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
      c.innerHTML = (n === t ? `<b>${nf(t)}</b> ${esc(noun)}` : `<b>${nf(n)}</b> of ${nf(t)} ${esc(noun)}`) + (af ? ` <i>·</i> ${af} filter${af > 1 ? 's' : ''} <i>·</i> <button type="button" class="cwt-clear">Clear</button>` : '');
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
        tbody.innerHTML = `<tr class="cwt-empty"><td colspan="${st.mode === 'mobile' ? 1 : vis().length}"><p>${esc(st.rows.length ? o.empty : (o.emptyAll || 'No records.'))}</p>${st.rows.length && (st.q || activeFilters().length) ? '<button type="button" class="cwt-clear btn">Clear filters</button>' : ''}</td></tr>`;
        return;
      }
      root.classList.toggle('cwt-virtual', st.view.length > VIRT);
      if (st.view.length <= VIRT) {
        const f = st.mode === 'mobile' ? liHtml : rowHtml; let h = '';
        for (let i = 0; i < st.view.length; i++) h += f(i);
        tbody.innerHTML = h; st.range = [0, st.view.length];
        if (o.onPaint) o.onPaint(tbody);
      } else windowRows(true);
    }
    function windowRows(force) {
      if (!tbody || st.view.length <= VIRT) return;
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
    const onScroll = () => { if (rafS || st.view.length <= VIRT || hiddenView()) return; rafS = requestAnimationFrame(() => { rafS = 0; windowRows(false); }); };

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
      vi = Math.max(0, Math.min(st.view.length - 1, vi)); st.active = vi;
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

    const api = {
      id, el: root,
      setRows(rows) { st.rows = rows || []; st.loading = false; keyCache.clear(); compute(); paint(true); return api; },
      setLoading(on) { st.loading = !!on; paint(true); return api; },
      setFilterOptions(key, options) { setFilterOptions(key, options); return api; },
      setDescription(html) { desc.className = html ? 'cwt-desc meta' : ''; desc.innerHTML = html || ''; desc.title = desc.textContent; return api; },
      setSort(s) { setSort(parseSort(s)); return api; },
      refresh() { compute(); paint(true); return api; },
      relayout() { if (mode() !== st.mode) paint(true); else windowRows(true); return api; },
      get rows() { return st.rows; }, get view() { return st.view.map(i => st.rows[i]); },
      get state() { return { q: st.q, filters: Object.assign({}, st.fv), sort: sortStr(), density: mode(), count: st.view.length, total: st.rows.length }; },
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

  CW.table = { mount, setDensity, get density() { return DENS; }, counts, all: () => [...all] };
  if (CW._tq) CW._tq.splice(0).forEach(f => { try { f(CW.table); } catch (e) { console.error('table', e); } });
})();
