import fs from 'node:fs';
import assert from 'node:assert/strict';
function calculate(){
 const dirs=["北","东北","东","东南","南","西南","西","西北"],trigs=["坎","艮","震","巽","离","坤","兑","乾"],nums=[6,7,4,5,3,8,2,1];
 const wind=dirs.map((d,i)=>({source:d,upper:"巽",lower:trigs[i],towards:dirs[(i+4)%8],ifTowardUsed:trigs[(i+4)%8]}));
 const nHist=[0,0,0,0],pairDiff={countPosition:0,countSound:0,positionSound:0};let n=0;
 for(let count=1;count<=8;count++)for(let i=0;i<8;i++)for(let sound=1;sound<=8;sound++){const position=nums[i];nHist[new Set([count,position,sound]).size]++;if(count!==position)pairDiff.countPosition++;if(count!==sound)pairDiff.countSound++;if(position!==sound)pairDiff.positionSound++;n++}
 const countsAnalytic=[0,8,8*7*3,8*7*6], rows=[];for(let upper=1;upper<=8;upper++)for(let hour=1;hour<=12;hour++){const x=(upper+6+hour-1)%6+1,y=(upper+7+hour-1)%6+1;rows.push({upper,hour,kanNorth:{lower:6,moving:x},genNorth:{lower:7,moving:y}})}
 const checks={windEight:wind.length===8,windOppositeDiff:wind.every(x=>x.lower!==x.ifTowardUsed),southWindJiaRen:wind[4].lower==="离",eastWindYi:wind[2].lower==="震",channelGrid512:n===512,analyticCounts:nHist.every((x,i)=>x===countsAnalytic[i]),pairDiff448:Object.values(pairDiff).every(x=>x===448),northVariant96:rows.length===96&&rows.every(x=>x.kanNorth.lower!==x.genNorth.lower&&x.kanNorth.moving!==x.genNorth.moving),exampleThreeDistinct:new Set([1,6,2]).size===3};
 return {wind,channelGrid:{total:n,histogram:nHist,analytic:countsAnalytic,pairDiff,assumption:"8只数、8方所、8声数的独立等权符号格；不含羽色及名义，不选上下卦或默认渠道。"},northVariant:{rows,assumption:"反事实将鸟占北方作为端法下卦，固定上卦及时数，仅说明异文影响；不宣称鸟占必用端法。"},checks}
}
const a=JSON.parse(fs.readFileSync(new URL('../docs/WIND-BIRD-SOUND-DIRECTION-B119.json',import.meta.url),'utf8'));const f=calculate();for(const [k,v] of Object.entries(f))if(k!=='checks')assert.deepEqual(v,a.formal[k]);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);console.log(JSON.stringify(f.checks));
