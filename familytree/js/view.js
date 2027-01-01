/* Tree view: draws a few generations around one focus person, so size of the whole
   tree does not matter. Ancestors go up, descendants go down, siblings sit to the left. */
(function () {
  'use strict';
  const W = 184, H = 56, PG = 14;

  function layout(t, focus, up, down, across) {
    // B: box size along a generation, D: size from one generation to the next
    const B = across ? H : W, D = across ? W : H, GX = across ? 16 : 24, GY = across ? 60 : 72;
    const ix = FT.index(t), nodes = [], links = [];
    const node = (id, x, y, extra) => { const n = Object.assign({ id, x, y }, extra); nodes.push(n); return n; };
    const hasHidden = (id, shownUp, shownDown) =>
      (!shownUp && ix.parentOf.has(id)) || (!shownDown && ix.unions(id).some(u => u.children.length));

    /* Descendants: measure, then place. */
    function measure(id, d, path) {
      const unions = ix.unions(id);
      const partners = unions.map(u => u.partners.find(p => p !== id)).filter(Boolean);
      const own = (1 + partners.length) * B + partners.length * PG;
      const kids = [];
      if (d < down && !path.has(id)) {
        path.add(id);
        for (const u of unions) for (const c of u.children) kids.push({ u, m: measure(c, d + 1, path) });
        path.delete(id);
      }
      const kw = kids.reduce((s, k) => s + k.m.w, 0) + Math.max(0, kids.length - 1) * GX;
      return { id, unions, partners, own, kids, kw, w: Math.max(own, kw) };
    }
    function place(m, left, d, isFocus, forcedX) {
      const y = d * (D + GY);
      const x = forcedX !== undefined ? forcedX : left + (m.w - m.own) / 2;
      const shownDown = d < down;
      const self = node(m.id, x, y, { focus: isFocus, more: hasHidden(m.id, true, shownDown) });
      const at = new Map();
      let px = x + B + PG;
      for (const u of m.unions) {
        const pid = u.partners.find(p => p !== m.id);
        if (pid) {
          node(pid, px, y, { partner: true, more: hasHidden(pid, false, true) });
          links.push({ d: `M${px - PG},${y + D / 2}H${px}`, cls: 'mate' });
          at.set(u.id, { x: px - PG / 2, y: y + D / 2 }); px += B + PG;
        } else at.set(u.id, { x: x + B / 2, y: y + D });
      }
      let cx = forcedX !== undefined ? x + m.own / 2 - m.kw / 2 : left + (m.w - m.kw) / 2;
      m.kids.forEach((k, i) => {
        const child = place(k.m, cx, d + 1, false);
        const from = at.get(k.u.id), bus = y + D + GY / 2 + (m.unions.indexOf(k.u) % 4) * 6;
        links.push({ d: `M${from.x},${from.y}V${bus}H${child.x + B / 2}V${child.y}` });
        cx += k.m.w + GX;
      });
      return self;
    }

    const fm = measure(focus, 0, new Set());
    const f = place(fm, 0, 0, true, 0);

    /* Siblings, to the left of the focus person. */
    const pu = ix.parentOf.get(focus);
    const sibs = pu ? pu.children.filter(c => c !== focus) : [];
    const sibNodes = sibs.map((id, i) => node(id, -(sibs.length - i) * (B + GX) - GX, 0,
      { more: ix.unions(id).length > 0 }));

    /* Ancestors: each parent couple is centred over the space its own parents need. */
    function upMeasure(id, d, path) {
      const u = ix.parentOf.get(id);
      const parents = u && d < up && !path.has(id) ? u.partners : [];
      path.add(id);
      const ps = parents.map(p => upMeasure(p, d + 1, path));
      path.delete(id);
      return { id, ps, w: Math.max(B, ps.reduce((s, p) => s + p.w, 0) + Math.max(0, ps.length - 1) * GX) };
    }
    function upPlace(m, childXs, childY, d) {
      if (!m.ps.length) return;
      const total = m.ps.reduce((s, p) => s + p.w, 0) + (m.ps.length - 1) * GX;
      const mid = childXs.reduce((a, b) => a + b, 0) / childXs.length;
      let left = mid - total / 2;
      const y = -d * (D + GY), bus = childY - GY / 2;
      const xs = m.ps.map(p => {
        const cx = left + p.w / 2;
        left += p.w + GX;
        node(p.id, cx - B / 2, y, { more: hasHidden(p.id, d < up, true) });
        links.push({ d: `M${cx},${y + D}V${bus}H${mid}` });
        upPlace(p, [cx], y, d + 1);
        return cx;
      });
      if (xs.length === 2) links.push({ d: `M${xs[0]},${bus}H${xs[1]}` });
      for (const x of childXs) links.push({ d: `M${mid},${bus}H${x}V${childY}` });
    }
    const top = upMeasure(focus, 0, new Set());
    upPlace(top, [f.x + B / 2, ...sibNodes.map(n => n.x + B / 2)], 0, 1);
    if (pu && !top.ps.length && sibNodes.length) // siblings whose parents are not recorded or not shown
      for (const n of sibNodes) links.push({ d: `M${n.x + B / 2},0V${-GY / 2}H${f.x + B / 2}V0` });

    if (across) {
      for (const n of nodes) [n.x, n.y] = [n.y, n.x];
      for (const l of links) l.d = l.d.replace(/M([-\d.]+),([-\d.]+)|([HV])/g, (_, x, y, c) => c ? (c === 'H' ? 'V' : 'H') : `M${y},${x}`);
    }
    return { nodes, links };
  }

  let svg, g, edges, people, zoom, last, pick;
  const clip = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
  const initials = p => [p.given, p.surname].filter(Boolean).map(s => Array.from(s)[0]).join('').toUpperCase() || '?';
  const ms = n => matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : n;

  /* Soften the corners of an M/H/V path; the segments stay horizontal and vertical. */
  function rounded(d, r = 9) {
    const pts = [];
    let x = 0, y = 0;
    for (const [, c, args] of d.matchAll(/([MHV])([-\d.,]+)/g)) {
      const v = args.split(',').map(Number);
      if (c === 'M') [x, y] = v; else if (c === 'H') x = v[0]; else y = v[0];
      const q = pts[pts.length - 1];
      if (!q || q[0] !== x || q[1] !== y) pts.push([x, y]);
    }
    let out = 'M' + pts[0];
    for (let i = 1; i < pts.length - 1; i++) {
      const [px, py] = pts[i - 1], [cx, cy] = pts[i], [nx, ny] = pts[i + 1];
      const a = Math.hypot(cx - px, cy - py), b = Math.hypot(nx - cx, ny - cy), k = Math.min(r, a / 2, b / 2);
      out += `L${cx - (cx - px) / a * k},${cy - (cy - py) / a * k}Q${cx},${cy} ${cx + (nx - cx) / b * k},${cy + (ny - cy) / b * k}`;
    }
    return out + 'L' + pts[pts.length - 1];
  }

  function draw(el, t, focus, selected, up, down, across, onPick) {
    pick = onPick;
    if (!svg || !el.contains(svg.node())) {
      el.textContent = '';
      svg = d3.select(el).append('svg').attr('class', 'treesvg');
      g = svg.append('g');
      edges = g.append('g'); people = g.append('g');
      zoom = d3.zoom().scaleExtent([0.08, 2.5]).on('zoom', e => g.attr('transform', e.transform));
      svg.call(zoom).on('dblclick.zoom', null);
    }
    const { nodes, links } = layout(t, focus, up, down, across);
    last = nodes;
    const seen = new Map(); // someone can appear twice, for example when cousins marry
    for (const n of nodes) { const i = seen.get(n.id) || 0; seen.set(n.id, i + 1); n.key = n.id + ':' + i; }

    edges.selectAll('path').data(links, l => (l.cls || '') + l.d).join(
      enter => enter.append('path').attr('class', l => 'edge ' + (l.cls || '')).attr('d', l => rounded(l.d))
        .style('opacity', 0).call(p => p.transition().delay(ms(220)).duration(ms(260)).style('opacity', 1)),
      update => update,
      exit => exit.transition().duration(ms(120)).style('opacity', 0).remove());

    const place = d => `translate(${d.x},${d.y})`;
    const n = people.selectAll('g.person').data(nodes, d => d.key).join(
      enter => {
        const e = enter.append('g').attr('class', 'person').attr('transform', place)
          .attr('tabindex', 0).attr('role', 'button')
          .on('click', (ev, d) => pick(d.id))
          .on('keydown', (ev, d) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(d.id); } });
        const c = e.append('g').attr('class', 'body');
        c.append('rect').attr('width', W).attr('height', H).attr('rx', 14);
        c.append('circle').attr('class', 'avatar').attr('cx', 27).attr('cy', H / 2).attr('r', 16);
        c.append('text').attr('class', 'ini').attr('x', 27).attr('y', H / 2 + 4).attr('text-anchor', 'middle');
        c.append('text').attr('class', 'nm').attr('x', 51);
        c.append('text').attr('class', 'yr').attr('x', 51).attr('y', 40);
        c.append('text').attr('class', 'more').attr('x', W - 9).attr('y', H - 8).attr('text-anchor', 'end');
        e.append('title');
        return e.style('opacity', 0).call(x => x.transition().delay(ms(140)).duration(ms(260)).style('opacity', 1));
      },
      update => update.call(x => x.interrupt().style('opacity', 1).transition().duration(ms(420)).ease(d3.easeCubicInOut).attr('transform', place)),
      exit => exit.attr('class', 'leaving').transition().duration(ms(160)).style('opacity', 0).remove());

    const who = d => t.people[d.id];
    n.attr('class', d => 'person' + (d.focus ? ' focus' : '') + (d.id === selected ? ' sel' : '') + ' sex-' + (who(d).sex || 'u'))
      .attr('aria-label', d => FT.name(who(d)));
    n.select('.ini').text(d => initials(who(d)));
    n.select('.nm').attr('y', d => FT.lifespan(who(d)) ? 24 : H / 2 + 4).text(d => clip(FT.name(who(d)), 16));
    n.select('.yr').text(d => FT.lifespan(who(d)));
    n.select('.more').text(d => d.more ? '+' : '');
    n.select('title').text(d => FT.name(who(d)));
  }

  /* Glide to the focus person at a readable size, or shrink to fit everything. */
  function center(el, fit, instant) {
    if (!svg || !el.contains(svg.node()) || !last) return;
    const full = el.clientWidth, h = el.clientHeight;
    // keep clear of the person panel when it covers part of a wide window
    const panel = document.querySelector('#drawer.on');
    const w = panel && full > 900 ? full - panel.offsetWidth : full;
    if (!w) return;
    let k, x, y;
    if (fit) {
      const x0 = Math.min(...last.map(n => n.x)), x1 = Math.max(...last.map(n => n.x)) + W;
      const y0 = Math.min(...last.map(n => n.y)), y1 = Math.max(...last.map(n => n.y)) + H;
      k = Math.min(1, (w - 48) / (x1 - x0), (h - 120) / (y1 - y0));
      x = w / 2 - k * (x0 + x1) / 2; y = h / 2 - k * (y0 + y1) / 2;
    } else {
      k = w < 700 ? 0.75 : 1;
      x = w / 2 - k * W / 2; y = h / 2 - k * H / 2;
    }
    const to = d3.zoomIdentity.translate(x, y).scale(k);
    if (instant) svg.call(zoom.transform, to);
    else svg.transition().duration(ms(480)).ease(d3.easeCubicInOut).call(zoom.transform, to);
  }
  const zoomBy = k => svg && svg.transition().duration(ms(220)).call(zoom.scaleBy, k);

  window.TreeView = { draw, center, zoomBy, layout };
})();
