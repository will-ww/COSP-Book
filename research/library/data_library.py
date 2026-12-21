"""Validate the three source families and their frozen, public data extracts."""
from collections import Counter
import datetime
import json
import math
import re

IDS = {"L614": "S71", "L615": "S72", "L616": "S73"}
URLS = {"L614": "https://github.com/will-ww/2026-GOSD-Report",
        "L615": "https://github.com/will-ww/2026-COSD-Report", "L616": "https://open-digger.cn/"}


def check(ok, message):
    if not ok:
        raise ValueError("数据与指标库 · " + message)


def index(rows, field="id"):
    result = {r[field]: r for r in rows}
    check(len(result) == len(rows), "重复编号 " + field)
    return result


def pinned(value):
    return isinstance(value, str) and bool(re.fullmatch("[a-f0-9]{64}", value))


def number(x):
    return type(x) in (float, int) and math.isfinite(x) and x >= 0


def validate(d, records, archive):
    records = index([r for r in records if r.get("topic") == "data"])
    check(set(records) == set(IDS) and all(records[k]["url"] == URLS[k] and
          records[k]["source"] == v for k, v in IDS.items()), "数据来源必须来自已登记的三项原件")
    docs = index(archive["docs"], "key")
    for key, pages in [("L614", 166), ("L615", 152), ("L615-OpenGauge", 37)]:
        check(key in docs and docs[key]["units"] == pages and docs[key]["state"] == "pdf", "报告版本或页数错误")
    reg = d["registry"]
    check(set(reg) == {"date", "heads", "previous", "directions", "files", "attachments"}, "目录含未登记字段")
    datetime.date.fromisoformat(reg["date"])
    check(pinned(reg["previous"]) and reg["previous"] != archive["hash"], "旧索引指纹错误")
    check(set(reg["heads"]) == {"GOSD", "COSD", "OpenDigger"} and
          all(re.fullmatch("[a-f0-9]{40}", v) for v in reg["heads"].values()), "未锁定来源版本")
    for a in reg["attachments"]:
        check(a["id"] in docs and pinned(a["sha256"]) and a["bytes"] > 0, "附件来源缺失")
    check(index(reg["attachments"])["L615-OpenGauge"]["sha256"] == docs["L615-OpenGauge"]["sha256"], "分级索引版本不同")
    files = index(reg["files"], "key")
    for key, f in files.items():
        src = f["source"]
        check(src in ("L614", "L615") and pinned(f["sha256"]) and f["rows"] > 0, "底表不完整")
        code = "GOSD" if src == "L614" else "COSD"
        if "url" in f:
            check(f["url"].startswith(URLS[src] + "/blob/" + reg["heads"][code] + "/") and
                  not re.search(r"[\s?#\\]", f["url"]), "只允许对应仓库固定版本的公开底表")
    for g, c in [("G04", "C11"), ("G05", "C07")]:
        check(files[g]["sha256"] == files[c]["sha256"], "共用表已变化，应重新核对出处")

    def page(ref):
        key, _, part = ref.partition("#P")
        check(key in ("L614", "L615") and part.isdigit() and len(part) == 4
              and 0 < int(part) <= docs[key]["units"], "原件页码超出范围 " + ref)

    dims = index(reg["directions"])
    check(set(dims) == {f"D{i:02}" for i in range(1, 11)}, "观察方向不完整")
    metrics = index(d["metrics"])
    check(Counter(x["group"] for x in metrics.values()) == {"G": 29, "C": 18, "O": 8}, "指标口径数量不符")
    for code, r in metrics.items():
        check(r["unit"] and r["name"] and r["status"] and set(r["dims"]) <= dims.keys(), "单位、状态或方向缺失")
        if r["group"] == "O":
            check(re.fullmatch(r"[a-z_]+", code) and r["ref"] in docs and docs[r["ref"]]["id"] == "L616"
                  and r["url"] == docs[r["ref"]]["origin"] and r["url"].startswith(URLS["L616"]),
                  "核对 OpenDigger 字段和文档")
        else:
            page(r["ref"])
            check(r["dims"] and r["table"] == ("G01" if r["group"] == "G" else "C02")
                  and 1 <= r["row"] <= files[r["table"]]["rows"], "报告指标缺少原表行号")
    seen = set()
    for r in d["monthly"]:
        k = r["repo"], r["metric"]
        check(set(r) == {"source", "repo", "metric", "sha256", "months"} and k not in seen
              and r["source"] == "L616" and metrics.get(k[1], {}).get("group") == "O"
              and re.fullmatch(r"(github|gitee)/[\w.-]+/[\w.-]+", k[0]) and ".." not in k[0]
              and pinned(r["sha256"]), "仓库、日期或指标身份不符")
        seen.add(k)
        check(r["months"] and all(re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", m) and
              m < reg["date"][:7] and number(v) for m, v in r["months"].items()), "只接受明确的完整月份键值")
    check(len(seen) == 54 and sum(len(r["months"]) for r in d["monthly"]) == 5263, "快照读数缺漏或被插补")
    models = index(d["models"])
    check(len(models) == files["C08"]["rows"] == 889 and sum(x["check"] for x in models.values()) == 13,
          "受评模型或分项待复核数量不符")
    check(all(re.fullmatch("L[1-5]O[1-4]", r["grade"]) and 2 <= r["page"] <= 37
              and type(r["check"]) is bool for r in models.values()), "模型分级或页序不符")
    ranked = index(d["modelrank"])
    months = index(d["rankmonths"], "month")
    check(set(months) == {f"2026-{i:02}" for i in range(1, 9)} and
          all(len(r["ids"]) == len(set(r["ids"])) == 100 for r in months.values()), "月榜不完整")
    check(len(ranked) == 100 and all(ranked[k]["position"] == pos and number(ranked[k]["score"])
          and number(ranked[k]["derivatives"]) for pos, k in enumerate(months["2026-06"]["ids"], 1)),
          "冻结榜与月表的版本或次序不一致")

    facts = index(d["facts"])
    check(set(facts) == {"active", "accounts", "oh", "flow", "gauge", "rank"}, "复算入口发生变化")
    for fact in facts.values():
        check(fact["period"] and fact["unit"] and fact["limit"] and fact["kind"] and fact["refs"]
              and fact["tables"] and set(fact["tables"]) <= files.keys() and all(number(v) for _, v in fact["values"]),
              "缺少时段、口径、定位或底表")
        for ref in fact["refs"]:
            page(ref)
    values = {k: [v for _, v in r["values"]] for k, r in facts.items()}
    check(round(values["active"][1] / values["active"][0] * 100, 1) == 109.3, "活跃账号基期试算不符")
    check(round(sum(values["accounts"]), 1) == 387.1, "跨平台估算不符")
    oh = values["oh"]
    check(len(oh) == 6 and round(sum(oh[3:]) / sum(oh[:3]) * 100, 1) == 136.6, "单仓分项试算不符")
    check(sum(values["flow"]) == 10943 and values["flow"][0] == 5888, "跨国直接派生汇总不符")
    top = [r for r in models.values() if int(r["grade"][3]) >= 2]
    check(values["gauge"] == [len(models), len(top), sum(int(r["grade"][1]) >= 3 for r in top)]
          == [889, 617, 117], "模型等级复算不符")
    check(all(ranked[k]["score"] == v for k, v in facts["rank"]["values"]), "模型分值不符")


def compile_data(folder, records, archive, unique_keys):
    names = ("registry", "metrics", "monthly", "facts", "models", "modelrank", "rankmonths")
    data = {name: json.loads((folder / (name + ".json")).read_text(encoding="utf-8"),
                             object_pairs_hook=unique_keys) for name in names}
    validate(data, records, archive)
    return data
