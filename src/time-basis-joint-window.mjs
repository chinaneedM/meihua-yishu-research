import {compareTimeBasisWindow} from './time-basis-window.mjs';
const validPair=(v,strict)=>Array.isArray(v)&&v.length===2&&v.every(Number.isSafeInteger)&&(strict?v[0]<v[1]:v[0]<=v[1]);
/** Exact feasibility in the rectangular correction-envelope model only.
 * Civil/mean/apparent intervals are half-open; shift ranges are closed.
 * A common mean clock y=x+k and apparent clock z=y+e are required.
 * This does not prove astronomical feasibility of a supplied envelope.
 */
export function jointClockSupport({civil,mean,apparent,meanShift,equationShift}){
 for(const x of [civil,mean,apparent])if(!validPair(x,true))throw Error('CLOCK_INTERVAL');
 for(const x of [meanShift,equationShift])if(!validPair(x,false))throw Error('SHIFT_INTERVAL');
 // Restrict mean clock to values from which the apparent segment is reachable.
 const y0=Math.max(mean[0],apparent[0]-equationShift[1]),y1=Math.min(mean[1],apparent[1]-equationShift[0]);
 if(y0>=y1)return null;
 const x0=Math.max(civil[0],y0-meanShift[1]),x1=Math.min(civil[1],y1-meanShift[0]);
 return x0<x1?[x0,x1]:null;
}
const interval=x=>[x.segment.startTick,x.segment.endTickExclusive];
/** Keep only same-slice triplets satisfying the shared shift-envelope model.
 * No selection among alternative charts, and no probability assignment.
 */
export function compareTimeBasisJointWindow(request){
 const window=compareTimeBasisWindow(request),T=window.ticksPerSecond;
 const slices=window.slices.map(sl=>{
  if(!sl.result)return {physicalUTC:sl.physicalUTC,status:'unresolved',reason:sl.reason,triplets:[],rejected:0};
  const {basisResults,clockComparison}=sl.result,clock=clockComparison.candidates;
  const names=['civil','mean','apparent'];
  const unknown=names.filter(k=>clock[k].status==='unresolved');
  if(unknown.length)return {physicalUTC:sl.physicalUTC,status:'unresolved',reason:'CLOCK_BASIS_UNRESOLVED',unknown:unknown.map(k=>({basis:k,reason:clock[k].reason})),triplets:[],rejected:0};
  const k=[clock.mean.startTick-clock.civil.startTick,clock.mean.endTickExclusive-clock.civil.endTickExclusive];
  const e=[clock.apparent.startTick-clock.mean.startTick,clock.apparent.endTickExclusive-clock.mean.endTickExclusive];
  const origin=sl.physicalUTC.startEpochSecond*T-clock.civil.startTick;
  const triplets=[];let rejected=0;
  for(const [ci,c] of basisResults.civil.alternatives.entries())for(const [mi,m] of basisResults.mean.alternatives.entries())for(const [ai,a] of basisResults.apparent.alternatives.entries()){
   const support=jointClockSupport({civil:interval(c),mean:interval(m),apparent:interval(a),meanShift:k,equationShift:e});
   if(!support){rejected++;continue;}
   triplets.push({alternativeIndices:{civil:ci,mean:mi,apparent:ai},startEpochTick:support[0]+origin,endEpochTickExclusive:support[1]+origin,castingAvailable:{civil:c.casting!==null,mean:m.casting!==null,apparent:a.casting!==null},kind:'JOINT_CLOCK_ENVELOPE_SUPPORT'});
  }
  if(!triplets.length)throw Error('JOINT_COVERAGE_INVARIANT');
  return {physicalUTC:sl.physicalUTC,status:'conditional_joint_clock_envelope',shiftTicks:{mean:k,equation:e},triplets,rejected};
 });
 return {version:'time-basis-joint-window-r0.1',window,slices,limitations:['RECTANGULAR_CORRECTION_ENVELOPE_ONLY','NOT_ASTRONOMICAL_CORRELATION_OR_PROBABILITY','CLOCK_FEASIBILITY_NOT_HISTORICAL_RULE_OR_CASTING_VALIDITY','TERM_UNCERTAINTY_UNCHANGED','NO_CROSS_SLICE_COMBINATION','NO_PREDICTION']};
}
