import {castCalendar} from '../src/calendar-casting.mjs';
import {castNumeric} from '../src/numeric-casting.mjs';
const anchor=Date.UTC(2025,0,1),end=Date.UTC(2026,11,31),step=86400000;
const stem='甲乙丙丁戊己庚辛壬癸',branch='子丑寅卯辰巳午未申酉戌亥';
const date=t=>new Date(t).toISOString().slice(0,10);
const label=t=>{const i=(6+(t-anchor)/step)%60;return stem[i%10]+branch[i%12]};
const p={residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
function same(a,b,tag){if(a!==b)throw Error(tag+': '+a+' != '+b)}
let combinations=0,changed=0,rangeRejects=0,unresolved=0;
for(let t=anchor;t<=end;t+=step)for(const [hour,minute] of [[0,0],[22,59],[23,0]])for(const dayPolicy of ['midnight','late_zi']){
 const request={calendar:{date:date(t),hour,minute,offsetMinutes:480,yearPolicy:'lunar_new_year',dayPolicy,leapPolicy:'named'},...p};
 const effective=t+(dayPolicy==='late_zi'&&hour===23?step:0);
 if(effective>end){let reason;try{castCalendar(request)}catch(e){reason=e.message}same(reason,'DATE_OUT_OF_COVERAGE','range');rangeRejects++;continue;}
 const o=castCalendar(request);
 same(o.dayReferences.actual.date,date(t),'actual date');
 same(o.dayReferences.actual.ganzhi,label(t),'actual label');
 same(o.dayReferences.effectiveForCasting.date,date(effective),'effective date');
 same(o.dayReferences.effectiveForCasting.ganzhi,label(effective),'effective label');
 same(o.dayReferences.castingDayPolicy,dayPolicy,'policy');
 same(JSON.stringify(o.casting),JSON.stringify(castNumeric({method:'datetime',input:o.calendar.input,methodPolicy:'fixed',...p})),'numeric unchanged');
 if(t!==effective)changed++;
 combinations++;
}
for(const calendar of [{date:'2025-02-03',hour:22,minute:10,yearPolicy:'lichun',leapPolicy:'named'},{date:'2025-07-25',hour:12,minute:0,yearPolicy:'lunar_new_year',leapPolicy:'unresolved'}]){
 const o=castCalendar({calendar:{...calendar,offsetMinutes:480,dayPolicy:'midnight'},...p});
 same(o.casting,null,'unresolved no casting');
 same(o.dayReferences.actual.ganzhi,o.dayReferences.effectiveForCasting.ganzhi,'labels independent');
 unresolved++;
}
console.log(JSON.stringify({combinations,changed,rangeRejects,unresolved}));
