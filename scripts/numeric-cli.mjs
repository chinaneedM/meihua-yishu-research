import { castNumeric } from '../src/numeric-casting.mjs';
try {
  if(process.argv.length!==3)throw Error('Provide exactly one JSON object argument');
  console.log(JSON.stringify(castNumeric(JSON.parse(process.argv[2])),null,2));
} catch(e) { console.error(e.message); process.exitCode=1; }
