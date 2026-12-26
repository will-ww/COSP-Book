#!/usr/bin/env python3
"""校验公开书目并构建 GitHub Pages 的 data.js。仅需 Python 3.9+。"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import reading_pages
import primer
import strategy
import data_library
import story_library
import case_index

SOURCE = Path(__file__).with_name("catalog.json")
FAMILIES = {"研究与论述", "原始材料", "政策与法规"}
TYPES = {"核心概念", "联读词", "重点学理", "综合应用", "章内工具", "随文辨析", "评价方法"}
SECTION_LISTS = "primary policy priorityNew additionalResearch additionalPrimary additionalPolicy"
ITEM_LISTS = "additionalResearch additionalEvidence seeAlso"
NUMBER = r"(?:0[1-9]|[1-9][0-9]+)"
SECTION = r"[1-9]\d*\.[1-9]\d*"
HIDDEN = re.compile(
    r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069<>]|"
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\b1[3-9]\d{9}\b|"
    r"内部审读|审稿意见|编写组专用|评审稿|(?:file|javascript):|^data:|/mnt/data/|/workspace/|"
    r"gh[pousr]_[a-zA-Z0-9]{20,}|github_pat_|-----BEGIN .*PRIVATE KEY", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"JSON 字段重复 {key}")
        obj[key] = value
    return obj


def fields(row, required, optional="", lists="", other=""):
    require(isinstance(row, dict), "条目应为对象")
    code = row.get("key", row.get("id", "条目"))
    allowed = set((required + " " + optional + " " + lists + " " + other).split())
    require(not row.keys() - allowed, f"{code} 含未公开字段 {row.keys() - allowed}")
    for k in required.split() + optional.split():
        if k not in row and k in optional.split():
            continue
        value = row.get(k)
        require(isinstance(value, str) and value.strip() and not HIDDEN.search(value),
                f"{code} 的 {k} 缺失、为空或含不宜发布的文本")
    for k in lists.split():
        values = row.setdefault(k, [])
        require(isinstance(values, list) and all(isinstance(v, str) for v in values)
                and len(values) == len(set(values)), f"{code} 的 {k} 应为不重复的编号列表")


def check_url(value):
    parsed = urlsplit(value)
    host = parsed.hostname or ""
    require(value.startswith("https://") and parsed.netloc.lower() == host
            and re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", host)
            and not host.endswith((".local", ".internal", ".localhost"))
            and not re.search(r"[\s\\]", value)
            and not re.search(r"(?:^|&)(?:access_token|auth|password|token|api_key|signature|x-amz-\w+)=",
                              unquote(parsed.query), re.I), "链接须是无凭据的公开 HTTPS 地址")


def index(rows, key, pattern):
    table = {}
    require(isinstance(rows, list) and rows, f"缺少以 {key} 标识的数据")
    for row in rows:
        code = row.get(key) if isinstance(row, dict) else None
        require(isinstance(code, str) and re.fullmatch(pattern, code) and code not in table,
                f"无效或重复编号 {code}")
        table[code] = row
    return table


def compile_catalog(source=SOURCE):
    data = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    require(isinstance(data, dict) and set(data) == {"records", "items", "sections", "policies"},
            "只接受 records、items、sections 和 policies")
    records = index(data["records"], "id", "L" + NUMBER)
    items = index(data["items"], "key", rf"(?:[CTB]{NUMBER}|{SECTION})")
    sections = index(data["sections"], "id", SECTION)
    policies = index(data["policies"], "key", "P" + NUMBER)
    links = data["links"] = []

    def record(code, family=None):
        require(code in records, f"未知文献 {code}")
        row = records[code]
        require(not family or row["family"] == family, f"{code} 应为{family}")
        return row

    used = {key: set() for key in ("doi", "source", "url")}
    for code, row in records.items():
        fields(row, "id family kind title author year locator url level scope limit",
               "subject authorRole accessed doi arxiv source topic", other="evidenceLinks")
        require(row["family"] in FAMILIES, f"{code} 分类错误")
        require("source" not in row or re.fullmatch("S" + NUMBER, row["source"]), f"{code} 旧编号无效")
        require("doi" not in row or re.fullmatch(r"10\.\d{4,9}/\S+", row["doi"]), f"{code} DOI 无效")
        if "accessed" in row:
            datetime.date.fromisoformat(row["accessed"])
        for key, seen in used.items():
            value = row.setdefault(key, "")
            value = value.casefold() if key == "doi" else value
            require(not value or value not in seen, f"{code} 重复的 {key}")
            seen.add(value)
        check_url(row["url"])
        seen_urls = {row["url"]}
        require(isinstance(row.setdefault("evidenceLinks", []), list), f"{code} 复核链接必须是列表")
        for ref in row["evidenceLinks"]:
            fields(ref, "label url")
            check_url(ref["url"])
            require(ref["url"] not in seen_urls, f"{code} 复核链接重复")
            seen_urls.add(ref["url"])
        row.update(sections=set(), related=[], priorityFor=[])

    for code, policy in policies.items():
        fields(policy, "key id type topic scope period review match")
        row = record(policy["id"], "政策与法规")
        require("pcode" not in row, f"{code} 对应政策文献已登记")
        row.update(pcode=code, period=policy["period"])
        policy.update(sections=[], **{k: row[k] for k in ("title", "url", "locator", "level")})

    chapters = {}
    for sid, sec in sections.items():
        fields(sec, "id title chapterTitle part question", lists=SECTION_LISTS, other="chapter")
        ch = sec.get("chapter")
        require(type(ch) is int and str(ch) == sid.split(".")[0], f"{sid} 章号错误")
        titles = (sec["part"], sec["chapterTitle"])
        require(chapters.setdefault(ch, titles) == titles, f"{sid} 篇章名称不一致")
        sec.update(groups=[], extended=[])
        for key in ("primary", "priorityNew", "additionalResearch", "additionalPrimary"):
            family = {"additionalResearch": "研究与论述", "additionalPrimary": "原始材料"}.get(key)
            for code in sec[key]:
                row = record(code, family)
                row["sections"].add(sid)
                if key == "priorityNew":
                    row["priorityFor"].append(sid)
        for code in sec["policy"] + sec["additionalPolicy"]:
            require(code in policies and sid not in policies[code]["sections"], f"{sid} 未知或重复政策 {code}")
            policy = policies[code]
            policy["sections"].append(sid)
            records[policy["id"]]["sections"].add(sid)

    for key, item in items.items():
        fields(item, "key name typ s definition", "eq disc level q", ITEM_LISTS, "classic direct")
        sid = item["s"]
        require(sid in sections and item["typ"] in TYPES, f"{key} 章节或类型无效")
        require("." not in key or key == sid, f"{key} 应对应所属节号")
        for other in item["seeAlso"]:
            require(other in items and other != key, f"{key} 联读目标错误")
        for fld in ("eq", "disc", "level", "q"):
            item.setdefault(fld, "")
        sections[sid]["extended" if key.startswith("B") else "groups"].append(key)
        pairs = {}

        def link(code):
            if code not in pairs:
                row = record(code)
                row["sections"].add(sid)
                row["related"].append(key)
                pairs[code] = dict(item=key, id=code, section=sid, family=row["family"],
                                   classicOrder=None, directOrder=None, classicRole=None,
                                   directRole=None, role="", limit=row["limit"])
            return pairs[code]

        for group in ("classic", "direct"):
            refs = item.get(group)
            require(isinstance(refs, list) and len(refs) >= 5, f"{key} 的 {group} 至少需要五篇")
            for order, ref in enumerate(refs, 1):
                fields(ref, "id role")
                record(ref["id"], "研究与论述")
                pair = link(ref["id"])
                require(pair[group + "Order"] is None, f"{key} 的 {group} 重复引用 {ref['id']}")
                pair[group + "Order"] = order
                pair[group + "Role"] = ref["role"]
                pair["role"] = ref["role"]
        item["nDistinct"] = len(pairs)
        item["priorOverlap"] = len(item["classic"]) + len(item["direct"]) - len(pairs)
        for group in ("additionalResearch", "additionalEvidence"):
            for code in item[group]:
                row = record(code)
                require(code not in pairs, f"{key} 重复补证 {code}")
                require((row["family"] == "研究与论述") == (group == "additionalResearch"),
                        f"{key} 补证类型不符 {code}")
                link(code)["role"] = row["scope"]
        item["researchDistinct"] = item["nDistinct"] + len(item["additionalResearch"])
        item["totalDistinct"] = len(pairs)
        links.extend(pairs.values())

    for code, row in records.items():
        # A source can enter the dedicated collection before an editor selects it for a chapter.
        if "topic" in row:
            require(row["topic"] == "data" and code in data_library.IDS and row.get("source") == data_library.IDS[code]
                    and row["url"] == data_library.URLS[code] and row.get("subject"), "专题来源或主题不符")
        require(row["sections"] or row.get("topic") == "data", f"{code} 没有关联章节或已登记专题")
        require(row["family"] != "政策与法规" or "pcode" in row, f"{code} 缺政策索引")
        row["sections"] = sorted(row["sections"], key=lambda x: tuple(map(int, x.split("."))))
        row["subjectFromChapter"] = "subject" not in row
        if row["subjectFromChapter"]:
            row["subject"] = sections[row["sections"][0]]["chapterTitle"]
    for sid, sec in sections.items():
        require(sec["groups"] or sec["extended"], f"{sid} 没有关联知识项")
    for code, policy in policies.items():
        require(policy["sections"], f"{code} 未分配政策查阅章节")
    return data


def compile_news(source, records, sections):
    """Keep issue identities, catalogue links and secondary reports separate."""
    news = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    require(isinstance(news, dict) and set(news) == {"sources", "issues"}, "资讯目录结构不符")
    sources = index(news["sources"], "id", r"[a-z][a-z0-9-]*")
    issues = index(news["issues"], "id", r"[a-z][a-z0-9-]*-[0-9][0-9-]*")
    seen_urls, seen_titles, seen_periods = set(), set(), set()

    def validate_links(row):
        require(set(row["sections"]).issubset(sections), f"{row['id']} 的节号无效")
        check_url(row["url"])
        require(("related" in row) == ("relatedLabel" in row), f"{row['id']} 的辅助链接不完整")
        if "related" in row:
            check_url(row["related"])
            require(row["related"] != row["url"], f"{row['id']} 重复辅助链接")

    def day(text):
        value = datetime.date.fromisoformat(text)
        require(value.isoformat() == text, f"日期格式错误 {text}")
        return value

    for sid, row in sources.items():
        fields(row, "id name publisher region language cadence status scope coverage url checked",
               "related relatedLabel", "sections")
        require(row["status"] in {"历史归档", "持续跟踪", "选期跟踪", "仅订阅"}, f"{sid} 跟踪方式错误")
        require(row["sections"], f"{sid} 缺少联读章节")
        day(row["checked"])
        validate_links(row)
    for code, row in issues.items():
        fields(row, "id source period title url level", "date dateLabel note related relatedLabel record",
               "sections")
        sid = row["source"]
        require(sid in sources and re.fullmatch(re.escape(sid) + r"-\d+(?:-\d+)*", code),
                f"{code} 编号与来源不符")
        series = sources[sid]
        require(series["status"] != "仅订阅", f"{sid} 只有订阅入口")
        require(row["level"] in {"原刊", "发布页", "转载", "公告", "署名刊载", "目录"}, f"{code} 查阅层次错误")
        validate_links(row)
        require("record" not in row or row["record"] in records, f"{code} 书目编号无效")
        require("dateLabel" not in row or "date" in row, f"{code} 缺少日期")
        if "date" in row:
            require(day(row["date"]) <= day(series["checked"]), f"{code} 页面日期晚于查阅日")
        period = row["period"]
        require(re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?(?: 至 \d{2}(?:-\d{2})?)?", period),
                f"{code} 刊期错误")
        start, _, end = period.partition(" 至 ")
        def first(value):
            return day(value + "-01" * (2 - value.count("-")))
        require(first(start) <= day(series["checked"]), f"{code} 刊期晚于查阅日")
        if end:
            require(len(start) == len(end) + 5 and first(start) < first(start[:5] + end),
                    f"{code} 刊期区间错误")
        if series["cadence"] in {"月报", "周报", "双周报", "周讯", "通讯"} and len(start) > 4:
            require((sid, start) not in seen_periods, f"{code} 刊期重复")
            seen_periods.add((sid, start))
        title = re.sub(r"\s+", "", row["title"]).casefold()
        require((sid, period, title) not in seen_titles, f"{code} 标题重复")
        seen_titles.add((sid, period, title))
        key = unquote(row["url"].split("#", 1)[0]).rstrip("/")
        require(key not in seen_urls, f"{code} 同一原件重复入库")
        seen_urls.add(key)
    return news


def compile_archive(file, identifiers):
    """Whitelist public receipts. Source text and extracts are private."""
    m = json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    require(isinstance(m, dict) and set(m) == {"date", "hash", "docs"}, "存档清单结构错误")
    require(datetime.date.fromisoformat(m["date"]).isoformat() == m["date"], "存档日期错误")
    sha = lambda value: isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
    require(sha(m["hash"]), "检索索引指纹错误")
    docs = index(m["docs"], "key", r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*")
    fixed = set("id key type state sha256 mdHash units chars ocr thin review".split())
    for key, doc in docs.items():
        require(set(doc) in (fixed, fixed | {"origin"}), "仅允许公开存档状态字段 " + key)
        code = doc["id"]
        require(code in identifiers and (key == code or key.startswith(code + "-")), "存档编号失配 " + key)
        require(sha(doc["sha256"]) and sha(doc["mdHash"]), "文档指纹错误 " + key)
        require(doc["type"] in {"pdf", "html", "md", "txt"}, "原件类型错误 " + key)
        pdf = doc["type"] == "pdf"
        require(doc["state"] in ("part", "pdf" if pdf else "text"), "归档范围错误 " + key)
        require(type(doc["review"]) is bool and all(type(doc[f]) is int for f in ("chars", "units", "ocr", "thin"))
                and doc["chars"] > 0 and doc["units"] > 0 and
                all(0 <= doc[f] <= (doc["units"] if pdf else 0) for f in ("ocr", "thin")),
                "页段或识别计数错误 " + key)
        if "origin" in doc:
            check_url(doc["origin"])
    return m


def build(target=None, source=SOURCE):
    data = compile_catalog(source)
    if source == SOURCE:
        data["news"] = compile_news(SOURCE.with_name("news.json"),
                                    {r["id"] for r in data["records"]},
                                    {s["id"] for s in data["sections"]})
        all_ids = {r["id"] for r in data["records"] + data["news"]["issues"]}
        data["archive"] = compile_archive(SOURCE.with_name("archive.json"), all_ids)
        data["datasets"] = data_library.compile_data(SOURCE.parent / "data", data["records"],
                                                     data["archive"], unique_keys)
        data["stories"] = story_library.compile_stories(data, unique_keys, HIDDEN)
        entries, chapters = reading_pages.readings(data)
        data["readingIds"] = [item["code"] for item in entries]
        edition, pages = primer.read(data)
        data["primer"] = {k: edition[k] for k in ("edition", "pages", "parts", "readingPages")}
    else:
        entries = None
    if target is not None:
        if entries is not None:
            reading_pages.build_readings(target, entries, chapters)
            primer.publish(target / "reading", edition, pages, data, entries)
            data["strategy"] = strategy.publish(target / "reading" / "strategy")
            story_library.publish(target, data)
            case_index.publish(target, data)
        payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        target.mkdir(exist_ok=True, parents=True)
        (target / "data.js").write_text("window.CATALOG=" + payload + ";\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, help="输出目录")
    parser.add_argument("--check", action="store_true", help="仅校验")
    args = parser.parse_args()
    if (args.output is None) != args.check:
        parser.error("请指定一个输出目录，或使用 --check")
    try:
        result = build(args.output)
        result["metrics"] = result.pop("datasets")["metrics"]
        result["documents"] = result.pop("archive")["docs"]
        news = result.pop("news", {})
        print("校验通过", " ".join(f"{key}={len(value)}" for key, value in {**result, **news}.items()))
    except (OSError, ValueError, TypeError) as error:
        sys.exit(f"构建失败：{error}")
