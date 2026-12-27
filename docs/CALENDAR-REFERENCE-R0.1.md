# 历法转换研究参考 R0.1

`src/calendar-reference.mjs` 提供 `getCalendarDay(date)` 和 `resolveCalendarInput(request)`。仅公历2025–2026，UTC+8，历表日期级；不依赖当前系统时区。不接入界面、不自动起卦。请求明确 date/hour/minute/offsetMinutes/yearPolicy/dayPolicy/leapPolicy；yearPolicy=lunar_new_year 或 lichun，dayPolicy=midnight 或 late_zi，leapPolicy=named/following/unresolved。立春当天缺交节时刻时保留前后年支并拒绝生成确定数字，闰月未决同理。晚子时推进整套农历日期，正月初一年界使用推进后的农历年；立春年界和月令参照仍取实际民用日期。农历月份、用于起卦的数字、节月和候选五行分离。超出日期范围或非UTC+8显式拒绝。

测试 `node tests/calendar-reference.test.mjs`：730日期对照ICU、6组历史已登记现代算例的12个候选及时间边界、异常。不是全历法引擎或历史术法认定。来源、实际回执、局限见B061审计。

## B063 分钟级扩展 R0.3

`resolveCalendarMinute` 来自 `src/calendar-minute-reference.mjs`，2025/26 UTC+8全部24个节月边界时刻由日本国立天文台暦要項换算，完整记录见 `JIE-PUBLISHED-TIMES-2025-2026.json`。以分钟区间而非已知秒解释输入，保守保留公布分钟及前一分钟的前后候选；这是工程约定，非历史规则或天文秒级保证。立春年界在候选窗口不生成确定起卦输入，农历年界独立。`node tests/calendar-minute-reference.test.mjs` 本地通过，新CI待核。可选的 `python scripts/audit-jie-ephemeris.py` 需另装pyswisseph，仅独立核查，不作为软件运行依赖。尚未接入UI。

## B064 日期起卦接入（候选实现）
新增显式适配器 `src/calendar-casting.mjs` 和独立UI表单，固定UTC+8、2025—2026，需主动选择年日闰、整六、互卦、体用规则。返回历法及数值排卦两层记录，年支或闰月未决不产生卦盘，节月参照未决不阻断已确定的农历取数。不自动以节月替代起卦月数；不支持日干支、自动旺衰、其他年份或时区。离线构建输出 dist/meihua-research-r0.5.html。独立适配器测试与浏览器测试待新CI确认。

## B065 日干支独立日期标签研究参考
B064精确CI通过。新增 `getDayGanzhi(date)`，范围仍为2025—2026 UTC+8，按日期对应的整数JDN标签及六十循环计算。五个月官方影像149日逐日核对相符，全部730日以日期锚点独立形式对照；后者并非730份外部观测。独立输出日标签，不自动决定23时/0时换日或进入断卦，未接入UI。新CI待核。

## B066 日干支双日期标签接入 R0.5.1
日期起卦适配器新增独立 `dayReferences`，实际民用日期标签、所选起卦换日政策下的有效日期标签分别返回并展示；不改变数值起卦公式，不将有效日期的干支自动当作断卦日界。未决年支或闰月仍不生成卦盘，但可展示已知日期标签。日期范围、UTC+8和交节精度限制不变。全域边界测试及浏览器用例待精确CI；离线文件名仍为 dist/meihua-research-r0.5.html。
