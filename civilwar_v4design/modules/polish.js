/* polish: responsive layout, theme toggle, keyboard shortcuts, ARIA */
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const mq = matchMedia('(max-width: 760px)');
  const nav = $('#tabs'), main = $('main'), drawer = $('#drawer');

  /* ---------- skip link + landmarks ---------- */
  const skip = document.createElement('a');
  skip.className = 'pl-skip'; skip.href = '#'; skip.textContent = 'Skip to main content';
  skip.addEventListener('click', e => { e.preventDefault(); main.focus(); });
  document.body.prepend(skip);
  main.id = main.id || 'main'; main.tabIndex = -1;
  nav.setAttribute('aria-label', 'Sections');

  /* ---------- tabs: ARIA + roving tabindex + mobile menu ---------- */
  const menuBtn = document.createElement('button');
  menuBtn.className = 'pl-menu'; menuBtn.type = 'button';
  menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.setAttribute('aria-controls', 'pl-tablist');
  menuBtn.innerHTML = '<span class="pl-burger" aria-hidden="true"></span><span class="pl-cur">Map</span>';
  nav.prepend(menuBtn);
  // the tab buttons stay direct children of nav (app code inserts into it); the tablist role lives on nav
  nav.id = 'tabs'; nav.setAttribute('role', 'tablist'); nav.setAttribute('aria-orientation', 'horizontal');
  const slotEnd = nav.querySelector('.cw-slot'); if (slotEnd) slotEnd.setAttribute('role', 'presentation');
  const tabs = () => [...nav.querySelectorAll(':scope > button[data-v]')];
  const syncTabs = () => {
    const cur = (window.CW && CW.currentTab && CW.currentTab()) || 'map';
    tabs().forEach(b => {
      const v = b.dataset.v, sec = document.getElementById('v-' + v), on = v === cur;
      b.setAttribute('role', 'tab'); b.id = b.id || 'tab-' + v;
      b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1;
      if (sec) { b.setAttribute('aria-controls', sec.id); sec.setAttribute('role', 'tabpanel'); sec.setAttribute('aria-labelledby', b.id); }
      if (on) menuBtn.querySelector('.pl-cur').textContent = b.textContent;
    });
  };
  new MutationObserver(syncTabs).observe(nav, { childList: true });
  const setMenu = open => { nav.classList.toggle('pl-open', open); menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false'); };
  menuBtn.addEventListener('click', () => {
    const open = !nav.classList.contains('pl-open'); setMenu(open);
    if (open) (tabs().find(b => b.tabIndex === 0) || tabs()[0]).focus();
  });
  nav.addEventListener('click', e => { const b = e.target.closest('button[data-v]'); if (b && mq.matches) setMenu(false); });
  nav.addEventListener('keydown', e => {
    const b = e.target.closest('button[data-v]'); if (!b) return;
    const list = tabs(), i = list.indexOf(b), vert = mq.matches;
    const next = { ArrowRight: 1, ArrowLeft: -1, Home: -1e9, End: 1e9, ...(vert ? { ArrowDown: 1, ArrowUp: -1 } : {}) }[e.key];
    if (next == null) return;
    e.preventDefault(); e.stopPropagation();
    const j = Math.abs(next) > 1 ? (next < 0 ? 0 : list.length - 1) : (i + next + list.length) % list.length;
    list[j].focus(); list[j].click();
  });
  document.addEventListener('click', e => { if (nav.classList.contains('pl-open') && !nav.contains(e.target)) setMenu(false); });
  mq.addEventListener('change', () => setMenu(false));

  /* ---------- drawer / panel as dialogs ---------- */
  drawer.setAttribute('role', 'dialog'); drawer.setAttribute('aria-label', 'Record details'); drawer.setAttribute('aria-modal', 'false');
  drawer.tabIndex = -1;
  const x = drawer.querySelector('.x'); if (x) { x.setAttribute('aria-label', 'Close details'); x.title = 'Close (Esc)'; }
  const panel = $('#panel'); panel.setAttribute('role', 'region'); panel.setAttribute('aria-label', 'Selected engagement'); panel.setAttribute('aria-live', 'polite');
  let lastFocus = null;
  const syncDrawer = () => {
    const on = drawer.classList.contains('on');
    drawer.setAttribute('aria-hidden', on ? 'false' : 'true'); drawer.inert = !on;
    if (on && !drawer.contains(document.activeElement)) { lastFocus = document.activeElement; drawer.focus({ preventScroll: true }); }
    if (!on && lastFocus && drawer.contains(document.activeElement)) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} lastFocus = null; }
    document.body.classList.toggle('pl-sheet', on);
  };
  new MutationObserver(syncDrawer).observe(drawer, { attributes: true, attributeFilter: ['class'] });
  syncDrawer();
  // map side panel becomes a bottom sheet on phones (CSS); the app's own close button stays
  const syncPanel = () => { if (!panel.hidden && !panel.innerHTML.trim()) panel.hidden = true; document.body.classList.toggle('pl-psheet', !panel.hidden); if (panel.hidden) panel.classList.remove('pl-tall'); };
  new MutationObserver(syncPanel).observe(panel, { attributes: true, attributeFilter: ['hidden'] });
  // bottom sheet handle (top 24px): tap toggles tall, drag down >80px or flick closes, drag up makes it tall
  let drag = null;
  panel.addEventListener('pointerdown', e => {
    if (!mq.matches || panel.hidden) return;
    const r = panel.getBoundingClientRect(); if (e.clientY - r.top > 24) return;
    drag = { y: e.clientY, t: performance.now(), id: e.pointerId }; panel.setPointerCapture(e.pointerId);
  });
  panel.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return; const dy = Math.max(0, e.clientY - drag.y);
    panel.style.transform = dy ? `translateY(${dy}px)` : '';
  });
  const endDrag = e => {
    if (!drag || e.pointerId !== drag.id) return; const dy = e.clientY - drag.y, v = dy / Math.max(1, performance.now() - drag.t);
    drag = null; panel.style.transform = '';
    if (dy > 80 || v > 0.6) { const x = panel.querySelector('button.x'); if (x) x.click(); else { panel.hidden = true; syncPanel(); } }
    else if (dy < -30) panel.classList.add('pl-tall');
    else if (Math.abs(dy) < 6) panel.classList.toggle('pl-tall');
  };
  panel.addEventListener('pointerup', endDrag); panel.addEventListener('pointercancel', e => { if (drag && e.pointerId === drag.id) { drag = null; panel.style.transform = ''; } });

  /* ---------- theme toggle ---------- */
  const tbtn = document.createElement('button');
  tbtn.className = 'btn pl-theme'; tbtn.type = 'button';
  const LBL = { auto: 'Theme: auto', light: 'Theme: light', dark: 'Theme: dark' }, S = p => `<svg class="ic" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">${p}</svg>`,
    ICO = { auto: S('<circle cx="8" cy="8" r="5.5"/><path d="M8 2.5v11A5.5 5.5 0 0 0 8 2.5z" fill="currentColor"/>'), light: S('<circle cx="8" cy="8" r="3"/><path d="M8 1.5v1.5M8 13v1.5M1.5 8H3M13 8h1.5M3.4 3.4l1 1M11.6 11.6l1 1M3.4 12.6l1-1M11.6 4.4l1-1"/>'), dark: S('<path d="M13 9.8A5.5 5.5 0 1 1 6.2 3a4.5 4.5 0 0 0 6.8 6.8z"/>') };
  const syncTheme = () => {
    const t = CW.theme.get();
    tbtn.innerHTML = `<span aria-hidden="true">${ICO[t]}</span><span class="pl-tl">${t[0].toUpperCase() + t.slice(1)}</span>`;
    tbtn.setAttribute('aria-label', `${LBL[t]} (showing ${CW.theme.effective()}). Click to change.`);
    tbtn.title = LBL[t] + ' — press T';
  };
  const cycleTheme = () => {
    const t = CW.theme.get(), eff = CW.theme.effective();
    // auto -> the opposite of what is shown -> the other -> auto
    const order = eff === 'dark' ? ['auto', 'light', 'dark'] : ['auto', 'dark', 'light'];
    CW.theme.set(order[(order.indexOf(t) + 1) % 3]);
  };
  tbtn.addEventListener('click', cycleTheme);
  CW.ui.add('tabs-end', tbtn, { order: 100 });
  CW.on('theme', syncTheme); syncTheme();
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { syncTheme(); if (CW.theme.get() === 'auto') CW.theme.refresh(); });

  /* ---------- shortcut help ---------- */
  const help = document.createElement('div');
  help.className = 'pl-help'; help.hidden = true;
  help.setAttribute('role', 'dialog'); help.setAttribute('aria-modal', 'true'); help.setAttribute('aria-labelledby', 'pl-help-h');
  const SC = [
    ['?', 'Show or hide this help'], ['/', 'Search everything'],
    ['Space', 'Play or pause the map'], ['← / →', 'Step the date one day'], ['Shift + ← / →', 'Step one week'],
    ['PgUp / PgDn', 'Step one month (date chart focused)'], ['Esc', 'Close panels, menus and this help'],
    ['← / → on tabs', 'Move between tabs (Home / End: first / last)'], ['T', 'Change theme (auto, light, dark)'],
    ['Tab / Shift + Tab', 'Move focus; the first Tab reaches "Skip to main content"'],
  ];
  help.innerHTML = `<div class="pl-help-box" tabindex="-1"><button class="btn pl-hx" type="button" aria-label="Close help">✕</button>
    <h2 id="pl-help-h">Keyboard shortcuts</h2><dl>${SC.map(([k, d]) => `<dt>${k === '/' ? '<kbd>/</kbd>' : k.split(' ').map(p => /^[\/+]$|^on$|^tabs$/.test(p) ? p : `<kbd>${p}</kbd>`).join(' ')}</dt><dd>${d}</dd>`).join('')}</dl>
    <p class="meta">On touch screens: drag the map to pan, pinch to zoom, double-tap to zoom in.</p></div>`;
  document.body.appendChild(help);
  let helpPrev = null;
  const showHelp = on => {
    if (on === !help.hidden) return;
    help.hidden = !on;
    if (on) { helpPrev = document.activeElement; help.querySelector('.pl-help-box').focus(); }
    else if (helpPrev) { try { helpPrev.focus(); } catch (e) {} }
  };
  help.addEventListener('click', e => { if (e.target === help || e.target.closest('.pl-hx')) showHelp(false); });
  help.addEventListener('keydown', e => { // focus trap
    if (e.key !== 'Tab') return;
    const f = [...help.querySelectorAll('button')]; if (!f.length) return;
    e.preventDefault(); f[0].focus();
  });
  const hb = document.createElement('button');
  hb.className = 'btn pl-hbtn'; hb.type = 'button'; hb.textContent = '?'; hb.title = 'Keyboard shortcuts (?)';
  hb.setAttribute('aria-label', 'Keyboard shortcuts'); hb.onclick = () => showHelp(true);
  CW.ui.add('tabs-end', hb, { order: 101 });

  /* ---------- global keys ---------- */
  const typing = el => el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  const searchBox = () => {
    const cur = CW.currentTab();
    if (cur === 'map') return $('#ufind');
    const sec = document.getElementById('v-' + cur);
    return (sec && sec.querySelector('input[type=search], input[type=text]')) || $('input[type=search]');
  };
  document.addEventListener('keydown', e => {
    if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return;
    const el = document.activeElement;
    if (e.key === 'Escape') {
      if (!help.hidden) { showHelp(false); e.preventDefault(); return; }
      if (nav.classList.contains('pl-open')) { setMenu(false); menuBtn.focus(); return; }
      if (typing(el)) { el.blur(); return; }
      if (!panel.hidden) CW.closeDetail();
      return;
    }
    if (typing(el)) return;
    if (e.key === '?') { e.preventDefault(); showHelp(help.hidden); return; }
    if (!help.hidden) return;
    if (e.key === '/') { const s = searchBox(); if (s) { e.preventDefault(); s.focus(); s.select && s.select(); } return; }
    if (e.key === 't' || e.key === 'T') { cycleTheme(); return; }
    if (CW.currentTab() !== 'map') return;
    // the map canvas and date chart have their own handlers (week steps); don't double-handle
    if (el && (el.id === 'cv' || el.id === 'hist')) return;
    if (e.key === ' ' && !(el && el.tagName === 'BUTTON') && !(el && el.tagName === 'A')) { e.preventDefault(); CW.map.toggle(); return; }
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      if (el && el.closest && el.closest('[role=tablist]')) return;
      e.preventDefault();
      const d = (e.key === 'ArrowRight' ? 1 : -1) * (e.shiftKey ? 7 : 1);
      CW.map.setDate(Math.floor(CW.map.getTime()) + d);
    }
  });

  /* ---------- touch / pointer pan & pinch on the map ---------- */
  const cv = $('#cv'), box = $('#mapbox');
  const pts = new Map(); let gest = null, moved = false, lastTap = 0;
  const K_MIN = 1, K_MAX = 48;
  const local = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const apply = (cx, cy, k) => { // keep view centre at screen point (cx,cy) of the current view, zoom k
    const ll = CW.map.invert([cx, cy]); if (!ll || !isFinite(ll[0])) return;
    CW.map.flyTo(ll[0], ll[1], Math.max(K_MIN, Math.min(K_MAX, k)), { duration: 0 });
  };
  const syncTA = () => { const k = CW.map.getView().k; const ta = k > 1.01 ? 'none' : 'pan-y'; if (cv.style.touchAction !== ta) cv.style.touchAction = ta; };
  CW.on && CW.on('view', syncTA);
  const centre = () => { const r = cv.getBoundingClientRect(); return [r.width / 2, r.height / 2]; };
  let rafId = 0, pending = null;
  const schedule = (cx, cy, k) => { pending = [cx, cy, k]; if (!rafId) rafId = requestAnimationFrame(() => { rafId = 0; const p = pending; pending = null; apply(...p); syncTA(); }); };
  cv.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    pts.set(e.pointerId, local(e));
    if (pts.size === 1) { moved = false; gest = { last: local(e) }; }
    if (pts.size === 2) { const [a, b] = [...pts.values()]; gest = { dist: Math.hypot(a[0] - b[0], a[1] - b[1]), mid: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] }; moved = true; }
  });
  cv.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId) || !gest) return;
    const p = local(e); pts.set(e.pointerId, p);
    const [w2, h2] = centre(), k = CW.map.getView().k;
    if (pts.size === 1 && gest.last) {
      const dx = p[0] - gest.last[0], dy = p[1] - gest.last[1];
      if (!moved && Math.hypot(dx, dy) < 8) return;
      if (!moved) { moved = true; try { cv.setPointerCapture(e.pointerId); } catch (_) {} }
      gest.last = p; schedule(w2 - dx, h2 - dy, k);
    } else if (pts.size === 2 && gest.dist) {
      const [a, b] = [...pts.values()], dist = Math.hypot(a[0] - b[0], a[1] - b[1]), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      const s = dist / gest.dist || 1;
      // new centre so that the point under the old midpoint ends up under the new midpoint
      const cx = gest.mid[0] + (w2 - mid[0]) / s, cy = gest.mid[1] + (h2 - mid[1]) / s;
      gest.dist = dist; gest.mid = mid; schedule(cx, cy, k * s);
    }
  });
  const up = e => {
    pts.delete(e.pointerId);
    if (pts.size === 1) { gest = { last: [...pts.values()][0] }; }
    else if (!pts.size) {
      if (!moved && e.pointerType === 'touch') { // double-tap zoom
        const now = performance.now(), p = local(e);
        if (now - lastTap < 300) { const k = CW.map.getView().k; apply(p[0], p[1], k * 2); syncTA(); lastTap = 0; } else lastTap = now;
      }
      gest = null;
    }
  };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  // suppress the click that ends a drag, so dragging doesn't select an engagement
  cv.addEventListener('click', e => { if (moved) { e.stopImmediatePropagation(); e.preventDefault(); moved = false; } }, true);
  // trackpad pinch (ctrl+wheel) zooms around the cursor; plain wheel keeps scrolling the page
  cv.addEventListener('wheel', e => {
    if (!e.ctrlKey) return; e.preventDefault();
    const p = local(e), [w2, h2] = centre(), s = Math.exp(-e.deltaY * 0.01), k = CW.map.getView().k;
    schedule(p[0] + (w2 - p[0]) / s, p[1] + (h2 - p[1]) / s, k * s);
  }, { passive: false });
  box.classList.add('pl-touch');

  CW.onReady(() => { syncTabs(); syncTheme(); });
  CW.on('tab', () => { syncTabs(); setMenu(false); });
  syncTabs();
})();

/* pop-up buttons keep the width of their widest option. Customizable selects (appearance:base-select, see apple.css)
   size to the chosen value, so picking "Skirmishes and affairs" would widen the button and push its neighbours along.
   Selects that opt into field-sizing:content (some map controls) are left alone. */
(() => {
  if (!(window.CSS && CSS.supports('appearance', 'base-select'))) return;
  const ctx = document.createElement('canvas').getContext('2d');
  const sig = s => s.options.length + '|' + (s.options[0] ? s.options[0].text : '') + '|' + (s.options.length ? s.options[s.options.length - 1].text : '');
  function size(s) {
    const cs = getComputedStyle(s);
    if (cs.fieldSizing === 'content' || cs.display === 'none') return;
    const k = sig(s) + cs.fontSize + cs.fontWeight; if (s._cwSz === k) return; s._cwSz = k;
    ctx.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    let w = 0; for (const o of s.options) if (!o.hidden) w = Math.max(w, ctx.measureText(o.label || o.text).width);
    if (!w) return;
    s.style.minWidth = Math.min(352, Math.ceil(w + parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight) + 2)) + 'px';
  }
  let q = 0;
  const run = () => { q = 0; document.querySelectorAll('select').forEach(size); };
  const later = () => { if (!q) q = requestAnimationFrame(run); };
  const touches = r => r.target.nodeName === 'SELECT' || r.target.nodeName === 'OPTGROUP' ||
    [...r.addedNodes].some(n => n.nodeType === 1 && (n.nodeName === 'SELECT' || n.nodeName === 'OPTION' || (n.firstElementChild && n.querySelector('select'))));
  new MutationObserver(rs => { if (!q && rs.some(touches)) later(); }).observe(document.body, { childList: true, subtree: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(later);
  addEventListener('hashchange', later); later();
})();
