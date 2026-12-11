import {compareTimeBasisCastings} from '../src/time-basis-casting.mjs';
import {castCalendar} from '../src/calendar-casting.mjs';
const base={time:{civilDate:'2025-01-29',startSecond:48600,durationSeconds:60,utcOffsetMinutes:480,longitudeArcSecondsRange:[374652,374652],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-900,-600],equationSource:'synthetic range',boundaryPolicy:'centered_equal_hours'},datePolicy:'fixed_civil_date',dayPolicy:'late_zi',yearPolicy:'lunar_new_year',leapPolicy:'named',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
const run=(time={},p={})=>compareTimeBasisCastings({...base,...p,time:{...base.time,...time}});
const inputs=o=>Object.values(o.basisResults).map(b=>b.alternatives.map(a=>a.input));
let fixtures=0;function same(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+' '+JSON.stringify(a)+' != '+JSON.stringify(b));}function eq(a,b,label){same(a,b,label);fixtures++;}
eq(inputs(run({civilDate:'2025-01-28',startSecond:82800})),[[[6,1,1,1]],[[6,1,1,12]],[[6,1,1,12]]],'civil late zi independent of solar hour');
eq(inputs(run({civilDate:'2025-01-28',startSecond:82800},{datePolicy:'basis_clock_date_label'})),[[[6,1,1,1]],[[5,12,29,12]],[[5,12,29,12]]],'solar late zi not reached');
eq(inputs(run({startSecond:1800},{datePolicy:'basis_clock_date_label'})),[[[6,1,1,1]],[[6,1,1,1]],[[6,1,1,1]]],'solar previous date advanced by late zi');
const split=run({startSecond:82740,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[0,0],boundaryPolicy:'midnight_noon_start_hypothesis'},{datePolicy:'basis_clock_date_label'});
eq(inputs(split),[[[6,1,1,12]],[[6,1,1,12],[6,1,2,12]],[[6,1,1,12],[6,1,2,12]]],'23 split independent of branch change');
eq(split.basisResults.mean.alternatives.map(x=>x.lateZiAdvanced),[false,true],'advance trace');
eq(split.basisResults.mean.alternatives.map(x=>x.segment.branch),['亥','亥'],'same branch split');
eq(split.basisResults.mean.alternatives[0].segment.endTickExclusive,split.basisResults.mean.alternatives[1].segment.startTick,'contiguous');
eq(run({civilDate:'2026-12-31',startSecond:82800}).basisResults.civil.alternatives[0].unresolved,['DATE_LABEL_OUT_OF_COVERAGE'],'coverage unresolved');
const physical=run({civilDate:'2025-02-03',startSecond:82800},{yearPolicy:'lichun'});
eq(physical.physicalReference.minuteReferences.side,'after','term after remains physical');
eq(inputs(physical).map(x=>x.map(y=>y[0])),[[6],[6],[6]],'physical year independent');
let days=0,baselineChecks=0,coverageRejected=0,unresolved=0;
for(let ms=Date.UTC(2025,0,1);ms<=Date.UTC(2026,11,31);ms+=86400000){
 const date=new Date(ms).toISOString().slice(0,10);
 for(const [hour,minute] of [[0,0],[12,0],[23,0]])for(const yearPolicy of ['lunar_new_year','lichun']){
  const z=run({civilDate:date,startSecond:hour*3600+minute*60,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0]},{yearPolicy,leapPolicy:'unresolved'});
  if(date==='2026-12-31'&&hour===23){for(const b of Object.values(z.basisResults))same(b.alternatives[0].unresolved,['DATE_LABEL_OUT_OF_COVERAGE'],'edge');coverageRejected++;continue;}
  const prev=castCalendar({calendar:{date,hour,minute,offsetMinutes:480,yearPolicy,dayPolicy:'late_zi',leapPolicy:'unresolved'},residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'});
  for(const b of Object.values(z.basisResults)){same(b.alternatives.length,1,'identity segment');same(b.alternatives[0].calendarDateLabel,prev.calendar.effectiveDate,'effective date');same(b.alternatives[0].input,prev.calendar.input,'baseline input');same(b.alternatives[0].casting,prev.casting,'baseline casting');baselineChecks++;}
  same(z.physicalReference.minuteReferences,prev.calendar.minuteReferences,'term invariant');
  if(prev.casting===null)unresolved++;
 }days++;
}
console.log(JSON.stringify({days,baselineChecks,coverageRejected,unresolved,fixtures}));
