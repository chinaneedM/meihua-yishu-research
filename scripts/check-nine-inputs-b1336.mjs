// Compute from input labels. Bottom line is the least significant bit.
import assert from 'node:assert/strict';
const labels = [8,4,6,2,7,3,5,1];
const val = x => 8 - ((x&1)*4 + (x&2) + (x>>2));
for (let t=0;t<8;t++) assert.equal(val(t),labels[t]);
const tri = n => [7,3,5,1,6,2,4,0][(n-1)%8];
const index = [new Map(),new Map()];
function add(mode,upper,lower,total,hour) {
  const start = (upper<<3)+lower;
  const n = (total-1)%6;
  const end = start ^ (1<<n);
  const sum = val(upper)+val(lower)+val((start>>1)&7)+val((start>>2)&7)+val(end>>3)+val(end&7);
  const key = [end,sum,hour].join('/');
  const code = start*8+n;
  const m = index[mode];
  if (m.has(key)) assert.equal(m.get(key).code,code);
  else m.set(key,{code,count:0});
  m.get(key).count++;
}
for(let hr=1;hr<=12;hr++){
  for(let up=1;up<=8;up++) for(let lo=1;lo<=8;lo++)
    add(0,tri(up),tri(lo),up+lo+hr,hr);
  for(let year=1;year<=12;year++) for(let month=1;month<=12;month++) for(let day=1;day<=30;day++){
    const date=year+month+day;
    add(1,tri(date),tri(date+hr),date+hr,hr);
  }
}
assert.deepEqual(index.map(x=>x.size),[768,288]);
const rows=[];
let same=0;
for(const [key,left] of index[0]){
  const right=index[1].get(key);
  if(!right) continue;
  if (left.code===right.code) {same++;continue;}
  assert.equal(left.code%8,2);
  assert.equal(right.code%8,3);
  const [end,sum,hr]=key.split('/').map(Number);
  rows.push([val(end>>3),val(end&7),hr,right.count,sum]);
}
assert.equal(rows.length,9);
assert.equal(same,48);
console.log(JSON.stringify(rows.sort((a,b)=>a[2]-b[2])));
