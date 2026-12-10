# 数字起卦参考 R0.3.1

11种显式数字输入方法，字段见 B053 契约。必须明确 method、input、methodPolicy、residuePolicy、mutualPolicy、rolePolicy。固定法 fixed；物数及声音 raw/reduced/compare；尺寸 with_hour/without_hour/compare。余数 six/unresolved，互卦 ordinary/changed_if_pure/compare，体用 standard/none。所有输入为已转换整数，不自动推历或识别文字、方位。整六未决保留主卦身份，structure=null。

```sh
node scripts/numeric-cli.mjs '{"method":"single_sound","input":[9,3],"methodPolicy":"compare","residuePolicy":"six","mutualPolicy":"ordinary","rolePolicy":"standard"}'
node tests/numeric-casting.test.mjs
```

本地Node验证通过（台账字段投影）；完整远端CI待验收，详B058审计。不是预测或历史定稿。
