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

操作补充（B950）：文本预算也适用于临时Python、shell及子任务回传；需要路径数量或结构时只输出计数、明确指定的路径或字段类型，不能绕过入口打印累积的`current_work_files`。图像不受UTF-8文本预算保护，细部图逐张读取；大图显示被丢弃或合并输出截断时，只记录尝试，改用可辨识的局部或预览，成功显示后才记为实际审读。不以调低工具输出上限后的截断内容冒充完整读取。

## 未完成工作包定位（B952补充）

可选 `docs/CURRENT-WORK-PACKAGE-CHECKPOINT-R1.json` 只指向一份已保存的阶段稿：固定最后完成批次、当前NEXT目标批号、PARTIAL状态、受限路径及精确Git blob。R5在同HEAD树上检查定位与内容身份，只回传小型 `partial_checkpoint`，不加载阶段稿全文，不另立完成事实源，不改state.next及audit链。指针≤1024B，未知字段、重复键、缺稿、blob不符、越界路径、过期批号或错误完成状态拒绝。若同一最后完成批次继续存在，旧指针不得静默删除；替换指针仍须保留旧阶段稿。正式完成或更换批次时须删除或合法更新指针，旧稿保留。无指针的旧HEAD保持原输出。初次阶段稿遗漏入口、补充动作与局限见B952研究记录。此检查仅覆盖仓内可控定位，不代表平台上下文稳定。

## 连接器回传门禁（2026-12-30，B1148基线）

用户明确报告连续多轮单次聊天触发上下文限制；次数及平台容量未知。本轮另实见一次宽提取回显累积字段名导致工具截断，属于执行缺陷。R5数据层通过不等于对话稳定。

- 无本地运行条件时，先固定main完整SHA，核同SHA的push恢复检查成功；从recovery作业日志只提取唯一匹配的MH-R5-STARTUP-V1对象，核head、tree、result及必要身份，完整回传当前任务、开放P0、历史和未完包定位；PAGED_REQUIRED须按R5连续取全页。不能取完整回执则明确阻塞，不默认回读全state、问题表或来源表。CI日志内的R4等其他回执不重复回传；本地未执行须明示。
- 数据层允许为核证、更新而内部解析大JSON；模型可见返回必须先显式选择当前所需字段/ID/路径、组装一次JSON、测量实际UTF-8字节再输出。禁止打印完整键名、路径列表、行对象的全部历史、完整工具包装或所有日志。查询多个独立ID亦共用单次总预算。不得先输出后截断，不得用slice隐藏当前任务或P0等必读内容；超限仅回传状态和字节数，再按明确页或字段读取。研究原页、图像、必要证据仍须完整定向核读，不把普通文本预算当平台总上下文容量。
- 工具执行端可直接采用以下小型JS门禁（一次调用只用一次emit，不另打印raw、keys或debug；无该执行环境时沿R3/R5原生有界查询）：

```js
const emit = value => {
  const wire = JSON.stringify(value);
  const n = encodeURIComponent(wire).replace(/%[0-9a-f]{2}/gi,"x").length + 1;
  if (n > 4096) {
    text(JSON.stringify({status:"OVER_BUDGET",bytes:n,limit:4096}));
    return false;
  }
  text(wire);
  return true;
};
// emit({batch: state.last_batch.id, audit: state.last_batch.public_audit});
// 不传完整state、Object.keys(state)或所有progress。
```

本门禁约束可控的执行端输出；它不是平台内部拦截器，必须在每次临时查询实际使用。工作包仍持续推进；有真实风险时按既有PARTIAL定位保存证据与未完动作，不能等到下一次用户触限才补写。不得仅凭治理提交、CI成功或一次小回传宣布单轮触限已解决。
