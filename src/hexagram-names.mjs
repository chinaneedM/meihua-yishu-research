/** Received Zhouyi order; lower-row / upper-column. Display names normalized to simplified Chinese. */
const ORDER_BY_LOWER_UPPER=[[1,43,14,34,9,5,26,11],[10,58,38,54,61,60,41,19],[13,49,30,55,37,63,22,36],[25,17,21,51,42,3,27,24],[44,28,50,32,57,48,18,46],[6,47,64,40,59,29,4,7],[33,31,56,62,53,39,52,15],[12,45,35,16,20,8,23,2]];
const SHORT_NAMES=["乾","坤","屯","蒙","需","讼","师","比","小畜","履","泰","否","同人","大有","谦","豫","随","蛊","临","观","噬嗑","贲","剥","复","无妄","大畜","颐","大过","坎","离","咸","恒","遁","大壮","晋","明夷","家人","睽","蹇","解","损","益","夬","姤","萃","升","困","井","革","鼎","震","艮","渐","归妹","丰","旅","巽","兑","涣","节","中孚","小过","既济","未济"];
const NATURAL=["天","泽","火","雷","风","水","山","地"];
export function lookupHexagram(upper,lower){
 if(![upper,lower].every(n=>Number.isInteger(n)&&n>=1&&n<=8))throw new RangeError("HEXAGRAM_DOMAIN");
 const kingWenOrder=ORDER_BY_LOWER_UPPER[lower-1][upper-1], shortName=SHORT_NAMES[kingWenOrder-1];
 const fullName=upper===lower?shortName+"为"+NATURAL[upper-1]:NATURAL[upper-1]+NATURAL[lower-1]+shortName;
 return {kingWenOrder,shortName,fullName,symbol:String.fromCodePoint(0x4dc0+kingWenOrder-1)};
}
