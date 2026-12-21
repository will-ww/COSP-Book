"""核对已解压的编写组资料包与网站数据。只读本机，不联网，不执行附件。"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

import build
from data_library import check


def verify(root):
    compiled = build.build()
    ds = compiled["datasets"]
    reg = ds["registry"]
    docs = {x["key"]: x for x in compiled["archive"]["docs"]}

    def checked(path, expected):
        p = (root / path).resolve()
        check(root in p.parents and p.is_file(), "缺少文件 " + str(path))
        check(hashlib.sha256(p.read_bytes()).hexdigest() == expected, "文件版本不同 " + str(path))
        return p

    checked("COSP.jsonl", compiled["archive"]["hash"])
    for k, doc in docs.items():
        if doc["id"] in {"L614", "L615", "L616"}:
            checked("Markdown/" + k + ".md", doc["mdHash"])
            if doc["type"] == "pdf":
                checked("PDF/" + k + ".pdf", doc["sha256"])
    for a in reg["attachments"]:
        if a["name"].endswith(".zip"):
            checked("Attachments/" + a["name"], a["sha256"])
    tables = {}
    for rec in reg["files"]:
        key = rec["key"]
        folder = "GOSD" if rec["source"] == "L614" else "COSD"
        p = checked(Path("Data") / folder / rec["path"], rec["sha256"])
        with p.open(encoding="utf-8-sig", newline="") as stream:
            tables[key] = list(csv.DictReader(stream))
        check(len(tables[key]) == rec["rows"], key + " 行数变化")
    for m in ds["metrics"]:
        if m["group"] == "O":
            continue
        pos = m["row"] - 1
        r = tables[m["table"]][pos]
        if m["group"] == "G":
            other = tables["C01"][pos]
            check(m["name"] == r["2026 正文指标名"] == other["candidate"] and
                  m["id"] == r["指标稳定代码"] and m["status"] == r["本轮证据状态"] and
                  m["dims"] == [r["方向代码"]] == [other["dimension"]] and
                  m["unit"] == r["拟议单位"] and m["note"] == other["question"], m["id"])
        else:
            check(m["id"] == r["id"] and m["name"] == r["name"] and m["note"] == r["formula"]
                  and m["unit"] == r["unit_denominator"] and m["dims"] == r["dimensions"].split()
                  and m["stage"] == r["annual_status"] and m["calendar"] == r["calendar_rule"]
                  and m["quality"] == r["quality"], m["id"])
    for d in tables["C03"]:
        linked = {m["id"] for m in ds["metrics"] if m["group"] == "C" and d["dimension"] in m["dims"]}
        check(linked == set(d["china_observations"].split()), d["dimension"])
    grades = {r["model_id"]: r["strict_final_grade"] for r in tables["C07"]}
    review = {r["模型ID"] for r in tables["C09"]}
    check(len(grades) == len(ds["models"]) and review <= grades.keys(), "受评集合不符")
    for x, r in zip(ds["models"], tables["C08"]):
        check(x["id"] == r["完整模型ID"] and x["grade"] == r["严格分级"] == grades[x["id"]]
              and x["task"] == r["主要用途"] and x["place"] == r["发布地"] and x["page"] == int(r["页码"])
              and x["check"] == (x["id"] in review), "分级索引不符 " + x["id"])
    for x in ds["rankmonths"]:
        k = x["month"]
        rank = sorted((int(r[k]), r["模型版本"]) for r in tables["C12"] if r[k])
        check(rank == list(enumerate(x["ids"], 1)), "月榜不同 " + k)
    for x, r in zip(ds["modelrank"], tables["C11"]):
        check(x["id"] == r["完整模型ID"] and x["position"] == int(r["名次"]) and
              x["score"] == float(r["当月归一化 ModelRank 分值"]) and x["derivatives"] == int(r["月表衍生数"]),
              "六月冻结表不同 " + x["id"])
    values = {f["id"]: f["values"] for f in ds["facts"]}
    check([v for _, v in values["active"]] == [float(r["原值_万账号_一位小数"]) for r in tables["G02"]],
          "基期与本期账号不同")
    annual = tables["C05"][-1]
    check(annual["year"] == "2026" and [v for _, v in values["accounts"]] ==
          [round(float(annual[k])/10000, 1) for k in ("baseline_accounts", "domestic_net_accounts")],
          "全年测算输入不同")
    check(all(r["platform"] == "AtomGit" and r["repository"] == "openharmony/docs" for r in tables["C04"])
          and values["oh"] == [[r["source_month"], float(r["openrank"])] for r in tables["C04"]], "仓库或月份不符")
    counts = Counter()

    def region(code):
        return {"CN": "中国", "US": "美国", "DE": "德国", "FR": "法国"}.get(code, "其他国家或地区")

    for r in tables["G03"]:
        counts[region(r["source"]), region(r["target"])] += int(r["weight"])
    for r in tables["C06"]:
        check(all(counts[r["上游分组"], k] == int(r[k]) for k in list(r)[1:-1]), "直接派生方向不同")
    check(values["flow"] == [[r["上游分组"], int(r["全部去向"])] for r in tables["C06"]], "派生总数不同")
    for r in ds["monthly"]:
        name = r["repo"] + "/" + r["metric"] + ".json"
        p = checked("Data/OpenDigger/" + name, r["sha256"])
        vals = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=build.unique_keys)
        expected = {k: v for k, v in vals.items()
                    if re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", k) and k < reg["date"][:7]}
        check(expected == r["months"], "仓库月序列变化 " + name)
    print("核对通过 · 3 份 PDF、14 份官方文档、2 份原始数据包、21 个底表入口和 54 条仓库序列")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("folder", type=Path, help="解压后含 COSP.jsonl 的目录")
    verify(args.parse_args().folder.resolve())
