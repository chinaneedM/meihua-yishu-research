// Original trigram number minus one encodes inverted lines from bottom to top.
import assert from "node:assert/strict";
const slots=Array.from({length:12},()=>new Map());
const branch="子丑寅卯辰巳午未申酉戌亥";
for (let i=0;i<12;i++) {
  for (let q=1;q<=24;q++) {
    const upper=(q-1)%8, lower=(q+i)%8, line=(q+i)%6;
    const body=line<3?upper:lower, use=line<3?lower:upper;
    const changed=use^(4>>(line%3));
    const key=body*8+changed;
    assert(!slots[i].has(key));
    slots[i].set(key,[upper+1,lower+1,line+1].join("/"));
  }
}
const conflict=Array(12).fill(0), witness=[];
for(let i=0;i<12;i++) for(let j=0;j<i;j++) {
  for(const [k,v] of slots[i]) if(slots[j].has(k) && slots[j].get(k)!==v) {
    conflict[i]|=1<<j;
    witness.push([branch[j]+branch[i],Math.floor(k/8)+1,k%8+1,slots[j].get(k),v]);
    break;
  }
}
let count=0,equal=0;
const valid=[],groups=[0,0,0,0];
function enumerate(i,used,ok) {
  if(used+12-i<4) return;
  if(i===12) {
    count++;
    if(groups.every(x=>x.toString(2).replaceAll("0","").length===3)) equal++;
    if(ok) valid.push(groups.map(x=>Array.from(branch).filter((_,i)=>x&(1<<i)).join("")));
    return;
  }
  for(let k=0;k<Math.min(4,used+1);k++) {
    const safe=ok && !(groups[k]&conflict[i]);
    groups[k]|=1<<i;
    enumerate(i+1,Math.max(used,k+1),safe);
    groups[k]^=1<<i;
  }
}
enumerate(0,0,true);
assert.equal(count,611501);
assert.equal(equal,15400);
assert.equal(valid.length,2);
assert.deepEqual(valid.filter(g=>g.every(x=>x.length===3)),[["子辰申","丑巳酉","寅午戌","卯未亥"]]);
const d={count,equal,valid,conflicts:witness.length};
if(process.argv.includes("--witnesses")) d.witnesses=witness;
console.log(JSON.stringify(d));
