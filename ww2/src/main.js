/* ---------- start ---------- */
(async function main() {
  initFilters(); initSearch();
  try { await loadCore(); } catch (e) { console.error(e); $('#main').innerHTML = `<section class="band"><h2>The data could not be loaded</h2><p>${esc(e.message)}</p></section>`; return; }
  readCols(); ctrlIndex();
  $('#hcount').textContent = D.E.length.toLocaleString('en-US');
  addEventListener('hashchange', () => route());
  document.addEventListener('theme', readCols);
  route();
  setTimeout(() => buildIndex().catch(() => {}), 1500);
})();
