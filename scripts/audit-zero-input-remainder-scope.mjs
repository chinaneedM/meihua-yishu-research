import fs from 'node:fs';
import assert from 'node:assert/strict';
import {planNumeric} from '../src/numeric-plan.mjs';
function audit(){
 const names=["乾","兑","离","震","巽","坎","艮","坤"],r8=n=>n%8||8,r6=n=>n%6||6,unresolved=n=>n%6||null;
 const rows=[];for(let l=0;l<=8;l++)for(let r=0;r<=8;r++){
 const kind=l===0&&r===0?"both_zero":l===0||r===0?"one_zero":"both_positive";
 const base=kind==="both_positive"?{main:[names[r8(l)-1],names[r8(r)-1]],movingSix:r6(l+r),movingUnresolved:unresolved(l+r)}:null;
 const zeroAsKunKeepRaw=kind==="one_zero"?{main:[names[r8(l)-1],names[r8(r)-1]],movingSix:r6(l+r),movingUnresolved:unresolved(l+r)}:null;
 const replaceZeroWithEight=kind==="one_zero"?{main:[names[r8(l)-1],names[r8(r)-1]],movingSix:r6((l||8)+(r||8)),movingUnresolved:unresolved((l||8)+(r||8))}:null;
 rows.push({left:l,right:r,kind,base,zeroAsKunKeepRaw,replaceZeroWithEight})}
 const zeros=rows.filter(x=>x.kind==="one_zero");
 const summary={total:rows.length,positive:rows.filter(x=>x.kind==="both_positive").length,oneZero:zeros.length,bothZero:rows.filter(x=>x.kind==="both_zero").length,sameMain:zeros.filter(x=>x.zeroAsKunKeepRaw.main.join()===x.replaceZeroWithEight.main.join()).length,movingDifferent:zeros.filter(x=>x.zeroAsKunKeepRaw.movingSix!==x.replaceZeroWithEight.movingSix).length,rawUnresolved:zeros.filter(x=>x.zeroAsKunKeepRaw.movingUnresolved===null).length,replacementUnresolved:zeros.filter(x=>x.replaceZeroWithEight.movingUnresolved===null).length};
 const checks={total:summary.total===81,positive:summary.positive===64,oneZero:summary.oneZero===16,bothZero:summary.bothZero===1,sameMain:summary.sameMain===16,movingDifferent:summary.movingDifferent===16,rawUnresolved:summary.rawUnresolved===2,replacementUnresolved:summary.replacementUnresolved===2,zeroNotEight:zeros.every(x=>x.zeroAsKunKeepRaw.movingSix!==x.replaceZeroWithEight.movingSix),exampleYi:zeros.find(x=>x.left===0&&x.right===1).zeroAsKunKeepRaw.movingSix===1&&zeros.find(x=>x.left===0&&x.right===1).replaceZeroWithEight.movingSix===3};
 return {rows,summary,checks,scope:"仅假设零侧映为坤，比较保留0原数与替换8的反事实；整六取六为显式候选，未决另一栏；均非批准古法。全零缺少有效输入，不计算。"}
}
const a=JSON.parse(fs.readFileSync(new URL('../docs/ZERO-INPUT-AND-REMAINDER-SCOPE-B128.json',import.meta.url),'utf8'));const f=audit();assert.deepEqual(f.rows,a.formal.rows);assert.deepEqual(f.summary,a.formal.summary);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);
for(const x of f.rows){const req={method:'stroke_groups',input:[x.left,x.right],methodPolicy:'fixed',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'standard'};if(x.kind==='both_positive'){const c=planNumeric(req).candidates[0];assert.equal(c.moving,x.base.movingSix)}else assert.throws(()=>planNumeric(req),/INPUT_DOMAIN/)}
console.log(JSON.stringify(f.summary));
