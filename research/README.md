# 研究工作区

## 案例与现场先入库

[全文库与补件](https://will-ww.github.io/COSP-Book/#/archive)　·　[优先查找](https://will-ww.github.io/COSP-Book/#/archive?view=priority)　·　[全部待补](https://will-ww.github.io/COSP-Book/#/archive?view=need)

后续写作只用[库内原件和可复查的页段](library/fulltext/README.md)。S 记录写明文档编号、版本和定位，E 记录区分直接观察、解释和适用边界。每段事实回查原件后再入稿。题录、导读、检索摘要和 AI 输出只作线索。不得自行编造或生成案例、现场和引语。证据不足的细节留待补证，旧稿在复审时同样处理。

[数据与指标库](https://will-ww.github.io/COSP-Book/#/topic/data)收录全球报告 L614 / S71、中国报告 L615 / S72、OpenDigger L616 / S73。数据案例、数据故事和相关图表只从这三项取材。先查[版本和取证步骤](library/data/README.md)，按原表登记单位、期间、统计对象和推算条件。无底表或可查原页时暂缓采用。归档不代表已将材料分配给章节。

[全书案例与出处](library/cases/README.md) · [能力建设跨章线索](capacity-building.md) · [616 条资料总库](library/README.md) · [307 条编校选目](literature/README.md) · [榕下书架与跨学科配读](library/network.md) · [跨章材料与推演 E23—E25](catalog.md#e23)

[57 节取材表](../book/current/data/sections.csv) · [原件与论断记录](catalog.md) · [开源创新的政治经济学](political-economy.md) · [章节工作页](../book/chapters/README.md)

## 学术文献资源库

[第一轮正文索引](../book/current/round1.md)与 [E04 至 E16](catalog.md#e04) 一一对应。从原文或项目记录到正文时，先说明材料观察到的事实，再核对解释是否超出了材料。

从[专题书目](literature/README.md)或[逐节查找](literature/sections.md)进入，下载 [RIS 书目](literature/COSP.ris)。L 编号用于查找材料，S 编号用于固定原始来源，E 编号用于审查具体论断。摘要只用于选题和追踪原文。已有 S 编号的材料不重复登记。对新增文献，使用前按下述流程核对原件和论断。

## 从一项判断开始

以 5.4 为例。企业使用开源软件节约了工时，这些工时中有多少真正回到了上游评审？[E02](catalog.md#e02)可以帮助辨认企业投入的形式。要回答问题，还缺同一企业的预算、员工时间安排和上游实际工作记录。检验下一轮能力时，再找新维护者独立完成复核的证据。样本流失、自动化和跨项目转移都可能改变解释。

| 操作 | 记录什么 | 在哪里 |
| --- | --- | --- |
| 选题 | 目标节、需要论证的一句话、相反结果 | 章节工作页与取材表副本 |
| 核对原件 | 发布者、版本、日期、页表或条款、统计范围、原始链接 | [sources.json](sources.json)，每个原件一个 S 编号 |
| 形成证据 | 事实、可支持的判断、不能推出的结论、进一步要查的材料 | [evidence.json](evidence.json)，每个论断一个 E 编号 |
| 复核 | 对照版本和原文，重算数字，确认使用范围，记录保留意见 | 原 E 记录与提交讨论 |
| 入稿 | 谁在怎样的条件下做了什么，有什么结果，读者能据此判断什么 | 正文就近脚注，完整定位留在原件记录 |

## 最小记录

可以直接复制已有 JSON 对象。S 编号保存 title、url、note。E 编号的 sections 为节号字符串数组，source 引用对应 S 编号。observation 只写原件可以复查的事实，interpretation 写解释和限度，check 写另一种可能及核查办法。需要多份材料时可分为多条 E 记录，正文列明各自证明的环节。

新条目填写 status 为“待复核”。有独立核对记录时，增加 reviewer（公开署名或工作组代号）、date（复核日期）、locator（原件定位）、rights（可公开或引用范围）再改为“已复核”。研究材料的复核状态与章稿审定分开记录。政策目标、执行措施、观察结果分别列证据。样本和方法一旦变化，保留原版本，说明是否还可比较。

不方便改 JSON 时，可用[材料线索模板](../.github/ISSUE_TEMPLATE/evidence.md)。仅提交可公开的摘要、指针和核对意见。内部合同、个人信息、专家来稿和未获授权的图表留在原保管处。
