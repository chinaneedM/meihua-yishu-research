/** Standalone finite-model audit. Not a civil calendar or divination engine. */
function verify() {
 const D=1440,P=24*D,mod=(a,n)=>((a%n)+n)%n,r=(a,n)=>mod(a,n)||n;
 function F(x){x=mod(x,P);let s=Math.floor(x/D),h=Math.floor((x%D)/120)+1;return [r(s,8),r(s+h,8),r(s+h,6)].join(",")}
 const C=Array.from({length:P},(_,x)=>F(x));
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const charts=new Set(C);assert(charts.size===192,"charts");
 const grid=[];
 for(const g of [120,60,30,15,1]){
  const n=P/g,signatures=new Set(),fibers=new Map();
  for(let x=0;x<P;x++){
   const s=Math.floor(x/D),t=x%D,cell=Math.floor(t/g),latency=D/g-cell;
   const sig=C[x]+"/"+latency;
   const h=Math.floor(cell*g/120)+1;
   const [u,l,m]=C[x].split(",").map(Number);
   let total=-1;for(let j=0;j<24;j++)if(r(j,8)===l&&r(j,6)===m){assert(total===-1,"CRT uniqueness");total=j}
   assert(total>=0&&mod(total-h,24)===s,"decode");
   assert(C[(x+g*latency)%P].split(",")[0]!==String(u),"next transition");
   assert(C[(x+g*(latency-1))%P].split(",")[0]===String(u),"before transition");
   signatures.add(sig);
   if(x%g===0)fibers.set(C[x],(fibers.get(C[x])??0)+1)
  }
  assert(signatures.size===n,"minimal classes");
  const hist={};for(const v of fibers.values())hist[v]=(hist[v]??0)+1;
  grid.push({step_min:g,classes:n,chart_fiber_histogram:hist})
 }
 let good=0,bad=0;
 for(let k=0;k<P;k++){
  const q=Math.floor(k/D),delta=k%D,a=Math.floor(delta/120),b=delta%120;
  if(!delta){
   for(let x=0;x<P;x++){
    const [u,l,m]=C[x].split(",").map(Number);
    assert(C[(x+k)%P]===[r(u+q,8),r(l+q,8),r(m+q,6)].join(","),"day shift");
   }
   good++;
  }else{
   let i,j;
   if(b){i=0;j=120-b}
   else {
    const h=Array.from({length:4},(_,i)=>i).find(i=>(i+a<12)!==(i+8+a<12));
    assert(h!==undefined,"carry witness");
    i=8*D+120*h;j=120*(h+8);
   }
   assert(C[i]===C[j]&&C[(i+k)%P]!==C[(j+k)%P],"nonfactorable witness");
   bad++;
  }
 }
 assert(good===24&&bad===34536,"factorability");
 const i=11*120,j=8*D+3*120;
 const example=[C[i],C[j],C[(i+120)%P],C[(j+120)%P]];
 assert(example.join("|")==="8,4,6|8,4,6|1,2,2|8,5,1","example");
 return {status:"PASS",period_min:P,charts:charts.size,grid,minute_shifts:{factorable:good,nonfactorable:bad},example}
}
console.log(JSON.stringify(verify(),null,2));
