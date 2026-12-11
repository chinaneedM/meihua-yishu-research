import {compareTimeBasisCastings} from '../src/time-basis-casting.mjs';
import {castCalendar} from '../src/calendar-casting.mjs';
const base={time:{civilDate:'2025-01-29',startSecond:48600,durationSeconds:60,utcOffsetMinutes:480,longitudeArcSecondsRange:[374652,374652],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-900,-600],equationSource:'synthetic range',boundaryPolicy:'centered_equal_hours'},datePolicy:'fixed_civil_date',dayPolicy:'midnight',yearPolicy:'lunar_new_year',leapPolicy:'named',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
const run=(time={},p={})=>compareTimeBasisCastings({...base,...p,time:{...base.time,...time}});
const inputs=o=>Object.values(o.basisResults).map(b=>b.alternatives.map(a=>a.input));
let fixtures=0;
function same(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+' '+JSON.stringify(a)+' != '+JSON.stringify(b));}
function eq(a,b,label){same(a,b,label);fixtures++;}
const a=run();
eq(inputs(a),[[[6,1,1,8]],[[6,1,1,7]],[[6,1,1,7]]],'Chengdu fixed date');
eq(Object.values(a.basisResults).map(b=>b.alternatives[0].casting.candidates[0].mainIdentity.fullName),['坤为地','地山谦','地山谦'],'hexagram names');
eq(Object.values(a.basisResults).map(b=>b.alternatives[0].casting.candidates[0].moving),[4,3,3],'moving');
eq(inputs(run({startSecond:1800})),[[[6,1,1,1]],[[6,1,1,1]],[[6,1,1,1]]],'fixed date across solar midnight');
eq(inputs(run({startSecond:1800},{datePolicy:'basis_clock_date_label'})),[[[6,1,1,1]],[[5,12,29,1]],[[5,12,29,1]]],'solar clock label crosses lunar year');
const lt={civilDate:'2025-02-03',startSecond:22*3600+11*60};
const after=run(lt,{yearPolicy:'lichun'});
eq(after.physicalReference.minuteReferences.side,'after','physical after');
eq(inputs(after).map(x=>x.map(y=>y[0])),[[6],[6],[6]],'same physical year despite solar correction');
const at=run({...lt,startSecond:22*3600+10*60},{yearPolicy:'lichun'});
eq(at.physicalReference.minuteReferences.side,'published_minute_window_unresolved','physical uncertainty');
eq(inputs(at),[[null],[null],[null]],'no invented year');
const leap=run({civilDate:'2025-07-25',startSecond:1800},{datePolicy:'basis_clock_date_label',leapPolicy:'unresolved'});
eq(inputs(leap),[[null],[[6,6,30,1]],[[6,6,30,1]]],'leap label uncertainty independent');
eq(run({longitudeArcSecondsRange:null}).basisResults.mean.reason,'LONGITUDE_UNKNOWN','unknown longitude');
eq(run({equationOfTimeSecondsRange:null,equationSource:null}).basisResults.apparent.reason,'EQUATION_OF_TIME_UNKNOWN','unknown E');
const range=run({startSecond:46740,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[0,0]});
eq(inputs(range),[[[6,1,1,7]],[[6,1,1,7],[6,1,1,8]],[[6,1,1,7],[6,1,1,8]]],'branch ambiguity');
const edge=run({civilDate:'2025-01-01',startSecond:1800},{datePolicy:'basis_clock_date_label'});
eq(edge.basisResults.mean.alternatives[0].unresolved,['DATE_LABEL_OUT_OF_COVERAGE'],'no out-of-range fabricated date');
eq(run({startSecond:13*3600,boundaryPolicy:'midnight_noon_start_hypothesis'}).basisResults.civil.alternatives[0].segment.branch,'午','phase independent');
let days=0,baselineChecks=0,unresolved=0;
for(let ms=Date.UTC(2025,0,1);ms<=Date.UTC(2026,11,31);ms+=86400000){
 const date=new Date(ms).toISOString().slice(0,10);
 for(const [hour,minute] of [[0,0],[12,0],[23,0]]){
  for(const yearPolicy of ['lunar_new_year','lichun']){
   const z=run({civilDate:date,startSecond:hour*3600+minute*60,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0]},{yearPolicy,leapPolicy:'unresolved'});
   const prev=castCalendar({calendar:{date,hour,minute,offsetMinutes:480,yearPolicy,dayPolicy:'midnight',leapPolicy:'unresolved'},residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'});
   for(const b of Object.values(z.basisResults)){same(b.alternatives.length,1,'identity segment');same(b.alternatives[0].input,prev.calendar.input,'baseline input');same(b.alternatives[0].casting,prev.casting,'baseline casting');baselineChecks++;}
   same(z.physicalReference.minuteReferences,prev.calendar.minuteReferences,'term unchanged');
   if(prev.casting===null)unresolved++;
  }
 }days++;
}
let invalid=0;
for(const [t,p] of [[{utcOffsetMinutes:540},{}],[{startSecond:46799,durationSeconds:2},{}],[{}, {datePolicy:'auto'}],[{}, {yearPolicy:'bad'}],[{}, {leapPolicy:'bad'}],[{}, {residuePolicy:'bad'}],[{}, {mutualPolicy:'bad'}],[{}, {rolePolicy:'bad'}],[{}, {dayPolicy:'bad'}]]){
 let failed=false;try{run(t,p)}catch{failed=true}if(!failed)throw Error('invalid accepted');invalid++;
}
console.log(JSON.stringify({days,baselineChecks,unresolved,fixtures,invalid}));
