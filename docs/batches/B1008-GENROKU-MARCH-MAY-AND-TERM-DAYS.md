# B1008｜两个初十都取十，怎样才看得出月份的区别

[图证及历表取数](../GENROKU-MARCH-MAY-AND-TERM-DAYS-B1008.json) · [复算脚本](../../scripts/audit-genroku-two-tenths-b1008.py) · [三月原问](B1007-OKAYA-GENROKU-TEXT-AND-TWO-WELL-LABELS.md)

元禄九年，马场信武在卷三问过初五入节后怎么数日。翻回卷二末，他已经在另一道出行题里用过同样的算法。两题的入节日期不同，恰好可以交叉检查。

|原题|日本旧历当月的节|实列加数|若以入节日为初一|
|---|---|---|---|
|[三月初十午](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=54)|[初五清明](https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/cande/caldb_s.cgi?gengo=b244&year=9&month=3&jg=2)|1＋3＋10＝14，再加7得21，井|取六，得夬|
|[五月初十申](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=52)|[初六芒种](https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/cande/caldb_s.cgi?gengo=b244&year=9&month=5&jg=2)|1＋5＋10＝16，再加9得25，泰|取五，得噬嗑|

三月的六是原问。五月的五是照此设想试算。原书把十六除八余整八取上坤，二十五除八余一取下乾。**即使遮掉日数，十六减去子一和五月五，仍能读回十。** 申九也可从二十五减十六读回。

出行题跨页，见早大[52左](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=52)至[53右](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=53)、东北[55左](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22644%2FTHKK-22644-0055.tif/full/max/0/default.jpg)至[56右](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22644%2FTHKK-22644-0056.tif/full/max/0/default.jpg)、国立公文书馆[50左](https://upload.wikimedia.org/wikipedia/commons/f/fa/NAJDA-194-0043_聚類参考梅花心易掌中指南1.pdf#page=50)至[51右](https://upload.wikimedia.org/wikipedia/commons/f/fa/NAJDA-194-0043_聚類参考梅花心易掌中指南1.pdf#page=51)。后者有些数字移到了次页。书中得到泰便论出行，西南、乡里、陆行、春不利可回查[坤宫的泰](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=47)与[出行一栏](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=48)。若另取二十五除六能算出初爻动、之升，原题没写这一步。两题都是书中示例，未见事后记录。

## 最值得找的四天

据日本国立天文台的[历月表](https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/cande/caldb_s.cgi?gengo=b244&year=9&month=0&jg=2)和[节月表](https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/cande/caldb_s.cgi?gengo=b244&year=9&month=100&jg=2)，三月朔是公历1696年4月2日，清明是4月6日。初一至初四，历月已是三，按节序还在二。初五涉及交节时刻，暂不取。初十两种月数都得三。五月同理，初一至初五有辨别力。

试设三月初四午，固定子一、初四、午七。取三，上数八、总数十五，谦三之坤。取二，上数七、总数十四，蒙二之剥。**只需找到原书写的是八还是七，便用不着从断语反推月法。** 这一天是为了说明查找条件选出的，未计入史例。

全年的入节前整日依次为2、2、4、5、5、7、7、8、9、10、10、12天。先排除正月换年问题，余79天。脚本逐日试十二个时支，共948组。只换月数，上卦、下卦、动爻都改变。理由也简单，加数相差一，除八、除六的余位都不可能相同。

数据库按查询模式显示月干支。不能把历月页面初四的壬辰读成当天已交清明。其[编制说明](https://eco2.mtk.nao.ac.jp/koyomi/wiki/C2C0B1A2C2C0CDDBCEF12FC6FCCBDCA4CECEF1C6FCA5C7A1BCA5BFA5D9A1BCA5B9.html)交代了推算、校订和节名统一的做法。四个查询来自同一套表，仍需对读当年刊历。
