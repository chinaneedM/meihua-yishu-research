/** Standalone research arithmetic; no historical policy or prediction adoption. */
function calculate(){
 const rad=Math.PI/180,phi=35+36/3600,h=-(7+21/60+41/3600);
 const round=x=>Math.round(x*1e6)/1e6;
 const ha=(d,a)=>Math.acos((Math.sin(a*rad)-Math.sin(phi*rad)*Math.sin(d*rad))/(Math.cos(phi*rad)*Math.cos(d*rad)))/rad*4;
 const rows=[-23.5,0,23.5].map(d=>{
  const H0=ha(d,0),H=ha(d,h),dawn=720-H,dusk=720+H,day=2*H/6,night=(1440-2*H)/6;
  if(Math.abs(6*(day+night)-1440)>1e-8)throw Error("DAY_LENGTH");
  return {declination_deg:d,fixed36_dawn_min:round(720-H0-36),angle_dawn_min:round(dawn),angle_dusk_min:round(dusk),day_interval_min:round(day),night_interval_min:round(night),twilight_min:round(H-H0),dusk_plus_six_tenths_night_interval_min:round(dusk+0.6*night),dusk_minus_18h_min:round(dusk-1080)};
 });
 const cases=[["Jan_old_label",9,12,3,7],["Jan_civil_held_year_index",9,1,1,7],["Jan_civil_shifted_year_index",10,1,1,7],["Feb_old_label",10,1,4,7],["Feb_civil_label",10,2,1,7]].map(([label,y,m,d,t])=>{const u=y+m+d,l=u+t;return {label,input:[y,m,d,t],sums:[u,l,l],positive_residues:[(u-1)%8+1,(l-1)%8+1,(l-1)%6+1]};});
 const expectedRows=[[394.929668,390.800957,1049.199043,109.733014,130.266986,40.128712,1127.359235,-30.800957],[324,324.000187,1115.999813,131.999938,108.000062,35.999813,1180.79985,35.999813],[253.070332,246.522567,1193.477433,157.825811,82.174189,42.547765,1242.781946,113.477433]];
 for(let i=0;i<3;i++)for(let j=0;j<8;j++)if(Math.abs(Object.values(rows[i])[j+1]-expectedRows[i][j])>0.000002)throw Error("PYTHON_CROSSCHECK");
 if(JSON.stringify(cases.map(x=>x.positive_residues))!==JSON.stringify([[8,7,1],[3,2,6],[4,3,1],[7,6,4],[5,4,2]]))throw Error("RESIDUES");
 return {phi_deg:phi,twilight_altitude_deg:h,rows,cases,checks:"PASS"};
}
console.log(JSON.stringify(calculate(),null,2));
