/* Tree view: draws a few generations around one focus person, so size of the whole
   tree does not matter. Ancestors go up, descendants go down, siblings sit beside.
   Branches are packed by their outlines, so the picture is as tight as it can be
   without anything overlapping. */
(function () {
  'use strict';
  /* Upright cards are narrow, which keeps top-to-bottom trees compact; cards lying
     down are short, which does the same for left-to-right ones. */
  const SIZE = across => across ? { W: 196, H: 64 } : { W: 108, H: 118 };
  const PG = 12; // between partners

  /* Everything is worked out as (b, d): b across a generation, d from one to the next.
     A block is a piece of the tree: cards, connector lines, and the space they take up. */
  const block = () => ({ cards: [], links: [], rects: [] });
  function move(k, db, dd) {
    for (const c of k.cards) { c.b += db; c.d += dd; }
    for (const l of k.links) for (const p of l.pts) { p[0] += db; p[1] += dd; }
    for (const r of k.rects) { r[0] += db; r[1] += db; r[2] += dd; r[3] += dd; }
  }
  function merge(to, from) {
    for (const key of ['cards', 'links', 'rects']) for (const x of from[key]) to[key].push(x);
  }
  /* How far b must move so that it sits right of a, wherever their depths overlap. */
  function clearance(a, b, gap) {
    let need = -Infinity;
    for (const r of b.rects) for (const q of a.rects)
      if (q[2] < r[3] && r[2] < q[3]) need = Math.max(need, q[1] + gap - r[0]);
    return need === -Infinity ? 0 : need;
  }
  function packInto(all, next, gap) {
    if (all.rects.length) move(next, clearance(all, next, gap), 0);
    merge(all, next);
  }
  const mean = list => list.reduce((a, b) => a + b, 0) / list.length;

  function layout(t, focus, up, down, across, stack = !across) {
    const { W, H } = SIZE(across);
    const B = across ? H : W, D = across ? W : H;
    const SG = across ? 8 : 10, FG = across ? 18 : 26, GY = across ? 44 : 40, TG = 18;
    const ix = FT.index(t);
    const soft = (u, child) => FT.kindOf(u, child) === 'birth' ? '' : 'soft'; // dashed: adoptive, step, foster
    const hasHidden = (id, shownUp, shownDown) =>
      (!shownUp && ix.parents(id).length > 0) || (!shownDown && ix.unions(id).some(u => u.children.length));
    const card = (k, id, b, d, extra) => {
      k.cards.push(Object.assign({ id, b, d }, extra));
      k.rects.push([b, b + B, d, d + D]);
    };
    const line = (k, pts, cls = '') => k.links.push({ pts: pts.map(p => p.slice()), cls });
    const bus = (k, bs, d) => k.rects.push([Math.min(...bs), Math.max(...bs), d - 2, d + 2]);

    /* ----- descendants: the person's card is at (0, 0) of the block ----- */
    function build(id, gen, path, isFocus) {
      const k = block(), unions = ix.unions(id);
      card(k, id, 0, 0, { focus: isFocus, more: hasHidden(id, true, gen < down) });
      // where each family's children hang from: the middle of the couple's bar
      const anchors = new Map(), partnered = unions.filter(u => u.partners.some(p => p !== id));
      let right = 0;
      partnered.forEach((u, i) => {
        const pid = u.partners.find(p => p !== id);
        const more = { partner: true, more: hasHidden(pid, false, true) };
        if (partnered.length > 1 && i === 0) { // one partner each side reads better than a queue
          card(k, pid, -(B + PG), 0, more);
          line(k, [[-PG, D / 2], [0, D / 2]], 'mate');
          anchors.set(u, [-PG / 2, D / 2]);
        } else {
          const at = ++right * (B + PG), d = D / 2 + (right - 1) * 8;
          card(k, pid, at, 0, more);
          line(k, [[right === 1 ? at - PG : B, d], [at, d]], 'mate');
          anchors.set(u, [at - PG / 2, d]);
        }
      });
      for (const u of unions) if (!anchors.has(u)) anchors.set(u, [B / 2, D]);

      if (gen >= down || path.has(id)) return k;
      path.add(id);
      const families = block(), groups = [];
      unions.forEach((u, i) => {
        if (!u.children.length) return;
        const g = children(u, gen, path);
        packInto(families, g, FG);
        groups.push({ u, g, i });
      });
      path.delete(id);
      if (!groups.length) return k;
      const top = D + GY;
      move(families, mean(groups.map(x => anchors.get(x.u)[0])) - mean(groups.map(x => x.g.middle())), top);
      for (const { u, g, i } of groups) {
        const [ab, ad] = anchors.get(u), level = D + GY / 2 + (i % 3) * 6;
        for (const j of g.joins()) line(k, [[ab, ad], [ab, level], ...j.pts(level)], soft(u, j.id));
        bus(k, [ab, ...g.joins().map(j => j.pts(level)[0][0])], level);
      }
      merge(k, families);
      return k;
    }

    /* The children of one family, either in a row or, if none of them has anyone else
       to show, stacked in two columns. */
    function children(u, gen, path) {
      const kids = FT.children(t, u).map(id => ({ id, k: build(id, gen + 1, path) }));
      const g = block(), leaves = kids.every(x => x.k.cards.length === 1);
      if (stack && leaves && kids.length >= 4) {
        const step = D + 8;
        kids.forEach((x, i) => { move(x.k, (i % 2) * (B + TG), Math.floor(i / 2) * step); merge(g, x.k); });
        const first = kids[0].k.cards[0], trunk = () => first.b + B + TG / 2;
        g.rects.push([B, B + TG, 0, Math.ceil(kids.length / 2) * step - 8]);
        g.middle = trunk;
        g.joins = () => kids.map((x, i) => {
          const c = x.k.cards[0];
          return { id: x.id, pts: level => [[trunk(), level], [trunk(), c.d + D / 2], [i % 2 ? c.b : c.b + B, c.d + D / 2]] };
        });
      } else {
        kids.forEach(x => packInto(g, x.k, x.k.cards.length === 1 ? SG : FG));
        const centre = x => x.k.cards[0].b + B / 2;
        g.middle = () => (centre(kids[0]) + centre(kids[kids.length - 1])) / 2;
        g.joins = () => kids.map(x => ({ id: x.id, pts: level => [[centre(x), level], [centre(x), x.k.cards[0].d]] }));
      }
      return g;
    }

    /* ----- ancestors: a couple stands side by side, its own parents fan out above ----- */
    function couple(u, gen, path) {
      const k = block(), two = u.partners.length > 1;
      u.partners.forEach((p, i) => card(k, p, i * (B + PG), 0, { more: hasHidden(p, gen < up, true) }));
      if (two) line(k, [[B, D / 2], [B + PG, D / 2]], 'mate');
      const drop = two ? [B + PG / 2, D / 2] : [B / 2, D];
      k.drop = () => drop;
      if (gen < up) {
        const wanted = [];
        u.partners.forEach((p, i) => {
          if (path.has(p)) return;
          path.add(p);
          ix.parents(p).filter(s => s.partners.length).forEach(s =>
            wanted.push({ u: s, kids: [{ id: p, b: i * (B + PG) + B / 2 }] }));
          path.delete(p);
        });
        above(k, wanted, gen + 1, path);
      }
      // the drop point lives in the couple's own card so that it moves with it
      const first = k.cards[0], db = drop[0], dd = drop[1];
      k.drop = () => [first.b + db, first.d + dd];
      return k;
    }

    /* Puts sets of parents over their children (which sit at d = 0 of block k). */
    function above(k, wanted, gen, path) {
      if (!wanted.length) return;
      const all = block(), made = wanted.map(w => {
        w.kids.forEach(c => path.add(c.id));
        const s = couple(w.u, gen, path);
        w.kids.forEach(c => path.delete(c.id));
        packInto(all, s, FG);
        return s;
      });
      const targets = wanted.flatMap(w => w.kids.map(c => c.b));
      move(all, mean(targets) - mean(made.map(s => s.drop()[0])), -(D + GY));
      wanted.forEach((w, i) => {
        const [ab, ad] = made[i].drop();
        const nth = wanted.slice(0, i).filter(o => o.kids[0].id === w.kids[0].id).length;
        const level = -GY / 2 - nth * 7;
        for (const c of w.kids) line(k, [[ab, ad], [ab, level], [c.b, level], [c.b, 0]], soft(w.u, c.id));
        bus(k, [ab, ...w.kids.map(c => c.b)], level);
      });
      merge(k, all);
    }

    const tree = build(focus, 0, new Set(), true);

    /* Siblings (through any set of parents) in birth order: older ones before the focus
       person, younger ones after them and their partners. */
    const order = [...new Set(ix.parents(focus).flatMap(u => FT.children(t, u)))];
    const at = order.indexOf(focus), older = order.slice(0, Math.max(0, at)), younger = order.slice(at + 1);
    const row = tree.cards.filter(c => c.d === 0);
    const low = Math.min(...row.map(c => c.b)), high = Math.max(...row.map(c => c.b)) + B;
    const beside = new Map();
    const sib = (id, b) => { card(tree, id, b, 0, { more: ix.unions(id).length > 0 }); beside.set(id, b + B / 2); };
    older.forEach((id, i) => sib(id, low - (older.length - i) * (B + SG)));
    younger.forEach((id, i) => sib(id, high + SG + i * (B + SG)));

    const joined = new Set(), wanted = [];
    if (up > 0) for (const u of ix.parents(focus).filter(u => u.partners.length)) {
      const kids = u.children.filter(c => c === focus || beside.has(c)).map(c => ({ id: c, b: c === focus ? B / 2 : beside.get(c) }));
      kids.forEach(c => joined.add(c.id));
      wanted.push({ u, kids });
    }
    above(tree, wanted, 1, new Set());
    for (const [id, b] of beside) if (!joined.has(id)) // parents not recorded or not shown
      line(tree, [[b, 0], [b, -GY / 2], [B / 2, -GY / 2], [B / 2, 0]]);

    const nodes = tree.cards.map(({ b, d, ...n }) => Object.assign(n, across ? { x: d, y: b } : { x: b, y: d }));
    const links = tree.links.map(l => {
      const pts = l.pts.map(([b, d]) => across ? [d, b] : [b, d]);
      let path = 'M' + pts[0], [x, y] = pts[0];
      for (const [nx, ny] of pts.slice(1)) {
        if (ny !== y) path += 'V' + ny;
        if (nx !== x) path += 'H' + nx;
        x = nx; y = ny;
      }
      return { d: path, cls: l.cls };
    });
    return { nodes, links, W, H };
  }

  let svg, g, edges, people, zoom, last, pick, defs, size;
  const initials = p => [p.given, p.surname].filter(Boolean).map(s => Array.from(s)[0]).join('').toUpperCase() || '?';
  const ms = n => matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : n;

  /* A name on up to two lines, shortened only if it still does not fit. */
  const ruler = document.createElement('canvas').getContext('2d');
  function wrap(text, max) {
    ruler.font = '600 12.5px -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif';
    const fits = s => ruler.measureText(s).width <= max;
    const cut = s => { if (fits(s)) return s; const c = Array.from(s); while (c.length > 1 && !fits(c.join('') + '…')) c.pop(); return c.join('') + '…'; };
    const words = text.split(/\s+/).filter(Boolean);
    let first = words.shift() || '';
    while (words.length && fits(first + ' ' + words[0])) first += ' ' + words.shift();
    return words.length ? [cut(first), cut(words.join(' '))] : [cut(first)];
  }

  /* People born with the same surname share a colour along one edge of their card. */
  const HUES = ['#0a84ff', '#30b158', '#ff9f0a', '#bf5af2', '#ff453a', '#40c8e0', '#d4a017', '#ff6482'];
  function branch(p) {
    const name = (p.maiden || p.surname || '').trim().toLowerCase();
    if (!name) return null;
    let h = 0;
    for (const c of name) h = (h * 31 + c.codePointAt(0)) >>> 0;
    return HUES[h % HUES.length];
  }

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

  /* Whichever arrangement shows largest in this window wins; between two that both fit
     at full size, the one covering less of it. */
  function tightest(el, t, focus, up, down, across) {
    const options = [layout(t, focus, up, down, across, false)];
    if (!across) options.push(layout(t, focus, up, down, across, true));
    const measure = ({ nodes, W, H }) => {
      const w = Math.max(...nodes.map(n => n.x)) - Math.min(...nodes.map(n => n.x)) + W;
      const h = Math.max(...nodes.map(n => n.y)) - Math.min(...nodes.map(n => n.y)) + H;
      return { scale: Math.min(1, (el.clientWidth - 40) / w, (el.clientHeight - 104) / h), area: w * h };
    };
    return options.map(o => ({ o, m: measure(o) }))
      .sort((a, b) => b.m.scale - a.m.scale || a.m.area - b.m.area)[0].o;
  }

  function draw(el, t, focus, selected, up, down, across, onPick, photo) {
    pick = onPick;
    if (!svg || !el.contains(svg.node())) {
      el.textContent = '';
      svg = d3.select(el).append('svg').attr('class', 'treesvg');
      defs = svg.append('defs');
      defs.append('clipPath').attr('id', 'avatarclip').append('circle');
      g = svg.append('g');
      edges = g.append('g'); people = g.append('g');
      zoom = d3.zoom().scaleExtent([0.08, 2.5]).on('zoom', e => g.attr('transform', e.transform));
      svg.call(zoom).on('dblclick.zoom', null);
    }
    const { nodes, links, W, H } = tightest(el, t, focus, up, down, across);
    last = nodes; size = { W, H };
    const face = across ? { x: 34, y: H / 2, r: 24 } : { x: W / 2, y: 36, r: 27 };
    defs.select('circle').attr('cx', face.x).attr('cy', face.y).attr('r', face.r);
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
        c.append('rect').attr('class', 'box').attr('rx', 14);
        c.append('rect').attr('class', 'branch').attr('rx', 2);
        c.append('circle').attr('class', 'avatar');
        c.append('text').attr('class', 'ini').attr('text-anchor', 'middle');
        c.append('image').attr('preserveAspectRatio', 'xMidYMid slice').attr('clip-path', 'url(#avatarclip)');
        c.append('text').attr('class', 'nm');
        c.append('text').attr('class', 'yr');
        c.append('text').attr('class', 'more').attr('text-anchor', 'end');
        e.append('title');
        return e.style('opacity', 0).call(x => x.transition().delay(ms(140)).duration(ms(260)).style('opacity', 1));
      },
      update => update.call(x => x.interrupt().style('opacity', 1).transition().duration(ms(420)).ease(d3.easeCubicInOut).attr('transform', place)),
      exit => exit.attr('class', 'leaving').transition().duration(ms(160)).style('opacity', 0).remove());

    const who = d => t.people[d.id];
    n.attr('class', d => 'person' + (d.focus ? ' focus' : '') + (d.id === selected ? ' sel' : '') + ' sex-' + (who(d).sex || 'u'))
      .attr('aria-label', d => FT.name(who(d)));
    n.select('.box').attr('width', W).attr('height', H);
    n.select('.branch').attr('x', across ? 0 : 24).attr('y', across ? 14 : 0)
      .attr('width', across ? 4 : W - 48).attr('height', across ? H - 28 : 4)
      .style('fill', d => branch(who(d))).style('display', d => branch(who(d)) ? null : 'none');
    n.select('.avatar').attr('cx', face.x).attr('cy', face.y).attr('r', face.r);
    n.select('.ini').attr('x', face.x).attr('y', face.y + 5).text(d => initials(who(d)));
    n.select('image').attr('x', face.x - face.r).attr('y', face.y - face.r).attr('width', face.r * 2).attr('height', face.r * 2)
      .each(function (d) {
        const url = photo && who(d).photo && photo(who(d).photo);
        d3.select(this).attr('href', url || null).style('display', url ? null : 'none');
      });
    n.each(function (d) {
      const p = who(d), years = FT.lifespan(p), lines = wrap(FT.name(p), across ? W - 78 : W - 12);
      const x = across ? 66 : W / 2, anchor = across ? 'start' : 'middle';
      // the name and years are centred in the room beside or below the picture
      const rows = lines.length + (years ? 1 : 0);
      let y = across ? H / 2 - (rows - 1) * 7.5 + 4 : 90 - (rows - 1) * 7.5 + 4;
      const nm = d3.select(this).select('.nm').attr('text-anchor', anchor);
      nm.selectAll('tspan').data(lines).join('tspan').attr('x', x).attr('y', (l, i) => y + i * 15).text(l => l);
      d3.select(this).select('.yr').attr('x', x).attr('y', y + lines.length * 15).attr('text-anchor', anchor).text(years);
    });
    n.select('.more').attr('x', W - 8).attr('y', H - 7).text(d => d.more ? '+' : '');
    n.select('title').text(d => FT.name(who(d)));
  }

  /* fit: shrink until everything shows. Otherwise show it all if it stays readable,
     and if not, keep the focus person in view without wasting space at the edges. */
  function center(el, fit, instant) {
    if (!svg || !el.contains(svg.node()) || !last) return;
    const full = el.clientWidth, h = el.clientHeight - 64; // the toolbar sits along the bottom
    // keep clear of the person panel when it covers part of a wide window
    const panel = document.querySelector('#drawer.on');
    const w = panel && full > 900 ? full - panel.offsetWidth - 12 : full;
    if (!w) return;
    const { W, H } = size, f = last.find(n => n.focus) || last[0];
    const x0 = Math.min(...last.map(n => n.x)), x1 = Math.max(...last.map(n => n.x)) + W;
    const y0 = Math.min(...last.map(n => n.y)), y1 = Math.max(...last.map(n => n.y)) + H;
    const all = Math.min((w - 40) / (x1 - x0), (h - 40) / (y1 - y0));
    const k = fit ? Math.min(1.2, all) : Math.max(w < 700 ? 0.65 : 0.75, Math.min(1, all));
    const along = (lo, hi, room, mid) => (hi - lo) * k <= room - 32 ? room / 2 - k * (lo + hi) / 2 :
      Math.max(room - 16 - k * hi, Math.min(16 - k * lo, room / 2 - k * mid));
    const to = d3.zoomIdentity.translate(along(x0, x1, w, f.x + W / 2), along(y0, y1, h, f.y + H / 2)).scale(k);
    if (instant) svg.call(zoom.transform, to);
    else svg.transition().duration(ms(480)).ease(d3.easeCubicInOut).call(zoom.transform, to);
  }
  const zoomBy = k => svg && svg.transition().duration(ms(220)).call(zoom.scaleBy, k);

  window.TreeView = { draw, center, zoomBy, layout };
})();
