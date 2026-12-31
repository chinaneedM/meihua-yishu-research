# B1190 PARTIAL｜继承完整性修复与下一动作（2026-12-31）
本轮只做治理修复，不计新考据。正式批次仍B1189，当前B1190未完，四P0开放，软件冻结。
## 实际失败
main 74f2de178ad23e97106e82807c18714ad2b579ab，tree f7d3016f10fa4c5b73436d308e459b5ddd151dc4；12项适用CI中11 success、1 failure。Exact-head context recovery run 52905105080/job 163788937499 的 Verify lossless NEXT migration and bounded inheritance guards 失败：ValueError: prior checkpoint note altered（scripts/context_checkpoint.py:68）。无该次完整R5 startup receipt，不按失败HEAD冒称恢复通过。
原因：前轮在同一阶段稿路径追加文字，而guard要求旧路径blob身份保持不变，不是只要求前缀相同。实际核对旧稿2860码点（JS UTF-16长度2860）、续写稿4731（JS UTF-16长度4731），旧文本为续写稿完整前缀；不代表旧blob在原路径未改。
## 保全策略
- 原通过HEAD 027261c691b7dbe0554ac2f7a0682cdae57a80c8 的 docs/research/B1190-SONG-ECLIPSE-AND-CLEPSYDRA-ERROR-PARTIAL.md blob d9ffb76b6d7608f9558c8e629ea0f80ac9551e29，原字节不经重编码，直接以该blob另建 docs/research/B1190-SONG-ECLIPSE-AND-CLEPSYDRA-ERROR-PARTIAL-ORIGINAL-027261c6.md。旧SHA仍可查。
- 失败HEAD 74f2de178ad23e97106e82807c18714ad2b579ab 的续写稿 docs/research/B1190-SONG-ECLIPSE-AND-CLEPSYDRA-ERROR-PARTIAL.md blob 6921cf0d745115519e08caeb4bde63bbe76af4d1 原位保持，不覆盖、不删改；它含先前证据与新增校记、图页线索、访问限制。原路径的历史失败不可由新提交 retroactively 消除。
- 当前指针切换至本独立阶段稿新路径。旧稿与失败稿的历史身份都可按上述commit/blob查证。只快进main，不改写历史，不放宽guard，不修改研究账本、正式NEXT或生产软件。
- 以后每次PARTIAL新增取证或保全使用新的唯一note路径，先验证前一note原路径blob不变，再原子提交新note及pointer；正式完成可移除pointer但不得修改或删除旧note。此规则执行现有guard，并非新增门禁。验收新HEAD须精确恢复CI通过；旧失败记录继续保留。
## 研究续接（来自既有阶段稿，非本轮新增核证）
B1190沿Q0065/0064：先读取《续资治通鉴长编》卷173校记[26]和其明示底本；《宋朝事实》卷十四1936商务印书馆第二册目标候选零基101–104，另CADAL06049349四库影像；仅合法可达时核实际原页，访问不成按录文分级保存。既有阶段稿中的网址、异文、图页和研究边界见 docs/research/B1190-SONG-ECLIPSE-AND-CLEPSYDRA-ERROR-PARTIAL.md 的“2026-12-31 续接增量”及原始段落，不把本轮治理修复当新图证。尚须核精确来源去重与Q0064相关记录；同一月食奏议的转录不是第二次观测。若无新增时基区分力，有界关闭此审计并转Q0001早期见证底本定位；不得以官测记录确定梅花唯一时基。未获得新独立锚点，不扩展星历拟合。
