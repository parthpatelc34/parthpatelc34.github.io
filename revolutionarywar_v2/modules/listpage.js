/* listpage.js: long lists inside detail pages are paged, 25 items a page, with the shared pager (CW.table.pagerHtml).
   Covers a unit's service entries (grouped by year), the units in an event, a person's commands, campaign events,
   and any other .dt-tl / .dt-list / .dt-chainlist list longer than one page. Lists that were cut with a
   "Show N more" <details> are unwrapped first so every item is reachable through the pages. */
(function () {
  'use strict';
  const CW = window.CW;
  const SIZE = 25;
  const LISTS = 'ol.dt-tl, ul.dt-list, ol.dt-chainlist';

  function unwrap(root) {
    root.querySelectorAll('ul > details.dt-moreitems, ol > details.dt-moreitems').forEach(d => {
      const s = d.querySelector(':scope > summary'); if (s) s.remove();
      d.replaceWith(...d.childNodes);
    });
  }

  function pager(items, after, groups) {
    const total = items.length, pages = Math.ceil(total / SIZE);
    const nav = document.createElement('nav');
    nav.className = 'cwt-pager dt-pager';
    nav.setAttribute('aria-label', 'Pages');
    let page = 1;
    const show = (p, scroll) => {
      page = Math.max(1, Math.min(pages, p));
      const a = (page - 1) * SIZE, b = a + SIZE;
      items.forEach((li, i) => li.classList.toggle('pg-off', i < a || i >= b));
      if (groups) groups.forEach(g => g.classList.toggle('pg-off', !g.querySelector('li:not(.pg-off)')));
      nav.innerHTML = CW.table.pagerHtml({ page, pages, total, size: SIZE, noun: ['entry', 'entries'] });
      if (scroll) {
        const first = items[a], host = first && (groups ? first.closest('.dt-year') : first.parentElement);
        if (host) { const r = host.getBoundingClientRect(); if (r.top < 80 || r.top > innerHeight - 80) host.scrollIntoView({ block: 'start' }); }
        const btn = nav.querySelector(`button[data-p="${page}"]`) || nav.querySelector('button:not(:disabled)'); if (btn) btn.focus({ preventScroll: true });
      }
    };
    nav.addEventListener('click', ev => { const b = ev.target.closest('button[data-p]'); if (b && !b.disabled) show(+b.dataset.p, true); });
    after.after(nav);
    show(1);
  }

  function process(root) {
    if (!root || !CW.table || !CW.table.pagerHtml) return;
    unwrap(root);
    /* service record: one list per year; page across the years */
    const seen = new Set();
    root.querySelectorAll('.dt-year').forEach(y => {
      const host = y.parentElement; if (!host || seen.has(host) || host.dataset.pgd) return;
      seen.add(host); host.dataset.pgd = '1';
      const groups = [...host.querySelectorAll(':scope > .dt-year')];
      const items = groups.flatMap(g => [...g.querySelectorAll('ol > li')]);
      groups.forEach(g => g.querySelectorAll('ol').forEach(o => { o.dataset.pgd = '1'; }));
      if (items.length > SIZE) pager(items, groups[groups.length - 1], groups);
    });
    root.querySelectorAll(LISTS).forEach(l => {
      if (l.dataset.pgd) return;
      l.dataset.pgd = '1';
      const items = [...l.children].filter(n => n.tagName === 'LI');
      if (items.length > SIZE) pager(items, l);
    });
  }

  const pend = new Set();
  let raf = 0;
  const flush = () => { raf = 0; pend.forEach(process); pend.clear(); };
  function watch(el) {
    if (!el) return;
    new MutationObserver(() => { pend.add(el); if (!raf) raf = requestAnimationFrame(flush); }).observe(el, { childList: true, subtree: true });
    process(el);
  }
  const start = () => { watch(document.getElementById('drawer')); watch(document.getElementById('panel')); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  CW.listPage = { process, size: SIZE };
})();
