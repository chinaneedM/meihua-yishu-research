# 历法转换研究参考 R0.1

`src/calendar-reference.mjs` 提供 `getCalendarDay(date)` 和 `resolveCalendarInput(request)`。仅公历2025–2026，UTC+8，历表日期级；不依赖当前系统时区。不接入界面、不自动起卦。请求明确 date/hour/minute/offsetMinutes/yearPolicy/dayPolicy/leapPolicy；yearPolicy=lunar_new_year 或 lichun，dayPolicy=midnight 或 late_zi，leapPolicy=named/following/unresolved。立春当天缺交节时刻时保留前后年支并拒绝生成确定数字，闰月未决同理。晚子时推进整套农历日期，正月初一年界使用推进后的农历年；立春年界和月令参照仍取实际民用日期。农历月份、用于起卦的数字、节月和候选五行分离。超出日期范围或非UTC+8显式拒绝。

测试 `node tests/calendar-reference.test.mjs`：730日期对照ICU、6组历史已登记现代算例的12个候选及时间边界、异常。不是全历法引擎或历史术法认定。来源、实际回执、局限见B061审计。
