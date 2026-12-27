import {readFileSync} from 'node:fs';
import {getCalendarDay} from '../src/calendar-reference.mjs';
import {resolveCalendarMinute} from '../src/calendar-minute-reference.mjs';
import {getDayGanzhi} from '../src/day-ganzhi-reference.mjs';
import {castCalendar} from '../src/calendar-casting.mjs';
import {compareCalendarStrength} from '../src/calendar-strength-view.mjs';
import {compareTimeBasisCastings} from '../src/time-basis-casting.mjs';
import {compareTimeBasisWindow} from '../src/time-basis-window.mjs';
import {compareTimeBasisJointWindow} from '../src/time-basis-joint-window.mjs';
const d=JSON.parse(readFileSync(new URL('../docs/HKO-2027-DAILY-TRANSCRIPTION-B085.json',import.meta.url),'utf8'));
const f=JSON.parse(readFileSync(new URL('../docs/CALENDAR-2027-OFFICIAL-FIXTURES-B084.json',import.meta.url),'utf8'));
function same(a,b,t){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(t+" "+JSON.stringify(a)+" != "+JSON.stringify(b))}
const policy={residuePolicy:"six",mutualPolicy:"ordinary",rolePolicy:"standard"};
const req=(date,hour,minute,yearPolicy="lunar_new_year",dayPolicy="midnight")=>({date,hour,minute,offsetMinutes:480,yearPolicy,dayPolicy,leapPolicy:"named"});
let daily=0,anchors=0,continuity=0,minutes=0,monthAmb=0,yearAmb=0,nonTransition=0,castingChecks=0,solarChecks=0,roleChecks=0,edgeChecks=0;
for(const row of d.days){const x=getCalendarDay(row.date);same([x.lunar.year,x.lunar.month,x.lunar.day,x.lunar.leap],[row.year,row.month,row.day,row.leap],row.date);daily++;}
for(const row of f.dayGanzhiAnchors){same(getDayGanzhi(row.date).ganzhi,row.observed,row.date);anchors++}
const stems="甲乙丙丁戊己庚辛壬癸",branches="子丑寅卯辰巳午未申酉戌亥";const epoch=Date.UTC(2025,0,1);
for(let t=Date.UTC(2027,0,1);t<=Date.UTC(2027,11,31);t+=86400000){const date=new Date(t).toISOString().slice(0,10),i=(6+(t-epoch)/86400000)%60;same(getDayGanzhi(date).ganzhi,stems[i%10]+branches[i%12],"cycle");continuity++}
const j=f.terms.filter((x,i)=>i%2===0);
for(const [i,row] of j.entries()){const [date,hm]=row.hko.split(" "),[hh,mm]=hm.split(":").map(Number),p=hh*60+mm;const after=i===0?12:i,before=after===1?12:after-1;for(let m=0;m<1440;m++){const x=resolveCalendarMinute(req(date,Math.floor(m/60),m%60,"lichun"));const amb=m>=p-1&&m<=p;const n=amb?[before,after]:m<p-1?[before]:[after];same(x.minuteReferences.jieOptions.map(z=>z.number),n,"jie "+date);same(x.minuteReferences.term.minute,p,"published minute");same(x.minuteReferences.term.sourceId,"MH-S-0120","provenance");const year=i===1?(amb?[7,8]:m<p-1?[7]:[8]):[i===0?7:8];same(x.yearOptions.map(z=>z.number),year,"year");same(x.input===null,i===1&&amb,"ambiguity");minutes++;monthAmb+=Number(amb);yearAmb+=Number(i===1&&amb)}}
for(const row of d.days){if(!j.some(x=>x.hko.startsWith(row.date))){same(resolveCalendarMinute(req(row.date,12,0)).minuteReferences.term,null,"no transition");nonTransition++}
 for(const hour of [0,12,23])for(const dayPolicy of ["midnight","late_zi"])for(const yearPolicy of ["lunar_new_year","lichun"]){
 const c=req(row.date,hour,0,yearPolicy,dayPolicy);
 const time={civilDate:row.date,startSecond:hour*3600,durationSeconds:60,utcOffsetMinutes:480,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0],equationSource:"synthetic identity",boundaryPolicy:"centered_equal_hours"};
 const tr={time,datePolicy:"fixed_civil_date",dayPolicy,yearPolicy,leapPolicy:"named",...policy};
 if(row.date==="2027-12-31"&&hour===23&&dayPolicy==="late_zi"){let reason;try{castCalendar({calendar:c,...policy})}catch(e){reason=e.message}same(reason,"DATE_OUT_OF_COVERAGE","end rejection");same(compareTimeBasisCastings(tr).basisResults.civil.alternatives[0].unresolved,["DATE_LABEL_OUT_OF_COVERAGE"],"solar rejection");edgeChecks++;continue}
 const o=castCalendar({calendar:c,...policy}),v=compareCalendarStrength({calendar:c,...policy}),s=compareTimeBasisCastings(tr);same(o,v.chart,"unchanged chart");castingChecks++;
 for(const b of Object.values(s.basisResults)){same(b.alternatives[0].input,o.calendar.input,"identity input");same(b.alternatives[0].casting,o.casting,"identity chart");solarChecks++}
 for(const cr of v.chartRows)for(const role of cr.rows){same(role.states,v.columns.map(x=>({columnId:x.id,state:x.states.find(y=>y.trigram===role.trigram).state})),"role");roleChecks++}
 }
}
const boundary=castCalendar({calendar:req("2026-12-31",23,0,"lunar_new_year","late_zi"),...policy});same(boundary.calendar.effectiveDate,"2027-01-01","cross year");same(boundary.calendar.input,[7,11,24,1],"cross year input");edgeChecks++;
for(const date of ["2026-12-31","2027-12-31"]){const t={time:{civilDate:date,startSecond:86390,durationSeconds:20,utcOffsetMinutes:480,longitudeArcSecondsRange:[432000,432000],ut1MinusUtcSecondsRange:[0,0],equationOfTimeSecondsRange:[0,0],equationSource:"synthetic",boundaryPolicy:"centered_equal_hours"},datePolicy:"fixed_civil_date",dayPolicy:"midnight",yearPolicy:"lunar_new_year",leapPolicy:"named",...policy};const w=compareTimeBasisWindow(t),joint=compareTimeBasisJointWindow(t);same(w.slices[1].status,date==="2026-12-31"?"conditional_slice":"unresolved","window coverage");same(joint.slices[1].status,date==="2026-12-31"?"conditional_joint_clock_envelope":"unresolved","joint coverage");edgeChecks+=2}
let rejected=0;for(const date of ["2028-01-01","2027-02-29","2024-12-31"]){try{getCalendarDay(date)}catch{rejected++}}same(rejected,3,"date rejection");
const stats={daily,anchors,continuity,minutes,monthAmb,yearAmb,nonTransition,castingChecks,solarChecks,roleChecks,edgeChecks,rejected};
same(stats,{daily:365,anchors:24,continuity:365,minutes:17280,monthAmb:24,yearAmb:2,nonTransition:353,castingChecks:4378,solarChecks:13134,roleChecks:48158,edgeChecks:7,rejected:3},"2027 coverage");
console.log(JSON.stringify(stats));
