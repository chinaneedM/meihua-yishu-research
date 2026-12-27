import fs from 'node:fs';
import assert from 'node:assert/strict';
function formal(){
 const rows=[];for(let n=3;n<=12;n++){const candidates=[{id:"single_first",indices:[1],kind:"single"},{id:"single_last",indices:[n],kind:"single"},{id:"pair_first_second",indices:[1,2],kind:"pair"},{id:"pair_first_last",indices:[1,n],kind:"pair"}];const keys=candidates.map(x=>x.indices.join(","));rows.push({n,candidates,distinct:new Set(keys).size,unused:candidates.map(x=>({id:x.id,count:n-x.indices.length})),lastRequiresClosedWindow:true})}
 // Separate synthetic, equal-weight symbol channels only. A sentence token has a preassigned number in 1..8, not a text conversion.
 const hist={sameLower:0,differentLower:0,differentMotionWithFixedHour:0,total:0};
 for(let first=1;first<=8;first++)for(let second=1;second<=8;second++)for(let last=1;last<=8;last++)for(let h=1;h<=12;h++){const a=(first+second+h-1)%6+1,b=(first+last+h-1)%6+1;hist.total++;if(second===last)hist.sameLower++;else hist.differentLower++;if(a!==b)hist.differentMotionWithFixedHour++}
 const checks={tenLengths:rows.length===10,allDistinct:rows.every(x=>x.distinct===4),firstLastNeedEnd:rows.every(x=>x.lastRequiresClosedWindow),total6144:hist.total===6144,sameLower768:hist.sameLower===768,diffLower5376:hist.differentLower===5376,motionDiff4992:hist.differentMotionWithFixedHour===4992};return {rows,hist,checks,scope:"语句位置与预赋经卦数分离，双句动爻仅条件端法式反事实，非古籍语声占动爻规定；不对单句起卦数值或实证效果作结论。"}}
const a=JSON.parse(fs.readFileSync(new URL('../docs/OBSERVATION-WINDOW-AND-SPEECH-WITNESSES-B124.json',import.meta.url),'utf8'));const f=formal();for(const [k,v] of Object.entries(f))if(k!=='checks')assert.deepEqual(v,a.formal[k]);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);console.log(JSON.stringify(f.hist));
