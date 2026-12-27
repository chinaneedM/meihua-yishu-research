import { planNumeric } from './numeric-plan.mjs';
import { calculateStructure } from './structure.mjs';
import { lookupHexagram } from './hexagram-names.mjs';

/** Conditional numeric casting. No implicit historical policy or calendar conversion. */
export function castNumeric(request) {
  const plan=planNumeric(request);
  const {mutualPolicy,rolePolicy}=plan.policies;
  return {...plan,adapterVersion:'numeric-casting-r0.3.1',candidates:plan.candidates.map(c=>({
    ...c,
    mainIdentity:lookupHexagram(c.upper,c.lower),
    structure:c.moving===null?null:calculateStructure({upper:c.upper,lower:c.lower,moving:c.moving,mutualPolicy,rolePolicy})
  }))};
}
