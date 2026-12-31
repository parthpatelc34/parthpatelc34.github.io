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
