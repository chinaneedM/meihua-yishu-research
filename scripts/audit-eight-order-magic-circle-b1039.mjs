#!/usr/bin/env node
import assert from "node:assert/strict";
import { lookupHexagram } from "../src/hexagram-names.mjs";

const petals = [
  {name:"乾",codes:[1,13,25,30,33,37,50,63]},
  {name:"巽",codes:[2,13,24,27,39,44,50,53]},
  {name:"坎",codes:[6,18,24,31,32,39,43,59]},
  {name:"艮",codes:[9,12,23,31,32,34,51,60]},
  {name:"坤",codes:[0,8,12,26,38,51,55,62]},
  {name:"震",codes:[8,10,15,19,36,48,55,61]},
  {name:"离",codes:[4,15,20,22,41,45,48,57]},
  {name:"兑",codes:[3,22,29,30,33,40,41,54]}
];
const rings = [
  {name:"outer",codes:[0,9,18,27,36,45,54,63]},
  {name:"green",codes:[5,11,16,17,46,47,52,58]},
  {name:"orange",codes:[19,20,26,29,34,37,43,44]},
  {name:"inner",codes:[7,14,21,28,35,42,49,56]}
];
const diameters = [
  {name:"vertical",codes:[63,58,37,21,42,26,5,0]},
  {name:"horizontal",codes:[45,47,20,7,56,43,16,18]},
  {name:"northwest_southeast",codes:[54,52,29,28,35,34,11,9]},
  {name:"northeast_southwest",codes:[27,17,44,49,14,19,46,36]}
];
const paths = [...petals.map(x=>x.codes),...rings.map(x=>x.codes),...diameters.map(x=>x.codes)];
const checks = {};
const errors = [];
function test(name, fn) {
  try { fn(); checks[name] = true; }
  catch (error) { checks[name] = false; errors.push(name + ": " + error.message); }
}
function sum(values) { return values.reduce((a,b)=>a+b,0); }
function setOf(values) { return new Set(values); }
function intersect(a,b) { return [...a].filter(x=>b.has(x)); }
function codeToName(n) {
  const lowerBits = n >> 3;
  const upperBits = n & 7;
  return lookupHexagram(8-upperBits,8-lowerBits).shortName;
}
function popcount(n) {
  let count=0;
  for(let i=0;i<6;i++) count += (n>>i)&1;
  return count;
}
function permuteBits(n, permutation) {
  let out=0;
  for(let i=0;i<6;i++) out |= ((n>>i)&1) << permutation[i];
  return out;
}
function permutations(items) {
  if(items.length===0) return [[]];
  const out=[];
  for(let i=0;i<items.length;i++) {
    const rest=items.slice(0,i).concat(items.slice(i+1));
    for(const tail of permutations(rest)) out.push([items[i],...tail]);
  }
  return out;
}
const allPermutations=permutations([0,1,2,3,4,5]);
const allNames=Array.from({length:64},(_,n)=>codeToName(n));
const petalSets=petals.map(x=>setOf(x.codes));
const ringSets=rings.map(x=>setOf(x.codes));
const diameterSets=diameters.map(x=>setOf(x.codes));
const petalUnion=new Set(petals.flatMap(x=>x.codes));
const ringUnion=new Set(rings.flatMap(x=>x.codes));
const central=[...Array(64).keys()].filter(n=>!petalUnion.has(n)).sort((a,b)=>a-b);
const centralExpected=[...ringSets[1],...ringSets[3]].sort((a,b)=>a-b);
const outer=new Set(rings[0].codes);
const orange=new Set(rings[2].codes);
const expectedPetalRingIntersection=new Set([...outer,...orange]);
const actualPetalRingIntersection=new Set([...petalUnion].filter(n=>ringUnion.has(n)));
const allValidPermutations=allPermutations.filter(p=>paths.every(group=>sum(group.map(n=>permuteBits(n,p)))===252));
const isSurvivorShape=p=>[0,1,2,3].some(k=>p[0]===k&&p[1]===k+1&&p[2]===k+2);
const shapePermutations=allPermutations.filter(isSurvivorShape);
const compositionP=[1,2,3,0,4,5];
const compositionQ=[0,1,2,4,3,5];
const composition=compositionP.map(i=>compositionQ[i]);
const isValidPermutation=p=>allValidPermutations.some(v=>v.every((x,i)=>x===p[i]));
const reverse=[5,4,3,2,1,0];
const reversalHistogram={};
for(const group of paths) {
  const value=sum(group.map(n=>permuteBits(n,reverse)));
  reversalHistogram[value]=(reversalHistogram[value]||0)+1;
}
const complementPairs=values=>values.every(n=>values.includes(63-n));

test("sample_code_names",()=>{
  assert.deepEqual([63,0,46,16,22,58].map(codeToName),["乾","坤","革","师","困","需"]);
});
test("all_64_codes_have_unique_hexagrams",()=>{
  assert.equal(allNames.length,64);
  assert.equal(new Set(allNames).size,64);
});
test("all_eight_petal_groups_have_eight_codes",()=>{
  for(const group of petals) assert.equal(group.codes.length,8,group.name);
});
test("all_eight_petal_groups_sum_252",()=>{
  for(const group of petals) assert.equal(sum(group.codes),252,group.name);
});
test("each_petal_has_one_outer_pure_trigram",()=>{
  for(const group of petals) assert.equal(group.codes.filter(n=>outer.has(n)).length,1,group.name);
});
test("four_rings_have_eight_codes",()=>{
  for(const ring of rings) assert.equal(ring.codes.length,8,ring.name);
});
test("four_rings_sum_252",()=>{
  for(const ring of rings) assert.equal(sum(ring.codes),252,ring.name);
});
test("four_rings_pairwise_disjoint",()=>{
  for(let i=0;i<ringSets.length;i++) for(let j=i+1;j<ringSets.length;j++) assert.equal(intersect(ringSets[i],ringSets[j]).length,0);
});
test("outer_ring_is_9_multiples_and_eight_pure_trigrams",()=>{
  assert.deepEqual([...rings[0].codes].sort((a,b)=>a-b),[0,9,18,27,36,45,54,63]);
  assert.ok(rings[0].codes.every(n=>n%9===0));
  assert.deepEqual(rings[0].codes.map(codeToName).sort(),["乾","兑","坎","坤","巽","离","艮","震"]);
});
test("inner_ring_is_7_multiples_and_three_yang_lines",()=>{
  assert.ok(rings[3].codes.every(n=>n%7===0));
  assert.ok(rings[3].codes.every(n=>popcount(n)===3));
});
test("all_rings_closed_under_wrong_hexagram_complement",()=>{
  for(const ring of ringSets) assert.ok(complementPairs([...ring]));
});
test("petal_union_has_48_codes",()=>{
  assert.equal(petalUnion.size,48);
});
test("central_16_are_green_and_inner_rings",()=>{
  assert.equal(central.length,16);
  assert.deepEqual(central,centralExpected);
});
test("petal_ring_intersection_is_outer_plus_orange",()=>{
  assert.deepEqual([...actualPetalRingIntersection].sort((a,b)=>a-b),[...expectedPetalRingIntersection].sort((a,b)=>a-b));
});
test("eight_adjacent_petal_intersections_are_two_complementary_codes",()=>{
  for(let i=0;i<8;i++) {
    const shared=intersect(petalSets[i],petalSets[(i+1)%8]);
    assert.equal(shared.length,2);
    assert.equal(sum(shared),63);
  }
});
test("nonadjacent_petals_do_not_intersect",()=>{
  for(let i=0;i<8;i++) for(let j=i+1;j<8;j++) {
    const d=Math.min(j-i,8-(j-i));
    if(d!==1) assert.equal(intersect(petalSets[i],petalSets[j]).length,0);
  }
});
test("each_petal_shared_and_exclusive_four_each_sum_126",()=>{
  for(let i=0;i<8;i++) {
    const shared=new Set();
    for(let j=0;j<8;j++) if(i!==j) for(const n of intersect(petalSets[i],petalSets[j])) shared.add(n);
    const exclusive=[...petalSets[i]].filter(n=>!shared.has(n));
    assert.equal(shared.size,4);
    assert.equal(exclusive.length,4);
    assert.equal(sum([...shared]),126);
    assert.equal(sum(exclusive),126);
  }
});
test("four_diameters_have_eight_codes_and_sum_252",()=>{
  for(const d of diameters) {
    assert.equal(d.codes.length,8,d.name);
    assert.equal(sum(d.codes),252,d.name);
  }
});
test("four_diameters_partition_all_ring_codes",()=>{
  const union=new Set(diameters.flatMap(d=>d.codes));
  assert.equal(union.size,32);
  assert.deepEqual([...union].sort((a,b)=>a-b),[...ringUnion].sort((a,b)=>a-b));
  for(let i=0;i<diameterSets.length;i++) for(let j=i+1;j<diameterSets.length;j++) assert.equal(intersect(diameterSets[i],diameterSets[j]).length,0);
});
test("each_diameter_contains_four_wrong_hexagram_pairs",()=>{
  for(const d of diameters) {
    assert.ok(complementPairs(d.codes));
    assert.equal(d.codes.filter(n=>n<63-n).length,4);
  }
});
test("all_16_paths_sum_252",()=>{
  assert.equal(paths.length,16);
  assert.ok(paths.every(group=>group.length===8&&sum(group)===252));
});
test("complement_transform_preserves_each_path_sum",()=>{
  for(const group of paths) assert.equal(sum(group.map(n=>63-n)),252);
});
test("all_720_bit_permutations_enumerated",()=>{
  assert.equal(allPermutations.length,720);
});
test("exactly_24_bit_permutations_preserve_all_16_sums",()=>{
  assert.equal(allValidPermutations.length,24);
});
test("permutation_survivors_match_characterization",()=>{
  assert.equal(shapePermutations.length,24);
  assert.ok(allValidPermutations.every(isSurvivorShape));
  assert.ok(shapePermutations.every(p=>isValidPermutation(p)));
});
test("survivors_are_not_a_group",()=>{
  assert.ok(isValidPermutation(compositionP));
  assert.ok(isValidPermutation(compositionQ));
  assert.ok(!isValidPermutation(composition));
});
test("bit_reversal_breaks_equal_sums_with_expected_histogram",()=>{
  assert.deepEqual(reversalHistogram,{"204":1,"228":1,"252":12,"276":1,"300":1});
});
test("historical_one_based_shift_has_exact_260_to_252_arithmetic",()=>{
  assert.equal(sum([...Array(64)].map((_,i)=>i+1)),2080);
  assert.equal(sum([...Array(64)].map((_,i)=>i)),2016);
  for(const group of paths) assert.equal(sum(group.map(n=>n+1)),260);
  assert.equal(260-8,252);
  assert.equal(2080-64,2016);
});

const passed=Object.values(checks).filter(Boolean).length;
const result={status:passed===28?"PASS":"FAIL",passed,total:Object.keys(checks).length,checks,errors};
console.log(JSON.stringify(result,null,2));
if(result.status!=="PASS") process.exitCode=1;
