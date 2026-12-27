/** Candidate text-bound mapping of explicit branch references; not a divination verdict. */
const SB='子丑寅卯辰巳午未申酉戌亥';
const BE=['水','土','木','木','土','火','火','土','金','金','土','水'];
const TG=['乾','兑','离','震','巽','坎','艮','坤'];
const TE=['金','金','火','木','木','水','土','土'];
const CONTROL={木:'土',土:'水',水:'火',火:'金',金:'木'};
export function getBranchStrengthReference(branch){
 if(typeof branch!=='string'||branch.length!==1||!SB.includes(branch))throw Error('REFERENCE_BRANCH');
 const season=BE[SB.indexOf(branch)];
 return {version:'branch-strength-reference-r0.1',referenceBranch:branch,referenceElement:season,states:TG.map((name,i)=>({trigram:name,element:TE[i],state:TE[i]===season?'旺':TE[i]===CONTROL[season]?'衰':'未明列'})),limitations:['EXPLICIT_TEXT_BOUND_CANDIDATE','UNSPECIFIED_NOT_NEUTRAL','NO_CALENDAR_POLICY','NO_WEIGHT_OR_PREDICTION']};
}
export function compareBranchStrength(request){
 if(!request||typeof request!=='object'||Array.isArray(request)||Object.keys(request).length!==2||!Object.hasOwn(request,'monthBranch')||!Object.hasOwn(request,'dayBranch'))throw Error('REQUEST_FIELDS');
 const month=getBranchStrengthReference(request.monthBranch),day=getBranchStrengthReference(request.dayBranch);
 return {version:'branch-strength-reference-r0.1',month,day,states:month.states.map((x,i)=>({trigram:x.trigram,monthState:x.state,dayState:day.states[i].state,opposed:(x.state==='旺'&&day.states[i].state==='衰')||(x.state==='衰'&&day.states[i].state==='旺')})),limitations:['NO_COMBINED_VERDICT','NO_YEAR_AXIS_RULE','NO_ADOPTED_MONTH_OR_DAY_BOUNDARY','NO_PREDICTION']};
}
