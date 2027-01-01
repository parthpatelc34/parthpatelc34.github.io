/* Family data model. No DOM here, so it also runs under Node for tests.
   tree = { v:1, people:{id:person}, unions:{id:{id,partners:[≤2],children:[],date}}, focus }
   A union may carry kinds:{childId:'adoptive'|'step'|'foster'}; no entry means birth.
   A person has at most one set of birth parents, and any number of the other kinds. */
(function (root) {
  'use strict';
  const uid = p => p + Date.now().toString(36).slice(-5) + Math.random().toString(36).slice(2, 7);
  const FIELDS = ['given', 'surname', 'maiden', 'sex', 'birth', 'birthPlace', 'death', 'deathPlace', 'deceased', 'notes', 'sources', 'photo'];
  const KINDS = { birth: '', adoptive: 'Adoptive', step: 'Step', foster: 'Foster' };
  const kindOf = (u, childId) => (u.kinds && u.kinds[childId]) || 'birth';

  const empty = () => ({ v: 1, people: {}, unions: {}, focus: null });

  /* Indexes are rebuilt after any change; building them is linear in the tree size.
     parentOf: the main set of parents (birth if known). parentsOf: every set. */
  function index(t) {
    const parentOf = new Map(), parentsOf = new Map(), unionsOf = new Map();
    const push = (map, k, v) => { if (!map.has(k)) map.set(k, []); map.get(k).push(v); };
    for (const u of Object.values(t.unions)) {
      for (const c of u.children) {
        push(parentsOf, c, u);
        if (!parentOf.has(c) || kindOf(u, c) === 'birth') parentOf.set(c, u);
      }
      for (const p of u.partners) push(unionsOf, p, u);
    }
    for (const [c, list] of parentsOf) list.sort((a, b) => (kindOf(b, c) === 'birth') - (kindOf(a, c) === 'birth'));
    const birth = id => { const u = parentOf.get(id); return u && kindOf(u, id) === 'birth' ? u : undefined; };
    return { parentOf, parentsOf, unionsOf, birth, parents: id => parentsOf.get(id) || [], unions: id => unionsOf.get(id) || [] };
  }

  function addPerson(t, data) {
    const p = { id: uid('p') };
    for (const f of FIELDS) if (data[f]) p[f] = data[f];
    t.people[p.id] = p;
    if (!t.focus) t.focus = p.id;
    return p;
  }

  function updatePerson(t, id, data) {
    const p = t.people[id];
    for (const f of FIELDS) { if (data[f]) p[f] = data[f]; else delete p[f]; }
  }

  function newUnion(t, partners, children) {
    const u = { id: uid('u'), partners, children };
    t.unions[u.id] = u;
    return u;
  }

  const name = p => p ? [p.given, p.surname].filter(Boolean).join(' ') || 'Unnamed' : '';
  const year = s => { const m = /(1[0-9]{3}|20[0-9]{2})/.exec(s || ''); return m ? +m[1] : null; };
  const lifespan = p => {
    const b = year(p.birth), d = year(p.death);
    if (b && d) return b + '–' + d;
    if (b) return p.deceased || p.death ? b + '–?' : 'b. ' + b;
    if (d) return 'd. ' + d;
    return '';
  };

  /* Children in birth order. Those with a birth date are kept in date order; the rest
     stay wherever they have been placed in the stored list. */
  const dateKey = p => {
    const s = (p && p.birth) || '', y = year(s);
    if (!y) return null;
    const m = /[a-z]{3}/i.exec(s.replace(/\b(abt|about|circa|bef|before|aft|after|est)\b/gi, ''));
    const month = m ? 'janfebmaraprmayjunjulaugsepoctnovdec'.indexOf(m[0].toLowerCase()) / 3 + 1 : 0;
    const iso = /\d{4}-(\d\d)-(\d\d)/.exec(s), day = /\b(\d{1,2})\b/.exec(s);
    return y * 10000 + (iso ? +iso[1] * 100 + +iso[2] : Math.max(0, month) * 100 + (day ? +day[1] : 0));
  };
  function children(t, u) {
    const dated = u.children.filter(id => dateKey(t.people[id]) !== null)
      .sort((a, b) => dateKey(t.people[a]) - dateKey(t.people[b]));
    let i = 0;
    return u.children.map(id => dateKey(t.people[id]) === null ? id : dated[i++]);
  }
  /* Whether a child can move one place earlier (-1) or later (+1): not past another by date. */
  function canMove(t, u, id, by) {
    const list = children(t, u), i = list.indexOf(id), other = list[i + by];
    return i >= 0 && other !== undefined && (dateKey(t.people[id]) === null || dateKey(t.people[other]) === null);
  }
  function move(t, u, id, by) {
    if (!canMove(t, u, id, by)) return 'Birth dates already set that order.';
    const list = children(t, u), i = list.indexOf(id);
    [list[i], list[i + by]] = [list[i + by], list[i]];
    u.children = list;
    return null;
  }

  function ancestors(t, id, ix = index(t)) {
    const seen = new Set(), stack = [id];
    while (stack.length) {
      for (const u of ix.parents(stack.pop())) for (const p of u.partners) if (!seen.has(p)) { seen.add(p); stack.push(p); }
    }
    return seen;
  }

  /* Link operations. Each returns an error string, or null on success. */
  const LOOP = 'That would make someone their own ancestor.';
  const HAS_PARENTS = 'This person already has birth parents recorded.';
  function link(u, childId, kind) {
    if (!u.children.includes(childId)) u.children.push(childId);
    if (kind !== 'birth') (u.kinds || (u.kinds = {}))[childId] = kind;
  }
  function detach(u, childId) {
    u.children = u.children.filter(x => x !== childId);
    if (u.kinds) delete u.kinds[childId];
  }

  /* One or two parents of the same kind, added together. */
  function addParents(t, childId, parentIds, kind = 'birth') {
    const ix = index(t), ids = [...new Set(parentIds)];
    if (!ids.length) return 'Add at least one parent.';
    if (ids.length !== parentIds.length) return 'The two parents must be different people.';
    if (ids.length > 2) return 'Add at most two parents at a time.';
    if (ids.some(p => p === childId || ancestors(t, p, ix).has(childId))) return LOOP;
    if (ix.parents(childId).some(u => u.partners.some(p => ids.includes(p)))) return 'Already a parent.';
    const both = Object.values(t.unions).find(u => u.partners.length === ids.length && ids.every(p => u.partners.includes(p)));
    const known = kind === 'birth' && ix.birth(childId);
    if (known) { // brothers and sisters may already hang from this record
      if (known.partners.length + ids.length > 2) return 'This person already has two birth parents.';
      known.partners.push(...ids);
      return null;
    }
    if (both) link(both, childId, kind);
    else link(newUnion(t, ids, []), childId, kind);
    return null;
  }
  const addParent = (t, childId, parentId, kind) => addParents(t, childId, [parentId], kind);

  /* shareUnion: id of a one-parent family whose children are also the new partner's. */
  function addPartner(t, id, partnerId, shareUnion) {
    const ix = index(t);
    if (id === partnerId) return 'A person cannot be their own partner.';
    if (ix.unions(id).some(u => u.partners.includes(partnerId))) return 'Already partners.';
    const u = shareUnion && t.unions[shareUnion];
    if (u && u.partners.length === 1) {
      if (u.children.some(c => c === partnerId || ancestors(t, partnerId, ix).has(c))) return LOOP;
      u.partners.push(partnerId);
    } else newUnion(t, [id, partnerId], []);
    return null;
  }

  /* unionId: an existing family of parentId, or null for "no other parent recorded". */
  function addChild(t, parentId, childId, unionId, kind = 'birth') {
    const ix = index(t);
    let u = unionId ? t.unions[unionId] : ix.unions(parentId).find(x => x.partners.length === 1);
    const parents = u ? u.partners : [parentId];
    if (parents.includes(childId) || parents.some(p => ancestors(t, p, ix).has(childId))) return LOOP;
    if (ix.parents(childId).some(x => x.partners.includes(parentId))) return 'Already a child of this person.';
    if (kind === 'birth' && ix.birth(childId)) return HAS_PARENTS;
    if (!u) u = newUnion(t, [parentId], []);
    link(u, childId, kind);
    return null;
  }

  function addSibling(t, id, sibId) {
    const ix = index(t);
    if (id === sibId) return 'A person cannot be their own sibling.';
    if (ix.birth(sibId)) return HAS_PARENTS;
    const u = ix.birth(id);
    if (u && u.partners.some(p => p === sibId || ancestors(t, p, ix).has(sibId))) return LOOP;
    if (!u && (ancestors(t, id, ix).has(sibId) || ancestors(t, sibId, ix).has(id))) return LOOP;
    if (u) link(u, sibId, 'birth'); else newUnion(t, [], [id, sibId]);
    return null;
  }

  /* A family record is only worth keeping if it still links two people. */
  function prune(t) {
    for (const u of Object.values(t.unions))
      if (u.partners.length + u.children.length < 2) delete t.unions[u.id];
  }

  function removePerson(t, id) {
    delete t.people[id];
    for (const u of Object.values(t.unions)) {
      u.partners = u.partners.filter(x => x !== id);
      detach(u, id);
    }
    prune(t);
    if (t.focus === id) t.focus = Object.keys(t.people)[0] || null;
  }

  function unlink(t, unionId, personId) {
    const u = t.unions[unionId];
    if (!u) return;
    u.partners = u.partners.filter(x => x !== personId);
    detach(u, personId);
    prune(t);
  }

  function warnings(t, id, ix = index(t)) {
    const p = t.people[id], out = [], b = year(p.birth), d = year(p.death);
    if (b && d && d < b) out.push('Death year is before birth year.');
    if (b && d && d - b > 115) out.push('Lifespan is over 115 years.');
    const u = ix.birth(id);
    if (b && u) for (const pid of u.partners) {
      const par = t.people[pid], pb = year(par.birth);
      if (pb && b - pb < 12) out.push('Born less than 12 years after parent ' + name(par) + '.');
    }
    const key = x => name(x).toLowerCase().trim();
    const twin = Object.values(t.people).find(x => x.id !== id && key(x) === key(p) && (!b || !year(x.birth) || year(x.birth) === b));
    if (twin) out.push('Possible duplicate: another ' + name(twin) + (twin.birth ? ' (' + twin.birth + ')' : '') + ' is in this tree.');
    return out;
  }

  const sorted = t => Object.values(t.people).sort((a, b) =>
    (a.surname || '').localeCompare(b.surname || '') || (a.given || '').localeCompare(b.given || '') || a.id.localeCompare(b.id));

  const api = { FIELDS, KINDS, kindOf, children, canMove, move, empty, uid, index, newUnion, link, addPerson, updatePerson, addParent, addParents, addPartner, addChild, addSibling,
    removePerson, unlink, warnings, ancestors, sorted, name, year, lifespan };
  if (typeof module !== 'undefined') module.exports = api; else root.FT = api;
})(this);
