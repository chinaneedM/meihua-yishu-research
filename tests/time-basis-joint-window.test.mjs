import {jointClockSupport,compareTimeBasisJointWindow} from '../src/time-basis-joint-window.mjs';
const same=(a,b,tag)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(tag+' '+JSON.stringify(a)+' != '+JSON.stringify(b));};
let exactChecks=0;
const windows=[];for(let a=-2;a<=2;a++)for(let b=a+1;b<=3;b++)windows.push([a,b]);
const shifts=[];for(let a=-1;a<=1;a++)for(let b=a;b<=1;b++)shifts.push([a,b]);
// Independent integer enumeration. With integral endpoints, projected half-open interval
// is determined by its integral points; continuous box model has the same endpoints.
for(const c of windows)for(const m of windows)for(const a of windows)for(const k of shifts)for(const e of shifts){
 const possible=[];
 for(let x=c[0];x<c[1];x++){
  let ok=false;
  for(let u=k[0];u<=k[1];u++)for(let v=e[0];v<=e[1];v++)if(x+u>=m[0]&&x+u<m[1]&&x+u+v>=a[0]&&x+u+v<a[1])ok=true;
  if(ok)possible.push(x);
 }
 const expected=possible.length?[possible[0],possible.at(-1)+1]:null;
 if(possible.length&&possible.length!==expected[1]-expected[0])throw Error('noncontiguous brute support');
 same(jointClockSupport({civil:c,mean:m,apparent:a,meanShift:k,equationShift:e}),expected,'brute');
 exactChecks++;
}
same(jointClockSupport({civil:[0,10],mean:[0,5],apparent:[5,10],meanShift:[-5,5],equationShift:[0,0]}),null,'marginals possible but shared mean impossible');
same(jointClockSupport({civil:[0,10],mean:[0,5],apparent:[5,10],meanShift:[-5,5],equationShift:[1,1]}),[0,10],'one-tick mean overlap');
const base={time:{civilDate:'2025-01-29',startSecond:46740,durationSeconds:60,utcOffsetMinutes:480,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[0,0],equationSource:'synthetic',boundaryPolicy:'centered_equal_hours'},datePolicy:'fixed_civil_date',dayPolicy:'midnight',yearPolicy:'lunar_new_year',leapPolicy:'named',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
const run=(time={},p={})=>compareTimeBasisJointWindow({...base,...p,time:{...base.time,...time}});
let fixtures=0;function eq(a,b,t){same(a,b,t);fixtures++;}
const o=run(),v=o.slices[0];
eq(v.triplets.map(x=>x.alternativeIndices),[{civil:0,mean:0,apparent:0},{civil:0,mean:1,apparent:1}],'shared correction prevents mismatched solar branches');
eq(v.rejected,2,'rejected impossible product');
eq(run({equationOfTimeSecondsRange:null,equationSource:null}).slices[0].reason,'CLOCK_BASIS_UNRESOLVED','missing equation');
const edge=run({civilDate:'2027-12-31',startSecond:86390,durationSeconds:20});
eq(edge.slices[1].reason,'PHYSICAL_DATE_OUT_OF_COVERAGE','physical uncovered');
const term=run({civilDate:'2025-02-03',startSecond:22*3600+9*60,durationSeconds:60},{yearPolicy:'lichun'});
eq(term.slices[0].triplets.every(x=>Object.values(x.castingAvailable).every(y=>!y)),true,'clock feasible not chart availability');
let scenarios=0,accepted=0,rejected=0;
for(const date of ['2025-01-28','2025-02-03','2025-07-25','2026-12-31'])for(const sec of [0,46740,46799,82740,86399])for(const duration of [1,61])for(const datePolicy of ['fixed_civil_date','basis_clock_date_label'])for(const dayPolicy of ['midnight','late_zi']){
 const z=run({civilDate:date,startSecond:sec,durationSeconds:duration,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-30,30]},{datePolicy,dayPolicy,yearPolicy:'lichun'});
 for(const [i,sl] of z.slices.entries()){
  const raw=z.window.slices[i];
  if(sl.status==='unresolved')continue;
  const counts=Object.values(raw.result.basisResults).map(x=>x.alternatives.length);
  same(sl.triplets.length+sl.rejected,counts.reduce((a,b)=>a*b,1),'all triplets accounted');
  for(const row of sl.triplets){
   for(const [basis,index] of Object.entries(row.alternativeIndices)){
    const marginal=raw.supports.find(w=>w.basis===basis&&w.alternativeIndex===index);
    if(!marginal||row.startEpochTick<marginal.startEpochTick||row.endEpochTickExclusive>marginal.endEpochTickExclusive)throw Error('joint outside marginal');
   }
   accepted++;
  }
  rejected+=sl.rejected;
 }
 scenarios++;
}
console.log(JSON.stringify({exactChecks,fixtures,scenarios,accepted,rejected}));
