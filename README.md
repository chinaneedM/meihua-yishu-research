# 梅花易数研究工程

传统象数易学与梅花易数的文献、理论、确定性算法及案例研究。项目处于立项期，不宣称预测有效性。公开仓库仅保存可公开的研究资料、独立成果和项目状态，不保存未获公开授权的私人原稿。

入口：[连续性协议 R1](docs/PROJECT-CONTINUITY-PROTOCOL-R1.md) · [项目章程](docs/PROJECT-CHARTER-R1.md) · [当前状态](docs/PROJECT-CURRENT-STATE-R1.json)

## 确定性结构参考实现（R0.2.0）

[使用与范围说明](docs/STRUCTURE-REFERENCE-R0.1.md) · [结构检查记录](docs/STRUCTURE-REFERENCE-CHECKS-B054.json)。仅显式单动爻结构参考实现；非完整排卦、未发布产品。

运行检查：`node tests/structure.test.mjs` 与 `node tests/structure-cli.test.mjs`。见 [B055 运行及 CI 记录](docs/STRUCTURE-RUNTIME-AND-CI-B055.json)。

卦名扩展及旧版CI验收：[B056](docs/HEXAGRAM-IDENTITY-AND-CI-B056.json)。新增 `node tests/hexagram-names.test.mjs`，新版本CI待核。

## 数字起卦参考 R0.3.1

[使用说明](docs/NUMERIC-CASTING-R0.3.md) · [B058](docs/NUMERIC-INTEGRATION-B058.json)。本地验证通过，完整远端CI待验收。

## 本地排卦研究台 R0.4.0

[使用说明](docs/WEB-REFERENCE-R0.4.md)。数字核心R0.3.1完整CI通过；首版离线界面本地烟测通过，新增远端CI待核。

## 历法研究参考 R0.1

[日期范围及策略](docs/CALENDAR-REFERENCE-R0.1.md)。2025–2026 UTC+8限定，尚未接入界面；本地回归通过，完整CI待核。
