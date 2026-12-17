"""生成《开源通识读本》两页目录与一页核心概念矩阵，并核验排版、字体和链接。"""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf as pdf

from graphics import Canvas, W, H, S, N, L, T, tw

BOOK = Path(__file__).resolve().parents[1]
BUILD = BOOK / "build"
FOLIOS = ("iii", "iv", "viii")


def compose(d, B):
    parts = {p["n"]: p for p in d["parts"]}
    chs = {p["n"]: p for p in d["chapters"]}
    cons = d["concepts"]
    green, red, grey, main = "193C33", "A33620", "3E584E", "1C2C27"
    teal, bar, rule, white = "246761", "99B3A4", "BFCEC4", "FFFFFF"
    draw, line, box, dot = B.draw, B.line, B.rect, B.dot
    zh = "〇一二三四五"
    folio = FOLIOS
    LENGTH, cw = 478.94, 228.72
    a, z = 0, 0
    notes, links, titles, position, marks = [], [], {}, {}, {}

    def link(x, y, w, h, n, key=None):
        links.append([B.n - 1, [x, y, x + w, y + h], n, key])

    def page(j):
        nonlocal a, z
        odd = j == 0
        a = 62.38 if odd else 53.94
        z = a + LENGTH
        B.page()
        line(a, 63.2, z, 63.2, bar, 0.63)
        line(a, 770.9, z, 770.9, bar, 0.63)
        run = '全书目录　 /　 五篇十六章' if j < 2 else '怎样使用这本书　 /　 开源知识体系'
        if odd:
            draw(run, a, 44.6, 9.35, N, 1, green)
            draw('COSP', z - 69.4, 44.7, 9.45, L, 1, red, 1)
            draw('开源通识读本', z, 44.6, 9.55, N, 1, green, 1)
        else:
            draw('COSP', a, 44.7, 9.45, L, 1, red)
            draw('开源通识读本', a + 33.4, 44.6, 9.55, N, 1, green)
            draw(run, z, 44.6, 9.35, N, 1, green, 1)
        draw(['全书目录', '全书目录', '核心概念与章节矩阵'][j], a, 82.4, 21.8, S, 1, green)
        draw(['第一篇、第二篇', '第三篇、第四篇、第五篇', '36 个核心概念　×　16 章'][j], z, 90.8, 10.8, N, 1, red, 1)
        draw('全球视野下的中国开源之路', a if odd else z, 782.4, 9.15, N, 0, grey, 0 if odd else 1)
        draw(folio[j], z if odd else a, 780.9, 13.1, T, 1, green, 1 if odd else 0)

    def partmark(p, x, y):
        pp = parts[p]
        label = '第' + zh[p] + '篇'
        notes.append([1, label + '　' + pp['title'], B.n, y - 8])
        B.img('%02d' % p, x - 0.7, y, 34.8)
        draw(label, x + 44.4, y + 1, 10.1, N, 1, red)
        draw(pp['title'], x + 44.4, y + 17, 14.4, S, 1, green, width=cw - 44.4)
        draw(pp['intro'], x, y + 43.4, 10.1, N, 0, grey, width=cw)
        line(x, y + 64.6, x + cw, y + 64.6, green, 0.91)

    def column(j, x, cc, start, last, secfs=11.0):
        """等分本栏可用高度，第 13 章的长章名另留一行。"""
        slots = len(cc)
        lines = sum((len(chs[n]['sections']) for n in cc))
        gap = 1.87 if j == 0 else 1.74
        first = 1.2 if j == 0 else 1.17
        extra = 15.65 if '：' in chs[13]['title'] else 0
        pitch = (last - start - (extra if 13 in cc else 0)) / (lines - slots + slots * first + (slots - 1) * gap)
        y = start
        ylast = None
        for idx, n in enumerate(cc):
            if idx:
                y = ylast + gap * pitch
                line(x, y - (gap * pitch - 11.25) / 2 - 0.9, x + cw, y - (gap * pitch - 11.25) / 2 - 0.9, rule, 0.55)
            title = chs[n]['title']
            titles[n] = (j, y - 6)
            notes.append([2, '%02d　' % n + title, j + 1, y - 8])
            x2 = x + 24.2
            wide = cw - 24.2
            draw('%02d' % n, x, y + 0.45, 11.75, L, 1, red)
            chunk = title.split('：') if n == 13 else [title]
            link(x, y - 4, cw, 18 + (extra if n == 13 else 0), n, 'matrix')
            fs = 11.95 if j == 0 else 11.7
            while max((tw(s, fs, N, 1) for s in chunk)) > wide + 0.01:
                fs -= 0.05
            for ii, sub in enumerate(chunk):
                if ii:
                    y += extra
                draw(sub, x2, y, fs, N, 1, green, width=wide)
            y += first * pitch
            for ii, text in enumerate(chs[n]['sections']):
                if ii:
                    y += pitch
                f = secfs
                face = T + ',' + S if re.search('[a-zA-Z]', text) else S
                while tw(text, f, face) > wide + 0.08 and f > 10:
                    f = max(10, f - 0.05)
                draw(text, x2, y, f, face, 0, main, width=wide)
                position[n, text] = (j, y - 5)
                ylast = y
        assert abs(ylast - last) < 0.05

    def focus(ns, y, h):
        questions = {int(k): v for k, v in d['focus_questions'].items()}
        box(a, y, LENGTH, h * len(ns), 'F1F5F0')
        box(a, y, 2.35, h * len(ns), '26624D')
        pw = max((tw('第 ' + str(k) + ' 章　' + chs[k]['focus'], 10.05, N, 1) for k in ns))
        p = a + 11 + pw + 10.5
        for i, n in enumerate(ns):
            offset = y + i * h
            if i:
                line(a + 10, offset, z - 10, offset, 'CCD8CF', 0.5)
            lab = '第 ' + str(n) + ' 章　' + chs[n]['focus']
            draw(lab, a + 10.8, offset + (h - 10.05) / 2, 10.05, N, 1, red)
            line(p, offset + h * 0.274, p, offset + h * 0.726, 'ADBFAD', 0.72)
            msg = questions[n]
            fs = 10.85
            while tw(msg, fs, S, 0) > z - p - 19:
                fs -= 0.05
            draw(msg, p + 10, offset + (h - fs) / 2, fs, S, 0, green, width=z - p - 18)
            link(a, offset, LENGTH, h, n)

    def for_readers():
        y = 625.6
        line(a, y - 7, z, y - 7, '89A997', 0.67)
        draw('四类读者选读', a, y, 10.6, N, 1, green)
        draw('从关心的问题出发', a + 147, y + 0.5, 9.35, N, 0, grey)
        draw('建议章次', z - 42, y + 0.5, 9.35, N, 0, grey, 0.5)
        line(a, y + 16, z, y + 16, rule, 0.44)
        for i, rr in enumerate(d['readers']):
            top = y + 21.7 + i * 18.2
            if i:
                line(a, top - 4.4, z, top - 4.4, 'D1DED3', 0.39)
            draw(rr['name'], a, top, 9.6, N, 1, green, width=142)
            draw(rr['q'], a + 147, top - 0.1, 10.05, S, 0, main, width=244)
            for ik, n in enumerate(rr['chapters']):
                cx = z - 72 + ik * 30
                draw('%02d' % n, cx, top + 0.05, 10.15, L, 1, teal, 0.5)
                link(cx - 11, top - 3, 22, 15.1, n, None)
                if ik != 2:
                    x = cx + 15
                    cy = top + 4.67
                    line(x - 3.6, cy, x + 3.6, cy, '74948A', 0.58)
                    line(x + 1.3, cy - 1.75, x + 3.6, cy, '74948A', 0.58)
                    line(x + 1.3, cy + 1.75, x + 3.6, cy, '74948A', 0.58)

    # 目录第一面和第二面，各占两栏。
    page(0)
    for k in range(2):
        x = a + k * (LENGTH - cw)
        partmark(k + 1, x, 119.6)
        column(0, x, list(range(1 + 4 * k, 5 + 4 * k)), 197.1, 591.7, 11.03)
    for_readers()
    focus([5], 722.1, 35.6)
    page(1)
    for k in range(2):
        x = a + k * (LENGTH - cw)
        partmark(k + 3, x, 119.6)
        column(1, x, list(range(9 + 3 * k, 12 + 3 * k)), 197.1, 473.1, 10.78)
    yy = 501.5
    line(a, yy - 1, z, yy - 1, green, 0.9)
    notes.append([1, '第五篇　' + parts[5]['title'], 2, yy - 8])
    # 第五篇合并原第五、六篇，沿用原第六篇的图记。
    B.img('06', a - 0.5, yy + 6.5, 32.5)
    draw('第五篇', a + 41, yy + 18, 10.2, N, 1, red)
    draw(parts[5]['title'], a + 84.1, yy + 15.4, 14.25, S, 1, green, width=165)
    draw(parts[5]['intro'], z, yy + 18.35, 10.2, N, 0, grey, 1, width=225)
    line(a, yy + 45.3, z, yy + 45.3, green, 0.88)
    for k in range(2):
        x = a + k * (LENGTH - cw)
        column(1, x, [15 + k], 561.0, 662.25, 11.05)
    focus([13, 16], 697.7, 29.9)

    # 章节矩阵。每行用主讲、重点应用、简要提及三类标记。
    page(2)
    notes.append([1, '核心概念与章节矩阵', 3, 30])

    def sign(role, x, y):
        if role == 'M':
            box(x - 3.6, y - 3.6, 7.2, 7.2, 'AE3823')
        if role == 'U':
            dot(x, y, 3.08, '146A64', 1.32)
        if role == 'R':
            dot(x, y, 1.51, '536E61')
    for dx, tag, label in [(5.5, 'M', '主讲'), (72, 'U', '重点应用'), (155, 'R', '简要提及')]:
        sign(tag, a + dx, 129.2)
        draw(label, a + dx + 10.5, 124.7, 10.0, N, 1, green)
    draw('横看概念分布，竖看各章分工。', z, 124.45, 10, N, 0, grey, 1, width=228)
    gy = 148.7
    g = 23
    ident = 124
    loc = 56
    gx = a + g + ident + loc
    w = (z - gx) / 16
    h = 14.39
    bodyY = gy + 32.6
    end = bodyY + 36 * h
    box(a, gy, gx - a, 32.6, 'E7EEE9')
    draw('分枝', a + g / 2, gy + 12.25, 8.85, N, 1, green, 0.5)
    draw('编号与概念', a + g + ident / 2, gy + 12.1, 9.1, N, 1, green, 0.5)
    draw('主讲与应用', gx - loc / 2, gy + 5.7, 8.7, N, 1, green, 0.5)
    draw('章次', gx - loc / 2, gy + 18.2, 8.45, N, 0, grey, 0.5)
    line(a + g, gy, a + g, bodyY, 'C6D5CC', 0.44)
    line(gx - loc, gy, gx - loc, bodyY, 'AEBCB4', 0.6)
    for k, pt in parts.items():
        left = gx + (pt['start'] - 1) * w
        ww = w * (pt['end'] + 1 - pt['start'])
        box(left, gy, ww, 16.7, green if k % 2 else '405C52')
        draw('第' + zh[k] + '篇', left + ww / 2, gy + 4.65, 8.55, N, 1, white, 0.5, width=ww - 1.2)
    for n in range(1, 17):
        x = gx + (n - 1) * w
        box(x, gy + 16.7, w, 15.9, 'E7EEE9')
        draw(str(n), x + w / 2, gy + 20.86, 9.3, L, 1, green, 0.5)
        link(x, gy + 16.7, w, 15.9, n)
    bc = ['216246', '36548B', '1B7078', '955116', '606E22', 'A2372B']
    for i, v in enumerate(cons):
        k = i // 6
        y = bodyY + i * h
        my = y + h / 2
        col = bc[k]
        bg = 'F0F4F1' if i % 2 else white
        box(a + g, y, LENGTH - g, h, bg)
        if i % 6 == 0:
            box(a, y, g, h * 6, col)
            label = v['branch']
            draw('0' + str(k + 1), a + g / 2, y + 7.7, 9.0, L, 1, white, 0.5)
            lead = 11.35
            start = y + 21.2 + lead * (5 - len(label)) / 2
            for p, letter in enumerate(label):
                draw(letter, a + g / 2, start + lead * p, 9.45, N, 1, white, 0.5)
        B.img(v['id'], a + g + 4.1, my - 5.45, 10.9)
        draw(v['id'], a + g + 18.4, my - 3.6, 8.75, L, 1, col)
        draw(v['name'], a + g + 41.6, my - 4.15, 9.5, N, 0, main, width=ident - 43)
        mid = gx - loc / 2
        draw(str(v['main']), mid - 14.4, my - 3.87, 9.2, L, 1, red, 0.5)
        draw(str(v['use']), mid + 14.4, my - 3.87, 9.2, L, 1, teal, 0.5)
        line(mid - 4.4, my, mid + 4.4, my, grey, 0.64)
        line(mid + 1.8, my - 1.85, mid + 4.4, my, grey, 0.64)
        line(mid + 1.8, my + 1.85, mid + 4.4, my, grey, 0.64)
        link(gx - loc, y, loc / 2, h, v['main'], v['main_title'])
        link(mid, y, loc / 2, h, v['use'], v['use_title'])
        for n in range(1, 17):
            role = 'M' if n == v['main'] else 'U' if n == v['use'] else 'R' if n in v['refs'] else '-'
            if role == '-':
                continue
            x = gx + (n - 0.5) * w
            sign(role, x, my)
            marks[i, n] = role
            if role in ['M', 'U']:
                link(x - w / 2, y, w, h, n, v['main_title' if role == 'M' else 'use_title'])
    for i in range(37):
        y = bodyY + i * h
        line(a + (g if i % 6 else 0), y, z, y, 'A3BFB1' if not i % 6 else 'D6E0D9', 0.58 if not i % 6 else 0.28)
    line(gx - loc, bodyY, gx - loc, end, 'AEBCB4', 0.54)
    for n in range(17):
        x = gx + n * w
        heavy = n in [0, 4, 8, 11, 14, 16]
        line(x, gy + 16.7 if heavy else bodyY, x, end, '96B3A4' if heavy else 'D0DAD4', 0.54 if heavy else 0.34)
    draw('读一行', a, 716.5, 10.1, N, 1, red)
    model = next((v for v in cons if v['id'] == '02-6'))
    draw(f"第 {model['main']} 章解释模型许可，第 {model['use']} 章结合{model['use_title']}辨析授权条件。", a + 46, 716.6, 10.55, S, 0, main, width=LENGTH - 46)
    draw('读一列', a, 740.0, 10.1, N, 1, red)
    count = sum((v['use'] == 16 for v in cons))
    draw(f'第 16 章综合运用 {count} 个概念，分析制度供给、公共投入成效与组织决策。', a + 46, 740.1, 10.55, S, 0, main, width=LENGTH - 46)

    goals = []
    for src, rect, chapter, key in links:
        if key == "matrix":
            dest = 2, 144
        elif key:
            dest = position[chapter, key]
        else:
            dest = titles[chapter]
        goals.append((src, rect, *dest))
    return notes, goals, marks


def navigation(doc, notes, goals):
    doc.set_metadata({
        "title": "《开源通识读本》全书目录 · 核心概念与章节矩阵",
        "author": "《开源通识读本》编写组",
        "creator": "COSP",
        "subject": "五篇十六章 · 57 个二级标题",
    })
    doc.set_page_labels([
        {"startpage": 0, "style": "r", "firstpagenum": 3, "prefix": ""},
        {"startpage": 2, "style": "r", "firstpagenum": 8, "prefix": ""},
    ])
    doc.xref_set_key(doc.pdf_catalog(), "Lang", "(zh-CN)")
    doc.xref_set_key(doc.pdf_catalog(), "PageLayout", "/SinglePage")
    doc.xref_set_key(doc.pdf_catalog(), "ViewerPreferences",
                     "<</PrintScaling /None /Duplex /DuplexFlipLongEdge /DisplayDocTitle true >>")
    doc.set_toc(notes, collapse=1)
    for page in doc:
        # 清理 Cairo 插入的空标记，以便全文检索中文标题。
        for ref in page.get_contents():
            stream = doc.xref_stream(ref)
            empty = b"/Span << /ActualText <feff0020> >> BDC\nEMC"
            if empty in stream:
                doc.update_stream(ref, stream.replace(empty, b""))
    for src, rect, dest, y in goals:
        doc[src].insert_link({
            "kind": pdf.LINK_GOTO, "page": dest, "to": pdf.Point(0, y), "from": pdf.Rect(rect),
        })


def compact(s):
    return "".join(s.split())


def check(doc, data, goals, bounds, marks):
    assert len(doc) == 3 and len(doc.get_toc()) == 22
    chapters, concepts = data["chapters"], data["concepts"]
    assert len(chapters) == 16 and sum(len(c["sections"]) for c in chapters) == 57
    fonts = set()
    for i, page in enumerate(doc):
        assert abs(page.rect.width - W) < .01 and abs(page.rect.height - H) < .01
        assert page.get_label() == FOLIOS[i]
        expected = [(dst, y) for src, rect, dst, y in goals if src == i]
        links = page.get_links()
        assert len(links) == len(expected)
        for obj, (dst, y) in zip(links, expected):
            assert obj["page"] == dst and abs(obj["to"].y - y) < .1
        text = compact(page.get_text())
        assert not re.search(r"\d[.．]\d", text)
        if i < 2:
            for c in chapters[i * 8:(i + 1) * 8]:
                chapter_name = c["title"].replace("：", "") if c["n"] == 13 else c["title"]
                assert compact(chapter_name) in text, chapter_name
                for s in c["sections"]:
                    assert compact(s) in text, s
        else:
            for x in concepts:
                assert x["id"] in text and x["name"] in text
        blocks = [item[1:] for item in bounds if item[0] == i + 1]
        for ix, (label, x, y, w, h) in enumerate(blocks):
            assert compact(label) in text, label
            assert x > 50 and x + w < W - 50 and y > 30 and y + h < H - 30
            for other, a, b, u, v in blocks[:ix]:
                overlap = min(x + w, a + u) - max(x, a), min(y + h, b + v) - max(y, b)
                assert min(overlap) < .4, (label, other)
        fonts.update(item[0] for item in page.get_fonts())
        print(f"{page.get_label()} 页 · {len(blocks)} 处文字 · {len(links)} 个链接")
    assert all(doc.extract_font(i)[3] for i in fonts)
    old = (BOOK.parent / "v3.0/data/baseline.json").read_text(encoding="utf-8")
    originals = json.loads(old)["concepts"]
    assert len(originals) == len(concepts) == 36
    for row, (v, original) in enumerate(zip(concepts, originals)):
        assert all(v[k] == original[k] for k in ("name", "id", "def", "branch"))
        assert 1 <= v["main"] < v["use"] <= 16
        expected = {k: "R" for k in v["refs"]}
        for key, role in [("main", "M"), ("use", "U")]:
            n = v[key]
            assert n not in expected
            expected[n] = role
            assert v[key + "_title"] in chapters[n - 1]["sections"]
        for n in range(1, 17):
            assert marks.get((row, n)) == expected.get(n)
    print(f"已核对 576 个矩阵格、{len(marks)} 个标记和 {len(fonts)} 个嵌入字体。")


def main():
    if not __debug__:
        raise RuntimeError("请关闭 Python 的 -O 参数，以便执行印前检查。")
    data = json.loads((BOOK / "data/baseline.json").read_text(encoding="utf-8"))
    BUILD.mkdir(exist_ok=True)
    out = BUILD / "COSP_目录与概念矩阵_A4.pdf"
    with TemporaryDirectory(dir=BUILD) as tmp:
        raw = Path(tmp) / "pages.pdf"
        draft = Path(tmp) / "checked.pdf"
        canvas = Canvas(raw)
        try:
            notes, goals, marks = compose(data, canvas)
        finally:
            canvas.close()
        with pdf.open(raw) as doc:
            navigation(doc, notes, goals)
            doc.save(draft, garbage=4, deflate=True)
        with pdf.open(draft) as doc:
            check(doc, data, goals, canvas.bounds, marks)
        draft.replace(out)
    print(out)


if __name__ == "__main__":
    main()
