"""从五篇版提示词 E02 和既有六组释义生成编务矩阵。只依赖 Python 标准库。"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path


BOOK = Path(__file__).resolve().parents[1]
BASE = BOOK.parent / "v3.0/data/baseline.json"
ICONS = Path("../v3.1/art/concepts")
BRANCHES = [
    ("开放成果", "能拿到什么？", "#216246"),
    ("权利与许可", "可以怎样用？", "#36548B"),
    ("参与者", "谁在一起做？", "#006B72"),
    ("协作过程", "改动怎样被采纳？", "#955312"),
    ("持续维护", "怎样长久运转？", "#5D691F"),
    ("公共价值", "谁从中受益？", "#AA392B"),
]

# 问句供编者检查应用处。改动应用节时一并复看该问题与新情境是否相符。
QUESTIONS = {
    "01-1": "机器人程序能免费下载，也能看源码。还要从哪份许可中查哪些权利，才能判断它是否开源？",
    "01-2": "怎样核对供应商提供的源码是否对应设备实际运行的版本？",
    "01-3": "运营方要把一张换乘示意图改绘后放进应用，原图的开放条件允许这样做吗？",
    "01-4": "样本获准供一家机构内部评测，能据此认定其他团队也可取得、改编和分享吗？",
    "01-5": "原厂停供后，接手方拿到的设计文件和授权够不够支持改版、制造和供应？",
    "01-6": "下载权重后，团队若自行运行模型，仍需负担哪些设备和算力费用？",
    "02-1": "捐赠清单中有外部作者的代码。企业依据哪份文件，能对这部分权利作何安排？",
    "02-2": "设备内两个组件分别采用哪份许可？哪些条件适用于这次交付？",
    "02-3": "换一批设备，直接运行程序和修改驱动各需哪些权利？从何查起？",
    "02-4": "从内部试用改为把预装软件的设备交给客户，哪些组件发生了再分发？",
    "02-5": "受资助的工具要随平台一起交付。各组件的许可条件能同时满足吗？谁来复核？",
    "02-6": "从内部评测转为对外提供服务，所选版本的模型许可允许这种用途吗？",
    "03-1": "试用人员都能操作，能证明另一语言的用户也能独立办成一件事吗？",
    "03-2": "改动未被合入，学生提交的复现步骤和评审回复能证明哪些贡献？教师可据此评价什么？",
    "03-3": "原负责人离开后，谁既能继续审查改动，又有权限发布新版本？",
    "03-4": "参与社区讨论的人都能决定版本发布吗？哪些人的票按规则计入结果？",
    "03-5": "同一家企业既卖服务又参与研发，哪些记录能证明它把人力投到了共同维护上？",
    "03-6": "基金会接收了捐赠，哪些治理事务也有明确委托？哪些仍由社区决定？",
    "04-1": "交出一份代码后，维护分工、发布权限和项目名称分别怎样处理？",
    "04-2": "仓库迁移记录能证明哪些文件已移交？哪些权利还要回查捐赠协议？",
    "04-3": "伙伴指出的缺陷促成了修订。哪些评审记录能说明它改变了什么，哪些决定还要另查？",
    "04-4": "模型能运行，怎样检验它能否处理当地语言的真实任务？还缺哪些评测材料？",
    "04-5": "项目毕业后，哪条发布记录能证明用户已可取得含这项修改的版本？",
    "04-6": "服务商修好了客户的问题，怎样确认改动也交给了上游并获接收？",
    "05-1": "伙伴依规则投票但提案落选。凭哪些记录能确认它参与了这次决定？",
    "05-2": "资助到期后，谁接收反馈、安排发布并接管维护权限？",
    "05-3": "共用测试环境移交后，谁能开通权限，谁承担日常运行费用？",
    "05-4": "关键组件停更，哪些服务会受影响？谁能更换组件并验证替代方案？",
    "05-5": "企业导师退出后，哪些记录能说明新人已能独立把现场需求转成可复现的问题？",
    "05-6": "本地团队可自行运行模型，什么情况下还值得向服务商购买托管或适配服务？",
    "06-1": "若要把评测工具作为数字公共品支持，除开放许可，还要核查哪些公共用途与隐私保障？",
    "06-2": "多家机构反复缺少同类评测材料，短缺的是一批样本，还是共享规则、人才和维护经费？",
    "06-3": "共用评测集的持续维护和一次验收测试，分别适合怎样出资，由谁负责验收？",
    "06-4": "中国团队提交的建议中，哪些影响了项目决定，哪些记录只说明参与过讨论？",
    "06-5": "多地项目依赖这项成果，能据此判断发起团队拥有更大的表决权吗？",
    "06-6": "用户完成任务的比例没有改善，哪些证据会让出资方调整支持方式或停止续投？",
}

EXAMPLES = {
    "10.2": "设备从内测转为交付，先辨认随设备再分发的组件，核对源码版本和各自的许可，再判断条件能否同时满足。",
    "15.2": "本地团队能下载模型权重。比较自行运行和购买服务时，核查许可范围、当地语言的评测条件和持续费用。",
    "16.1": "多家机构都缺本地语言评测材料。先查数据能否共享、工具能否服务更多人，再看是否缺少共用能力，比较采购、共担和公共支持。",
    "16.2": "若共同维护一套评测工具，交付前谁核对组件许可，依赖停更谁接手？据此划分采购验收与持续维护的责任。",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def position(section):
    return tuple(map(int, section.split(".")))


def concepts(text):
    baseline = json.loads(BASE.read_text(encoding="utf-8"))["concepts"]
    ids = [f"{b:02}-{n}" for b in range(1, 7) for n in range(1, 7)]
    require([x["id"] for x in baseline] == ids == list(QUESTIONS), "概念编号或应用题不完整")
    require(len({x["name"] for x in baseline}) == 36, "基线概念重名")
    headings = re.split(r"^###\s+E02\b", text, flags=re.M)
    require(len(headings) == 2, "应有一节 E02")
    rows = re.findall(
        r"^(\d\d-\d)\s+(\S+)\s+主讲\s*([1-9]\d*\.[1-9]\d*)\s+(?:重点)?应用\s*([1-9]\d*\.[1-9]\d*)\s*$",
        headings[1], flags=re.M,
    )
    require([(i, name) for i, name, *_ in rows] == [(x["id"], x["name"]) for x in baseline],
            "E02 的 36 个编号、名称及次序须与知识树一致")
    a01 = text.split("### A01", 1)[-1].split("### A02", 1)[0]
    sections = set(re.findall(r"(?:^|\s)(\d+\.\d+)\s+", a01))
    require({position(s)[0] for s in sections} == set(range(1, 17)), "A01 章号不完整")
    result = []
    for (cid, name, main, use), old in zip(rows, baseline):
        require(main in sections and use in sections and position(main) < position(use),
                f"{cid} 主讲与应用节号无效或次序有误")
        branch, _, color = BRANCHES[int(cid[:2]) - 1]
        require(old["branch"] == branch and old["def"], f"{cid} 组别或释义有误")
        result.append({
            "id": cid, "name": name, "branch": branch, "def": old["def"],
            "main": main, "use": use, "ask": QUESTIONS[cid],
            "icon": (ICONS / f"{cid}.svg").as_posix(), "color": color,
        })
    return result


def verify_chapters(text, data):
    expected = Counter((x[k], x["name"], k) for x in data for k in ("main", "use"))
    found = Counter()
    chapter = None
    for line in text.splitlines():
        if line.startswith("### "):
            heading = re.match(r"^### C(\d+)\b", line)
            chapter = int(heading[1]) if heading else None
        if chapter is None:
            continue
        match = re.match(r"^(?:- )?(\d+\.\d+)\s+(.+)", line)
        if match:
            for name, role in re.findall(r"([^\s、，（）]+)（(主讲|初讲|应用|重点应用)）", match[2]):
                require(position(match[1])[0] == chapter, f"{match[1]} 不属于 C{chapter:02}")
                found[match[1], name, "use" if "应用" in role else "main"] += 1
    require(expected == found, f"逐章分工与 E02 不符，缺 {expected - found}，多 {found - expected}")


def matrix(data):
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["分枝", "编号", "概念", "主讲节", "重点应用节", *[f"第{n}章" for n in range(1, 17)]])
    for x in data:
        cells = [""] * 16
        cells[position(x["main"])[0] - 1] += "■"
        cells[position(x["use"])[0] - 1] += "○"
        writer.writerow([x["branch"], x["id"], x["name"], x["main"], x["use"], *cells])
    return buf.getvalue().encode("utf-8-sig")


def markdown(data):
    lines = [
        "# 六组核心概念与十六章分工", "",
        "《开源通识读本》第二轮修订 · 正式审定候选稿配套", "",
        "[提示词手册](prompts.md) · [章节矩阵 CSV](data/概念与章节矩阵.csv) · [概念数据 JSON](data/concepts.json)", "",
        "保留六组 36 个概念的编号、名称、释义、图标和分组色。主讲处讲清含义与边界，重点应用处换一个条件检验判断。"
        "两处可以在同一章，几项任务也可以共用一个例子。下列问题供编者核对，正文无须逐项设栏或出题。", "",
        "矩阵中 ■ 为主讲，○ 为重点应用，■○ 表示两项在同一章先后完成。简要提及随文处理，空白不限制使用。"
        "节号按手册 E02 试排，仍可依据试读结果调整。", "",
        "## 同一情境怎样串起几个概念", "",
        "| 节号 | 合用的概念 | 试写思路（设例） |", "| --- | --- | --- |",
    ]
    for section, task in EXAMPLES.items():
        names = "、".join(x["name"] for x in data if section in (x["main"], x["use"]))
        lines.append(f"| {section} | {names} | {task} |")
    for n, (branch, question, _) in enumerate(BRANCHES, 1):
        lines.extend([
            "", f"## {n:02}　{branch}　{question}", "",
            "| 编号与名称 | 主讲节 | 释义 | 重点应用节 | 应用时要作的判断 |", "| --- | --- | --- | --- | --- |",
        ])
        for x in data:
            if x["branch"] == branch:
                lines.append(
                    f'| <img src="{x["icon"]}" alt="" width="22"> {x["id"]} {x["name"]} '
                    f'| {x["main"]} | {x["def"]} | {x["use"]} | {x["ask"]} |'
                )
    lines.extend(["", "释义沿用 [v3.0 知识树](../v3.0/data/baseline.json)。本轮节号以五篇版手册为据。", ""])
    return "\n".join(lines).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只核对，不写文件")
    parser.add_argument("--prompts", type=Path, default=BOOK / "prompts.md", help="指定待比对的五篇版手册")
    args = parser.parse_args()
    text = args.prompts.read_text(encoding="utf-8-sig")
    data = concepts(text)
    verify_chapters(text, data)
    outputs = {
        "data/concepts.json": (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        "data/概念与章节矩阵.csv": matrix(data),
        "concepts.md": markdown(data),
    }
    for name, content in outputs.items():
        path = BOOK / name
        if args.check:
            require(path.is_file() and path.read_bytes() == content, f"{name} 与源数据不同步")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
    same = sum(position(x["main"])[0] == position(x["use"])[0] for x in data)
    print(f"六组 36 个概念，16 章，36 处主讲与 36 处重点应用一致，其中 {same} 项在同章完成。")


if __name__ == "__main__":
    main()
