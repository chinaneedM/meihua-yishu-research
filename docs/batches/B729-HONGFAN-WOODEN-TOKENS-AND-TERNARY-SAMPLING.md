# B729 十二木棋与三元抽样

B729基线a93b9238c17258212a069a5bcd5644a133dc2dd9/tree 7c3f858dd2776fe5fd1eaf14a109cdd4711a5725，双CI50648761456/50648761440 success，job156285271406实读R3/R4及3219页PASS；1529路径、1849来源、89开放、四P0、NEXT匹配。Q0085/Q0086新增3来源、重核/访问记录4。NA06382卷三明确十二木三类各四、阳阴1/2、2/3、3/1，杂取八、二纵四横；熊宗立筮仪则木棋记揲蓍数，韩万锺辑本所引李氏及评说明确以木代蓍、仰覆与直接取八，历史归属和不同用法不混同。NGJ洪范图解及宋元学案另有录文，前者潜一之二但图符OCR失真，后者名表疑漏，均非原页。现代模型按12枚有标签棋均匀无放回有序取8，独立公平翻面；DP全枚举6561数列，物理等权微态5109350400，全部数列可达但权重40320至905472，单次数字边缘均匀而两次同数概率7/22而非独立的1/3；全阳面固定候选仅4830种数列，均匀有放回公平翻面则6561等概率。原生三元与双面二元+三类器物身份构成的派生三元不等价；同一数字可对应不同阴阳及器物身份，若占法用阴阳面便不得删去。模型均为明确假设非手抽实测、非古代明定概率，不证明预测有效或历史同源。黄宗羲直链及NCL原PDF失败，冬图与81名原页未补，完整历史NEXT保留未逐项语义重审。

## 证据

- MH-S-1850：turn319203view0 L8–46；李氏释以木代蓍，仰阳覆阴，四列上纲下目；另有评者反驳仅记数，强调两面数与直接取八，故须区分评说与筮仪的记数用途。录文存在识别误字，未取得原页。
- MH-S-1851：turn202487view0 L727–802,984–1028；重见木棋三组、阳阴面、取八及纲目编排，潜一之二、守一之三等线索；图符OCR严重失真，不可作为原图或完整符号校勘。
- MH-S-1852：turn319203view2 L283–290,310–467；后世汇录同时列揲蓍、十二木棋及名数表，非独立蔡沈原稿。名表录文部分疑误或缺名，不能据此定全表。
- MH-S-1848：turn922820view0 L217–247；三类各四木，阳阴分别1/2、2/3、3/1，杂取八余四，二纵四横；后注提到阴阳面及年月日时；原文不规定独立公平翻面或均匀抽取。
- MH-S-1839：turn845708view0 L29–41；熊宗立解本筮仪明确取对应数棋作纲，木棋记数；八操四会后用八余四。与直接抽棋的生成机制分别保存。
- MH-S-1847：turn845708view1；本轮直链失败，保留B728既有录文，不计新读。
- MH-S-1837：turn202487view1；本轮PDF直链访问失败，不计原页。

## 数学复算

{"status":"conditional combinatorics, not historical or physical probability verification","faces":[[1,2],[2,3],[3,1]],"inventory":[4,4,4],"draws":8,"total":5109350400,"observed":5109350400,"support":6561,"min":40320,"max":905472,"min_example":{"word":"11111111","weight":40320,"p":0.000007891414141414141},"max_example":{"word":"11122233","weight":905472,"p":0.00017721861471861473},"examples":[{"word":"11111111","weight":40320,"p":0.000007891414141414141},{"word":"12312312","weight":905472,"p":0.00017721861471861473}],"fixedSupport":4830,"fixedTotal":19958400,"pairWeights":[{"word":"11","weight":56},{"word":"12","weight":60},{"word":"13","weight":60},{"word":"21","weight":60},{"word":"22","weight":56},{"word":"23","weight":60},{"word":"31","weight":60},{"word":"32","weight":60},{"word":"33","weight":56}],"pairEqual":0.3181818181818182,"pAllSame":0.000023674242424242424,"entropy":12.654675321576589,"uniform_replacement_entropy":12.679700005769249,"assumptions":["uniform ordered draws of labeled tokens without replacement","independent fair face choices","fixed-face alternative all yang","replacement alternative independent draws"],"algorithm":"DP state remaining multiplicities, transition multiply by remaining eligible labeled tokens","limits":"No verified empirical distribution, actual physical token sample or predictive outcome."}

## 下一步

B730继续Q0085/Q0086：从B729木棋两面与三类器物身份出发，检验保留阴阳面的六状态编码与数值三态投影之信息差、年份月份日时角色及相依性；追索韩万锺辑本原页和李氏注归属、范数81名异文、冬图原页；比较太玄三分、周易阴阳及二生三多值候选，不混同史实与数学假设。四P0、历史NEXT、私人主线及软件冻结保持。
