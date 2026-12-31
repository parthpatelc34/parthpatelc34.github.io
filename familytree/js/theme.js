/* Same theme switch as v4: follows the system unless toggled. */
(function () {
  try { const t = localStorage.getItem('cw-theme'); if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t; } catch (e) {}
  document.getElementById('theme').addEventListener('click', () => {
    const r = document.documentElement;
    const dark = r.dataset.theme ? r.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    const apply = () => { r.dataset.theme = dark ? 'light' : 'dark'; try { localStorage.setItem('cw-theme', r.dataset.theme); } catch (e) {} };
    if (document.startViewTransition) document.startViewTransition(apply); else apply(); // cross-fade
  });
})();
