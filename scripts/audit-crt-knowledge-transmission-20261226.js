"use strict";
function audit(){
 const assert=(c,m)=>{if(!c)throw Error(m)};
 const range=n=>Array.from({length:n},(_,i)=>i);
 const R=range(10).map(n=>3*n%10),T=range(10).map(n=>(n+5)%10),A=range(10).map(n=>(n+6)%10);
 function group(gens){const id=range(10),seen=new Map([[id.join(","),id]]),todo=[id];while(todo.length){const p=todo.pop();for(const g of gens){const v=p.map(i=>g[i]),k=v.join(",");if(!seen.has(k)){seen.set(k,v);todo.push(v)}}}let pending=new Set(id),orbits=[];while(pending.size){const x=Math.min(...pending),o=[...new Set([...seen.values()].map(v=>v[x]))].sort((a,b)=>a-b);o.forEach(y=>pending.delete(y));orbits.push(o)}return {order:seen.size,orbits}}
 const groups={"R,T":group([R,T]),"R,A":group([R,A]),"R,T,A":group([R,T,A])};
 assert(Object.values(groups).map(x=>x.order).join()==="8,20,40","group orders");
 const residues=range(10),idempotents=residues.filter(n=>n*n%10===n),lift=residues.filter(n=>n%2===0&&n%5===1);
 assert(idempotents.join()==="0,1,5,6"&&lift.join()==="6"&&residues.every(n=>(5*(n%2)+6*(n%5))%10===n),"CRT10");
 const pop=x=>{let n=0;while(x){n+=x&1;x>>=1}return n};
 const cubes={};for(const d of [5,6]){
   const flip=d===5?31:32;
   const enc=n=>(1<<(n%5))^(n%2?flip:0);
   const perm=(x,f)=>range(5).reduce((s,i)=>s|(((x>>i)&1)<<f(i)),d===6?x&32:0);
   const fs=[x=>perm(x,i=>3*i%5),x=>x^flip,x=>perm(x,i=>(i+1)%5)],gs=[R,T,A];
   assert(new Set(residues.map(enc)).size===10,"encoding");
   let edges=0;
   for(let k=0;k<3;k++){
    assert(residues.every(n=>fs[k](enc(n))===enc(gs[k][n])),"equivariance");
    assert(new Set(range(1<<d).map(fs[k])).size===(1<<d),"bijection");
    for(let x=0;x<1<<d;x++)for(let j=0;j<d;j++){assert(pop(fs[k](x)^fs[k](x^(1<<j)))===1,"edge");edges++}
   }
   for(let x=0;x<1<<d;x++)for(const f of [fs[0],fs[2]])assert(fs[1](f(x))===f(fs[1](x)),"commutation");
   assert(residues.every(n=>pop(enc(n)^enc(T[n]))===(d===5?5:1)),"distance");
   cubes[d]={states:residues.map(enc),equivariance:30,directed_edge_checks:edges,T_distance:d===5?5:1};
 }
 const perms=a=>a.length===0?[[]]:a.flatMap((x,i)=>perms(a.filter((_,j)=>j!==i)).map(p=>[x,...p]));
 const centralizer=[];for(const p of perms(range(5)))for(const b of range(32)){
  if(!range(5).every(i=>p[(i+1)%5]===(p[i]+1)%5&&((b>>i)&1)===((b>>((i+1)%5))&1)))continue;
  centralizer.push({p,b});
 }
 const involutions=centralizer.filter(({p,b})=>range(5).every(i=>p[p[i]]===i&&((b>>i)&1)===((b>>p[i])&1))&&!(b===0&&p.every((x,i)=>x===i)));
 assert(centralizer.length===10&&involutions.length===1&&involutions[0].b===31,"centralizer");
 const mods=[3,5,7],coefficients=mods.map((m,i)=>range(105).filter(c=>mods.every((q,j)=>c%q===Number(i===j))));
 assert(JSON.stringify(coefficients)==="[[70],[21],[15]]","CRT105 coefficients");
 const samples=range(105).map(n=>({n,r:mods.map(m=>n%m)})),crt={};
 for(const cs of [[70,21,15],[75,21,15]]){const outputs=new Set();let correct=0;const failures={};for(const {n,r} of samples){const x=cs.reduce((s,c,i)=>s+c*r[i],0)%105;outputs.add(x);const bad=mods.filter((m,i)=>x%m!==r[i]).join(",")||"none";failures[bad]=(failures[bad]||0)+1;correct+=Number(x===n)}crt[cs.join(",")]={correct,incorrect:105-correct,unique_outputs:outputs.size,failures,general_example:cs.reduce((s,c,i)=>s+c*[2,3,2][i],0)%105}}
 assert(crt["70,21,15"].correct===105&&crt["75,21,15"].correct===35&&crt["75,21,15"].failures["3,7"]===70,"variant");
 const elements=[3,3,2,2,0,0,4,1],counts=range(5).map(()=>0);let changed=0;
 for(const t of elements)for(const u of elements){const r=(u-t+5)%5;counts[r]++;changed+=Number(r!==(t-u+5)%5)}
 assert(counts.join()==="14,12,13,13,12"&&changed===50,"body/use");
 return {groups,idempotents,lift,cubes,centralizer_Q5:{order:centralizer.length,nontrivial_involutions:involutions},CRT105:{coefficients,results:crt},role_swap:{order:["same","body_generates_use","body_controls_use","use_controls_body","use_generates_body"],counts,changed}};
}
console.log(JSON.stringify(audit(),null,2));
