/* One list of every project on parthpatelc34.github.io.
   The home page (/index.html) builds its cards from it, and every explorer
   that includes this script gets a "More projects" switcher at the top of
   its sidebar (<div id="sitenav"></div>, or prepended to #side if absent).
   To add a project: add one entry here (and optionally /shared/img/<id>.jpg). */
window.SITES = [
  {id: 'civilwar', path: '/civilwar/', title: 'The Civil War', years: '1861–1865', group: 'History',
   blurb: 'Nearly 10,800 battles, skirmishes and expeditions on a day-by-day map, with regiments, campaigns, railroads and the 381 principal battles.',
   img: '/civilwar/og/home.jpg'},
  {id: 'revolutionarywar', path: '/revolutionarywar/', title: 'The Revolutionary War', years: '1775–1783', group: 'History',
   blurb: 'More than 1,700 battles, raids and naval actions from Lexington to Yorktown and Gibraltar to India, with marches, forts and the home front.',
   img: '/history/rev.jpg'},
  {id: 'ww2', path: '/ww2/', title: 'The Second World War', years: '1937–1945', group: 'History',
   blurb: 'The fronts, occupied lands, battles, ship sinkings and camps of the war on a world map, day by day, with every country’s losses.',
   img: ''},
  {id: 'slavetrade', path: '/slavetrade/', title: 'The trans-Atlantic slave trade', years: '1514–1866', group: 'History',
   blurb: '36,108 documented voyages that carried enslaved Africans across the Atlantic, by route, flag, ship and the lives lost on the Middle Passage.',
   img: '/slavetrade/og.jpg'},
  {id: 'harrypotter', path: '/harrypotter/', title: 'The Wizarding World', years: 'Encyclopedia', group: 'Books',
   blurb: 'A data-rich Harry Potter encyclopedia: 300 entries with every mention across the seven books, a floor-by-floor Hogwarts map, a character network and 168 of Rowling’s other Harry Potter writings.',
   img: ''},
  {id: 'typing', path: '/typing/', title: 'Akshara Transliterator', years: 'Tool', group: 'Tools',
   blurb: 'Transliterate text between Latin letters and Indic scripts such as Devanagari, Gujarati and Telugu.',
   img: ''}
];

(function () {
  if (typeof document === 'undefined' || document.body?.dataset.home != null) return;
  const here = location.pathname.split('/').filter(Boolean)[0] || '';
  const mount = () => {
    let el = document.getElementById('sitenav');
    if (!el) {
      const side = document.getElementById('side');
      if (!side) return;
      el = document.createElement('div');
      el.id = 'sitenav';
      side.prepend(el);
    }
    const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
    el.innerHTML = '<details><summary><a href="/" class="sn-home">Parth Patel</a><span class="sn-more">More projects</span></summary><ul>' +
      window.SITES.map(s => '<li><a href="' + s.path + '"' + (s.id === here ? ' aria-current="page"' : '') + '>' + esc(s.title) +
        ' <small>' + esc(s.years) + '</small></a></li>').join('') + '</ul></details>';
  };
  if (!document.getElementById('sn-css')) {
    const st = document.createElement('style');
    st.id = 'sn-css';
    st.textContent =
      '#sitenav{font:600 13px "Libre Franklin",system-ui,sans-serif;padding:10px 16px 0;color:#c3cede}' +
      '#sitenav summary{display:flex;justify-content:space-between;align-items:center;gap:8px;cursor:pointer;list-style:none;padding-bottom:8px;border-bottom:1px solid #ffffff26}' +
      '#sitenav summary::-webkit-details-marker{display:none}' +
      '#sitenav .sn-home{color:#fff;text-decoration:none;font-weight:800;letter-spacing:.02em}' +
      '#sitenav .sn-more{font-size:12px;color:#aebbd0}#sitenav .sn-more::after{content:" ▾"}#sitenav details[open] .sn-more::after{content:" ▴"}' +
      '#sitenav ul{list-style:none;margin:6px -6px 4px;padding:0 0 8px;border-bottom:1px solid #ffffff26}' +
      '#sitenav li a{display:flex;justify-content:space-between;gap:8px;color:#eef2f8;text-decoration:none;padding:5px 6px;border-radius:6px}' +
      '#sitenav li a:hover{background:#ffffff1a}#sitenav li a[aria-current=page]{background:#ffffff26}' +
      '#sitenav small{color:#aebbd0;font-weight:500}';
    document.head.appendChild(st);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
