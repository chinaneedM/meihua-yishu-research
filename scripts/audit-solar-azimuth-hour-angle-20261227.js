/** Synthetic geometry, not reconstructed historical observations or divination. */
function verify(){
 const R=Math.PI/180, hist=[[2,2,6,13,14,10,8,10,14,13,6,2],[4,7,9,14,9,7,4,7,9,14,9,7],[8,10,14,13,6,2,2,2,6,13,14,10]], assert=(x,m)=>{if(!x)throw Error(m)}, norm=a=>(a%(2*Math.PI)+2*Math.PI)%(2*Math.PI);
 const projection=(phi,delta,x)=>[Math.cos(delta)*Math.sin(x),Math.cos(phi)*Math.sin(delta)+Math.sin(phi)*Math.cos(delta)*Math.cos(x)];
 function invert(phi,delta,A){
  const a=Math.atan2(Math.sin(phi)*Math.sin(A),Math.cos(A)), v=Math.cos(phi)*Math.tan(delta)*Math.sin(A)/Math.hypot(Math.cos(A),Math.sin(phi)*Math.sin(A));
  return norm(a+Math.asin(v))
 }
 function row(ph,de){
  const phi=ph*R,delta=de*R,ed=Array.from({length:12},(_,j)=>invert(phi,delta,(15+30*j)*R));
  ed.forEach((x,j)=>{const [e,n]=projection(phi,delta,x);assert(Math.abs(norm(Math.atan2(e,n))-(15+30*j)*R)<1e-10,"azimuth inverse")});
  const w=ed.map((v,j)=>norm(v-ed[(j+11)%12])*100/(2*Math.PI));
  assert(Math.abs(w.reduce((a,b)=>a+b,0)-100)<1e-10,"sum"); return w;
 }
 let checked=0;
 for(const ph of [25,30,34.6,35,40,50,65,80])for(const de of [-23.5,-12,0,12,23.5]){const a=row(ph,de), b=row(ph,-de);for(let j=0;j<12;j++)assert(Math.abs(a[j]-b[(j+6)%12])<1e-10,"opposite season rotation"); checked+=12;}
 const rows=[-23.5,0,23.5].map(d=>row(35,d));
 const rmse=(rows)=>Math.sqrt(rows.reduce((s,r,i)=>s+r.reduce((v,n,j)=>v+(n-hist[i][j])**2,0),0)/36);
 const ph=10*R,de=23.5*R,C=Math.cos(ph)*Math.sin(de),a=Math.sin(ph)*Math.cos(de),b=Math.cos(de);
 assert(C>a,"tropical");
 const max=Math.atan2(b,Math.sqrt(C*C-a*a))/R;
 let phaseDiff=0;for(let t=0;t<1440;t++){const p=Math.floor(t/120),q=Math.floor((t+60)/120)%12;if(p!==q)phaseDiff++}
 assert(phaseDiff===720,"phase offset");
 return {status:"PASS",phi_deg:35,declinations_deg:[-23.5,0,23.5],historical_ke:hist,model_ke:rows.map(r=>r.map(n=>+n.toFixed(8))),rmse_ke:rmse(rows),equal_rmse_ke:rmse(hist.map(r=>r.map(()=>100/12))),opposite_checks:checked,tropical_max_azimuth_deg:max,phase_disagree_minute_labels:phaseDiff};
}
console.log(JSON.stringify(verify(),null,2));
