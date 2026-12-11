import {compareCalendarStrength} from "../src/calendar-strength-view.mjs";
function runGrid(compareCalendarStrength){
 const policy={yearPolicy:"lunar_new_year",dayPolicy:"midnight",leapPolicy:"named",offsetMinutes:480};
 const roles={residuePolicy:"six",mutualPolicy:"ordinary",rolePolicy:"standard"};
 const metrics=()=>({samples:0,ambiguousJie:0,lunarDay:{body:0,use:0,either:0,anyOfEight:0},jieDay:{bodyAny:0,useAny:0,eitherAny:0,bodyAll:0,useAll:0,eitherAll:0,anyOfEightAny:0},lunarJie:{bodyAny:0,useAny:0,eitherAny:0,anyOfEightAny:0},lunarJieAnyDifference:{bodyAny:0,useAny:0,eitherAny:0}});
 const total=metrics(),years={2025:metrics(),2026:metrics(),2027:metrics()},boundary=metrics(),examples={},terms=[];
 const opp=(a,b)=>(a==="旺"&&b==="衰")||(a==="衰"&&b==="旺"),diff=(a,b)=>a!==b;
 const states=(col)=>Object.fromEntries(col.states.map(s=>[s.trigram,s.state]));
 const check=(ok,msg)=>{if(!ok)throw Error(msg)};
 const add=(m,o)=>{m.samples++;m.ambiguousJie+=Number(o.ambiguous);for(const k of ["lunarDay","jieDay","lunarJie","lunarJieAnyDifference"])for(const z of Object.keys(m[k]))m[k][z]+=Number(o[k][z]);};
 let checks=0;
 function sample(date,hour,minute){
  const v=compareCalendarStrength({calendar:{date,hour,minute,...policy},...roles}),c=v.chart.calendar,rr=v.chartRows[0],rows=rr.rows,br=rows.find(x=>x.role==="body"),ur=rows.find(x=>x.role==="use");
  check(v.chart.casting!==null&&v.chartRows.length===1&&rr.status==="conditional_rows","casting");
  const [y,m,d,sh]=c.input,mod=(n,k)=>(n-1)%k+1,u=mod(y+m+d,8),l=mod(y+m+d+sh,8),moving=mod(y+m+d+sh,6),names="乾兑离震巽坎艮坤",body=names[(moving<=3?u:l)-1],use=names[(moving<=3?l:u)-1];
  check(body===br.trigram&&use===ur.trigram,"independent formula");
  const a=states(v.columns.find(x=>x.id==="actual_lunar_named_month")),b=states(v.columns.find(x=>x.id==="actual_day_label")),js=v.columns.filter(x=>x.id.startsWith("physical_jie_month_")).map(states);
  check(js.length>=1&&js.length<=2,"jie options");
  const ps=(x,y,fn)=>({body:fn(x[body],y[body]),use:fn(x[use],y[use]),either:fn(x[body],y[body])||fn(x[use],y[use]),anyOfEight:Object.keys(x).some(k=>fn(x[k],y[k]))});
  const combine=(pairs,all=false)=>Object.fromEntries(["body","use","either","anyOfEight"].map(k=>[k,all?pairs.every(p=>p[k]):pairs.some(p=>p[k])]));
  const ld=ps(a,b,opp),jd=js.map(j=>ps(j,b,opp)),lj=js.map(j=>ps(a,j,opp)),dd=js.map(j=>ps(a,j,diff)),ja=combine(jd),jl=combine(jd,true),la=combine(lj),da=combine(dd);
  const out={ambiguous:js.length===2,lunarDay:ld,jieDay:{bodyAny:ja.body,useAny:ja.use,eitherAny:ja.either,bodyAll:jl.body,useAll:jl.use,eitherAll:jl.either,anyOfEightAny:ja.anyOfEight},lunarJie:{bodyAny:la.body,useAny:la.use,eitherAny:la.either,anyOfEightAny:la.anyOfEight},lunarJieAnyDifference:{bodyAny:da.body,useAny:da.use,eitherAny:da.either}};
  check(!ld.either||ld.anyOfEight,"subset lunar");check(!ja.either||ja.anyOfEight,"subset jie");check(!la.either||la.anyOfEight,"subset lunar-jie");check(!jl.either||ja.either,"all subset any");
  for(const [k,test] of Object.entries({lunarDayBody:ld.body,lunarDayUse:ld.use,jieDayBody:ja.body,lunarJieBody:la.body,ambiguousJie:out.ambiguous}))if(test&&!examples[k])examples[k]={date,hour,minute,input:c.input,body,use,lunarBranch:v.columns[0].referenceBranch,dayBranch:v.columns.find(x=>x.id==="actual_day_label").referenceBranch,jieBranches:v.columns.filter(x=>x.id.startsWith("physical_jie_month_")).map(x=>x.referenceBranch),bodyStates:br.states,useStates:ur.states};
  checks++;return {out,term:c.minuteReferences.term};
 }
 for(let t=Date.UTC(2025,0,1);t<Date.UTC(2028,0,1);t+=86400000){
  const date=new Date(t).toISOString().slice(0,10);
  for(let hour=0;hour<24;hour+=2){const {out,term}=sample(date,hour,0);add(total,out);add(years[date.slice(0,4)],out);if(hour===0&&term)terms.push(term)}
 }
 for(const term of terms)for(const delta of [-2,-1,0,1]){
  const minuteOfDay=term.minute+delta;
  if(minuteOfDay<0||minuteOfDay>=1440)throw Error("term outside same civil day");
  const {out}=sample(term.date,Math.floor(minuteOfDay/60),minuteOfDay%60);
  check(out.ambiguous===(delta===-1||delta===0),"minute uncertainty preserved");
  add(boundary,out);
 }
 check(total.samples===13140&&terms.length===36&&boundary.samples===144&&boundary.ambiguousJie===72,"grid size");for(const y of Object.values(years))check(y.samples===4380,"year size");
 check(total.lunarDay.either===1820&&total.lunarDay.anyOfEight===5076&&total.jieDay.eitherAny===1763&&total.lunarJie.eitherAny===382,"known aggregates");
 return {policy,roles,range:"2025-01-01 through 2027-12-31, 00:00,02:00,...22:00 UTC+08 every civil day",checks,total,years,boundary:{description:"Separate targeted samples, not added to regular grid percentages",offsetsFromPublishedMinute:[-2,-1,0,1],terms:terms.length,metrics:boundary},examples};
}
console.log(JSON.stringify(runGrid(compareCalendarStrength),null,2));
