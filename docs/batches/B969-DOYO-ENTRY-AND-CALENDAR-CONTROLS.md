# B969｜“四立前十八天”能直接用来判土旺吗

**固定倒推十八天，连同一部历的四次日期也对不齐。** 1922 年冬季会提前一天，夏季会迟一天。另一个更难察觉的误差是两种算法同日不同时。在交界日看到一条题记，仍不够确定按哪一种换旺衰。

[图号、原图摘要、时间和反算](../DOYO-ENTRY-AND-CALENDAR-CONTROLS-B969.json)配套[独立复算](../../scripts/audit-doyo-b969.py)。日本国立天文台古历按图像清单序号，历年不当刊行年。以下为日历史和文本校核。

## 先分清是哪一种“十八”

[国立天文台对杂节的说明](https://eco.mtk.nao.ac.jp/koyomi/wiki/B5A8C0E12FBBA8C0E1A4C8A4CFA1A9.html)将约十八日、太阳黄经十八度分开。以现行角度法，四立为315°、45°、135°、225°，分别减18°。入土用取相应交点所在日，末日取下一立前一日。下文的日数只减两个日期。该说明把角度法起用系于明治二年历，并说明天保历曾在定气的小寒、清明、小暑、寒露上加岁长的三十分之一。

[《新法暦書》图11左](https://library.nao.ac.jp/kichou/archive/0223/images/00011.jpg)周岁365.242233952291日、气策15.2184264147日、土用策12.1747411317日。后二值分别与周岁除24、除30相符至所列精度。[图15左「求土用事」](https://library.nao.ac.jp/kichou/archive/0223/images/00015.jpg)明说「置四季之節氣日分各加土用策」，满纪法再处理干支。[节名次序](https://library.nao.ac.jp/kichou/archive/0223/images/00017.jpg)与[定气推步](https://library.nao.ac.jp/kichou/archive/0223/images/00026.jpg)另列。公式本行只写节气，所用定气之解另据上述天文台说明。为免页序错位，复核公式看图15左。

[B968](B968-SEASON-AND-HOUR-IN-JAPANESE-ANNOTATIONS.md)所据谚解本刊于1686年，按[贞享历资料](https://eco.mtk.nao.ac.jp/koyomi/wiki/C4E7B5FDCEF1.html)当时用平气，远早于这两种办法。连刊本所在地的历制都发生过变化。不能只因“土用”同名便给它指定后世的时刻。

## 1922 年的实数

[凡言图4左](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00004.jpg)载一日自夜半起，本邦时据东经135°，台湾另列。依[图5左](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00005.jpg)指引，在[图27](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00027.jpg)右第二十三叶里取入节栏，左第二十四叶表取杂节土用栏。月表核日，上额只印「土用」。以下换成24小时制。表中两个试算均只换一种运算，底数取当年印时。

|季|本季末节|土用表|下一立|相隔日期数|四立减18日|前节加土用策，约至分|
|---|---|---|---|---:|---|---|
|冬|小寒 1/6 11:17|[1/18](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00006.jpg) 06:04|[立春 2/4](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00007.jpg) 23:07|17|1/17 23:07|1/18 15:29|
|春|清明 4/5 22:58|[4/18](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00009.jpg) 04:45|[立夏 5/6](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00010.jpg) 16:53|18|4/18 16:53|4/18 03:10|
|夏|小暑 7/8 07:58|[7/20](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00012.jpg) 21:57|[立秋 8/8](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00013.jpg) 17:38|19|7/21 17:38|7/20 12:10|
|秋|寒露 10/9 11:10|[10/21](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00015.jpg) 13:36|[立冬 11/8](https://library.nao.ac.jp/kichou/archive/9055/T11/images/00016.jpg) 13:46|18|10/21 13:46|10/21 15:22|

立春的两横易读成「二」。看图6右连续日次下的「週日」和月出栏，「二」上短下长，「一一」上长下短。图27立春时数上横约28像素、下横约19，同小寒、寒露，读「午後一一時〇七分」。独立按太阳视黄经复算十二点，最大绝对差约56秒。对照计算只作旁验，不能覆盖原字。

## 用次年试一次真正的跨日

1922 年按前节加策，四次都同日，四次都不同时。为找出能排除其中一种的日期，用同一套现代太阳位置比较次年四季，只有夏季跨日。取东经135°的标准时，1923 年小暑约7月8日13:42，加策在 **7月20日17:54** 左右，117°交点在 **7月21日03:35** 左右。该对照固定时制和历算底数，单独替换加策步骤，未复原整部天保历。

翻到[大正十二年历凡例](https://library.nao.ac.jp/kichou/archive/9055/T12/images/00004.jpg)确认时制，再看[七月月表](https://library.nao.ac.jp/kichou/archive/9055/T12/images/00012.jpg)二十一日上方和[图28右](https://library.nao.ac.jp/kichou/archive/9055/T12/images/00028.jpg)杂节，均列七月二十一日土用。此处核到日。固定倒推十八日这次也中，仍不能解释上年的冬夏。

## 放回梅花

1922年[《即座考》图132](https://dl.ndl.go.jp/api/iiif/911921/R0000132/full/full/0/default.jpg)右跋署「壬戌夏土用」，左有大正十一年刊记。若按同年本邦历日解释，可圈到7月20日至8月7日。它是题跋纪时，没有卦、没有所问、也没有说7月20日当天要等到21:57才算。

要检验当日换旺衰，可优先找在这种日期明确记录用卦和旺衰的占例。例如7月20日下午，按整日、按加策时刻、按117°交点会出现不同归类。此为选例条件，不能替古书补一条卦规。脚本默认用标准库校验印数，加 `--solar` 用审计所列版本复算角度。
