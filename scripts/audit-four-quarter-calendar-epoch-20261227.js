/** Exact integer modular checks; hypothetical mean calendar, not astronomical prediction. */
function verify(){
 const gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b,assert=(x,m)=>{if(!x)throw Error(m)};
 const names=Array.from({length:60},(_,i)=>'甲乙丙丁戊己庚辛壬癸'[i%10]+'子丑寅卯辰巳午未申酉戌亥'[i%12]);
 const raw=[
 '庚辰 庚子 庚申 甲子','丙申 丙辰 丙子 癸卯','壬子 壬申 壬辰 壬午','戊辰 戊子 戊申 辛酉','甲申 甲辰 甲子 庚子',
 '庚子 庚申 庚辰 己卯','丙辰 丙子 丙申 戊午','壬申 壬辰 壬子 丁酉','戊子 戊申 戊辰 丙子','甲辰 甲子 甲申 乙卯',
 '庚申 庚辰 庚子 甲午','丙子 丙申 丙辰 癸酉','壬辰 壬子 壬申 壬子','戊申 戊辰 戊子 辛卯','甲子 甲申 甲辰 庚午',
 '庚辰 庚子 庚申 己酉','丙申 丙辰 丙子 戊子','壬子 壬申 壬辰 丁卯','戊辰 戊子 戊申 丙午','甲申 甲辰 甲子 乙酉'];
 const B=lcm(19,4),D=B*1461/4;
 assert(B===76&&D===27759,'block');
 const ret=(m,n)=>B*lcm(m/gcd(B,m),n/gcd(D,n));
 const minima=[19,ret(1,1),ret(12,1),ret(1,12),ret(12,12),ret(60,1),ret(1,60),ret(60,60)];
 assert(minima.join(',')==='19,76,228,304,912,1140,1520,4560','minima');
 let tableChecks=0;
 for(let j=0;j<3;j++){
  let y=(16+j*20)%60,d=0;
  for(let k=0;k<20;k++){
   const v=raw[k].split(' ');
   assert(names[y]===v[j]&&names[d]===v[3],'table');tableChecks+=1+(j===0?1:0);
   y=(y+16)%60;d=(d+39)%60;
  }
  assert(d===0&&y===(16+(j+1)*20)%60,'ji closure');
 }
 assert(tableChecks===80,'table coverage');
 const set=new Set(),year=new Map(),day=new Map();
 for(let k=0;k<60;k++){
  const y=16*k%60,d=39*k%60;
  set.add(y+','+d);year.set(y,(year.get(y)||0)+1);day.set(d,(day.get(d)||0)+1);
 }
 assert(set.size===60&&year.size===15&&day.size===20,'joint states');
 assert([...year.values()].every(x=>x===4)&&[...day.values()].every(x=>x===3),'fiber counts');
 let residueChecks=0;
 for(let y=0;y<60;y++)for(let d=0;d<60;d++){
  const ok=y%4===0&&d%3===0&&(4*(y/4)-17*(d/3))%5===0;
  assert(set.has(y+','+d)===ok,'pair compatibility');
  residueChecks++;
 }
 // 1/10000 day units, using the published rounded modern means.
 const drift=[19,76,1520,4560].map(n=>{
   const a=n*(3652500-3652422),b=n*3652500-(n/19)*235*295306;
   return {years:n,solar_days:a/10000,lunar_days:b/10000,relative_days:(a-b)/10000};
 });
 assert(drift[3].solar_days===35.568&&drift[3].lunar_days===14.16,'mean drift');
 return {status:'PASS',B,D,minima,tableChecks,residueChecks,jointPairs:set.size,yearLabels:year.size,dayLabels:day.size,drift};
}
console.log(JSON.stringify(verify(),null,2));
