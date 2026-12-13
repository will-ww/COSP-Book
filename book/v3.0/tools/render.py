"""从本版目录与离线手册生成评审稿和两张预览图。

在仓库根目录运行 python book/v3.0/tools/render.py。
使用已安装的 Noto Sans CJK SC、Noto Serif CJK SC 和 Liberation Sans。
"""

import json
import re
from html import escape
from pathlib import Path

import pymupdf
from weasyprint import HTML


BOOK = Path(__file__).resolve().parents[1]
BUILD = BOOK / "build"
PDF_NAME = "COSP_开源通识读本_六篇二十章与36个核心概念_v3.0.pdf"
COLORS = ["", "#376346", "#41538b", "#2a6772", "#8d531c", "#616c22", "#963e29"]
QUESTIONS = ["", "能拿到什么？", "可以怎样用？", "谁在一起做？", "改动怎样被采纳？", "怎样长久运转？", "谁从中受益？"]


def read_tree():
    """只取手册中自带的知识树，不读取外部文件或网络资源。"""
    source = (BOOK / "index.html").read_text(encoding="utf-8")
    match = re.search(
        r'<template\s+id="treeimage">\s*<img\b[^>]*\bsrc="(data:image/png;base64,[A-Za-z0-9+/=]+)"',
        source,
    )
    if not match:
        raise ValueError("index.html 中缺少内嵌的开源知识树")
    return match[1]


def html_values(data):
    """基线数据是纯文本。渲染时对插入到 HTML 的字符串转义。"""
    if isinstance(data, str):
        return escape(data)
    if isinstance(data, list):
        return [html_values(value) for value in data]
    if isinstance(data, dict):
        return {key: html_values(value) for key, value in data.items()}
    return data


def chapter_number(section):
    return int(section.split(".")[0])


def branch_number(concept):
    return int(concept["id"].split("-")[0])


def cn(index):
    return "零一二三四五六七八九十"[index]


def cols(*widths):
    return '<colgroup>' + ''.join((f'<col style="width:{x}mm">' for x in widths)) + '</colgroup>'


def link(where, text):
    return f'<a href="#{where}">{text}</a>'


def section_link(k, t=None):
    return link('s' + k, t or k)


def matrix_link(k, t=None):
    return link('m' + k, t or k)


def chapter_link(k, t=None):
    return link('c' + str(k), t or k)


def page_link(k, t):
    return link('p' + str(k), t)


def header_row(*s):
    return '<tr>' + ''.join((f'<th>{x}</th>' for x in s)) + '</tr>'


def row(*s):
    return '<tr>' + ''.join((f'<td>{x}</td>' for x in s)) + '</tr>'


def numbers(p):
    return range(p['start'], p['end'] + 1)


def table(sizes, heads, rows, cls=''):
    return '<table class="' + cls + '">' + cols(*sizes) + header_row(*heads) + ''.join((row(*r) for r in rows)) + '</table>'


def heading(s):
    return '<h2>' + s + '</h2>'


def demo(title, lead, heads, rows, hint):
    return '<div class="case"><h2>' + title + '</h2><p>' + lead + '</p>' + table([34, 70, 77], heads, rows) + '<div class="hint">' + hint + '</div></div>'


def document(data, tree, *, preview=False):
    """第 1–22 页共用一套版式，静态预览替换交互操作说明。"""
    principle = data["principle"]
    parts, chapters, concepts = data["parts"], data["chapters"], data["concepts"]
    old, guide = data["old"], data["guide"]
    sections = {s["id"]: s for c in chapters for s in c["sections"]}
    pages = []

    def main_concepts(n):
        return sorted((c for c in concepts if chapter_number(c["main"]) == n), key=lambda c: c["main"])

    def applied_concepts(n):
        return sorted((c for c in concepts if chapter_number(c["use"]) == n), key=lambda c: c["use"])

    def mentions(n):
        # refs 已包含重点应用章，计算简要提及时需去掉该章。
        return [c for c in concepts if n in c["refs"] and chapter_number(c["use"]) != n]

    def page(cls, label, body):
        n = len(pages) + 1
        links = [(2, '总目'), (3, '知识树'), (4, '矩阵'), (5, '概念释义'), (8, '三级目录'), (21, '数据案例')]
        ft = ''.join(page_link(target, label) for target, label in links)
        hd = f'<header><span class="side">{label}</span><b>COSP</b>开源通识读本　／　全球视野下的中国开源之路</header>'
        foot = f'<footer><span class="side">评审后修订稿　v3.0　 <b>{n:02}　/　22</b></span>{ft}</footer>'
        pages.append(f'<section class="{cls}" id="p{n}">{hd}{body}{foot}</section>')

    def count(p, k):
        return sum((1 for c in concepts if chapter_number(c[k]) in numbers(p)))

    # 第 1 页　编写原则与篇章任务
    body = '<div class="kicker">专家评审后修订稿　 /　 2026 年 12 月 13 日</div><h1>六篇二十章与 36 个核心概念</h1>'
    body += '<div class="lede">《开源通识读本》面向党政干部、企业决策者和政策制定者，帮助读者<br><b>理解开源、判断价值、认识治理、采取行动。</b></div>'
    body += '<div class="principle">' + principle.replace('。', '。<small>', 1) + '</small></div>'
    body += '<p class="reason">以 12 月 1 日的策划稿为底本。前四篇恢复原有的 14 章 82 节。第五篇沿用原第 15、16 章，增设第 17 章“AI 普惠”。原第 17 章的七项行动任务转入第六篇。全书另设导言，正文共 119 节。</p>'
    body += heading('各篇承担什么任务')
    tblnotes = ['辨认开放条件、演进脉络和协作主体', '理解价值从何而来、怎么衡量', '厘清治理规则、权利和公共责任', '从中国实践检验制度与产业作用', '判断开放范围、采用条件与普惠结果', '选政策工具、评估成效、形成决策']
    body += table([46, 19, 16, 17, 83], ['篇目', '章号', '主讲', '应用', '本篇的读者任务'], [[page_link(8 + i * 2, cn(i + 1) + '　' + p['title']), f"{p['start']}–{p['end']}", count(p, 'main'), count(p, 'use'), tblnotes[i]] for i, p in enumerate(parts)], 'decision')
    body += '<p class="small" style="margin-top:2.4mm">每个概念有一处主讲和一处重点应用。两列各计 36 次，其他章节可简要提及。章数和概念数分别统计。</p>'
    body += heading('六篇与六个分枝，怎样配合？')
    body += '<p class="reason">篇章按决策者理解问题的顺序展开。知识树保留原有六枝、六问和 36 个编号，供跨篇查阅。公共品、网络效应、项目捐赠和 AI 普惠等主题由相关章节专门讲解，另设篇章关键词，方便检索。</p>'
    body += '<div class="read bx warm small"><b>查结构</b>　' + page_link(2, '02 全书总目') + '　' + page_link(3, '03 知识树') + '　' + page_link(4, '04 矩阵') + '　' + page_link(5, '05–07 概念释义与应用') + '　' + page_link(8, '08–19 三级目录') + '<br><b>查写法</b>　' + page_link(20, '20 导言十问') + '　' + page_link(21, '21 数据案例示范') + '　' + page_link(22, '22 原稿与已有材料衔接') + '　　点击目录、图中概念或节号可跳转。</div>'
    page('p1', '编写定位　 /　 总体结构', body)

    # 第 2 页　总目
    body = '<h1>全书总目与主讲分工</h1><p class="sub">' + page_link(20, '导言　为什么今天需要重新理解开源') + '　　 各章右侧列出主讲概念。第 14、20 章侧重综合应用。</p>'
    for p in parts:
        i = p['n']
        body += f"""<div class="partrow"><small class="side">{page_link(6 + 2 * i, '第 ' + str(6 + 2 * i) + '–' + str(7 + 2 * i) + ' 页')}</small><span>第{cn(i)}篇　{p['full']}</span></div><table>""" + cols(9, 84, 88)
        for n in numbers(p):
            c = chapters[n - 1]
            label = '、'.join((matrix_link(x['id'], x['name']) for x in main_concepts(n)))
            if n == 14:
                label = '综合应用　捐赠资产、企业动机、权属与治理'
            if n == 20:
                label = '综合应用　路径选择、风险审查与行动方案'
            body += row(f'<span class="num r">{n:02}</span>', chapter_link(n, c['title']), label)
        body += '</table>'
    body += '<div class="top small bx"><b>编排说明</b>　主讲处负责定义和辨析，应用处负责用证据作判断。新第 4 章专讲参与者。旧第 4 章的价值材料按主题转入新第 5、6、7、8 章，详见第 22 页。</div>'
    page('contents', '阅读导览　 /　 6 篇 20 章 119 节', body)

    # 第 3 页　按原图尺寸 1184 × 1190 为六枝添加概念跳转区
    tip = '按编号查阅章节矩阵，找到每个概念的主讲节和重点应用章。' if preview else '点击词名查章节矩阵，或按编号在第 5–7 页查阅定义和应用题。'
    body = f'<h1>开源知识树</h1><div class="sub">从六个问题找到 36 个核心概念。{tip}</div>'
    body += '<div class="treewin"><div class="treeBox"><img src="' + tree + '">'
    for c in concepts:
        b = branch_number(c)
        i = int(c['id'][-1]) - 1
        yy = (902, 593, 284)[(b - 1) // 2] + i * 34.75
        body += f'''<a aria-label="{c['name']}" href="#m{c['id']}" style="left:{(2.2 if b % 2 else 75.3)}%;top:{yy * 100 / 1190}%;width:22.4%;height:2.8%">{c['id']}</a>'''
    body += '</div></div><h2>从一个概念走到一项判断</h2>'
    body += '<table class="treeTab">' + cols(42, 139)
    body += row(matrix_link('02-4', '02-4　再分发'), section_link('2.1', '2.1 理解再分发权利') + '，到 ' + section_link('10.2', '10.2 判断交付组合软件时须核对的条件。'))
    body += row(matrix_link('03-6', '03-6　开源基金会'), section_link('11.2', '11.2 理解中立治理') + '，到 ' + section_link('13.2', '13.2 查开放原子为参与方提供哪些服务。'))
    body += row(matrix_link('06-1', '06-1　数字公共品'), section_link('17.4', '17.4 分清技术开放与公共价值') + '，到 ' + section_link('18.5', '18.5 判断外地能否接手维护。'))
    body += row(matrix_link('06-3', '06-3　公共投入与采购'), section_link('18.3', '18.3 讲投入方式') + '，' + section_link('18.4', '18.4 续讲采购') + '，' + section_link('20.1', '20.1 按本单位职责选择支持路径。')) + '</table>'
    page('tree', ('v3.0' if preview else '开源知识树') + '　 /　 六个问题，三十六个概念', body)

    # 第 4 页　矩阵按主讲、重点应用、简要提及的顺序填色
    tip = '每个概念在后续章节重点应用一次。' if preview else '点词名看释义，点符号跳到正文目录。'
    body = f'<h1>核心概念与章节矩阵</h1><div class="sub">横读一行查主讲节和应用章，竖读一列查本章承担的概念任务。{tip}</div>'
    body += '<div class="lg"><span class="r">■　主讲 36</span>　　 <b style="color:#196659">○　重点应用 36</b>　　 <b>·　简要提及 ' + str(sum((len(mentions(n)) for n in range(1, 21)))) + '</b>　　 空白　不设专门任务</div>'
    body += '<table class="mtx">' + cols(9.4, 41.8, 13.8, *[5.8] * 20)
    body += '<tr><th rowspan="2">分枝</th><th rowspan="2">概念编号与名称</th><th rowspan="2">主讲节</th>' + ''.join((f'''<th class="band" colspan="{len(numbers(p))}">{page_link(p['n'] * 2 + 6, '第' + cn(p['n']) + '篇')}</th>''' for p in parts)) + '</tr><tr>' + ''.join((f'<th>{chapter_link(i)}</th>' for i in range(1, 21))) + '</tr>'
    for j, c in enumerate(concepts):
        b = branch_number(c)
        i = c['id']
        clr = COLORS[b]
        body += '<tr' + (' class="newset"' if j % 6 == 0 else '') + '>'
        if j % 6 == 0:
            body += f'<td class="bar" rowspan="6" style="background:{clr}">{b:02}<br>' + '<br>'.join(c['branch']) + '</td>'
        body += f'<td id="m{i}" class="mtitle">' + link('u' + i, f'<b style="color:{clr}">{i}</b>' + c['name']) + f'</td><td class="num" style="color:{clr}">' + section_link(c['main']) + '</td>'
        for k in range(1, 21):
            sty = 'sep ' if k in [p['start'] for p in parts] else ''
            if k == chapter_number(c['main']):
                sty += 'main'
                m = section_link(c['main'], '■')
            elif k == chapter_number(c['use']):
                sty += 'spot'
                m = section_link(c['use'], '○')
            elif k in c['refs']:
                sty += 'muted'
                m = chapter_link(k, '·')
            else:
                m = ''
            body += f'<td class="mk {sty}">{m}</td>'
        body += '</tr>'
    body += '</table><div class="indexlinks small"><b class="r">读一行</b>　06-5 项目影响力在 8.6 主讲。12.6 用它区分对外贡献和吸引协作。<br><b class="r">读一列</b>　第 14 章综合运用四个概念审视捐赠，第 20 章综合运用六个概念形成' + ('组织决策建议。' if preview else '建议。标记表示编写安排。') + '</div>'
    page('matrix', ('v3.0' if preview else '主讲与应用') + '　 /　 36 个概念 × 20 章', body)

    # 第 5–7 页　概念释义与应用
    for v in [1, 3, 5]:
        body = '<h1>核心概念释义与应用</h1><p class="sub">每个词先在主讲节说明含义，再到后续章节检验判断。编号沿用知识树，节号按本次目录重排。</p>'
        for b in [v, v + 1]:
            cs = [c for c in concepts if branch_number(c) == b]
            body += f"""<div class="branch" style="color:{COLORS[b]}">{b:02}　{cs[0]['branch']}<span>{QUESTIONS[b]}</span></div><table>""" + cols(36, 145)
            for c in cs:
                i = c['id']
                body += f'<tr id="u{i}"><td style="color:{COLORS[b]}">' + matrix_link(i, f'<b>{i}</b><br>' + c['name']) + '</td><td><div class="def"><b class="r">' + section_link(c['main'], '主讲 ' + c['main']) + '　</b>' + c['def'] + '</div><div class="test"><b>' + section_link(c['use'], '应用 ' + c['use']) + '　</b>' + c['ask'] + '</div></td></tr>'
            body += '</table>'
        btm = {1: '读到“开源 AI”时，分别查模型权重、代码、资料说明和各自许可。第 15 章给出完整核对顺序。', 3: '同一人可兼有多种身份。贡献者提出的改动经同行评审后，还要分别查明谁采纳、何时发布。', 5: '项目影响力、开源贡献评价和成效评价分别回答项目影响、参与者作用与实际受益三个问题。'}
        body += '<div class="small bx warm" style="margin-top:4mm"><b>辨一辨　</b>' + btm[v] + '</div>'
        page('lex', f'概念查阅　 /　 分枝 {v:02} 与 {v + 1:02}', body)

    # 第 8–19 页　三级目录与单章页的对照案例
    cases = {}
    cases[11] = demo(
        '对照读法　基金会的一般机制与中国实践',
        '第 11 章说明中立组织可以解决哪些协作难题。第 13 章再回到开放原子的制度和服务记录，核对具体做法。',
        ['对照维度', '第 11 章讲清的原理', '第 13 章需要查验的材料'],
        [
            ['中立治理', '不同主体如何表达意见和处理分歧', '章程、议事机构设置与项目治理文件'],
            ['公共资产', '区分技术决定、权属和日常管理', '知识产权与商标安排、授权和服务记录'],
            ['长期投入', '如何持续供给多方共享的设施与服务', '资金托管安排、资源使用说明和审计材料'],
            ['项目进退', '为什么要有准入、毕业和归档机制', '代表项目的阶段公告、接手或归档记录'],
        ],
        '判断边界　托管关系只能说明各方约定的职责。产品质量、行业适配和持续服务仍须另查实际承担者。',
    )
    cases[14] = demo(
        '章末应用　一次捐赠需要四项判断',
        '用四个已学概念审查同一个捐赠方案。允许得出暂缓捐赠的结论，前提是能说清缺少什么材料。',
        ['已学概念', '查什么', '怎样形成判断'],
        [
            ['04-1 开源项目', '代码、商标、域名、文档与维护资源', '资产清单是否覆盖了实际移交范围？'],
            ['03-5 参与企业', '企业目标和可供比较的合作方案', '捐赠能解决自行运营时的哪项难题？'],
            ['02-1 著作权', '权利来源、第三方组件与授权材料', '有权作出哪些授权，哪些还需确认？'],
            ['05-1 社区治理', '技术决策、表决、回避与变更规则', '哪些责任仍需捐赠方或其他主体承担？'],
        ],
        '交付要求　列出可捐、需补证、拟保留三类事项。对控制权、采购机会或商业回报的推断，都要逐项查证。',
    )
    cases[17] = demo(
        '从“用得起、用得好”到可观察的结果',
        '沿用《AI 普惠宣言》中的开发者、社会大众与全球南方三个视角。三个视角可能相互重叠，统计时分别说明对象和范围。',
        ['观察视角', '先查可获得性与成本', '再查能力与受益'],
        [
            ['开发者', '算力、工具和学习资料是否可持续获得', '能否完成首次修改、验证并参与维护？'],
            ['社会大众', '接入费用、语言和无障碍条件如何', '目标人群能否独立完成任务并纠正错误？'],
            ['全球南方', '当地语言、网络与部署费用有何限制', '当地伙伴能否适配、运营和接续维护？'],
        ],
        '本章只确认受益与障碍。第 18 章选择支持工具，第 19 章再按基线检验变化。资料依据为《AI 普惠宣言》设计阅读版 v1.2 第 3–4 页。',
    )
    cases[20] = demo(
        '全书收束　给本单位的一页决策建议',
        '选一个真实需求，比较两种可行做法。既可以建议推进，也可以建议暂缓。结论要能追溯到证据。',
        ['建议书栏目', '回答什么', '用什么支持'],
        [
            ['目标与对象', '谁遇到什么问题，怎样才算改善？', '现状、受益对象、目标与衡量办法'],
            ['选项与代价', '使用、贡献、发布或捐赠，为什么选它？', '可行替代、总成本、关键依赖与机会成本'],
            ['责任与保障', '谁签字、谁跟进、谁维护？', '业务、采购、法务、技术和管理职责'],
            ['评估与退出', '何时复核，何种结果会改变决定？', '基线、复查日期、调整条件与接续方案'],
        ],
        '主讲分工　把公共投入、许可兼容、供应链、人才培养、贡献评价和成效评价用到同一项决定中。检查读者能否说明依据和未知事项。',
    )

    # 每篇两页，分配每页的章节与案例
    pairs = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11], [12, 13], [14], [15, 16], [17], [18, 19], [20]]
    for ii, ns in enumerate(pairs):
        pi = ii // 2 + 1
        p = parts[pi - 1]
        body = f"""<h1>第{cn(pi)}篇　{p['full']}</h1><p class="sub">{p['intro']}</p>"""
        for n in ns:
            c = chapters[n - 1]
            body += f"""<div class="chapter {('single' if len(ns) == 1 else '')}" id="c{n}"><h2><b>{n:02}</b>{c['title']}</h2>"""
            body += f"""<p class="question">{c['q']}</p><div class="kws"><span class="side">读者任务　{c['output']}</span>关键词　{' · '.join(c['keywords'])}</div>"""
            body += '<table>' + cols(12, 77, 92) + header_row('节号', '节题', '本节讲清什么')
            for s in c['sections']:
                section_id = s['id']
                body += f'<tr id="s{section_id}"><td>' + link('p2', section_id) + '</td><td>' + s['title'] + '</td><td>' + s['task'] + '</td></tr>'
            body += '</table>'
            for k, tag, items in [('main', '主讲', main_concepts(n)), ('use', '应用', applied_concepts(n))]:
                if not items:
                    continue
                body += '<div class="marks"><b class="' + k + '">' + tag + '</b>' + ''.join((matrix_link(x['id'], x[k] + ' ' + x['name']) for x in items)) + '</div>'
            body += '<div class="proof"><b>取材建议　</b>' + c['proof'] + '</div></div>'
        n = ns[-1]
        if n in cases:
            body += cases[n]
        if n == 2:
            body += '<div class="sectionnote"><b>第一篇的深度　</b>第 2 章先让读者分清开源、公开代码、免费和自主可控。第 10 章再按具体许可、版本、组合方式与交付对象核查责任。第 15 章单独处理 AI 系统的组件和权利。</div>'
        sizes = 'loose' if n in (2, 6) else 'compact' if n in (10, 13, 16) else ''
        page('cha ' + sizes, f'三级目录　 /　 第 {ns[0]}' + ('–' + str(n) if len(ns) > 1 else '') + ' 章', body)

    # 第 20 页　导言十问
    body = '<h1>导言　为什么今天需要重新理解开源</h1><p class="sub">从一段代码到一种产业组织方式。把原策划的导言落实为十个决策问题，读者可从本单位面对的事项选读。</p>'
    body += heading('十个问题，十项读者任务') + table([10, 73, 40, 58], ['序', '读者面对的问题', '选读节次', '读后应能做到'], [[f'{j:02}', g['q'], ' · '.join((section_link(s) for s in g['sections'])), g['output']] for j, g in enumerate(guide, 1)])
    body += heading('同一个问题，在不同章节讲到哪一步？')
    body += '<p class="trace"><b>原理与应用　</b>第 8 章教读者判断一个数字衡量的是什么，能支持多强的结论。第 19 章要求读者带着一项真实投入，比较实施前后和备选方案，决定是否继续投入。</p>'
    body += '<p class="trace"><b>发展路径与政策选择　</b>第 12 章用中国的政策、产业与协作记录解释发展过程。第 18 章从公共目标出发，选择支持平台、资助维护或采购服务，并说明问责办法。</p>'
    body += '<p class="trace"><b>开源、产业与普惠　</b>第 15 章确认哪些技术条件与权利已经开放。第 16 章验证业务能否采用。第 17 章追问谁真正受益、哪些群体仍有困难。</p>'
    body += '<div class="bx warm"><b>给各章作者</b>　先用一句话写出读者应掌握的知识，再挑能帮助理解的真实材料。即使去掉故事人物和具体项目名称，读者也应说得清原理、证据和适用范围。</div>'
    page('guide', '导言　 /　 十个决策问题', body)

    # 第 21 页　数据案例示范
    body = '<h1>数据本身就可以是案例</h1><p class="sub">同一组数据可以提出问题、解释机制，也可以检验判断。先决定读者要学会什么，再决定数据出现在哪里。</p>'
    body += '<div class="item"><div class="tagtitle">开篇案例　 /　 第 5 章　价值从哪里来</div>' + heading('同一批开源软件，要重写几次？')
    body += '<p>给出研究者基于 2020 年软件使用记录和全球加权平均工资得到的两种估算。先让读者辨认各自数的是什么，再解释为什么共享会改变重复投入。</p>'
    body += '<div class="pair"><table><tr><td><b>约 41.5 亿美元</b>供给侧　每种软件重写一次</td><td><b>约 8.8 万亿美元</b>需求侧　每家使用企业各重写一次</td></tr></table></div><div class="copy"><b>本章结论</b>　多家企业可在同一份成果上继续工作。哪些适配、协调与维护成本仍然存在，需要另外核算。两笔估值不能相加，也不能直接写成实际节支。</div></div>'
    body += '<div class="item"><div class="tagtitle">全章主案例　 /　 第 8 章　估值能说明什么</div>' + heading('回到这两笔估算，逐步检查证据')
    body += table([30, 75, 76], ['审查环节', '让读者检查', '结论的适用范围'], [
        ['数什么', '计一次软件，还是计一次企业使用？', '区分供给侧重建成本和需求侧替代估计。'],
        ['能看到什么', '网页能识别的程序覆盖企业内部系统吗？', '说明可观察样本与看不到的部署范围。'],
        ['条件变化', '换工资假设、维护期或备选方案会怎样？', '对照不同条件，解释估值为何变化。'],
        ['怎样使用', '企业会重写、购买服务还是缩减需求？', '估值可说明复用规模，预算还要另找依据。'],
    ])
    body += '<p class="copy"><b>本章产出</b>　给一条“开源每年节省多少”的说法写审查意见。注明研究对象、假设、估值范围和缺少的证据。回引第 5 章的原图，避免重复讲述。</p></div>'
    body += '<div class="item"><div class="tagtitle">章末案例　 /　 第 7 章　行业采用的边界</div>' + heading('八款板卡中有六款沿用结果，能说节省了 75% 的费用吗？')
    body += '<p>欧拉社区的一份兼容性记录中，八款板卡有六款经审核沿用已有结论。75% 的分母是这份记录里的八款板卡。若要推断节约多少费用，还要知道逐款测试、申请沿用、审核及补测各需多少投入。</p></div>'
    body += '<div class="source"><b>材料出处</b>　《开源通识读本》原策划稿第 5 页，第二篇导读与第四章评审稿 v2.5 第 62–65、74、76 页。前两例据 Hoffmann、Nagle、Zhou 的开源软件价值研究，末例据该稿文献〔10〕。此处示范编排和读数，沿用原稿数据。</div>'
    page('reading', '编写示范　 /　 开篇、全章与章末', body)

    # 第 22 页　已有材料衔接
    body = '<h1>原稿与已有材料怎样衔接</h1><p class="sub">原策划的 102 节中，前 95 节沿用原章号和节题。余下 7 节保留任务，重新分配。新增的 AI 普惠章使用新 17 章号。</p>'
    body += heading('原第 17 章的七项工作')
    body += table([15, 70, 15, 81], ['原节号', '原稿题目', '新节号', '主要承接位置'], [[r['id'], r['title'], section_link(r['to']), sections[r['to']]['title']] for r in old[-7:]])
    body += '<p class="small" style="margin-top:2.3mm">第 19 章补上独立的成效评价过程，连接公共目标与组织决策。原 17.7 的贡献证据在 19.3 讨论，应用到绩效机制见 20.5。</p>'
    body += heading('已有四章按知识点复用')
    body += table([41, 65, 75], ['已有稿件', '建议复用的材料', '新的主要位置'], [
        ['原稿第 1 章', '开源鸿蒙与产品、文档改进、政策对读', '1.1–1.4 建立概念，4.1 讲贡献，12.1 读政策'],
        ['原稿第 2 章', '四项自由、常用许可、模型版本对比', '2.1–2.5 讲基础，10.1–10.2 和 15.2 深入'],
        ['原稿第 3 章', '中外演进、维护者、同行评审', '3.1–3.6 讲历史，4.1 讲角色，9.1、9.4 讲治理'],
        ['原第二篇导读', '公开资产、行业分布和 AI 项目说明', '保留为第二篇导读，7.4 对照行业实际采用'],
        ['原稿第 4 章', '重建成本、用户创新、兼容测试和回报', '5.2、5.4 讲复用，6.5 讲内部收益，7.6、8.4 分别讲验证与估值'],
    ])
    body += '<div class="bx"><b>合稿时统一核查</b>　先按新目录核对主讲节与应用节，再更新书签、折页、专栏、图表编号、练习答案和页码。政策注明主体与适用范围，数据注明来源、统计期、样本、分母与可推断的边界。案例的叙述长度服从知识讲解需要。</div>'
    body += '<p class="small"><b>依据</b>　2026 年 12 月 1 日《开源通识读本》策划与三级目录评审稿、所附知识树与概念矩阵、全书编写规范 v2.2、卷首与第一篇 v2.3、第二篇导读与第四章 v2.5、《AI 普惠宣言》设计阅读版 v1.2 及本轮评审意见。本文为编写方案，已有正文尚未按新章号重排。</p>'
    page('last', '编校衔接　 /　 原目录与在写稿', body)

    css = Path(__file__).with_name("print.css").read_text(encoding="utf-8")
    source = (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<title>《开源通识读本》六篇二十章与 36 个核心概念｜v3.0</title>'
        f'<style>{css}</style></head><body>{"".join(pages)}</body></html>'
    )
    result = HTML(string=source).render()
    if len(result.pages) != 22:
        raise ValueError("页数与 22 页排版不符，请检查字体和段落长度")
    return result


def main():
    data = html_values(json.loads((BOOK / "data" / "baseline.json").read_text(encoding="utf-8")))
    tree = read_tree()
    BUILD.mkdir(exist_ok=True)
    document(data, tree).write_pdf(BUILD / PDF_NAME)
    previews = document(data, tree, preview=True)
    # 从同一套布局输出单页，去掉页脚导航并保留标题与图例。
    for number, name in [(3, "tree.png"), (4, "matrix.png")]:
        page_pdf = previews.copy([previews.pages[number - 1]]).write_pdf()
        with pymupdf.open(stream=page_pdf, filetype="pdf") as pdf:
            picture = pdf[0].get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=pymupdf.Rect(14, 9, 581, 796))
            picture.set_dpi(288, 288)
            picture.save(BUILD / name)
    print(f"已生成 22 页评审稿、tree.png 和 matrix.png，见 {BUILD}")


if __name__ == "__main__":
    main()
