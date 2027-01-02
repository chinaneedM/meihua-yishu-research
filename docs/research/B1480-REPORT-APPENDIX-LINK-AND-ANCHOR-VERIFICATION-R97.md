# B1480｜正式审计报告附件链接与锚点存在性核验 R97

状态：PARTIAL；last_completed_batch仍为B1479。本批只核对R93报告候选中明确列出的Markdown附件路径是否存在于当前main，并确认R96、R95后续追加记录的可追溯性；不新增来源、原页覆盖或文献结论。

## 一、核验对象

报告：docs/research/B1480-FORMAL-AUDIT-REPORT-CANDIDATE-R93.md

按正文及附件索引提取的13个Markdown路径，均已在当前main成功读取：
1. docs/research/B1480-SIXTEEN-ITEM-FOUR-WITNESS-LEXICAL-DIFFERENCE-MATRIX-R85.md
2. docs/research/B1480-HOUSEHOLD-REFERENCE-TRIGGER-VS-CALLED-PROCEDURE-ADJUDICATION-R84.md
3. docs/research/B1480-HWASEONG-PAGES-15-18-DIRECT-IMAGE-REREAD-R81.md
4. docs/research/B1480-HWASEONG-KEY-VARIANTS-FOUR-WITNESS-DIRECT-CROSSCHECK-R82.md
5. docs/research/B1480-HWASEONG-PERSON-AND-DIRECTION-LEXEME-DIRECT-CROSSCHECK-R83.md
6. docs/research/B1480-FOUR-WITNESS-LOCATOR-BINDING-REVALIDATION-R87.md
7. docs/research/B1480-WITNESS-COUNT-AND-MATRIX-LABEL-CORRECTION-R89.md
8. docs/research/B1480-NDL-KYUSHU-IMAGE-ENDPOINT-ACCESS-RECHECK-R90.md
9. docs/research/B1480-CLAIM-TO-EVIDENCE-BINDING-MATRIX-R91.md
10. docs/research/B1480-FINAL-AUDIT-EDITORIAL-CONSOLIDATION-R92.md
11. docs/research/B1480-INTEGRATED-REVIEW-STATUS-R93.md
12. docs/research/B1480-REPORT-CANDIDATE-CONSISTENCY-AUDIT-R95.md
13. docs/research/B1480-PRIMARY-SOURCE-NOTE-ANCHOR-RECHECK-R96.md

结果：13/13路径存在并可读取；未发现断链。报告正文中R95、R96追加章节与各自独立记录均可追溯。

## 二、核验限制

- 本检查证明文件路径存在、当前main可读，不证明每个文件中的所有引文、历史陈述或转录内容正确。
- 报告的外部IIIF URL属于馆藏资源入口，不纳入本轮Markdown附件路径存在性检查；R90已记录当前工具不能取得图像字节。
- R81—R83仍为华城同一扫描500px预览复读；R42/R44仍限于各自记载的物理页；R87仍仅为四个结构化定位窗口64/64。
- 本轮不新增物理见证、独立谱系或历史页覆盖。

## 三、报告附件索引补充建议

R93第十节附件索引列至R93综合状态，后续追加的R95、R96章节已有独立文件，但未列入该节主索引。为方便读者按报告顺序查证，应将下列两项补入主索引：
- R95定稿候选事实一致性审计：docs/research/B1480-REPORT-CANDIDATE-CONSISTENCY-AUDIT-R95.md
- R96原页复核记录锚点再核：docs/research/B1480-PRIMARY-SOURCE-NOTE-ANCHOR-RECHECK-R96.md

## 四、结论

R93候选当前明确列出的13个Markdown附件路径均存在并可读取。发现一项轻微索引完整性改进：R95、R96独立记录应加入第十节附件清单。本批不改变研究结论和B1480状态。

下一步：追加R95/R96至R93附件索引，更新report blob与checkpoint绑定；然后只在精确HEAD Actions状态变化时复核。B1480保持PARTIAL，不推进last_completed_batch，不启动B1481。
