// Research-only B1194: fixed nominal date-hour input and directed single-line edges.
// Run: node scripts/audit-date-hour-hexagram-directed-transitions-b1194.js
function audit(){
 const R=(n,m)=>((n-1)%m+m)%m+1, assert=(x,msg)=>{if(!x)throw Error(msg)};
 const trigram={1:7,2:6,3:5,4:4,5:3,6:2,7:1,8:0};
 const graph=(allowed)=>{
  const edges=new Set(),adj=Array.from({length:64},()=>[]);
  for(let b=0;b<64;b++)for(let k=1;k<=6;k++)if(allowed(b,k)){const c=b^(1<<(6-k));edges.add(b+","+c);adj[b].push(c)}
  let reciprocal=0,single=0,absent=0;const byLine=[];
  for(let k=1;k<=6;k++){let r=0,s=0,a=0;for(let b=0;b<64;b++){const c=b^(1<<(6-k));if(b>=c)continue;const x=edges.has(b+","+c),y=edges.has(c+","+b);if(x&&y)r++;else if(x||y)s++;else a++}reciprocal+=r;single+=s;absent+=a;byLine.push([k,r,s,a])}
  const reach=adj.map((_,i)=>{const seen=new Set([i]),q=[i];for(let j=0;j<q.length;j++)for(const v of adj[q[j]])if(!seen.has(v)){seen.add(v);q.push(v)}return seen});
  const component=Array(64).fill(-1),sizes=[];
  for(let b=0;b<64;b++)if(component[b]===-1){const id=sizes.length;let n=0;for(let c=0;c<64;c++)if(reach[b].has(c)&&reach[c].has(b)){assert(component[c]===-1,"overlap");component[c]=id;n++}sizes.push(n)}
  const arcs=new Set();for(let b=0;b<64;b++)for(const c of adj[b])if(component[b]!==component[c])arcs.add(component[b]+","+component[c]);
  const sources=sizes.map((_,i)=>i).filter(i=>![...arcs].some(x=>+x.split(",")[1]===i)),sinks=sizes.map((_,i)=>i).filter(i=>![...arcs].some(x=>+x.split(",")[0]===i));
  const completeSourceSink=sources.every(x=>sinks.every(y=>arcs.has(x+","+y)))&&arcs.size===sources.length*sinks.length;
  return {directed:edges.size,reciprocal,single,absent,byLine,components:sizes.sort((a,b)=>a-b),quotientArcs:arcs.size,sourceComponents:sources.length,sinkComponents:sinks.length,completeSourceSink};
 };
 const toBits=(u,l)=>(trigram[l]<<3)|trigram[u],states=new Map(),castEdges=new Set();let inputs=0;
 for(let y=1;y<=12;y++)for(let m=1;m<=12;m++)for(let d=1;d<=30;d++)for(let h=1;h<=12;h++){
  const A=y+m+d,T=A+h,u=R(A,8),l=R(T,8),k=R(T,6),b=toBits(u,l),key=[u,l,k].join(",");inputs++;states.set(key,(states.get(key)||0)+1);castEdges.add(b+","+(b^(1<<(6-k))));
 }
 for(let u=1;u<=8;u++)for(let l=1;l<=8;l++)for(let k=1;k<=6;k++)assert(states.has([u,l,k].join(","))===(l%2===k%2),"state parity iff");
 const fixed=graph((b,k)=>((b>>3)&1)===k%2);
 assert(fixed.directed===castEdges.size&&[...castEdges].every(e=>{const [b,c]=e.split(",").map(Number);return [1,2,3,4,5,6].some(k=>(((b>>3)&1)===k%2)&&c===(b^(1<<(6-k))))}),"edge identity");
 let thirdYangToYin=0;
 for(const edge of castEdges){const [b,c]=edge.split(",").map(Number);if(!castEdges.has(c+","+b)){assert((b^c)===8&&(b&8)!==0&&(c&8)===0,"single edge orientation");thirdYangToYin++}}
 assert(inputs===51840&&states.size===192&&Math.min(...states.values())===153&&Math.max(...states.values())===384,"input count and fibers");
 assert(fixed.reciprocal===80&&fixed.single===32&&fixed.absent===80&&thirdYangToYin===32,"edge counts");
 assert(fixed.components.join(",")==="4,4,4,4,4,4,4,4,8,8,8,8"&&fixed.quotientArcs===32&&fixed.sourceComponents===8&&fixed.sinkComponents===4&&fixed.completeSourceSink,"component counts");
 const independent=graph(()=>true),oppositeParity=graph((b,k)=>((b>>3)&1)!==k%2);
 assert(independent.directed===384&&independent.reciprocal===192&&independent.components[0]===64,"independent control");
 assert(oppositeParity.reciprocal===80&&oppositeParity.single===32,"parity complement");
 const labelControls={};for(let mask=0;mask<256;mask++){let weight=0;for(let i=0;i<8;i++)weight+=(mask>>i)&1;if(weight!==4)continue;const g=graph((b,k)=>((mask>>(b>>3))&1)===k%2);const tag=[g.single,g.reciprocal].join(",");labelControls[tag]=(labelControls[tag]||0)+1;}
 assert(Object.values(labelControls).reduce((a,b)=>a+b,0)===70&&labelControls["32,80"]===6&&labelControls["48,72"]===32&&labelControls["64,64"]===30&&labelControls["96,48"]===2,"balanced labels");
 assert(castEdges.has("63,55")&&!castEdges.has("55,63"),"synthetic example");
 return{inputs,states:states.size,preimageRange:[Math.min(...states.values()),Math.max(...states.values())],fixed,independent,oppositeParity,thirdYangToYin,balancedLabelControls:labelControls,example:{yearNumber:1,monthNumber:1,dayNumber:23,A:25,h:8,upper:R(25,8),lower:R(33,8),moving:R(33,6),base:63,changed:55,reverseAllowed:false}};
}
console.log(JSON.stringify(audit(),null,2));
