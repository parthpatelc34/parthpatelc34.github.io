/* PDF export. Builds a print document (one Mermaid diagram of the whole tree, then a directory)
   and opens the print dialog, where "Save as PDF" makes the file. Printing keeps text
   selectable and handles any script (Gujarati, Hindi…) with the system's own fonts. */
(function () {
  'use strict';
  /* Names go inside Mermaid labels: encode anything that could be read as syntax or markup. */
  const safe = s => String(s).replace(/[#"<>&`\\]/g, c => '#' + c.codePointAt(0) + ';').replace(/\s+/g, ' ');
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };

  /* Everyone, listed family by family (partners together, then each child's own family).
     Mermaid uses this order to place boxes, so it keeps relatives near each other. */
  function whole(t) {
    const ix = FT.index(t), people = new Set(), unions = new Set();
    function visit(id) {
      people.add(id);
      for (const u of ix.unions(id)) {
        if (unions.has(u)) continue;
        unions.add(u);
        u.partners.forEach(p => people.add(p));
        FT.children(t, u).forEach(visit);
      }
    }
    // start from the oldest known ancestors: the founders with the deepest line below them
    const memo = new Map();
    const height = id => {
      if (!memo.has(id)) {
        memo.set(id, 0);
        memo.set(id, Math.max(0, ...ix.unions(id).flatMap(u => u.children.map(c => 1 + height(c)))));
      }
      return memo.get(id);
    };
    FT.sorted(t).filter(p => !ix.parentOf.has(p.id)).map(p => p.id).sort((a, b) => height(b) - height(a)).forEach(visit);
    for (const u of Object.values(t.unions)) if (!unions.has(u)) { unions.add(u); [...u.partners, ...u.children].forEach(visit); }
    Object.keys(t.people).forEach(id => people.add(id));
    return { people, unions: [...unions] };
  }

  function source(t, chart) {
    const ids = new Map([...chart.people].map((id, i) => [id, 'n' + i]));
    const lines = [];
    for (const [id, n] of ids) {
      const p = t.people[id], span = FT.lifespan(p);
      lines.push(`${n}["${safe(FT.name(p))}${span ? '<br/>' + safe(span) : ''}"]`);
      if (p.sex) lines.push(`class ${n} ${p.sex === 'f' ? 'f' : 'm'}`);
    }
    chart.unions.forEach((u, i) => {
      const hub = 'u' + i;
      lines.push(`${hub}(( ))`, `class ${hub} hub`);
      for (const p of u.partners) lines.push(`${ids.get(p)} --- ${hub}`);
      for (const c of FT.children(t, u)) lines.push(`${hub} ${FT.kindOf(u, c) === 'birth' ? '-->' : '-.->'} ${ids.get(c)}`);
    });
    return ['flowchart TD', ...lines,
      'classDef default fill:#ECECFF,stroke:#9370DB,color:#1d1d1f',
      'classDef m fill:#e8f1fb,stroke:#0066cc,color:#1d1d1f',
      'classDef f fill:#fbeaf3,stroke:#8944ab,color:#1d1d1f',
      'classDef hub fill:#9370DB,stroke:#9370DB'].join('\n');
  }

  /* Mermaid places the boxes; we replace its curved edges with right-angle connectors.
     parents -> junction dot -> a shared bus -> each child. Nearby families get their
     junction and bus at slightly different heights so their lines do not merge. */
  function orthogonal(svg, chart, t) {
    const NS = 'http://www.w3.org/2000/svg', at = new Map();
    for (const node of svg.querySelectorAll('g.node')) {
      const key = /flowchart-([nu]\d+)-/.exec(node.id), m = /translate\(\s*([-\d.]+)[ ,]+([-\d.]+)/.exec(node.getAttribute('transform') || '');
      if (!key || !m) continue;
      const box = node.querySelector('rect'), main = +m[2], cross = +m[1];
      at.set(key[1], { node, main, cross, half: box ? +box.getAttribute('height') / 2 : 0 });
    }
    const layer = svg.querySelector('g.edgePaths');
    const ids = new Map([...chart.people].map((id, i) => [id, 'n' + i]));
    if (!layer || at.size !== ids.size + chart.unions.length) return false; // unfamiliar output: leave Mermaid's edges
    layer.textContent = '';
    const pt = (main, cross) => `${cross},${main}`;
    const line = (points, dashed) => {
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', 'M' + points.map(([a, b]) => pt(a, b)).join('L'));
      p.setAttribute('class', 'link');
      p.setAttribute('style', 'fill:none;stroke:#6e6e73;stroke-width:1.3px;stroke-linejoin:miter' + (dashed ? ';stroke-dasharray:5 4' : ''));
      layer.append(p);
    };
    chart.unions.forEach((u, i) => {
      const hub = at.get('u' + i), shift = ((i % 5) - 2) * 6, main = hub.main + shift;
      hub.node.setAttribute('transform', `translate(${pt(main, hub.cross)})`);
      for (const id of u.partners) {
        const p = at.get(ids.get(id));
        line([[p.main + p.half, p.cross], [main, p.cross], [main, hub.cross]]);
      }
      if (!u.children.length) return;
      const inOrder = FT.children(t, u), kids = inOrder.map(id => at.get(ids.get(id)));
      const bus = main + (Math.min(...kids.map(k => k.main - k.half)) - main) / 2;
      kids.forEach((k, j) => line([[main, hub.cross], [bus, hub.cross], [bus, k.cross], [k.main - k.half, k.cross]], FT.kindOf(u, inOrder[j]) !== 'birth'));
    });
    return true;
  }

  function directory(t, photos) {
    const ix = FT.index(t), box = el('section', '', 'dir');
    const people = FT.sorted(t), num = new Map(people.map((p, i) => [p.id, i + 1]));
    const ref = id => `${FT.name(t.people[id])} (${num.get(id)})`;
    box.append(el('h2', 'Everyone in this tree'));
    box.append(el('p', 'Numbers in brackets point to that person’s entry.', 'sub'));
    for (const p of people) {
      const row = el('div', '', 'entry');
      if (p.photo && photos.get(p.photo)) { const img = el('img', '', 'pic'); img.alt = ''; img.src = photos.get(p.photo); row.append(img); }
      const head = el('div', '', 'who');
      head.append(el('b', `${num.get(p.id)}. ${FT.name(p)}`));
      if (p.maiden) head.append(el('span', ` (born ${p.maiden})`));
      row.append(head);
      const facts = [];
      const event = (label, date, place) => { if (date || place) facts.push(`${label} ${[date, place].filter(Boolean).join(', ')}`); };
      event('Born', p.birth, p.birthPlace);
      event('Died', p.death, p.deathPlace);
      if (p.deceased && !p.death && !p.deathPlace) facts.push('Deceased');
      for (const pu of ix.parents(p.id)) {
        const kind = FT.KINDS[FT.kindOf(pu, p.id)];
        if (pu.partners.length) facts.push(`${kind ? kind + ' parents' : 'Parents'}: ${pu.partners.map(ref).join(' and ')}`);
      }
      const sibs = [...new Set(ix.parents(p.id).flatMap(u => FT.children(t, u)))].filter(c => c !== p.id);
      if (sibs.length) facts.push('Siblings: ' + sibs.map(ref).join(', '));
      for (const u of ix.unions(p.id)) {
        const other = u.partners.find(x => x !== p.id);
        let line = other ? 'Partner: ' + ref(other) + (u.date ? ', married ' + u.date : '') : '';
        if (u.children.length) line += (line ? '. ' : '') + 'Children: ' + FT.children(t, u).map(ref).join(', ');
        if (line) facts.push(line);
      }
      if (p.notes) facts.push('Notes: ' + p.notes);
      if (p.sources) facts.push('Sources: ' + p.sources.split('\n').filter(Boolean).join('; '));
      for (const f of facts) row.append(el('div', f));
      box.append(row);
    }
    return box;
  }

  // Mermaid is large and only needed here, so it loads on the first PDF
  let loading;
  const loadMermaid = () => loading || (loading = new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = 'vendor/mermaid.min.js?v=7'; s.onload = res;
    s.onerror = () => { loading = null; s.remove(); rej(new Error('Mermaid did not load')); };
    document.head.append(s);
  }));

  async function build(t, title, progress, photos = new Map()) {
    progress('Preparing the PDF…');
    await loadMermaid();
    const root = document.getElementById('print');
    root.textContent = '';
    const everyone = whole(t), total = everyone.people.size;
    const cover = el('section', '', 'cover');
    cover.append(el('h1', title), el('p', `${total.toLocaleString()} ${total === 1 ? 'person' : 'people'}`),
      el('p', 'Printed ' + new Date().toLocaleDateString(undefined, { dateStyle: 'long' }), 'sub'));
    root.append(cover);

    mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'default', maxTextSize: 1e8, maxEdges: 1e6,
      fontFamily: '-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif', flowchart: { useMaxWidth: false, nodeSpacing: 28, rankSpacing: 52 } });

    progress(total > 500 ? `Drawing ${total.toLocaleString()} people. This can take a minute…` : 'Drawing the tree…');
    await new Promise(r => setTimeout(r, 50)); // let the message appear before the page is busy
    const page = el('section', '', 'whole'), fig = el('div', '', 'fig');
    page.append(el('h2', title), fig);
    root.append(page);
    fig.innerHTML = (await mermaid.render('wholetree', source(t, everyone))).svg;
    const svg = fig.querySelector('svg');
    orthogonal(svg, everyone, t);
    sizePage(svg);

    progress('Writing the directory…');
    root.append(directory(t, photos));
    await Promise.all([...root.querySelectorAll('img')].map(i => i.decode().catch(() => {})));
    return { people: total };
  }

  /* The diagram gets one page cut to its own shape. A PDF page can be at most about
     5 m on a side, so a very large tree is scaled down to fit (it stays sharp when zoomed). */
  function sizePage(svg) {
    const [, , w, h] = svg.getAttribute('viewBox').split(/[ ,]+/).map(Number);
    const mm = 25.4 / 96, margin = 12, head = 16, max = 5000;
    const k = Math.min(1, (max - 2 * margin) / (w * mm), (max - 2 * margin - head) / (h * mm));
    const wide = w * mm * k, tall = h * mm * k;
    const pageW = Math.ceil(Math.max(297, wide + 2 * margin)), pageH = Math.ceil(Math.max(210, tall + head + 2 * margin));
    svg.removeAttribute('style');
    svg.setAttribute('width', wide + 'mm');
    svg.setAttribute('height', tall + 'mm');
    let style = document.getElementById('treepage');
    if (!style) { style = el('style'); style.id = 'treepage'; document.head.append(style); }
    style.textContent = `@page tree{size:${pageW}mm ${pageH}mm;margin:${margin}mm}` +
      `@media print{.whole{page:tree;height:${pageH - 2 * margin - 1}mm;width:${pageW - 2 * margin}mm}}`;
  }

  window.PDF = { build, source };
})();
