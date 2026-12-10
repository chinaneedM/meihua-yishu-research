/** Conditional numeric plans; no inferred calendar or classification. */
const profiles={
  "datetime": {
    "fields": [
      {
        "name": "year",
        "min": 1,
        "max": 12
      },
      {
        "name": "month",
        "min": 1,
        "max": 12
      },
      {
        "name": "day",
        "min": 1,
        "max": 30
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0005"
  },
  "object_count": {
    "fields": [
      {
        "name": "count",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "raw",
      "reduced"
    ],
    "rule": "MH-R-0007"
  },
  "single_sound": {
    "fields": [
      {
        "name": "count",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "raw",
      "reduced"
    ],
    "rule": "MH-R-0007"
  },
  "two_sound_groups": {
    "fields": [
      {
        "name": "first",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "second",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "raw",
      "reduced"
    ],
    "rule": "MH-R-0006"
  },
  "stroke_groups": {
    "fields": [
      {
        "name": "upper_strokes",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "lower_strokes",
        "min": 1,
        "max": 9007199254740991
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0009"
  },
  "tone_groups": {
    "fields": [
      {
        "name": "upper_sum",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "lower_sum",
        "min": 1,
        "max": 9007199254740991
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0008"
  },
  "character_count": {
    "fields": [
      {
        "name": "count",
        "min": 11,
        "max": 100
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0008"
  },
  "zhang_chi": {
    "fields": [
      {
        "name": "zhang",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "chi",
        "min": 1,
        "max": 9007199254740991
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0010"
  },
  "chi_cun": {
    "fields": [
      {
        "name": "chi",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "cun",
        "min": 1,
        "max": 9007199254740991
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "with_hour",
      "without_hour"
    ],
    "rule": "MH-R-0010"
  },
  "object_direction_hour": {
    "fields": [
      {
        "name": "object_trigram",
        "min": 1,
        "max": 8
      },
      {
        "name": "direction_trigram",
        "min": 1,
        "max": 8
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0011"
  },
  "datetime_name": {
    "fields": [
      {
        "name": "year",
        "min": 1,
        "max": 12
      },
      {
        "name": "month",
        "min": 1,
        "max": 12
      },
      {
        "name": "day",
        "min": 1,
        "max": 30
      },
      {
        "name": "hour",
        "min": 1,
        "max": 12
      },
      {
        "name": "feature",
        "min": 1,
        "max": 9007199254740991
      }
    ],
    "choices": [
      "fixed"
    ],
    "rule": "MH-R-0012"
  }
};
export function planNumeric(req){
 const keys=["method","input","methodPolicy","residuePolicy","mutualPolicy","rolePolicy"];
 if(!req||typeof req!=="object"||Array.isArray(req)||Object.keys(req).length!==keys.length||!keys.every(k=>Object.hasOwn(req,k)))throw Error("REQUEST_FIELDS");
 const {method,input,methodPolicy,residuePolicy,mutualPolicy,rolePolicy}=req;
 if(typeof method!=="string"||!Object.hasOwn(profiles,method))throw Error("UNKNOWN_METHOD");
 const p=profiles[method];
 if(!Array.isArray(input)||input.length!==p.fields.length||p.fields.some((f,i)=>!Number.isSafeInteger(input[i])||input[i]<f.min||input[i]>f.max))throw Error("INPUT_DOMAIN");
 if(!["six","unresolved"].includes(residuePolicy))throw Error("RESIDUE_POLICY");
 if(!["ordinary","changed_if_pure","compare"].includes(mutualPolicy))throw Error("MUTUAL_POLICY");
 if(!["standard","none"].includes(rolePolicy))throw Error("ROLE_POLICY");
 if(!p.choices.includes(methodPolicy)&&!(methodPolicy==="compare"&&p.choices.length>1))throw Error("METHOD_POLICY");
 const r8=n=>n%8||8;
 const sum=(...xs)=>{const n=xs.reduce((a,b)=>a+BigInt(b),0n);if(n>BigInt(Number.MAX_SAFE_INTEGER))throw Error("SUM_OVERFLOW");return Number(n)};
 const candidates=(methodPolicy==="compare"?p.choices:[methodPolicy]).map(policy=>{
  const [x,y,z,t,f]=input;let u,l,m;
  switch(method){
   case "datetime":case "datetime_name":u=sum(x,y,z,method==="datetime_name"?f:0);l=m=sum(u,t);break;
   case "object_count":u=x;l=y;m=sum(policy==="raw"?x:r8(x),y);break;
   case "single_sound":u=x;l=sum(x,y);m=sum(policy==="raw"?x:r8(x),y);break;
   case "two_sound_groups":u=x;l=y;m=sum(policy==="raw"?x:r8(x),policy==="raw"?y:r8(y),z);break;
   case "stroke_groups":case "tone_groups":case "zhang_chi":u=x;l=y;m=sum(x,y);break;
   case "character_count":u=Math.floor(x/2);l=x-u;m=x;break;
   case "chi_cun":u=x;l=y;m=sum(x,y,policy==="with_hour"?z:0);break;
   case "object_direction_hour":u=x;l=y;m=sum(x,y,z);break;
   default:throw Error("INTERNAL_METHOD");
  }
  const moving=m%6||(residuePolicy==="six"?6:null);
  return {policy,totals:{upper:u,lower:l,moving:m},remainders:{upper:u%8,lower:l%8,moving:m%6},upper:r8(u),lower:r8(l),moving,status:moving===null?"unresolved_moving":"conditional_reference"};
 });
 return {version:"numeric-r0.3.0",method,input:[...input],normalizedInput:Object.fromEntries(p.fields.map((f,i)=>[f.name,input[i]])),policies:{methodPolicy,residuePolicy,mutualPolicy,rolePolicy},status:methodPolicy==="compare"?"comparison":candidates[0].status,candidates,provenance:{ruleIds:[p.rule,"MH-R-0003"],contract:"docs/CASTING-INPUT-VALIDATION-AND-CORE-GATE-B053.json",evidenceStatus:"conditional_candidate"},limitations:["NO_CALENDAR_CONVERSION","NO_AUTOMATIC_CLASSIFICATION","NO_PREDICTION"]};
}

/** Return a detached copy of the supported numerical method contracts. */
export function getNumericProfiles(){return JSON.parse(JSON.stringify(profiles));}
