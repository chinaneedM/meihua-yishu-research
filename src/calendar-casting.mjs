import {resolveCalendarMinute} from './calendar-minute-reference.mjs';
import {castNumeric} from './numeric-casting.mjs';
import {getDayGanzhi} from './day-ganzhi-reference.mjs';

/** Explicit civil calendar conversion, then conditional datetime casting. */
export function castCalendar(request){
 const keys=['calendar','residuePolicy','mutualPolicy','rolePolicy'];
 if(!request||typeof request!=='object'||Array.isArray(request)||Object.keys(request).length!==keys.length||!keys.every(k=>Object.hasOwn(request,k)))throw Error('REQUEST_FIELDS');
 const {calendar,residuePolicy,mutualPolicy,rolePolicy}=request;
 if(!['six','unresolved'].includes(residuePolicy))throw Error('RESIDUE_POLICY');
 if(!['ordinary','changed_if_pure','compare'].includes(mutualPolicy))throw Error('MUTUAL_POLICY');
 if(!['standard','none'].includes(rolePolicy))throw Error('ROLE_POLICY');
 const reference=resolveCalendarMinute(calendar);
 const casting=reference.input===null?null:castNumeric({method:'datetime',input:reference.input,methodPolicy:'fixed',residuePolicy,mutualPolicy,rolePolicy});
 const dayReferences={actual:getDayGanzhi(reference.actual.date),effectiveForCasting:getDayGanzhi(reference.effectiveDate),castingDayPolicy:reference.request.dayPolicy,limitation:'DATE_LABELS_NOT_ADOPTED_DIVINATION_DAY_BOUNDARY'};
 return {version:'calendar-casting-r0.1.1',dayReferences,status:casting===null?'calendar_unresolved':casting.status,calendar:reference,policies:{residuePolicy,mutualPolicy,rolePolicy},casting,limitations:['CONDITIONAL_RESEARCH_REFERENCE','NO_AUTOMATIC_STRENGTH_OR_PREDICTION','NO_HISTORICAL_POLICY_ADOPTION']};
}
