import {castCalendar} from '../src/calendar-casting.mjs';
import {castNumeric} from '../src/numeric-casting.mjs';
const base={date:'2025-02-03',hour:22,minute:10,offsetMinutes:480,yearPolicy:'lichun',dayPolicy:'midnight',leapPolicy:'unresolved'};
const policy={residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};
const run=(calendar={},p={})=>castCalendar({calendar:{...base,...calendar},...policy,...p});
let count=0;
function check(condition,label){if(!condition)throw Error(label);count++}
const eq=(x,y,label)=>check(JSON.stringify(x)===JSON.stringify(y),label);
for(const minute of [9,10]){
 const o=run({minute});
 eq(o.casting,null,'ambiguous lichun');
 eq(o.calendar.yearOptions.map(x=>x.number),[5,6],'both years');
 eq(o.calendar.minuteReferences.jieOptions.length,2,'both months');
 const lunar=run({minute,yearPolicy:'lunar_new_year'});
 eq(lunar.calendar.minuteReferences.jieOptions.length,2,'lunar still retains jie');
 check(lunar.casting!==null,'independent lunar year');
}
eq(run({minute:8}).calendar.yearOptions[0].number,5,'before lichun');
eq(run({minute:11}).calendar.yearOptions[0].number,6,'after lichun');
const leap={date:'2025-07-25',hour:12,minute:0,yearPolicy:'lunar_new_year'};
eq(run(leap).casting,null,'leap unresolved');
eq(run({...leap,leapPolicy:'named'}).calendar.input,[6,6,1,7],'leap named');
eq(run({...leap,leapPolicy:'following'}).calendar.input,[6,7,1,7],'leap following');
const day={date:'2025-01-28',hour:23,minute:0,yearPolicy:'lunar_new_year'};
eq(run(day).calendar.input,[5,12,29,1],'midnight');
eq(run({...day,dayPolicy:'late_zi'}).calendar.input,[6,1,1,1],'late zi crosses lunar year');
for(const [date,hour,minute,yearPolicy,dayPolicy,leapPolicy] of [['2025-01-01',0,0,'lunar_new_year','midnight','named'],['2025-08-07',13,52,'lichun','midnight','following'],['2026-02-04',4,3,'lichun','midnight','named'],['2026-12-31',22,59,'lunar_new_year','late_zi','named']]){
 const o=run({date,hour,minute,yearPolicy,dayPolicy,leapPolicy});
 const numeric=castNumeric({method:'datetime',input:o.calendar.input,methodPolicy:'fixed',...policy});
 eq(o.casting,numeric,'exact numeric adapter');
}
const zero=run({date:'2025-01-29',hour:19,minute:0,yearPolicy:'lunar_new_year'},{residuePolicy:'unresolved'});
eq(zero.calendar.input,[6,1,1,11],'residue fixture input');
let seen=false;
for(let hour=0;hour<24;hour++){
 const o=run({date:'2025-01-29',hour,minute:0,yearPolicy:'lunar_new_year'},{residuePolicy:'unresolved'});
 if(o.calendar.input.reduce((a,b)=>a+b,0)%6===0){eq(o.casting.candidates[0].moving,null,'unresolved residue');seen=true;}
}
check(seen,'residue reached');
for(const [c,p,error] of [[{offsetMinutes:540},{},'OFFSET_UNSUPPORTED'],[{date:'2027-01-01'},{},'DATE_OUT_OF_COVERAGE'],[{date:'2026-12-31',hour:23,dayPolicy:'late_zi'},{},'DATE_OUT_OF_COVERAGE'],[{},{rolePolicy:'bad'},'ROLE_POLICY'],[{},{residuePolicy:'bad'},'RESIDUE_POLICY'],[{},{mutualPolicy:'bad'},'MUTUAL_POLICY']]){
 let got;try{run(c,p)}catch(e){got=e.message}eq(got,error,'reject '+error);
}
console.log(JSON.stringify({calendarCastingChecks:count}));
