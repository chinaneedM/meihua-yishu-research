import {resolveCalendarInput} from './calendar-reference.mjs';
const TERMS={"2025-01-05":{"name":"小寒","minute":633,"sourceId":"MH-S-0065","longitude":285},"2025-02-03":{"name":"立春","minute":1330,"sourceId":"MH-S-0065","longitude":315},"2025-03-05":{"name":"惊蛰","minute":967,"sourceId":"MH-S-0065","longitude":345},"2025-04-04":{"name":"清明","minute":1249,"sourceId":"MH-S-0065","longitude":15},"2025-05-05":{"name":"立夏","minute":837,"sourceId":"MH-S-0065","longitude":45},"2025-06-05":{"name":"芒种","minute":1077,"sourceId":"MH-S-0065","longitude":75},"2025-07-07":{"name":"小暑","minute":245,"sourceId":"MH-S-0065","longitude":105},"2025-08-07":{"name":"立秋","minute":832,"sourceId":"MH-S-0065","longitude":135},"2025-09-07":{"name":"白露","minute":1012,"sourceId":"MH-S-0065","longitude":165},"2025-10-08":{"name":"寒露","minute":521,"sourceId":"MH-S-0065","longitude":195},"2025-11-07":{"name":"立冬","minute":724,"sourceId":"MH-S-0065","longitude":225},"2025-12-07":{"name":"大雪","minute":305,"sourceId":"MH-S-0065","longitude":255},"2026-01-05":{"name":"小寒","minute":983,"sourceId":"MH-S-0066","longitude":285},"2026-02-04":{"name":"立春","minute":242,"sourceId":"MH-S-0066","longitude":315},"2026-03-05":{"name":"惊蛰","minute":1319,"sourceId":"MH-S-0066","longitude":345},"2026-04-05":{"name":"清明","minute":160,"sourceId":"MH-S-0066","longitude":15},"2026-05-05":{"name":"立夏","minute":1189,"sourceId":"MH-S-0066","longitude":45},"2026-06-05":{"name":"芒种","minute":1428,"sourceId":"MH-S-0066","longitude":75},"2026-07-07":{"name":"小暑","minute":597,"sourceId":"MH-S-0066","longitude":105},"2026-08-07":{"name":"立秋","minute":1183,"sourceId":"MH-S-0066","longitude":135},"2026-09-07":{"name":"白露","minute":1361,"sourceId":"MH-S-0066","longitude":165},"2026-10-08":{"name":"寒露","minute":869,"sourceId":"MH-S-0066","longitude":195},"2026-11-07":{"name":"立冬","minute":1072,"sourceId":"MH-S-0066","longitude":225},"2026-12-07":{"name":"大雪","minute":653,"sourceId":"MH-S-0066","longitude":255}};
/** Civil minute input represents an entire minute, not a known second. */
export function resolveCalendarMinute(request){
 const base=resolveCalendarInput(request);
 const term=TERMS[base.actual.date];
 const clock=request.hour*60+request.minute;
 const side=!term?'not_transition_day':clock<term.minute-1?'before':clock>term.minute?'after':'published_minute_window_unresolved';
 const index=side==='before'?0:side==='after'?1:null;
 const select=options=>index!==null&&options.length===2?[options[index]]:[...options];
 if((base.actual.monthReferences.jieOptions.length===2)!==!!term)throw Error('JIE_DATA_COVERAGE');
 const jieOptions=select(base.actual.monthReferences.jieOptions);
 const lichunYearOptions=term?.name==='立春'?select(base.actual.lichunYearOptions):[...base.actual.lichunYearOptions];
 const yearOptions=request.yearPolicy==='lichun'?lichunYearOptions:[...base.yearOptions];
 const unresolved=base.unresolved.filter(x=>x!=='LICHUN_INSTANT_UNKNOWN');
 if(request.yearPolicy==='lichun'&&yearOptions.length!==1)unresolved.push('LICHUN_INSTANT_UNKNOWN');
 const input=unresolved.length?null:[yearOptions[0].number,base.castingMonthNumber,base.effectiveLunar.day,base.hour.number];
 return {...base,version:'calendar-minute-reference-r0.3',status:unresolved.length?'unresolved':'conditional_reference',yearOptions,input,unresolved,minuteReferences:{precision:term?'published_minute_no_seconds':'not_transition_day',term:term?{...term,date:base.actual.date,offsetMinutes:480}:null,side,jieOptions,lichunYearOptions,sourceIds:term?[...base.actual.sourceIds,term.sourceId]:[...base.actual.sourceIds]},limitations:[...base.limitations,'PUBLISHED_MINUTE_AND_PRECEDING_MINUTE_AMBIGUOUS','NO_EPHEMERIS_RUNTIME']};
}
