"""由六篇版 v3.0 数据同步目录、章节分工和离线手册。仅依赖 Python 标准库。"""
import argparse
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book/v3.0"
CHINESE = "零一二三四五六"


def chapter(section):
    return int(section.split(".")[0])


def require(test, description):
    if not test:
        raise ValueError(description)


def validate(data):
    for path in ("docs/constitution.md", "docs/chapter-workbook.md", "README.md", "book/v3.0/README.md"):
        text = (ROOT / path).read_text(encoding="utf-8")
        require(all(data[key] and data[key] in text for key in ("goal", "position", "values", "horizon", "principle")),
                f"{path} 与编写基线的根本目标或总纲不一致")
    parts, chapters, concepts = (data[key] for key in ("parts", "chapters", "concepts"))
    require([(p["n"], p["start"], p["end"]) for p in parts] ==
            [(1, 1, 4), (2, 5, 8), (3, 9, 11), (4, 12, 14), (5, 15, 17), (6, 18, 20)],
            "六篇起讫章号发生变化")
    require([c["n"] for c in chapters] == list(range(1, 21)), "章号不连续")
    charter = (ROOT / "docs/constitution.md").read_text(encoding="utf-8")
    require([p["title"] for p in parts] == ["认识开源", "理解价值", "读懂治理",
            "中国实践与国际合作", "人工智能与开放创新", "公共政策与共同行动"], "请核对篇名")
    for p in parts:
        label = f"第{CHINESE[p['n']]}篇　{p['title']} | {p['start']}—{p['end']} |"
        require(label in charter and p["full"].split("：")[0] == p["title"], "第三条与篇目不符 " + label)
    focus = {c["n"]: c["focus"] for c in chapters if c.get("focus")}
    require(focus == {5: "理论重点", 13: "中国实践重点", 18: "政策重点"}
            and all(f"第 {n} 章　{detail}" in charter for n, detail in focus.items()), "重点章与第三条不符")
    sections = {}
    for c in chapters:
        require(c["sections"], c["title"])
        for i, s in enumerate(c["sections"], 1):
            require(s["id"] == f"{c['n']}.{i}" and s["title"] and s["task"], s["id"])
            sections[s["id"]] = s["title"]
    require(len(sections) == 118 and "3.6" not in sections, "正文应为 118 节，第 3 章止于 3.5")
    require(chapters[12]["title"].startswith("开放原子国际开源基金会") and
            sections.get("13.7") == "开放原子国际开源基金会项目介绍", "请核对基金会现名与节题")
    ids = [f"{b:02}-{i}" for b in range(1, 7) for i in range(1, 7)]
    require([x["id"] for x in concepts] == ids and len({x["name"] for x in concepts}) == 36,
            "请核对知识树的编号、次序与名称")
    for x in concepts:
        require(x["main"] in sections and x["use"] in sections, x["id"] + " 节号无效")
        a, b, refs = chapter(x["main"]), chapter(x["use"]), x["refs"]
        # refs 是除主讲以外的全部出现章号，含一次重点应用。
        require(a < b and b in refs and a not in refs and refs == sorted(set(refs))
                and all(1 <= n <= 20 for n in refs), x["id"] + " 主讲、应用或提及有误")
    require(sum(len(x["refs"]) - 1 for x in concepts) == 164, "简要提及数发生变化")
    for key, expected in [("main", [13, 5, 8, 2, 5, 3]), ("use", [1, 2, 5, 8, 7, 13])]:
        totals = [sum(p["start"] <= chapter(x[key]) <= p["end"] for x in concepts)
                  for p in parts]
        require(totals == expected, f"{key} 分篇计数有误 {totals}")
    require(len(data["guide"]) == 10 and all(s in sections for g in data["guide"]
            for s in g["sections"]), "卷首十问选读节号有误")
    old = {r["id"]: r for r in data["old"]}
    require(len(old) == len(data["old"]) == 102, "原策划应保留 102 条历史记录")
    require({sid for sid, r in old.items() if r["to"] == "已取消"} == {"3.6"} and
            all(r["to"] in sections for sid, r in old.items() if sid != "3.6"), "原策划对照有误")
    retained = {sid for sid in sections if chapter(sid) <= 16}
    require(retained == {sid for sid in old if chapter(sid) <= 16} - {"3.6"} and
            all(old[sid]["to"] == sid and (sid == "13.7" or old[sid]["title"] == sections[sid])
                for sid in retained), "前 16 章沿用的节号或题目发生变化")


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode("utf-8-sig")


def table(rows):
    header, *body = rows
    lines = [header, ["---"] * len(header), *body]
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in lines)


def role(x, n):
    if chapter(x["main"]) == n:
        return "■"
    if chapter(x["use"]) == n:
        return "○"
    return "·" if n in x["refs"] else ""


def render(data):
    concepts = data["concepts"]
    toc = ["# 目录与逐节写作任务 · 六篇二十章",
           "**v3.0　2026 年 12 月 15 日修订**　正文 118 节。",
           "**" + data["goal"] + "** " + data["position"],
           data["values"], data["horizon"],
           "> " + data["principle"],
           "[编写基线](../book/v3.0/README.md) · [概念释义与应用](../book/v3.0/concepts.md) · "
           "[概念矩阵](../book/v3.0/art/matrix.png) · [逐节任务表](../book/v3.0/data/逐节写作任务.csv) · "
           "[编写宪法](constitution.md) · [章节工作单](chapter-workbook.md)",
           "## 怎样使用这本书　带着问题选读",
           table([["读者的问题", "选读节次", "读后能做什么"]] +
                 [[g["q"], "、".join(g["sections"]), g["output"]] for g in data["guide"]])]
    tasks = [["篇号", "篇名", "章", "章名", "本章问题", "节", "小节", "本节讲清什么", "主讲", "重点应用",
              "读者任务", "取材建议", "全书重点章"]]
    for p in data["parts"]:
        toc += [f"## 第{CHINESE[p['n']]}篇　{p['full']}", p["intro"]]
        for c in data["chapters"][p["start"]-1:p["end"]]:
            n = c["n"]
            question = (f"**{c['focus']}**　" if c.get("focus") else "") + c["q"]
            toc += [f"### 第 {n} 章　{c['title']}", question,
                    "**读者任务**　" + c["output"] + "。　**关键词**　" + "、".join(c["keywords"])]
            rows = [["节", "标题", "本节讲清什么", "主讲", "重点应用"]]
            for s in c["sections"]:
                labels = ["、".join(x["id"] + " " + x["name"] for x in concepts if x[k] == s["id"])
                          for k in ("main", "use")]
                row = [s["id"], s["title"], s["task"], *labels]
                rows.append(row)
                tasks.append([p["n"], p["full"], n, c["title"], c["q"], *row, c["output"], c["proof"], c.get("focus", "")])
            toc.append(table(rows))
            if n == 18:
                toc.append("06-3 公共投入与采购在 18.3 主讲，18.4 续讲采购，20.1 重点应用。")
            mentions = [x["name"] for x in concepts if role(x, n) == "·"]
            if mentions:
                toc.append("**简要提及**　" + "、".join(mentions))
            toc.append("**取材建议**　" + c["proof"])
    matrix = [["分枝", "编号", "概念", "主讲节", "重点应用节"] + [f"第{n}章" for n in range(1, 21)]]
    lex = ["# 开源知识树与概念分工 · v3.0", "[编写基线](README.md) · [三级目录](../../docs/outline.md) · "
           "[矩阵原图](art/matrix.png) · [矩阵数据](data/概念与章节矩阵.csv)",
           "![六个问题与三十六个概念](art/tree.png)",
           "横读一行查同一概念如何复用，竖读一列看本章负责哪些概念。■ 主讲，○ 重点应用，· 简要提及。空白处不设专门任务。",
           "![36 个概念与 20 章矩阵](art/matrix.png)"]
    for branch in range(1, 7):
        group = concepts[(branch-1)*6:branch*6]
        lex.append(f"## {branch:02}　{group[0]['branch']}")
        rows = [["编号与名称", "主讲节", "释义", "应用节", "用什么问题检验"]]
        for x in group:
            rows.append([x["id"] + " " + x["name"], x["main"], x["def"], x["use"], x["ask"]])
            matrix.append([x[k] for k in ("branch", "id", "name", "main", "use")] +
                          [role(x, n) for n in range(1, 21)])
        lex.append(table(rows))
    lex.append("06-3 在 18.3 讲公共投入，18.4 接着讲采购。第 20 章用本单位的职责检验支持方式。")
    hand = BOOK / "index.html"
    template = hand.read_text(encoding="utf-8")
    marker = '<script type="application/json" id="data">'
    require(template.count(marker) == 1, "离线手册数据区缺失或重复")
    before, after = template.split(marker)
    _, closing, tail = after.partition("</script>")
    require(closing, "离线手册数据区未闭合")
    embedded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return {
        ROOT / "docs/outline.md": ("\n\n".join(toc) + "\n").encode(),
        BOOK / "concepts.md": ("\n\n".join(lex) + "\n").encode(),
        BOOK / "data/逐节写作任务.csv": csv_bytes(tasks),
        BOOK / "data/概念与章节矩阵.csv": csv_bytes(matrix),
        hand: (before + marker + embedded + closing + tail).encode(),
    }


def sync(check=False):
    data = json.loads((BOOK / "data/baseline.json").read_text(encoding="utf-8"))
    validate(data)
    differences = []
    for path, result in render(data).items():
        if not path.exists() or path.read_bytes() != result:
            if check:
                differences.append(str(path.relative_to(ROOT)))
            else:
                path.write_bytes(result)
    require(not differences, "需要同步 " + "、".join(differences))
    print("COSP v3.0 · 6 篇 / 20 章 / 118 节 · 36 主讲 / 36 重点应用 / 164 简要提及")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查，不改写文件")
    sync(parser.parse_args().check)
