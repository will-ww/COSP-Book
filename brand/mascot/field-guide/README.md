# 开源游学记 · 源小白与源小榕

小白送来一封迟到的信。小榕摊开卷轴，沿途三座邮站，哪一站耽搁了？带着这个问题读 [Apache SkyWalking 的故事](Cards/05-SkyWalking.png)，就能从一次借书请求看懂链路追踪。

[![大榕书开源游学记，七幅场景从榕荫书屋、平板和服务器，到投票信箱、邮路、热气球和集装箱船。](Cards/00-Gallery.png)](Cards/00-Gallery.png)

[原版教材插图索引（旧章号）](教材插图索引.csv) · [课堂讨论参考与图版来源](使用说明与资料来源.md) · [基金会与项目总图](Cards/08-Overview.png) · [返回角色页](../README.md)

## 按章节选图

下表按 [v3.0 编写基线](../../../book/v3.0/README.md)和[六篇二十章目录](../../../docs/outline.md)列出选图建议。原版索引、教学卡和离线课件保留旧章号，供回查。

正文可以选一幅插图，接在原有的案例或讨论题后。课上可以先展示插图，请学生猜一猜两位伙伴在做什么，再打开教学卡，任选“小白问”“小榕说”“我来添一叶”中的一项展开。

| 站次与对象 | v3.0 建议小节 | 教学卡 | 插图 |
| --- | --- | --- | --- |
| 01　开放原子国际开源基金会 | 13.3　项目孵化与全生命周期管理 | [项目也会毕业吗？](Cards/01-OpenAtom.png) | [透明 PNG](PNG/01-OpenAtom.png) · [分层 SVG](SVG/01-OpenAtom.svg) |
| 02　开源鸿蒙 OpenHarmony | 1.1　软件、模型与数据成为产业基础能力 | [换块小屏，书签怎么用？](Cards/02-OpenHarmony.png) | [透明 PNG](PNG/02-OpenHarmony.png) · [分层 SVG](SVG/02-OpenHarmony.svg) |
| 03　开源欧拉 openEuler | 7.1　操作系统与基础软件 | [换台服务器，还能用吗？](Cards/03-openEuler.png) | [透明 PNG](PNG/03-openEuler.png) · [分层 SVG](SVG/03-openEuler.svg) |
| 04　Apache 软件基金会 | 9.4　版本、发布、质量与长期维护 | [三封赞成信，够了吗？](Cards/04-Apache.png) | [透明 PNG](PNG/04-Apache.png) · [分层 SVG](SVG/04-Apache.svg) |
| 05　Apache SkyWalking | 7.2　数据库、中间件与云平台 | [这封信慢在哪一站？](Cards/05-SkyWalking.png) | [透明 PNG](PNG/05-SkyWalking.png) · [分层 SVG](SVG/05-SkyWalking.svg) |
| 06　云原生计算基金会 CNCF | 11.6　项目准入、孵化、毕业与归档 | [项目是怎样长大的？](Cards/06-CNCF.png) | [透明 PNG](PNG/06-CNCF.png) · [分层 SVG](SVG/06-CNCF.svg) |
| 07　Kubernetes | 7.2　数据库、中间件与云平台 | [少了一箱，谁来补上？](Cards/07-Kubernetes.png) | [透明 PNG](PNG/07-Kubernetes.png) · [分层 SVG](SVG/07-Kubernetes.svg) |

## 三组关系图

第 11.6 节可用三组图比较项目成长路径，第 13.3 节可单看开放原子的项目评审。先看左侧的基金会名称，再看右侧项目解决的问题。箭头上是该基金会使用的项目称谓，下方年份标记项目毕业或成为顶级项目的时间。

| 基金会与项目 | 横版插图 | 核对依据 |
| --- | --- | --- |
| 开放原子 · 开源鸿蒙、开源欧拉 | [PNG](Pairing/A-OpenAtom.png) · [SVG](Pairing/A-OpenAtom.svg) | [首批毕业项目公告](https://openatom.org/journalism/detail/L0BmdtLsbEg9) |
| Apache · SkyWalking | [PNG](Pairing/B-Apache.png) · [SVG](Pairing/B-Apache.svg) | [成为顶级项目的公告](https://skywalking.apache.org/events/skywalking-graduated-as-apache-top-level-project/) |
| CNCF · Kubernetes | [PNG](Pairing/C-CNCF.png) · [SVG](Pairing/C-CNCF.svg) | [项目档案](https://www.cncf.io/projects/kubernetes/) |

## 离线使用与导出

保留整个目录，在浏览器中打开 [index.html](index.html)。点击总览进入任一站，点击左上角书标返回。使用 [layout.css](layout.css) 调整排版。课件图为 2400 × 1350 像素，适合 16∶9 投影。

按[书稿构建说明](../../../book/v1.0/README.md)安装依赖、字体和 Chromium 后，在仓库根目录运行以下命令。只检查素材时，在命令后加 `--check`，无需启动浏览器。

```sh
python tools/field_guide.py
```

[导出程序](../../../tools/field_guide.py)将带书签和来源链接的 9 页 PDF、包含 34 个文件的离线素材包写入 `build/field-guide/`，不改动书稿。更新课件内容后，请同步核对插图索引和 Cards 目录中的课件图。

## 图版使用

七幅插画的场景由 AI 辅助绘制。SVG 内嵌位图场景，大榕书领扣与专题标识分别置于独立图层。开源鸿蒙标识为透明 PNG，其余六个专题标识为矢量路径。请保留标识的原色、比例和留白。

这些插图用于教学识别。两位角色属于本书，场景不表示相关机构参与联名或为本书背书。正式出版或制作衍生品前，请查阅[标识来源与使用说明](使用说明与资料来源.md)及[本书图版声明](../../../book/v1.0/rights/使用说明.md)，并向相关权利方核对使用范围。
