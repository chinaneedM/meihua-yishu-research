import {getCalendarDay} from './calendar-reference.mjs';
const DAY_STEMS='甲乙丙丁戊己庚辛壬癸';
const DAY_BRANCHES='子丑寅卯辰巳午未申酉戌亥';
/** Date label only. Date validation shares the bounded civil calendar; no implied day boundary. */
export function getDayGanzhi(date){
 getCalendarDay(date);
 const [year,month,day]=date.split('-').map(Number);
 const a=Math.floor((14-month)/12),y=year+4800-a,m=month+12*a-3;
 const jdn=day+Math.floor((153*m+2)/5)+365*y+Math.floor(y/4)-Math.floor(y/100)+Math.floor(y/400)-32045;
 const index=((jdn-11)%60+60)%60;
 return {version:'day-ganzhi-reference-r0.2',date,offsetMinutes:480,jdnAtCivilDateNoonLabel:jdn,cycleNumber:index+1,stem:DAY_STEMS[index%10],branch:DAY_BRANCHES[index%12],ganzhi:DAY_STEMS[index%10]+DAY_BRANCHES[index%12],sourceIds:year===2027?['MH-S-0119']:['MH-S-0058','MH-S-0070'],validationLedger:year===2027?'docs/CALENDAR-2027-OFFICIAL-FIXTURES-B084.json':'docs/DAY-GANZHI-OFFICIAL-FIXTURES-B065.json',limitations:['CIVIL_DATE_LABEL_ONLY','NO_IMPLICIT_DAY_BOUNDARY','NO_HISTORICAL_MEIHUA_RULE','NO_STRENGTH_OR_PREDICTION']};
}
