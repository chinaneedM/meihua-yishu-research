import fs from 'node:fs';
import assert from 'node:assert/strict';
function audit(){
const bits=["111","110","101","100","011","010","001","000"],names=["乾","兑","离","震","巽","坎","艮","坤"],r=(n,k)=>(n-1)%k+1;
function cast(a,b,h=0){const A=r(a,8),B=r(b,8),m=r(a+b+h,6),v=bits[B-1]+bits[A-1],w=v.slice(0,m-1)+(v[m-1]==="1"?"0":"1")+v.slice(m);return {a,b,h,upper:names[A-1],lower:names[B-1],moving:m,changedUpper:names[bits.indexOf(w.slice(3))],changedLower:names[bits.indexOf(w.slice(0,3))]}}
const modes=[{label:"三传本明示",weights:[1,4,3,3,1,1]},{label:"仅动静按广韵上声反事实",weights:[1,4,2,2,1,1]},{label:"中原音韵日按归派去声反事实",weights:[1,3,3,3,1,1]},{label:"普通话调号直接当数（无古文依据）",weights:[1,4,4,4,2,2]}].map(x=>({...x,cast:cast(x.weights.slice(0,3).reduce((a,b)=>a+b,0),x.weights.slice(3).reduce((a,b)=>a+b,0))}));
const cases=[{id:"MH-C-0003",a:1,b:5,h:10,expected:4},{id:"MH-C-0004",a:8,b:5,h:0,expected:1},{id:"MH-C-0005",a:7,b:8,h:0,expected:3},{id:"MH-C-0006",a:7,b:10,h:0,expected:5}].map(x=>({...x,raw:cast(x.a,x.b,x.h),reduced:cast(r(x.a,8),r(x.b,8),x.h)}));
const boundary=[10,11,12,99,100,101,109,110,199,200].map(n=>({n,upper:Math.floor(n/2),lower:Math.ceil(n/2),withinConservative100:n<=100,wording:"百余无精确上限，不据此认定199或200可用"}));
const hours=Array.from({length:12},(_,i)=>({h:i+1,moving:cast(8,5,i+1).moving,baseline:cast(8,5).moving}));
const checks={baseline:modes[0].cast.upper==="坤"&&modes[0].cast.lower==="巽"&&modes[0].cast.moving===1&&modes[0].cast.changedUpper==="坤"&&modes[0].cast.changedLower==="乾",middle:modes[1].cast.upper==="艮"&&modes[1].cast.lower==="震"&&modes[1].cast.moving===5,near:modes[2].cast.upper==="艮"&&modes[2].cast.lower==="巽"&&modes[2].cast.moving===6,allFourHistoricalRaw:cases.every(x=>x.raw.moving===x.expected),changedPlaqueDiscriminates:cases[3].reduced.moving!==cases[3].expected,othersNondiscriminating:cases.slice(0,3).every(x=>x.reduced.moving===x.expected),hourCoincidenceOnly6And12:hours.filter(x=>x.moving===x.baseline).map(x=>x.h).join()==="6,12",boundarySums:boundary.every(x=>x.upper+x.lower===x.n&&x.lower-x.upper<=1)};
return{modes,cases,hours,boundary,checks,scope:"六字原例声类已明；各替代候选仅反事实，不能据单例确定年代/方言/真实占验；普通话调号并非平上去入。四案例既有复算回归，不作为新古例或新独立结果。"}
}
const a=JSON.parse(fs.readFileSync(new URL('../docs/SPEECH-TONE-AND-WITNESS-PROFILES-B125.json',import.meta.url),'utf8'));const f=audit();for(const [k,v] of Object.entries(f))if(k!=='checks')assert.deepEqual(v,a.formal[k]);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);console.log(JSON.stringify(f.modes));
