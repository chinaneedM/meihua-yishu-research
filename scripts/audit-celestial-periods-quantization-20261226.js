"use strict";
function audit(){
const assert=(v,msg)=>{if(!v)throw Error(msg)}, range=n=>Array.from({length:n},(_,i)=>i), max=(a,b)=>a>b?a:b, min=(a,b)=>a<b?a:b;
const den=10000000000n, Y=3652421896698n,M=295305888531n, abs=x=>x<0n?-x:x;
let lunar=[],best=null,all=[];
for(let y=1;y<=60;y++){const t=BigInt(y)*Y,m=(2n*t+M)/(2n*M),err=t-m*M,r={years:y,months:Number(m),signed_error_days:Number(err)/Number(den)};all.push(r);if(best===null||abs(err)<best){lunar.push(r);best=abs(err)}}
assert(lunar.map(r=>r.years).join()==="1,2,3,8,11,19","lunar Pareto");
const lt=(a,b)=>a[0]*b[1]<b[0]*a[1], minus=(a,b)=>[a[0]*b[1]-b[0]*a[1],a[1]*b[1]];
function bounds(k,p,jitter){
const D=range(k+1).map(i=>Number((BigInt(i)*M+BigInt(p)*(den/16n)+(i%2?-jitter:jitter))/(den)));
let lo=[BigInt(D[k]-D[0]-1),BigInt(k)],hi=[BigInt(D[k]-D[0]+1),BigInt(k)],checks=0;
for(let lag=1;lag<=k;lag++){
let low=Infinity,high=-Infinity;
for(let i=0;i<=k-lag;i++){const delta=D[i+lag]-D[i];low=min(low,delta);high=max(high,delta);checks++}
const l=[BigInt(high-1),BigInt(lag)],h=[BigInt(low+1),BigInt(lag)];
if(lt(lo,l))lo=l;if(lt(h,hi))hi=h;
}
const width=minus(hi,lo);return {months:k,phase:p+"/16",jitter_days:Number(jitter)/Number(den),lo:lo.map(String),hi:hi.map(String),feasible:lt(lo,hi),contains_reference:lt(lo,[M,den])&&lt([M,den],hi),width_seconds:Number(width[0])/Number(width[1])*86400,endpoint_width_seconds:172800/k,pair_checks:checks};
}
let integerDates=[];for(const n of [12,235,1000])for(const phase of [0,1,7,15]){const b=bounds(n,phase,0n);assert(b.feasible&&b.contains_reference&&b.width_seconds<=b.endpoint_width_seconds,"integer-date bounds");integerDates.push(b)}
const jitter=bounds(235,7,den/10n);assert(!jitter.feasible,"jitter contradiction");
const offsets=[1,3,5,5,6,3,4,8,10,8,4,1], fixed=range(11).map(d=>({d,l1:offsets.reduce((a,b)=>a+Math.abs(b-d),0),linf:Math.max(...offsets.map(b=>Math.abs(b-d)))}));
assert(offsets.reduce((a,b)=>a+b,0)===58,"sum");
let gridChecks=0;for(const {d,l1} of fixed){let diff=0;const label=(u,ds)=>{let q=11;for(let j=0;j<12;j++)if(720*j+24*ds[j]<=u)q=j;return q};for(let i=0;i<4320;i++){const u=2*i+1;diff+=Number(label(u,offsets)!==label(u,range(12).map(()=>d)));gridChecks++}assert(diff===l1*12,"grid mismatch")}
const E=365256,J=4332589,S=10755699,planet=[["Jupiter",J],["Saturn",S]].map(([name,p])=>{const cycles=Math.round(60*E/p),err=60*E-cycles*p;return{name,cycles,residual_days:err/1000,mean_phase_deg:360*err/p}});
const jdrift=(360*E-30*J)/J;
const stemCounts=range(10).map(s=>range(60).filter(n=>n%10===s).length),branchCounts=range(12).map(b=>range(60).filter(n=>n%12===b).length);
assert(stemCounts.every(n=>n===6)&&branchCounts.every(n=>n===5),"cycle counts");
const ancient=[["Taichu",2392/81],["Shoushi",29.530593]].map(([name,v])=>({name,mean_days:v,delta_seconds:(v-Number(M)/Number(den))*86400}));
return {reference:{tropical_year:Number(Y)/Number(den),synodic_month:Number(M)/Number(den),sidereal_year:E/1000,jupiter_period:J/1000,saturn_period:S/1000},lunar_pareto:lunar,year19:all[18],year60:all[59],integer_dates:integerDates,jitter,offsets:{days:offsets,sum:58,fixed,best_l1:Math.min(...fixed.map(r=>r.l1)),best_linf:Math.min(...fixed.map(r=>r.linf)),grid_checks:gridChecks},planet,jupiter_drift:{annual_excess_deg:jdrift,equal_30deg_sector_years:30/jdrift,residual_12_year_days:(12*E-J)/1000},ancient_months:ancient,reported_solar_rate:{years:1148,initial:20,final:5.84,naive_years_per_textual_degree:1148/14.16,reported_years_per_degree:85},stemCounts,branchCounts};
}
console.log(JSON.stringify(audit(),null,2));
