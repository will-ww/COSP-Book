# 数据与指标库

[专题首页](https://will-ww.github.io/COSP-Book/#/topic/data) · [指标字典](https://will-ww.github.io/COSP-Book/#/topic/data?tab=metrics) · [月度快照](https://will-ww.github.io/COSP-Book/#/topic/data?tab=monthly) · [模型索引](https://will-ww.github.io/COSP-Book/#/topic/data?tab=models) · [原表核对](https://will-ww.github.io/COSP-Book/#/topic/data?tab=verify)

读本中所有数据案例、数据故事及其图表只从下列三项取证。其他研究、报道和政策仍可供理解背景与核对原意。它们不能补齐本专题缺少的读数和观察事实。由此编写的 [开源数据故事库](https://will-ww.github.io/COSP-Book/#/stories) 单独存放在[故事目录](../stories/README.md)。故事与原始资料分别计数。

## 来源与版本

| 资料与原件 | 定位依据 | 时间与用途 |
| --- | --- | --- |
| L614 / S71　[2026 全球开源发展报告](https://github.com/will-ww/2026-GOSD-Report) | 编写组保存的中文精要版 v1.12 科协版，166 页，正文第 1 页对应 PDF 第 25 页。配套 GOSD-2026-Evidence.zip | 常规统计期为 2025 年 7 月至 2026 年 6 月。模型和专题表另看其各自的快照日期。 |
| L615 / S72　[2026 中国开源发展报告](https://github.com/will-ww/2026-COSD-Report) | 精要版 v1.0 电子查阅版，2026 年 12 月 9 日送审，152 页，正文第 1 页对应 PDF 第 18 页。配套 COSD-Data-v1.0.zip 和独立分页的 37 页 OpenGauge 索引 | 常规自然年实测截至 11 月 30 日，全年估计含 12 月。跨国比较沿用原表时段。 |
| L616 / S73　[OpenDigger](https://open-digger.cn/) | 14 份[官方说明](https://open-digger.cn/docs/user-docs/metrics/metrics-usage-guide)，[项目仓库](https://github.com/X-lab2017/open-digger)及按平台、仓库、指标锁定的 JSON | 2026 年 12 月 21 日归档。首批 7 个仓库、8 种指标，54 条序列、5,263 条月值。各序列的首末月不同。 |

报告 PDF 以原件指纹锁定。仓库提交只标记获取时的版本，可能与 PDF 版次有差异。只在对应底表与附件字节一致时列出该仓库的文件链接。公开目录只保存可公开的索引、数据、来源、页码与指纹。原件及全文在编写组资料包中单独保管。

## 查找和取证

1. 在 [registry.json](registry.json) 由表号查底表路径、行数、SHA-256 和固定版本链接。G 开头的文件在编写组资料包的 Data/GOSD 下，C 开头的在 Data/COSD 下。按 CSV 表头之后的数据行序计数。
2. 在 [metrics.json](metrics.json) 查定义、单位、方向与状态。29 项 OSDI 候选指标对照 G01 与 C01。18 项中国观察量按 C02 与 C03 关联到十个方向，保留建议条件。8 项 OpenDigger 指标按官方字段名定位。概念人数、账号估计和仓库月值分别使用。
3. 在 [monthly.json](monthly.json) 按平台、仓库、字段及月份取值。原始 JSON 在 Data/OpenDigger 下，地址为 https://oss.open-digger.cn/ 加同一相对路径。只提取截至 2026 年 11 月已出现的完整月键。缺值留空，显式零值保留。GitHub 的 torvalds/linux 未取得 issues_new 和 issues_closed 两条序列。Gitee 与 AtomGit 的同名仓库不可拼接。
4. 在 [models.json](models.json) 以完整模型标识查 2026 年 11 月 11 日的 889 条受评记录。页码指独立附件 L615-OpenGauge。C09 所列 13 个版本保留分项待核标记。[rankmonths.json](rankmonths.json) 记录 1 至 8 月各月的百强顺序，只有 [6 月冻结表](modelrank.json) 同时提供当月分值与派生数。模型许可、材料完整性和影响力分别核对。
5. [facts.json](facts.json) 保存六组读数和回查入口。G04 与 C11、G05 与 C07 分别为相同文件。共同的底表只能计作一项证据。数据可复算不代表它支持任何因果解释。
6. 拟用时按[研究规范](../../README.md)登记原件和论断。保留 L、S、E 编号、版本或快照、页段或表与行、平台和对象、期间、定义、单位、分母、计算步骤、可解释范围与反证。估计、试算、建议、实测和待核事项分别标注。证据不够就留空，禁止用模型生成或补齐观察、动机和结果。

## 复核与增订

在仓库根目录运行以下两条命令。第一条检查公开数据结构、来源、文件对应关系、分级与复算。第二条供持有已解压编写组资料包的人员离线对照原件，不上传或改写材料。

```sh
python3 -B research/library/build.py --check
python3 -B research/library/verify_data.py /path/to/unpacked-library
```

更新时保存新快照与差异，保留旧版定位，核对覆盖期、平台、字段含义和异常值，再调整相应校验与测试。不得用实时返回值覆盖报告原表。本站不在读者浏览时调用数据接口。
