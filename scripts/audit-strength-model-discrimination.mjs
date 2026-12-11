// Research-only comparison; no divination verdict or default policy.
function compareStrengthModels(){
 const E=["木","火","土","金","水"],level=["旺","相","死","囚","休"],state=(axis,e)=>level[(e-axis+5)%5],strong=x=>x==="旺"||x==="相",weak=x=>["休","囚","死"].includes(x);
 let single=[],dual=[],triple=[];
 for(let b=0;b<5;b++){let p=(b+4)%5,k=(b+3)%5;
  for(let m=0;m<5;m++){let z=[state(m,b),state(m,p),state(m,k)];
   single.push({body:E[b],support:E[p],controller:E[k],reference:E[m],states:z,strictBoth:z[0]==="旺"&&z[1]==="旺",broadBoth:strong(z[0])&&strong(z[1]),broadBothExplicitWeak:strong(z[0])&&strong(z[1])&&z[2]==="死",broadBothBroadWeak:strong(z[0])&&strong(z[1])&&weak(z[2])});
   for(let d=0;d<5;d++){let a=[z,[state(d,b),state(d,p),state(d,k)]];
    let flags={bodyMonthSupportDay:z[0]==="旺"&&a[1][1]==="旺",bodySupportAny:a.some(v=>v[0]==="旺")&&a.some(v=>v[1]==="旺"),controllerAnyExplicitWeak:a.some(v=>v[2]==="死")};
    dual.push({body:E[b],month:E[m],day:E[d],states:a,...flags,tripleAny:flags.bodySupportAny&&flags.controllerAnyExplicitWeak});
    for(let c=0;c<5;c++)triple.push({body:E[b],bodyAxis:E[m],supportAxis:E[d],controllerAxis:E[c],all:z[0]==="旺"&&a[1][1]==="旺"&&state(c,k)==="死"});
   }
  }
 }
 let n=(rows,k)=>rows.filter(x=>x[k]).length;
 const counts={single:single.length,strictBoth:n(single,"strictBoth"),broadBoth:n(single,"broadBoth"),broadBothExplicitWeak:n(single,"broadBothExplicitWeak"),broadBothBroadWeak:n(single,"broadBothBroadWeak"),dual:dual.length,bodyMonthSupportDay:n(dual,"bodyMonthSupportDay"),bodySupportAny:n(dual,"bodySupportAny"),tripleAny:n(dual,"tripleAny"),triple:triple.length,threeAxesAll:n(triple,"all")};
 const checks={single25:counts.single===25,strictBothZero:counts.strictBoth===0,broadBoth5:counts.broadBoth===5,broadBothControllerRest:single.filter(x=>x.broadBoth).every(x=>x.states.join()==="相,旺,休"),broadWithLiteralWeakZero:counts.broadBothExplicitWeak===0,broadWithBroadWeak5:counts.broadBothBroadWeak===5,dual125:counts.dual===125,orderedAxes5:counts.bodyMonthSupportDay===5,unorderedAxes10:counts.bodySupportAny===10,dualAllZero:counts.tripleAny===0,threeAxes625:counts.triple===625,threeAxesAll5:counts.threeAxesAll===5,threeAxesForcedDistinct:triple.filter(x=>x.all).every(x=>new Set([x.bodyAxis,x.supportAxis,x.controllerAxis]).size===3)};
 if(!Object.values(checks).every(Boolean))throw Error(JSON.stringify(checks));
 return {counts,checks,examples:{broad:single.find(x=>x.broadBoth),two:dual.find(x=>x.bodyMonthSupportDay),three:triple.find(x=>x.all)},single,dual};
}
console.log(JSON.stringify(compareStrengthModels(),null,2));
