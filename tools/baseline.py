"""从 1215 宪法五篇版的分工数据生成目录、概念表、交互稿和编校用表。"""

import argparse
import base64
import copy
import csv
import io
import json
import re
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book/v3.2"
ART = ROOT / "book/v3.1/art"
NUM = "零一二三四五"
PARTS = [
    ("认识开源", 1, 4),
    ("理解价值", 5, 8),
    ("读懂治理", 9, 11),
    ("中国实践与国际合作", 12, 14),
    ("开放创新与公共行动", 15, 16),
]


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    return path.read_text(encoding="utf-8")


def location(concept, key, chapters):
    """用章号和节题定位。节号供编校查找，不写入读者目录。"""
    n = concept[key]
    sections = chapters[n - 1]["sections"]
    title = concept[key + "_title"]
    require(title in sections, f'{concept["id"]} 在第 {n} 章无对应节题　{title}')
    return f"{n}.{sections.index(title) + 1}"


def validate(data):
    parts, chapters, concepts = (data[key] for key in ("parts", "chapters", "concepts"))
    charter = read(ROOT / "docs/constitution.md")
    require(len(re.findall(r"^## 第[一二三四五六七八九十]+条", charter, re.M)) == 12, "请核对宪法条数")
    for name in ("README.md", "AGENTS.md", "docs/constitution.md", "docs/chapter-workbook.md", "book/v3.2/README.md"):
        doc = read(ROOT / name)
        for key in ("goal", "position", "values", "horizon", "principle"):
            require(data[key] and data[key] in doc, f"{name} 的 {key} 与基线不同")
    require([(p["title"], p["start"], p["end"]) for p in parts] == PARTS, "篇目或章号有误")
    require([c["n"] for c in chapters] == list(range(1, 17)), "核对章序")
    for i, p in enumerate(parts, 1):
        label = f'第{NUM[i]}篇　{p["title"]} | {p["start"]}—{p["end"]} |'
        require(p["n"] == i and label in charter, "第三条缺少 " + label)
        require(all(c["part"] == i for c in chapters[p["start"] - 1:p["end"]]), label)
    focus = {c["n"]: c["focus"] for c in chapters if c.get("focus")}
    require(focus == {5: "理论重点", 13: "中国实践重点", 16: "政策重点"}, "重点章有误")
    for n, title in focus.items():
        require(f"第 {n} 章　{title}" in charter and data["focus_questions"][str(n)], title)
    valid_sections = set()
    for c in chapters:
        titles = c["sections"]
        require(len(titles) == len(set(titles)) == len(c["tasks"]) and all(c["tasks"]), c["title"])
        require(c["q"] and c["output"] and c["evidence"], c["title"])
        for i, title in enumerate(titles, 1):
            require(title and not re.match(r"^\d+[.．]", title), "读者目录的节题不要编号")
            valid_sections.add(f'{c["n"]}.{i}')
    require(len(valid_sections) == 57 and "57 节" in charter, "应有 57 节")
    themes = chapters[13]["topics"]
    require([t["section"] for t in themes] == ["14.2", "14.3"] and
            all(t["section"] in valid_sections and t["name"] and t["definition"] for t in themes),
            "核对第 14 章的两处重点知识")
    require(len(data["readers"]) == 4 and len(data["guide"]) == 10, "核对四类读者和卷首十问")
    for item in data["readers"]:
        route = item["chapters"]
        require(item["name"] in charter and item["q"] and len(set(route)) == len(route) == 3
                and all(1 <= n <= 16 for n in route), item["name"])
    for item in data["guide"]:
        require(item["sections"] and set(item["sections"]) <= valid_sections and item["output"], item["q"])
    original = json.loads(read(BOOK.parent / "v3.0/data/baseline.json"))["concepts"]
    require(len(original) == len(concepts) == 36, "须保留原六组 36 个概念")
    tree = ElementTree.parse(ART / "tree.svg")
    labels = ["".join(t.itertext()).strip() for t in tree.iter() if t.tag.endswith("}text")]
    for x, y in zip(concepts, original):
        require(all(x[k] == y[k] for k in ("name", "id", "branch", "def")), x["id"] + " 释义或分组有变")
        require(x["name"] in labels and x["id"] in labels, x["id"] + " 知识树未同步")
        a, b, refs = x["main"], x["use"], x["refs"]
        require(1 <= a < b <= 16 and a not in refs and b not in refs and refs == sorted(set(refs))
                and all(1 <= n <= 16 for n in refs) and x["ask"], x["id"] + " 分工有误")
        for key in ("main", "use"):
            location(x, key, chapters)
    summary = read(ROOT / "README.md")
    for p in parts:
        counts = [sum(p["start"] <= x[key] <= p["end"] for x in concepts) for key in ("main", "use")]
        row = f'| {NUM[p["n"]]}　{p["title"]} | {p["start"]}—{p["end"]} | {counts[0]} | {counts[1]} |'
        require(row in summary, "请更新首页统计 " + row)


def csv_bytes(rows):
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def table(rows):
    heading, *body = rows
    return "\n".join("| " + " | ".join(str(v).replace("|", "&#124;") for v in row) + " |"
                     for row in [heading, ["---"] * len(heading), *body])


def role(x, chapter):
    if x["main"] == chapter:
        return "■"
    if x["use"] == chapter:
        return "○"
    return "·" if chapter in x["refs"] else ""


def interactive(data):
    """沿用原有概念图标。第五篇使用原公共行动篇的罗盘图记。"""
    d = copy.deepcopy(data)

    def embed(path):
        return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

    for x in d["concepts"]:
        path = ART / "concepts" / (x["id"] + ".svg")
        x["icon"] = embed(path)
        x["color"] = re.search(r"#[0-9a-fA-F]{6}", read(path))[0]
    for p in d["parts"]:
        icon = 6 if p["n"] == 5 else p["n"]
        p["icon"] = embed(ART / f"parts/{icon:02}.svg")
    js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = read(BOOK / "tools/reader.html")
    require(template.count("@DATA@") == template.count("@MARK@") == 1, "手册模板缺少标记")
    return template.replace("@MARK@", embed(ART / "mark.svg")).replace("@DATA@", js).encode()


def render(data):
    concepts, chapters = data["concepts"], data["chapters"]
    outline = [
        "# 《开源通识读本》目录与逐节写作任务",
        "**1215 宪法 · 五篇十六章 · 57 节**　2026 年 12 月 17 日",
        "[编写宪法](constitution.md) · [章节工作单](chapter-workbook.md) · [核心概念与章节矩阵](../book/v3.2/concepts.md) · "
        "[任务表](../book/v3.2/data/逐节写作任务.csv) · [交互目录](../book/v3.2/index.html)",
        "**" + data["goal"] + "** " + data["position"], data["values"], data["horizon"], "> " + data["principle"],
        "## 四类读者选读",
        table([["读者", "从关心的问题出发", "建议章次"]] + [
            [r["name"], r["q"], " → ".join(map(str, r["chapters"]))] for r in data["readers"]]),
        "## 卷首十问",
        "下列节号供编写和校核使用。卷首两页全书目录只标篇号和章号，保留节题文字。",
        table([["问题", "选读节次", "读后能做什么"]] +
              [[g["q"], "、".join(g["sections"]), g["output"]] for g in data["guide"]])
    ]
    tasks = [["篇号", "篇名", "章", "章名", "本章问题", "节", "节题", "本节讲清什么", "主讲",
              "重点应用", "读者任务", "证据核查", "全书重点章"]]
    for p in data["parts"]:
        outline.extend([f'## 第{NUM[p["n"]]}篇　{p["title"]}', p["intro"]])
        for c in chapters[p["start"] - 1:p["end"]]:
            n = c["n"]
            lead = ("**" + c["focus"] + "**　") if c.get("focus") else ""
            outline.extend([f'### 第 {n} 章　{c["title"]}', lead + c["q"], "**读者任务**　" + c["output"] + "。"])
            rows = [["节", "节题", "本节讲清什么", "主讲", "重点应用"]]
            for i, (s, t) in enumerate(zip(c["sections"], c["tasks"]), 1):
                labels = ["、".join(x["id"] + " " + x["name"] for x in concepts
                                    if x[key] == n and x[key + "_title"] == s) for key in ("main", "use")]
                row = [f"{n}.{i}", s, t, *labels]
                rows.append(row)
                tasks.append([p["n"], p["title"], n, c["title"], c["q"], *row,
                              c["output"], c["evidence"], c.get("focus") or ""])
            outline.extend([table(rows), "**证据核查**　" + c["evidence"]])
    matrix = [["分枝", "编号", "概念", "主讲节", "重点应用节"] + [f"第{i}章" for i in range(1, 17)]]
    lex = ["# 开源知识树与核心概念分工", "[编写基线](README.md) · [目录与任务](../../docs/outline.md) · "
           "[矩阵数据](data/概念与章节矩阵.csv) · [交互矩阵](index.html)",
           "![开源知识树，六组 36 个核心概念](../v3.1/art/tree.svg)", "## 核心概念与章节矩阵",
           "横向看一个概念从哪一章讲起、在哪一章应用。纵向看各章分工。■ 主讲，○ 重点应用，· 简要提及。"]
    grid = [["概念"] + list(range(1, 17))]
    definitions = []
    for i, x in enumerate(concepts):
        if i % 6 == 0:
            definitions.append((x["branch"], [["编号与名称", "释义", "主讲节", "后续应用节", "应用问题"]]))
        main, use = (location(x, key, chapters) for key in ("main", "use"))
        name = x["id"] + " " + x["name"]
        definitions[-1][1].append([name, x["def"], main + " " + x["main_title"],
                                   use + " " + x["use_title"], x["ask"]])
        cells = [role(x, n) for n in range(1, 17)]
        grid.append([name, *cells])
        matrix.append([x["branch"], x["id"], x["name"], main, use, *cells])
    lex.append(table(grid))
    lex.extend(["## 第十四章的知识衔接",
                "从企业怎样安排协作，读到竞争企业怎样共同开发。下列两项结合已有概念讲解，沿用六组 36 个核心概念的编号。",
                table([["节次", "重点知识", "理解要点"]] +
                      [[t["section"], t["name"], t["definition"]] for t in chapters[13]["topics"]])])

    for i, (branch, entries) in enumerate(definitions, 1):
        lex.extend([f"## {i:02}　{branch}", table(entries)])
    return {
        ROOT / "docs/outline.md": ("\n\n".join(outline) + "\n").encode(),
        BOOK / "concepts.md": ("\n\n".join(lex) + "\n").encode(),
        BOOK / "data/逐节写作任务.csv": csv_bytes(tasks),
        BOOK / "data/概念与章节矩阵.csv": csv_bytes(matrix),
        BOOK / "index.html": interactive(data),
    }


def sync(check=False):
    data = json.loads(read(BOOK / "data/baseline.json"))
    validate(data)
    differences = []
    for path, output in render(data).items():
        if path.is_file() and path.read_bytes() == output:
            continue
        if check:
            differences.append(str(path.relative_to(ROOT)))
        else:
            path.write_bytes(output)
    require(not differences, "需要同步 " + "、".join(differences))
    refs = sum(len(x["refs"]) for x in data["concepts"])
    print(f"COSP v3.2 · 5 篇 / 16 章 / 57 节 · 36 主讲 / 36 重点应用 / {refs} 简要提及")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只校验，不改写文件")
    sync(parser.parse_args().check)
