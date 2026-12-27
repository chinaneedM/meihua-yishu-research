// Formal sensitivity audit, not predictive rules.
function analyze(){
 const N=["坤","震","坎","兑","艮","离","巽","乾"],E=["土","木","水","金","土","火","木","金"];
 const G={木:"火",火:"土",土:"金",金:"水",水:"木"},K={木:"土",土:"水",水:"火",火:"金",金:"木"};
 const relation=(b,u)=>b===u?"比和":G[b]===u?"体生用":K[b]===u?"体克用":K[u]===b?"用克体":G[u]===b?"用生体":"error";
 const modes=xs=>{let f={};for(const x of xs)f[x]=(f[x]||0)+1;const max=Math.max(...Object.values(f));return Object.keys(f).filter(k=>f[k]===max).sort()};
 const models=["sixTrigram","fiveTrigram","sixElement","fiveElement"],rows=[],modeStats=Object.fromEntries(models.map(k=>[k,{unique:0,ties:0,uniqueNotOriginalBody:0,originalBodyNotInModes:0}]));
 let dui={primary:0,any:0,primaryExempt:0,anyExempt:0,primaryNonExempt:0,anyNonExempt:0,anyOnlyOutsidePrimary:0,anyNonExemptWithoutDuiControls:0,primaryNonExemptWithoutDuiControls:0,bodyDuiPrimaryDui:0,bodyQianPrimaryDui:0};
 for(let x=1;x<63;x++)for(let m=1;m<=6;m++){const y=x^(1<<(m-1)),up=x>>3,lo=x&7,ml=(x>>1)&7,mu=(x>>2)&7,b=m<=3?up:lo,u=m<=3?lo:up,cu=m<=3?y&7:y>>3,five=[up,lo,mu,ml,cu],six=[up,lo,mu,ml,y>>3,y&7];
 const ms={sixTrigram:modes(six.map(i=>N[i])),fiveTrigram:modes(five.map(i=>N[i])),sixElement:modes(six.map(i=>E[i])),fiveElement:modes(five.map(i=>E[i]))};
 for(const k of models){let v=ms[k],r=k.endsWith("Trigram")?N[b]:E[b],s=modeStats[k];s[v.length===1?"unique":"ties"]++;if(v.length===1&&v[0]!==r)s.uniqueNotOriginalBody++;if(!v.includes(r))s.originalBodyNotInModes++}
 const primary=u===3,any=[u,mu,ml,cu].includes(3),exempt=b===2||b===7,ctrl=relation(E[b],"金")==="用克体";
 if(primary){dui.primary++;dui[exempt?"primaryExempt":"primaryNonExempt"]++;if(!exempt&&!ctrl)dui.primaryNonExemptWithoutDuiControls++;if(b===3)dui.bodyDuiPrimaryDui++;if(b===7)dui.bodyQianPrimaryDui++}
 if(any){dui.any++;dui[exempt?"anyExempt":"anyNonExempt"]++;if(!primary)dui.anyOnlyOutsidePrimary++;if(!exempt&&!ctrl)dui.anyNonExemptWithoutDuiControls++}
 rows.push({upper:N[up],lower:N[lo],moving:m,body:N[b],primaryUse:N[u],changedUse:N[cu],five:five.map(i=>N[i]),six:six.map(i=>N[i]),ms,primary,any,exempt,ctrl})}
 const pairDiff=(a,b)=>rows.filter(r=>r.ms[a].join()!==r.ms[b].join()).length;
 const countDiff={trigramPosition:pairDiff("sixTrigram","fiveTrigram"),elementPosition:pairDiff("sixElement","fiveElement"),sixAggregation:rows.filter(r=>[...new Set(r.ms.sixTrigram.map(t=>E[N.indexOf(t)]))].sort().join()!==r.ms.sixElement.join()).length,fiveAggregation:rows.filter(r=>[...new Set(r.ms.fiveTrigram.map(t=>E[N.indexOf(t)]))].sort().join()!==r.ms.fiveElement.join()).length};
 const table=N.map((n,i)=>({body:n,relation:relation(E[i],"金"),textException:n==="乾"||n==="坎"}));
 const examples={position:rows.find(r=>r.ms.sixElement.join()!==r.ms.fiveElement.join()),aggregation:rows.find(r=>[...new Set(r.ms.fiveTrigram.map(t=>E[N.indexOf(t)]))].sort().join()!==r.ms.fiveElement.join()),duiPrimaryVsAny:rows.find(r=>r.any&&!r.primary&&!r.exempt)};
 const checks={total372:rows.length===372,allModelTotals:models.every(k=>modeStats[k].unique+modeStats[k].ties===372),primarySubset:rows.every(r=>!r.primary||r.any),primary48:dui.primary===48,primaryPartition:dui.primary===dui.primaryExempt+dui.primaryNonExempt,anyPartition:dui.any===dui.anyExempt+dui.anyNonExempt,duiQianSameRelationDifferentException:table.find(r=>r.body==="乾").relation===table.find(r=>r.body==="兑").relation&&table.find(r=>r.body==="乾").textException!==table.find(r=>r.body==="兑").textException,distinctModeAssumptions:countDiff.elementPosition>0&&countDiff.fiveAggregation>0};
 if(!Object.values(checks).every(Boolean))throw Error(JSON.stringify({checks,dui,modeStats,countDiff}));
 return {scope:"372 non-pure-Qian/Kun single moving-line structures, ordinary mutual extraction; five roles omit repeated fixed body in changed hexagram, six positions include it; mode sets use ordinal categories only; dui primary vs any non-body internal position hypothetical comparison, not literal exhaustive definition of 見兌",modeStats,countDiff,dui,table,examples,checks}
}
console.log(JSON.stringify(analyze(),null,2));
