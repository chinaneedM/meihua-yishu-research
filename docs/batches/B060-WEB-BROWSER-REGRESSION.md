# B060 持久浏览器回归

精确基线 df3e95bdbce7995424cd6cfdb62aa8fd8b370fdf，完整tree140项，PR0。旧CI 48603735737/job149356768585日志成功，离线构建本地复现相同SHA256。新增持久浏览器测试，实际系统Chromium通过 {"methods":11,"renderedHexagrams":76,"candidateChecks":6,"invalidChecks":2,"viewportChecks":2,"staleChecks":1}，无网页错误或HTTP请求。本地直接file及HTTP导航受限，新远端浏览器CI尚待回执。不变更计算公式、不新增历史证据。时间见docs/WEB-BROWSER-REGRESSION-B060.json。
