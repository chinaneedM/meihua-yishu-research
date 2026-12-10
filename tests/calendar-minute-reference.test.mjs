import assert from 'node:assert/strict';
import {resolveCalendarMinute} from '../src/calendar-minute-reference.mjs';
import {resolveCalendarInput} from '../src/calendar-reference.mjs';
const rows=[["2025-02-03",1330,true,5,6,12,1],["2026-02-04",242,true,6,7,12,1],["2025-08-07",832,false,6,6,6,7],["2026-08-07",1183,false,7,7,6,7]];
const req=(date,clock,yearPolicy='lichun',dayPolicy='midnight',leapPolicy='named')=>({date,hour:Math.floor(clock/60),minute:clock%60,offsetMinutes:480,yearPolicy,dayPolicy,leapPolicy});
let minutes=0;
for(const [date,boundary,lichun,y0,y1,m0,m1] of rows){
 for(let m=0;m<1440;m++){
  const q=req(date,m),x=resolveCalendarMinute(q),b=resolveCalendarInput(q);
  assert.deepEqual(x.minuteReferences.jieOptions.map(z=>z.number),m<boundary?[m0]:m>boundary?[m1]:[m0,m1]);
  assert.deepEqual(x.yearOptions.map(z=>z.number),lichun?(m<boundary?[y0]:m>boundary?[y1]:[y0,y1]):[y0]);
  assert.equal(x.input===null,lichun&&m===boundary);
  assert.deepEqual(x.actual,b.actual);assert.deepEqual(x.effectiveLunar,b.effectiveLunar);
  if(x.input!==null)assert.deepEqual(x.input.slice(1),[b.castingMonthNumber,b.effectiveLunar.day,b.hour.number]);
  minutes++;
 }
}
assert.equal(minutes,5760);
const noTime=resolveCalendarMinute(req('2025-03-05',720));assert.equal(noTime.minuteReferences.precision,'date_level_only');assert.equal(noTime.minuteReferences.jieOptions.length,2);
const equalLunar=resolveCalendarMinute(req('2025-02-03',1330,'lunar_new_year'));assert.equal(equalLunar.input[0],6);assert.equal(equalLunar.minuteReferences.jieOptions.length,2);
const late=resolveCalendarMinute(req('2025-02-03',23*60,'lichun','late_zi'));assert.equal(late.effectiveDate,'2025-02-04');assert.equal(late.input[0],6);assert.equal(late.minuteReferences.term.date,'2025-02-03');
const leap=resolveCalendarMinute(req('2025-08-07',900,'lichun','midnight','unresolved'));assert.equal(leap.input,null);assert.deepEqual(leap.unresolved,['LEAP_MONTH_POLICY_UNRESOLVED']);
assert.throws(()=>resolveCalendarMinute({...req('2025-02-03',720),offsetMinutes:540}),/OFFSET_UNSUPPORTED/);
console.log(JSON.stringify({minutes,extraCases:5}));
