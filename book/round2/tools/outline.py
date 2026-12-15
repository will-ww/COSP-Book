"""按 A01、B01、B02、C、D04、D05、E01 与 E02 重建试写框架。仅使用标准库。"""
import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import matrix

BOOK = Path(__file__).resolve().parents[1]
CN = "零一二三四五"
PARTS = [
    "许可决定能怎样使用，社区决定是否接纳，产品责任还要查交付约定。对读 1.2 的合入记录和 4.3 的现场验收。",
    "共建使总工时减少，牵头企业仍可能多花人力。用 5.2 的分账和 8.3 的受益记录核对。",
    "发布权、授权与履约责任可能分属不同主体。将 9.1 的表决规则、10.3 的承诺和 11.2 的委托范围对读。",
    "中国团队与国际伙伴如何共同决定，要看双方的权限和实际行动。以 12.3 的参与记录、13.1 的捐赠约定和 14.2 的决策记录核查。",
    "模型可下载，服务仍可能难以持续。将 15.3 的当地验证结果与 16.3 的成本和受益记录对照，再决定是否续投。",
]

# 节号只是本轮试排定位。调整节题时，连同材料和阅读任务一起复核。
TASKS = {
    "1.1": "对读产品发布与项目毕业公告，分清项目评审、产品测评、现场试用和售后约定各能证明什么。",
    "1.2": "从评审记录找出谁能把改动纳入共同版本，指出确认版本发布和用户采用还缺什么证据。",
    "1.3": "从一家购买迁移服务到多家重复测试，判断现有合同能否保障服务，再比较共同出资与公共支持。",
    "2.1": "按同一版本的交付清单核对程序、源代码和许可，辨别免费取得、源码可见与开源。",
    "2.2": "对照许可原文，判断自行修改与把改版交给客户各须满足什么条件。",
    "2.3": "逐项查图纸、训练影像与名称标志的授权，找出程序许可没有覆盖的材料。",
    "3.1": "从早期互寄程序的记录，看接收者拿到了什么，又有哪些改用条件没有说清。",
    "3.2": "对读共享许可与社区评审办法，解释陌生人如何取得改进程序的权利，又怎样提出改动。",
    "3.3": "把代码仓库的贡献记录与换届记录对照，辨别中国开发者参与研发和承担治理职责的证据。",
    "4.1": "对照无障碍换乘提示、现场勘查和维护者的复核，辨别要改的是文字还是路线。",
    "4.2": "用未获采纳的修改稿和评审意见证明学生做了什么，区分教师可评价的能力与须按校规认定的成果。",
    "4.3": "核对底图许可、企业更新记录与现场通行结果，说明上游改图后谁还要验收服务。",
    "5.1": "从多家车企的测试清单中分出通用工具与车型适配，判断共用成果能否惠及更多使用者。",
    "5.2": "按各方工时分别算总账和牵头企业的账，找出谁节省了投入、谁承担了额外维护。",
    "5.3": "改变复用次数或协调工时，找出共同测试比各自完成更费工的条件。",
    "6.1": "对读迁移服务承诺与各家重复测试清单，区分适合单独购买的服务和值得共担的维护。",
    "6.2": "对读收费项目与实际交付记录，判断企业取得的是服务收入、内部节省还是两者兼有。",
    "6.3": "从企业投入记录追到上游接收记录，说明哪笔经费或哪些工时能确认为共同维护所用。",
    "7.1": "把发布公告与现场运行记录对照，辨清产品套数、设备台数和实际覆盖的站点。",
    "7.2": "换一批硬件，核对设计资料、修改权限和原测试条件，列出必须重测的项目。",
    "7.3": "沿设备和软件依赖清单检查替换条件，结合服务约定判断何时暂停推广、由谁接手。",
    "8.1": "比较协作记录、下载统计和生产部署记录，辨别谁参与、谁采用，影响力指标能解释到哪一步。",
    "8.2": "给同一成果换一个可行的替代方案，比较估算的开发成本与预算实际节省额。",
    "8.3": "对照同一时期的服务结果和使用者反馈，查清谁真正受益、哪些人还没有被统计。",
    "9.1": "按该次发布规则逐票核委员身份，检验赞成票是否至少三票且多于反对票，再改换投票人身份重判。",
    "9.2": "追踪评审异议、答复和发布记录，说明未被采纳的提议能证明什么，哪些分歧须另行处理。",
    "9.3": "按维护权限、发布凭据和接任记录，比较移交、另行维护和归档的可行性。",
    "10.1": "根据作者记录与权属文件，逐项确认谁有权授予交付所需的权利。",
    "10.2": "从内部试用改为随设备交付，核对源码版本、再分发范围和各组件许可，判断条件能否同时满足。",
    "10.3": "核对服务条款的责任人、起算日与期限，判断上游停更后谁仍须向客户履约。",
    "11.1": "假设发起企业退出，按原合作约定追查共用资产能否直接移交，指出争议卡在哪里。",
    "11.2": "对照章程和托管约定，区分可委托的基础设施服务与社区保留的技术决定。",
    "11.3": "查看一次争议中的回避、复核和处置记录，比较委托基金会与直接合作的代价和效果。",
    "12.1": "从政策条款找出支持对象与责任主体，再用执行记录核对哪些安排已经落地。",
    "12.2": "从中国企业的需求追到项目评审和伙伴回应，辨认学生的哪项能力经得起项目检验。",
    "12.3": "用贡献记录与影响力数据描述参与程度，再查任职和议事记录，判断是否参与决策。",
    "13.1": "对照捐赠协议与项目清单，分清哪些权利已经转移、哪些仍由原权利人保留。",
    "13.2": "将移交前后的仓库权限与基金会服务记录对照，查明实际承接的设施和职责。",
    "13.3": "用项目毕业后的版本发布、维护安排与交付约定，分清持续运行和产品售后的责任。",
    "14.1": "对读中方与伙伴的公开说明，比较各自的投入、收益和保留条件，辨别采用与参与决策。",
    "14.2": "把伙伴的评审意见与决策记录互证，对照建议获采纳与投票落选两例，判断谁实际行使了决定权。",
    "14.3": "对照异议复核与退出交接安排，判断换个项目后哪些规则仍可沿用，哪些事应由当地决定。",
    "15.1": "对读模型卡与数据说明，区分训练起点和解题示范来源，核对权重、代码和数据各自的开放条件。",
    "15.2": "查同一模型的许可与算力需求，计入本地评测支出，比较自行运行与购买服务的持续成本。",
    "15.3": "查当地使用者的任务与语言样本，判断团队能否独立复核结果，找出仍缺的材料或能力。",
    "16.1": "多家机构缺同一套评测材料时，查可共享范围和现有维护能力，比较采购、共担、限期资助与暂缓投入。",
    "16.2": "按评测工具的依赖清单、许可与交接约定，分清谁出资、谁决定、谁验收、谁接续维护。",
    "16.3": "对照实际受益、持续成本与替代方案，指出何种证据足以改变续投决定，退出后交给谁。",
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def route(block):
    rows = re.findall(r"^- \*\*(.+?)\*\*　([0-9.、]+)。(.*)$", block, re.M)
    return [dict(reader=name, sections=loc.split("、"), q=q) for name, loc, q in rows]


def make():
    text = (BOOK / "prompts.md").read_text(encoding="utf-8")
    constitution = (BOOK.parents[1] / "docs/constitution-round2.md").read_text(encoding="utf-8")
    split = re.split(r"^### ([A-E]\d\d)　", text, flags=re.M)
    groups = dict(zip(split[1::2], split[2::2]))
    require(len(groups) == len(split[1::2]) == 28, "手册任务数或编号有误")
    concepts = matrix.concepts(text)
    matrix.verify_chapters(text, concepts)
    require(concepts == json.loads((BOOK / "data/concepts.json").read_text(encoding="utf-8")), "请先同步概念矩阵")
    intros = dict(re.findall(r"^- (\S+)　(.*？)$", groups["B02"], re.M))
    parts, chapters, old_in_body = [], [], []
    headers = re.split(r"^\*\*第([一二三四五])篇　(\S+)\*\*$", groups["A01"], flags=re.M)
    require(len(headers) == 16, "请核对五篇")
    section_ids = set()
    for order, title, block in zip(headers[1::3], headers[2::3], headers[3::3]):
        part_no = len(parts) + 1
        require(order == CN[part_no] and title in intros, "A01 与 B02 篇名或篇次不同")
        start, pages = len(chapters) + 1, 0
        for match in re.finditer(r"^第(\d+)章　(.+?)（试排(\d+)页）\n\n([^\n]+)", block, re.M):
            n, heading, count, line = match.groups()
            n, count = int(n), int(count)
            c = groups[f"C{n:02}"]
            require(n == len(chapters) + 1 and c.startswith(f"第{n}章　{heading}\n") and match[0] in c,
                    f"A01 第{n}章与对应任务不符")
            pages += count
            q = next(s for s in c.split(match[0], 1)[1].splitlines() if s.endswith("？"))
            sections = []
            for no, slot in enumerate(line.split("　"), 1):
                sid, label = slot.split(" ", 1)
                require(sid == f"{n}.{no}" and sid in TASKS and label, "核对节号及任务 " + sid)
                section_ids.add(sid)
                roles = {k: [x["name"] for x in concepts if x[k] == sid] for k in ("main", "use")}
                sections.append(dict(id=sid, title=label, task=TASKS[sid], **roles))
            chapters.append(dict(n=n, part=part_no, title=heading, pages=count, q=q, sections=sections))
            for sid, old_title, target in re.findall(r"^- 原(\d+\.\d+)　(.+?)　(.+)$", c, re.M):
                require(target.split()[-1] in {s["id"] for s in sections}, f"原{sid}并入位置有误")
                old_in_body.append((sid, old_title, target))
        end = len(chapters)
        require(f"| {order}　{title} | {start}—{end} |" in constitution.replace("<br>　　", ""), title + " 与第三条不符")
        parts.append(dict(n=part_no, title=title, start=start, end=end, pages=pages, q=intros[title], intro=PARTS[part_no-1]))
    require(len(chapters) == 16 and section_ids == set(TASKS), "篇章任务有漏项")
    require(f"暂按{len(section_ids)}节、章内{sum(p['pages'] for p in parts)}页" in groups["A01"], "本轮试排参数不符")
    budget = re.search(r"暂估(\d+)个A4内页，含五篇正文([\d、]+)页，卷首(\d+)页，五篇导读合计(\d+)页，附录(\d+)页", groups["D05"])
    total, per_part, front, intro, app = budget.groups()
    pages = dict(front=int(front), intros=int(intro), body=sum(p["pages"] for p in parts), appendices=int(app))
    require(sum(pages.values()) == int(total) and [p["pages"] for p in parts] == list(map(int, per_part.split("、"))), "D05 页数与章内试排数不合")
    pages["total"] = int(total)
    guide = route(groups["B01"])
    require(len(guide) == 4 and guide == route(groups["D04"]), "B01、D04 选读路线不同")
    for g in guide:
        require(set(g["sections"]) <= section_ids and f"| {g['reader']} | {g['q']} |" in constitution, "核对导航 " + g["reader"])
    baseline = json.loads(matrix.BASE.read_text(encoding="utf-8"))
    source = {s["id"]: s["title"] for c in baseline["chapters"] for s in c["sections"]}
    entries = re.findall(r"^原(\d+\.\d+)　(.+?)　(.+)$", groups["E01"], re.M)
    require(len(entries) == 118 and [row[0] for row in entries] == list(source), "E01 旧节号漏项、重复或次序有误")
    require(Counter(old_in_body) == Counter(r for r in entries if r[2].startswith(("主写于", "合并至"))), "E01 与逐章去向不一致")
    categories = Counter("附录" if dest.startswith("附录") else dest.split()[0] for _, _, dest in entries)
    require(categories == {"主写于":40, "合并至":53, "附录":14, "留作编务底稿":4, "删除独立展开":7}, "E01 旧稿去向有变动")
    old = [dict(id=sid, title=t, source_title=source[sid], to=dest) for sid,t,dest in entries]
    return dict(parts=parts, chapters=chapters, guide=guide, old=old, pages=pages)


def csv_data(rows):
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def render(data):
    parts, chapters, guide, old, budget = (data[k] for k in ("parts", "chapters", "guide", "old", "pages"))
    guide_rows = [f"| {g['reader']} | {'、'.join(g['sections'])} | {g['q']} |" for g in guide]
    sections = {s["id"]: s["title"] for c in chapters for s in c["sections"]}
    changes = [x for x in old if x["title"] != x["source_title"]]
    titles = (f"E01 与 v3.0 有 {len(changes)} 个节题表述不同。见去向表中的差异栏。"
              if changes else "E01 的原节号和节题与 v3.0 逐项一致。")
    lines = [
        "# 《开源通识读本》五篇十六章框架 · 试写稿", "",
        "全球视野下的中国开源之路　｜　第二轮修订　｜　五篇版历史试写稿，仅供回查", "",
        "[宪法候选稿](../../docs/constitution-round2.md) · [工作单](../../docs/chapter-workbook-round2.md) · [手册](prompts.md) · "
        "[概念矩阵](concepts.md) · [逐节任务表](data/逐节写作任务.csv) · [原 118 节去向](data/原118节去向.csv)", "",
        "> 一项成果可以由许多人共享，为什么还需要有人出钱、作决定、接着维护？中国与国际伙伴能一起办好哪些事？", "",
        "## 四条选读路线", "",
        "| 读者 | 试读节号 | 只读所选正文能否回答 |", "| --- | --- | --- |", *guide_rows, "",
        "先试写第 1 章、第 14 章和第 15、16 章连读材料。单章按目标检验辨别、解释或权衡能力。"
        "待所选正文齐备，再请四类读者各循一路，记录回答原话与依据。企业路线先试加 6.1，高校路线看 4.2 能否兼顾学生举证和教师评价。", "",
        "## 全书分工", "",
        "| 篇 | 章次 | 核心问题 | 试排页数 |", "| --- | --- | --- | ---: |",
        *[f"| {CN[p['n']]}　{p['title']} | {p['start']}—{p['end']} | {p['q']} | {p['pages']} |" for p in parts],
        "", f"暂按 {len(sections)} 节、A4 内页 {budget['total']} 页试排，含卷首 {budget['front']} 页、五篇导读共 {budget['intros']} 页、"
        f"章内 {budget['body']} 页、附录 {budget['appendices']} 页。节数与页数可据试读及开本调整，案例、图表和文献计入章内。", "",
        "第 8 章合并原第 8、19 章的通用评价方法，第 13 章合讲捐赠和基金会服务，第 14 章追问伙伴怎样共同决定。"
        "原第五、第六篇各提炼为一章，连读时用新的受益证据检验投入选择。", "",
        "下表中的读者任务供编者取舍材料。六组概念各有一处主讲、一次后续应用，允许同一案例承担多项任务，不增设栏目。"
        "■ 为主讲，○ 为重点应用。", "",
    ]
    tasks = [["篇号", "篇名", "章", "章名", "章内试排页数", "本章问题", "节", "节题", "读者任务与依据", "主讲", "重点应用", "旧节来源"]]
    moves = [["原节号", "原节题（v3.0）", "E01 节题差异（相同时留空）", "原稿形态", "主要去向", "新节号", "新节题"]]
    source_by_target = {sid: [] for sid in sections}
    for x in old:
        target = x["to"].split()[-1] if x["to"].startswith(("主写于", "合并至")) else ""
        if target:
            source_by_target[target].append(x["id"])
        moves.append([x["id"], x["source_title"], x["title"] if x in changes else "",
                      "正文" if int(x["id"].split(".")[0]) <= 4 else "提纲",
                      x["to"], target, sections.get(target, "")])
    require({k for k,v in source_by_target.items() if not v} == {"14.1", "14.3"}, "请核 E01 的补写位置")
    for p in parts:
        lines.extend([f"## 第{CN[p['n']]}篇　{p['title']}", "", p["intro"], ""])
        for c in chapters[p["start"]-1:p["end"]]:
            lines.extend([f"### 第 {c['n']} 章　{c['title']}（试排 {c['pages']} 页）", "", c["q"], "",
                          "| 节号与节题 | 读者任务与依据 | 概念分工 |", "| --- | --- | --- |"])
            for s in c["sections"]:
                primary, apply = ("、".join(s[k]) for k in ("main", "use"))
                role = "<br>".join(mark + names for mark, names in (("■ ", primary), ("○ ", apply)) if names)
                lines.append(f"| {s['id']}　{s['title']} | {s['task']} | {role or '—'} |")
                tasks.append([p["n"], p["title"], c["n"], c["title"], c["pages"], c["q"], s["id"], s["title"],
                              s["task"], primary, apply, "、".join(source_by_target[s["id"]]) or "补写"])
            lines.append("")
    lines.extend(["## 旧稿去向与复核", "",
                  "原评审本前四章已有正文，其后各章为提纲。原 118 节中，40 项主写、53 项合并、14 项提取到附录、4 项留底稿、"
                  "7 项删除独立展开。新 14.1 和 14.3 需补写。去向表记录计划，实际改写以后再对稿核查。", "",
                  titles + "逐节任务表的“旧节来源”按原节号列出。节号和概念编号需按文本导入，避免表格软件将其转为日期。"
                  "章内页数按章统计，同章各行不可累加。", "",
                  "附录暂分为 A 概念与知识树、B 授权与交付、C 指标口径、D 共同决策与交接。正文仍保留判断所必需的条件与证据。", ""])
    return {"outline.md": "\n".join(lines).encode("utf-8"),
            "data/逐节写作任务.csv": csv_data(tasks),
            "data/原118节去向.csv": csv_data(moves),
            "data/outline.json": (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="核对数据，不改写文件")
    args = parser.parse_args()
    model = make()
    for name, raw in render(model).items():
        target = BOOK / name
        if args.check:
            require(target.is_file() and target.read_bytes() == raw, "框架不同步 " + name)
        else:
            target.write_bytes(raw)
    print("五篇十六章，四条路线。试排节数", len(TASKS), "，试排页数", model["pages"]["total"],
          "。原 118 节去向、36 处主讲与 36 处重点应用核对一致。", sep="")
