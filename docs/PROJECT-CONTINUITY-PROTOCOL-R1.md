# 梅花易数连续性入口 R1｜2027-01-01｜R7

## 当前生效
远端 main 唯一事实源。用户已恢复研究。当前专项 R6 未验收，仅显式诊断对照时按[启动卡](CONTEXT-DIAGNOSTIC-R6.md)执行。常规按[R7](CONTEXT-CONTINUITY-R7.md)，覆盖 R5/R6 旧累计停止条款。软件冻结、隐私与证据边界不变。
<!-- MH-ACTIVE-GOVERNANCE-END -->

## 常规恢复
1. 新对话读入口一次，核 main HEAD/tree、相关近期提交、开放 PR 和精确 HEAD 的适用 Actions。运行 `python3 scripts/context-startup-r5.py --head <完整SHA>`，核完整当前任务、开放 P0 原问题、历史与未完包定位。PAGED_REQUIRED 用 --page 顺序取全并核绑定。仅连接器先找精确 HEAD CI 的 R5 单包。同对话只核变化，已有回执核 blob 后复用。
2. 以 state.last_batch.public_audit.next 为当前任务。按引用定向查章程、来源、问题与工作文件。B948 及以前完整NEXT 无损归档，后续以不可改 audit 续链。历史义务不拼回当前任务，完整性检查不算语义复审。缺失、错绑或链损坏停止依赖项，旧 SHA 按[R4](CONTEXT-STARTUP-R4.md)核。变更或冲突时查[R2](PROJECT-CONTINUITY-PROTOCOL-R2.md)、[R5](CONTEXT-INHERITANCE-R5.md)。
3. 单包≤4096 UTF-8 字节，执行端按 ID、字段或页码筛选后量测。禁整 state、P0 整行、宽目录及分页合集。超限缩小或分包，未知列 U。每批、累计新增 16 KiB 或 24 组先检查保存与去重，完成后直接续做；累计量不单独触发收尾。核并发、提交、读回、验证后进入下一 NEXT。纠错只追加。定时与当前执行分开，不重复抢写。

## 常驻约束
按[章程](PROJECT-CHARTER-R1.md)、[G-R1](G-R1.md)及[旧入口](PROJECT-CONTINUITY-PROTOCOL-R1-ARCHIVE-20261214.md)证据隐私条款。区分作品、版本、实物、影像、录文、解释及假说。史实、计算、解释、效验分列。原页实际审读才记当轮图验。私人材料、身份、摘录、图像及具体关联不入公开仓。保留专题和教学复审，区分共同研习与独立复读。跨术数只复用方法和可核文献。零付费，不伪造反馈、不擅自投稿。
实质批次记覆盖、证据、候选、未决、验证及下一动作。[治理日志](CONTEXT-GOVERNANCE-R3-IMPLEMENTATION.md)按需定位，只追加。重发启动语按恢复处理，触限只据用户明报。真实风险先保存目标、进度、阻塞、验证、远端锚与下一动作。不改设置，不循环要求重开。操作预算不代表平台容量。

固定启动语：继续《梅花易数》项目：chinaneedM/meihua-yishu-research，main。按 docs/PROJECT-CONTINUITY-PROTOCOL-R1.md 的远端最新规范恢复并继续推进。
