# 开源通识读本 · 全球视野下的中国开源之路

**COSP v1.0　卷首与第一章　2026 年 12 月 12 日**

> 本目录保留 v1.0 样书和同期规划，供回查和重建。新稿按已通过评审的 [v3.0 编写基线](../v3.0/README.md)和[六篇二十章目录](../../docs/outline.md)撰写。

这里保存当时的五篇十五章规划和首章的可重建样书。纸本用印刷页码引用，批注稿保留对照页。样书可用于试读和打样。

封面与扉页采用[大榕书 · 榕下共读](../../brand/README.md)视觉方案。书稿仍为 v1.0，目录、教学手册和反馈表继续沿用原页码。

## 阅读和使用

- [卷首与第一章](卷首与第一章.md)适合在 GitHub 直接阅读。也可以下载本目录后离线打开 `index.html`。为保证本地阅读，保留 `art/` 和 `style.css` 的相对位置。
- [教学与评审手册](第一章教学与评审手册.md)和 `plan.html` 收录一课时安排、参考解法、案例讨论及后续章节写作说明。请将审阅意见逐条填入[试读反馈](试读反馈.csv)，再统一回填到源稿。
- [编写宪法](编写宪法.md)给出选材和验收原则。[图版使用说明](rights/使用说明.md)列明标识来源、照片许可及处理方式。用正式名称引用文件和机构，保留历史材料原署名。

| 查阅处 | 教学内容 |
| --- | --- |
| i—iv | 题名、编写单位、简目与详目。后续章节不虚拟页码。 |
| v—vii | 从一位维护者进入前言。学习辅导给出三种读法，三张地图引出开发者、贡献和项目。 |
| 1—4 | 区分手机系统和开源项目。结合相机剖面、Linux 家族与 Oniro 解释何为上下游。 |
| 5—8 | 看一次真实的文档修正、两组协作记录和移动云的参与，区分共同维护、产品承诺与项目捐赠。 |
| 9—12 | 从政策与基金会双行年表到武汉与德国的实例，再看政务成果与人工智能的开放条件。 |
| 13—16 | 目标回顾、术语、例题、深圳政策讨论、电鸿综合案例、文献与推荐阅读。 |

## 复核 v1.0 版

[全书目录](data/全书目录.csv)、[逐节写作任务](data/逐节写作任务.csv)、[知识点分布](data/知识点分布.csv)和[每章的数说开源](data/十五章数说开源.csv)需相互核对。后续十四章所列数据是查证线索，早期样稿页码只用于追溯。第 1 章的文献按 31 个编号归组，[原件表](data/参考文献与原件.csv)逐条列出链接。数据表保留原资料的时间、对象和单位。

维护源稿时编辑 `tools/front.py`、`tools/chapter.py`、`tools/end.py`、`tools/sources.py` 和 `tools/plan.py`。五篇十五章名称及小节标题由 `tools/core.py` 维护。正文内引用、各页知识点和图表数据应与 CSV 同步修订。`index.html`、`plan.html`、两份阅读用 Markdown 和全书目录 CSV 是生成物，请勿只改其中一份。章节结构有变化时，更新 `tools/audit.py` 内相应的预期值。

## 构建与自检

在本目录下执行。使用 Python 3.11 或更新版本、Noto Serif CJK SC、Noto Sans CJK SC、Liberation Sans 和 Liberation Serif。命令适用于装有对应字体的 Linux 环境。重建封面需要 Inkscape。已有 Chromium 时可用环境变量 `CHROMIUM` 指定可执行文件。

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python tools/cover.py
python tools/book.py
python tools/plan.py
python tools/extract.py
python tools/print_pdf.py index plan
python tools/word.py ../out
python tools/audit.py
```

`../out` 为阅读版、教学手册和 Word 批注稿，`../qa` 为中间文件和页面余量。只查排版可执行 `python tools/print_pdf.py quick index plan`。浏览器与字体版本会影响折行。自动检查之外，应打开成品核对跨页图、术语、文献与正文的对应关系。

## 生成印前文件

封一提供成品和带出血两个尺寸。书名、标志和书印可分别编辑，榕树插画是内嵌 PNG。修改时请使用[源图与生成程序](../../brand/README.md#编辑与检查)，保留 `art/banyan.png` 与 `art/editable/` 的相对位置。封面更新后先用 Inkscape 和上面的命令重建，再在仓库根目录执行 `python tools/sync.py` 和 `python tools/check_brand.py`。其他图版改动后同步更新同名预览图。生成阅读稿并核好页序后，在装有 Inkscape、Poppler 的 pdftocairo 和 pikepdf 的环境中执行以下命令。

```sh
python -m pip install pikepdf
python tools/prepress.py
```

如本机 sRGB 配置文件不在脚本的默认位置，先用环境变量 `SRGB_ICC` 指定。输出在 `../press`，含 204 × 286 毫米的封一及 198 × 280 毫米的 24 页内文。内文首张为半扉，后面与阅读版同序。印前 PDF 文字转曲，保留 sRGB 色彩与单黑正文。纸张与输出条件确定后再由印前人员按目标 ICC 做分色、打样和拼版。贴近装订处的图文请以实际装订样确认。
