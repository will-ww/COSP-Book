"""复核 2026-12-16 样稿索引，或从卷首分工生成一章的编校工作页。"""

import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = "零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六".split()


def require(test, detail):
    if not test:
        raise ValueError(detail)


def chapter(section):
    return int(section.split(".")[0])


class Sample(HTMLParser):
    """检查离线排版样例引用的样式和图版。"""

    def __init__(self):
        super().__init__()
        self.sheets = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "page" in attrs.get("class", "").split():
            self.sheets += 1
        if tag in ("img", "link"):
            path = attrs["src" if tag == "img" else "href"]
            require((HERE / path).is_file(), f"缺少本地资源 {path}")


def check(data):
    chapters, concepts = data["chapters"], data["concepts"]
    require(data["pages"] == 130 and re.fullmatch("[0-9a-f]{64}", data["sha256"]), "版本记录不全")
    require([c["n"] for c in chapters] == list(range(1, 17)), "核对章序")
    printed = [c for c in chapters if c["page"] is not None]
    require([c["n"] for c in printed] == list(range(1, 9)), "本册为前八章")
    require([c["page"] for c in printed] == [1, 17, 30, 39, 52, 66, 83, 96], "核对章首页码")
    sections = {}
    for c in chapters:
        n = c["n"]
        require(c["title"] and c["sections"], f"第 {n} 章缺题名或节题")
        end = chapters[n]["page"] if n < 8 else 113
        prev = c["page"]
        for i, s in enumerate(c["sections"], 1):
            key = f"{n}.{i}"
            require(s["id"] == key and s["title"].strip(), f"节题或节号有误 {key}")
            pages = prev <= s["page"] < end if n <= 8 else s["page"] is None
            require(pages, f"核对起页 {key}")
            sections[key] = s
            prev = s["page"]
    require(len(sections) == 56 and sum(s["page"] is not None for s in sections.values()) == 27,
            "核对当册和卷首预列的节数")
    plan = json.loads((HERE.parent / "v3.2/data/baseline.json").read_text(encoding="utf-8"))
    for n in (12, 14):
        require(chapters[n - 1]["title"] == plan["chapters"][n - 1]["title"], f"同步第 {n} 章章名")
    strategy = plan["chapters"][13]
    require([s["title"] for s in chapters[13]["sections"]] == strategy["sections"], "同步第十四章节题")
    applications = {x["name"]: x["use_title"] for x in plan["concepts"] if x["use"] == 14}
    for x in concepts:
        if x["name"] in ("开放硬件", "著作权", "许可兼容"):
            require(x["use"].startswith("14.") and sections[x["use"]]["title"] == applications[x["name"]],
                    "核对第十四章应用位置 " + x["name"])
    expected = [f"{i:02}-{j}" for i in range(1, 7) for j in range(1, 7)]
    require([x["id"] for x in concepts] == expected, "核对六组编号")
    require(len({x["name"] for x in concepts}) == 36, "有重名概念")
    for x in concepts:
        key, main, use = x["id"], x["main"], x["use"]
        require(x["definition"].strip() and x["group"].strip(), f"核对释义与分组 {key}")
        require(main in sections and use in sections and main != use, f"核对主讲与应用 {key}")
        # 通过稿中“维护者”先在第四章使用，第九章系统讲解。
        if chapter(use) <= chapter(main):
            require((key, main, use) == ("03-3", "9.1", "4.1"), f"核对先行使用 {key}")
        n = chapter(main)
        if n <= 8:
            end = chapters[n]["page"] if n < 8 else 113
            require(sections[main]["page"] <= x["page"] < end, f"主讲页越界 {key}")
        else:
            require(x["page"] is None, f"后续章暂不标页码 {key}")
    require(sum(x["page"] is not None for x in concepts) == 25, "前八章应有 25 处主讲")
    for name in ("part", "chapter", "body", "concept"):
        require((HERE / "preview" / (name + ".jpg")).is_file(), f"缺少样页 {name}")
    sample = Sample()
    sample.feed((HERE / "index.html").read_text(encoding="utf-8"))
    sample.close()
    require(sample.sheets == 3, "核对三个可编辑排版样例")


def worksheet(data, n):
    c = data["chapters"][n - 1]
    state = "卷首预列，章题与分工须同本章专家定稿核对" if n > 8 else "前八章通过稿"
    print(f'# 第{NUM[n]}章　{c["title"]}\n')
    print(f'> 编校用 · {state}。编校信息不进入读者正文。\n')
    print('专家定稿〔版本、日期〕　复核〔姓名、日期〕\n')
    plan = json.loads((HERE.parent / "v3.2/data/baseline.json").read_text(encoding="utf-8"))
    entry = plan["chapters"][n - 1] if n in (12, 14) else None
    if entry:
        print(entry["q"], "\n")
    else:
        print('本章要讲清的问题〔填写〕　承接与推进〔填写〕\n')
    for s in c["sections"]:
        key = s["id"]
        print(f'## {key}　{s["title"]}\n')
        if entry:
            print(entry["tasks"][int(key.split(".")[1]) - 1], "\n")
            for topic in entry.get("topics", []):
                if topic["section"] == key:
                    print(f'**{topic["name"]}**　{topic["definition"]}\n')
        for x in data["concepts"]:
            if key not in (x["main"], x["use"]):
                continue
            desc = f'{x["id"]}　{x["name"]}'
            if x["main"] == key:
                cue = "前文使用" if chapter(x["use"]) < n else "重点应用"
                print(f'- **主讲　{desc}**　{x["definition"]}　{cue} {x["use"]}')
            else:
                cue = "先行使用" if chapter(x["main"]) > n else "重点应用"
                page = f'，本册第 {x["page"]} 页' if x["page"] else ""
                print(f'- **{cue}　{desc}**　主讲 {x["main"]}{page}')
        print('\n〔本节判断、成立条件、原稿位置、需核原件〕\n')
    print('## 合稿核对\n')
    print('- [ ] 正文独立讲清原理，定稿删改有据。')
    print('- [ ] 章首、正文、卷首索引和交叉引用一致。')
    print('- [ ] 章末回到案例，必要出处落在当页。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter", type=int, choices=range(1, 17), help="将本章编校工作页写到标准输出")
    parser.add_argument("--proof", type=Path, help="对照原 130 页通过稿的 SHA-256")
    args = parser.parse_args()
    data = json.loads((HERE / "reference.json").read_text(encoding="utf-8"))
    check(data)
    if args.proof:
        require(hashlib.sha256(args.proof.read_bytes()).hexdigest() == data["sha256"],
                "该文件与 2026-12-16 通过稿的字节不同，请核对版本")
    if args.chapter:
        worksheet(data, args.chapter)
    else:
        print("通过 · 16 章 56 节 · 当册 8 章 27 节 · 36 个概念中 25 个已主讲 · 4 张样页 · 3 个可编辑版面")
        if args.proof:
            print("通过稿文件校验一致")


if __name__ == "__main__":
    main()
