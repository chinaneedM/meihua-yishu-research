// Research-only B1196; audited B1195 inputs, not an ephemeris or timezone engine.
function audit(src) {
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(v,m)=>{if(!v)throw Error(m)};
 const D=86400000,mod=(x,n)=>((x%n)+n)%n, R=(x,n)=>mod(x-1,n)+1, canon=x=>mod(x+180,360)-180;
 const date=x=>new Date(x).toISOString().slice(0,10),hour=x=>Math.floor(mod(x+3600000,D)/7200000)+1;
 const table={"2011-12-29":[4,12,5],"2011-12-30":[4,12,6],"2011-12-31":[4,12,7]};
 const ids=["civil","mean_west","apparent_west","mean_east","apparent_east"], clone=x=>JSON.parse(JSON.stringify(x));
 function validate(rec,row) {
  const stop=(status,reason)=>({status,reason}),reject=r=>stop("REJECT",r),unknown=r=>stop("UNRESOLVED",r);
  if(!rec.anchor||!rec.hour_binding||!rec.date_binding||!rec.calendar_binding||!rec.projections)return unknown("missing binding");
  if(rec.utc!==row.utc)return reject("instant mismatch");
  const pmap={},t=Date.parse(row.utc);
  for(const p of rec.projections){
   if(!p.id||pmap[p.id]||p.anchor!==rec.anchor)return reject("projection identity");
   let z;
   if(p.kind==="civil"){
    if(!p.offset_source||p.offset==null)return unknown("offset evidence");
    const expected=p.reference==="Apia"?row.offset:p.reference==="Hong_Kong"?8:null;
    if(expected===null)return unknown("unsupported reference");
    if(p.offset!==expected)return reject("pinned offset");
    z=t+p.offset*3600000;
   } else if(["mean","apparent"].includes(p.kind)){
    if(!Number.isFinite(p.raw_lon)||!Number.isFinite(p.canonical_lon)||!p.longitude_source)return unknown("longitude evidence");
    if(p.canonical_lon < -180||p.canonical_lon>=180||Math.abs(canon(p.raw_lon)-p.canonical_lon)>1e-8)return reject("longitude normalization");
    z=t+Math.round(p.canonical_lon*240000);
    if(p.kind==="apparent"){
     if(!p.eot_source||p.eot_seconds==null)return unknown("equation evidence");
     if(p.eot_seconds!==row.eot_seconds)return reject("pinned equation");
     z+=Math.round(p.eot_seconds*1000);
    }
   }else return unknown("projection unsupported");
   pmap[p.id]={kind:p.kind,z,phase:mod(z,D),h:hour(z)};
  }
  const hb=rec.hour_binding,db=rec.date_binding,cb=rec.calendar_binding,H=pmap[hb.projection],P=pmap[db.projection];
  if(!H||!P)return reject("projection reference");
  if(hb.policy!=="zi_23_01_control"||db.boundary!=="midnight_control")return unknown("unsupported policy");
  if(hb.h!==H.h)return reject("hour mismatch");
  let d;
  if(db.mode==="civil_date"){
   if(P.kind!=="civil"||db.lift!==undefined)return reject("civil date type");
   d=date(P.z);
  }else if(db.mode==="arithmetic_solar_date"){
   if(P.kind==="civil")return reject("solar date type");
   if(db.lift==null)return unknown("explicit date lift");
   if(!Number.isSafeInteger(db.lift)||Math.abs(db.lift)>1)return reject("fixture lift range");
   d=date(P.z+db.lift*D);
  }else return unknown("date policy");
  if(db.date!==d)return reject("date mismatch");
  if(!cb.source||cb.source!=="MH-S-3036")return unknown("calendar source");
  if(cb.adoption!=="hypothetical_lookup_not_adoption")return reject("adoption not established");
  if(cb.date_binding_id!==db.id||cb.lookup_date!==d)return reject("calendar/date binding");
  if(!table[d])return unknown("outside pinned calendar");
  if(!eq(cb.numbers,table[d]))return reject("calendar numbers");
  const A=cb.numbers.reduce((a,b)=>a+b,0),T=A+H.h,cast=[R(A,8),R(T,8),R(T,6)];
  if(!eq(rec.cast,cast))return reject("cast mismatch");
  return {status:"PASS",phase:H.phase,h:H.h,date:d,cast};
 }
 function fixture(row,i,j,fixed){
  const anchor="B1195-synthetic-"+i;
  const projections=[{anchor,id:"civil",kind:"civil",reference:"Apia",offset:row.offset,offset_source:"B1195/MH-S-3034"},
   ...ids.slice(1).map((id,n)=>({anchor,id,kind:n%2?"apparent":"mean",raw_lon:n<2?-171.7812:188.2188,canonical_lon:-171.7812,longitude_source:"MH-S-3035",...(n%2?{eot_seconds:row.eot_seconds,eot_source:"B1195/Swiss-Ephemeris"}:{})})),
   {anchor,id:"hk",kind:"civil",reference:"Hong_Kong",offset:8,offset_source:"B1195/HK-reference"}];
  const d=fixed?"2011-12-30":j===0?(i===0?"2011-12-29":"2011-12-31"):j<3?"2011-12-29":"2011-12-30";
  return {anchor,utc:row.utc,projections,hour_binding:{projection:ids[j],policy:"zi_23_01_control",h:row.h[j]},date_binding:{id:"D",projection:fixed?"hk":ids[j],mode:fixed||j===0?"civil_date":"arithmetic_solar_date",boundary:"midnight_control",date:d,...(!fixed&&j!==0?{lift:j>=3?1:0}:{})},calendar_binding:{date_binding_id:"D",source:"MH-S-3036",lookup_date:d,numbers:table[d],adoption:"hypothetical_lookup_not_adoption"},cast:clone((fixed?row.fixed_hk_cast:row.date_lookup_cast)[j])};
 }
 assert(src.rows.length===3&&src.rows[2].utc==="2011-12-30T10:28:00Z","source shape");
 let positive=0,alias=0,lift=0,fixed=0;const matrix=[];
 for(let i=0;i<3;i++){
  const r=src.rows[i],row=[];
  for(let j=0;j<5;j++)for(const f of [false,true]){
   const rec=fixture(r,i,j,f),out=validate(rec,r);
   assert(out.status==="PASS"&&eq(out.cast,(f?r.fixed_hk_cast:r.date_lookup_cast)[j]),"projection "+i+"/"+j+"/"+f+" "+JSON.stringify(out));
   positive++;row.push({projection:ids[j],date_selection:f?"fixed_HK":"same_clock",date:out.date,h:out.h,cast:out.cast});
   if(j){const a=clone(rec);a.projections.find(p=>p.id===ids[j]).raw_lon+=j<3?360:-360;assert(eq(validate(a,r),out),"representation invariance");alias++}
  }
  for(const j of [1,2]){
   const w=validate(fixture(r,i,j,false),r),e=validate(fixture(r,i,j+2,false),r);
   assert(w.phase===e.phase&&w.h===e.h&&w.date!==e.date&&!eq(w.cast,e.cast),"lift separation");lift++;
   assert(eq(validate(fixture(r,i,j,true),r),validate(fixture(r,i,j+2,true),r)),"fixed date invariant");fixed++;
  }
  matrix.push(row);
 }
 const r=src.rows[2],base=fixture(r,2,2,false),tests=[];
 function bad(name,expected,mutate,seed=base){const a=clone(seed);mutate(a);const out=validate(a,r);assert(out.status===expected,name+":"+JSON.stringify(out));tests.push({name,expected,actual:out.status,reason:out.reason})}
 bad("missing_date_binding","UNRESOLVED",a=>delete a.date_binding);
 bad("missing_calendar_source","UNRESOLVED",a=>delete a.calendar_binding.source);
 bad("unverified_calendar","UNRESOLVED",a=>a.calendar_binding.source="unknown");
 bad("missing_solar_lift","UNRESOLVED",a=>delete a.date_binding.lift);
 bad("missing_equation_evidence","UNRESOLVED",a=>delete a.projections[2].eot_source);
 bad("unsupported_boundary","UNRESOLVED",a=>a.date_binding.boundary="late_zi");
 bad("invalid_projection_link","REJECT",a=>a.hour_binding.projection="missing");
 bad("longitude_mismatch","REJECT",a=>a.projections[2].canonical_lon=-170);
 bad("equation_mismatch","REJECT",a=>a.projections[2].eot_seconds=0);
 bad("solar_as_civil","REJECT",a=>{a.date_binding.mode="civil_date";delete a.date_binding.lift});
 bad("civil_as_solar","REJECT",a=>a.date_binding.projection="civil");
 bad("changed_lift_wrong_date","REJECT",a=>a.date_binding.lift=1);
 bad("unbound_calendar_date","REJECT",a=>a.calendar_binding.lookup_date="2011-12-30");
 bad("unbound_calendar_id","REJECT",a=>a.calendar_binding.date_binding_id="unknown");
 bad("wrong_calendar_numbers","REJECT",a=>a.calendar_binding.numbers=[4,12,6]);
 bad("unsupported_actual_adoption","REJECT",a=>a.calendar_binding.adoption="actual_local_adoption");
 bad("wrong_hour","REJECT",a=>a.hour_binding.h=1);
 bad("wrong_cast","REJECT",a=>a.cast=[8,8,6]);
 bad("false_civil_offset","REJECT",a=>a.projections[0].offset=-10,fixture(r,2,0,false));
 bad("skipped_civil_date","REJECT",a=>a.date_binding.date="2011-12-30",fixture(r,2,0,false));
 assert(positive===30&&alias===24&&lift===6&&fixed===6&&tests.filter(x=>x.actual==="REJECT").length===14&&tests.filter(x=>x.actual==="UNRESOLVED").length===6,"test counts");
 return {positive,alias,lift,fixed,negative:tests.length,rejected:14,unresolved:6,tests,matrix,example:fixture(r,2,2,true)};
}
if(require.main===module){const fs=require('node:fs');const p=process.argv[2]||'docs/SAMOA-DATELINE-SOLAR-DATE-IDENTIFIABILITY-B1195.json';console.log(JSON.stringify(audit(JSON.parse(fs.readFileSync(p,'utf8'))),null,2));}
