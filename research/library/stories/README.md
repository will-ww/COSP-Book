# 开源数据故事库

[在线阅读](https://will-ww.github.io/COSP-Book/#/stories) · [动手复算](https://will-ww.github.io/COSP-Book/#/stories?show=lab) · [下载全库](https://will-ww.github.io/COSP-Book/stories/COSP-Data-Stories.zip) · [来源与底表](../data/README.md)

首期 100 则，2026 年 12 月 22 日。DS01 至 DS30 沿用首版编号，DS31 至 DS100 为新增故事。每个主题的 20 则都有独立链接。详情页附读数、计算方法、适用范围、下一步可查的问题以及读本联读建议。按编号检索或保存选单，可以将结果导出为 JSON。

| 主题 | 从这则读起 | 公开稿 |
| --- | --- | --- |
| [开源人才成长](https://will-ww.github.io/COSP-Book/#/stories?topic=talent) | [DS29　学生没有回到原仓库，就不再贡献了吗？](https://will-ww.github.io/COSP-Book/#/story/DS29) | [talent.json](talent.json) |
| [企业协同](https://will-ww.github.io/COSP-Book/#/stories?topic=enterprise) | [DS53　补丁在发布前三天提出，为什么不能承诺新电脑已有声音？](https://will-ww.github.io/COSP-Book/#/story/DS53) | [enterprise.json](enterprise.json) |
| [全球技术依赖](https://will-ww.github.io/COSP-Book/#/stories?topic=dependency) | [DS70　同一个模型，什么时候既是下游又是上游？](https://will-ww.github.io/COSP-Book/#/story/DS70) | [dependency.json](dependency.json) |
| [中国开源贡献](https://will-ww.github.io/COSP-Book/#/stories?topic=china) | [DS81　Milvus 距全球百强只差多少？](https://will-ww.github.io/COSP-Book/#/story/DS81) | [china.json](china.json) |
| [人工智能与开源创新](https://will-ww.github.io/COSP-Book/#/stories?topic=ai) | [DS88　八张百强榜里，有多少模型只出现过一次？](https://will-ww.github.io/COSP-Book/#/story/DS88) | [ai.json](ai.json) |

## 核对故事

只使用 2026 年 12 月 21 日归档的 L614 / S71 全球报告、L615 / S72 中国报告及独立分级附件、L616 / S73 OpenDigger。报告全文和内部资料包保留在仓外。公开数据值可在 [stories.json](https://will-ww.github.io/COSP-Book/stories/stories.json) 查阅，[sources.json](https://will-ww.github.io/COSP-Book/stories/sources.json) 记录原件、底表和月表指纹。G04 与 C11、G05 与 C07 各自为同表，重合来源只计一次。

- 按 locators 中的 P 找从封面起算的 PDF 文件页，按 B 查网页段号。多份材料独立分页。中国报告中使用附录原表的内容按表号、字段和页内图示回查。表格中展示的精度可能低于原始数据。
- 核对观察期、平台、主体归属、是否去重和缺失情况，再使用 chart 中的数据。分组与条形图的每行是标签和值，表格的第一行是列名。测算、试算、原披露和实测分别标明。不得把模型关系当成部署、把账号当作不同自然人、把同期流量比当作同批采纳率。
- 在 C12 的 251 条记录中按完整模型标识匹配。DS27 先比较相邻月，再往前回查。DS88 统计各版本出现的月份数。DS89 比较首尾交集与全程交集。观察窗内首次出现不代表首次发布。DS10 等仓库故事按归档月键复算，缺失值留空。
- 故事 DS 与书目 L、来源 S 和论断 E 分开管理。读本联读只是选材建议。实际入稿仍须遵守[取证要求](../../README.md)，记录论断、原件、反例及审读结果。

## 增订

在对应主题 JSON 中追加新编号，保留旧链接。只提交适合公开的内容。先对照快照与统计口径，再运行[网站构建和测试](../../../site/README.md)。[构建程序](../story_library.py)检查编号、来源、页段、表号、月值、联读、可公开字段和部分关键复算。程序检查不能替代对原件和解释的审阅。更新快照时先保留前版、核对差异，勿用最新在线值覆盖历史数据。

构建会生成逐则 Markdown、[CSV 目录](https://will-ww.github.io/COSP-Book/stories/catalog.csv)、全库 JSON、来源清单和 ZIP。整包的 SHA256SUMS.txt 可用于核对解压文件。浏览器只在本机保存选单，不上传访问记录或内部原件。
