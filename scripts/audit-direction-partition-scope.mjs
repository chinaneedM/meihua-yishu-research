import fs from 'node:fs';
import assert from 'node:assert/strict';
function compare(){
const N=1440,mod=x=>((x%N)+N)%N,names=["坎","艮","震","巽","离","坤","兑","乾"],branches="子丑寅卯辰巳午未申酉戌亥".split(""),mountains="子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥壬".split("");
const bin=(a,k,off=0)=>Math.floor(mod(a-off+N/(2*k))/(N/k));
const group=j=>Math.floor(((j+1)%24)/3);
const eq8=a=>bin(a,8),eq24=a=>group(bin(a,24));
const exactGroup=Array.from({length:24},(_,j)=>({mountain:mountains[j],center:j*15,trigram:names[group(j)]}));
const bSets=branches.map((name,i)=>({name,center:i*30,counts:Array(8).fill(0)}));
let aligned=0,dual=0;const offsets=[-30,0,30].map(off=>({offset:off/4,diff:0,byTrigram:Array(8).fill(0)}));
for(let a=0;a<N;a++){const x=eq8(a);if(x===eq24(a))aligned++;bSets[bin(a,12)].counts[x]++;for(const o of offsets){let y=group(bin(a,24,o.offset*4));if(y!==x){o.diff++;o.byTrigram[x]++}}// independent geometric nearest center, tie resolved clockwise
const direct=Array.from({length:8},(_,i)=>({i,d:Math.min(mod(a-180*i),mod(180*i-a)),cw:mod(180*i-a)})).sort((a,b)=>a.d-b.d||a.cw-b.cw)[0].i;if(direct!==x)throw Error("direct comparison");dual++}
const branchOverlap=bSets.map(b=>({...b,candidates:names.filter((_,i)=>b.counts[i]>0),bestSingleCount:Math.max(...b.counts)}));
const best=branchOverlap.reduce((a,b)=>a+b.bestSingleCount,0);
const checks={mountainCount:mountains.length===24&&new Set(mountains).size===24,allEightGroups:names.every(x=>exactGroup.filter(y=>y.trigram===x).length===3),alignedAll1440:aligned===N,independentNearest:dual===N,branchCounts:branchOverlap.every(x=>x.counts.reduce((a,b)=>a+b,0)===120),cardinalFour:branchOverlap.filter(x=>x.candidates.length===1).length===4,diagonalEight:branchOverlap.filter(x=>x.candidates.length===2).length===8,optimalBranchLoss:best===1200,offsetHalfMountain:offsets.every(x=>x.diff===(x.offset===0?0:240)),mountainOpposites:exactGroup.every((x,i)=>names[(names.indexOf(x.trigram)+4)%8]===exactGroup[(i+12)%24].trigram)};return{gridStepDeg:.25,exactGroup,branchOverlap,bestSingleBranchMapping:{correct:best,total:N,loss:N-best},offsets,aligned,dual,checks}}
const a=JSON.parse(fs.readFileSync(new URL('../docs/DIRECTION-PARTITION-SCOPE-B117.json',import.meta.url),'utf8'));const f=compare();for(const [k,v] of Object.entries(f))if(k!=='checks')assert.deepEqual(v,a.formal[k]);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);console.log(JSON.stringify(f.checks));
