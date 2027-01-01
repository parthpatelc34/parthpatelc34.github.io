/* Dates, anniversaries and "how are these two related". No DOM, so it runs under Node too. */
(function (root) {
  'use strict';
  const FT = typeof module !== 'undefined' ? require('./model.js') : root.FT;
  const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];

  /* Free-text date to {y, m, d, approx}; anything unclear is left out rather than guessed. */
  function parseDate(s) {
    s = String(s || '').trim().toLowerCase();
    if (!s) return null;
    const out = { approx: /^(c\.?|ca\.?|circa|abt|about|~|before|bef\.?|after|aft\.?|est\.?)(\s|\d|$)|\?/.test(s) };
    let m;
    if ((m = /\b(\d{4})-(\d{1,2})-(\d{1,2})\b/.exec(s))) Object.assign(out, { y: +m[1], m: +m[2], d: +m[3] });
    else if ((m = /\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b/.exec(s))) {
      const a = +m[1], b = +m[2];
      out.y = +m[3];
      if (a > 12) Object.assign(out, { d: a, m: b }); else if (b > 12 || a === b) Object.assign(out, { m: a, d: b }); // 03/04 could be either
    } else {
      const words = s.match(/[a-z]+|\d+/g) || [];
      for (const w of words) {
        const i = MONTHS.indexOf(w.slice(0, 3));
        if (i >= 0 && w.length >= 3) out.m = i + 1;
        else if (/^\d{4}$/.test(w)) out.y = out.y || +w;
        else if (/^\d{1,2}$/.test(w) && +w >= 1 && +w <= 31) out.d = +w;
      }
      if (!out.m) delete out.d;
    }
    if (out.m > 12 || out.d > 31) { delete out.m; delete out.d; }
    return out.y || out.m ? out : null;
  }

  /* Without a recorded death, someone born over 110 years ago is not assumed to be alive. */
  const living = (p, now = new Date()) => {
    const b = parseDate(p.birth);
    return !p.deceased && !p.death && !p.deathPlace && !(b && b.y && now.getFullYear() - b.y > 110);
  };

  /* Birthdays of living people and anniversaries of living couples in the next `days` days. */
  function upcoming(t, days = 60, now = new Date()) {
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()), out = [];
    const add = (date, type, ids) => {
      const p = parseDate(date);
      if (!p || !p.m || !p.d || p.approx) return;
      let when = new Date(today.getFullYear(), p.m - 1, p.d);
      if (when < today) when = new Date(today.getFullYear() + 1, p.m - 1, p.d);
      const away = Math.round((when - today) / 864e5);
      if (away <= days) out.push({ type, ids, away, when, years: p.y ? when.getFullYear() - p.y : null });
    };
    for (const p of Object.values(t.people)) if (living(p, now)) add(p.birth, 'birthday', [p.id]);
    for (const u of Object.values(t.unions))
      if (u.date && u.partners.length === 2 && u.partners.every(id => living(t.people[id], now))) add(u.date, 'anniversary', u.partners);
    return out.sort((a, b) => a.away - b.away);
  }

  /* ---------- relationships ---------- */
  const pick = (p, f, m, n) => p.sex === 'f' ? f : p.sex === 'm' ? m : n;
  const greats = n => n <= 0 ? '' : n <= 3 ? 'great-'.repeat(n) : `${n}× great-`;
  const ordinal = n => ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'][n - 1] || n + 'th';
  const times = n => n === 1 ? 'once' : n === 2 ? 'twice' : n + ' times';

  /* What b is to someone, given the steps each of them is below the shared ancestor. */
  function term(up, down, b) {
    if (!up) return down === 1 ? pick(b, 'daughter', 'son', 'child') : greats(down - 2) + pick(b, 'granddaughter', 'grandson', 'grandchild');
    if (!down) return up === 1 ? pick(b, 'mother', 'father', 'parent') : greats(up - 2) + pick(b, 'grandmother', 'grandfather', 'grandparent');
    if (up === 1 && down === 1) return pick(b, 'sister', 'brother', 'sibling');
    if (up === 1) return greats(down - 2) + pick(b, 'niece', 'nephew', 'niece or nephew');
    if (down === 1) return greats(up - 2) + pick(b, 'aunt', 'uncle', 'aunt or uncle');
    const removed = Math.abs(up - down);
    return `${ordinal(Math.min(up, down) - 1)} cousin` + (removed ? ` ${times(removed)} removed` : '');
  }

  /* Every ancestor of id with the shortest way up to them: Map(ancestor -> [id, …, ancestor]). */
  function lines(ix, id) {
    const seen = new Map([[id, [id]]]), queue = [id];
    for (let i = 0; i < queue.length; i++) {
      const x = queue[i];
      for (const u of ix.parents(x)) for (const p of u.partners)
        if (!seen.has(p)) { seen.set(p, [...seen.get(x), p]); queue.push(p); }
    }
    return seen;
  }

  /* Blood (or adoptive, step, foster) relationship through a shared ancestor. */
  function shared(t, ix, a, b) {
    const A = lines(ix, a), B = lines(ix, b);
    let best = null;
    for (const [id, pa] of A) {
      const pb = B.get(id);
      if (!pb) continue;
      const score = pa.length + pb.length;
      if (!best || score < best.score) best = { score, top: [id], left: pa, right: pb };
      else if (score === best.score && pa.length === best.left.length) best.top.push(id);
    }
    if (!best) return null;
    const up = best.left.length - 1, down = best.right.length - 1;
    const kinds = new Set();
    for (const path of [best.left, best.right]) for (let i = 0; i < path.length - 1; i++) {
      const u = ix.parents(path[i]).find(u => u.partners.includes(path[i + 1]));
      const k = FT.kindOf(u, path[i]);
      if (k !== 'birth') kinds.add(k);
    }
    let text = term(up, down, t.people[b]);
    // one shared parent where both have another one is a half sibling
    if (up === 1 && down === 1 && best.top.length === 1 &&
      [a, b].every(x => ix.parents(x).some(u => u.partners.includes(best.top[0]) && u.partners.length === 2))) text = 'half-' + text;
    if (kinds.size === 1 && kinds.has('step')) text = 'step-' + text;
    else if (kinds.size) text += ` (through ${[...kinds].map(k => ({ adoptive: 'adoption', foster: 'fostering', step: 'a step-parent' })[k]).join(' and ')})`;
    return { text, up, down, top: best.top, left: best.left, right: best.right };
  }

  /* Shortest chain over parent, child and partner links, for everything else. */
  function chain(ix, a, b) {
    const from = new Map([[a, null]]), queue = [a];
    for (let i = 0; i < queue.length && !from.has(b); i++) {
      const x = queue[i];
      const go = (y, how) => { if (!from.has(y)) { from.set(y, { x, how }); queue.push(y); } };
      for (const u of ix.unions(x)) { u.partners.forEach(y => go(y, 'partner')); u.children.forEach(y => go(y, 'child')); }
      for (const u of ix.parents(x)) u.partners.forEach(y => go(y, 'parent'));
    }
    if (!from.has(b)) return null;
    const steps = [];
    for (let y = b; y !== a; y = from.get(y).x) steps.unshift({ id: y, how: from.get(y).how });
    return steps;
  }

  /* "b is a's ___". Returns {text, steps:[{id, how}]} or null when nothing links them. */
  function relate(t, a, b) {
    if (a === b) return { text: 'the same person', steps: [] };
    const ix = FT.index(t);
    const blood = shared(t, ix, a, b);
    if (blood) {
      const steps = [];
      for (let i = 1; i < blood.left.length; i++) steps.push({ id: blood.left[i], how: 'parent' });
      for (let i = blood.right.length - 2; i >= 0; i--) steps.push({ id: blood.right[i], how: 'child' });
      return { text: blood.text, steps, blood };
    }
    const steps = chain(ix, a, b);
    if (!steps) return null;
    const B = t.people[b], how = steps.map(s => s.how).join(' ');
    const partners = id => ix.unions(id).flatMap(u => u.partners).filter(p => p !== id);
    let text = how === 'partner' ? 'partner' : null;
    if (!text) {
      // b married into the family: b is the partner of a's relative
      for (const p of partners(b)) {
        const r = shared(t, ix, a, p);
        if (!r) continue;
        if (r.up === 0 && r.down === 1) text = pick(B, 'daughter-in-law', 'son-in-law', 'child-in-law');
        else if (r.up === 1 && r.down === 0) text = pick(B, 'stepmother', 'stepfather', 'step-parent');
        else if (r.up === 1 && r.down === 1) text = pick(B, 'sister-in-law', 'brother-in-law', 'sibling-in-law');
        else text = `${pick(B, 'wife', 'husband', 'partner')} of their ${term(r.up, r.down, t.people[p])}`;
        break;
      }
    }
    if (!text) {
      // b is a relative of a's partner
      for (const p of partners(a)) {
        const r = shared(t, ix, p, b);
        if (!r) continue;
        if (r.up === 1 && r.down === 0) text = pick(B, 'mother-in-law', 'father-in-law', 'parent-in-law');
        else if (r.up === 1 && r.down === 1) text = pick(B, 'sister-in-law', 'brother-in-law', 'sibling-in-law');
        else if (r.up === 0 && r.down === 1) text = pick(B, 'stepdaughter', 'stepson', 'stepchild');
        else text = `partner’s ${r.text}`;
        break;
      }
    }
    if (!text && how === 'parent partner child') text = pick(B, 'stepsister', 'stepbrother', 'step-sibling');
    if (!text) text = steps.map(s => s.how).join('’s ');
    return { text, steps };
  }

  const api = { parseDate, living, upcoming, relate };
  if (typeof module !== 'undefined') module.exports = api; else root.Family = api;
})(this);
