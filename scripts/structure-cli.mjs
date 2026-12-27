import { calculateStructure } from '../src/structure.mjs';
try { if(process.argv.length!==3)throw new Error('Provide exactly one JSON object argument'); console.log(JSON.stringify(calculateStructure(JSON.parse(process.argv[2])),null,2)); } catch(e) { console.error(e.message); process.exitCode=1; }
