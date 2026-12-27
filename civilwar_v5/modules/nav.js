/* nav.js: grouped top bar (Explore, Fighting, Armies, Government, Order of battle, Navy, Browse, Insights, About), sub-tab row,
   mobile menu sheet, "g then letter" shortcuts and per-route document titles.
   The flat #tabs buttons stay in the DOM (router and modules rely on them) but are hidden;
   this module drives them through CW.showTab. */
(() => {
  const CW = window.CW; if (!CW) return;
  const $ = s => document.querySelector(s);
  const GROUPS = [
    { id: 'explore', label: 'Explore', items: [{ v: 'map', label: 'Map', k: 'm' }, { v: 'timeline', label: 'Timeline', k: 't' }] },
    { id: 'fighting', label: 'Fighting', items: [{ v: 'events', label: 'Battles', k: 'b' }, { v: 'camps', label: 'Campaigns', k: 'c' }, { v: 'ops', label: 'Raids & expeditions', k: 'x' }, { v: 'moves', label: 'Movements', k: 'v' }] },
    { id: 'armies', label: 'Armies', items: [{ v: 'units', label: 'Units', k: 'r' }, { v: 'cmds', label: 'Commands', k: 'd' }, { v: 'people', label: 'Commanders', k: 'p' }] },
    { id: 'gov', label: 'Government', items: [{ v: 'govs', label: 'Governments & offices', k: 'g' }, { v: 'proceedings', label: 'Proceedings', k: 'e' }] },
    { id: 'oob', label: 'Order of battle', items: [{ v: 'oob', label: 'Order of battle', k: 'o' }] },
    { id: 'navy', label: 'Navy', items: [{ v: 'navy', label: 'Navy', k: 'n' }] },
    { id: 'browse', label: 'Browse', items: [{ v: 'browse', label: 'Browse all data', k: 'l' }] },
    { id: 'insights', label: 'Insights', items: [{ v: 'stats', label: 'Statistics', k: 's' }] },
    { id: 'about', label: 'About', items: [{ v: 'data', label: 'Data & method', k: 'a' }] }
  ];
  const ITEM = {}; GROUPS.forEach(g => g.items.forEach(it => { ITEM[it.v] = { ...it, g }; }));
  const TITLE = { home: '', map: 'Map', timeline: 'Timeline', events: 'Battles & engagements', camps: 'Campaigns', ops: 'Raids & expeditions', moves: 'Troop movements', units: 'Units', govs: 'Governments & offices', proceedings: 'Proceedings', oob: 'Order of battle', cmds: 'Commands', people: 'Commanders', navy: 'Navy', stats: 'Statistics', browse: 'Browse all data', data: 'Data & method' };
  const SITE = 'Civil War Compendium · Every army and navy, both sides, day by day';
  const SUFFIX = 'Civil War Compendium';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const exists = v => !!document.getElementById('v-' + v);
  const last = {}; // last-visited item per group
  try { Object.assign(last, JSON.parse(sessionStorage.getItem('cw.navLast') || '{}')); } catch (e) {}

  const top = $('#cw-top'), groupsEl = $('#cw-groups'), sub = $('#cw-sub'), menu = $('#cw-menu'), burger = $('#cw-burger');
  if (!top || !groupsEl) return;

  const groupTarget = g => { const l = last[g.id]; const it = g.items.find(x => x.v === l && exists(x.v)) || g.items.find(x => exists(x.v)); return it ? it.v : g.items[0].v; };
  const go = v => { closeMenu(); if (CW.currentTab() === v && !$('#drawer.on')) return; CW.showTab(v); };

  /* ---------- top group bar ---------- */
  groupsEl.setAttribute('role', 'menubar');
  groupsEl.innerHTML = GROUPS.map(g => `<a class="cw-g" role="menuitem" data-g="${g.id}" href="#${g.items[0].v}">${esc(g.label)}</a>`).join('');
  groupsEl.addEventListener('click', e => {
    const a = e.target.closest('a.cw-g'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault(); const g = GROUPS.find(x => x.id === a.dataset.g); go(groupTarget(g));
  });
  const roving = (el, sel) => el.addEventListener('keydown', e => {
    const list = [...el.querySelectorAll(sel)], i = list.indexOf(document.activeElement); if (i < 0) return;
    const d = { ArrowRight: 1, ArrowLeft: -1, Home: -1e9, End: 1e9 }[e.key]; if (d == null) return;
    e.preventDefault(); e.stopPropagation();
    const j = Math.abs(d) > 1 ? (d < 0 ? 0 : list.length - 1) : (i + d + list.length) % list.length; list[j].focus();
  });
  roving(groupsEl, 'a.cw-g');
  sub.addEventListener('click', e => { const a = e.target.closest('a[data-v]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); go(a.dataset.v); });
  roving(sub, 'a[data-v]');

  /* ---------- mobile menu sheet ---------- */
  const renderMenu = () => {
    menu.innerHTML = `<div class="cw-menu-in" role="dialog" aria-modal="true" aria-label="Sections">
      <div class="cw-menu-hd"><span class="cw-menu-t" aria-hidden="true">Sections</span><button type="button" class="cw-menu-x" aria-label="Close menu">${window.CWIcon ? CWIcon('close') : '×'}</button></div>
      <a class="cw-menu-home" href="#home" data-v="home">Home</a>
      ${GROUPS.map(g => { const its = g.items.filter(it => exists(it.v)); if (!its.length) return '';
        /* a one-item group (Order of battle, Navy, Browse…) needs no heading that repeats its only row */
        const one = its.length === 1 && g.items.length === 1;
        return `<div class="cw-menu-g${one ? ' cw-menu-one' : ''}">${one ? '' : `<div class="cw-menu-h">${esc(g.label)}</div>`}${its.map(it => `<a href="#${it.v}" data-v="${it.v}">${esc(one ? g.label : it.label)}</a>`).join('')}</div>`; }).join('')}
    </div>`;
    sync();
  };
  let menuOpen = false, menuReturn = null;
  function openMenu() {
    renderMenu(); menu.hidden = false; menuOpen = true; menuReturn = document.activeElement;
    burger.setAttribute('aria-expanded', 'true'); burger.setAttribute('aria-label', 'Close menu');
    document.body.classList.add('cw-menu-open');
    requestAnimationFrame(() => { menu.classList.add('on'); const a = menu.querySelector('a.on') || menu.querySelector('a'); a && a.focus({ preventScroll: true }); });
  }
  function closeMenu() {
    if (!menuOpen) return; menuOpen = false; menu.classList.remove('on');
    burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', 'Open menu');
    document.body.classList.remove('cw-menu-open');
    setTimeout(() => { if (!menuOpen) menu.hidden = true; }, 220);
    if (menuReturn && menu.contains(document.activeElement)) burger.focus({ preventScroll: true });
  }
  burger.addEventListener('click', () => menuOpen ? closeMenu() : openMenu());
  menu.addEventListener('click', e => {
    if (e.target === menu || e.target.closest('.cw-menu-x')) { closeMenu(); return; }
    const a = e.target.closest('a[data-v]'); if (!a) return; e.preventDefault(); go(a.dataset.v);
  });
  menu.addEventListener('keydown', e => {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeMenu(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      const list = [...menu.querySelectorAll('a')], i = list.indexOf(document.activeElement);
      e.preventDefault(); list[(i + (e.key === 'ArrowDown' ? 1 : -1) + list.length) % list.length].focus();
    }
    if (e.key === 'Tab') { const list = [...menu.querySelectorAll('a,button')]; if (!list.length) return;
      if (e.shiftKey && document.activeElement === list[0]) { e.preventDefault(); list[list.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === list[list.length - 1]) { e.preventDefault(); list[0].focus(); } }
  });
  matchMedia('(min-width: 768px)').addEventListener('change', e => { if (e.matches) closeMenu(); });

  /* ---------- active state ---------- */
  let subFor = null;
  function sync() {
    const v = CW.currentTab ? CW.currentTab() : 'map', it = ITEM[v], g = it && it.g;
    if (it) { last[g.id] = v; try { sessionStorage.setItem('cw.navLast', JSON.stringify(last)); } catch (e) {} }
    groupsEl.querySelectorAll('a.cw-g').forEach(a => {
      const on = !!g && a.dataset.g === g.id; a.classList.toggle('on', on);
      if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      const gg = GROUPS.find(x => x.id === a.dataset.g); a.href = '#' + groupTarget(gg);
    });
    const items = g ? g.items.filter(x => exists(x.v)) : [];
    if (items.length > 1) {
      if (subFor !== g.id) {
        sub.innerHTML = `<div class="cw-sub-in" role="tablist" aria-label="${esc(g.label)}">${items.map(x => `<a role="tab" data-v="${x.v}" href="#${x.v}">${esc(x.label)}</a>`).join('')}<span class="cw-sub-ind" aria-hidden="true"></span></div>`;
        subFor = g.id;
      }
      sub.hidden = false;
      sub.querySelectorAll('a[data-v]').forEach(a => { const on = a.dataset.v === v; a.classList.toggle('on', on); a.setAttribute('aria-selected', on ? 'true' : 'false'); a.tabIndex = on ? 0 : -1; });
      requestAnimationFrame(moveInd);
    } else { sub.hidden = true; subFor = null; }
    menu.querySelectorAll('a[data-v]').forEach(a => { const on = a.dataset.v === v; a.classList.toggle('on', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    document.body.dataset.group = g ? g.id : (v === 'home' ? 'home' : '');
    measure();
  }
  function moveInd() {
    const ind = sub.querySelector('.cw-sub-ind'), a = sub.querySelector('a.on'); if (!ind) return;
    if (!a) { ind.style.opacity = '0'; return; }
    ind.style.opacity = '1'; ind.style.width = a.offsetWidth + 'px'; ind.style.transform = `translateX(${a.offsetLeft}px)`;
    const row = ind.parentNode;
    if (row.scrollWidth > row.clientWidth && (a.offsetLeft < row.scrollLeft || a.offsetLeft + a.offsetWidth > row.scrollLeft + row.clientWidth)) row.scrollLeft = Math.max(0, a.offsetLeft - (row.clientWidth - a.offsetWidth) / 2);
    subFade();
  }
  function subFade() {
    const row = sub.querySelector('.cw-sub-in'); if (!row) return;
    const over = row.scrollWidth - row.clientWidth > 1;
    row.classList.toggle('fade-l', over && row.scrollLeft > 1);
    row.classList.toggle('fade-r', over && row.scrollLeft < row.scrollWidth - row.clientWidth - 1);
    if (!row._fade) { row._fade = 1; row.addEventListener('scroll', subFade, { passive: true }); }
  }

  /* header height drives sticky offsets (table heads, detail headers) */
  let lastH = 0;
  function measure() {
    const h = Math.round(top.getBoundingClientRect().height);
    if (h && h !== lastH) { lastH = h; document.documentElement.style.setProperty('--tabs-h', h + 'px'); document.documentElement.style.setProperty('--cw-top-h', h + 'px'); }
  }
  if ('ResizeObserver' in window) new ResizeObserver(() => { measure(); moveInd(); }).observe(top);

  /* ---------- titles ---------- */
  const DT = { unit: 'Unit', event: 'Event', gov: 'Government or office', proceeding: 'Proceeding', campaign: 'Campaign', camp: 'Campaign', loc: 'Place', person: 'Person', cmd: 'Command', vessel: 'Vessel', naval: 'Naval action', formation: 'Formation' };
  function title() {
    let t = TITLE[CW.currentTab()] ?? '';
    const cur = CW.route && CW.route.current ? CW.route.current() : null;
    if (cur && cur.detail) {
      const h = document.querySelector('#dbody h2, #panel h3, #panel h2');
      const name = h && h.textContent.trim();
      t = name ? name.slice(0, 80) : (DT[cur.detail.type] || 'Record');
    }
    document.title = t ? `${t} · ${SUFFIX}` : SITE;
  }
  let titleT = 0; const queueTitle = () => { clearTimeout(titleT); titleT = setTimeout(title, 60); };

  /* ---------- keyboard: g then a letter ---------- */
  let gArmed = 0;
  const typing = el => el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  document.addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || typing(e.target)) return;
    if (gArmed && performance.now() - gArmed < 1200) {
      const k = e.key.toLowerCase(); gArmed = 0;
      const it = k === 'h' ? { v: 'home' } : Object.values(ITEM).find(x => x.k === k);
      if (it && exists(it.v)) { e.preventDefault(); e.stopImmediatePropagation(); go(it.v); }
      return;
    }
    if (e.key === 'g' && !e.shiftKey) { gArmed = performance.now(); }
  }, true);

  /* registerTab adds tabs later (oob, stats): refresh links when #tabs changes */
  new MutationObserver(() => { subFor = null; sync(); if (menuOpen) renderMenu(); }).observe($('#tabs'), { childList: true });
  CW.on('tab', () => { sync(); queueTitle(); });
  CW.on('route', () => { sync(); queueTitle(); });
  addEventListener('hashchange', () => closeMenu());
  CW.on('detail', queueTitle); CW.on('detailclose', queueTitle); CW.on('pick', queueTitle);
  addEventListener('resize', () => requestAnimationFrame(moveInd), { passive: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { measure(); moveInd(); });
  /* compact search placeholder on narrow screens */
  const mqS = matchMedia('(max-width: 767px)');
  const ph = () => { const i = document.querySelector('.cw-top .srch-i'); if (!i) return; i.dataset.ph ??= i.placeholder; i.placeholder = mqS.matches ? 'Search' : i.dataset.ph; };
  mqS.addEventListener('change', ph); CW.onReady(ph); setTimeout(ph, 0); addEventListener('resize', () => { if (mqS.matches) ph(); }, { passive: true });
  sync(); title();
  CW.nav = { GROUPS, open: openMenu, close: closeMenu, sync };
})();
