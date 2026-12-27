import fs from 'node:fs';
import assert from 'node:assert/strict';
import {planNumeric} from '../src/numeric-plan.mjs';
function grid(){
 const rows=[];for(let a=0;a<=8;a++)for(let b=0;b<=8;b++)for(const policy of ["six","unresolved"]){
 const eligible=a>0&&b>0;
 const calc=eligible?{upper:a,lower:b,moving:(a+b)%6||(policy==="six"?6:null)}:null;
 rows.push({a,b,policy,eligible,expected:calc})}
 const count={total:rows.length,accept:rows.filter(x=>x.eligible).length,reject:rows.filter(x=>!x.eligible).length,unresolved:rows.filter(x=>x.eligible&&x.expected.moving===null).length};
 const checks={total162:count.total===162,positive128:count.accept===128,zero34:count.reject===34,unresolved10:count.unresolved===10,allPositiveTrigrams:rows.filter(x=>x.eligible).every(x=>x.expected.upper===x.a&&x.expected.lower===x.b),bothZeroRejected:rows.filter(x=>x.a===0&&x.b===0).every(x=>!x.eligible)};
 return {rows,count,checks}
}
const a=JSON.parse(fs.readFileSync(new URL('../docs/SINGLE-CHARACTER-METHOD-BOUNDARIES-B129.json',import.meta.url),'utf8'));const f=grid();assert.deepEqual(f.rows,a.formal.rows);assert.deepEqual(f.count,a.formal.count);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);
let accepted=0,rejected=0,unresolved=0;for(const x of f.rows){const req={method:'stroke_groups',input:[x.a,x.b],methodPolicy:'fixed',residuePolicy:x.policy,mutualPolicy:'ordinary',rolePolicy:'standard'};if(!x.eligible){assert.throws(()=>planNumeric(req),/INPUT_DOMAIN/);rejected++;continue;}const c=planNumeric(req).candidates[0];assert.deepEqual({upper:c.upper,lower:c.lower,moving:c.moving},x.expected);assert.deepEqual(c.totals,{upper:x.a,lower:x.b,moving:x.a+x.b});assert.equal(c.status,x.expected.moving===null?'unresolved_moving':'conditional_reference');accepted++;if(c.moving===null)unresolved++;}assert.deepEqual({total:accepted+rejected,accept:accepted,reject:rejected,unresolved},f.count);console.log(JSON.stringify({actualPlanNumeric:{accepted,rejected,unresolved},checks:f.checks}));
