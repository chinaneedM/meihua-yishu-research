import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {castNumeric} from '../src/numeric-casting.mjs';
const req=(method,input,methodPolicy='fixed',residuePolicy='six',mutualPolicy='ordinary',rolePolicy='standard')=>({method,input,methodPolicy,residuePolicy,mutualPolicy,rolePolicy});
const ledger=JSON.parse(readFileSync(new URL('../docs/CASE-REGISTRY-R1.json',import.meta.url),'utf8')).cases;
let ledgerRows=0,fixtures=0,comparisons=0,cliValid=0,cliInvalid=0;
for(const c of ledger){
 const x=castNumeric(req(c.method,c.input,c.method==='two_sound_groups'?'raw':'fixed')).candidates[0];
 const s=x.structure;
 assert.deepEqual({upper:s.main.upper.number,lower:s.main.lower.number,moving:s.moving,changed_upper:s.changed.upper.number,changed_lower:s.changed.lower.number,mutual_upper:s.mutuals[0].hexagram.upper.number,mutual_lower:s.mutuals[0].hexagram.lower.number},c.computed,c.id);
 assert.equal(x.totals.moving,c.total);assert.deepEqual(x.mainIdentity,s.main.identity);ledgerRows++;
}
for(const [m,i,p,expected] of [['datetime',[5,12,17,9],'fixed',[2,3,1]],['object_count',[9,3],'raw',[1,3,6]],['single_sound',[9,3],'raw',[1,4,6]],['two_sound_groups',[9,5,10],'raw',[1,5,6]],['stroke_groups',[7,10],'fixed',[7,2,5]],['tone_groups',[8,5],'fixed',[8,5,1]],['character_count',[11],'fixed',[5,6,5]],['zhang_chi',[1,2],'fixed',[1,2,3]],['chi_cun',[2,3,4],'with_hour',[2,3,3]],['object_direction_hour',[1,5,4],'fixed',[1,5,4]],['datetime_name',[3,12,1,7,4],'fixed',[4,3,3]]]){
 const x=castNumeric(req(m,i,p)).candidates[0];assert.deepEqual([x.structure.main.upper.number,x.structure.main.lower.number,x.structure.moving],expected);assert.deepEqual(x.mainIdentity,x.structure.main.identity);fixtures++;
}
for(const [m,i,expected,labels] of [['object_count',[9,3],[6,4],['raw','reduced']],['single_sound',[9,3],[6,4],['raw','reduced']],['two_sound_groups',[9,5,10],[6,4],['raw','reduced']],['two_sound_groups',[1,5,10],[4,4],['raw','reduced']],['chi_cun',[2,3,4],[3,5],['with_hour','without_hour']]]){
 const o=castNumeric(req(m,i,'compare'));assert.equal(o.status,'comparison');assert.deepEqual(o.candidates.map(x=>x.policy),labels);assert.deepEqual(o.candidates.map(x=>x.structure.moving),expected);comparisons++;
}
const b=castNumeric(req('object_count',[9,3],'compare','unresolved','compare'));
assert.equal(b.candidates[0].structure,null);assert.equal(b.candidates[0].mainIdentity.fullName,'天火同人');assert.equal(b.candidates[0].status,'unresolved_moving');assert.equal(b.candidates[1].structure.moving,4);assert.equal(b.candidates[1].structure.mutuals.length,2);
const pure=castNumeric(req('stroke_groups',[8,8],'fixed','six','compare','none')).candidates[0];
assert.equal(pure.structure.main.identity.fullName,'坤为地');assert.equal(pure.structure.roles,null);assert.deepEqual(pure.structure.mutuals.map(x=>x.basis),['main','changed']);assert.notDeepEqual(pure.structure.mutuals[0].hexagram.linesBottomToTop,pure.structure.mutuals[1].hexagram.linesBottomToTop);
const sound=castNumeric(req('single_sound',[9,3],'compare'));
assert.deepEqual(sound.candidates.map(x=>x.structure.changed.identity.fullName),['泽雷随','风雷益']);
const cli=fileURLToPath(new URL('../scripts/numeric-cli.mjs',import.meta.url));
for(const q of [req('single_sound',[9,3],'compare'),req('object_count',[9,3],'compare','unresolved')]){const p=spawnSync(process.execPath,[cli,JSON.stringify(q)],{encoding:'utf8'});assert.equal(p.status,0);assert.equal(p.stderr,'');assert.deepEqual(JSON.parse(p.stdout),castNumeric(q));cliValid++;}
for(const [args,error] of [[[],'Provide exactly one JSON object argument'],[[JSON.stringify(req('object_count',[0,3],'raw'))],'INPUT_DOMAIN'],[[JSON.stringify(req('object_count',[9,3],'auto'))],'METHOD_POLICY']]){const p=spawnSync(process.execPath,[cli,...args],{encoding:'utf8'});assert.equal(p.status,1);assert.equal(p.stdout,'');assert.equal(p.stderr.trim(),error);cliInvalid++;}
console.log(JSON.stringify({ledgerRows,fixtures,comparisons,unresolved:1,pure:1,soundNames:1,cliValid,cliInvalid}));
