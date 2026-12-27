/** Integer recurrence audit of Santong calendar; not an ephemeris or predictor. */
function verify(){
 const mod=(x,m)=>((x%m)+m)%m,gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b;
 const stems="甲乙丙丁戊己庚辛壬癸",branches="子丑寅卯辰巳午未申酉戌亥";
 const names=Array.from({length:60},(_,i)=>stems[i%10]+branches[i%12]);
 const table=[[0,57,55,53,51,48,46,44,42],[40,37,35,33,31,28,26,24,22],[20,17,15,13,11,8,6,4,2],[39,37,35,33,30,28,26,24,21],[19,17,15,13,10,8,6,4,1],[59,57,55,53,50,48,46,44,41],[19,17,15,12,10,8,36,3,1],[59,57,55,52,50,48,46,43,41],[39,37,35,32,30,28,26,23,21],[59,57,54,52,50,48,45,43,41],[39,37,34,32,30,28,25,23,21],[19,17,14,12,10,8,5,3,1],[39,36,34,32,30,27,25,23,21],[19,16,14,12,10,7,5,3,1],[59,56,54,52,50,47,45,43,41],[18,16,14,12,9,7,5,3,0],[58,56,54,52,49,47,45,43,40],[38,36,34,32,29,27,25,23,20],[58,56,54,51,49,47,45,42,40],[38,36,34,31,29,27,25,22,20],[18,16,14,11,9,7,5,2,0],[38,36,33,31,29,27,24,22,20],[18,16,13,11,9,7,4,2,0],[58,56,53,51,49,47,44,42,40],[18,15,13,11,9,6,4,2,0],[58,55,53,51,49,46,44,42,40],[38,35,33,31,29,26,24,22,20]];
 const expected=[];let day=0,frac=0;
 for(let k=0;k<243;k++){expected.push([day,frac]);frac+=61;day=mod(day+39+Math.floor(frac/81),60);frac%=81}
 const errors=[];for(let r=0;r<9;r++)for(let u=0;u<3;u++)for(let c=0;c<9;c++){const k=81*u+r+9*c;const a=table[r*3+u][c],b=expected[k][0];if(a!==b)errors.push({row:r+1,unified:u+1,col:c+1,chapter:r+9*c+1,read:names[a],calc:names[b]})}
 if(JSON.stringify(errors)!==JSON.stringify([{row:3,unified:1,col:7,chapter:57,read:"庚子",calc:"庚午"}]))throw Error("table");
 const histogram={};for(let i=0;i<60;i++)histogram[i]=expected.filter(x=>x[0]===i).length;
 const hs={};for(const n of Object.values(histogram))hs[n]=(hs[n]||0)+1;
 let legal=0;const distinct=new Set(expected.map(x=>x.join(",")));
 for(let d=0;d<60;d++)for(let f=0;f<81;f++){
  const allowed=(81*d+f)%20===0;
  if(allowed!==distinct.has([d,f].join(",")))throw Error("phase support");
  if(allowed){let k=mod(80*(81*d+f)/20,243);if(expected[k].join(",")!==[d,f].join(","))throw Error("inverse");legal++}
 }
 if(legal!==243||day!==0||frac!==0)throw Error("cycle");
 const conditions=[[1,1],[12,1],[1,12],[12,12],[60,1],[1,60],[60,60]];
 const compare=[{name:"三统",B:1539,D:562120},{name:"四分",B:76,D:27759}].map(({name,B,D})=>({name,closures:conditions.map(([a,b])=>B*lcm(a/gcd(a,B),b/gcd(b,D)))}));
 const anchors=[{name:"太初元年",year:-103,k:0},{name:"初元二年",year:-46,k:3},{name:"河平元年",year:-27,k:4},{name:"始建国三年",year:11,k:6}].map(x=>({...x,offset:x.year+103,day:names[expected[x.k][0]],fraction:expected[x.k][1]}));
 if(anchors.some(x=>x.offset!==19*x.k))throw Error("anchor");
 if(JSON.stringify(compare.map(x=>x.closures))!=="[[1539,6156,4617,18468,30780,4617,92340],[76,228,304,912,1140,1520,4560]]")throw Error("closure");
 return {status:"PASS",errors,table_numeric:table,legal,distinct_day_labels:Object.values(histogram).filter(n=>n>0).length,day_label_fiber_histogram:hs,compare,anchors,year_increment_per_yuan:4617%60};
}
console.log(JSON.stringify(verify(),null,2));
