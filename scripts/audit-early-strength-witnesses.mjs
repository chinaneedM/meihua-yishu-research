// Research-only conditional witness comparison.
function compareWitnesses(){
 const oldCats=["天时","人事","家宅","婚姻","入学","生产","饮食","求谋","求名","求财","交易","出行","行人","谒见","失物","疾病","官讼","坟墓"];
 const modernCats=["天时","人事","家宅","屋舍","婚姻","生产","饮食","求谋","求名","求财","交易","出行","行人","谒见","失物","疾病","官讼","坟墓"];
 const trigram=["艮","震","巽","离","坤","兑","乾","坎"],terms=["立春","春分","立夏","夏至","立秋","秋分","立冬","冬至"],early=["王","相","胎","没","死","囚","休","废"],gydy=["王","相","胎","没","死","囚","废","休"];
 const eightRows=terms.map((term,i)=>({term,rows:trigram.map((t,j)=>({trigram:t,appendixRotationHypothesis:early[(j-i+8)%8],gydy:gydy[(j-i+8)%8]}))}));
 const observed=[["春","木","火","水","土"],["夏","火","土","木","金"],["秋","金","水","土","木"],["冬","水","木","金","火"],["四季之月","土","金","火","水"]];
 const E=["木","火","土","金","水"];
 const fourRows=observed.map(([season,wang,xiang,xiu,qiu])=>{const i=E.indexOf(wang);return {season,observed:{旺:wang,相:xiang,休:xiu,囚:qiu},summerXiangGlyphUnresolved:season==="夏",comparison:{旺:wang,相:E[(i+1)%5],休:E[(i+4)%5],囚:E[(i+3)%5],死:E[(i+2)%5]},missing:E.filter(x=>![wang,xiang,xiu,qiu].includes(x))}});
 const checks={eighteenEach:oldCats.length===18&&modernCats.length===18,shared17:oldCats.filter(x=>modernCats.includes(x)).length===17,onlyEarlySchool:oldCats.filter(x=>!modernCats.includes(x)).join()==="入学",onlyReceivedHouse:modernCats.filter(x=>!oldCats.includes(x)).join()==="屋舍",firstThreeSame:oldCats.slice(0,3).join()===modernCats.slice(0,3).join(),lastThirteenSame:oldCats.slice(5).join()===modernCats.slice(5).join(),eight64:eightRows.flatMap(x=>x.rows).length===64,eightDifferences16:eightRows.flatMap(x=>x.rows).filter(r=>r.appendixRotationHypothesis!==r.gydy).length===16,firstThreeExplicitMatch:eightRows[0].rows.slice(0,3).every(x=>x.appendixRotationHypothesis===x.gydy),fiveQiuMatchesSi:fourRows.every(r=>r.observed.囚===r.comparison.死),fiveMissingQiu:fourRows.every(r=>r.missing.join()===r.comparison.囚),fourteenFirmFirstThreeMatches:fourRows.flatMap(r=>["旺","相","休"].filter(k=>!(r.summerXiangGlyphUnresolved&&k==="相")).map(k=>r.observed[k]===r.comparison[k])).filter(Boolean).length===14};
 if(!Object.values(checks).every(Boolean))throw Error(JSON.stringify(checks));return {oldCats,modernCats,eightRows,fourRows,checks,scope:"王/旺字归一仅用于比较；八节旋转为假设，并非附记实际写出64格；夏相暂读土，保留字形疑点。"};
}
console.log(JSON.stringify(compareWitnesses(),null,2));
