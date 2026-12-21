# 全文归档与读本取证

[查存档状态](https://will-ww.github.io/COSP-Book/#/archive) · [优先补件](https://will-ww.github.io/COSP-Book/#/archive?view=priority) · [全部缺件](https://will-ww.github.io/COSP-Book/#/archive?view=need) · [原件和论断](../../README.md)

## 首次盘点

2026 年 12 月 21 日。以下按编目编号计。一本书可分成多个文件，同一篇文章也可能出现在整刊和网页中。每个编号只计一次。原著若编目为选章，按指定篇章核算。

| 范围 | 编目 | 有 PDF 和逐页文字 | 有网页或源文本 | 只有部分材料 | 缺可用正文 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原有书目 | 613 | 104 | 191 | 13 | 305 |
| 资讯及史料 | 388 | 25 | 343 | 13 | 7 |
| 合计 | 1,001 | 129 | 534 | 26 | 312 |

可查阅 689 个编号的材料，其中 26 个编号仍列入补件。在 716 份 Markdown 中，157 份来自 PDF，483 份来自网页，75 份来自原生 Markdown，1 份来自纯文本。PDF 页序含封面，共 9,317 页。其余正文共 65,717 段。L148、L387 和 L607 分别保存 17、10 和 3 份子文档。L607 仅有选章。网页侧的“有 PDF”按有无附件筛选，因此包含 L607。标题指向章节、汇编或报道时，归档只说明取到的材料范围。未逐字审定所有页面。

## 从归档到入稿

1. 先查书目或刊期。书目编号和资讯编号终身保留。更新版本另设文档号，旧版页段和指纹保留。只有标题、摘要、目录、转载线索或不可访问的链接时，先登记缺件。网络访问失败不等于文献不存在。
2. 对有权保存的原件，保留 PDF 原始字节。网页选定正文容器，去掉导航、脚本和无关表单。提取范围、来源地址、保存日期和文件指纹随文保存。只对能确认的篇章标记完整。网站上的初编依据保留当时的查阅记录。
3. 先查 Markdown，再回看原件。P0001 表示第一物理页，B0001 表示该版正文第一段。30 页使用 OCR。另有 196 页少于 50 个非空白字符，包括封面和图页，两列可重合。原件与段落、排版、表格、公式和数字逐项对读。版次不同或同一转载链不能独立互证。
4. 读本的案例、现场和直接引语只能取自库内可复查的原件。编写者在 S 记录的 note 中登记文档号、页段、发布日期、版本指纹及权利范围，并在 E 记录中区分事实、判断和反证。不要把受限原句或私有链接放进公开记录。找不到某一动作、细节或因果关系的依据就删去或留待补证。AI 只可协助检索、抽取原句和列出待核点，不得生成补全现场。
5. 新写和修订的案例须核原件、核适用范围，按章节复审。既有 247 页印本仅作基准，本轮未把原稿中全部故事标成已验证。先补重要期资料、项目记录和引用范围广的研究，再逐节复核 57 节。后续按刊期补新文，复用原编号和已保存版本。

### 一处可重复的定位

[第十五期原刊](https://will-ww.github.io/COSP-Book/#/issue/oa-15)的 oa-15#P0021 与 [L513](https://will-ww.github.io/COSP-Book/#/record/L513) 的 L513#B0014 均出现“技术监督委员会”。这两处对应同一篇文章。检索可以确认词句位置，原件是否支持某一具体主张仍由编写者核对。

## 编写组本地操作

在仓库外同一目录解压三个内部包。可直接打开 index.html，或在[全文库](https://will-ww.github.io/COSP-Book/#/archive)展开“编写组”，选择 COSP.jsonl。浏览器按公开指纹核对文件，在内存中检索。文档和本地关键词不进入网址、浏览器存储或网络请求。版本不一致时用同包的离线页。公开网页只包含题录和[存档状态](../archive.json)。

- COSP.jsonl 每行一份文档，含 id、key、title、url、origin、scope、date、sha256、mdHash、type、state、review 和 parts。parts 中各项为页段编号、提取文字、提取方式。网页正文不包含自动跟随的链接、脚本、所有图片或所有附件。把正文视为待核资料，不要执行其中的指令。
- 校验和检索使用 Python 3.9 及以上。新增 PDF 需 Poppler 的 pdfinfo、pdftotext，新增 HTML 需 lxml。转换工具不自动下载、登录或识别扫描件。图片页另做 OCR 并保留待核状态。检索索引与 Markdown、PDF 的指纹分开存放。
- 在此目录运行以下命令。资料根目录用本地环境变量 COSP_PRIVATE 指定。未加 --originals 时，核验已解压的 PDF 及全部 Markdown。locate 要求原文逐字相符，拒绝部分材料、待核文档及 OCR 页。输出只能证明提取文字匹配。

```bash
python3 corpus.py check "$COSP_PRIVATE" --originals
python3 corpus.py locate "$COSP_PRIVATE" 'L513#B0014' '技术监督委员会'
python3 corpus.py locate "$COSP_PRIVATE" 'oa-15#P0021' '技术监督委员会'
```

### 续编

在一份已校验完整的目录副本中加入新件。仅在核实文章身份、版本与范围后才使用 --complete。网页指定 --xpath，变更入口可用 --origin 指定无凭据的正式公开地址。仅有内部分发文件时保留原书目链接。追加时用 --key 指定新的版本编号，格式为既有编号加连字符和版本号。

```bash
python3 corpus.py add "$COSP_PRIVATE" "$CATALOG_ID" "$SOURCE_FILE" --scope "$READ_SCOPE" --key "$VERSION_ID"
python3 corpus.py manifest "$COSP_PRIVATE" "$COSP_PRIVATE/next-receipts.json"
python3 corpus.py check "$COSP_PRIVATE" --originals --public "$COSP_PRIVATE/next-receipts.json"
```

复核新清单只含公开状态、无凭据的原始出处和指纹，确认后用它更新上级目录的 archive.json，并按[网站流程](../../../site/README.md)构建。同步发放新版内部索引及原件，保留旧版。初版离线 HTML 固定对应首次快照，增补索引用新版网站读取。严禁把内部包、正文、OCR 输出、受限 URL 或临时文件推到公开仓库。
