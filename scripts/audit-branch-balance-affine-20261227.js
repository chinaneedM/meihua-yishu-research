/** Affine Z12 baseline and hidden-stem combinatorics; descriptive only. */
function verify(){
 const ordered=["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"],ix=Object.fromEntries(ordered.map((b,i)=>[b,i])),mod=x=>(x%12+12)%12,pair=(a,b)=>[a,b].sort((x,y)=>ix[x]-ix[y]).join("");
 const make=f=>{const out=[];for(let i=0;i<12;i++){let j=f(i);if(i<j)out.push(pair(ordered[i],ordered[j]));}return out.sort((a,b)=>ix[a[0]]-ix[b[0]]||ix[a[1]]-ix[b[1]])};
 const R1=i=>mod(1-i),R7=i=>mod(7-i),T6=i=>mod(i+6),liuhe=make(R1),liuhai=make(R7),liuchong=make(T6);
 const assert=(v,m)=>{if(!v)throw Error(m)},same=(a,b)=>JSON.stringify([...a].sort())===JSON.stringify([...b].sort());
 assert(same(liuhe,["子丑","寅亥","卯戌","辰酉","巳申","午未"]),"liuhe");assert(same(liuhai,["子未","丑午","寅巳","卯辰","申亥","酉戌"]),"liuhai");assert(same(liuchong,["子午","丑未","寅申","卯酉","辰戌","巳亥"]),"liuchong");
 for(let i=0;i<12;i++)assert(R1(R1(i))===i&&R7(R7(i))===i&&R7(R1(i))===T6(i),"composition");
 const all=[];for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)all.push(pair(ordered[i],ordered[j]));
 const union=new Set([...liuhe,...liuhai,...liuchong]);assert(all.length===66&&union.size===18,"pair count");
 const punishment=["寅巳","寅申","巳申","丑戌","丑未","戌未","子卯"].map(x=>pair(x[0],x[1]));
 const overlap={liuhe:liuhe.filter(x=>punishment.includes(x)),liuhai:liuhai.filter(x=>punishment.includes(x)),liuchong:liuchong.filter(x=>punishment.includes(x))};
 assert(same(overlap.liuhe,["巳申"])&&same(overlap.liuhai,["寅巳"])&&same(overlap.liuchong,["寅申","丑未"]),"overlap");
 const hidden={子:["癸"],丑:["己","癸","辛"],寅:["甲","丙","戊"],卯:["乙"],辰:["戊","乙","癸"],巳:["丙","戊","庚"],午:["丁","己"],未:["己","丁","乙"],申:["庚","壬","戊"],酉:["辛"],戌:["戊","辛","丁"],亥:["壬","甲"]},stems=[["甲","己"],["乙","庚"],["丙","辛"],["丁","壬"],["戊","癸"]],hits=[];
 for(let i=0;i<12;i++)for(let j=i+1;j<12;j++){const a=ordered[i],b=ordered[j],m=stems.filter(([x,y])=>(hidden[a].includes(x)&&hidden[b].includes(y))||(hidden[a].includes(y)&&hidden[b].includes(x))).map(z=>z.join(""));if(m.length)hits.push({pair:a+b,hits:m})}
 assert(hits.length===30&&hits.filter(x=>x.hits.length>=2).length===7,"hidden stem");
 return {status:"PASS",unordered_pairs:66,ordered_off_diagonal:132,liuhe,liuhai,liuchong,union_size:18,remaining:48,composition:"R7∘R1=T6; R1²=R7²=id",punishment_overlap_if_pairwise_edges:overlap,hidden_stem_candidates:hits.length,hidden_stem_at_least_two:hits.filter(x=>x.hits.length>=2).length,hidden_stem_matches:hits};
}
console.log(JSON.stringify(verify(),null,2));
