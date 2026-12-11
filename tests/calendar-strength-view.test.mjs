import {compareCalendarStrength} from '../src/calendar-strength-view.mjs';
import {castCalendar} from '../src/calendar-casting.mjs';
const base={calendar:{date:'2025-02-03',hour:22,minute:10,offsetMinutes:480,yearPolicy:'lichun',dayPolicy:'midnight',leapPolicy:'named'},residuePolicy:'six',mutualPolicy:'compare',rolePolicy:'standard'};
const run=(c={},p={})=>compareCalendarStrength({...base,...p,calendar:{...base.calendar,...c}});
let fixtures=0;function same(a,b,t){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(t+' '+JSON.stringify(a)+' != '+JSON.stringify(b));}function eq(a,b,t){same(a,b,t);fixtures++;}
const at=run();eq(at.columns.map(x=>x.id),['actual_lunar_named_month','effective_lunar_named_month','physical_jie_month_0','physical_jie_month_1','actual_day_label','effective_day_label'],'separate columns');
eq(at.chartRows,[],'no chart when Lichun unresolved');eq(at.columns.filter(x=>x.id.startsWith('physical_jie')).map(x=>x.referenceBranch),['丑','寅'],'term alternatives');
const before=run({minute:8});eq(before.columns.filter(x=>x.id.startsWith('physical_jie')).map(x=>x.referenceBranch),['丑'],'before');
const after=run({minute:11});eq(after.columns.filter(x=>x.id.startsWith('physical_jie')).map(x=>x.referenceBranch),['寅'],'after');
const leap=run({date:'2025-07-25',hour:12,minute:0,yearPolicy:'lunar_new_year',leapPolicy:'following'});eq(leap.chart.calendar.castingMonthNumber,7,'casting month follows');eq(leap.columns[0].referenceBranch,'未','lunar named month stays six');eq(leap.columns[1].referenceBranch,'未','effective named month stays six');
const late=run({date:'2025-01-28',hour:23,minute:0,yearPolicy:'lunar_new_year',dayPolicy:'late_zi'});eq(late.columns.slice(0,2).map(x=>[x.date,x.referenceBranch]),[['2025-01-28','丑'],['2025-01-29','寅']],'actual/effective named months');eq(late.columns.slice(-2).map(x=>x.date),['2025-01-28','2025-01-29'],'day references');
const pure=run({date:'2025-01-29',hour:13,minute:30,yearPolicy:'lunar_new_year'});eq(pure.chart.casting.candidates[0].mainIdentity.fullName,'坤为地','pure case');eq(pure.chartRows[0].rows.some(x=>x.role==='mutual_body'||x.role==='mutual_use'),false,'pure roles unresolved');eq(pure.chartRows[0].rows.filter(x=>x.role==='mutual_upper').length,2,'mutual policies retained');
const noRole=run({date:'2025-01-29',hour:12,minute:0,yearPolicy:'lunar_new_year'},{rolePolicy:'none'});eq(noRole.chartRows[0].rows.some(x=>['body','use','changed_use','mutual_body','mutual_use'].includes(x.role)),false,'none roles');
const stateMap={木:['木','土'],火:['火','金'],土:['土','水'],金:['金','木'],水:['水','火']};
const elMap={乾:'金',兑:'金',离:'火',震:'木',巽:'木',坎:'水',艮:'土',坤:'土'};
const branchMap={子:'水',丑:'土',寅:'木',卯:'木',辰:'土',巳:'火',午:'火',未:'土',申:'金',酉:'金',戌:'土',亥:'水'};
let cases=0,cols=0,cells=0,roleRows=0,unresolved=0,coverageRejected=0;
for(let ms=Date.UTC(2025,0,1);ms<=Date.UTC(2027,11,31);ms+=86400000){
 const date=new Date(ms).toISOString().slice(0,10);
 for(const hour of [0,12,23])for(const dayPolicy of ['midnight','late_zi']){
  const req={...base,calendar:{...base.calendar,date,hour,minute:0,dayPolicy,leapPolicy:'unresolved'}};
  if(date==='2027-12-31'&&hour===23&&dayPolicy==='late_zi'){let rejected=false;try{compareCalendarStrength(req)}catch(e){rejected=e.message==='DATE_OUT_OF_COVERAGE'}same(rejected,true,'coverage');coverageRejected++;continue;}
  const o=compareCalendarStrength(req);same(o.chart,castCalendar(req),'casting unchanged');cases++;
  for(const c of o.columns){same(c.referenceElement,branchMap[c.referenceBranch],'branch element');cols++;for(const v of c.states){const [w,k]=stateMap[c.referenceElement];same(v.element,elMap[v.trigram],'element');same(v.state,v.element===w?'旺':v.element===k?'衰':'未明列','state');cells++;}}
  for(const cr of o.chartRows)for(const row of cr.rows){same(row.states,o.columns.map(c=>({columnId:c.id,state:c.states.find(x=>x.trigram===row.trigram).state})),'role row exact');roleRows++;}
  if(o.chart.casting===null){same(o.chartRows,[],'unresolved');unresolved++;}
 }
}
console.log(JSON.stringify({fixtures,cases,columns:cols,cells,roleRows,unresolved,coverageRejected}));
