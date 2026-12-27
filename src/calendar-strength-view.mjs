import {castCalendar} from './calendar-casting.mjs';
import {getCalendarDay} from './calendar-reference.mjs';
import {getBranchStrengthReference} from './branch-strength-reference.mjs';
/** Explicit independent reference columns; no chosen month/day policy or combined strength. */
export function compareCalendarStrength(request){
 const chart=castCalendar(request),c=chart.calendar,d=chart.dayReferences;
 const actual=c.actual,effective=getCalendarDay(c.effectiveDate);
 const columns=[];
 const add=(id,date,branch,detail)=>columns.push({id,date,detail,...getBranchStrengthReference(branch)});
 add('actual_lunar_named_month',actual.date,actual.monthReferences.lunarNamed.branch,{lunar:actual.lunar});
 add('effective_lunar_named_month',effective.date,effective.monthReferences.lunarNamed.branch,{lunar:effective.lunar});
 c.minuteReferences.jieOptions.forEach((m,i)=>add('physical_jie_month_'+i,actual.date,m.branch,{term:c.minuteReferences.term,side:c.minuteReferences.side}));
 add('actual_day_label',d.actual.date,d.actual.branch,{ganzhi:d.actual.ganzhi});
 add('effective_day_label',d.effectiveForCasting.date,d.effectiveForCasting.branch,{ganzhi:d.effectiveForCasting.ganzhi});
 const rows=chart.casting===null?[]:chart.casting.candidates.map((candidate,index)=>{
  const s=candidate.structure;
  if(!s)return {index,status:'moving_unresolved',rows:[]};
  const entries=[];
  const row=(role,trigram,mutualPolicy=null)=>entries.push({role,mutualPolicy,trigram:trigram.name,element:trigram.element,states:columns.map(x=>({columnId:x.id,state:x.states.find(y=>y.trigram===trigram.name).state}))});
  row('main_upper',s.main.upper);row('main_lower',s.main.lower);
  row('changed_upper',s.changed.upper);row('changed_lower',s.changed.lower);
  if(s.roles){row('body',s.roles.body);row('use',s.roles.use);row('changed_use',s.changed[s.roles.useSide]);}
  for(const m of s.mutuals){
   row('mutual_upper',m.hexagram.upper,m.policy);row('mutual_lower',m.hexagram.lower,m.policy);
   if(m.mutualRoles){row('mutual_body',m.mutualRoles.body,m.policy);row('mutual_use',m.mutualRoles.use,m.policy);}
  }
  return {index,status:'conditional_rows',rows:entries};
 });
 return {version:'calendar-strength-view-r0.1',chart,columns,chartRows:rows,limitations:['TEXT_BOUND_WANG_SHUAI_ONLY','UNSPECIFIED_NOT_NEUTRAL','NAMED_LUNAR_MONTH_NOT_CASTING_MONTH_NUMBER','ACTUAL_EFFECTIVE_REFERENCES_NOT_ADOPTED','JIE_USES_ORIGINAL_PHYSICAL_MINUTE','NO_YEAR_AXIS_OR_COMBINED_WEIGHT','NO_PREDICTION']};
}
