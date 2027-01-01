// Independent forward enumeration. Three bits are ordered from the bottom line.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { deepStrictEqual, strictEqual } from 'node:assert';

const shapes = [7,6,5,4,3,2,1,0];
const assignments = new Uint8Array(8);
const inverse = new Uint8Array(8);
const rows = [];
let tables = 0;
function cast(before, hour, target) {
  const total=before+hour;
  const x = (inverse[(total-1)%8]<<3) | inverse[(before-1)%8];
  const changed = x ^ (1 << (5-(total-1)%6));
  if (changed !== target) return -1;
  return assignments[x&7]+assignments[x>>3]+assignments[(x>>1)&7]+assignments[(x>>2)&7]+
         assignments[changed&7]+assignments[changed>>3];
}
function examine() {
  tables++;
  for (let d=1; d<=24; d++) for (let w=1; w<=12; w++) {
    const t=cast(d+6,w,0b011000); // lower Xun, upper Kun
    if (t < 0) continue;
    const a=cast(d+4,w,0b100100);
    if (a < 0) continue;
    for (let k=1; k<=24; k++) {
      const b=cast(d+k,w,0b110011);
      if (b >= 0) rows.push([k,d,w,shapes.map(x=>assignments[x]).join(''),t,a,b].join(','));
    }
  }
}
function visit(index,mask) {
  if (index===8) {examine();return;}
  for (const x of shapes) if (!(mask & (1<<x))) {
    assignments[x] = index+1;
    inverse[index]=x;
    visit(index+1,mask | (1<<x));
  }
}
visit(0,0);
strictEqual(tables,40320);
const sorted=rows.sort();
strictEqual(new Set(sorted).size,rows.length);
const result={count:rows.length,digest:createHash('sha256').update(sorted.join('\n')).digest('hex'),
  matching:sorted.filter(r=>/,29,(22|27),31$/.test(r))};
if (process.argv.includes('--rows')) console.log(sorted.join('\n'));
else {
  const file=new URL('../docs/HOUSE-ALL-ADDENDS-B1295.json',import.meta.url);
  deepStrictEqual(result,JSON.parse(readFileSync(file,'utf8')).data.forward);
  console.log(JSON.stringify(result));
}
