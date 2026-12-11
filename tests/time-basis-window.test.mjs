import {compareTimeBasisWindow} from '../src/time-basis-window.mjs';
import {compareTimeBasisCastings} from '../src/time-basis-casting.mjs';
const base={time:{civilDate:'2025-01-29',startSecond:46790,durationSeconds:20,utcOffsetMinutes:480,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0],equationSource:'synthetic',boundaryPolicy:'centered_equal_hours'},datePolicy:'fixed_civil_date',dayPolicy:'midnight',yearPolicy:'lunar_new_year',leapPolicy:'named',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
const run=(time={},p={})=>compareTimeBasisWindow({...base,...p,time:{...base.time,...time}});
function same(a,b,tag){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(tag+' '+JSON.stringify(a)+' != '+JSON.stringify(b));}
let fixtures=0;function eq(a,b,tag){same(a,b,tag);fixtures++;}
const first=run();
eq(first.slices.length,2,'split at civil minute');
eq(first.slices.map(x=>x.physicalUTC.endEpochSecondExclusive-x.physicalUTC.startEpochSecond),[10,10],'duration');
eq(first.slices.map(x=>x.result.basisResults.civil.alternatives[0].segment.branch),['午','未'],'branch transition');
eq(first.slices.flatMap(x=>x.supports).length,6,'one support per basis each slice');
const single=run({durationSeconds:10});
eq(single.slices[0].result,compareTimeBasisCastings({...base,time:{...base.time,durationSeconds:10}}),'unchanged single minute');
const term=run({civilDate:'2025-02-03',startSecond:22*3600+8*60+50,durationSeconds:190},{yearPolicy:'lichun'});
eq(term.slices.map(x=>x.result.physicalReference.minuteReferences.side),['before','published_minute_window_unresolved','published_minute_window_unresolved','after'],'term provenance');
eq(term.slices.map(x=>x.result.basisResults.civil.alternatives[0].input?.[0]??null),[5,null,null,6],'no forced year');
const midnight=run({civilDate:'2025-01-28',startSecond:86390,durationSeconds:20});
eq(midnight.slices.map(x=>x.civilDate),['2025-01-28','2025-01-29'],'cross civil date');
eq(midnight.slices.map(x=>x.result.basisResults.civil.alternatives[0].input),[[5,12,29,1],[6,1,1,1]],'cross lunar year');
const late=run({civilDate:'2025-01-28',startSecond:82790,durationSeconds:20},{dayPolicy:'late_zi'});
eq(late.slices.map(x=>x.result.basisResults.civil.alternatives[0].calendarDateLabel),['2025-01-28','2025-01-29'],'late zi');
const edge=run({civilDate:'2027-12-31',startSecond:86390,durationSeconds:20});
eq(edge.status,'partial_physical_coverage','edge partial');
eq(edge.slices[1].reason,'PHYSICAL_DATE_OUT_OF_COVERAGE','uncovered retained');
const unknown=run({equationOfTimeSecondsRange:null,equationSource:null});
eq(unknown.slices.every(x=>x.result.basisResults.apparent.reason==='EQUATION_OF_TIME_UNKNOWN'&&x.supports.every(v=>v.basis!=='apparent')),true,'no invented support');
const uncertainty=run({startSecond:46740,durationSeconds:60,ut1MinusUtcSecondsRange:[-1,1]});
const v=uncertainty.slices[0],sup=v.supports.filter(x=>x.basis==='mean'),T=uncertainty.ticksPerSecond,end=v.physicalUTC.endEpochSecondExclusive*T;
eq(sup.length,2,'two possible branches');
eq(sup[1].startEpochTick,end-T,'only last second can reach next branch');
eq(sup[1].endEpochTickExclusive,end,'end');
let cases=0,sliceCount=0,supportCount=0;
for(const date of ['2025-01-01','2025-01-28','2025-02-03','2025-07-24','2026-02-04','2026-12-31'])for(const sec of [0,1,46790,82799,86399])for(const duration of [1,61,121])for(const datePolicy of ['fixed_civil_date','basis_clock_date_label'])for(const dayPolicy of ['midnight','late_zi']){
 const z=run({civilDate:date,startSecond:sec,durationSeconds:duration,longitudeArcSecondsRange:[374651,374653],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-900,-600]},{datePolicy,dayPolicy,yearPolicy:'lichun'});
 let cursor=z.physicalUTC.startEpochSecond;
 for(const sl of z.slices){
  same(sl.physicalUTC.startEpochSecond,cursor,'contiguous physical slices');cursor=sl.physicalUTC.endEpochSecondExclusive;sliceCount++;
  if(!sl.result){same(sl.supports,[],'uncovered no support');continue;}
  same(sl.result.clockComparison.physicalUTC,sl.physicalUTC,'same physical reference');
  for(const w of sl.supports){const alt=sl.result.basisResults[w.basis].alternatives[w.alternativeIndex];if(!alt||w.startEpochTick<sl.physicalUTC.startEpochSecond*T||w.endEpochTickExclusive>cursor*T||w.startEpochTick>=w.endEpochTickExclusive)throw Error('support');supportCount++;}
 }same(cursor,z.physicalUTC.endEpochSecondExclusive,'full coverage');cases++;
}
let invalid=0;for(const [t,p] of [[{durationSeconds:7201},{}],[{utcOffsetMinutes:540},{}],[{}, {datePolicy:'bad'}],[{}, {dayPolicy:'bad'}],[{startSecond:86400},{}],[{}, {extra:true}]]){
 let failed=false;try{run(t,p)}catch{failed=true}if(!failed)throw Error('invalid');invalid++;
}
console.log(JSON.stringify({fixtures,cases,sliceCount,supportCount,invalid}));
