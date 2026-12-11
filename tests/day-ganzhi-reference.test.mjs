import {getDayGanzhi} from '../src/day-ganzhi-reference.mjs';
import {readFileSync} from 'node:fs';
const fixtures=JSON.parse(readFileSync(new URL('../docs/DAY-GANZHI-OFFICIAL-FIXTURES-B065.json',import.meta.url),'utf8'));
let official=0,continuity=0,invalid=0;
const stem='甲乙丙丁戊己庚辛壬癸',branch='子丑寅卯辰巳午未申酉戌亥';
function same(a,b,tag){if(a!==b)throw Error(tag+': '+a+' != '+b)}
for(const m of fixtures.months){
 const [y,n]=m.month.split('-').map(Number);
 same(m.days.length,new Date(Date.UTC(y,n,0)).getUTCDate(),'complete month');
 for(let i=0;i<m.days.length;i++){
  const date=m.month+'-'+String(i+1).padStart(2,'0');
  same(getDayGanzhi(date).ganzhi,m.days[i],date);official++;
 }
}
// Independent anchor/duration calculation, not independent source for unobserved dates.
const anchor=Date.UTC(2025,0,1);
for(let t=anchor;t<=Date.UTC(2026,11,31);t+=86400000){
 const date=new Date(t).toISOString().slice(0,10);
 const i=(6+(t-anchor)/86400000)%60;
 const result=getDayGanzhi(date);
 same(result.ganzhi,stem[i%10]+branch[i%12],date);
 same(result.cycleNumber,i+1,'cycle');
 same(result.jdnAtCivilDateNoonLabel,t/86400000+2440588,'JDN');
 continuity++;
}
for(const date of ['2024-12-31','2028-01-01','2026-02-29','2025-04-31','2025-1-01','2025-01-01T23:00:00+08:00',null]){
 let rejected=false;try{getDayGanzhi(date)}catch{rejected=true}same(rejected,true,'invalid '+date);invalid++;
}

console.log(JSON.stringify({official,continuity,invalid}));
