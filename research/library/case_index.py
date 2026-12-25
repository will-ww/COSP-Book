"""Publish a reference map. The review copy and the source texts stay private."""
import csv
import json
import re
import shutil
from html import escape
from pathlib import Path

from reading_pages import EDITION, link

SOURCE = Path(__file__).with_name("cases") / "index.json"
SLOTS = ("case", "scene", "story")
EXTRA = {"导论 19": "introduction-247.html#p19", "导论 20": "introduction-247.html#p20",
         "结论 231": "conclusion-247.html#p231"}


def check(index, data):
    records = {r["id"] for r in data["records"]}
    pages = {r["key"]: r["units"] for r in data["archive"]["docs"] if r["type"] == "pdf"}
    stories = {r["id"]: r for r in data["stories"]}
    sec = {s["id"]: s for s in data["sections"]}
    rows = index["sections"]
    used = set()

    def require(ok, where):
        if not ok:
            raise ValueError("案例索引不符 · " + where)

    def check_ref(ref):
        code, _, part = ref.partition("#")
        if code in used:
            require(not part, ref)
            return
        require(code in records, ref)
        if part:
            require(code in {"L614", "L615"} and re.fullmatch("P[0-9]{4}", part)
                    and 0 < int(part[1:]) <= pages[code], ref)

    require(index["edition"] == EDITION and [r["id"] for r in rows] == list(sec), "版本与节序")
    require([sum(bool(r[s]) for r in rows) for s in SLOTS] == [50, 30, 30], "三类选目")
    require([r["id"] for r in rows if not any(r[s] for s in SLOTS)] ==
            ["2.3", "8.2", "10.1", "10.2", "10.3", "16.2"], "空位")
    for r in rows:
        k = r["id"]
        require(r["title"].replace(" ", "") == sec[k]["title"].replace(" ", ""), k)
        for slot in SLOTS[:2]:
            entry = r[slot]
            if entry:
                require(entry["label"] and entry["refs"], k)
                for ref in entry["refs"]:
                    check_ref(ref)
                    require(ref.startswith("L") and ref != "L584", k)
        item = r["story"]
        if item:
            code = item["id"]
            source = stories[code]
            require(code not in used and source["section"] == k and
                    all(item[v] == source[v] for v in ("sources", "locators", "title")) and
                    set(item["sources"]) <= {"L614", "L615", "L616"}, k)
            used.add(code)
    require(len(index["routes"]) == 8, "联读组")
    for route in index["routes"]:
        require(route["focus"] in sec and len(route["steps"]) == 5, route["name"])
        for step in route["steps"]:
            where = step["at"]
            require((where in sec or where in EXTRA) and step["refs"], where)
            require(where != "16.2" or step["role"] == "延伸问题", where)
            for ref in step["refs"]:
                check_ref(ref)
                require(ref != "L584" or step["role"] == "待补原文", where)


def anchor(k):
    return "s" + k.replace(".", "-")


def render(index, data):
    books = {r["id"]: r["title"] for r in data["records"]}
    sec = {s["id"]: s for s in data["sections"]}

    def ref(value):
        code, _, part = value.partition("#")
        if code.startswith("DS"):
            return link("../#/story/" + code, code)
        text = code + (" 第 " + str(int(part[1:])) + " 页" if part else "")
        return f'<a href="../#/record/{code}" title="{escape(books[code])}">{text}</a>'

    def sources(row):
        return '<span class="refs">' + ' · '.join(map(ref, row["refs"])) + '</span>'

    def jump(k):
        return link("../reading/" + EXTRA[k] if k in EXTRA else "#" + anchor(k), k)

    def section_item(slot, row):
        if not row:
            return '<span class="gap">—</span>'
        if slot == "story":
            return (link("../#/story/" + row["id"], row["id"] + "　" + row["title"]) +
                    '<span class="refs">' + escape(" · ".join(row["locators"])) + '</span>')
        return escape(row["label"]) + sources(row)

    chapters = {s["chapter"]: s["chapterTitle"] for s in data["sections"]}
    out = ['''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全书案例与出处 · 开源通识读本</title>
<link rel="icon" href="../mark.svg" type="image/svg+xml"><link rel="stylesheet" href="../style.css">
<style>
.bookText{max-width:920px;padding-top:24px}.bookText article{line-height:1.75}
.refs{display:block;color:var(--dim);font-size:.83em;line-height:1.75}
#chapters a,.jump a{display:inline-block;margin-right:1em}
.track,.entry{padding:1.2rem 0;border-top:1px solid var(--line);scroll-margin-top:1rem}
.track:target,.entry:target{background:#f2f8f4;box-shadow:0 0 0 9px #f2f8f4}
.bookText .track h3,.bookText .entry h3{font-size:1.1em;margin:0 0 .6em}
.track li .refs{display:inline;margin-left:.8em}
.track .caption{margin:.4em 0}.track em{font-size:.84em;font-style:normal;color:#904219}
.entry dl{display:grid;grid-template-columns:5.2em 1fr;row-gap:.5em}
.entry dt,.gap{color:var(--dim)}.entry dd{min-width:0}.entry small{font-weight:400;color:var(--dim)}
.bookText .count{font-size:.9em;color:var(--dim)}
@media(max-width:540px){.entry dl{grid-template-columns:4.8em 1fr}.track li .refs{display:block;margin:0}}
@media print{nav,.jump{display:none}.entry,.track{break-inside:avoid}}
</style></head><body><main id="top" class="wrap reading bookText">
<nav class="buttons" aria-label="阅读导航"><a class="ghost" href="../">开源知识库</a>
<a class="ghost" href="../reading/">读本目录</a><a class="ghost" href="../#/stories">数据故事库</a>
<a class="ghost" href="#sections">按节查找</a></nav>
<article><h1>全书案例与出处</h1>
<p class="count">五篇十六章　·　57 节　·　联读候选，待独立复核</p>
<p>同一项成果怎样把人联系起来，谁又能发起下一次合作？沿八条线索读下去，留心每一步换了什么问题，需要什么证据。点节点回到对应小节，点编号查看出处。</p>
<p class="caption">''' + escape(EDITION) + '''　·　<a href="sections.csv" download>下载 57 节资料索引 CSV</a>　·　<a href="index.json" download>下载完整索引 JSON</a></p>
<div class="jump">''']
    out.extend(link("#r" + str(n), r["name"]) for n, r in enumerate(index["routes"], 1))
    out.append('</div><h2>跨章联读</h2>')
    for n, route in enumerate(index["routes"], 1):
        out.append(f'<section class="track" id="r{n}"><h3>{n:02}　{escape(route["name"])}</h3>'
                   f'<p class="caption">{escape(route["claim"])}？　·　主读 {jump(route["focus"])}</p>'
                   f'<strong>{escape(route["question"])}</strong><ol>')
        for step in route["steps"]:
            tag = "" if step["role"] == "联读" else " <em>〔" + escape(step["role"]) + "〕</em>"
            out.append('<li>' + jump(step["at"]) + '　' + escape(step["title"]) +
                       tag + sources(step) + '</li>')
        out.append('</ol><p class="caption">' + escape(route["limit"]) + '　' +
                   link("#top", "回到索引") + '</p></section>')
    out.append('''<h2 id="sections">逐节查找</h2>
<p>50 节列有案例，30 节列有现场，30 节各选一则数据故事。各项可重叠。“—”表示本轮未列候选。现场只取可定位的事件或操作记录。L 为资料编号，报告按 PDF 文件页定位，DS 为数据故事编号。</p><div id="chapters">''')
    out.extend(link("#ch" + str(i), "第 " + str(i) + " 章") for i in chapters)
    out.append('</div><p class="caption">三项暂缺　' +
               '　'.join(jump(r["id"]) for r in index["sections"] if not any(r[s] for s in SLOTS)) +
               '</p>')
    for row in index["sections"]:
        k = row["id"]
        chapter = sec[k]["chapter"]
        if k.endswith(".1"):
            out.append(f'<h2 id="ch{chapter}">{escape(sec[k]["part"])}　·　第 {chapter} 章<br>'
                       f'{escape(chapters[chapter])}</h2>')
        out.append(f'<section id="{anchor(k)}" class="entry"><h3>' +
                   link("../#/section/" + k, k + "　" + row["title"]) +
                   '　<small>第 ' + '–'.join(map(str, row["pages"])) + ' 页</small></h3><dl>')
        for slot, label in zip(SLOTS, ["案例", "现场", "数据故事"]):
            out.append('<dt>' + label + '</dt><dd>' + section_item(slot, row[slot]) + '</dd>')
        back = [link("#r" + str(i), r["name"]) for i, r in enumerate(index["routes"], 1)
                if any(s["at"] == k for s in r["steps"])]
        out.append('</dl><p class="caption">' + '　·　'.join(back + [link("#sections", "回到章次")]) +
                   '</p></section>')
    out.append('</article></main></body></html>')
    return "\n".join(out)


def publish(target, data):
    index = json.loads(SOURCE.read_text(encoding="utf-8"))
    check(index, data)
    root = target / "cases"
    root.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, root / "index.json")
    (root / "index.html").write_text(render(index, data), encoding="utf-8")
    with (root / "sections.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["小节", "题名", "起页", "止页", "案例", "案例出处", "现场", "现场出处",
                         "数据故事", "题目", "原件定位", "性质", "印本"])
        for row in index["sections"]:
            cells = ["第 " + row["id"] + " 节", row["title"], *row["pages"]]
            for slot in SLOTS[:2]:
                v = row[slot]
                cells.extend([v["label"], " ".join(v["refs"])] if v else ["", ""])
            v = row["story"]
            cells.extend([v["id"], v["title"], " ".join(v["locators"])] if v else ["", "", ""])
            writer.writerow(cells + [index["status"], index["edition"]])
