import fs from 'node:fs';
import assert from 'node:assert/strict';
function audit(){
const tr=["乾","兑","离","震","巽","坎","艮","坤"],b=["111","110","101","100","011","010","001","000"],r=(n,k)=>(n-1)%k+1;
function calc(a,c){const u=r(a,8),l=r(c,8),m=r(a+c,6),x=(b[l-1]+b[u-1]).split("");x[m-1]=x[m-1]==="1"?"0":"1";return {upperSum:a,lowerSum:c,total:a+c,main:[tr[u-1],tr[l-1]],moving:m,changed:[tr[b.indexOf(x.slice(3).join(""))],tr[b.indexOf(x.slice(0,3).join(""))]]}}
function fromWeights(w){return calc(w.slice(0,3).reduce((a,b)=>a+b,0),w.slice(3).reduce((a,b)=>a+b,0))}
const jyutping=["gam1","jat6","dung6","zing6","jyu4","ho4"];
function category(s){const t=Number(s.at(-1));if(/[ptk][1-6]$/.test(s))return 4;if([1,4].includes(t))return 1;if([2,5].includes(t))return 2;if([3,6].includes(t))return 3;throw Error(s)}
const profiles=[["古例",[1,4,3,3,1,1]],["广韵目标义项参考",[1,4,2,2,1,1]],["粤语传统声类归并",jyutping.map(category)],["粤拼数字直代反例",jyutping.map(s=>Number(s.at(-1)))]].map(([name,weights])=>({name,weights,cast:fromWeights(weights)}));
const short=[{text:"今日",groups:[1,1],profiles:[["字数",[1,1]],["笔画",[4,4]],["传统四声",[1,4]]]},{text:"今日動",groups:[1,2],profiles:[["字数",[1,2]],["笔画",[4,15]],["传统四声",[1,7]]]}].map(x=>({...x,profiles:x.profiles.map(([name,v])=>({name,cast:calc(...v)}))}));
const checks={sixChars:jyutping.length===6,checkedVsOpen:category("jat6")===4&&category("dung6")===3&&category("zing6")===3,originalAndCantonese:JSON.stringify(profiles[0].cast)===JSON.stringify(profiles[2].cast),original:profiles[0].cast.main.join()==="坤,巽"&&profiles[0].cast.moving===1&&profiles[0].cast.changed.join()==="坤,乾",guangyun:profiles[1].cast.main.join()==="艮,震"&&profiles[1].cast.moving===5,naiveDifferent:profiles[3].cast.main.join()==="巽,坎"&&profiles[3].cast.moving===3,eachShortThree:short.every(x=>new Set(x.profiles.map(p=>p.cast.main.join("/"))).size===3),shortGroups:short.every(x=>x.groups.reduce((a,b)=>a+b,0)===x.text.length)};
return {jyutping,profiles,short,checks,scope:"粤语归并以入声韵尾优先，再1/4平2/5上3/6去；只适用本例标准字库音节，不处理连读变调、所有方言或非汉语。短句三路仅反事实，笔画数为明示假设今4日4動11，不裁定古籍语句规则。"}}
const a=JSON.parse(fs.readFileSync(new URL('../docs/RIME-AND-DIALECT-INPUT-SCOPE-B127.json',import.meta.url),'utf8'));const f=audit();for(const [k,v] of Object.entries(f))if(k!=='checks')assert.deepEqual(v,a.formal[k]);for(const [k,v] of Object.entries(f.checks))assert.equal(v,true,k);console.log(JSON.stringify(f.profiles));
