# 上下文继承 R5｜2026-12-26

用户明确报告上一轮单轮触限，要求优化继承。此版解决仓内可测的历史增长与宽查询问题；平台根因和真实新对话稳定性仍未知。完整工作包及研究边界不变。

## 数据分层与不变量

- 当前事实仍在main的状态和最新public_audit；R5输出是实时派生结果，不是第二份进度文件。`state.next`必须严格等于最新`summary + " " + next`。
- B948旧NEXT全值原字节保存在`docs/history/PROJECT-NEXT-THROUGH-B948.txt`，包括当时活跃前段，**不是仅历史后缀**。恢复B948旧NEXT直接读取该文件，不再拼一次当前前缀。固定源HEAD/tree/state blob、SHA-256、字节及码点均校验，末尾不追加换行。
- `next_history.audit_chain`只追加B948之后每批的audit路径、批号、全文摘要和活跃文本摘要。正文留在原audit；旧引用、旧audit全字节及基线归档不可静默改写。历史纠错另加勘误，不改原证据。批号递增；缺归档、元数据错或删manifest一律拒绝，不降级旧模式。
- 首次迁移深比较只允许`next`、`next_history`和追加工作路径改变；来源、问题、案例及B948审计不变。后续CI比较父提交保护历史链。迁移不声称历史义务均已语义审查；所有旧问题、进展及未决仍可定向取回。

## 最小恢复与查询

先读R1，再运行 `python3 scripts/context-startup-r5.py --head <完整SHA>`。包内含完整当前任务、所有开放P0的ID和原问题、全台账路径/身份校验结果及历史定位。只输出一份JSON；不把MCP的content与structuredContent重复打印。

单包含换行≤4096 UTF-8字节。超限返回PAGED_REQUIRED，显式`--page N`按连续偏移完整重建；不得将清单、缺页或截断当已读。历史文本只用`--history-offset N`取至多512码点；N为Unicode码点偏移。需定位时在数据层搜索具体义务，先返回命中数和偏移，再取相关原段，不把全部历史分页倒入对话。

查询例：`python3 scripts/context-query-r3.py --head <SHA> --kind question --id MH-Q-0001` 默认只回必要字段，不含历次progress。历史须显式`--field progress_B948`；state必须`--field`，未选字段、全集键名或台账无ID查询拒绝。未知ID/字段不回显全集。默认一页；`--page`或`--pages`须明确选择。总输出预算默认4096B，显式提高最多8192B；每页仍≤4096B，先算完整选页输出再发出。预算是工具文本的约束，不是模型上下文窗口估计。

R3/R4保留旧HEAD兼容及专项复核，常规启动由R5在内存复用结构检查后仅输出一个恢复包；不再重复发三份回执。`--verify`/`--validate`只在内存验证全表/全页并返回摘要，不能当人已阅读全文。

## 新批次与验收

写好新audit与`last_batch`后执行 `python3 scripts/context_history.py --refresh`，更新当前NEXT并追加一次引用；不得再写“新前段+完整旧NEXT”。提交后执行R5及 `python3 scripts/context-startup-r5.py --head <SHA> --check-transition`。首次迁移和后续批次分开提交，以便验证研究台账在治理提交中未变。

CI运行继承反例、查询反例、输出/分页边界、R1归档保护、R3/R4检查及原有结构检查。新对话自然观察另记，不能用CI PASS替代稳定性观察。回退应整体恢复迁移前状态/脚本/入口，并保留追加日志及所有新研究audit；不只删manifest，避免遗失迁移后历史。

已知未覆盖：自动注入的项目记忆、平台内部压缩、工具底层包装等不由仓库控制；本轮两次宽输出/截断记录为执行缺陷。读取工具目录也须精确名称筛选，只打印所需schema，避免发现工具时另造大输出。
