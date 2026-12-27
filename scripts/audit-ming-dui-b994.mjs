// A comparison of positions, without mapping the Ming labels to calendar dates.
import { readFileSync } from 'node:fs'

function compare(eight) {
  const terms = '立春 春分 立夏 夏至 立秋 秋分 立冬 冬至'.split(' ')
  const pairs = ['季秋', '冬', '季冬', '春', '季春', '夏', '季夏', '秋']
    .map((name, i) => [name, '废休死囚没胎相旺'[i]])
  const order = '艮震巽离坤兑乾坎'
  if (eight.length !== 8) throw Error('Missing terms')
  eight.forEach(({ term, states }, i) => {
    if (term !== terms[i]) throw Error('Term order')
    for (let j = 0; j < 8; j++) {
      if (states[order[(i + j) % 8]] !== '王相胎没死囚废休'[j]) throw Error(term)
    }
  })
  const ming = pairs.slice(2).concat(pairs.slice(0, 2)).map(x => x[1]).join('').replace('旺', '王')
  const extract = name => eight.map(x => x.states[name]).join('')
  const wuxing = extract('兑')
  // Only the first three named positions are explicit. The rest are a model.
  const keio = terms.map((_, i) => '王相胎没死囚休废'[(order.indexOf('兑') - i + 8) % 8]).join('')
  const qian = extract('乾')
  if ([...wuxing].some((s, i) => s === qian[i])) throw Error('Unexpected same state')
  const shifts = {}
  for (const [key, seq, expected] of [['wuxing', wuxing, 4], ['keio_model', keio, 6]]) {
    const all = [1, -1].flatMap(dir => terms.map((_, start) => {
      const matches = terms.filter((t, i) => seq[(start + dir * i + 8) % 8] === ming[i]).length
      return [dir, start, matches]
    }))
    const best = Math.max(...all.map(row => row[2]))
    if (best !== expected || best !== all[0][2]) throw Error(key)
    const unmatched = terms.filter((t, i) => seq[i] !== ming[i])
    shifts[key] = { unmatched, best, all_orders: all }
  }
  return { ming_pairs: pairs, assumed_axis: terms, normalized_ming: ming,
    wuxing, keio_model: keio, wuxing_qian: qian, shifts }
}

const path = new URL('../docs/EIGHT-SEASONS-AND-EARTH-BOUNDARY-B254.json', import.meta.url)
console.log(JSON.stringify(compare(JSON.parse(readFileSync(path, 'utf8')).formal.eight), null, 2))
