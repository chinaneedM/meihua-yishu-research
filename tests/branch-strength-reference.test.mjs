import {getBranchStrengthReference,compareBranchStrength} from '../src/branch-strength-reference.mjs';
import {getCalendarDay} from '../src/calendar-reference.mjs';
import {getDayGanzhi} from '../src/day-ganzhi-reference.mjs';
const branches='子丑寅卯辰巳午未申酉戌亥';
const expected={水:['未明列','未明列','衰','未明列','未明列','旺','未明列','未明列'],土:['未明列','未明列','未明列','未明列','未明列','衰','旺','旺'],木:['未明列','未明列','未明列','旺','旺','未明列','衰','衰'],火:['衰','衰','旺','未明列','未明列','未明列','未明列','未明列'],金:['旺','旺','未明列','衰','衰','未明列','未明列','未明列']};
const expectedElements=['水','土','木','木','土','火','火','土','金','金','土','水'];
function same(a,b,tag){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(tag+': '+JSON.stringify(a)+' != '+JSON.stringify(b))}
let cells=0,pairs=0,opposedPairs=0,sameLabels=0,differentLabels=0,opposedCells=0,invalid=0;
for(let i=0;i<branches.length;i++){const o=getBranchStrengthReference(branches[i]);same(o.referenceElement,expectedElements[i],'element');same(o.states.map(x=>x.state),expected[expectedElements[i]],'explicit text table');cells+=8;}
for(const m of branches)for(const d of branches){const o=compareBranchStrength({monthBranch:m,dayBranch:d});pairs++;if(o.states.some(x=>x.opposed))opposedPairs++;for(const x of o.states){if(x.monthState===x.dayState)sameLabels++;else differentLabels++;if(x.opposed)opposedCells++;}}
same({cells,pairs,opposedPairs,sameLabels,differentLabels,opposedCells},{cells:96,pairs:144,opposedPairs:56,sameLabels:528,differentLabels:624,opposedCells:88},'enumeration');
let days=0,lunarOpposedDays=0,solarAnyOpposedDays=0,solarAllOpposedDays=0,solarOptionPairs=0,solarOpposedPairs=0,transitionDays=0,lunarSolarDifferentDays=0;
for(let t=Date.UTC(2025,0,1);t<=Date.UTC(2026,11,31);t+=86400000){
 const date=new Date(t).toISOString().slice(0,10),c=getCalendarDay(date),day=getDayGanzhi(date).branch,l=c.monthReferences.lunarNamed.branch,j=c.monthReferences.jieOptions.map(x=>x.branch);
 const hasOpposed=m=>compareBranchStrength({monthBranch:m,dayBranch:day}).states.some(x=>x.opposed);
 days++;if(j.length===2)transitionDays++;if(hasOpposed(l))lunarOpposedDays++;
 const a=j.map(hasOpposed);solarOptionPairs+=a.length;solarOpposedPairs+=a.filter(Boolean).length;
 if(a.some(Boolean))solarAnyOpposedDays++;if(a.every(Boolean))solarAllOpposedDays++;
 if(j.some(m=>getBranchStrengthReference(m).referenceElement!==getBranchStrengthReference(l).referenceElement))lunarSolarDifferentDays++;
}
same({days,lunarOpposedDays,solarAnyOpposedDays,solarAllOpposedDays,solarOptionPairs,solarOpposedPairs,transitionDays,lunarSolarDifferentDays},{days:730,lunarOpposedDays:278,solarAnyOpposedDays:286,solarAllOpposedDays:278,solarOptionPairs:754,solarOpposedPairs:290,transitionDays:24,lunarSolarDifferentDays:149},'calendar sensitivity');
for(const v of ['',null,1,'寅卯','春','甲']){let rejected=false;try{getBranchStrengthReference(v)}catch(e){rejected=e.message==='REFERENCE_BRANCH'}same(rejected,true,'invalid branch');invalid++;}
for(const v of [null,{}, {monthBranch:'寅'}, {monthBranch:'寅',dayBranch:'卯',weight:1}]){let rejected=false;try{compareBranchStrength(v)}catch(e){rejected=e.message==='REQUEST_FIELDS'}same(rejected,true,'invalid request');invalid++;}

console.log(JSON.stringify({cells,pairs,opposedPairs,sameLabels,differentLabels,opposedCells,days,lunarOpposedDays,solarAnyOpposedDays,solarAllOpposedDays,solarOptionPairs,solarOpposedPairs,transitionDays,lunarSolarDifferentDays,invalid}));
