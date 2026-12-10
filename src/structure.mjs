import { lookupHexagram } from './hexagram-names.mjs';
/** Conditional structural reference only; no automatic casting or prediction. */
export function calculateStructure(request) {
  const version="structure-r0.2.0";
  const names=["乾","兑","离","震","巽","坎","艮","坤"];
  const bits=["111","110","101","100","011","010","001","000"];
  const elements=["金","金","火","木","木","水","土","土"];
  const cycle=["木","火","土","金","水"];
  const required=["upper","lower","moving","mutualPolicy","rolePolicy"];
  if(!request||typeof request!=="object"||Array.isArray(request)||Object.keys(request).length!==required.length||!required.every(k=>Object.hasOwn(request,k))) throw new TypeError("REQUEST_FIELDS");
  const {upper,lower,moving,mutualPolicy,rolePolicy}=request;
  if(![upper,lower].every(n=>Number.isInteger(n)&&n>=1&&n<=8)||!Number.isInteger(moving)||moving<1||moving>6)throw new RangeError("STRUCTURE_DOMAIN");
  if(!["ordinary","changed_if_pure","compare"].includes(mutualPolicy))throw new RangeError("MUTUAL_POLICY");
  if(!["standard","none"].includes(rolePolicy))throw new RangeError("ROLE_POLICY");
  const trigram=n=>({number:n,name:names[n-1],element:elements[n-1]});
  const describe=x=>{const u=bits.indexOf(x.slice(3))+1,l=bits.indexOf(x.slice(0,3))+1;return {upper:trigram(u),lower:trigram(l),linesBottomToTop:[...x].map(Number),identity:lookupHexagram(u,l)};};
  const relationship=(body,use)=>["比和","体生用","体克用","用克体","用生体"][(cycle.indexOf(use.element)-cycle.indexOf(body.element)+5)%5];
  const x=bits[lower-1]+bits[upper-1];
  const v=x.slice(0,moving-1)+(x[moving-1]==="1"?"0":"1")+x.slice(moving);
  const pure=upper===lower&&(upper===1||upper===8);
  const main=describe(x),changed=describe(v);
  const bodySide=moving<=3?"upper":"lower",useSide=moving<=3?"lower":"upper";
  const makeMutual=policy=>{
    const useChanged=pure&&policy==="changed_if_pure";
    const m=useChanged?v:x;
    const hexagram=describe(m.slice(1,4)+m.slice(2,5));
    return {policy,basis:useChanged?"changed":"main",hexagram,mutualRoles:rolePolicy==="standard"&&!pure?{body:hexagram[bodySide],use:hexagram[useSide]}:null};
  };
  // Compare always preserves both policy identities, even when hexagrams coincide.
  const mutuals=(mutualPolicy==="compare"?["ordinary","changed_if_pure"]:[mutualPolicy]).map(makeMutual);
  const roles=rolePolicy==="none"?null:{bodySide,useSide,body:main[bodySide],use:main[useSide],relation:relationship(main[bodySide],main[useSide])};
  return {version,method:"explicit_structure",status:"conditional_reference",input:{upper,lower,moving,mutualPolicy,rolePolicy},lineOrder:"bottom_to_top",main,moving,changed,mutuals,roles,provenance:{ruleIds:["MH-R-0001","MH-R-0003","MH-R-0004","MH-R-0013","MH-R-0014","MH-R-0015","MH-R-0017"],sourceIds:["MH-S-0006","MH-S-0036","MH-S-0060"],researchContract:"docs/CASTING-INPUT-VALIDATION-AND-CORE-GATE-B053.json"},warnings:pure?["PURE_MUTUAL_POLICY_CANDIDATE","PURE_MUTUAL_ROLES_UNRESOLVED"]:[],limitations:["NO_CALENDAR_CONVERSION","NO_CASTING_NUMBER_REDUCTION","NO_PREDICTION"]};
}
