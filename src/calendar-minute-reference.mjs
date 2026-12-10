import {resolveCalendarInput} from './calendar-reference.mjs';
const TERMS={
  "2025-02-03": {
    "name": "立春",
    "minute": 1330,
    "sourceId": "MH-S-0061"
  },
  "2026-02-04": {
    "name": "立春",
    "minute": 242,
    "sourceId": "MH-S-0062"
  },
  "2025-08-07": {
    "name": "立秋",
    "minute": 832,
    "sourceId": "MH-S-0063"
  },
  "2026-08-07": {
    "name": "立秋",
    "minute": 1183,
    "sourceId": "MH-S-0064"
  }
};
function refinePublishedMinute(base){
 const term=TERMS[base.actual.date];
 const clock=base.request.hour*60+base.request.minute;
 const side=!term?"no_published_minute":clock<term.minute?"before":clock>term.minute?"after":"published_minute_unresolved";
 const index=side==="before"?0:side==="after"?1:null;
 const select=(options)=>index!==null&&options.length===2?[options[index]]:[...options];
 const jieOptions=select(base.actual.monthReferences.jieOptions);
 const lichunYearOptions=term?.name==="立春"?select(base.actual.lichunYearOptions):[...base.actual.lichunYearOptions];
 const yearOptions=base.request.yearPolicy==="lichun"?lichunYearOptions:[...base.yearOptions];
 const unresolved=base.unresolved.filter(x=>x!=="LICHUN_INSTANT_UNKNOWN");
 if(base.request.yearPolicy==="lichun"&&yearOptions.length!==1)unresolved.push("LICHUN_INSTANT_UNKNOWN");
 const input=unresolved.length?null:[yearOptions[0].number,base.castingMonthNumber,base.effectiveLunar.day,base.hour.number];
 return {...base,version:"calendar-minute-reference-r0.2",status:unresolved.length?"unresolved":"conditional_reference",yearOptions,input,unresolved,minuteReferences:{precision:term?"published_minute_no_seconds":"date_level_only",term:term?{...term,date:base.actual.date,offsetMinutes:480}:null,side,jieOptions,lichunYearOptions,sourceIds:term?[...base.actual.sourceIds,term.sourceId]:[...base.actual.sourceIds]},limitations:[...base.limitations,"ONLY_FOUR_PUBLISHED_JIE_MINUTES","PUBLISHED_MINUTE_ITSELF_REMAINS_AMBIGUOUS"]};
}
export function resolveCalendarMinute(request){return refinePublishedMinute(resolveCalendarInput(request));}
