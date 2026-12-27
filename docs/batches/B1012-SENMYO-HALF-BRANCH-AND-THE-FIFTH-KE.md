# B1012｜先用五道有答案的题校钟，再查「子五刻」

[原图和逐步余数](../SENMYO-HALF-BRANCH-AND-THE-FIFTH-KE-B1012.json) · [整数复算](../../scripts/audit-senmyo-half-branch-b1012.py) · [出生年与伊势历](B1011-BIRTH-YEAR-SECOND-TERM-AND-HOUR-READING.md)

[《掌中指南》卷五](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=124)作子五刻。[寛文十三年伊势历](https://dl.ndl.go.jp/api/iiif/2546782/R0000017/full/full/0/default.jpg)读丑时。用安藤有益《長慶宣明暦算法》从积年推到当天，得到**正月二十一壬辰，丑初刻二十三分，另余一秒**。这里分秒都是算书的单位。伊势历只校到时支，末尾刻数不写回历面。

## 先验换算

见图[63](https://library.nao.ac.jp/kichou/archive/0322/images/00063.jpg)「求辰刻分術」及[67](https://library.nao.ac.jp/kichou/archive/0322/images/00067.jpg)、[68](https://library.nao.ac.jp/kichou/archive/0322/images/00068.jpg)。一日8400分，一分八秒。一辰700分，一刻84分。日下小余要先加半辰350分，除700得时支，余数再除84得刻。零刻叫初刻。若时支商十二，循环回子，日干支仍据加半辰以前的日数定。

第63幅本身恰有一处值得提防。右叶冬至算例2730加350得3080，除700商四余280，再除84商三余28。左叶结语却读作辰二刻三十八分。用[第133幅所列庆安三年算表](https://library.nao.ac.jp/kichou/archive/0322/images/00133.jpg)及同书附历反查，不靠这行结语裁定通法。

|附历图|节气|推得小余，分|历面和复算相同的整分|
|---|---|---|---|
|[146](https://library.nao.ac.jp/kichou/archive/0322/images/00146.jpg)|立春|8236又7/8|庚申，子二刻十八分|
|[147](https://library.nao.ac.jp/kichou/archive/0322/images/00147.jpg)|惊蛰|3508又1/8|辛卯，巳四刻二十二分|
|[149](https://library.nao.ac.jp/kichou/archive/0322/images/00149.jpg)|立夏|2450又5/8|壬辰，辰初刻|
|[153](https://library.nao.ac.jp/kichou/archive/0322/images/00153.jpg)|白露|335又5/8|甲午，子八刻十三分|
|[158](https://library.nao.ac.jp/kichou/archive/0322/images/00158.jpg)|大寒|56又2/8|辛亥，子四刻七十分|

立春校跨子初，立夏校初刻，白露和大寒则说明子正以后仍有子时。五项保留尾秒计算，比较时只取整分。

## 再推寛文十三年

图[9](https://library.nao.ac.jp/kichou/archive/0322/images/00009.jpg)列惊蛰为二月节。[10](https://library.nao.ac.jp/kichou/archive/0322/images/00010.jpg)的通余末字有七、五异形，[11](https://library.nao.ac.jp/kichou/archive/0322/images/00011.jpg)至[13](https://library.nao.ac.jp/kichou/archive/0322/images/00013.jpg)按常气算步取44055。它也等于二十四气减去三百六十日所得的分数。若取44057，庆安三年冬至余125062，与例中95130不合。

- 长庆二年积年7070138，加1673减822，得7070989。乘44055，除504000余100395。也可从庆安三年余95130往后推二十三年，所得相同。
- 每气加十五日、1835分、五秒。由冬至过小寒、大寒、立春、雨水到惊蛰，得大余28壬辰、小余373分一秒。壬申朔到壬辰，正月二十一。
- 小余加350，得723分一秒。除700商一为丑，余23分一秒，未满一刻。

穷举一日的67200个秒位，子五刻只可能落在小余满70分、未满154分时。丑时从350分开始。舍去一秒仍得丑。直接除刻法而省略半辰这一步，会破坏前面附历的对应。

安藤书所见刊本晚于寛文十三年，馆目另记承应三年自序。本次只能说所见历法与实历在时支上相合。马场据何历、是否有异本或另一套报刻口径，还须分别取证。题设生日在廿三，不能用它反选廿一的入节时刻。
