"""Build the public story shelf and its reusable, source-linked reading copies."""
from collections import Counter
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
SITE = "https://will-ww.github.io/COSP-Book/#/"
TOPICS = {
    "talent": "开源人才成长", "enterprise": "企业协同", "dependency": "全球技术依赖",
    "china": "中国开源贡献", "ai": "人工智能与开源创新"
}
CODES = {"L614": "S71", "L615": "S72", "L616": "S73"}
FIELDS = "id section title key subtitle period status calculation limit question note".split()
LISTS = "text keywords locators sources tables related".split()
SNAPSHOT = "2026-12-21"


def check(ok, msg):
    if not ok:
        raise ValueError("数据故事 · " + msg)


def inspect_story(s, data, hidden):
    code = s["id"]
    check(set(s) == set(FIELDS + LISTS + ["series", "chart"]), code + " 字段清单不符")
    check(re.fullmatch(r"DS(?:0[1-9]|[1-9]\d+)", code), code + " 编号错误")

    def safe(t):
        return isinstance(t, str) and t.strip() and not hidden.search(t) and not re.search(r"https?://|[|\x60]", t)

    check(all(safe(s[k]) for k in FIELDS), code + " 文字缺失或不宜公开")
    check(all(isinstance(s[k], list) and all(safe(x) for x in s[k]) and len(set(s[k])) == len(s[k])
              for k in LISTS), code + " 列表含重复项或非公开文字")
    check(len(s["text"]) == 2 and len(s["keywords"]) >= 2 and s["locators"] and s["related"],
          code + " 缺正文、关键词、定位或联读")
    check(s["section"] in {x["id"] for x in data["sections"]}, code + " 读本节号无效")
    c = s["chart"]
    check(set(c) == {"kind", "name", "units", "rows"} and c["kind"] in ("条", "分", "表")
          and safe(c["name"]) and isinstance(c["rows"], list) and len(c["rows"]) > 1, code + " 图表不完整")
    rows = c["rows"]
    check(all(isinstance(r, list) and len(r) == len(rows[0]) >= 2 and all(safe(v) for v in r)
              for r in rows), code + " 读数缺项")
    if c["kind"] == "表":
        check(c["units"] == "" and len(rows) >= 3, code + " 表格字段不符")
    else:
        check(safe(c["units"]) and len(rows[0]) == 2 and all(re.fullmatch(r"\d+(?:\.\d+)?", r[1])
              for r in rows) and any(float(r[1]) > 0 for r in rows), code + " 数值或单位错误")
    docs = {x["key"]: x for x in data["archive"]["docs"]}
    refs = set()
    for pos in s["locators"]:
        key, _, where = pos.partition("#")
        doc = docs.get(key)
        check(doc and doc["id"] in CODES, code + " 非指定原件")
        prefix = "B" if doc["id"] == "L616" else "P"
        check(re.fullmatch(prefix + r"\d{4}(?:[、–]" + prefix + r"\d{4})*", where)
              and all(0 < int(x) <= doc["units"] for x in re.findall(r"\d+", where)),
              code + " 定位不在存档范围 " + pos)
        refs.add(doc["id"])
    check(refs == set(s["sources"]), code + " 来源和定位不一致")
    ds = data["datasets"]
    files = {k["key"]: k for k in ds["registry"]["files"]}
    check(all(k in files and files[k]["source"] in refs for k in s["tables"]), code + " 底表来源不符")
    check(isinstance(s["series"], list) and bool(s["series"]) == ("L616" in refs), code + " 月表标记错误")
    series = {(m["repo"], m["metric"]) for m in ds["monthly"]}
    definitions = {k["id"]: k["ref"] for k in ds["metrics"] if k["group"] == "O"}
    for pair in s["series"]:
        check(isinstance(pair, list) and len(pair) == 2 and tuple(pair) in series
              and definitions[pair[1]] in {p.split("#")[0] for p in s["locators"]}, code + " 指标或仓库不符")


def audit(by_id, ds):
    """Recompute frozen month comparisons, set operations and grade totals without a live API."""
    def values(code):
        return [float(r[1]) for r in by_id[code]["chart"]["rows"]]

    months = [m["ids"] for m in ds["rankmonths"]]
    check([m["month"] for m in ds["rankmonths"]] == [f"2026-{i:02}" for i in range(1, 9)], "排名月份有变化")
    counts = Counter(x for m in months for x in m)
    common = set(months[6]) & set(months[7])
    returned = (set(months[7]) - common) & set().union(*months[:6])
    check(values("DS27") == [len(common), len(returned), len(months[7])-len(common)-len(returned)], "DS27 回榜复算")
    check(values("DS88") == [sum(x == i for x in counts.values()) for i in (1, 8)] + [len(counts)], "DS88 在榜月份")
    check(values("DS89") == [len(set(months[0]) & set(months[-1])), len(set.intersection(*map(set, months))),
                             len(months[0])], "DS89 留榜复算")
    accounts = Counter(x["id"].split("/")[0] for x in ds["modelrank"])
    check(len(accounts) == 22 and all(accounts[k] == int(n) for k, n in by_id["DS90"]["chart"]["rows"]),
          "DS90 发布账号")
    june = {x["id"]: x["derivatives"] for x in ds["modelrank"]}
    check(values("DS91") == [june["Qwen/Qwen2.5-7B-Instruct"], june["Qwen/Qwen2.5-7B"]], "DS91 直接派生")
    grades = [s["grade"] for s in ds["models"]]
    material = sum(g[1] >= "3" for g in grades)
    permission = sum(g[3] >= "2" for g in grades)
    high = sum(g[1] >= "3" and g[3] >= "2" for g in grades)
    check(values("DS23") == [len(grades), permission, high] and values("DS98") == [material, high], "分级复核")
    months = {(s["repo"], s["metric"]): s["months"] for s in ds["monthly"]}

    def read(code, lookups):
        return [months[tuple(by_id[code]["series"][i])].get(f"2026-{m:02}") for i, m in lookups]

    for code, lookups in {"DS43": [(0, 7), (1, 7)], "DS44": [(0, 1), (0, 2), (1, 2)],
                          "DS73": [(0, 11), (1, 11)], "DS87": [(0, 11), (0, 9)]}.items():
        check(values(code) == read(code, lookups), code + " 月值不符")
    check(read("DS87", [(0, 10)]) == [None], "DS87 缺值不可填零")
    for code in ("DS10", "DS25"):
        rows = by_id[code]["chart"]["rows"][1:]
        for i, row in enumerate(rows):
            loc = [(i, 10), (i, 11)] if code == "DS10" else [(0, 10+i), (1, 10+i)]
            check(list(map(float, row[1:3])) == read(code, loc), code + " 月份对照")


def compile_stories(data, unique_keys, hidden):
    result = []
    sections = {s["id"]: s["title"] for s in data["sections"]}
    check(data["datasets"]["registry"]["date"] == SNAPSHOT, "请先复核归档版本")
    for slug, title in TOPICS.items():
        rows = json.loads((HERE / "stories" / (slug + ".json")).read_text(encoding="utf-8"),
                          object_pairs_hook=unique_keys)
        check(len(rows) >= 20, slug + " 首期内容缺失")
        for s in rows:
            inspect_story(s, data, hidden)
            result.append(dict(s, topic=slug, theme=title, sectionTitle=sections[s["section"]]))
    by_id = {s["id"]: s for s in result}
    check(len(by_id) == len(result) == len(set(s["title"] for s in result)), "重号或重名")
    check({f"DS{i:02}" for i in range(1, 101)} <= by_id.keys(), "首期编号缺失")
    for s in result:
        check(all(k in by_id and k != s["id"] for k in s["related"]), s["id"] + " 联读链接无效")
    audit(by_id, data["datasets"])
    return result


def markdown(s, sources, files):
    c = s["chart"]
    rows = c["rows"] if c["kind"] == "表" else [["项目", c["units"]]] + c["rows"]
    lines = ["# " + s["id"] + "　" + s["title"], s["theme"] + " · " + s["period"] + " · " + s["status"],
             "**" + s["key"] + "**　" + s["subtitle"], s["text"][0], "## " + c["name"]]
    grid = [rows[0], ["---"] * len(rows[0])] + rows[1:]
    lines += ["\n".join("| " + " | ".join(r) + " |" for r in grid), s["calculation"], s["text"][1],
              "## 解释边界", s["limit"], "## 继续追问", s["question"], "## 核对原件",
              "记录版本　" + SNAPSHOT + "　·　" + "　".join(s["locators"]), s["note"]]
    for k in s["sources"]:
        lines.append(f"[{k} / {CODES[k]}　{sources[k]['title']}]({SITE}record/{k})")
    for k in s["tables"]:
        f = files[k]
        lines.append(f"[{k}　{f['name']}]({f.get('url', SITE+'topic/data?table='+k)})")
    for repo, field in s["series"]:
        lines.append(f"[{repo} · {field}]({SITE}topic/data?tab=monthly&repo={repo}&metric={field}&period=2026)")
    lines += [f"[{s['section']}　{s['sectionTitle']}]({SITE}section/{s['section']})",
              f"[回到故事]({SITE}story/{s['id']})　" + "　".join(f"[{k}]({SITE}story/{k})" for k in s["related"])]
    return "\n\n".join(lines) + "\n"


def publish(target, data):
    root = target / "stories"
    root.mkdir(parents=True, exist_ok=True)
    for fn in ("stories.js", "stories.css"):
        shutil.copyfile(HERE.parents[1] / "site" / fn, target / fn)
    items = sorted(data["stories"], key=lambda s: int(s["id"][2:]))
    sources = {r["id"]: r for r in data["records"] if r["id"] in CODES}
    ds = data["datasets"]
    files = {f["key"]: f for f in ds["registry"]["files"]}
    buf = io.StringIO(newline="")
    writer = csv.writer(buf)
    writer.writerow("编号 主题 标题 结论 统计期 口径 节号 来源 定位 原表 在线阅读".split())
    package = {}
    for s in items:
        code = s["id"]
        writer.writerow([code, s["theme"], s["title"], s["key"], s["period"], s["status"], s["section"],
                         " ".join(s["sources"]), " ".join(s["locators"]), " ".join(s["tables"]), SITE+"story/"+code])
        package[code+".md"] = markdown(s, sources, files)
    package["catalog.csv"] = "\ufeff" + buf.getvalue()
    used = {p.split("#")[0] for s in items for p in s["locators"]}
    manifest = {
        "snapshot": SNAPSHOT,
        "documents": [{k: d[k] for k in ("key", "sha256", "units")} for d in data["archive"]["docs"] if d["key"] in used],
        "tables": [f for k, f in files.items() if any(k in s["tables"] for s in items)],
        "series": [{k: x[k] for k in ("repo", "metric", "sha256")} for x in ds["monthly"]
                   if any([x["repo"], x["metric"]] in s["series"] for s in items)],
        "sources": {k: {"source": CODES[k], "title": v["title"], "url": v["url"]} for k, v in sources.items()}
    }
    for name, value in [("sources", manifest), ("stories", items)]:
        package[name+".json"] = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    package["README.md"] = f"""# 开源数据故事库

本包收录 {len(items)} 则独立 Markdown 与 JSON、CSV 目录。原件以 {SNAPSHOT} 的资源库快照为准。
P 指从封面起算的文件页序，B 指网页归档段号。表号、原件及月值文件的指纹见 sources.json。
仓库月值保留平台、仓库与指标，缺值不补零。测算和实绩按各条的统计期与解释边界使用。
引用请同时保留原始出处、统计期和计算条件。读本节号为联读建议，故事编号不替代原始证据。

[在线查阅]({SITE}stories)　[数据与指标库]({SITE}topic/data)
"""
    package["SHA256SUMS.txt"] = "".join(hashlib.sha256(v.encode()).hexdigest()+"  "+k+"\n" for k, v in package.items())
    with ZipFile(root / "COSP-Data-Stories.zip", "w") as out:
        for name, content in package.items():
            (root / name).write_bytes(content.encode())
            info = ZipInfo(name, datetime.fromisoformat(SNAPSHOT).timetuple()[:6])
            out.writestr(info, content.encode(), compress_type=ZIP_DEFLATED)
