# B1041｜梅花易数时间锚点记录层语义修订提案

日期：2026-12-27。完整字段竞争设计、语义判定、反例及兼容边界见 [B1041结构化审计](../MEIHUA-TIME-ANCHOR-RECORD-SEMANTICS-B1041.json)；40项合成断言见 [B1041测试清单](../MEIHUA-TIME-ANCHOR-RECORD-SEMANTICS-TESTS-B1041.json)。

## 一、任务定位

B1040指出B1038的时间锚点原型存在末后所闻、解释性历日用途、应期基准、屋宅初创标签和relative_horizon表达层等缺口。本批只形成最小语义修订提案与向后兼容夹具，不修改B1034生产Schema、不迁移旧记录、不修改排盘软件，也不选择唯一时基。

## 二、原典语义复核

- 卷一“语多，则但用初听一句，或末后所闻一句。余句不用”：这是话语序列中的项目选择。它不能直接等同于某个对象或事件最后一次被观察的时间。
- 卷一“屋宅初创之时，树木初置之时”：文本没有进一步说明屋宅初创究竟指施工开始、竣工、首次入住还是正式设立。
- 卷三“日应”按本日卦气解释，“刻应”按占卜之顷所闻所见判断：解释性历日、观察应象和成卦数值输入必须分开。
- 卷三《万物赋》区分未成卦前求应与既成卦后观察：阶段边界不能与研究记录冻结混为一谈。

本批所查在线录文仅作条文定位，不是新取得的独立古本或原页。B1036/B1037既有原页回执不重复计数。

## 三、竞争设计与判定

### 1. last_observed 与末后所闻

不把“末后所闻一句”直接编码成last_observed。首句与末句可能来自同一录音并具有相同播放/接收时间戳，顺序选择仍然不同。建议：

- last_observed只表示同一对象、事件或连续观察序列的实际末次观察时点；
- 话语选择另设casting_input.observation_selection，记录sequence_ref、selection_rule、selected_item_ref和selection_basis；
- first_heard/last_heard必须指向被选项目，不进入selected_time_anchor_ids。

### 2. time_use_roles

B1040提出的字符串数组过于宽泛。若P1与P2采用不同应期基准，没有endpoint_id就无法复核关联。建议候选结构改为对象数组：

- interpretive_calendar_context：解释性历日参照，不等于数值输入；
- response_horizon_basis：必须绑定endpoint_id。

observation_selection属于序列选择规则，不是时间锚点用途；chronological_stage_boundary由现有chart.chart_frozen_at、freeze.registered_at及freeze.frozen_at承载；numeric_casting_input唯一由selected_time_anchor_ids表达，不重复新增角色。

### 3. 屋宅初创

不采用house_established_or_created这一复合标签。“established”可能指正式设立，“created”可能指建造，仍然混合不同事件。候选改为中性house_origin，并允许house_origin_event_kind；只有来源明确时才填施工开始、竣工、首次入住或正式设立。仅有“屋宅初创”原文时，子类为unspecified_by_source。旧house_construction_start继续兼容，不自动迁移。

### 4. relative_horizon

relative_horizon不是测量精度。建议增加time_expression_form，将表达类别与时间粒度分开。新记录用relative_day_part、relative_duration、seasonal_phrase或compound等表达类别；precision仅描述来源实际给出的时间粒度/分辨率。旧precision中的relative_horizon和season_and_hour继续接受，标记为旧值，不删除、不批量迁移。

例如“明日午时”保留为relative_day_part，“十日内”为relative_duration，“冬夕酉时”为compound。无法唯一换算时normalized_local_datetime必须为null。

### 5. 预测、实际发生、知悉与冻结

- 预测窗口：prediction.endpoints[].observation_window.start/end。
- 实际事件发生：observation.event_observed_at；必要时也可用event_occurrence锚点并将reference_role设为target。
- 结果被观察或核实：outcome.observed_at。
- 研究随访截止：outcome.followup_cutoff。
- 卦盘形成/固定：chart.chart_frozen_at。
- 研究记录登记：freeze.registered_at。
- 事前预测记录冻结：freeze.frozen_at。

question.target_event和endpointWindow.target_event是目标事件描述文字，不是预测时间戳。旧time_anchors.anchor_type=target_event保留读取兼容，但新预测窗口不再放入该锚点。

## 四、向后兼容与验收

B1041只建立提案与合成夹具。B1034原Schema、B1038扩展、B1034模板均不修改；旧记录不迁移；schema_version不变。40项断言覆盖首末语句同时间戳、解释性历日与数值输入并存、多个端点各自的应期基准、屋宅初创子类未知、相对时间表达、预测窗口与实际发生/核实时间分离，以及卦盘冻结与记录冻结分离。

## 五、研究边界

新增来源0、原页0、真实案例0、预测效验0；所有夹具均为合成数据。在线录文不能替代版本校勘；字段提案不能证明真太阳时、平太阳时或民用标准时中哪一种是梅花易数的统一输入。

下一包B1042将把本批提案转为独立候选Schema片段和兼容校验器，继续保持生产Schema与软件冻结。
