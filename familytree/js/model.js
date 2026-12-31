/* Family data model. No DOM here, so it also runs under Node for tests.
   tree = { v:1, people:{id:person}, unions:{id:{id,partners:[≤2],children:[],date}}, focus }
   A person is a child in at most one union (one set of parents). */
(function (root) {
  'use strict';
  const uid = p => p + Date.now().toString(36).slice(-5) + Math.random().toString(36).slice(2, 7);
  const FIELDS = ['given', 'surname', 'maiden', 'sex', 'birth', 'birthPlace', 'death', 'deathPlace', 'deceased', 'notes'];

  const empty = () => ({ v: 1, people: {}, unions: {}, focus: null });

  /* Indexes are rebuilt after any change; building them is linear in the tree size. */
  function index(t) {
    const parentOf = new Map(), unionsOf = new Map();
    for (const u of Object.values(t.unions)) {
      for (const c of u.children) parentOf.set(c, u);
      for (const p of u.partners) {
        if (!unionsOf.has(p)) unionsOf.set(p, []);
        unionsOf.get(p).push(u);
      }
    }
    return { parentOf, unionsOf, unions: id => unionsOf.get(id) || [] };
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

  function ancestors(t, id, ix = index(t)) {
    const seen = new Set(), stack = [id];
    while (stack.length) {
      const u = ix.parentOf.get(stack.pop());
      if (u) for (const p of u.partners) if (!seen.has(p)) { seen.add(p); stack.push(p); }
    }
    return seen;
  }

  /* Link operations. Each returns an error string, or null on success. */
  function addParent(t, childId, parentId) {
    const ix = index(t);
    if (childId === parentId || ancestors(t, parentId, ix).has(childId)) return 'That would make someone their own ancestor.';
    const u = ix.parentOf.get(childId);
    if (!u) {
      const own = ix.unions(parentId).find(x => x.partners.length === 1);
      if (own) own.children.push(childId); else newUnion(t, [parentId], [childId]);
      return null;
    }
    if (u.partners.includes(parentId)) return 'Already a parent.';
    if (u.partners.length >= 2) return 'This person already has two parents.';
    u.partners.push(parentId);
    return null;
  }

  /* shareUnion: id of a one-parent family whose children are also the new partner's. */
  function addPartner(t, id, partnerId, shareUnion) {
    const ix = index(t);
    if (id === partnerId) return 'A person cannot be their own partner.';
    if (ix.unions(id).some(u => u.partners.includes(partnerId))) return 'Already partners.';
    const u = shareUnion && t.unions[shareUnion];
    if (u && u.partners.length === 1) {
      if (u.children.some(c => c === partnerId || ancestors(t, partnerId, ix).has(c))) return 'That would make someone their own ancestor.';
      u.partners.push(partnerId);
    } else newUnion(t, [id, partnerId], []);
    return null;
  }

  /* unionId: an existing family of parentId, or null for "no other parent recorded". */
  function addChild(t, parentId, childId, unionId) {
    const ix = index(t);
    let u = unionId ? t.unions[unionId] : ix.unions(parentId).find(x => x.partners.length === 1);
    const parents = u ? u.partners : [parentId];
    if (parents.includes(childId) || parents.some(p => ancestors(t, p, ix).has(childId))) return 'That would make someone their own ancestor.';
    if (ix.parentOf.has(childId)) return 'This person already has parents recorded.';
    if (!u) u = newUnion(t, [parentId], []);
    u.children.push(childId);
    return null;
  }

  function addSibling(t, id, sibId) {
    const ix = index(t);
    if (id === sibId) return 'A person cannot be their own sibling.';
    if (ix.parentOf.has(sibId)) return 'This person already has parents recorded.';
    const u = ix.parentOf.get(id);
    if (u && u.partners.some(p => p === sibId || ancestors(t, p, ix).has(sibId))) return 'That would make someone their own ancestor.';
    if (!u && ancestors(t, id, ix).has(sibId)) return 'That would make someone their own ancestor.';
    if (u) u.children.push(sibId); else newUnion(t, [], [id, sibId]);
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
      u.children = u.children.filter(x => x !== id);
    }
    prune(t);
    if (t.focus === id) t.focus = Object.keys(t.people)[0] || null;
  }

  function unlink(t, unionId, personId) {
    const u = t.unions[unionId];
    if (!u) return;
    u.partners = u.partners.filter(x => x !== personId);
    u.children = u.children.filter(x => x !== personId);
    prune(t);
  }

  function warnings(t, id, ix = index(t)) {
    const p = t.people[id], out = [], b = year(p.birth), d = year(p.death);
    if (b && d && d < b) out.push('Death year is before birth year.');
    if (b && d && d - b > 115) out.push('Lifespan is over 115 years.');
    const u = ix.parentOf.get(id);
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

  const api = { FIELDS, empty, uid, index, addPerson, updatePerson, addParent, addPartner, addChild, addSibling,
    removePerson, unlink, warnings, ancestors, sorted, name, year, lifespan };
  if (typeof module !== 'undefined') module.exports = api; else root.FT = api;
})(this);
