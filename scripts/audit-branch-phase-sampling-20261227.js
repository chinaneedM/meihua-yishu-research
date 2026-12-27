/** Exact phase congruences and independent saturation classifier; not divination. */
function verify(){
 const B="子丑寅卯辰巳午未申酉戌亥",mod=(x,m)=>((x%m)+m)%m,assert=(x,m)=>{if(!x)throw Error(m)};
 const pairs=[];for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)pairs.push([i,j]);
 const target=[["子丑","寅亥","卯戌","辰酉","巳申","午未"],["子未","丑午","寅巳","卯辰","申亥","酉戌"],["子午","丑未","寅申","卯酉","辰戌","巳亥"]].map(x=>new Set(x));
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const exact=(p,q)=>[mod(p+q,1440)===0,mod(p+q,1440)===720,mod(q-p,1440)===720];
 function evaluate(n,m=n,fn=exact){
  const out=[[],[],[]];
  for(const [i,j] of pairs)fn(120*i+n,120*j+m).forEach((on,k)=>{if(on)out[k].push(B[i]+B[j])});
  return out;
 }
 const point=[-60,0,60,30].map((n,k)=>{
  const sets=evaluate(n),counts=sets.map(s=>s.length),union=new Set(sets.flat()).size,matches=sets.map((s,i)=>s.filter(p=>target[i].has(p)).length);
  assert(eq([...counts,union,...matches],[[6,6,6,18,6,6,6],[5,5,6,14,0,0,6],[6,6,6,18,0,0,6],[0,0,6,6,0,0,6]][k]),"point");
  return {u:n/120,counts,union,matches,sets};
 });
 const distances=Array.from({length:6},(_,i)=>{
  const d=i+1,ps=pairs.filter(([a,b])=>Math.min(b-a,12-b+a)===d).map(([a,b])=>B[a]+B[b]),matches=target.map(s=>ps.filter(p=>s.has(p)).length);
  assert(ps.length===(d===6?6:12)&&eq(matches,d===6?[0,0,6]:d%2?[2,2,0]:[0,0,0]),"distance");return {d,count:ps.length,matches};
 });
 const intersect=reverse=>{
  const kept=[...Array(3)].map(()=>new Set(pairs.map(([i,j])=>B[i]+B[j])));
  for(let n=-60;n<=60;n++){
   const ss=evaluate(n,reverse?-n:n);
   for(let k=0;k<3;k++)for(const p of kept[k])if(!ss[k].includes(p))kept[k].delete(p);
  }
  return kept.map(s=>Array.from(s));
 };
 const common=intersect(false),reversed=intersect(true);
 assert(eq(common.map(s=>s.length),[0,0,6])&&eq(reversed.map(s=>s.length),[5,5,0]),"profiles");
 const eps=23.44*Math.PI/180;
 const saturation=(p,lat)=>{
  const q=-Math.sin(eps)*Math.cos(p*Math.PI/720);
  const a=-Math.tan(lat*Math.PI/180)*q/Math.sqrt(1-q*q);
  return a>=1?1:a<=-1?-1:0;
 };
 const night=[];
 for(const lat of [0,10,35,60,75,89,-35])for(const n of [-60,0,60]){
  const sets=evaluate(n,n,(p,q)=>{
   if(lat===0)return [true,true,true];
   const a=saturation(p,lat),b=saturation(q,lat);
   if(a===0&&b===0)return exact(p,q);
   return [a===b,a===-b,a===-b].map(on=>a!==0&&b!==0&&on);
  });
  const counts=sets.map(s=>s.length),expected=lat===0?[66,66,66]:lat===75?(n?[14,18,18]:[9,11,12]):lat===89?(n?[30,36,36]:[21,25,26]):n?[6,6,6]:[5,5,6];
  assert(eq(counts,expected),"night");night.push({lat,u:n/120,counts});
 }
 // Historical text: month construction runs forward, meeting-star labels run backward.
 const observed=[["寅","亥"],["卯","戌"],["辰","酉"],["巳","申"],["午","未"],["未","午"],["申","巳"],["酉","辰"],["戌","卯"],["亥","寅"],["子","丑"],["丑","子"]];
 assert(observed.every(([a,b])=>mod(B.indexOf(a)+B.indexOf(b),12)===1),"historical table");
 const harms=Array.from({length:12},(_,i)=>mod(7-i,12));
 assert(harms.every((x,i)=>x===mod(mod(1-i,12)+6,12)),"historical composition");
 const punishment=[3,10,5,0,4,8,6,1,2,9,7,11];
 assert(new Set(punishment).size===12,"directed punishment permutation");
 const pStats={self:punishment.filter((j,i)=>i===j).length,reciprocal_arcs:punishment.filter((j,i)=>j!==i&&punishment[j]===i).length,one_way_arcs:punishment.filter((j,i)=>punishment[j]!==i).length};
 assert(eq(pStats,{self:4,reciprocal_arcs:2,one_way_arcs:6}),"punishment");
 return {status:"PASS",point,distances,common,reversed,night,historical:{meeting_rows:12,harms_composition_checks:12,punishment:pStats},symbolic_phase_grid_denominator:120};
}
console.log(JSON.stringify(verify(),null,2));
