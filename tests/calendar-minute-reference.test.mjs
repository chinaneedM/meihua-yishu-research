import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolveCalendarMinute} from '../src/calendar-minute-reference.mjs';
import {resolveCalendarInput,getCalendarDay} from '../src/calendar-reference.mjs';
const data=JSON.parse(readFileSync(new URL('../docs/JIE-PUBLISHED-TIMES-2025-2026.json',import.meta.url),'utf8')).records;
const req=(date,clock,yearPolicy='lichun',dayPolicy='midnight',leapPolicy='named')=>({date,hour:Math.floor(clock/60),minute:clock%60,offsetMinutes:480,yearPolicy,dayPolicy,leapPolicy});
const r=(n,k)=>(n%k+k)%k;
let minutes=0,ambiguousMonth=0,ambiguousYear=0,nonTransition=0;
assert.equal(data.length,24);
assert.equal(new Set(data.map(x=>x.date)).size,24);
for(const t of data){
 const instant=new Date(t.jst),hk=new Date(instant.getTime()+8*3600000).toISOString();
 assert.equal(hk.slice(0,10),t.date);assert.equal(Number(hk.slice(11,13))*60+Number(hk.slice(14,16)),t.minute);
 const month=Number(t.date.slice(5,7)),year=Number(t.date.slice(0,4)),after=month===1?12:month-1,before=after===1?12:after-1;
 assert.equal(t.longitude,r(285+30*(month-1),360));
 const lichun=month===2;
 const yearAfter=r(year-4,12)+1,yearBefore=r(year-5,12)+1;
 for(let m=0;m<1440;m++){
  const q=req(t.date,m),x=resolveCalendarMinute(q),b=resolveCalendarInput(q);
  const amb=m>=t.minute-1&&m<=t.minute;
  const monthExpected=amb?[before,after]:m<t.minute-1?[before]:[after];
  const yearExpected=lichun?(amb?[yearBefore,yearAfter]:m<t.minute-1?[yearBefore]:[yearAfter]):[month===1?yearBefore:yearAfter];
  assert.deepEqual(x.minuteReferences.jieOptions.map(z=>z.number),monthExpected);
  assert.deepEqual(x.yearOptions.map(z=>z.number),yearExpected);
  assert.equal(x.input===null,lichun&&amb);
  assert.equal(x.minuteReferences.term.minute,t.minute);assert.equal(x.minuteReferences.term.sourceId,t.sourceId);
  assert.deepEqual(x.actual,b.actual);assert.deepEqual(x.effectiveLunar,b.effectiveLunar);
  if(x.input!==null)assert.deepEqual(x.input.slice(1),[b.castingMonthNumber,b.effectiveLunar.day,b.hour.number]);
  minutes++;ambiguousMonth+=Number(amb);ambiguousYear+=Number(lichun&&amb);
 }
}
for(let t=Date.UTC(2025,0,1);t<Date.UTC(2027,0,1);t+=86400000){
 const date=new Date(t).toISOString().slice(0,10),b=getCalendarDay(date);
 assert.equal(data.some(x=>x.date===date),b.monthReferences.jieOptions.length===2);
 if(!data.some(x=>x.date===date)){const x=resolveCalendarMinute(req(date,720));assert.equal(x.minuteReferences.term,null);assert.equal(x.minuteReferences.jieOptions.length,1);nonTransition++;}
}
assert.deepEqual([minutes,ambiguousMonth,ambiguousYear,nonTransition],[34560,48,4,706]);
const eq=resolveCalendarMinute(req('2025-02-03',1330,'lunar_new_year'));assert.equal(eq.input[0],6);assert.equal(eq.minuteReferences.jieOptions.length,2);
const late=resolveCalendarMinute(req('2025-02-03',1380,'lichun','late_zi'));assert.equal(late.effectiveDate,'2025-02-04');assert.equal(late.input[0],6);assert.equal(late.minuteReferences.term.date,'2025-02-03');
const leap=resolveCalendarMinute(req('2025-08-07',900,'lichun','midnight','unresolved'));assert.equal(leap.input,null);assert.deepEqual(leap.unresolved,['LEAP_MONTH_POLICY_UNRESOLVED']);
const across=resolveCalendarMinute(req('2026-06-05',1428));assert.equal(across.minuteReferences.term.name,'芒种');assert.equal(across.minuteReferences.jieOptions.length,2);
assert.throws(()=>resolveCalendarMinute({...req('2025-02-03',720),offsetMinutes:540}),/OFFSET_UNSUPPORTED/);
console.log(JSON.stringify({minutes,ambiguousMonth,ambiguousYear,nonTransition,extraCases:5}));
