import assert from 'node:assert/strict';
import { lookupHexagram } from '../src/hexagram-names.mjs';
import { calculateStructure } from '../src/structure.mjs';
const palaceRows=[["乾为天","天风姤","天山遁","天地否","风地观","山地剥","火地晋","火天大有"],["坎为水","水泽节","水雷屯","水火既济","泽火革","雷火丰","地火明夷","地水师"],["艮为山","山火贲","山天大畜","山泽损","火泽睽","天泽履","风泽中孚","风山渐"],["震为雷","雷地豫","雷水解","雷风恒","地风升","水风井","泽风大过","泽雷随"],["巽为风","风天小畜","风火家人","风雷益","天雷无妄","火雷噬嗑","山雷颐","山风蛊"],["离为火","火山旅","火风鼎","火水未济","山水蒙","风水涣","天水讼","天火同人"],["坤为地","地雷复","地泽临","地天泰","雷天大壮","泽天夬","水天需","水地比"],["兑为泽","泽水困","泽地萃","泽山咸","水山蹇","地山谦","雷山小过","雷泽归妹"]];
const natural=['天','泽','火','雷','风','水','山','地'];
const expectedOrder=["乾","坤","屯","蒙","需","讼","师","比","小畜","履","泰","否","同人","大有","谦","豫","随","蛊","临","观","噬嗑","贲","剥","复","无妄","大畜","颐","大过","坎","离","咸","恒","遁","大壮","晋","明夷","家人","睽","蹇","解","损","益","夬","姤","萃","升","困","井","革","鼎","震","艮","渐","归妹","丰","旅","巽","兑","涣","节","中孚","小过","既济","未济"];
const expected=new Map();
for(const name of palaceRows.flat()){
 const u=natural.indexOf(name[1]==='为'?name[2]:name[0])+1;
 const l=natural.indexOf(name[1]==='为'?name[2]:name[1])+1;
 assert.ok(u&&l);assert.ok(!expected.has(u+','+l));expected.set(u+','+l,name);
}
const orders=new Set();
function verify(u,l,identity){
 assert.equal(identity.fullName,expected.get(u+','+l));
 assert.equal(identity.shortName,expectedOrder[identity.kingWenOrder-1]);
 assert.equal(identity.symbol.codePointAt(0),0x4dc0+identity.kingWenOrder-1);
}
let names=0,requests=0,identities=0;
for(let u=1;u<=8;u++)for(let l=1;l<=8;l++){
 const x=lookupHexagram(u,l);verify(u,l,x);orders.add(x.kingWenOrder);names++;
 for(let m=1;m<=6;m++)for(const mutualPolicy of ['ordinary','changed_if_pure','compare'])for(const rolePolicy of ['standard','none']){
  const o=calculateStructure({upper:u,lower:l,moving:m,mutualPolicy,rolePolicy});requests++;
  assert.equal(o.version,'structure-r0.2.0');
  for(const hex of [o.main,o.changed,...o.mutuals.map(z=>z.hexagram)]){verify(hex.upper.number,hex.lower.number,hex.identity);identities++;}
 }
}
assert.equal(names,64);assert.equal(orders.size,64);
assert.deepEqual([...orders].sort((a,b)=>a-b),Array.from({length:64},(_,i)=>i+1));
assert.equal(requests,2304);assert.equal(identities,7680);
for(const a of [[0,1],[1,9],['1',2],[2,1.5]])assert.throws(()=>lookupHexagram(...a),/HEXAGRAM_DOMAIN/);
console.log(JSON.stringify({names,uniqueOrders:orders.size,requests,identities,invalid:4}));
