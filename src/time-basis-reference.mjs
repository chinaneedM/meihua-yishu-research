// Modern comparison only: no historical rule adoption, ephemeris, or calendar casting.
const T=15,DAY=86400*T,HOUR=7200*T,BRANCHES='子丑寅卯辰巳午未申酉戌亥';
const mod=(n,m)=>((n%m)+m)%m;
function fields(x,k){if(!x||typeof x!=='object'||Array.isArray(x)||Object.keys(x).length!==k.length||!k.every(y=>Object.hasOwn(x,y)))throw Error('FIELDS');}
function int(x,min,max,tag){if(!Number.isSafeInteger(x)||x<min||x>max)throw Error(tag);}
function range(x,min,max,tag){if(!Array.isArray(x)||x.length!==2)throw Error(tag);int(x[0],min,max,tag);int(x[1],min,max,tag);if(x[0]>x[1])throw Error(tag);return [...x];}
function dateStart(d){
 if(typeof d!=='string'||!/^202[567]-[0-9]{2}-[0-9]{2}$/.test(d))throw Error('DATE_COVERAGE');
 const ms=Date.parse(d+'T00:00:00Z');
 if(!Number.isFinite(ms)||new Date(ms).toISOString().slice(0,10)!==d)throw Error('DATE_INVALID');
 return ms/1000;
}
function enumerate(start,end,phase){
 const values=[];
 for(let x=start;x<end;){
  const dayOffset=Math.floor(x/DAY),b=Math.floor((x+phase)/HOUR),number=mod(b,12)+1;
  const next=Math.min(end,(dayOffset+1)*DAY,(b+1)*HOUR-phase);
  if(next<=x)throw Error('INTERVAL');
  values.push({dayOffset,branch:BRANCHES[number-1],number,startTick:x,endTickExclusive:next});x=next;
 }
 return {startTick:start,endTickExclusive:end,status:values.length===1?'single_clock_day_branch':'multiple_clock_day_branch_candidates',values};
}
const unresolved=reason=>({status:'unresolved',reason,values:[]});
/** Civil input interval [start,start+duration), constant explicit UTC offset.
 * Longitude, DUT1 and equation ranges inclusive. Tick = 1/15 second.
 * Each longitude arcsecond corresponds to one tick. Range validity supplied by caller.
 */
export function compareTimeBases(request){
 fields(request,['civilDate','startSecond','durationSeconds','utcOffsetMinutes','longitudeArcSecondsRange','ut1MinusUtcSecondsRange','equationOfTimeSecondsRange','equationSource','boundaryPolicy']);
 const {civilDate,startSecond,durationSeconds,utcOffsetMinutes,longitudeArcSecondsRange,ut1MinusUtcSecondsRange,equationOfTimeSecondsRange,equationSource,boundaryPolicy}=request;
 const base=dateStart(civilDate);
 int(startSecond,0,86399,'START');int(durationSeconds,1,86400,'DURATION');int(utcOffsetMinutes,-840,840,'OFFSET');
 if(!['centered_equal_hours','midnight_noon_start_hypothesis'].includes(boundaryPolicy))throw Error('BOUNDARY');
 const l=longitudeArcSecondsRange===null?null:range(longitudeArcSecondsRange,-648000,648000,'LONGITUDE');
 const d=ut1MinusUtcSecondsRange===null?null:range(ut1MinusUtcSecondsRange,-1,1,'DUT1');
 const e=equationOfTimeSecondsRange===null?null:range(equationOfTimeSecondsRange,-1200,1200,'EQUATION');
 if(e===null?equationSource!==null:typeof equationSource!=='string'||!equationSource.trim())throw Error('EQUATION_SOURCE');
 const phase=boundaryPolicy==='centered_equal_hours'?3600*T:0;
 const c0=startSecond*T,c1=(startSecond+durationSeconds)*T,utcStart=base+startSecond-utcOffsetMinutes*60;
 const physicalUTC={startEpochSecond:utcStart,endEpochSecondExclusive:utcStart+durationSeconds};
 const civil=enumerate(c0,c1,phase);
 let mean,apparent;
 if(l===null||d===null){mean=unresolved(l===null?'LONGITUDE_UNKNOWN':'UT1_UTC_UNKNOWN');apparent=unresolved(mean.reason);}
 else{
  const m0=c0-utcOffsetMinutes*60*T+l[0]+d[0]*T,m1=c1-utcOffsetMinutes*60*T+l[1]+d[1]*T;
  mean=enumerate(m0,m1,phase);apparent=e===null?unresolved('EQUATION_OF_TIME_UNKNOWN'):enumerate(m0+e[0]*T,m1+e[1]*T,phase);
 }
 return {version:'time-basis-reference-r0.2',civilDate,boundaryPolicy,physicalUTC,ticksPerSecond:T,candidates:{civil,mean,apparent},input:{...request,longitudeArcSecondsRange:l,ut1MinusUtcSecondsRange:d,equationOfTimeSecondsRange:e},limitations:['MODERN_2025_2027_INPUT_ONLY','CONSTANT_UTC_OFFSET_NO_LEAP_SECOND_MODEL','CALLER_SUPPLIED_RANGE_VALIDITY_NOT_ASTRONOMICALLY_VERIFIED','CLOCK_DAY_OFFSET_NOT_CALENDAR_DAY_ADOPTION','NO_HISTORICAL_POLICY_OR_CASTING_ADOPTION']};
}
/** Compare only intervals on a common physical UTC epoch-second axis. */
export function comparePhysicalWindows(event,term){
 for(const x of [event,term]){fields(x,['startEpochSecond','endEpochSecondExclusive']);if(!Number.isSafeInteger(x.startEpochSecond)||!Number.isSafeInteger(x.endEpochSecondExclusive)||x.startEpochSecond>=x.endEpochSecondExclusive)throw Error('WINDOW_RANGE');}
 return event.endEpochSecondExclusive<=term.startEpochSecond?'before':event.startEpochSecond>=term.endEpochSecondExclusive?'after':'overlap_unresolved';
}
