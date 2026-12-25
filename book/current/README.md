# 本轮编写与研究基线

[审议范围](decisions.md) · [十六章联读表](methods.md) · [卷首与卷末](front/README.md) · [目录](../../docs/outline.md) · [逐章工作页](../chapters/README.md) · [研究资料](../../research/README.md)

[第一轮正文评审](round1.md) · [工作本与版本核验](workbook.md) · [学术文献库](../../research/literature/README.md)

**先定问题，再找证据。** 读者需要辨认的对象，见[开源知识树与概念分工](concepts.md)。解释同一件事为什么会出现不同结果，见[开源学理脉络](figures/theory.svg)和[主讲矩阵](../../docs/theory-matrix.md)。[十三份样例](samples.md)示范概念与学理怎样配合。

## 当前底稿

[308 页合订本](workbook.md)与[三级目录](../../docs/outline.md)按 49 节、148 目编排。[版本清单](workbook.json)保留原件校验值、426 个书签、页码、正文文件和跨版关联。`parts[].chapters[].sections[].related` 按内容指向已有取材索引，用于查阅相关原件。修改章节、节题或目题时，核对清单、原件和正文页锚，并按[站点说明](../../site/README.md)复核。

## 247 页版编校数据

下列 57 节资料、取材表及研究分工使用原编号。对读当前正文时，请从 308 页版进入。

| 手工维护的来源 | 由工具生成的读本资料 |
| --- | --- |
| [篇章与逐节任务](data/outline.json) | [前版目录](../../docs/outline-247.md)、[16 章工作页](../chapters/README.md)、[57 节空白取材表](data/sections.csv) |
| [38 个核心概念、17 个联读词与 2 项工具](data/concepts.json) | [释义与分工](concepts.md)、[概念矩阵 CSV](data/concepts.csv) |
| [学理分工](data/theories.json) | [学理矩阵](../../docs/theory-matrix.md)、[学理矩阵 CSV](data/theories.csv) |
| [各章基本原理与方法](data/outline.json) | [前版联读表](methods-247.md)、[联读表 CSV](data/methods.csv)和各章的方法页入口 |
| [合讲与辨析](data/index.json) | 概念页末尾及相关章节的提示 |
| [来源](../../research/sources.json) 和 [论断](../../research/evidence.json) | [研究目录](../../research/catalog.md)与各章的材料入口 |

用电子表格读取 CSV 时，将节号及编号列按文本导入。概念矩阵的“初、主、用、提”分别对应初见、主讲、重点应用和其他提及。一章可有多种任务，详见各节。另以“联”标联读、“深”标回读、“工”标章内工具。学理矩阵仅标主讲。取材表请另存副本再填写，提交时将能公开的内容整理进研究记录。

## 同步与检查

`python tools/baseline.py --check --proof 文件路径` 核验当前 308 页版。核对前一印本可用 `--proof-247`。运行 `python research/library/build.py --check` 校验当前书稿的章节、目题与关联。

在仓库根目录使用 Python 3.9 或以上版本，无需安装第三方库。

```sh
python tools/baseline.py --chapter 5
python tools/baseline.py
python tools/baseline.py --check
python -m unittest discover -s tools -p 'test_baseline.py'
python book/print-baseline/check.py
python research/literature/catalog.py --check
```

第一行只预览。第二行按数据源刷新 27 份生成文件，不会写入正文。第三行只读核对分工、引用与生成文件。第四行检查错误数据能否被识别。第五行单独校验历史印样，输出该版 56 节与 36 个概念的统计。最后一行校验文献索引，材料变更时先去掉 --check 重新生成。

卷首文字、SVG、审议范围、样例和正文由作者维护。章题变动查目录、后记和相关工作单。概念或学理变动查序言、学理图、十三份样例、索引和跨章应用。通过新一轮数量或层级调整时，连同审议记录更新检查条件。各章的 manuscript.md 和人工编辑的研究记录均不由生成器覆写。
