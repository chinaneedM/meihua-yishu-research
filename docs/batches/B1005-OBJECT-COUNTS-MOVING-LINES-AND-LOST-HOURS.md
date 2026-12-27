# B1005｜九件东西，取爻时还算九吗

[《谚解》物理76](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=76)大字说「却以卦數時數總除取爻」。[77](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=77)小字把「卦数」说得更具体，是「物ノ數ニテ得タル卦ノ數」。**按这条注，九件先得乾一，取爻时用一加时。** 但下卦本身没有办法验证这一步。

[原页和缺时复算](../OBJECT-COUNTS-MOVING-LINES-AND-LOST-HOURS-B1005.json) · [检验脚本](../../scripts/audit-object-count-and-hour-b1005.py) · [B989鸟数与方位](B989-BIRD-NORTH-VARIANTS-AND-PACKAGE-REVIEW.md)

## 三个动作不能挤成一个“总数”

1. 物多去八取余，定上卦。
2. 物数加时，定下卦。先减八再加时，与直接加时后按八取卦，结果相同。
3. 所得的上卦数加时，按六取爻。此时少了八，通常会改变动爻。

另见[东北图39](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22641%2FTHKK-22641-0039.tif/full/max/0/default.jpg)、[图40](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22641%2FTHKK-22641-0040.tif/full/max/0/default.jpg)。到[声音占](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=78)已经另起一题，用的是总数一词。不能为省事把两段换成同一句。

小注还让读者往后查鸟占。[202](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=202)至[203](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=203)讲只数，多时八八去，所余作卦。[204](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=204)、[205](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=205)把方位、起卦的声音和断吉凶的声音分开。[206](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=206)另谈名义，[207](https://upload.wikimedia.org/wikipedia/commons/a/a0/CNTS-00047693312_心易梅花數諺解大全.pdf#page=207)转听声音。没有在这几页找到超过八只、列明加数又算到动爻的实例。若下卦已按来方定，不能用下文的加时模型反推。

## 《掌中指南》所说的「物之数」指哪一个数

卷三《物ノ見數占例》可对照东北[61左](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22644%2FTHKK-22644-0061.tif/full/max/0/default.jpg)至[62右](https://touda.tohoku.ac.jp/iiif/2/public%2Flibrary%2Fkano%2Fkokusho%2FTHKK-22644%2FTHKK-22644-0062.tif/full/max/0/default.jpg)、早稻田[55左](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=55)至[56右](https://upload.wikimedia.org/wikipedia/commons/a/a7/WUL-bunko31_e1376_聚類参考梅花心易掌中指南.pdf#page=56)、国立公文书馆[53左](https://upload.wikimedia.org/wikipedia/commons/f/fa/NAJDA-194-0043_聚類参考梅花心易掌中指南1.pdf#page=53)至[54右](https://upload.wikimedia.org/wikipedia/commons/f/fa/NAJDA-194-0043_聚類参考梅花心易掌中指南1.pdf#page=54)。八为坤，多于八去八取余，另加占时作下，随后写「物ノ數ト合テ六拂」。这里还要查「物之数」指起初所数还是刚才用于取卦的数。未见超八的中间数，先不替它选一种。

## 如果书页缺了时辰

下面都是人为设计的检验，物数九，上乾，时数限定子一至亥十二。只比较原数加时、卦数加时两种取爻法。

|已知|原数加时|卦数加时|能否分开|
|---|---|---|---|
|九件、子一|10，履四之中孚|2，履二之无妄|能|
|九件、只留履四|子一，合10|申九，合10|不能|
|九件、下坎|辰五，合14，讼二之否|辰五，合6，讼上之困|保留动爻就能|

第三行中，九加时要在除八后余六，十二个候选里只有五。第二行下兑却容许一或九，正好抵消两种加数相差的八。

在物数9至16、时数1至12的96种组合中，固定原时，两法全部异爻。遮去时数，从原数法生成的96题中有32题能让卦数法换一个时数后复现。物数17至24亦为32题，换时的方向相反。到25至32，相差二十四，同一时数也分不开。

检索时先保留物数、下卦、动爻和取下卦的方法。缺了时辰，仍可先列出能得到这一下卦的时数。若连物数都只抄成「乾」，这个检验就失去了起点。
