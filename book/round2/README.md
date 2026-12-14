# 《开源通识读本》第二轮修订

**2026 年 12 月 14 日 · 正式审定候选稿及试写资料**

[十四条候选稿](../../docs/constitution.md) · [简要修改说明](changes.md) · [新旧条款对照与审定记录](comparison.md) · [修订历史](../../docs/editorial-history.md)

编委会尚未确定正式版本与生效日期。这里按候选稿同步五篇版试写资料。[六篇版十二条](../../docs/constitution-v3.0.md)和[原目录](../../docs/outline.md)保留原有章号。

| 用途 | 入口 |
| --- | --- |
| 组织起稿、节选试读、记录未决项 | [章节工作单](../../docs/chapter-workbook.md) · [一页式自检清单](checklist.md) |
| 按任务起草和复核 | [五篇版提示词手册](prompts.md)，含 A 统筹、B 导读、C 十六章、D 试读审校、E 两份分工对照 |
| 核主讲和重点应用 | [六组 36 个概念](concepts.md) · [十六章矩阵](data/概念与章节矩阵.csv) · [概念源数据](data/concepts.json) |

在仓库根目录运行 `python book/round2/tools/matrix.py --check`，核对 A01、逐章任务和 E02。调整节号时先修订手册，核对应用问题，再去掉 `--check` 重建矩阵。旧版继续用 `python tools/baseline.py --check` 独立检查。

仓库沿用可编辑源稿和数据入库的方式。PDF 交互表单、Word 编校件与打印稿另行交付。
