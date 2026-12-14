# 《开源通识读本》撰稿与统稿

- 第二轮修订按[十四条正式审定候选稿](docs/constitution.md)试写，使用[章节工作单](docs/chapter-workbook.md)、[五篇版提示词手册](book/round2/prompts.md)和[概念分工](book/round2/concepts.md)。单章与选读路线分开核对，不用 AI 模拟代替真人试读，不预填审定记录。
- 第十一、十二条规定栏目取舍。章号、章名、必要解释与精简文献保留，特色模块与提示按需。六组 36 个概念各有一处主讲和一次后续应用，允许合用案例。
- 五篇版在仓库根目录运行 `python book/round2/tools/matrix.py --check` 和 `python book/round2/tools/outline.py --check`，核对概念分工与[试写框架](book/round2/outline.md)。涉及全书的变更见[修订记录](docs/editorial-history.md)。正式版本和生效日期待编委会确定。
- 回查或维护六篇版时，用[十二条](docs/constitution-v3.0.md)、[原工作单](docs/chapter-workbook-v3.0.md)和[原目录](docs/outline.md)。数据源为 `book/v3.0/data/baseline.json`，运行 `python tools/baseline.py --check` 核验。历史试读稿和视觉样页保持原貌。
