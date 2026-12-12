"""Assemble the visual plates and the canonical book charter into one review PDF."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
from xml.etree import ElementTree as ET

import fitz
from PIL import ImageFont

from render import BRAND, ROOT, build, normalize_reader_text

REPO_URL = "https://github.com/will-ww/COSP-Book/blob/main"
CHARTER = ROOT / "docs" / "constitution.md"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", {k: str(v) for k, v in attrs.items()})


def put(parent, x, y, size, classes, content, anchor="start"):
    label = element(parent, "text", x=x, y=y, **{
        "font-size": size, "class": classes, "text-anchor": anchor,
    })
    label.text = content


def charter_sections():
    blocks = re.split(r"^## ", CHARTER.read_text(encoding="utf-8"), flags=re.MULTILINE)
    intro = blocks[0].strip().split("\n\n")[-1]
    sections = []
    for block in blocks[1:]:
        title, body = block.split("\n", 1)
        paragraphs = [LINK.sub(r"\1", p.strip()) for p in body.strip().split("\n\n")]
        sections.append((title.strip(), paragraphs))
    return intro, sections


def load_body_face():
    output = subprocess.check_output(
        ["fc-match", "-f", "%{file}|%{index}", "Noto Serif CJK SC"], text=True
    )
    file, index = output.rsplit("|", 1)
    return ImageFont.truetype(file, 19, index=int(index or 0))


def wrap(text, font, width=648):
    # Keep English words intact and leave Chinese closing punctuation on its line.
    tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9’'.+/-]*|\s+|.", text)
    result, line = [], ""
    closing = "，。！？、）】》」”’％："
    for token in tokens:
        candidate = (line + token).lstrip()
        if line and token not in closing and font.getlength(candidate) > width - 18:
            result.append(line.rstrip())
            line = token.lstrip()
        else:
            line = candidate
    if line:
        result.append(line.rstrip())
    return result


def charter_page(intro, sections, number, font):
    sheet = ET.Element(f"{{{SVG}}}svg", {
        "width": "198mm", "height": "280mm", "viewBox": "0 0 792 1120",
    })
    element(sheet, "style").text = (BRAND / "tokens.css").read_text(encoding="utf-8")
    element(sheet, "rect", width=792, height=1120, **{"class": "paper"})
    put(sheet, 72, 66, 25, "display jade bold", "COSP")
    put(sheet, 720, 65, 15, "sans muted", "编写工作基线  /  v0.1", "end")
    element(sheet, "path", d="M72 87 H720", **{"class": "rule"})
    span = "、".join(section[0].split("　")[0] for section in sections)
    put(sheet, 72, 145, 17, "sans verm bold", span)
    put(sheet, 70, 207, 41, "serif jade bold", "《开源通识读本》编写宪法")
    y = 254
    if intro:
        for row in wrap(intro, font):
            put(sheet, 72, y, 19, "serif ink", row)
            y += 30
        y += 25
    for title, paragraphs in sections:
        put(sheet, 72, y + 8, 24, "serif jade bold", title)
        y += 54
        for paragraph in paragraphs:
            for row in wrap(paragraph, font):
                put(sheet, 72, y, 19, "serif ink", row)
                y += 30
            y += 8
        y += 22
    if y - 60 > 988:
        raise ValueError(f"Charter page {number} exceeds the print area; regroup its articles.")
    element(sheet, "path", d="M72 1007 H720", **{"class": "rule"})
    put(sheet, 72, 1038, 13, "sans muted", "仓库原文及所引资料　／　分章工作单")
    put(sheet, 72, 1070, 13, "sans muted", "开源通识读本  /  编写宪法     2026-12-12")
    put(sheet, 720, 1071, 18, "display jade bold", f"{number:02d}", "end")
    return ET.tostring(sheet, encoding="utf-8", xml_declaration=True)


def append_svg(book, source, tmp):
    pdf = tmp / (source.stem + ".pdf")
    subprocess.run(["inkscape", str(source), "--export-area-page", f"--export-filename={pdf}"],
                   check=True)
    with fitz.open(pdf) as page:
        book.insert_pdf(page)


def add_review(out):
    build(out)
    intro, sections = charter_sections()
    font = load_body_face()
    with tempfile.TemporaryDirectory() as directory, fitz.open(out / "COSP-visual-proof.pdf") as book:
        tmp = Path(directory)
        append_svg(book, BRAND / "identity" / "specimen.svg", tmp)
        toc = [[1, title, index] for index, title in enumerate(
            ["封面", "章首页", "产业关系与读数", "政策对读", "标识、色表与版心"], 1
        )]
        for start in range(0, len(sections), 2):
            number = len(book) + 1
            group = sections[start:start + 2]
            source = tmp / f"charter-{number}.svg"
            source.write_bytes(charter_page(intro if not start else "", group, number, font))
            append_svg(book, source, tmp)
            page = book[-1]
            for rect, target in [
                ((50, 722, 137, 742), "constitution.md"),
                ((137, 722, 242, 742), "chapter-workbook.md"),
            ]:
                page.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(rect),
                                  "uri": f"{REPO_URL}/docs/{target}"})
            toc.append([1, "编写宪法 · " + "、".join(t.split("　")[0] for t, _ in group), number])
        normalize_reader_text(book)
        book.set_toc(toc)
        book.set_metadata({"title": "COSP · 视觉体系与书籍编写宪法", "author": "COSP 编写组"})
        dest = tmp / "review.pdf"
        book.save(dest, garbage=4, deflate=True)
        (out / "COSP-review.pdf").write_bytes(dest.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    add_review(parser.parse_args().out)
