/** Independent midpoint-sinc and residue checks for a hypothetical periodic bin-average model. */
function verify() {
  const sizes=[12,24,48,96], pi=Math.PI, eps=1e-10;
  const assert=(ok,m)=>{if(!ok) throw Error(m)};
  const av=(m,k,phase,j)=>{if(k===0)return Math.cos(phase);const z=pi*k/m;return Math.sin(z)/z*Math.cos(2*z*(j+0.5)+phase)};
  const arr=(m,k,p)=>Array.from({length:m},(_,j)=>av(m,k,p,j));
  const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
  const rows=[];
  let rankChecks=0,nestingChecks=0,nullChecks=0,aliasChecks=0;
  for(const m of sizes){
    for(let K=0;K<=m+1;K++){
      const residues=new Set([0]);
      for(let k=-K;k<=K;k++)if(k%m!==0)residues.add((k%m+m)%m);
      assert(residues.size===Math.min(m,2*K+1),"rank residues");rankChecks++;
    }
    for(let k=1;k<=2*m;k++)for(const p of [0,-pi/2]){
      const y=arr(m,k,p),z=arr(2*m,k,p);
      if(k%m===0){assert(y.every(v=>Math.abs(v)<eps),"null");nullChecks++;}
      assert(y.every((v,j)=>Math.abs(v-(z[2*j]+z[2*j+1])/2)<eps),"nesting");
      assert(Math.abs(mean(z.map(v=>v*v))-mean(y.map(v=>v*v))-mean(z.map((v,j)=>(v-y[Math.floor(j/2)])**2)))<eps,"energy identity");
      nestingChecks++;
    }
    for(let k=1;k<m;k++)for(const p of [0,-pi/2]){
      const y=arr(m,k,p),z=arr(m,k+m,p);
      assert(y.every((v,j)=>Math.abs(v-(k+m)/k*z[j])<eps),"alias");aliasChecks++;
    }
    const retained=[-pi/2,0].map(p=>2*mean(arr(m,12,p).map(v=>v*v)));
    rows.push({bins:m,minutes:1440/m,rank_K5:Math.min(m,11),rank_K6:Math.min(m,13),retained_k12_sin:Math.round(retained[0]*1e9)/1e9,retained_k12_cos:Math.round(retained[1]*1e9)/1e9});
  }
  const target=[[0,0],[.810569469,0],[.810569469,.810569469],[.949641204,.949641204]];
  rows.forEach((r,i)=>assert(Math.abs(r.retained_k12_sin-target[i][0])<1e-9&&Math.abs(r.retained_k12_cos-target[i][1])<1e-9,"Python independent results"));
  return {status:"PASS",rankChecks,nestingChecks,nullChecks,aliasChecks,rows};
}
console.log(JSON.stringify(verify(),null,2));
