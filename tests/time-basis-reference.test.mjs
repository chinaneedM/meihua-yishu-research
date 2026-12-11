import {compareTimeBases,comparePhysicalWindows} from '../src/time-basis-reference.mjs';
const same=(a,b,tag)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(tag+': '+JSON.stringify(a)+' != '+JSON.stringify(b))};
const base={civilDate:'2025-01-29',startSecond:48600,durationSeconds:60,utcOffsetMinutes:480,longitudeArcSecondsRange:[374652,374652],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-900,-600],equationSource:'synthetic bounds',boundaryPolicy:'centered_equal_hours'};
const c=x=>compareTimeBases({...base,...x}),labels=x=>x.values.map(v=>[v.dayOffset,v.branch]),all=x=>Object.values(x.candidates).map(labels);
let fixtures=0;function eq(a,b,tag){same(a,b,tag);fixtures++;}
eq(all(c({})),[[[0,'未']],[[0,'午']],[[0,'午']]],'synthetic Chengdu');
eq(all(c({startSecond:1800})),[[[0,'子']],[[-1,'子']],[[-1,'子']]],'previous day');
eq(all(c({startSecond:86340,durationSeconds:120,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0]})),Array.from({length:3},()=>[[0,'子'],[1,'子']]),'midnight preserves day pairing');
eq(labels(c({startSecond:46799,durationSeconds:2}).candidates.civil),[[0,'午'],[0,'未']],'branch boundary');
eq(labels(c({startSecond:46740,durationSeconds:60}).candidates.civil),[[0,'午']],'exclusive endpoint');
eq(labels(c({startSecond:46740,durationSeconds:60,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[-1,1]}).candidates.mean),[[0,'午'],[0,'未']],'DUT1');
eq(c({equationOfTimeSecondsRange:null,equationSource:null}).candidates.apparent.reason,'EQUATION_OF_TIME_UNKNOWN','unknown E');
eq(c({longitudeArcSecondsRange:null}).candidates.mean.reason,'LONGITUDE_UNKNOWN','unknown longitude');
eq(c({ut1MinusUtcSecondsRange:null}).candidates.mean.reason,'UT1_UTC_UNKNOWN','unknown DUT1');
eq(c({longitudeArcSecondsRange:[432001,432001],ut1MinusUtcSecondsRange:[0,0]}).candidates.mean.startTick-c({}).candidates.civil.startTick,1,'one arcsecond');
const x=c({}),y=c({startSecond:base.startSecond+3600,utcOffsetMinutes:540});
eq(x.physicalUTC,y.physicalUTC,'same instant across offsets');eq(x.candidates.mean.startTick,y.candidates.mean.startTick,'same mean clock');
eq(comparePhysicalWindows(x.physicalUTC,{startEpochSecond:x.physicalUTC.endEpochSecondExclusive,endEpochSecondExclusive:x.physicalUTC.endEpochSecondExclusive+60}),'before','before');
eq(comparePhysicalWindows(x.physicalUTC,{startEpochSecond:x.physicalUTC.startEpochSecond-60,endEpochSecondExclusive:x.physicalUTC.startEpochSecond}),'after','after');
eq(comparePhysicalWindows(x.physicalUTC,x.physicalUTC),'overlap_unresolved','overlap');
const ref='子丑寅卯辰巳午未申酉戌亥';
let minutes=0,phaseDifferences=0;
for(let m=0;m<1440;m++){
 const z={startSecond:m*60,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0]};
 const a=ref[Math.floor(((m+60)%1440)/120)],b=ref[Math.floor(m/120)];
 same(all(c(z)),Array.from({length:3},()=>[[0,a]]),'centered');
 same(all(c({...z,boundaryPolicy:'midnight_noon_start_hypothesis'})),Array.from({length:3},()=>[[0,b]]),'start');
 if(a!==b)phaseDifferences++;minutes++;
}
same(phaseDifferences,720,'phase');
let rangeSamples=0;
for(const lon of [-648000,-432000,0,374652,432000,648000])for(const offset of [-840,-480,0,480,840])for(const second of [0,1,3599,3600,46799,46800,86399]){
 const o=c({startSecond:second,durationSeconds:120,utcOffsetMinutes:offset,longitudeArcSecondsRange:[lon,lon],ut1MinusUtcSecondsRange:[-1,1],equationOfTimeSecondsRange:[-1000,1000]});
 for(const v of Object.values(o.candidates)){
  let last=v.startTick;
  for(const seg of v.values){same(seg.startTick,last,'gap');last=seg.endTickExclusive;const sec=(seg.startTick+seg.endTickExclusive-1)/30;same(seg.dayOffset,Math.floor(sec/86400),'day');same(seg.branch,ref[((Math.floor((sec+3600)/7200)%12)+12)%12],'branch');}
  same(last,v.endTickExclusive,'coverage');
 }rangeSamples++;
}
let invalid=0;
for(const patch of [{civilDate:'2025-02-29'},{civilDate:'2024-12-31'},{startSecond:86400},{durationSeconds:0},{utcOffsetMinutes:841},{longitudeArcSecondsRange:[1,-1]},{longitudeArcSecondsRange:[0,648001]},{ut1MinusUtcSecondsRange:[-2,1]},{equationOfTimeSecondsRange:[0,1201]},{equationSource:''},{equationOfTimeSecondsRange:null},{boundaryPolicy:'auto'},{extra:true}]){
 let failed=false;try{c(patch)}catch{failed=true}if(!failed)throw Error('invalid '+JSON.stringify(patch));invalid++;
}
console.log(JSON.stringify({minutes,phaseDifferences,rangeSamples,invalid,fixtures}));
