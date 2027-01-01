/* node test/model.test.js */
const assert = require('assert');
const FT = require('../js/model.js');

/* A synthetic family: every child born into generation n may marry and have children. */
function family(size) {
  const t = FT.empty();
  let i = 0, seed = 7;
  const rnd = n => (seed = (seed * 48271) % 2147483647) % n;
  const add = (sex, born) => FT.addPerson(t, { given: 'P' + i++, surname: 'S' + rnd(40), sex, birth: String(born) }).id;
  const queue = [{ id: add('m', 1700), born: 1700 }];
  while (queue.length && i < size) {
    const { id, born } = queue.shift();
    const mate = add('f', born);
    assert.strictEqual(FT.addPartner(t, id, mate), null);
    const union = FT.index(t).unions(id)[0];
    for (let k = 2 + rnd(4); k > 0 && i < size; k--) {
      const c = add(rnd(2) ? 'm' : 'f', born + 25);
      union.children.push(c);
      queue.push({ id: c, born: born + 25 });
    }
  }
  return t;
}

const t = family(5000);
assert.strictEqual(FT.sorted(t).length, 5000);

const s = FT.empty();
const [a, b, c] = ['A', 'B', 'C'].map(n => FT.addPerson(s, { given: n }).id);
assert.strictEqual(FT.addParent(s, b, a), null);
assert.strictEqual(FT.addParent(s, c, b), null);
assert.ok(FT.addParent(s, a, c), 'no one can be their own ancestor');
assert.ok(FT.addChild(s, c, a, null));
assert.ok(FT.addSibling(s, c, a));
FT.removePerson(s, b);
assert.strictEqual(Object.keys(s.unions).length, 0, 'emptied families are removed');
console.log('model tests passed');
module.exports = family;

/* Two parents at once, and parents of other kinds. */
const Family = require('../js/family.js'), Gedcom = require('../js/gedcom.js');
const k = FT.empty();
const who = (given, sex, extra) => FT.addPerson(k, Object.assign({ given, surname: 'Rao', sex }, extra)).id;
const [gm, gd, mum, dad, me, sis, uncle, cousin, wife, wmum, step, adoptive] = [
  who('Gita', 'f'), who('Gopal', 'm'), who('Mira', 'f', { maiden: 'Shah' }), who('Dev', 'm'), who('Me', 'm', { birth: '12 Mar 1990', notes: 'line one\nline two @ home ' + 'x'.repeat(500), sources: 'Birth certificate\nAunt' }),
  who('Sis', 'f'), who('Uma', 'm'), who('Chi', 'f'), who('Wen', 'f'), who('Wilma', 'f'), who('Stan', 'm'), who('Ada', 'f')];
assert.strictEqual(FT.addParents(k, dad, [gm, gd]), null);
assert.strictEqual(FT.addParents(k, me, [mum, dad]), null);
assert.strictEqual(FT.addSibling(k, me, sis), null);
assert.strictEqual(FT.addChild(k, gm, uncle, FT.index(k).unions(gm)[0].id), null);
assert.strictEqual(FT.addChild(k, uncle, cousin, null), null);
assert.strictEqual(FT.addPartner(k, me, wife), null);
assert.strictEqual(FT.addParents(k, wife, [wmum]), null);
assert.ok(FT.addParents(k, me, [step, adoptive]), 'only two birth parents');
assert.strictEqual(FT.addParents(k, me, [adoptive], 'adoptive'), null);
assert.strictEqual(FT.index(k).parents(me).length, 2);
assert.ok(FT.index(k).birth(me).partners.includes(mum), 'birth parents come first');
assert.ok(FT.addParents(k, gm, [me], 'adoptive'), 'loops are refused through any kind of parent');
const rel = (a, b) => Family.relate(k, a, b).text;
assert.strictEqual(rel(me, mum), 'mother');
assert.strictEqual(rel(me, gd), 'grandfather');
assert.strictEqual(rel(gd, me), 'grandson');
assert.strictEqual(rel(me, sis), 'sister');
assert.strictEqual(rel(me, uncle), 'uncle');
assert.strictEqual(rel(uncle, me), 'nephew');
assert.strictEqual(rel(me, cousin), 'first cousin');
assert.strictEqual(rel(me, adoptive), 'mother (through adoption)');
assert.strictEqual(rel(me, wife), 'partner');
assert.strictEqual(rel(me, wmum), 'mother-in-law');
assert.strictEqual(rel(wmum, me), 'son-in-law');
assert.strictEqual(rel(wife, sis), 'sister-in-law');
assert.strictEqual(Family.relate(k, me, step), null);
assert.strictEqual(FT.addPartner(k, mum, step), null);
assert.strictEqual(rel(me, step), 'stepfather');

assert.deepStrictEqual(Family.parseDate('12 Mar 1950'), { approx: false, y: 1950, d: 12, m: 3 });
assert.strictEqual(Family.parseDate('03/04/1950').m, undefined, 'ambiguous day and month are not guessed');
assert.strictEqual(Family.parseDate('c. 1920').approx, true);
assert.strictEqual(Family.upcoming(k, 10, new Date(2027, 2, 5))[0].years, 37);

Object.values(k.unions).find(u => u.partners.includes(mum) && u.partners.includes(dad)).date = '2 Jun 1988';
const back = Gedcom.read(Gedcom.write(k));
const B = back.tree, byName = g => Object.values(B.people).find(p => p.given === g);
assert.strictEqual(Object.keys(B.people).length, 12);
for (const f of ['birth', 'notes', 'sources']) assert.strictEqual(byName('Me')[f], k.people[me][f], f);
assert.deepStrictEqual([byName('Mira').surname, byName('Mira').maiden], ['Rao', 'Shah']);
assert.strictEqual(Object.keys(B.unions).length, Object.keys(k.unions).length);
assert.strictEqual(Family.relate(B, byName('Me').id, byName('Ada').id).text, 'mother (through adoption)');
assert.strictEqual(Object.values(B.unions).filter(u => u.date === '2 Jun 1988').length, 1);
assert.strictEqual(Gedcom.toDate('c. 1920'), 'ABT 1920');
assert.strictEqual(Gedcom.fromDate(Gedcom.toDate('spring of 1902')), 'spring of 1902');
console.log('parents, relationships, dates and GEDCOM tests passed');

/* Birth order: by date where known, by hand otherwise. */
const o = FT.empty();
const kid = (given, birth) => FT.addPerson(o, { given, birth }).id;
const pa = kid('Pa'), c1 = kid('one', '1980'), c2 = kid('two'), c3 = kid('three', '2 May 1975'), c4 = kid('four');
for (const c of [c1, c2, c3, c4]) FT.addChild(o, pa, c, null);
const fam = Object.values(o.unions)[0];
const names = () => FT.children(o, fam).map(i => o.people[i].given).join();
assert.strictEqual(names(), 'three,two,one,four');
assert.strictEqual(FT.move(o, fam, c4, -1), null);
assert.strictEqual(names(), 'three,two,four,one');
assert.strictEqual(FT.move(o, fam, c4, -1), null);
assert.strictEqual(names(), 'three,four,two,one');
assert.strictEqual(FT.move(o, fam, c2, -1), null);
assert.strictEqual(names(), 'three,two,four,one');
o.people[c2].birth = '1990';
assert.strictEqual(names(), 'three,one,four,two');
assert.ok(FT.move(o, fam, c3, -1), 'already first');
assert.ok(!FT.canMove(o, fam, c1, -1) || o.people[FT.children(o, fam)[0]].birth === undefined);
console.log('birth order tests passed');
