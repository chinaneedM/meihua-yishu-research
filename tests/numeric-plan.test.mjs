import {readFileSync} from 'node:fs';
import {planNumeric} from '../src/numeric-plan.mjs';
function checkPlans(plan,ledger){
 const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+" "+JSON.stringify(a)+" != "+JSON.stringify(b))};
 const req=(method,input,methodPolicy="fixed",residuePolicy="six")=>({method,input,methodPolicy,residuePolicy,mutualPolicy:"ordinary",rolePolicy:"standard"});
 let ledgerRows=0,fixtures=0,comparisons=0,invalid=0,countHour=0;
 for(const c of ledger){const x=plan(req(c.method,c.input,c.method==="two_sound_groups"?"raw":"fixed")).candidates[0];eq([x.upper,x.lower,x.moving,x.totals.moving],[c.computed.upper,c.computed.lower,c.computed.moving,c.total],c.id);ledgerRows++;}
 for(const [m,a,p,e] of [["datetime",[5,12,17,9],"fixed",[2,3,1]],["object_count",[9,3],"raw",[1,3,6]],["single_sound",[9,3],"raw",[1,4,6]],["two_sound_groups",[9,5,10],"raw",[1,5,6]],["stroke_groups",[7,10],"fixed",[7,2,5]],["tone_groups",[8,5],"fixed",[8,5,1]],["character_count",[11],"fixed",[5,6,5]],["character_count",[100],"fixed",[2,2,4]],["zhang_chi",[1,2],"fixed",[1,2,3]],["chi_cun",[2,3,4],"with_hour",[2,3,3]],["object_direction_hour",[1,5,4],"fixed",[1,5,4]],["datetime_name",[3,12,1,7,4],"fixed",[4,3,3]]]){const c=plan(req(m,a,p)).candidates[0];eq([c.upper,c.lower,c.moving],e,m);fixtures++;}
 for(const [m,a,e] of [["object_count",[9,3],[6,4]],["single_sound",[9,3],[6,4]],["two_sound_groups",[9,5,10],[6,4]],["two_sound_groups",[1,5,10],[4,4]],["chi_cun",[2,3,4],[3,5]]]){const p=plan(req(m,a,"compare"));eq(p.candidates.map(c=>c.moving),e,m);eq(p.status,"comparison","compare");comparisons++;}
 const b=plan(req("object_count",[9,3],"compare","unresolved"));eq(b.candidates.map(c=>c.moving),[null,4],"boundary");
 for(const [q,e] of [[null,"REQUEST_FIELDS"],[req("bad",[1]),"UNKNOWN_METHOD"],[req("datetime",[0,1,1,1]),"INPUT_DOMAIN"],[req("datetime",[1,1,31,1]),"INPUT_DOMAIN"],[req("object_count",[0,3],"raw"),"INPUT_DOMAIN"],[req("stroke_groups",["7",10]),"INPUT_DOMAIN"],[req("character_count",[101]),"INPUT_DOMAIN"],[req("object_direction_hour",[9,1,1]),"INPUT_DOMAIN"],[req("object_count",[Number.MAX_SAFE_INTEGER,1],"raw"),"SUM_OVERFLOW"],[req("datetime",[1,1,1,1],"compare"),"METHOD_POLICY"],[req("object_count",[9,3],"raw","auto"),"RESIDUE_POLICY"]]){let v="accepted";try{plan(q)}catch(e){v=e.message}eq(v,e,"invalid");invalid++;}
 const r=(n,k)=>(n-1)%k+1;
 for(let c=1;c<=24;c++)for(let t=1;t<=12;t++)for(const m of ["object_count","single_sound"]){const x=plan(req(m,[c,t],"compare"));eq(x.candidates.map(z=>[z.upper,z.lower,z.moving]),[[r(c,8),r(m==="object_count"?t:c+t,8),r(c+t,6)],[r(c,8),r(m==="object_count"?t:c+t,8),r(r(c,8)+t,6)]],"count");countHour++;}
 return {ledgerRows,fixtures,comparisons,invalid,countHour,unresolved:1};
}
const ledger=JSON.parse(readFileSync(new URL('../docs/CASE-REGISTRY-R1.json',import.meta.url),'utf8')).cases;
console.log(JSON.stringify(checkPlans(planNumeric,ledger)));
