# B1480｜关键原页复核记录锚点再核 R96

状态：PARTIAL；last_completed_batch仍为B1479。本批检查R93候选报告所依赖的R42、R44、R81—R84原页复核记录是否存在、页码边界是否与R93一致。仅做既有记录的引用与范围复核，不重新目验原页、不增加覆盖。

## 一、检查对象

- R42：docs/research/B1480-WENMING-HUMAN-AFFAIRS-HOUSEHOLD-SAME-WITNESS-IMAGE-VERIFICATION-R42.md
- R44：docs/research/B1480-KEIO-HUMAN-AFFAIRS-HOUSEHOLD-SAME-WITNESS-IMAGE-VERIFICATION-R44.md
- R81：docs/research/B1480-HWASEONG-PAGES-15-18-DIRECT-IMAGE-REREAD-R81.md
- R82：docs/research/B1480-HWASEONG-KEY-VARIANTS-FOUR-WITNESS-DIRECT-CROSSCHECK-R82.md
- R83：docs/research/B1480-HWASEONG-PERSON-AND-DIRECTION-LEXEME-DIRECT-CROSSCHECK-R83.md
- R84：docs/research/B1480-HOUSEHOLD-REFERENCE-TRIGGER-VS-CALLED-PROCEDURE-ADJUDICATION-R84.md
- R93：docs/research/B1480-FORMAL-AUDIT-REPORT-CANDIDATE-R93.md

## 二、锚点与范围核对

|记录|报告使用的页码/范围|记录中可确认的范围|结果|
|---|---|---|---|
|R42 文明本|物理65页人事篇、物理66页家宅篇|R42结论明确记载本轮实际复核文明本原页2页，后续动作要求按这两页登记|一致|
|R44 庆应本|物理28—30页|R44结论称同一见证内人事双检索与家宅回指由PDF原页直接支持；记录范围覆盖人事28—29、家宅30|一致|
|R81 华城本|PDF15—18、印页11—14|R81逐页记录四页，标明500px预览且非独立盲审|一致|
|R82 华城关键字|印页12—14|R82明确列出五处字位，维持500px工作读法|一致|
|R83 华城人物/方位|印页12—14|R83页图回执只列印页12—14；不声称高清定字|一致|
|R84 家宅回指解释|华城PDF19；文明65—66；庆应28—30|R84分别引用B1479、R42、R44，并把触发、回指对象、程序分层|一致|

## 三、证据强度检查

1. R42/R44属于各自同一物理见证的连续原页复核；报告未将其夸大为整卷外交式转录。
2. R81—R83属于同一华城Commons扫描的500px预览复读；报告明确排除高清母版、第二读者盲审及新增物理见证。
3. R84的“窄触发、宽程序”是基于同一见证页文的解释性裁定；报告保留纯克体无生体时是否另有入口的未决状态。
4. R42/R44与R81—R83证据等级不同，不能互相补强为五个对象均已原页复核。
5. 本轮只核对研究记录文本，不重新取得原页像素，不新增历史页覆盖。

## 四、发现与处理

在本轮可见的R42、R44、R81—R84记录及R93候选中，未发现报告页码与复核记录范围冲突。需持续保持的文字边界：
- R42只支持文明物理65—66页；
- R44只支持庆应物理28—30页；
- R81—R83只支持华城PDF15—18的500px复读；
- 华城PDF19家宅句依B1479既有目验；
- 国会/九州人事篇本轮原页未目验，依B956工作录文及R90访问记录。

## 五、结论与下一步

R93的主要原页锚点与既有复核记录页码一致；本批没有发现需更正的页码错绑。此结论仅是文件引用/页码范围复核，不是新的原页审读或独立校勘。

下一步：
1. 将R96锚点检查加入R93附件索引。
2. 精确HEAD Actions只有状态变化时再复核；当前queued不记PASS。
3. R5 exact-head recovery仍未完成前，B1480保持PARTIAL；不推进last_completed_batch，不启动B1481。
4. 四个P0继续开放，生产软件冻结。

本批无新增来源、物理见证、独立谱系、历史页覆盖、案例、占断规则、预测效验或软件变更。
