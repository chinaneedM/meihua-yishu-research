// B1139, research-only synthetic probes; does not implement casting or historical interpretation.
function dot(a,b){return a[0]*b[0]+a[1]*b[1];}
function add(a,b){return a.map((v,i)=>v+b[i]);}
function sub(a,b){return a.map((v,i)=>v-b[i]);}
function scale(a,t){return a.map(v=>v*t);}
function probe(f){const r=f.observer&&f.object?sub(f.object,f.observer):null;const w=f.observer_v&&f.object_v?sub(f.object_v,f.observer_v):null;const d=r?dot(r,r):null;const a=r&&w?dot(r,w):null;const w2=w?dot(w,w):null;const h=f.dt;const end=r&&w&&h>0?add(r,scale(w,h)):null;const min=a!==null&&w2>0?-a/w2:null;return {r,w,radial:d===0||a===null?null:Math.sign(a),end_delta:end?dot(end,end)-d:null,net:end?Math.sign(dot(end,end)-d):null,interior_minimum:min!==null&&min>0&&min<h,coincident_start:d===0};}
function interval(before,after){if(!before||!after)return null;if(before[0]<0||after[0]<0||before[0]>before[1]||after[0]>after[1])throw Error("invalid distance interval");if(after[1]<before[0])return -1;if(after[0]>before[1])return 1;if(before[0]===before[1]&&after[0]===after[1]&&before[0]===after[0])return 0;return null;}
function runChecks(fixtures,intervals){let count=0;function check(b,msg){if(!b)throw Error(msg);count++;}
const outputs=fixtures.map(f=>{const p=probe(f);check(JSON.stringify([p.radial,p.net,p.interior_minimum])===JSON.stringify(f.expect),f.id);
if(p.end_delta!==null){check(p.end_delta===2*f.dt*dot(p.r,p.w)+f.dt*f.dt*dot(p.w,p.w),f.id+" expansion");const shift=[17,-9],vshift=[3,7];const alt=probe({...f,observer:add(f.observer,shift),object:add(f.object,shift),observer_v:add(f.observer_v,vshift),object_v:add(f.object_v,vshift)});check(JSON.stringify(p)===JSON.stringify(alt),f.id+" translation");const rot=v=>[-v[1],v[0]];const rotated=probe({...f,observer:rot(f.observer),object:rot(f.object),observer_v:rot(f.observer_v),object_v:rot(f.object_v)});check(p.radial===rotated.radial&&p.end_delta===rotated.end_delta&&p.interior_minimum===rotated.interior_minimum,f.id+" rotation");}return {...f,observed:p};});
for(const i of intervals)check(interval(i.before,i.after)===i.expect,i.id);
let invalid=false;try{interval([2,1],[0,1]);}catch{invalid=true;}check(invalid,"reversed bound invalid");
check(outputs[0].observed.radial!==outputs[1].observed.radial,"same bearing and static object different relative approach");
check(outputs[2].observed.radial!==outputs[3].observed.radial,"same object velocity different observer");
check(outputs[6].observed.net===outputs[11].observed.net&&outputs[6].observed.interior_minimum&&outputs[11].observed.interior_minimum,"equal endpoints do not show path");
return {count,outputs};}
const fixtures = [
  {
    "id": "F01",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      1,
      0
    ],
    "object_v": [
      0,
      0
    ],
    "dt": 1,
    "expect": [
      -1,
      -1,
      false
    ],
    "meaning": "静物、观察者接近"
  },
  {
    "id": "F02",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      -1,
      0
    ],
    "object_v": [
      0,
      0
    ],
    "dt": 1,
    "expect": [
      1,
      1,
      false
    ],
    "meaning": "同一位置、静物，观察者远离"
  },
  {
    "id": "F03",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      2,
      0
    ],
    "object_v": [
      1,
      0
    ],
    "dt": 1,
    "expect": [
      -1,
      -1,
      false
    ],
    "meaning": "同向东行，观察者追近"
  },
  {
    "id": "F04",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      1,
      0
    ],
    "dt": 1,
    "expect": [
      1,
      1,
      false
    ],
    "meaning": "同一物体速度，观察者静止"
  },
  {
    "id": "F05",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      0,
      1
    ],
    "dt": 1,
    "expect": [
      0,
      1,
      false
    ],
    "meaning": "瞬时切向，随后距离增加"
  },
  {
    "id": "F06",
    "observer": [
      0,
      0
    ],
    "object": [
      2,
      0
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      -3,
      0
    ],
    "dt": 1,
    "expect": [
      -1,
      -1,
      true
    ],
    "meaning": "越过原点，净距缩短但途中先近后远"
  },
  {
    "id": "F07",
    "observer": [
      0,
      0
    ],
    "object": [
      1,
      0
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      -2,
      0
    ],
    "dt": 1,
    "expect": [
      -1,
      0,
      true
    ],
    "meaning": "越过原点，端点等距而非静止"
  },
  {
    "id": "F08",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": [
      1,
      2
    ],
    "object_v": [
      1,
      2
    ],
    "dt": 1,
    "expect": [
      0,
      0,
      false
    ],
    "meaning": "共同平移，相对静止但地理运动"
  },
  {
    "id": "F09",
    "observer": [
      0,
      0
    ],
    "object": [
      0,
      0
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      1,
      0
    ],
    "dt": 1,
    "expect": [
      null,
      1,
      false
    ],
    "meaning": "初始共点，方位和径向方向未定义"
  },
  {
    "id": "F10",
    "observer": [
      0,
      0
    ],
    "object": [
      5,
      0
    ],
    "observer_v": null,
    "object_v": null,
    "dt": 1,
    "expect": [
      null,
      null,
      false
    ],
    "meaning": "单帧方位不能判断接近"
  },
  {
    "id": "F11",
    "observer": null,
    "object": [
      5,
      0
    ],
    "observer_v": null,
    "object_v": [
      1,
      0
    ],
    "dt": 1,
    "expect": [
      null,
      null,
      false
    ],
    "meaning": "原点缺失，不能生成相对运动"
  },
  {
    "id": "F12",
    "observer": [
      0,
      0
    ],
    "object": [
      2,
      1
    ],
    "observer_v": [
      0,
      0
    ],
    "object_v": [
      -4,
      0
    ],
    "dt": 1,
    "expect": [
      -1,
      0,
      true
    ],
    "meaning": "未过原点，仍先近后远并端点等距"
  }
];
const intervals = [
  {
    "id": "I01",
    "before": [
      4,
      5
    ],
    "after": [
      1,
      2
    ],
    "expect": -1
  },
  {
    "id": "I02",
    "before": [
      1,
      2
    ],
    "after": [
      4,
      5
    ],
    "expect": 1
  },
  {
    "id": "I03",
    "before": [
      2,
      4
    ],
    "after": [
      3,
      5
    ],
    "expect": null
  },
  {
    "id": "I04",
    "before": [
      2,
      4
    ],
    "after": [
      4,
      6
    ],
    "expect": null
  },
  {
    "id": "I05",
    "before": [
      3,
      3
    ],
    "after": [
      3,
      3
    ],
    "expect": 0
  },
  {
    "id": "I06",
    "before": null,
    "after": [
      1,
      2
    ],
    "expect": null
  },
  {
    "id": "I07",
    "before": [
      1,
      3
    ],
    "after": [
      2,
      2
    ],
    "expect": null
  }
];
const result=runChecks(fixtures,intervals);
console.log(JSON.stringify({batch:'B1139',checks:result.count,fixtures:result.outputs.length,intervals:intervals.length,result:'PASS'}));
