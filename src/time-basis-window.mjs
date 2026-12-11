import {compareTimeBases} from './time-basis-reference.mjs';
import {compareTimeBasisCastings} from './time-basis-casting.mjs';
/** Partition one original physical event window into civil-minute slices.
 * Bounds supplied by the caller must apply throughout the original event.
 * Never form a Cartesian product between different physical slices or bases.
 */
export function compareTimeBasisWindow(request){
 const keys=['time','datePolicy','dayPolicy','yearPolicy','leapPolicy','residuePolicy','mutualPolicy','rolePolicy'];
 if(!request||typeof request!=='object'||Array.isArray(request)||Object.keys(request).length!==keys.length||!keys.every(k=>Object.hasOwn(request,k)))throw Error('CASTING_FIELDS');
 const {time}=request;
 const validated=compareTimeBases(time);
 if(time.utcOffsetMinutes!==480)throw Error('CALENDAR_OFFSET_UNSUPPORTED');
 if(time.durationSeconds>7200)throw Error('WINDOW_LIMIT_7200_SECONDS');
 const {startEpochSecond,endEpochSecondExclusive}=validated.physicalUTC,T=validated.ticksPerSecond;
 const slices=[];
 for(let cursor=startEpochSecond;cursor<endEpochSecondExclusive;){
  const civil=new Date((cursor+480*60)*1000).toISOString();
  const date=civil.slice(0,10),second=Number(civil.slice(11,13))*3600+Number(civil.slice(14,16))*60+Number(civil.slice(17,19));
  const next=Math.min(endEpochSecondExclusive,cursor+60-second%60);
  const physicalUTC={startEpochSecond:cursor,endEpochSecondExclusive:next};
  if(date<'2025-01-01'||date>'2027-12-31'){
   slices.push({physicalUTC,civilDate:date,status:'unresolved',reason:'PHYSICAL_DATE_OUT_OF_COVERAGE',result:null,supports:[]});
  }else{
   const result=compareTimeBasisCastings({...request,time:{...time,civilDate:date,startSecond:second,durationSeconds:next-cursor}});
   const supports=[];
   const c0=second*T,c1=(second+next-cursor)*T,origin=cursor*T-c0;
   for(const [basis,entry] of Object.entries(result.basisResults)){
    const clock=result.clockComparison.candidates[basis];
    if(clock.status==='unresolved')continue;
    const low=clock.startTick-c0,high=clock.endTickExclusive-c1;
    entry.alternatives.forEach((alt,index)=>{
     const start=Math.max(c0,alt.segment.startTick-high),end=Math.min(c1,alt.segment.endTickExclusive-low);
     if(start>=end)throw Error('SUPPORT_INVARIANT');
     supports.push({basis,alternativeIndex:index,startEpochTick:start+origin,endEpochTickExclusive:end+origin,kind:'MARGINAL_POSSIBILITY_ENVELOPE'});
    });
   }
   slices.push({physicalUTC,civilDate:date,status:'conditional_slice',result,supports});
  }
  cursor=next;
 }
 return {version:'time-basis-window-r0.1',physicalUTC:validated.physicalUTC,ticksPerSecond:T,policies:{datePolicy:request.datePolicy,dayPolicy:request.dayPolicy,yearPolicy:request.yearPolicy,leapPolicy:request.leapPolicy,residuePolicy:request.residuePolicy,mutualPolicy:request.mutualPolicy,rolePolicy:request.rolePolicy},slices,status:slices.some(x=>x.result===null)?'partial_physical_coverage':'conditional_slices',limitations:['UTC_PLUS_8_ONLY','MAX_7200_SECONDS','CALLER_RANGES_MUST_COVER_ENTIRE_EVENT','MARGINAL_SUPPORT_NOT_JOINT_FEASIBILITY_OR_PROBABILITY','PUBLISHED_JIE_MINUTE_UNCERTAINTY_RETAINED','NO_CROSS_SLICE_CARTESIAN_PRODUCT','NO_HISTORICAL_ADOPTION_OR_PREDICTION']};
}
