/** Fixed minute-grid model and published ephemeris fixtures, not a calendar engine or predictor. */
function verify(){
 const D=1440,P=29*D+12*60+44,assert=(x,m)=>{if(!x)throw Error(m)};
 const newmoon=["01-18 19:52","02-17 12:01","03-19 01:23","04-17 11:52","05-16 20:01","06-15 02:54","07-14 09:43","08-12 17:37","09-11 03:27","10-10 15:50","11-09 07:02","12-09 00:52"];
 const full=["02-01 22:09","03-03 11:38","04-02 02:12","05-01 17:23","05-31 08:45","06-29 23:56","07-29 14:36","08-28 04:18","09-26 16:49","10-26 04:12","11-24 14:53","12-24 01:28"];
 const parse=s=>Date.parse("2026-"+s.replace(" ","T")+":00Z")/60000;
 const N=newmoon.map(parse),F=full.map(parse),day=(t,z=480)=>Math.floor((t+z)/D),date=t=>new Date((t+480)*60000).toISOString().slice(0,10);
 const expected=["2026-01-19","2026-02-17","2026-03-19","2026-04-17","2026-05-17","2026-06-15","2026-07-14","2026-08-13","2026-09-11","2026-10-10","2026-11-09","2026-12-09"];
 const days=N.map(date);assert(JSON.stringify(days)===JSON.stringify(expected),"official dates");
 const L=[],elapsed=[],hist={};
 for(let i=0;i<N.length;i++){
  const fd=day(F[i])-day(N[i])+1;hist[fd]=(hist[fd]||0)+1;
  if(i<11){const q=N[i],p=N[i+1],l=day(p)-day(q),T=p-q,s=((q+480)%D+D)%D;assert(l===Math.floor((s+T)/D)&&Math.abs(l-T/D)<1,"floor identity");L.push(l);elapsed.push(T);}
 }
 assert(JSON.stringify(L)===JSON.stringify([29,30,29,30,29,29,30,29,29,30,30]),"sizes");
 assert(hist[15]===4&&hist[16]===6&&hist[17]===2,"full counts");
 let checks=0,before=0,labels=new Set();
 for(let s=0;s<D;s++)for(let A=0;A<P;A++){
  const t=s+A,f=t%D;
  const ref=Math.floor((s+P)/D)===Math.floor(t/D)?1:Math.floor(t/D)+1;
  const got=f+P-A<D?1:1+Math.ceil((A-f)/D);
  assert(ref===got&&got>=1&&got<=30,"day index");
  if(f+P-A<D)before++;
  labels.add(got);checks++;
 }
 assert(checks===61234560&&before===1036080&&labels.size===30,"model count");
 const shifted=N.filter(x=>day(x,0)!==day(x)).length;assert(shifted===3,"changed date");
 const approx=N[8]+P;assert(approx-N[9]===21&&date(approx)==="2026-10-11"&&date(N[9])==="2026-10-10","mean approximation date");
 const rem=(x,n)=>x%n||n,cast=(y,m,d,h)=>[rem(y+m+d,8),rem(y+m+d+h,8),rem(y+m+d+h,6)];
 const charts=[cast(7,9,1,7),cast(7,8,30,7)];assert(JSON.stringify(charts)==="[[1,8,6],[5,4,4]]","casting example");
 return {status:"PASS",new_moon_utc:newmoon,full_moon_utc:full,first_dates_hkt:days,civil_month_lengths:L,elapsed_minutes:elapsed,full_day_counts:hist,utc_hkt_new_moon_date_differences:shifted,min_elapsed:Math.min(...elapsed),max_elapsed:Math.max(...elapsed),total_elapsed:elapsed.reduce((a,b)=>a+b,0),total_civil_days:L.reduce((a,b)=>a+b,0),model:{P,checks,before_next_conjunction_first_day:before,labels:labels.size,threshold_minute:D-P%D},counterexample:{start_hkt:"2026-09-11 11:27",reported_next_hkt:"2026-10-10 23:50",fixed_mean_next_hkt:"2026-10-11 00:11",error_minutes:21,charts}};
}
console.log(JSON.stringify(verify(),null,2));
