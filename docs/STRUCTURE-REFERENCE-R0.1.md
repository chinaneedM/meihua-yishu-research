# 最小确定性结构参考实现 R0.1.0

依据 B052/B053 的条件契约，开放且仅开放显式上下卦、单动爻结构子模块的参考实现。不是完整起卦软件，历史采用范围不定稿，其他模块冻结。

运行环境：Node.js 18+，ES modules，无第三方依赖。测试 `node tests/structure.test.mjs`；命令行示例：

```sh
node scripts/structure-cli.mjs '{"upper":7,"lower":2,"moving":5,"mutualPolicy":"compare","rolePolicy":"standard"}'
```

五个字段均必须明确提供；八卦先天序数1–8，动爻1–6自下而上。mutualPolicy 为 ordinary / changed_if_pure / compare，compare 始终保留两个策略标签（非乾坤时结果相同）；rolePolicy 为 standard / none。纯乾坤限定为乾为天及坤为地。纯乾坤互体互用不输出；常规本卦体用可选择输出。结果携带版本、来源ID、规则ID、策略、警告及爻序。无卦名表、自动取数、历法、旺衰、吉凶或应期。

本轮以 JS 工具运行与持久文件相同的计算函数和测试函数；Node CLI 与 Node 文件读取入口尚未实际运行，CI尚未配置。详见批次审计。所有古例对照只使用既有台账，不是新文献查证。

## B055 运行验证补充

Node.js 22.16.0 实际执行核心、原测试及 CLI，三个旧程序文件 Git blob 一致；案例使用台账必要字段投影，完整台账原字节仍由 CI 核验。新增 `node tests/structure-cli.test.mjs`，覆盖正常输出与错误退出。CI 定义于 `.github/workflows/structure.yml`，以精确提交运行回执为准。详见 [B055 审计](STRUCTURE-RUNTIME-AND-CI-B055.json)。

## B056 验证及名称扩展

R0.1.0 完整仓库 CI 通过，见 HEXAGRAM-IDENTITY-AND-CI-B056.json。R0.2.0 为各重卦增加 identity（通行卦序、简称、全称、Unicode卦符），先天经卦序数不变。名称表来源为同一电子页面两种排列，不是独立历史见证。新增测试 `node tests/hexagram-names.test.mjs`；以新提交CI回执为准。其他范围保持不变。
