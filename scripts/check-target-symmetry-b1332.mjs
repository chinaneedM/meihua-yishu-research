// Bit 0 is the bottom line. No hexagram tables or Python implementation needed.
import assert from "node:assert/strict";
const triples = x => [0,1,2,3].map(k => (x >> k) & 7);
const pop = (x, m) => triples(x).filter(t => (t & m) === m).length;
const count = (x, t) => triples(x).filter(v => v === t).length;
const sig = x => triples(x).sort().join("");
const rev = x => [...x.toString(2).padStart(6,"0")].reverse().join("");
const mirror = x => x === parseInt(rev(x), 2);
const audit = {sameColumns:0, sameAdjacent:0, sameOuter:0, pairs:0,
               symmetric:[], sameBody:[]};
for (let x = 0; x < 64; x++) {
  const boundary = t => +( (x & 3) === t ) - +( (x >> 4) === t );
  assert.equal(count(x,4) - count(x,1), boundary(0));
  assert.equal(count(x,3) - count(x,6), boundary(3));
  for (let i = 0; i < 6; i++) for (let j = i+1; j < 6; j++) {
    const a = x ^ (1<<i), b = x ^ (1<<j);
    const eq = mask => pop(a,mask) === pop(b,mask);
    const full = sig(a) === sig(b);
    const mid = i === 2 && j === 3;
    const same = k => ((x>>k)&1) === ((x>>(5-k))&1);
    const one = [1,2,4].every(eq);
    const adjacent = one && eq(3);
    const outer = adjacent && eq(5);
    assert.equal(one, mid && same(2));
    assert.equal(adjacent, one && same(1));
    assert.equal(outer, adjacent && same(0));
    assert.equal(full, mid && mirror(x));
    audit.pairs++;
    audit.sameColumns += +one;
    audit.sameAdjacent += +adjacent;
    audit.sameOuter += +outer;
    if (full) {
      audit.symmetric.push(rev(x));
      if ((x&7) === (x>>3)) audit.sameBody.push(rev(x));
    }
  }
}
assert.deepEqual([audit.pairs,audit.sameColumns,audit.sameAdjacent,
                  audit.sameOuter,audit.sameBody.length],[960,32,16,8,4]);
console.log(JSON.stringify(audit));
