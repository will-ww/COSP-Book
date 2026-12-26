# 开源知识库 · Open Source Atlas

[开源数据故事库](https://will-ww.github.io/COSP-Book/#/stories)　·　[互动复算](https://will-ww.github.io/COSP-Book/#/stories?show=lab)　·　[全库下载](https://will-ww.github.io/COSP-Book/stories/COSP-Data-Stories.zip)

专题、来源档案、全站检索和章节页均能进入故事库。详情页使用固定地址，例如 [DS88](https://will-ww.github.io/COSP-Book/#/story/DS88)。阅读选单仅保存在当前浏览器。构建时由 [story_library.py](../research/library/story_library.py) 校验[五个主题的公开稿](../research/library/stories/README.md)，导出 Markdown、JSON、CSV 和 ZIP，并复制 stories.js、stories.css。页面只使用已归档的静态快照。

[数据与指标库](https://will-ww.github.io/COSP-Book/#/topic/data)　·　[指标字典](https://will-ww.github.io/COSP-Book/#/topic/data?tab=metrics)　·　[仓库月度数据](https://will-ww.github.io/COSP-Book/#/topic/data?tab=monthly)　·　[模型索引](https://will-ww.github.io/COSP-Book/#/topic/data?tab=models)

数据专题在首页、专题导读和 L614 至 L616 档案中可达。检索和导出使用构建时的[固定快照](../research/library/data/README.md)，不依赖上游实时接口。导出保留版本、表号、单位或定位信息。全文库兼容首轮和本次两个指纹，首轮索引不含数据专题的 17 份新文档。

[全文库与补件](https://will-ww.github.io/COSP-Book/#/archive)　·　[优先查找](https://will-ww.github.io/COSP-Book/#/archive?view=priority)　·　[全部待补](https://will-ww.github.io/COSP-Book/#/archive?view=need)

编目编号连接书目、资讯与[存档状态](../research/library/archive.json)。公开站点不发布内部文档。编写组可选择与当前清单对应的本地 COSP.jsonl。文件指纹匹配后，在浏览器内存中按原文或页段检索，刷新或清除后移除。公开清单导出只含所选题录与保存情况。[完整说明](../research/library/fulltext/README.md)列出续编和校验步骤。

[开源资讯](https://will-ww.github.io/COSP-Book/#/news)　·　[资讯源列表](https://will-ww.github.io/COSP-Book/#/sources)　·　[开放原子《开源态势洞察》历期](https://will-ww.github.io/COSP-Book/#/news?source=oa)

资讯列表按来源、刊期、刊型、语言、跟踪方式和查阅层次筛选。站内搜索会同时提示命中的刊期和来源。单期可复制出处，按原刊查前后期，或转入相关章节。来源页可导出筛选后的来源清单，资讯页导出的 JSON 包含筛选结果对应的来源与全部命中刊期。

维护者按[收录与更新说明](../research/library/news.md)核对出版方目录，更新 [news.json](../research/library/news.json)。构建时将资讯写入 `window.CATALOG.news`。合入主分支后由既有工作流校验并发布。

[能力建设专题](https://will-ww.github.io/COSP-Book/#/topic/capacity)从三层能力、合作目标和后续复核切入。读本、百科、课程、专题报告与游学记分别保留各自的选材任务。

[浏览站点](https://will-ww.github.io/COSP-Book/) · [推荐资料](https://will-ww.github.io/COSP-Book/#/propose) · [参与查证](https://will-ww.github.io/COSP-Book/#/join) · [数据说明](../research/library/README.md) · [查看发布结果](https://github.com/will-ww/COSP-Book/actions/workflows/library-pages.yml)

读者用题名、作者、DOI、编号或主题搜资料。书架存在本机，可将筛选结果导出为 JSON。专题和选材路径引用同一份目录。图谱只根据共读资料计算，首页的星系是一幅导览插图。所有页面均有可复制的地址，例如 [L141](https://will-ww.github.io/COSP-Book/#/record/L141)、[开源评价](https://will-ww.github.io/COSP-Book/#/item/C57) 和 [13.3 开源运营](https://will-ww.github.io/COSP-Book/#/section/13.3)。

## 两册独立阅读

[三篇九章印刷本](https://will-ww.github.io/COSP-Book/reading/strategy/)保留原印本页码、15 张图版和跨章链接，页码锚点写作 `reading/strategy/index.html#p88`。原件由 [COSP-Foundation](https://github.com/will-ww/COSP-Foundation/tree/main/editions/2026-12-26/strategy-100) 保管。网站以 [strategy.py](../research/library/strategy.py) 校验并生成页面，向站内检索单独提供 `CATALOG.strategy.pages`，不使用五篇十六章版的章节编号和取材映射。

更新本册时，将同一版的 full.md、15 张 plates/*.png 和 edition.json 同步到 research/library/strategy，并更新 strategy.py 中对应的原件提交号。单独检查可执行 `python3 research/library/strategy.py _public/reading/strategy`。全站构建会同时校验两册。

## 五篇十六章联读

[现行阅读目录](https://will-ww.github.io/COSP-Book/reading/)与 [308 页工作本](../book/current/workbook.md)一致。五篇十六章的 49 节、148 目来自各章稿件，可按页回读[开源创新的基本规律](https://will-ww.github.io/COSP-Book/reading/introduction.html#p21)与[后记二联读表](https://will-ww.github.io/COSP-Book/reading/afterword2.html#p304)。卷首、卷末、篇章图的文字版和各章正文均提供页码锚点，推荐序仅提供导读。

[当前构建程序](../research/library/primer.py)按 [workbook.json](../book/current/workbook.json) 白名单读取 Markdown。标题、页码、书签、83 组双页与取材索引在构建时核对。页面地址形如 `reading/ch01.html#p36`。修改目录时，核对各节的 `related` 与资料主题。

[前版](https://will-ww.github.io/COSP-Book/reading/index-247.html)保留 57 节资料索引与案例。原条目号和书目由 [reading_pages.py](../research/library/reading_pages.py) 校验。前版与现行版的节号请分开使用。

## 怎样贡献

1. 读者在条目页或共建页选择推荐、补证、更正、展示、替换或撤下，预览后进入 GitHub 提交 Issue。公开前删除不宜公开的内容。网站不会直接开 Issue 或写入仓库。
2. 维护者复查原件、版本、文献身份及其适用范围，记录取舍理由。数据维护在 [catalog.json](../research/library/catalog.json) 中进行。检查已有引用，保留出处、反例和变更史。撤下时同时检查知识项、章节、专题和选材路径。
3. 专题导读在 [topics.js](topics.js)，选材路径在 [paths.js](paths.js)。采用 window 变量直接赋 JSON 的形式。新增专题按现有结构填写问题、可核查来源、选读理由和共建任务。只引用资料编号。新增入口、图标与文案同步更新 [app.js](app.js)，必要时调整 [style.css](style.css)。
4. 提交合并请求并附自查结果。合并到 main 后，[发布工作流](../.github/workflows/library-pages.yml)按白名单打包静态网页。校验失败时保留上一版。若需恢复，回退对应变更再发布。

## 本地预览

使用 Python 3.9+、Node.js 18+ 和 Bash。站点无第三方运行依赖。仓库根目录执行以下命令。

```bash
python3 -B -m unittest discover -s research/library -p 'test_*.py' -v
mkdir -p _public
python3 -B research/library/build.py _public
cp site/{index.html,mark.svg,style.css,topics.js,paths.js,sky.js,app.js} _public/
for f in _public/*.js; do node --check "$f"; done
node site/check.cjs _public
python3 -m http.server 8080 --directory _public --bind 127.0.0.1
```

打开 http://127.0.0.1:8080/ 。也可以直接打开生成的 `_public/index.html`。生成目录无需提交。请检查移动端、键盘导航、跨页返回、空搜索结果及公开建议的预览，测试时无需提交 Issue。

校验成功后，`site/check.cjs` 仅在仓库根目录的 `_public/index.html` 中为脚本和样式加上由文件内容生成的版本号。故事下载链接沿用该版本号，减少浏览器沿用上一版数据的情况。每则故事的网址保持不变。

## 发布范围

GitHub Pages 的 Source 选择 GitHub Actions。发布目录含网站、专题、路径、目录数据与公开联读页。主分支更新网站、资料库、章稿、卷首与卷末、工作本数据或导论配图后自动构建。也可在 Actions 中手动运行 Open Source Atlas 发布。不得放入私人联系方式、内审稿件、第三方受限全文与访问密钥。
