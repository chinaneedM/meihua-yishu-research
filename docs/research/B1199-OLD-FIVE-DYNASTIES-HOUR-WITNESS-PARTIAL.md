# B1199｜五代漏刻异文与国图抄本定位（PARTIAL）

日期：2026-12-31。最后完成批B1198；基线main 1d9365212eb21044528154755c7a3513a5175455，tree 9bd7eb1ba5b40ff4304ee0bdd55bb68741c331fc。12/12 push CI success；精确HEAD R5回执52939027526 PASS；无本地R5运行。

## 工作包目标及已完成研究

沿Q0065/Q0064，避免重复B1189/1190。既有MH-S-0074《新五代史》、MH-S-0091《五代会要》、MH-S-0092识典《旧五代史》、MH-S-0075/0901宋史及MH-S-3028/3029/3030–3032等已核。B1189所记录王应麟四部丛刊原图与半时计算不重复计入；四库困学十六/六十、旧史六十一及B1190宋皇祐月食异文目标原页仍待核。

### A｜拟登记来源MH-S-3037（尚未入台账）

《旧五代史》四库全书本卷九十六，晋书二十二、列传十一马重绩传。
- 定位：https://zh.wikisource.org/wiki/舊五代史_(四庫全書本)/卷096
- 本次实际取得四库全览4搜索目标段 turn652844search5：https://zh.wikisource.org/zh-hant/舊五代史_(四庫全書本)/全覽4，作「六十分」；卷096目录定位 turn576151search4/5；维基点校卷96 turn652844search1亦作六十分。不得把搜索摘录当四库影像。卷九十六攷证 turn576151search2明示三纪/三统校改，本次未见对六十/六十一的原页校勘。
- 既登记识典MH-S-0092 https://www.shidianguji.com/book/LS0018/chapter/LS0018_550（turn271596search1）与另两电子录文 turn652844search2/3 作「六十一分」。不得以转载数量判独立底本。
- 既登记《五代会要》卷十 turn271596search0/3：天福三年二月司天台奏，以昼夜百刻、十二时、每刻六十分作为名义分法；报告日出后至日入旧报时相侵，获准纠偏。既有算例不重跑。两种录文差异不能当两个实际刻制。
- 登记建议 kind=edition_transcription, access_level=located_transcription_search_excerpt, image_verified=false, redistribution=link_only。时间制度与术者取时分开。

### B｜拟登记来源MH-S-3038（尚未入台账）

国图藏乾隆四十七年（1782）抄本《旧五代史》第16册，NLC 411999012041，善本书号05922，Commons 382043。
- https://commons.wikimedia.org/wiki/File:NLC892-411999012041-382043_舊五代史_一百五十卷目錄二卷_第16冊.pdf
- 元数据 turn861399view0 L123–136、153–159、179：蓝格十行二十一字，卷96–100，57扫描图，原PDF 23.88MB。
- 实际图读 turn499192view0：物理第1图（一基，零基0），左页卷九十六、晋书二十二、列传十一，孔崇弼传开头，右页空白。仅卷首身份核证；**不是马重绩传原页**。1280px链接由Commons第37号链接取得：
https://thumb.wikimedia.org/wikipedia/commons/thumb/3/32/NLC892-411999012041-382043_%E8%88%8A%E4%BA%94%E4%BB%A3%E5%8F%B2_%E4%B8%80%E7%99%BE%E4%BA%94%E5%8D%B7%E7%9B%AE%E9%8C%84%E4%BA%8C%E5%8D%B7_%E7%AC%AC16%E5%86%8A.pdf/page1-1280px-NLC892-411999012041-382043_%E8%88%8A%E4%BA%94%E4%BB%A3%E5%8F%B2_%E4%B8%80%E7%99%BE%E4%BA%94%E5%8D%B7%E7%9B%AE%E9%8C%84%E4%BA%8C%E5%8D%B7_%E7%AC%AC16%E5%86%8A.pdf.jpg
- 访问失败：原PDF turn464663view0；试探物理第9图 turn819284view0（未知是否目标页）；另NLC 411999024316第12册原PDF turn475731view0，搜索索引p32仅候选，不计原图。无可打开PDF供截图；实图仅上述卷首预览。未穷尽所有馆藏。
- 登记建议 kind=historical_scan_locator, access_level=volume_opening_image_read_target_unverified, image_verified=true（仅卷首），redistribution=link_only。新历史文献影像入口非新梅花传承或独立历史事件。

## 去重、暂定成果与界限

定向筛查来源台账3036条，对411999012041、382043、05922及旧五代史卷096/96/九十六、全览4未命中；候选两个新来源拟编号3037–3038，正式编号须重核main。目标原页0、卷首身份图1、独立历史事件0、新梅花实物/传承/效验0。旧史异文和王应麟校勘须原页验证，不由数学或录文数量补字。不新增时间制度定论，不改生产软件或Schema。

## 保存限制、未完成动作与验收

本轮原拟以单棵树写入B1199 audit、批次记录、来源、问题、当前状态及NEXT链；连接器返回h2 protocol error: error reading a body from connection。随后实际核main仍为B1198；未将候选内容宣告已正式入台账。网页回传/图像未完整计量，不能称R5操作预算全合规。转小载荷PARTIAL保全，待新轮从精确HEAD恢复。此前B1198的12项CI已成功。

下一步先核本PARTIAL精确blob和main。采用分blob或更小载荷原子树提交，避免将多个大JSON同时传输，重核来源ID及台账格式、历史摘要和旧audit原字节，追加两来源和Q0064/0065进展，正式完成B1199；校验来源3038（仅在基线不变时）、89开放、四P0、历史链，保留本阶段稿；删除/合法更新PARTIAL指针，读回并查精确HEAD CI。B1199正式收尾后，如无新可达争议原页，转Q0001梅花早期见证的卷次与实物关系。B1188/B1189/B1190/B1198及本轮目标原页缺口保留；不重跑既验算例。