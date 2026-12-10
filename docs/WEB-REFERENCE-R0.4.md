# 本地排卦研究台 R0.4.0

浏览器界面位于 `web/index.html`。从仓库根目录运行 `python -m http.server 8000`，再打开 `/web/`。也可执行 `node scripts/build-offline.mjs` 生成 `dist/meihua-research-r0.4.html`，用浏览器直接打开；无需联网或安装第三方依赖。当前本地实际测试的是同样源码拼装的独立HTML，普通服务器导航受环境限制，远端构建及CI待核。

11种显式数字方法，动态输入范围来自核心。除固定公式外不自动选择争议策略；选择整六未决时不生成虚假动爻。手动年支、月日数字、时支，自动历法及旺衰/断卦未开放。无自动保存或远程发送。JSON可查看完整记录。

## B060 构建与浏览器测试

R0.4.0完整构建CI已核验。本地可用 Playwright 1.57.0 和 Chromium 执行 `node scripts/build-offline.mjs` 后 `python tests/browser-smoke.py`；若系统浏览器已安装，可设 `MEIHUA_CHROMIUM` 为其可执行路径。`--file-navigation` 直接打开生成文件；本地容器受导航限制，采用set-content实际DOM测试，新增远端浏览器作业待验收。测试依赖与用户运行HTML无关。
