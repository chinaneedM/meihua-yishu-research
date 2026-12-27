import { readFileSync } from 'node:fs';
import { calculateStructure } from '../src/structure.mjs';
function runSuite(calculate,ledger){
  const stats={structureInputs:0,policyRequests:0,pureInputs:0,pureDifferent:0,ledgerRows:0,ledgerExpectedFull:0,ledgerExpectedPartial:0,ledgerExpectedConflict:0,invalidRequests:0,anchors:0};
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const eq=(a,b,msg)=>check(JSON.stringify(a)===JSON.stringify(b),msg);
  // Independent integer-mask oracle: bit 0 is bottom; explicit lookup is not imported from production.
  const masks=[7,3,5,1,6,2,4,0],decode=n=>masks.indexOf(n)+1;
  const elements=["金","金","火","木","木","水","土","土"];
  const relationTable={
    "木":{"木":"比和","火":"体生用","土":"体克用","金":"用克体","水":"用生体"},
    "火":{"木":"用生体","火":"比和","土":"体生用","金":"体克用","水":"用克体"},
    "土":{"木":"用克体","火":"用生体","土":"比和","金":"体生用","水":"体克用"},
    "金":{"木":"体克用","火":"用克体","土":"用生体","金":"比和","水":"体生用"},
    "水":{"木":"体生用","火":"体克用","土":"用克体","金":"用生体","水":"比和"}
  };
  const pair=h=>[h.upper.number,h.lower.number],asMask=h=>h.linesBottomToTop.reduce((n,b,i)=>n+(b<<i),0);
  const mutualPair=n=>[decode((n>>2)&7),decode((n>>1)&7)];
  for(let u=1;u<=8;u++)for(let l=1;l<=8;l++)for(let m=1;m<=6;m++){
    stats.structureInputs++;
    const x=masks[l-1]|(masks[u-1]<<3),v=x^(1<<(m-1)),pure=u===l&&(u===1||u===8);
    if(pure){stats.pureInputs++;if(JSON.stringify(mutualPair(x))!==JSON.stringify(mutualPair(v)))stats.pureDifferent++;}
    for(const mutualPolicy of ["ordinary","changed_if_pure","compare"])for(const rolePolicy of ["standard","none"]){
      const request={upper:u,lower:l,moving:m,mutualPolicy,rolePolicy},o=calculate(request);stats.policyRequests++;
      eq(o.input,request,"input trace");eq(pair(o.main),[u,l],"main");eq(asMask(o.main),x,"main bits");eq(asMask(o.changed),v,"changed bits");eq(pair(o.changed),[decode(v>>3),decode(v&7)],"changed pair");eq(o.moving,m,"moving");
      const modes=mutualPolicy==="compare"?["ordinary","changed_if_pure"]:[mutualPolicy];
      eq(o.mutuals.map(z=>z.policy),modes,"policy identity");
      for(const z of o.mutuals){
        const changedBasis=pure&&z.policy==="changed_if_pure";
        eq(z.basis,changedBasis?"changed":"main","basis");eq(pair(z.hexagram),mutualPair(changedBasis?v:x),"mutual");
        const expectedMutualRoles=rolePolicy==="standard"&&!pure;
        eq(!!z.mutualRoles,expectedMutualRoles,"mutual role scope");
        if(expectedMutualRoles){const [mu,ml]=mutualPair(x);eq([z.mutualRoles.body.number,z.mutualRoles.use.number],m<=3?[mu,ml]:[ml,mu],"mutual role sides");}
      }
      if(rolePolicy==="none")eq(o.roles,null,"no role");
      else{const b=m<=3?u:l,k=m<=3?l:u;eq([o.roles.body.number,o.roles.use.number],[b,k],"roles");eq(o.roles.bodySide,m<=3?"upper":"lower","body side");eq(o.roles.useSide,m<=3?"lower":"upper","use side");eq(o.roles.body.element,elements[b-1],"body element");eq(o.roles.use.element,elements[k-1],"use element");eq(o.roles.relation,relationTable[elements[b-1]][elements[k-1]],"relationship");}
      eq(o.status,"conditional_reference","status");check(!Object.hasOwn(o,"prediction"),"prediction out of scope");
    }
  }
  const anchors=[
    {input:[7,2,5],changed:[5,2],mutual:[8,4],relation:"用生体"},
    {input:[8,5,1],changed:[8,1],mutual:[4,2],relation:"用克体"},
    {input:[4,3,3],changed:[4,4],mutual:[2,5],relation:"体生用"},
    {input:[2,3,3],changed:[2,4],mutual:[1,5],relation:"用克体"}
  ];
  // Last two relations are checked against direct element table, not a narrative conclusion.
  for(const a of anchors){let [u,l,m]=a.input,o=calculate({upper:u,lower:l,moving:m,mutualPolicy:"ordinary",rolePolicy:"standard"});eq(pair(o.changed),a.changed,"anchor changed");eq(pair(o.mutuals[0].hexagram),a.mutual,"anchor mutual");eq(o.roles.relation,a.relation,"anchor relation");stats.anchors++;}
  for(const c of ledger){const {upper,lower,moving}=c.computed;const o=calculate({upper,lower,moving,mutualPolicy:"ordinary",rolePolicy:"standard"});
    const a={upper,lower,moving,changed_upper:o.changed.upper.number,changed_lower:o.changed.lower.number,mutual_upper:o.mutuals[0].hexagram.upper.number,mutual_lower:o.mutuals[0].hexagram.lower.number};
    eq(a,c.computed,"ledger replay "+c.id);
    const diff=Object.keys(c.expected).filter(k=>c.expected[k]!==null&&c.expected[k]!==a[k]),missing=Object.keys(c.expected).filter(k=>c.expected[k]===null);
    if(diff.length){eq(c.id,"MH-C-0012","only recorded contradiction");eq(diff,["moving"],"recorded mismatch");stats.ledgerExpectedConflict++;}
    else if(missing.length)stats.ledgerExpectedPartial++;else stats.ledgerExpectedFull++;
    stats.ledgerRows++;
  }
  const valid={upper:1,lower:2,moving:3,mutualPolicy:"ordinary",rolePolicy:"standard"};
  const invalid=[[null,"REQUEST_FIELDS"],[[],"REQUEST_FIELDS"],[{},"REQUEST_FIELDS"],[{...valid,extra:true},"REQUEST_FIELDS"],[{upper:1,lower:2,moving:3,rolePolicy:"standard"},"REQUEST_FIELDS"],[{...valid,upper:0},"STRUCTURE_DOMAIN"],[{...valid,upper:9},"STRUCTURE_DOMAIN"],[{...valid,lower:"2"},"STRUCTURE_DOMAIN"],[{...valid,lower:1.5},"STRUCTURE_DOMAIN"],[{...valid,moving:0},"STRUCTURE_DOMAIN"],[{...valid,moving:7},"STRUCTURE_DOMAIN"],[{...valid,moving:NaN},"STRUCTURE_DOMAIN"],[{...valid,moving:Infinity},"STRUCTURE_DOMAIN"],[{...valid,moving:true},"STRUCTURE_DOMAIN"],[{...valid,mutualPolicy:"auto"},"MUTUAL_POLICY"],[{...valid,rolePolicy:"auto"},"ROLE_POLICY"]];
  for(const [a,expected] of invalid){let actual="accepted";try{calculate(a)}catch(e){actual=e.message}eq(actual,expected,"invalid");stats.invalidRequests++;}
  eq([stats.structureInputs,stats.policyRequests,stats.pureInputs,stats.pureDifferent],[384,2304,12,8],"coverage");
  eq([stats.ledgerRows,stats.ledgerExpectedFull,stats.ledgerExpectedPartial,stats.ledgerExpectedConflict],[15,10,4,1],"ledger counts");
  return stats;
}
const ledger=JSON.parse(readFileSync(new URL('../docs/CASE-REGISTRY-R1.json',import.meta.url),'utf8')).cases;
console.log(JSON.stringify(runSuite(calculateStructure,ledger),null,2));
