"use strict";
function audit(){
 const assert=(c,m)=>{if(!c)throw Error(m)}, range=n=>Array.from({length:n},(_,i)=>i), gcd=(a,b)=>b?gcd(b,a%b):a, mod=(x,n)=>((x%n)+n)%n;
 const family=[];let allPairs=0,validStates=0;
 for(let m=2;m<=31;m++){
  const a=2*m,b=2*(m+1),N=a*b/gcd(a,b),e=m*m,f=(m+1)**2;
  assert(N===2*m*(m+1),"lcm");assert((e+f)%N===1&&e*f%N===0&&e*e%N===e&&f*f%N===f,"square projectors");
  const actual=new Map(range(N).map(n=>[`${n%a},${n%b}`,n]));assert(actual.size===N,"period");
  for(let g=0;g<a;g++)for(let z=0;z<b;z++){
   const present=actual.has(`${g},${z}`);assert(present===((g-z)%2===0),"compatibility");if(present)assert(mod((m+1)*g-m*z,N)===actual.get(`${g},${z}`),"inverse");allPairs++;
  }
  const odd=m%2?m:m+1,even=m%2?m+1:m,oddProj=m%2?f:e,evenProj=m%2?e:f;
  for(let n=0;n<N;n++)assert((oddProj*(n%odd)+evenProj*(n%(2*even)))%N===n,"CRT");
  const p=range(2*m).filter(x=>x%2===1&&x%m===0),r=range(2*m).filter(x=>x%2===0&&x%m===1);
  assert(m%2?p.length===1&&p[0]===m&&r.length===1&&r[0]===m+1:!p.length&&!r.length,"two-m projections");
  if(m%2)for(let n=0;n<2*m;n++)assert((m*(n%2)+(m+1)*(n%m))%(2*m)===n,"CRT2m");
  validStates+=N;family.push({m,counters:[a,b],N,projectors:[e,f],two_m_projection:[p,r]});
 }
 assert(allPairs===43640&&validStates===21820,"totals");
 const R=range(60).map(n=>13*n%60),A=range(60).map(n=>(n+36)%60),units=range(60).filter(n=>gcd(n,60)===1),R_lifts=units.filter(a=>a%10===3),R_preserve=R_lifts.filter(a=>a%12===1),A_preserve=range(60).filter(b=>b%10===6&&b%12===0);
 assert(R_preserve.join()==="13"&&A_preserve.join()==="36","lift");
 assert(range(60).every(n=>R[n]%10===3*n%10&&R[n]%12===n%12&&A[n]%10===(n+6)%10&&A[n]%12===n%12),"projection");
 const T_translation=range(60).filter(b=>b%10===5).map(b=>({b,order:60/gcd(b,60)}));assert(T_translation.every(x=>x.order>2),"translation obstruction");
 function group(gens){const id=range(60),S=new Map([[id.join(","),id]]),todo=[id];while(todo.length){const p=todo.pop();for(const g of gens){const v=p.map(i=>g[i]),k=v.join(",");if(!S.has(k)){S.set(k,v);todo.push(v)}}}const remain=new Set(id),orbits=[];while(remain.size){const seed=Math.min(...remain),o=[...new Set([...S.values()].map(v=>v[seed]))].sort((a,b)=>a-b);o.forEach(n=>remain.delete(n));orbits.push(o)}return {order:S.size,orbits}}
 const affine=[];for(const a of units)for(const b of range(60)){
  const t=range(60).map(n=>(a*n+b)%60);
  if(!range(60).every(n=>t[n]%10===(n+5)%10&&t[t[n]]===n))continue;
  assert(range(60).every(n=>t[R[n]]===R[t[n]]&&t[A[n]]===A[t[n]]),"T commutation");
  const g=group([R,A,t]);assert(g.order===40&&g.orbits.length===6&&g.orbits.every(o=>o.length===10),"lifted group");
  affine.push({a,b,branch_map:range(12).map(z=>(a*z+b)%12),group_order:g.order,orbit_sizes:g.orbits.map(o=>o.length)});
 }
 assert(affine.length===8,"affine count");const example=group([R,A,range(60).map(n=>(11*n+25)%60)]);
 const shifts=range(5).map(k=>{const b=12*k,steps=[...new Set(range(10).map(g=>mod(Math.floor((g+b)%10/2)-Math.floor(g/2),5)))];assert(steps.length===1&&steps[0]===k,"stem phase");return {shift_60:b,shift_10:b%10,mod5_step:b%5,stem_pair_phase_step:steps[0],period:60/gcd(b,60)}});
 const H=new Set(range(5).map(r=>[r,r+5].join(","))),S=new Set(range(5).map(q=>[2*q,2*q+1].join(",")));const same=[...H].filter(x=>S.has(x)).length;assert(same===0,"paired partition");
 return {family,all_pairs:allPairs,valid_states:validStates,invalid_pairs:allPairs-validStates,CRT60:{branch_projection:25,mod5_projection:36},R_lifts,R_preserve,A_preserve,T_translation,T_affine:affine,example,shifts,identical_pairs_under_identity:same,chronological_period:60};
}
console.log(JSON.stringify(audit(),null,2));
