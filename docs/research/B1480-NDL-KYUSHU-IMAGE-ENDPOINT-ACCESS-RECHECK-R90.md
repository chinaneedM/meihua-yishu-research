# B1480｜国会与九州人事篇原页端点访问复核 R90

状态：PARTIAL；last_completed_batch仍为B1479。本批只复核B956已登记的原页IIIF端点与访问限制，不声称完成原页图验。

## 一、精确目标

目标是B956中已登记的国会、九州物理第37、38页图像，重点核验人事篇两条检索句：
- “又看全卦中有生体者是何卦”
- “又看全卦中有克体者是何卦”

## 二、登记端点与像素元数据

|馆藏|物理页|IIIF图像端点|登记像素|登记SHA-256|
|---|---:|---|---:|---|
|国会图书馆|37|https://dl.ndl.go.jp/api/iiif/14488297/R0000037/full/full/0/default.jpg|7321×5381|c06b539ac02570a8f5692baead083eece9369d7ccbe08f80cf1b0bc3c0ec2e21|
|国会图书馆|38|https://dl.ndl.go.jp/api/iiif/14488297/R0000038/full/full/0/default.jpg|7321×5381|951ab17e5c66748b0d77631b952c97fd8a4bf018338872969b76985e61021724|
|九州大学|37|https://catalog.lib.kyushu-u.ac.jp/image/iiif/1/820/7390498/1330445.tiff/full/full/0/default.jpg|6592×4672|9ada4da7a4972cb43008e766aa73e2fe8ac6249547e17269adf6d172d3285b34|
|九州大学|38|https://catalog.lib.kyushu-u.ac.jp/image/iiif/1/820/7390498/1330446.tiff/full/full/0/default.jpg|6592×4672|36e3ade5f12ae2f6b7381715137381d572ea8b70da4c7f25c6accdc50711bab6|

另有manifest：
- NDL：https://dl.ndl.go.jp/api/iiif/14488297/manifest.json
- 九州：https://catalog.lib.kyushu-u.ac.jp/image/manifest/1/820/7390498.json

以上尺寸和SHA-256来自B956资产登记，不代表本轮重新下载并重算哈希。

## 三、本轮访问复核

1. 使用GitHub连接器的公共URL fetch尝试上述四个图像端点，未返回可供视觉审读的图像字节或可解析图像内容。
2. 同一方式对manifest端点也未得到可用的图像序列/画布数据。
3. 当前本地容器无法直接访问互联网，无法通过git或HTTP另行获取这些资源。
4. 因此，本轮未观察原页图像，不得登记为原页目验、OCR核对或盲读。
5. 这些端点与B956登记一致；本轮只是再次确认当前执行环境的访问阻塞，不是馆方资源失效或永久不可访问的证明。

## 四、证据等级与下一步

- NDL、九州两馆原页仍有高分辨率IIIF资产登记；理论上高于现有500px华城预览。
- 但本轮没有取得实际像素，不能升级证据等级。
- 不循环请求同一端点。若未来连接器或执行环境可读取图像，再一次性定向取物理37、38页，记录下载字节、像素尺寸、SHA-256和视觉复读位置。
- 在可读取前，国会/九州双检索句维持B956图像配对工作录文等级，不将64/64 locator内部复验等同原页复核。

本批无新增来源、物理见证、独立谱系、历史页覆盖、案例、规则、预测效验或软件变更。B1480继续PARTIAL。


## 五、补充的公共网页访问尝试

在本轮GitHub连接器未返回图像内容后，又尝试直接打开两个已登记IIIF manifest：
- NDL manifest：https://dl.ndl.go.jp/api/iiif/14488297/manifest.json
- 九州大学 manifest：https://catalog.lib.kyushu-u.ac.jp/image/manifest/1/820/7390498.json

公共网页读取均返回“URL is not accessible via this tool”。因此仍未取得manifest或canvas/image body；此结果只反映当前网页工具的可访问性，不证明端点本身失效。没有新增原页复核。
