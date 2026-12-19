# B598｜六十四卦循环的五维商空间与开放猜想

B598响应开放猜想研究深化，在原NEXT之前作有界独立研究支线，随后回归早期底本与史源。精确HEAD 2e7fdd7d6664c98090eea9ac7826b5db4fdaea20、tree 65ebe2d2621ee0150f0ed7e800806c482a3f4373，双CI50292200092/50292200026 success，恢复job155124895601实际PASS，8绑定与1287完整树项匹配，1267路径无缺，1476来源、81开放、四P0、PR0。读取R1/R2、章程、G-R1、B563相关内容；历史NEXT全量程序保留未逐历史项人工复审。外部公开视频截图及转写只作问题线索，不复制图像、长转写或私人来源定位；未取得原视频链接和完整算法，不给未经核实的作者/历史归属。新增MH-S-1477，识典三易备遗卷八turn515985view0 L15–16确载错综配对一致十六卦（八反转不动、八反转等于取反）及其余四十八卦；CTP直开turn515985view1失败，检索摘要不计新录文。独立Python穷举：六位阴爻1阳爻0、从上爻起低位，先天方图编号x+1；固定掩码M=[0,1,3,7,15,31,63,62,60,56,48,32]。所有64个起点12阶段各不重复，6步取反，12步回归；32个不同无序集合。乾离震兑编号1/19/28/10四组各12互斥，余16；逐起点展开的5×5计数矩阵见审计（前四行和144，末行192），不是不可达的任意路径。更进一步定义相邻爻异同d(x)=(x XOR (x>>1)) AND 31，其核为{0,63}、满射至五位空间，M映至0及5个单位向量；每个12卦集合恰为五维二元超立方体半径1闭邻域的原像，所有64个起点逐一等价核验。互斥等价中心汉明距离>=3；枚举含零中心的15种四球配置，五球配置0，由平移双计数得到全部120种四球最大配置（无序、中心按错卦等同）；并非只有传统选取。比较全部120种余集与古籍配对一致16卦，交集大小0/4/8/16分别出现30/64/24/2次；视频选取交集8并非普遍不变量。余16在该选取下由独立奇偶约束掩码27和45（奇、偶）刻画，第三约束54为其异或；不推导五行。前次讨论中离宫末项履应为旅（51），兑宫编号15为损、并无归妹；实际顺序见审计；先前无可核执行记录的穷举/外证声明不追认，以上为当轮真实复算。B597原轮无可见web执行记录；本轮重获MH-S-1472/1473 turn515985view2 L119–124及turn515985view3 L118–126，小说不仅先获消息还主动令知县放人，故事内结果可由占者行动造成；其余3源及B596补验未重新核，不倒填旧回执。新建Q0082空间/编码、Q0083多尺度时序与效验、Q0084声律及自然机制；均P1、开放，保留竞争解释和反证条件，不改任何排盘断法、软件、私人资料或他仓。古籍原叶0，物理实测0，独立预测案例0。

[结构化审计与复算代码](../HEXAGRAM-CYCLE-QUOTIENT-AND-CREATIVE-HYPOTHESES-B598.json)

## 复算方法

对于六位爻码，相邻位异或在整体阴阳反转下不变。前缀掩码的商仅为零或一个单位向量，所以互斥循环等价于五位中心的最小汉明距离至少3。固定零中心枚举，其余中心距离零至少3，再检查两两距离；任意配置可平移到含零，故不存在5组互斥配置。四组配置总数为32×15÷4=120。以下是当轮实际Python枚举的可复算版本，非生产软件。

```python
from itertools import combinations
from collections import Counter
M=[0,1,3,7,15,31,63,62,60,56,48,32]
C=lambda x:{x^m for m in M}
D=lambda x:(x^(x>>1))&31
distance=lambda a,b:(a^b).bit_count()
A={x for x in range(64) if int(f'{x:06b}'[::-1],2) in (x,x^63)}
G=[C(x) for x in [0,18,27,9]]
G.append(set(range(64))-set.union(*G))
assert all(C(x)=={y for y in range(64) if distance(D(x),D(y))<=1} for x in range(64))
assert len({frozenset(C(x)) for x in range(64)})==32
assert [len(g) for g in G]==[12,12,12,12,16]
cand=[x for x in range(1,32) if distance(x,0)>=3]
P=[(0,)+b for b in combinations(cand,3) if all(distance(i,j)>=3 for i,j in combinations(b,2))]
assert len(P)==15
assert not any(all(distance(i,j)>=3 for i,j in combinations(b,2)) for b in combinations(cand,4))
packs={tuple(sorted(t^b for b in p)) for p in P for t in range(32)}
assert len(packs)==120
hist=Counter(len(A & {x for x in range(64) if all(distance(D(x),y)>1 for y in p)}) for p in packs)
assert hist=={0:30,4:64,8:24,16:2}
assert G[-1]=={x for x in range(64) if (x&27).bit_count()%2==1 and (x&45).bit_count()%2==0}
print([[sum((x^m) in b for x in a for m in M) for b in G] for a in G])
print(hist)
```

## NEXT
B599回归B597原NEXT：优先P0 Q0001新底本馆目或实际原叶，或Q0002独立明代史料；开放猜想Q0082–0084作为并行支线，有新证据或独立推导时推进，不无限延伸；保留全部四P0、文学证据勘误、潘疏、郑仰田、1849时基、G-R1及软件冻结。
