/** Independent analytic phase/reflection audit; synthetic geometry, not ephemerides. */
function verify() {
  const assert=(x,m)=>{if(!x)throw Error(m)}, mod=(x,n)=>((x%n)+n)%n;
  const M=12,N=24;
  const key=(i,j)=>`${mod(i,M)},${Math.min(mod(j,N),mod(N/2-j,N))}`;
  const groups=new Map();
  for(let i=0;i<M;i++)for(let j=0;j<N;j++){
    const k=key(i,j);if(!groups.has(k))groups.set(k,[]);groups.get(k).push([i,j]);
  }
  const counts=[...groups.values()].map(g=>g.length);
  assert(groups.size===156&&counts.filter(x=>x===1).length===24&&counts.filter(x=>x===2).length===132,'fibers');
  let factorable=0,nonfactorable=0;
  for(let a=0;a<M;a++)for(let b=0;b<N;b++){
    const good=[...groups.values()].every(g=>new Set(g.map(([i,j])=>key(i+a,j+b))).size===1);
    assert(good===(b===0||b===N/2),'factorability');
    good?factorable++:nonfactorable++;
  }
  for(let b=0;b<N;b++){
    const keys=new Set();
    for(let i=0;i<M;i++)for(let j=0;j<N;j++)keys.add(`${key(i,j)}|${key(i,j+b)}`);
    assert(keys.size===(b===0||b===N/2?156:288),'two views');
  }
  let recoveryChecks=0,maxError=0;
  for(let a=1;a<360;a++)if(a!==180){
    const A=a*Math.PI/180;
    for(let j=0;j<360;j+=3){
      const L=j*Math.PI/180,s=Math.sin(L),z=Math.sin(L+A);
      const c=(z-s*Math.cos(A))/Math.sin(A);
      const err=Math.hypot(c-Math.cos(L),Math.sin(L)-s);
      assert(err<1e-11,'inverse');maxError=Math.max(maxError,err);recoveryChecks++;
    }
  }
  let annualGrids=0;
  for(let n=4;n<=96;n+=4){
    const f=new Map();for(let j=0;j<n;j++){const k=Math.min(j,mod(n/2-j,n));f.set(k,(f.get(k)||0)+1);}
    assert(f.size===n/2+1&&[...f.values()].filter(x=>x===1).length===2,'season anchors');annualGrids++;
  }
  const sync=new Set(Array.from({length:288},(_,k)=>`${k%12},${k%24}`));
  assert(sync.size===24,'synchronized orbit');
  return {status:'PASS',joint_states:288,local_directions:156,singletons:24,doubletons:132,factorable,nonfactorable,recoveryChecks,maxError,annualGrids,synchronizedOrbit:sync.size,conditionNumbers:[1,15,30,45,90,135,165,179].map(a=>({offset_deg:a,kappa:Math.sqrt((1+Math.abs(Math.cos(a*Math.PI/180)))/(1-Math.abs(Math.cos(a*Math.PI/180))))}))};
}
console.log(JSON.stringify(verify(),null,2));
