# B1482｜活动任务与替代见证入口分流登记 R1

日期：2027-01-03。B1482仍为PARTIAL；last_completed_batch=B1481。

## 一、当前NEXT的主任务

当前state.next明确要求先完成韩国学中央研究院藏书阁PC9C-2（MH-S-3201）官方图像访问恢复。该对象目录著录为《家傳邵康節先生心易卦數》，馆藏号PC9C-2、微卷号MF16-1367，图像范围JE_A_C9C^2_001_000011至JE_A_C9C^2_001_000642。官方目录页：
https://jsg.aks.ac.kr/dir/view?dataId=ARC_kh2_je_a_vsu_C9C%5E2_000
官方PDF候选：
https://jsg.aks.ac.kr/data/serviceFiles/pdf/PC9C-2_001.pdf
官方目录明确将其标记为数字档案MF-PDF，并提供001册入口；目录页还列出图像咨询电话031-730-8874、8876。原页图像字节仍未取得，不能升级正文见证。

主任务工作说明：
docs/research/B1482-PC9C-2-OFFICIAL-IMAGE-ACCESS-R2.md

## 二、并行替代见证

龙谷大学1645年丰兴堂本为已发现的公开数字影像替代研究对象，馆方记录页：
https://da.library.ryukoku.ac.jp/page/190536
查看页：
https://da.library.ryukoku.ac.jp/view/190536/1
IIIF manifest：
https://da.library.ryukoku.ac.jp/iiif/190536/1/manifest.json
既有工作记录：
docs/research/B1482-RYUKOKU-1645-IIIF-ALTERNATE-ACCESS-R1.md

该路径只作并行替代候选，不替代state.next指定的PC9C-2主任务；45 cut是数字帧数，不等于物理叶数。未读取manifest/原图字节及逐张目验前，不增加页覆盖、物理见证或谱系计数。

## 三、执行顺序

1. 优先通过馆方电话/官方阅览器合法取得PC9C-2原页或MF-PDF；如需本人签署同意书，交由用户本人处理。
2. 若PC9C-2路径在馆方层面确认不可取得，记录具体障碍，再转入龙谷1645年本IIIF公开图像路径。
3. 任一对象取得图像字节后，分别记录来源URL、图像ID、文件哈希、页数/帧数、物理叶次和印页映射；不得混用两个对象的页码。
4. 主任务与替代候选始终分开计数，不凭目录相似、共同序文或刊年推定直接承袭或独立谱系。

## 四、证据边界

截至本记录，新增原页图像字节、原页覆盖、外交式转录、校勘、物理见证和独立文本谱系均为0；B1482继续PARTIAL。四个P0问题仍开放，生产软件冻结。
