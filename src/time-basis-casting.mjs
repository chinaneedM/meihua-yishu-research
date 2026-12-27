import {compareTimeBases} from './time-basis-reference.mjs';
import {resolveCalendarMinute} from './calendar-minute-reference.mjs';
import {getCalendarDay} from './calendar-reference.mjs';
import {getDayGanzhi} from './day-ganzhi-reference.mjs';
import {castNumeric} from './numeric-casting.mjs';
/** Narrow candidate adapter: UTC+8 event contained in a single civil minute.
 * Date-label experiment is not a localized lunar calendar.
 * Jie and Lichun always refer to the original physical civil minute.
 */
export function compareTimeBasisCastings(req){
 const keys=['time','datePolicy','dayPolicy','yearPolicy','leapPolicy','residuePolicy','mutualPolicy','rolePolicy'];
 if(!req||typeof req!=='object'||Array.isArray(req)||Object.keys(req).length!==keys.length||!keys.every(k=>Object.hasOwn(req,k)))throw Error('CASTING_FIELDS');
 const {time,datePolicy,dayPolicy,yearPolicy,leapPolicy,residuePolicy,mutualPolicy,rolePolicy}=req;
 if(!['fixed_civil_date','basis_clock_date_label'].includes(datePolicy))throw Error('DATE_POLICY');
 if(!['midnight','late_zi'].includes(dayPolicy))throw Error('DAY_POLICY');
 if(!['lunar_new_year','lichun'].includes(yearPolicy))throw Error('YEAR_POLICY');
 if(!['named','following','unresolved'].includes(leapPolicy))throw Error('LEAP_POLICY');
 if(!['six','unresolved'].includes(residuePolicy))throw Error('RESIDUE_POLICY');
 if(!['ordinary','changed_if_pure','compare'].includes(mutualPolicy))throw Error('MUTUAL_POLICY');
 if(!['standard','none'].includes(rolePolicy))throw Error('ROLE_POLICY');
 const comparison=compareTimeBases(time);
 if(time.utcOffsetMinutes!==480)throw Error('CALENDAR_OFFSET_UNSUPPORTED');
 if(time.startSecond%60+time.durationSeconds>60)throw Error('MULTIPLE_CIVIL_MINUTES_UNSUPPORTED');
 const physicalCalendar=resolveCalendarMinute({date:time.civilDate,hour:Math.floor(time.startSecond/3600),minute:Math.floor(time.startSecond/60)%60,offsetMinutes:480,yearPolicy,dayPolicy:'midnight',leapPolicy});
 const actualDate=physicalCalendar.actual.date,actualDayLabel=getDayGanzhi(actualDate);
 const ticksPerSecond=comparison.ticksPerSecond;
 const dateAt=offset=>new Date(Date.parse(actualDate+'T00:00:00Z')+offset*86400000).toISOString().slice(0,10);
 const lateCut=segment=>(segment.dayOffset*86400+82800)*ticksPerSecond;
 const splitForDay=segment=>{
  const cut=lateCut(segment);
  if(datePolicy==='basis_clock_date_label'&&dayPolicy==='late_zi'&&segment.startTick<cut&&cut<segment.endTickExclusive)return [{...segment,endTickExclusive:cut},{...segment,startTick:cut}];
  return [segment];
 };
 const basisResults=Object.fromEntries(Object.entries(comparison.candidates).map(([basis,clock])=>{
  if(clock.status==='unresolved')return [basis,{status:'unresolved',reason:clock.reason,alternatives:[]}];
  const alternatives=clock.values.flatMap(splitForDay).map(segment=>{
   const referenceOffset=datePolicy==='fixed_civil_date'?0:segment.dayOffset;
   const lateZiAdvanced=dayPolicy==='late_zi'&&(datePolicy==='fixed_civil_date'?time.startSecond>=82800:segment.startTick>=lateCut(segment));
   const date=dateAt(referenceOffset+(lateZiAdvanced?1:0));
   const base={segment,referenceDateLabel:dateAt(referenceOffset),clockDateLabel:dateAt(segment.dayOffset),lateZiAdvanced,calendarDateLabel:date};
   if(date<'2025-01-01'||date>'2027-12-31')return {...base,status:'unresolved',unresolved:['DATE_LABEL_OUT_OF_COVERAGE'],input:null,casting:null};
   const cal=getCalendarDay(date),l=cal.lunar;
   const month=l.leap?(leapPolicy==='unresolved'?null:leapPolicy==='following'?l.month+1:l.month):l.month;
   const years=yearPolicy==='lunar_new_year'?[cal.lunarYear]:physicalCalendar.minuteReferences.lichunYearOptions;
   const unresolved=[];
   if(month===null)unresolved.push('LEAP_MONTH_POLICY_UNRESOLVED');
   if(years.length!==1)unresolved.push('LICHUN_INSTANT_UNKNOWN');
   if(month!==null&&(month<1||month>12))throw Error('MONTH_NUMBER_UNSUPPORTED');
   const input=unresolved.length?null:[years[0].number,month,l.day,segment.number];
   const casting=input===null?null:castNumeric({method:'datetime',input,methodPolicy:'fixed',residuePolicy,mutualPolicy,rolePolicy});
   return {...base,status:casting===null?'unresolved':casting.status,unresolved,input,casting,lunarDateLabel:l,dayGanzhiLabel:getDayGanzhi(date),yearOptions:years,lunarMonthReference:cal.monthReferences.lunarNamed};
  });
  return [basis,{status:alternatives.every(x=>x.casting===null)?'unresolved':alternatives.some(x=>x.casting===null)?'partial_candidates':'conditional_candidates',alternatives}];
 }));
 return {version:'time-basis-casting-r0.2',policies:{datePolicy,yearPolicy,leapPolicy,residuePolicy,mutualPolicy,rolePolicy,dayPolicy},clockComparison:comparison,physicalReference:{actualDate,actualDayLabel,minuteReferences:physicalCalendar.minuteReferences},basisResults,limitations:['UTC_PLUS_8_ONE_CIVIL_MINUTE_ONLY','BASIS_CLOCK_DATE_LABEL_IS_HKO_LOOKUP_HYPOTHESIS_NOT_LOCAL_LUNAR_CALENDAR','LATE_ZI_EXPLICIT_23_CLOCK_LABEL_INDEPENDENT_OF_BRANCH_PHASE','CLOCK_INTERVALS_CONSERVATIVE_NOT_PROBABILITIES','NO_HISTORICAL_ADOPTION_OR_PREDICTION']};
}
