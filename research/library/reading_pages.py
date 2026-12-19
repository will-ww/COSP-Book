"""Build the public knowledge readings from the archived 209-page edition source."""
from html import escape
from pathlib import Path
import re

SOURCE = Path(__file__).with_name("reading")
EDITION = "COSP-20261219-209"
META = re.compile(r"^([CT][0-9]+)　｜　(.+?)　｜　合订稿第 (\d+)—(\d+) 页$")
REF = re.compile(r"^- \[(L[0-9]+)[　 ]([^\]]+)\]\((https://[^\s]+)\)$")
CHAPTERS = range(1, 17)
SITE = "https://github.com/will-ww/COSP-Book/blob/main/research/library/reading/"


def readings(data):
    known = {x["key"]: x for x in data["items"]}
    records = {x["id"] for x in data["records"]}
    sections = {x["id"] for x in data["sections"]}
    entries, chapters, seen, pages = [], {}, set(), set()
    for chapter in CHAPTERS:
        source = (SOURCE / f"{chapter:02d}.md").read_text(encoding="utf-8")
        title, *chunks = re.split(r"(?m)^## ", source)
        chapters[chapter] = title.splitlines()[0].removeprefix("# ")
        section = None
        for chunk in chunks:
            lines = [line.strip() for line in chunk.splitlines() if line.strip()]
            heading = lines[0]
            if match := re.match(r"^(\d+\.\d+)　", heading):
                section = match.group(1)
                continue
            if heading == "章末回看":
                continue
            match = META.fullmatch(lines[1]) if len(lines) > 1 else None
            if not match or section not in sections:
                raise ValueError(f"第 {chapter} 章条目格式无效：{heading}")
            code, kind, start, end = match.groups()
            start, end = int(start), int(end)
            if code not in known or code in seen or known[code]["s"] != section:
                raise ValueError(f"知识条目或节号无法与资料目录对齐：{code} / {section}")
            if end != start + 1 or not 24 <= start < end <= 202 or start in pages or end in pages:
                raise ValueError(f"页码无效或重叠：{code}")
            seen.add(code)
            pages.update((start, end))
            body, refs = [], []
            cite = False
            for line in lines[2:]:
                if line == "### 参阅":
                    cite = True
                    continue
                if cite:
                    ref = REF.fullmatch(line)
                    if not ref or ref.group(1) not in records:
                        raise ValueError(f"未登记或格式无效的参阅：{code} / {line}")
                    refs.append((ref.group(1), ref.group(2)))
                elif line.startswith("### "):
                    body.append(("h2", line[4:]))
                elif line.startswith("#") or line.startswith("- "):
                    raise ValueError(f"不支持的正文格式：{code} / {line}")
                else:
                    body.append(("p", line))
            if len(refs) != 5 or len(set(code for code, _ in refs)) != 5 or not body:
                raise ValueError(f"正文或五条参阅不完整：{code}")
            entries.append(dict(code=code, title=heading, kind=kind, start=start, end=end,
                                section=section, chapter=chapter, body=body, refs=refs))
    if len(entries) != 82:
        raise ValueError(f"应有 82 项双页释义，实际 {len(entries)} 项")
    return entries, chapters


def page(title, links, body):
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · 开源知识库</title>
<link rel="icon" href="../mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css"></head>
<body><main class="wrap reading">
<nav aria-label="阅读导航" class="buttons">{links}</nav>
{body}
</main></body></html>
"""


HOME = '<a class="ghost" href="../#/library">返回 Web 资源库</a>'


def build_readings(target, entries, chapters):
    out = target / "reading"
    out.mkdir(exist_ok=True, parents=True)
    index = []
    for chapter, title in chapters.items():
        listing = "".join(f'<li><a href="{x["code"]}.html">{escape(x["title"])}</a> '
                          f'<span class="caption">{x["code"]} · 第 {x["start"]}–{x["end"]} 页</span></li>'
                          for x in entries if x["chapter"] == chapter)
        index.append(f'<section class="block" id="ch{chapter:02d}"><h2>{escape(title)}</h2><ul>{listing}</ul></section>')
    intro = ("<h1>开源通识读本 · 概念与学理</h1>"
             "<p>209 页合订版的 82 项公开释义，沿用原条目编号、页码及参阅文献。"
             "本页不是出版定稿，不含评审印样和编写组材料。</p>")
    (out / "index.html").write_text(page("概念与学理", HOME, intro + "".join(index)), encoding="utf-8")
    for x in entries:
        code, chapter = x["code"], x["chapter"]
        nav = (HOME + f'<a class="ghost" href="index.html#ch{chapter:02d}">回到第 {chapter} 章目录</a>'
               f'<a class="ghost" href="../#/item/{code}">查看知识库条目</a>')
        body = "".join(f"<{tag}>{escape(value)}</{tag}>" for tag, value in x["body"])
        citations = "".join(f'<li><a href="../#/record/{ref}">{ref}　{escape(label)}</a></li>'
                            for ref, label in x["refs"])
        source = SITE + f"{chapter:02d}.md"
        article = (f'<article><header><p class="meta">{code} · {escape(x["kind"])} · {EDITION}</p>'
                   f'<h1>{escape(x["title"])}</h1><p>第 {x["section"]} 节 · 合订本第 {x["start"]}–{x["end"]} 页</p>'
                   f'</header>{body}<h2>参阅</h2><ol>{citations}</ol>'
                   f'<p><a href="{source}">在 GitHub 查看本章源文</a></p></article>')
        (out / f"{code}.html").write_text(page(x["title"], nav, article), encoding="utf-8")
