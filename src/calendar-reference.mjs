/** HKO date-level research reference, limited to 2025–2027 UTC+08 civil dates. */
const MONTH_STARTS = [
 ['2024-12-31',2024,12,false], // inferred from 2025-01-01 lunar day 2
 ['2025-01-29',2025,1,false],['2025-02-28',2025,2,false],['2025-03-29',2025,3,false],
 ['2025-04-28',2025,4,false],['2025-05-27',2025,5,false],['2025-06-25',2025,6,false],
 ['2025-07-25',2025,6,true],['2025-08-23',2025,7,false],['2025-09-22',2025,8,false],
 ['2025-10-21',2025,9,false],['2025-11-20',2025,10,false],['2025-12-20',2025,11,false],
 ['2026-01-19',2025,12,false],['2026-02-17',2026,1,false],['2026-03-19',2026,2,false],
 ['2026-04-17',2026,3,false],['2026-05-17',2026,4,false],['2026-06-15',2026,5,false],
 ['2026-07-14',2026,6,false],['2026-08-13',2026,7,false],['2026-09-11',2026,8,false],
 ['2026-10-10',2026,9,false],['2026-11-09',2026,10,false],['2026-12-09',2026,11,false],
 ["2027-01-08",2026,12,false],
 ["2027-02-06",2027,1,false],
 ["2027-03-08",2027,2,false],
 ["2027-04-07",2027,3,false],
 ["2027-05-06",2027,4,false],
 ["2027-06-05",2027,5,false],
 ["2027-07-04",2027,6,false],
 ["2027-08-02",2027,7,false],
 ["2027-09-01",2027,8,false],
 ["2027-09-30",2027,9,false],
 ["2027-10-29",2027,10,false],
 ["2027-11-28",2027,11,false],
 ["2027-12-28",2027,12,false]
];
const JIE = {
 2025:['2025-01-05','2025-02-03','2025-03-05','2025-04-04','2025-05-05','2025-06-05','2025-07-07','2025-08-07','2025-09-07','2025-10-08','2025-11-07','2025-12-07'],
 2026:['2026-01-05','2026-02-04','2026-03-05','2026-04-05','2026-05-05','2026-06-05','2026-07-07','2026-08-07','2026-09-07','2026-10-08','2026-11-07','2026-12-07'],
 2027:["2027-01-05","2027-02-04","2027-03-06","2027-04-05","2027-05-06","2027-06-06","2027-07-07","2027-08-08","2027-09-08","2027-10-08","2027-11-07","2027-12-07"]
};
const BRANCHES='子丑寅卯辰巳午未申酉戌亥';
const MONTH_BRANCHES='寅卯辰巳午未申酉戌亥子丑';
const ELEMENTS=['木','木','土','火','火','土','金','金','土','水','水','土'];
const DAY=86400000;
function civilMillis(date){
 if(typeof date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(date))throw Error('CIVIL_DATE');
 const t=Date.parse(date+'T00:00:00Z');
 if(!Number.isFinite(t)||new Date(t).toISOString().slice(0,10)!==date)throw Error('CIVIL_DATE');
 if(date<'2025-01-01'||date>'2027-12-31')throw Error('DATE_OUT_OF_COVERAGE');
 return t;
}
const branchNumber=year=>((year-4)%12+12)%12+1;
const yearOption=year=>({year,number:branchNumber(year),branch:BRANCHES[branchNumber(year)-1]});
const monthOption=number=>({number,branch:MONTH_BRANCHES[number-1],element:ELEMENTS[number-1]});
export function getCalendarDay(date){
 const t=civilMillis(date),year=Number(date.slice(0,4));
 const [start,lunarYear,month,leap]=MONTH_STARTS.findLast(x=>x[0]<=date);
 const day=(t-Date.parse(start+'T00:00:00Z'))/DAY+1;
 if(day<1||day>30)throw Error('CALENDAR_DATA_INVARIANT');
 let jieOptions=[11];
 for(let i=0;i<12;i++){
  const n=i===0?12:i;
  if(date<JIE[year][i])break;
  if(date===JIE[year][i]){jieOptions=[jieOptions[0],n];break;}
  jieOptions=[n];
 }
 const lichun=JIE[year][1];
 const solarYears=date===lichun?[year-1,year]:[date<lichun?year-1:year];
 return {date,offsetMinutes:480,lunar:{year:lunarYear,month,day,leap,monthStart:start},
  lunarYear:yearOption(lunarYear),lichunYearOptions:solarYears.map(yearOption),
  monthReferences:{lunarNamed:monthOption(month),jieOptions:jieOptions.map(monthOption)},
  precision:'civil_date_only',sourceIds:year===2027?['MH-S-0117','MH-S-0118','MH-S-0120']:['MH-S-0023','MH-S-0054','MH-S-0055','MH-S-0058']};
}
export function resolveCalendarInput(req){
 const keys=['date','hour','minute','offsetMinutes','yearPolicy','dayPolicy','leapPolicy'];
 if(!req||typeof req!=='object'||Array.isArray(req)||Object.keys(req).length!==keys.length||!keys.every(k=>Object.hasOwn(req,k)))throw Error('REQUEST_FIELDS');
 const {date,hour,minute,offsetMinutes,yearPolicy,dayPolicy,leapPolicy}=req;
 if(offsetMinutes!==480)throw Error('OFFSET_UNSUPPORTED');
 if(!Number.isInteger(hour)||hour<0||hour>23||!Number.isInteger(minute)||minute<0||minute>59)throw Error('CIVIL_TIME');
 if(!['lunar_new_year','lichun'].includes(yearPolicy))throw Error('YEAR_POLICY');
 if(!['midnight','late_zi'].includes(dayPolicy))throw Error('DAY_POLICY');
 if(!['named','following','unresolved'].includes(leapPolicy))throw Error('LEAP_POLICY');
 const actual=getCalendarDay(date);
 const effectiveDate=dayPolicy==='late_zi'&&hour===23?new Date(civilMillis(date)+DAY).toISOString().slice(0,10):date;
 const effective=getCalendarDay(effectiveDate);
 const years=yearPolicy==='lunar_new_year'?[effective.lunarYear]:actual.lichunYearOptions;
 const month=effective.lunar.leap?(leapPolicy==='unresolved'?null:leapPolicy==='following'?effective.lunar.month+1:effective.lunar.month):effective.lunar.month;
 const hourNumber=Math.floor((hour+1)/2)%12+1;
 const unresolved=[];
 if(years.length!==1)unresolved.push('LICHUN_INSTANT_UNKNOWN');
 if(month===null)unresolved.push('LEAP_MONTH_POLICY_UNRESOLVED');
 if(month!==null&&(month<1||month>12))throw Error('MONTH_NUMBER_UNSUPPORTED');
 return {version:'calendar-reference-r0.2',status:unresolved.length?'unresolved':'conditional_reference',request:{...req},actual,effectiveDate,effectiveLunar:effective.lunar,yearOptions:years,castingMonthNumber:month,hour:{number:hourNumber,branch:BRANCHES[hourNumber-1]},
  input:unresolved.length?null:[years[0].number,month,effective.lunar.day,hourNumber],unresolved,
  limitations:['FIXED_UTC_PLUS_8_ONLY','DATE_LEVEL_SOLAR_TERMS','NO_SOLAR_TIME','NO_DAY_GANZHI','NO_STRENGTH_VERDICT','NO_HISTORICAL_POLICY_ADOPTION']};
}
