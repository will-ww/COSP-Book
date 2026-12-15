# 《开源通识读本》大榕书 · 全书视觉基线评审稿 v3.1

**2026 年 12 月 13 日 · 视觉评审稿。** 本目录保存当时的卷首、六篇导读、二十章首页与视觉规范。旧样页供版式与图形参考。后续撰稿与合稿以[现行编写宪法](../../docs/constitution.md)、[目录](../../docs/outline.md)和[工作单](../../docs/chapter-workbook.md)为准。

本目录重建的是原六篇视觉样页。现行五篇十六章、55 节的分工见 [v3.2](../v3.2/README.md)。复现原始评审样页可查看[当时的源稿与数据](https://github.com/will-ww/COSP-Book/tree/f724ba9d22fd03d8b669e8312eb06819878b9d0f/book/v3.1)。

## 评审入口

[42 页离线试读版](output/COSP_开源通识读本_卷首六篇与20章首页_离线试读_v3.1.html)下载后可直接用浏览器打开。第 15 页读第一篇导读，翻到第 16 页即可看到第一章首页。也可从[知识树](pages/reader/tree.svg)、[概念矩阵](pages/reader/matrix.svg)或[导言十问](pages/reader/questions.svg)开始。

| 篇 | 导读 | 本篇第一张章首页 |
| --- | --- | --- |
| 认识开源 | [从三张地图认识开源](pages/reader/part1.svg) | [第 1 章](pages/brand/ch01.svg) |
| 理解价值 | [从项目说明看开源的价值](pages/reader/part2.svg) | [第 5 章](pages/brand/ch05.svg) |
| 读懂治理 | [十个人赞成，为什么要分两栏记票？](pages/reader/part3.svg) | [第 9 章](pages/brand/ch09.svg) |
| 中国实践 | [电脑已经发布，项目为何才“毕业”？](pages/reader/part4.svg) | [第 12 章](pages/brand/ch12.svg) |
| 人工智能与开放创新 | [模型能下载，手头的设备带得动吗？](pages/reader/part5.svg) | [第 15 章](pages/brand/ch15.svg) |
| 公共政策与行动 | [投了 19.5 万欧元，怎样看成效？](pages/reader/part6.svg) | [第 18 章](pages/brand/ch18.svg) |

[视觉规范](pages/brand/vis1.svg) · [篇图记](pages/brand/vis2.svg) · [版心与用色](pages/brand/vis3.svg) · [概念图标](pages/brand/vis4.svg) · [主讲样页](pages/brand/vis5.svg) · [重点应用样页](pages/brand/vis6.svg) · [导读取材](pages/brand/vis7.svg) · [二十章首页索引](pages/brand/vis8.svg)

## 试读与重建

仓库保留离线 HTML、可编辑单页及生成程序。四份 PDF 在本地重建，按全书惯例单独交付。

| output 目录中的文件 | 作用 |
| --- | --- |
| 全书试读 PDF，42 页 | 封面与卷首 14 页，六篇导读及二十章首页按书序穿插，末尾两页列 18 项资料。第 15 页为第一篇导读，第 16 页为第一章首页 |
| 卷首与六篇导读 PDF，22 页 | 第 15 至 20 页连读六篇。篇号和章号可用于排版。章名、矩阵标记链接到相应详目 |
| 六篇导读单页合辑 PDF，6 页 | 每篇一张，方便拆用。读图注可打开本篇一项主要资料，完整资料见样书末尾 |
| 视觉规范与 20 章首页母版 PDF，28 页 | 前八页为规范与示例。第五、六页演示 01-1 从主讲到应用，第八页是可点击的章首页索引 |
| 离线试读 HTML，42 页 | 下载后直接用浏览器打开。目录、矩阵、节号、概念编号可导览。只有打开外部资料才需联网。字形随设备变化，版面请以 PDF 为准 |

全书试读版的简目先连到详目，详目的章名再连到章首页。也可以直接点击导读底部的章号、导言十问的节号、矩阵的标记或概念速查中的主讲节与应用节。章首页点击篇图记返回本篇导读，右上角书名返回简目。母版册中的同一位置返回母版索引。

## 首次生成 PDF

从仓库根目录开始，在 Linux 或 WSL 中使用 Python 3.10 或更高版本。系统需安装 Fontconfig、Noto Serif CJK SC、Noto Sans CJK SC 的常规及粗体，以及 Liberation Serif 和 Sans。可将环境变量 `COSP_CHROME` 设为本机 Chromium 的可执行文件路径，跳过浏览器安装。

```sh
cd book/v3.1
python -m pip install -r requirements.txt
python -m playwright install chromium
python tools/book.py --from-svg
```

这会直接从本次送审的 50 张 SVG 重建分册和试读合卷，保留单页中的手工调整。后续命令均在 `book/v3.1` 目录中执行。

## 写好一章后怎样接入

把该章正文放入 [body](body/README.md)，按 `ch01.pdf` 至 `ch20.pdf` 命名。正文从第一节开始。运行下面的命令，即可把已有正文接在对应章首页之后。合稿另存，其余章节仍可继续排入。

```sh
python tools/bind.py
```

建议只在样书合稿中调整总页码。卷首采用小写罗马数字，篇首用篇号，章首页用章号。印厂定稿前按实际装订方式处理内外口、出血、连续页码、色彩和封面。

## 可复用的图版

| 位置 | 用法 |
| --- | --- |
| `pages/reader/` | 22 张 SVG。导读依次为 part1 至 part6。tree、matrix、gloss1、gloss2 是知识树、章节矩阵和概念速查 |
| `pages/brand/` | vis1 至 vis8 为八张规范页，ch01 至 ch20 各为一张实际章首页 |
| `art/parts/` | 新增六枚篇图记。读者看图记与书口签辨认篇章 |
| `art/concepts/` | 前版 36 枚原始矢量图标，沿用编号、名称与分枝色。index.svg 是带主讲和应用节号的整版索引 |
| `art/` | COSP 正反白标志、书印、机构标志、源小榕与源小白、树形图、三张地图和封面原图 |
| `data/` | 图表底表与资料清单。编写分工、逐节任务与矩阵沿用 [v3.0 数据](../v3.0/data/) |
| `tools/` | 版式与生成程序。front 管卷首，openers 管篇导读，chapter 管章首页，brand 管规范，folio 管字体、色值与绘图，edition、book 和 bind 生成成品与导航 |

SVG 页面采用 198 × 280 mm 尺寸。文字是可编辑文本，矢量图形可分别调整。封面保留源小白和源小榕共读的 [PNG 原图](art/cover.png)，839 × 1210 像素。按全高 280 mm 计算约 110 ppi，送印前换用同版高清原稿。书名、机构标志、吉祥物、项目名称及标识沿用既有图稿，各自权利归原权利人。

## 怎样修订

- 文字和数据长期维护建议修改相应脚本或底表。章节、节题和概念关系直接读取 [v3.0 基线数据](../v3.0/data/baseline.json)。原 13.7 的附录安排见该节的写作任务。重建模板从六篇版数据统计节数，已更新卷首导航和“小白问”的名称。使用 `--from-svg` 时保留所选样页当时的文字。
- 视觉设计师可在矢量编辑器打开 SVG，保留 1980 × 2800 的 viewBox 并保存为普通 SVG。跳转区域在同一目录的 menu.json 中，以 0.1 mm 为单位。若调换页面元素的位置，同步调整对应区域。
- 直接修改 SVG 后用 `python tools/book.py --from-svg` 重新导出。运行不带参数的命令会按模板再生单页并覆盖这些手工改动。两条路线可按项目需要任选。
- 样书每页图文与数字均可在本地阅读。查实投票、产品公告、评测和投入的时间与适用范围，请读资料原文。前两篇底表沿用既有 GOSD 材料。第三至六篇数字见 observations.json。若更新图表，须同时核对地图点位、单位、文中比较值、来源链接与日期。

```sh
python tools/book.py
```
