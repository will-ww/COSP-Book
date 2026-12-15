# 《开源通识读本》第二轮修订 · 五篇版历史资料

**2026 年 12 月 14 日 · 正式审定候选稿及试写资料**

[十四条候选稿](../../docs/constitution-round2.md) · [简要修改说明](changes.md) · [新旧条款对照与审定记录](comparison.md) · [修订历史](../../docs/editorial-history.md)

2026 年 12 月 15 日起，本目录仅供回查。后续编写使用[现行 1215 宪法十二条](../../docs/constitution.md)、[现行工作单](../../docs/chapter-workbook.md)与[三级目录](../../docs/outline.md)。

| 用途 | 入口 |
| --- | --- |
| 核对篇章与原稿去向 | [五篇十六章框架](outline.md) · [48 节写作任务](data/逐节写作任务.csv) · [原 118 节去向](data/原118节去向.csv) |
| 阅读样章 | [第 1 章](samples/ch01.md) · [第 14 章](samples/ch14.md) · [第 15、16 章连读片段](samples/ch15-16.md) · [编校记录](samples/notes.md) |
| 组织起稿、节选试读、记录未决项 | [章节工作单](../../docs/chapter-workbook-round2.md) · [一页式自检清单](checklist.md) |
| 按任务起草和复核 | [五篇版提示词手册](prompts.md)，含 A 统筹、B 导读、C 十六章、D 试读审校、E 两份分工对照 |
| 核主讲和重点应用 | [六组 36 个概念](concepts.md) · [十六章矩阵](data/概念与章节矩阵.csv) · [概念源数据](data/concepts.json) |

在仓库根目录运行 `python book/round2/tools/matrix.py --check`，核对 A01、逐章任务和 E02。调整节号时先修订手册，核对应用问题，再去掉 `--check` 重建矩阵。运行 `python book/round2/tools/outline.py --check` 核对节题、选读导航、旧节去向和概念位置，去掉 `--check` 可重建试写框架与逐节分工。现行 1215 宪法的编写基线用 `python tools/baseline.py --check` 独立检查。

仓库沿用可编辑源稿和数据入库的方式。PDF 交互表单、Word 编校件与打印稿另行交付。
