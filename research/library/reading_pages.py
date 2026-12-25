"""Preserve the 247-page reference edition and its stable bibliography IDs."""
from html import escape
from pathlib import Path
import json
import re
import shutil

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1] / "book"
CURRENT = BOOK / "current"
SITE = "https://github.com/will-ww/COSP-Book/blob/main/book/"
EDITION = "COSP-20261222-247"
PAGE = re.compile(r'(?m)^<a id="p(\d+)"></a>$')
META = re.compile(r"(?m)^\*\*(?:([CT]\d+|\d+\.\d+)　｜　)?(.+?)　｜　合订稿第 (\d+) 页\*\*$")
CITE = re.compile(r"\[(L\d+)(?:　([^\]]+))?\]\((https://[^\s]+?)\)(?= · |$|[。 ，、])")
FRONT = ("readers", "preface", "guide", "introduction", "conclusion", "afterword", "afterword2")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(source):
    return [line.strip() for line in source.splitlines() if line.strip()]


def parse_text(chunk, records):
    """Return a page's prose, works cited, and other primary materials, in order."""
    body, refs, extra = [], [], []
    for line in lines(chunk):
        if (line.startswith(("<a id=", "## ", "### ", "联读　[", "合讲　[", "续读　["))
                or META.fullmatch(line) or line == "#### 参阅"):
            continue
        if line.startswith(("- ", "文中材料　")):
            for part in line.removeprefix("- ").removeprefix("文中材料　").split(" · "):
                ref = CITE.fullmatch(part)
                if not ref or ref[1] not in records or not ref[2]:
                    raise ValueError(f"未登记或格式无效的参阅 {part}")
                (refs if line.startswith("- ") else extra).append((ref[1], ref[2]))
        elif line.startswith("#### "):
            body.append(("h2", line[5:]))
        else:
            body.append(("p", line))
    if not body:
        raise ValueError("正文为空")
    return body, refs, extra


def annotated_shelf():
    """Keep the printed reading notes and the web catalogue in the same order."""
    shelf = load(HERE / "shelf.json")
    source = (CURRENT / "front/bookshelf-247.md").read_text(encoding="utf-8")
    n = 0
    for part in source.split("\n## ")[1:]:
        head, *books = part.split("\n### ")
        heading, question = lines(head)
        for offset, book in enumerate(books):
            title, by, *note = lines(book)
            if n >= len(shelf):
                raise ValueError("榕下书架有新书未编入资料库")
            b = shelf[n]
            if (b["no"] != f"{n+1:02d}" or not note or
                    title != "[{no} {title}]({url})".format(**b) or
                    by != "{by}　回读 {returnTo}".format(**b)):
                raise ValueError(f"书名、版本、回读章节或导读不符 {b['no']}")
            b["group"] = (heading, question) if offset == 0 else None
            b["note"] = note
            n += 1
    if not n or n != len(shelf):
        raise ValueError("榕下书架的书目与导读数量不符")
    return shelf


def readings(data):
    known = {x["key"]: x for x in data["items"]}
    records = {x["id"] for x in data["records"]}
    edition = load(CURRENT / "workbook-247.json")
    if edition["edition"] != EDITION:
        raise ValueError("请核对合订本版本")
    items = load(CURRENT / "data/concepts.json")["items"] + load(CURRENT / "data/theories.json")
    expected = {x["id"]: (x["page"], x["main"]) for x in items if x["page"] >= 31}
    outline = load(CURRENT / "data/outline.json")["chapters"]
    expected.update({s["id"]: (s["page"], s["id"]) for c in outline for s in c["sections"]
                     if s["mode"] == "综合论述"})
    entries, chapters, pages = {}, {}, []
    for ch in outline:
        n, method = ch["n"], ch["method"]
        source = (BOOK / f"chapters/{n:02d}/manuscript-247.md").read_text(encoding="utf-8")
        title = lines(source)[0].removeprefix("# ")
        blocks = PAGE.split(source)[1:]
        if int(blocks[0]) != ch["page"] or not title.endswith(ch["title"]):
            raise ValueError(f"章首页不符 {n}")
        chapters[n] = dict(title=title, method=method, names=known)
        pages.append(ch["page"])
        for raw, chunk in zip(blocks[2::2], blocks[3::2]):
            p = int(raw)
            pages.append(p)
            meta = META.search(chunk)
            if not meta or int(meta[3]) != p:
                raise ValueError(f"页眉与页码不符 {p}")
            code, kind = meta[1], meta[2]
            body, refs, extra = parse_text(chunk, records)
            if p == ch["page"] + 1:
                if (p != method["page"] or code or kind != "基本原理与方法"
                        or lines(chunk)[0] != "## " + method["title"]):
                    raise ValueError(f"方法页与联读表不符 {p}")
                chapters[n]["body"] = body
                continue
            heading = re.search(r"(?m)^### (.+)$", chunk)
            if code not in known or code not in expected or not heading:
                raise ValueError(f"无法定位第 {p} 页 {code}")
            start, section = expected[code]
            if section != known[code]["s"] or int(section.split(".")[0]) != n:
                raise ValueError(f"主讲节次不符 {code}")
            if code not in entries:
                if p != start or (kind != "综合论述" and heading[1] != known[code]["name"]):
                    raise ValueError(f"标题或起页不符 {code}")
                entries[code] = dict(code=code, title=heading[1], section=section, chapter=n, kind=kind,
                                     start=p, end=p+1, body=[], refs=[], extra=[], pages=[])
            entry = entries[code]
            if p != start + len(entry["pages"]) or kind != entry["kind"]:
                raise ValueError(f"续页不符 {code}")
            if p > start and kind == "综合论述":
                entry["body"].append(("h2", heading[1]))
            entry["pages"].append(p)
            entry["body"].extend(body)
            entry["refs"].extend(refs)
            entry["extra"].extend(extra)
    if (pages != list(range(31, 229)) or set(entries) != set(expected)
            or len(entries) != 83 or sum("body" in ch for ch in chapters.values()) != 16):
        raise ValueError("章节、方法或双页正文缺失")
    for x in entries.values():
        if len(x["refs"]) < 5 or len(x["pages"]) != 2:
            raise ValueError(f'双页或参阅不完整 {x["code"]}')
    shelf = annotated_shelf()
    if (len(shelf) != len({b["id"] for b in shelf}) or len(shelf) != edition["counts"]["books"]
            or any(b["id"] not in records or set(b["items"]) - known.keys() for b in shelf)):
        raise ValueError("榕下书架和资料库不符")
    return list(entries.values()), chapters


def link(url, label, style=""):
    return f'<a class="{style}" href="{escape(url)}">{escape(label)}</a>'


def write_page(out, name, title, body, links=""):
    menu = link("../#/library", "资料库", "ghost")
    menu += link("../cases/index.html", "案例与出处", "ghost")
    if name != "index":
        menu += link("index.html", "读本目录", "ghost")
    if name != "index-247":
        menu += link("index-247.html", "247 页资料版", "ghost")
    if name != "shelf":
        menu += link("shelf.html", "榕下书架", "ghost")
    if name.startswith("legacy-") or name.endswith("-247"):
        body = '<p class="caption">2026 年 12 月 22 日资料版 · 57 节　' + link("index.html", "阅读 308 页新版") + "</p>" + body
    (out / f"{name}.html").write_text(f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · 开源通识读本</title>
<link rel="icon" href="../mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css"></head>
<body><main class="wrap reading bookText">
<nav aria-label="阅读导航" class="buttons">{menu}{links}</nav>
<article><h1>{escape(title)}</h1>{body}</article>
</main></body></html>
""", encoding="utf-8")


def prose(items):
    return "".join(f"<{tag}>{escape(value)}</{tag}>" for tag, value in items)


def citations(refs, title):
    if not refs:
        return ""
    rows = "".join("<li>" + link("../#/record/" + ref, ref + "　" + label) + "</li>"
                   for ref, label in refs)
    return f'<section class="references"><h2>{title}</h2><ol>{rows}</ol></section>'


def publish_front(out):
    """Render only the front and back matter listed in FRONT. No raw HTML passes through."""
    nav = []
    for name in FRONT:
        title, *blocks = lines((CURRENT / f"front/{name}-247.md").read_text(encoding="utf-8"))
        title = title.removeprefix("# ")
        body = []
        for row in blocks:
            if re.fullmatch(r'<a id="p\d+"></a>', row):
                body.append(row)
                continue
            if row.startswith('<a id="'):
                continue
            if row.startswith("## "):
                body.append(f"<h2>{escape(row[3:])}</h2>")
            elif row.startswith("![") and row.endswith("(../figures/apache.svg)"):
                shutil.copyfile(CURRENT / "figures/apache.svg", out / "apache.svg")
                body.append('<img src="apache.svg" alt="' + escape(row[2:row.index("](")]) + '">')
            elif row.startswith("![") and row.endswith("(../figures/matching.svg)"):
                shutil.copyfile(CURRENT / "figures/matching.svg", out / "matching.svg")
                body.append('<img src="matching.svg" alt="' + escape(row[2:row.index("](")]) + '">')
            elif row.startswith("| "):
                if "---" not in row and "建议章次" not in row:
                    body.append("<p>" + escape("　".join(x.strip() for x in row.strip("|").split("|"))) + "</p>")
            elif row.startswith("**") and row.endswith("**"):
                body.append(f'<p><strong>{escape(row[2:-2])}</strong></p>')
            else:
                text = CITE.sub(lambda m: link("../#/record/" + m[1], m[1]), escape(row))
                body.append("<p>" + text + "</p>")
        body.append('<p class="caption">' + link(SITE + f"current/front/{name}-247.md", "原文与出处") + "</p>")
        write_page(out, name + "-247", title, "".join(body))
        nav.append(link(name + "-247.html", title))
    return nav


def build_readings(target, entries, chapters):
    out = target / "reading"
    out.mkdir(exist_ok=True, parents=True)
    front = publish_front(out)
    codes = {x["code"] for x in entries}
    known = chapters[1]["names"]

    def item(code):
        url = "legacy-" + code + ".html" if code in codes else "../#/item/" + code
        return link(url, known[code]["name"])

    books = []
    groups = []
    for b in annotated_shelf():
        if b["group"]:
            heading, question = b["group"]
            label = "从开源实践读起" if heading == "榕下书架" else heading
            groups.append(link("#group" + b["no"], label))
            books.append(f'<h2 id="group{b["no"]}">{escape(label)}</h2><p>{escape(question)}</p>')
        reading = re.sub(r"\d+", lambda m: link(f'index-247.html#ch{int(m[0]):02d}', m[0]),
                         escape(b["returnTo"]))
        reading = reading.replace("后记", link("afterword-247.html", "后记"))
        books.append(f'<section id="b{b["no"]}"><h3>' +
                     link("../#/record/" + b["id"], b["no"] + "　" + b["title"]) +
                     '</h3><p class="caption">' + escape(b["by"]) + "　·　回读 " + reading +
                     "</p>" + prose([("p", row) for row in b["note"]]) +
                     '<details><summary>联读　' + escape(b["lens"]) + "</summary><p>" +
                     escape(b["question"]) + "</p><p>" + " · ".join(map(item, b["items"])) +
                     "</p>" + ('<p class="caption">查阅出处　' +
                     " · ".join(link(url, label) for label, url in b["sources"]) +
                     "</p>" if b.get("sources") else "") + "</details></section>")
    write_page(out, "shelf-247", "榕下书架",
               "<p>十八本书，四组导读。书名可查资料，章号可回读相应章节。</p><p>" +
               "　·　".join(groups) + "</p><p>" + link("afterword2-247.html", "从协作网络看开源") +
               " · " + link(SITE + "current/front/bookshelf-247.md", "书架原文") +
               " · " + link("https://github.com/will-ww/COSP-Book/blob/main/research/library/network.md",
                             "跨学科配读") + "</p>" + "".join(books))

    sections = []
    for n, ch in chapters.items():
        m = ch["method"]
        path = f"legacy-method-{n:02d}"
        source = SITE + f"chapters/{n:02d}/manuscript-247.md"
        method = (f'<p class="caption">第 {n} 章　·　基本原理与方法　·　合订稿第 {m["page"]} 页</p>' +
                  prose(ch["body"]) + '<p>联读　' + item(m["concept"]) + ' · ' + item(m["theory"]) +
                  ' · ' + link("introduction-247.html", "卷首导论") + '</p><p class="caption">' +
                  link(source, "查看本章全文") + '</p>')
        back = link(f"index-247.html#ch{n:02d}", f"第 {n} 章", "ghost")
        write_page(out, path, m["title"], method, back)
        rows = []
        for x in entries:
            code = x["code"]
            if x["chapter"] != n:
                continue
            label = known[code]["name"] if x["kind"] == "综合论述" else x["title"]
            rows.append("<li>" + link(f"legacy-{code}.html", x["section"] + "　" + label) +
                        f' <span class="caption">{x["kind"]} · 第 {x["start"]}–{x["end"]} 页</span></li>')
            location = "7.3、8.1" if code == "T41" else x["section"]
            meta = f'{location}　·　{x["kind"]}　·　合订稿第 {x["start"]}–{x["end"]} 页'
            article = (f'<p class="caption">{meta}</p>' + prose(x["body"])
                       + citations(x["refs"], "参阅") + citations(x["extra"], "文中材料")
                       + '<p>' + link(path + ".html", m["title"]) + ' · ' + link(source, "本章全文")
                       + f'</p><p class="caption">{code} · {EDITION}</p>')
            write_page(out, "legacy-" + code, x["title"], article, back + link("../#/item/" + code, "配读资料", "ghost"))
        if n == 8:
            rows.insert(0, '<li>' + item("T41") + ' <span class="caption">与 7.3 合讲 · 第 136 页</span></li>')
        sections.append(f'<section id="ch{n:02d}"><h2>{escape(ch["title"])}</h2><p>' +
                        link(path + ".html", "基本原理与方法　" + m["title"]) + "</p><p>" +
                        escape(m["question"]) + "</p><ul>" + "".join(rows) + "</ul></section>")
    intro = ("<p>五篇十六章，57 节。38 个核心概念和 28 项重点学理，另有 17 节综合论述。"
             "从每章的“基本原理与方法”出发，可以把一个概念、一项学理与一个值得追问的问题联系起来。</p>"
             "<h2>卷首</h2><p>" + "　·　".join(front[:4]) + "</p>" +
             "<p>" + "　".join(link(f"#ch{n:02d}", f"第{n}章") for n in chapters) + "</p>")
    outro = '<h2>卷末</h2><p>' + '　·　'.join(front[4:] + [link("shelf-247.html", "榕下书架")]) + '</p>'
    write_page(out, "index-247", "开源通识读本 · 247 页资料版", intro + "".join(sections) + outro)
    # Old deep links still reach the corresponding entry and its current chapter.
    for code, x in known.items():
        if code not in codes and re.fullmatch(r"[CT]\d+", code):
            n = int(x["s"].split(".")[0])
            target_item = {"T29": "T41", "T34": "T41", "T01": "T38", "C53": "C29"}.get(code)
            paragraph = "<p>本版在第 " + x["s"] + " 节" + escape(x["typ"]) + "中保留这一主题。</p>"
            write_page(out, code, x["name"], paragraph + "<p>" + item(code) + " · " +
                       link(f"index-247.html#ch{n:02d}", "本章目录") +
                       (" · " + link(target_item + ".html", known[target_item]["name"]) if target_item else "") + "</p>")
