# B1482｜NDL访问方式字段校正与龙谷IIIF可操作入口 R1

日期：2027-01-03。B1482仍PARTIAL；PC9C-2仍为主任务。本文纠正先前对NDL“互联网阅读”字段的误读，并记录龙谷阅览器的可用外部入口。

## 一、1587年源津抄本：NDL不是原页数字入口

NDL记录：
https://ndlsearch.ndl.go.jp/books/R100000136-I1971430859798341135
CiNii记录：
https://ci.nii.ac.jp/ncid/BB08460286

本轮实际打开NDL详情页，字段为：
- 资料形态：纸本；
- 抄写者：源津；
- 年代：天正15（1587）；
- 23.1cm；
- 内题：家傳邵康節先生心易卦数；
- 帙题：梅花心易藪：天正十五年古寫本；
- 奥书转录：天正十五年丁亥仲春日於大竹山二尊寺書之／源津；
- NCID：BB08460286。

NDL页面底部出现的“互联网阅读”“获取资料复制件”“到图书馆阅读”是通用服务入口。点击“互联网阅读”后跳转到NDL通用帮助页，而非该件扫描页面。NDL帮助页说明“互联网可读”是带有特定标签的数字资料；全国图书馆纸本馆藏记录本身并不等于数字化公开。

因此本件的当前状态应严格记录为：书目身份已确认；在线原页未确认；无可验证数字图像字节。此前任何把NDL通用访问入口理解为该件在线扫描入口的表述均予纠正。

NDL帮助：
https://ndlsearch.ndl.go.jp/help/about

## 二、埼玉大学原件取得路径

馆方贵重资料阅览/拍摄规则：
https://www.lib.saitama-u.ac.jp/?page_id=10241
申请表：
https://www.lib.saitama-u.ac.jp/wordpress/wp-content/uploads/2023/11/Yoshiki1_KityoEtsuranSatsuei.pdf

现有确认：至少提前2周申请；馆员陪同；馆内指定地点阅览/拍摄；拍摄设备自备；拍摄数据须寄赠馆方；公开发表图像或翻刻需另行申请。已向libill@gr.saitama-u.ac.jp发送询问，当前Gmail未发现回复。未提交正式申请，不编造申请人身份、到馆日期或地址。

## 三、龙谷1645年本：IIIF Manifest与外部阅览器

馆方说明页：
https://da.library.ryukoku.ac.jp/page/190536
阅览页：
https://da.library.ryukoku.ac.jp/view/190536/1
Manifest：
https://da.library.ryukoku.ac.jp/iiif/190536/1/manifest.json

本轮Web工具再次请求Manifest及viewer失败；历史记录中曾有Manifest端点返回JSON Content-Type，但正文未能解析。当前仍未取得manifest JSON字节、45个canvas清单或图像字节。

馆方指南说明Manifest可在其他IIIF兼容阅览器导入。IIIF官方指南提供Universal Viewer标准入口格式：
https://universalviewer.io/uv.html?manifest=<manifest URL>
亦可在Mirador等阅览器中粘贴Manifest URL：
https://projectmirador.org/demo/

本件可尝试的外部阅览链接（尚未由当前工具验证可用）：
https://universalviewer.io/uv.html?manifest=https%3A%2F%2Fda.library.ryukoku.ac.jp%2Fiiif%2F190536%2F1%2Fmanifest.json

此链接是通用IIIF阅览器加载馆方Manifest，不是馆方原始下载入口。即使能显示，也应遵守龙谷馆方图像下载和再利用条件；其viewer下载上限为1500像素，不能冒称原始全分辨率扫描。

## 四、韩国PC9C-2：当前仍是主阻塞

馆方目录页：
https://jsg.aks.ac.kr/dir/view?dataId=ARC_kh2_je_a_vsu_C9C%5E2_000

本轮再次打开官方目录，点击001책，浏览工具实际跳转到：
https://jsg.aks.ac.kr/data/serviceFiles/pdf/PC9C-2_001.pdf
但该PDF仍不可由当前Web工具取得。馆方页面确认MF16-1367、PC9C-2、木版本、1591—未详、1454刘剡序著录及图像ID范围JE_A_C9C^2_001_000011至JE_A_C9C^2_001_000642。

官方指南：
https://jsg.aks.ac.kr/etc/guide
个人学术/研究用途免费浏览下载；在综合阅览器选择单页JPG或整册PDF，填写下载使用条件同意书后下载；个人用于ISBN/ISSN出版另行公文申请。若数字图像缺失或判读不足可联系馆方申请重新拍摄，约3个月。当前Web工具无法完成viewer表单交互或取得PDF字节，已向jsg@aks.ac.kr发技术咨询，当前Gmail未发现回复。

## 五、当前证据边界

- PC9C-2：目录和图像入口核实，文件字节0，原页覆盖0；
- 源津1587抄本：书目和馆方规则核实，原件图像0；
- 龙谷1645本：馆方viewer/Manifest地址已定位，但本轮未取得Manifest正文和图像字节；
- 本轮新增来源0、原页覆盖0、转录0、校勘0、独立物理见证0、独立谱系0、规则0、案例0、预测效验0。

本文件只作访问状态和证据边界的增量校正，不改变来源计数或实质批次统计。B1482保持PARTIAL，四个P0开放，生产软件冻结。
