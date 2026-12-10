import assert from 'node:assert/strict';
import {getNumericProfiles,planNumeric} from '../src/numeric-plan.mjs';
import {castNumeric} from '../src/numeric-casting.mjs';
const p=getNumericProfiles();
assert.equal(Object.keys(p).length,11);
for(const [method,c] of Object.entries(p)){
 const input=c.fields.map(f=>f.min),q={method,input,methodPolicy:c.choices[0],residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'none'};
 assert.equal(castNumeric(q).candidates.length,1);
}
p.datetime.fields[0].min=99;
assert.equal(getNumericProfiles().datetime.fields[0].min,1);
assert.equal(planNumeric({method:'datetime',input:[1,1,1,1],methodPolicy:'fixed',residuePolicy:'six',mutualPolicy:'ordinary',rolePolicy:'none'}).candidates[0].moving,4);
console.log(JSON.stringify({methodProfiles:11,detachedCopy:true}));
