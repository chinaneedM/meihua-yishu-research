import assert from 'node:assert/strict';
import {getCalendarDay,resolveCalendarInput} from '../src/calendar-reference.mjs';
import {castNumeric} from '../src/numeric-casting.mjs';
const format=new Intl.DateTimeFormat('en-u-ca-chinese',{timeZone:'Asia/Hong_Kong',year:'numeric',month:'numeric',day:'numeric'});
assert.equal(format.resolvedOptions().calendar,'chinese');
let days=0,leapDays=0,jieDates=0,lichunDates=0;
for(let t=Date.UTC(2025,0,1);t<Date.UTC(2027,0,1);t+=86400000){
 const d=new Date(t).toISOString().slice(0,10),a=getCalendarDay(d);
 const f=Object.fromEntries(format.formatToParts(new Date(t+4*3600000)).filter(x=>x.type!=='literal').map(x=>[x.type,x.value]));
 assert.deepEqual([a.lunar.year,a.lunar.month,a.lunar.day,a.lunar.leap],[Number(f.relatedYear),parseInt(f.month,10),Number(f.day),f.month.endsWith('bis')],d);
 days++;leapDays+=Number(a.lunar.leap);jieDates+=Number(a.monthReferences.jieOptions.length===2);lichunDates+=Number(a.lichunYearOptions.length===2);
}
assert.deepEqual([days,leapDays,jieDates,lichunDates],[730,29,24,2]);
const req=(date,hour=12,minute=0,yearPolicy='lunar_new_year',dayPolicy='midnight',leapPolicy='named')=>({date,hour,minute,offsetMinutes:480,yearPolicy,dayPolicy,leapPolicy});
const rows=[
 [req('2025-01-30'),[6,1,2,7],['天地否',4,'风地观']],
 [req('2025-01-30',12,0,'lichun'),[5,1,2,7],['地山谦',3,'坤为地']],
 [req('2026-02-10'),[6,12,23,7],['天地否',6,'泽地萃']],
 [req('2026-02-10',12,0,'lichun'),[7,12,23,7],['泽天夬',1,'泽风大过']],
 [req('2025-08-08'),[6,6,15,7],['火泽睽',4,'山泽损']],
 [req('2025-08-08',12,0,'lunar_new_year','midnight','following'),[6,7,15,7],['雷火丰',5,'泽火革']],
 [req('2025-08-08',23,30),[6,6,15,1],['火雷噬嗑',4,'山雷颐']],
 [req('2025-08-08',23,30,'lunar_new_year','late_zi'),[6,6,16,1],['雷风恒',5,'泽风大过']],
 [req('2025-08-22',23,30),[6,6,29,1],['天泽履',6,'兑为泽']],
 [req('2025-08-22',23,30,'lunar_new_year','late_zi'),[6,7,1,1],['水山蹇',3,'水地比']],
 [req('2025-01-28',23,30),[5,12,29,1],['水山蹇',5,'地山谦']],
 [req('2025-01-28',23,30,'lunar_new_year','late_zi'),[6,1,1,1],['地天泰',3,'地泽临']]
];
let cases=0;
for(const [q,input,expected] of rows){
 const a=resolveCalendarInput(q);assert.deepEqual(a.input,input);
 const c=castNumeric({method:'datetime',input:a.input,methodPolicy:'fixed',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'}).candidates[0].structure;
 assert.deepEqual([c.main.identity.fullName,c.moving,c.changed.identity.fullName],expected,q.date);cases++;
}
let hours=0;
for(let h=0;h<24;h++)for(const m of [0,59]){
 const expected=[1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,1][h];
 assert.equal(resolveCalendarInput(req('2025-06-01',h,m)).hour.number,expected);hours++;
}
const l=resolveCalendarInput(req('2025-02-03',12,0,'lichun'));assert.equal(l.input,null);assert.deepEqual(l.yearOptions.map(x=>x.number),[5,6]);
const u=resolveCalendarInput(req('2025-08-08',12,0,'lunar_new_year','midnight','unresolved'));assert.equal(u.input,null);assert.deepEqual(u.unresolved,['LEAP_MONTH_POLICY_UNRESOLVED']);
const j=getCalendarDay('2025-08-07');assert.deepEqual(j.monthReferences.jieOptions.map(x=>x.number),[6,7]);
const f=getCalendarDay('2025-08-08');assert.equal(f.monthReferences.lunarNamed.element,'土');assert.equal(f.monthReferences.jieOptions[0].element,'金');
const late=resolveCalendarInput(req('2025-08-22',23,59,'lunar_new_year','late_zi'));assert.equal(late.actual.lunar.month,6);assert.equal(late.effectiveLunar.month,7);
let invalid=0;
for(const [q,e] of [[req('2025-02-29'),'CIVIL_DATE'],[req('2024-12-31'),'DATE_OUT_OF_COVERAGE'],[req('2026-12-31',23,0,'lunar_new_year','late_zi'),'DATE_OUT_OF_COVERAGE'],[{...req('2025-01-01'),offsetMinutes:540},'OFFSET_UNSUPPORTED'],[req('2025-01-01',24),'CIVIL_TIME'],[req('2025-01-01',12,60),'CIVIL_TIME'],[req('2025-01-01',12,0,'auto'),'YEAR_POLICY'],[req('2025-01-01',12,0,'lichun','auto'),'DAY_POLICY'],[req('2025-01-01',12,0,'lichun','midnight','auto'),'LEAP_POLICY']]){assert.throws(()=>resolveCalendarInput(q),new RegExp(e));invalid++;}
console.log(JSON.stringify({node:process.version,icu:process.versions.icu,days,leapDays,jieDates,lichunDates,cases,hours,invalid,unresolved:2,monthReferenceChecks:3}));
