# B855｜真生真克局部次序的不可辨识性

B855基线fa466066956271e522fbdd018b170d3788e9a63f/tree8e66235c54dfc50ed50e5e27ae3eb8f1c51c0d46，双CI51297528569/51297528551 success、job158463933946实读R3/R4 PASS，NEXT2060401字节、活跃前缀历史边界及四P0核对。定向核B263/B292/B122/B655/B659，旧七组真生克及阶段矩阵不重计。实际web重读维基卷二L551/567–593、卷三L218–236及舒淡L113–125，外应形色、真火轻重、瓦不能生、柴薪与未伐木迟速，与卷二多用相制、旺衰、向背分层；并无/并也、众字旧异文不裁。新条件反证：即使假设同一端点、同一阶段并人为采用加减标量，给定强火>微火>形色弱信号>0、有效土生>瓦生=0的示意约束，三组数值赋值均合局部顺序，却可使土生与灯火克的净符号相反；三微火与一强火的强弱顺序亦可逆转。形色非深忌不等物理克力，正残余仅示意不规定古法；强度、资格、迟速各轴不互推，数量多不必然抵消单一强信号。模型是不可识别性反例，非分数算法、权重、占验或实际物理机制；原书内外局部断语另保留，不以加法否定之。7项实际JS检查通过。复核2旧来源、更新Q0024/Q0038/Q0067，无新来源、原页、案例、规则或软件变化；未逐项语义复读历史，未独立拉取整树。

## 条件反例

{
  "scope": "仅以同端点同阶段为额外假设，构造满足局部轻重顺序的标量反例；并不声称原典支持加法或形色实际克力。",
  "constraints": [
    "majorFire > lamp > symbolicFire > 0",
    "support > tile = 0"
  ],
  "models": [
    {
      "id": "A",
      "support": 3,
      "tile": 0,
      "majorFire": 5,
      "lamp": 1,
      "symbolicFire": 0.25
    },
    {
      "id": "B",
      "support": 1,
      "tile": 0,
      "majorFire": 6,
      "lamp": 2,
      "symbolicFire": 0.25
    },
    {
      "id": "C",
      "support": 1,
      "tile": 0,
      "majorFire": 4,
      "lamp": 2,
      "symbolicFire": 0.25
    }
  ],
  "rows": [
    {
      "id": "soil_lamp",
      "label": "土象有效生体与微细真火克体",
      "values": [
        {
          "model": "A",
          "net": 2,
          "sign": "positive"
        },
        {
          "model": "B",
          "net": -1,
          "sign": "negative"
        },
        {
          "model": "C",
          "net": -1,
          "sign": "negative"
        }
      ]
    },
    {
      "id": "soil_major",
      "label": "有效生体与强火克体",
      "values": [
        {
          "model": "A",
          "net": -2,
          "sign": "negative"
        },
        {
          "model": "B",
          "net": -5,
          "sign": "negative"
        },
        {
          "model": "C",
          "net": -3,
          "sign": "negative"
        }
      ]
    },
    {
      "id": "three_lamps_major",
      "label": "三项微火总量与单项强火的比较",
      "values": [
        {
          "model": "A",
          "net": -2,
          "sign": "negative"
        },
        {
          "model": "B",
          "net": 0,
          "sign": "zero"
        },
        {
          "model": "C",
          "net": 2,
          "sign": "positive"
        }
      ]
    }
  ],
  "checks": [
    true,
    true,
    true,
    true,
    true,
    true,
    true
  ]
}

## NEXT
B856定向核卷二《体用》彼灭其吉/稍解其穷（文明旧稍解其凶）与三宅制金例，尤其田宅离火无气仍制金、王宅离火泄体又制克体，比较制约者同时作用于体与其他用卦的双重角色、不同事件端点及时间资格；查B133/B263/B326/B383/B655等避免重计，只有新增可区分解释的条件证据或独立原页才推进，不引入统一评分。静占年轴及B851–854、926/978/918、四P0、完整历史未决、私人主线及软件冻结保留。
