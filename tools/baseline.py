"""生成 247 页版资料索引和编写工作页，保留原有节号与分工。只使用 Python 3 标准库。"""
from pathlib import Path
import hashlib
import argparse
import csv
import io
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
BOOK = 'book/current/'
DATA = BOOK + 'data/'
CH = 'book/chapters/'
STATUS = '247 页版资料索引 · 五篇十六章　｜　57 节 · 38 个核心概念（含 7 个统领概念） · 28 项重点学理（含 9 项统领学理） · 16 页基本原理与方法 · 17 节综合论述'


def read(path):
    return json.loads((ROOT / (path + '.json')).read_text(encoding='utf8'))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def indexed(rows):
    items = {x['id']: x for x in rows}
    require(len(items) == len(rows), '重复编号')
    return items


outline = read(DATA+'outline')
parts, chapters = outline['parts'], outline['chapters']
terms = read(DATA+'concepts')
C = indexed(terms['items'])
T = indexed(read(DATA+'theories'))
I = indexed(read(DATA+'index'))
S = indexed(read('research/sources'))
E = indexed(read('research/evidence'))
sections = indexed([s for a in chapters for s in a['sections']])
keys = list(sections)
outputs = {}


def check():
    require([a['n'] for a in chapters] == list(range(1, 17)), '十六章次序')
    require([p['n'] for p in parts] == list(range(1, 6)), '五篇次序')
    for p in parts:
        require([a['n'] for a in chapters if a['partn'] == p['n']] ==
                list(range(p['start'], p['end']+1)), p['title'])
    require(len(keys) == 57 and len(terms['groups']) == 6, '节数或分组变动，先核准新基线')
    proof = read(BOOK+'workbook-247')
    require(proof['edition']=='COSP-20261222-247' and proof['pages']==247, '通过稿版本')
    require(proof['counts']==dict(parts=5, chapters=16, sections=57, independent=38,
            leadingConcepts=7, paired=17, tools=2, theories=28, leadingTheories=9,
            methods=16, syntheses=17, books=18), '通过稿规模')
    toc = {(r['label'],r['page']) for r in proof['contents']}
    require(set(I)==set('C10 C19 C26 C36 C53 T01 T06 T07 T08 T09 T11 T18 T22 T23 T27 T28 T29 T34'.split()), '随文索引')
    require(set(C)=={f'C{i:02}' for i in range(1,64)}-set(I)-{'C44'},'概念编号')
    require({k for k,v in C.items() if v['role']=='联读'}==set('C08 C11 C12 C18 C24 C28 C34 C35 C41 C43 C45 C46 C49 C50 C52 C54 C59'.split()), '联读边界')
    require(set(T)=={f'T{i:02}' for i in range(1,42)}-set(I), '学理分工')
    require([(k,t['main'],t['continued']) for k,t in T.items() if t.get('continued')]==[('T41','7.3','8.1')], '合讲只计一次')
    start = 31
    combined = 0
    for a in chapters:
        n = a['n']
        method = a['method']
        require(a['page']==start and method['page']==start+1 and
                ('基本原理与方法　'+method['title'],start+1) in toc, f'第{n}章导读和方法页')
        require(method['concept'] in C and C[method['concept']]['role'] in ('独立','统领')
                and method['theory'] in T and method['question'].endswith('？'), f'第{n}章联读')
        text = (ROOT / CH / f'{n:02}/manuscript-247.md').read_text(encoding='utf8')
        require(method['title'] in text and a['question'] in text and a['check'] in text
                and a['claim'] in text, f'第{n}章导读与正文')
        start += 2
        for i,s in enumerate(a['sections'],1):
            sid = s['id']
            require(sid == f'{n}.{i}' and all(s[x] for x in ('title','task','judgment','request','exercise'))
                    and s['page']==start and (sid+'　'+s['title'],start) in toc, sid+' 节次或页码')
            require(s['judgment'] in text and s['request'] in text and s['title'] in text, sid+' 导读取材')
            units = [x for x in [*C.values(),*T.values()] if x['main']==sid and x.get('role') not in ('联读','工具')]
            require(s['mode']==('条目' if units else '综合论述'), sid+' 体例')
            if not units:
                combined += 1
                start += 2
            for x in sorted(units,key=lambda r:r['page']):
                kind = ('统领概念' if x.get('role')=='统领' else '核心概念') if x['id'] in C else ('统领学理' if x['lead'] else '重点学理')
                require(x['page']==start and (kind+'　'+x['name'],start) in toc and
                        f'id="{x["id"].lower()}"' in text, sid+' 条目定位 '+x['id'])
                start += 2
        for page in range(a['page'],start):
            require(text.count(f'id="p{page}"')==1, f'第{page}页正文')
    require(combined==17 and start==229, '综合论述或结论页码')
    for reg in [C,T]:
        require(len(set(r['name'] for r in reg.values()))==len(reg), '重名')
        for k,v in reg.items():
            require(v['main'] in sections and v['en'].strip() and v['name'].strip(), k+' 主讲或双语名称')
            require(set(v.get('reuse',[]) + v.get('deep',[]))<=set(keys), k+' 复用与深化')
    require({k for k,v in C.items() if v['group']==1}=={k for k,v in C.items() if v['role']=='统领'}==set('C05 C29 C01 C06 C03 C21 C60'.split()),'统领概念')
    require(all(v['role'] in ['统领','联读','独立','工具'] for v in C.values()),'概念角色')
    require({k for k,v in C.items() if v['role']=='工具'}=={'C47','C48'},'章内工具')
    require((C['C60']['first'],C['C60']['main'],C['C60']['app'])==('1.1','12.3','16.3') and C['C51']['main']=='13.3' and C['C43']['main']=='7.2','跨章分工')
    leads = sorted(k for k,v in T.items() if v['lead'])
    require(leads == ['T02','T04','T10','T12','T13','T21','T25','T26','T36'], '九项统领学理')
    svg = (ROOT / BOOK / 'figures/theory-247.svg').read_text(encoding='utf8')
    require(all(c['name'] in svg for c in C.values() if c['role']=='统领'), '请更新七个统领概念')
    for k in leads:
        require(T[k]['name'] in svg and T[k]['main'] in svg, '请联动更新学理图 '+k)
    for k,v in C.items():
        require(1<=v['group']<=6 and v['definition'] and v['question'], k+' 释义')
        start,main,end = [keys.index(v[x]) for x in ['first','main','app']]
        require(start<=main and (main<end), k+' 初见须不晚于主讲，重点应用应在主讲之后')
        require(len(set(v['mentions'])) == len(v['mentions']) and
                all(keys.index(r)>start and r not in (v['main'],v['app']) for r in v['mentions']), k+' 提及冲突')
    for k,v in I.items():
        require(v['sections'] and set(v['sections'])<=set(keys), k+' 索引')
    for k,v in S.items():
        require(v['url'].startswith(('https://','http://')) and v['title'] and v['note'], k+' 原件定位')
    for k,v in E.items():
        require(v['source'] in S and v['sections'] and set(v['sections'])<=set(keys), k+' 缺少有效来源或节号')
        require(all(v[x].strip() for x in ('observation','interpretation','check','status')), k+' 证据边界')
        if 'term' in v:
            term = v['term']
            item = C.get(term) or T.get(term) or ({'main':'1.1'} if term=='T01' else None)
            require(item and item['main'] in v['sections'], k+' 正文与主讲位置')
            lit = indexed(read('research/literature/records'))
            ids = v.get('literature', [])
            require(ids and set(ids) <= set(lit) and lit[ids[0]]['source']==v['source'], k+' 证据与文献主来源')
            chapter = int(item['main'].split('.')[0])
            article = ROOT / CH / f'{chapter:02}/manuscript-247.md'
            require(article.is_file() and f'id="{term.lower()}"' in article.read_text(encoding='utf-8'), k+' 缺少章节正文')
        if v['status']=='已复核':
            require(all(v.get(x) for x in ('reviewer','date','locator','rights')), k+' 缺少复核信息')


def md(path,lines):
    outputs[path] = ('\n\n'.join(lines).strip()+'\n').encode()


def table(headers,rows):
    def row(r):
        return '| '+' | '.join(str(x).replace('|','&#124;').replace('\n',' ') for x in r)+' |'
    return '\n'.join([row(headers),row(['---']*len(headers))]+[row(r) for r in rows])


def sheet(name,header,data):
    f=io.StringIO()
    w=csv.writer(f)
    w.writerow(header)
    w.writerows(data)
    outputs[DATA+name+'.csv']=f.getvalue().encode('utf-8-sig')


def related(k,mode):
    if mode=='tools':
        return sorted(t for t,v in C.items() if v['main']==k and v['role']=='工具')
    if mode in ('main','paired'):
        return sorted(t for t,v in C.items() if v['main']==k and v['role']!='工具' and (v['role']=='联读')==(mode=='paired'))
    if mode=='deep':
        return sorted(t for t,v in C.items() if k in v['deep'])
    if mode=='theory':
        return sorted(t for t,v in T.items() if k in (v['main'],v.get('continued')))
    if mode=='index':
        return [t for t,v in I.items() if k in v['sections']]
    if mode=='mention':
        return sorted(t for t,v in C.items() if k in v['mentions'] or k==v['first']!=v['main'])
    return sorted(t for t,v in C.items() if v[mode]==k)


def terms_text(k,mode,ids=True):
    reg = T if mode=='theory' else I if mode=='index' else C
    return '、'.join((i+' ' if ids else '')+reg[i]['name'] for i in related(k,mode))


def matrices():
    a=['# 开源知识树与核心概念分工',STATUS,
       '[取用章节矩阵 CSV](data/concepts.csv) · [九项统领学理与支撑学理](../../docs/theory-matrix.md) · [写法样例](samples.md)',
       '按六组查找。初见只回答眼前的问题，主讲建立共同定义，重点应用换场景检验。其余提及不重复设框。']
    for i,g in enumerate(terms['groups'],1):
        a += ['## '+g['name'],g['question']]
        for k,v in C.items():
            if v['group']!=i:
                continue
            a += [f"### {k}　{v['name']} · {v['en']}",v['definition'],v['question'],
                  f"初见 {v['first']}　{(v['role'] if v['role'] in ('联读','工具') else '主讲')} {v['main']}　重点应用 {v['app']}"+('　深化 '+'、'.join(v['deep']) if v['deep'] else '')+('　其他提及 '+'、'.join(v['mentions']) if v['mentions'] else '')]
    a += ['## 随文解释、合讲与专项辨析']
    for k,v in I.items():
        a += [f"**{k}　{v['name']} · {v['en']}**　"+'、'.join(v['sections'])+'　'+v['text']]
    md(BOOK+'concepts.md',a)
    b=['# 重点学理与章节矩阵',STATUS,'[下载矩阵 CSV](../book/current/data/theories.csv) · [学理样例](../book/current/samples.md) · [政治经济学专题](../research/political-economy.md)',
       '![开源知识树与学理脉络](../book/current/figures/theory-247.svg)',
       '上半图辨认七个统领概念。能力建设在 1.1 初见，12.3 主讲，16.3 重点应用。下半图从累积性创新出发，追问知识怎样接续、谁能参加、谁支持下一轮投入。最终分别观察知识与人的成长。T41 在 7.3 和 8.1 合讲，前后两页各有侧重。']
    for lead,label in [(True,'九项统领学理'),(False,'十九项支撑学理')]:
        b += ['## '+label,table(['编号','学理与英文','学科来源','主讲','解释的关系'],[[k,v['name']+' · '+v['en'],v['domain'],v['main']+('、'+v['continued'] if v.get('continued') else ''),v['text']] for k,v in T.items() if v['lead']==lead])]
    b += ['**另作辨析**　T18 激励相容，见 8.4。'+I['T18']['text']]
    md('docs/theory-matrix.md',b)
    cs,ts=[],[]
    cols=[f'第{i}章' for i in range(1,17)]
    for k,v in C.items():
        marks=[[]for _ in cols]
        for role,symbol in [('first','初'),('main','主'),('app','用')]:
            marks[int(v[role].split('.')[0])-1].append('联' if role=='main' and v['role']=='联读' else '工' if role=='main' and v['role']=='工具' else symbol)
        for n in v['deep']:
            col=marks[int(n.split('.')[0])-1]
            if '深' not in col:col.append('深')
        for n in v['mentions']:
            col=marks[int(n.split('.')[0])-1]
            if '提' not in col:
                col.append('提')
        cs.append([k,v['name'],v['en'],v['role'],'、'.join(v['deep']),terms['groups'][v['group']-1]['name'],v['first'],v['main'],v['app'],'、'.join(v['mentions'])]+[''.join(x) for x in marks]+[v['definition'],v['question'],v['paired'],v['theory'],v['theory_section'],v['alias'],v['contrast'],v['page']])
    for k,v in T.items():
        ts.append([k,v['name'],v['en'],'统领' if v['lead'] else '支撑',v['domain'],v['main'],v.get('continued',''),v['page']]+['主' if v['main'].startswith(f'{i}.') else '续' if v.get('continued','').startswith(f'{i}.') else '' for i in range(1,17)]+[v['text'],v['question'],'、'.join(v['reuse']),v['concepts']])
    sheet('concepts',['编号','概念','英文','定位','深化应用','分组','初见','主讲','重点应用','其他提及']+cols+['释义','读者问题','联读对象','可调用学理','学理节位','简称','相关辨析','释义页'],cs)
    sheet('theories',['编号','学理','英文','分层','学科来源','主讲','续讲','释义页']+cols+['解释','问题','再用','关联概念'],ts)


def term_link(code, prefix):
    r=C.get(code) or T[code]
    chapter=int(r['main'].split('.')[0])
    return f"[{r['name']}]({prefix}{chapter:02}/manuscript-247.md#{code.lower()})"


def methods():
    doc=['# 五篇十六章联读表',STATUS,
         '从核心概念、重点学理到认识开源的基本原理与方法',
         '同一项开源实践，可以从不同的角度加以考察。下表按章选取一组相互联系的概念和学理，列出可以进一步研究的问题。读者可以结合本章的论述，沿着协作关系寻找依据，也可以把相关章节联系起来，比较在不同条件下能够得出怎样的判断。',
         '[导论　认识开源的基本原理与方法](front/introduction-247.md) · [全书工作本](workbook-247.md) · [资料与联读](../../research/library/network.md)']
    proof=read(BOOK+'workbook-247')
    content=['# 五篇十六章三条线索合订本', STATUS,
             f"印本标识 `{proof['edition']}`　·　[版本与书签](workbook-247.json)　·　[十六章联读表](methods-247.md)",
             '[转到 308 页版工作本](workbook.md)。下表的章次、节次和页码均对应 247 页版。印本保留在仓外，推荐序按授权范围提供导读。', '## 卷首',
             '第 4 页 [写给读者](front/readers-247.md) · 第 5、7 页 [两篇推荐序导读](front/README.md) · 第 9 页 [前言](front/preface-247.md) · 第 12 页 [全书目录](../../docs/outline-247.md) · 第 14 页 [如何使用本书](front/guide-247.md) · 第 16 页 [联读表](methods-247.md)',
             '第 17—22 页 [导论　认识开源的基本原理与方法](front/introduction-247.md) · 第 23 页 [开源知识树](figures/theory-247.svg) · 第 24—30 页 [概念](concepts.md)与[学理](../../docs/theory-matrix.md)']
    matrix=[]
    for part in parts:
        rows=[]
        pages=[]
        for a in chapters:
            if a['partn']!=part['n']:
                continue
            m=a['method']
            n=a['n']
            dest=f"../chapters/{n:02}/manuscript-247.md"
            rows.append([f"[第 {n} 章]({dest})",term_link(m['concept'],'../chapters/'),
                         term_link(m['theory'],'../chapters/'),f"[{m['question']}]({dest}#p{m['page']})"])
            pages.append([str(a['page']), f"[{n}　{a['title']}]({dest})",
                          f"[{m['page']}　{m['title']}]({dest}#p{m['page']})",
                          '、'.join(f"[{s['id']}]({dest}#s{s['id'].replace('.','-')})" for s in a['sections'])])
            matrix.append([part['title'],n,a['title'],m['page'],m['title'],m['concept'],C[m['concept']]['name'],
                           m['theory'],T[m['theory']]['name'],m['question']])
        doc+=['## '+part['title'],table(['章次','核心概念','重点学理','从协作关系考察的问题'],rows)]
        content+=['## '+part['title'],table(['章首页','章题','基本原理与方法','节次'],pages)]
    back=['[结论　开源与人类创新组织方式的演化](front/conclusion-247.md) · [榕下书架](front/bookshelf-247.md) · [后记一　从中国实践出发，建构开源知识体系](front/afterword-247.md) · [后记二　从协作网络看开源](front/afterword2-247.md)']
    doc+=['各章导读之后，设有一页“基本原理与方法”。点击表中的问题，可直接读到本章的论述。概念和学理链接指向各自主讲页。',*back]
    content+=['## 卷末','结论第 229—233 页，榕下书架第 234—237 页，后记一第 238—242 页，后记二第 243—247 页。',*back,
              '核验 247 页版原件请运行 `python tools/baseline.py --check --proof-247 文件路径`。']
    md(BOOK+'methods-247.md',doc)
    md(BOOK+'workbook-247.md',content)
    sheet('methods','篇 章 章题 页码 基本原理与方法 概念编号 核心概念 学理编号 重点学理 从协作关系考察的问题'.split(),matrix)


def work():
    nums = "零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六".split()
    index=['# 十六章编写工作区',
           '[308 页版工作本](../current/workbook.md) · [247 页版工作本](../current/workbook-247.md)',
           '各章均可直接进入新稿。下列章题、问题、编写分工和页码沿用 247 页版，供查证原稿与资料。',STATUS,'[编写宪法](../../docs/constitution.md) · [逐节取材表](../current/data/sections.csv) · [怎样核对材料](../../research/README.md) · [交稿方法](../../CONTRIBUTING.md)']
    overview=['# 全书目录与逐节任务',STATUS,'[逐章工作页](../book/chapters/README.md) · [逐节取材表](../book/current/data/sections.csv) · [概念分工](../book/current/concepts.md) · [学理分工](theory-matrix.md)']
    data=[]
    for a in chapters:
        n=a['n']
        p=parts[a['partn']-1]
        if p['start']==n:
            mark=f"## 第{nums[p['n']]}篇　{p['title']}　·　{p['mission']}"
            index.append(mark)
            overview.append(mark)
        title=f"第{nums[n]}章　{a['title']}"
        index.append(f"**[{title}]({n:02}/README.md)**　"+a['question'])
        overview += [f"### [{title}](../book/chapters/{n:02}/README.md)",a['claim'],table(['节','节题','本节要解释什么'],[[s['id'],s['title'],s['task']]for s in a['sections']])]
        doc=['# '+title,
             '[本章新稿](manuscript.md) · [308 页版工作本](../../current/workbook.md) · [全部章节](../README.md) · [交稿](../../../CONTRIBUTING.md)',
             STATUS,
             '[247 页版正文](manuscript-247.md) · [十六章联读](../../current/methods-247.md) · [概念分工](../../current/concepts.md) · [学理分工](../../../docs/theory-matrix.md)',
             p['title']+'　·　'+p['mission']+'　·　247 页版第 '+str(a['page'])+' 页',
             '## '+a['question'],a['claim'],'> '+a['gold'],a['chain']]
        m=a['method']
        doc += [f"## [基本原理与方法　{m['title']}](manuscript-247.md#p{m['page']})",
                f"第 {m['page']} 页　·　"+term_link(m['concept'],'../')+' × '+term_link(m['theory'],'../'),m['question']]
        index.append(f"[本章新稿]({n:02}/manuscript.md)　·　[247 页版第 {a['page']} 页]({n:02}/manuscript-247.md)　·　[基本原理与方法 · {m['title']}]({n:02}/manuscript-247.md#p{m['page']})")
        if a.get('opening'):doc.append(a['opening'])
        for s in a['sections']:
            k=s['id']
            doc += [f"## [{k}　{s['title']}](manuscript-247.md#s{k.replace('.','-')})",s['task'],
                    f"**{s['mode']}　·　第 {s['page']} 页**　"+s['judgment']]
            if k=='8.1':
                doc.append('合讲　[信息不对称与信号传递 · 第 136 页](../07/manuscript-247.md#p136)')
            for mode,label in [('main','概念主讲'),('paired','联读词'),('tools','章内工具'),('deep','深化应用'),('app','重点应用'),('mention','提及与先行解释'),('theory','学理主讲'),('index','随文、合讲或辨析')]:
                v=terms_text(k,mode)
                if v:
                    doc.append('**'+label+'**　'+v)
            doc += ['**读者练习**　'+s['exercise'],'**优先调取**　'+s['request']]
            if s['reuse']:doc.append('**可回用学理**　'+s['reuse'])
            if s['beside']:doc.append('**随文或编写参考**　'+s['beside'])
            for e in E.values():
                if k in e['sections']:
                    doc += [f"[{e['id']}　{e['title']}](../../../research/catalog.md#{e['id'].lower()})　{e['status']}"]
            data.append([p['title'],p['mission'],n,a['title'],a['claim'],k,s['title'],s['task'],s['judgment']]+[terms_text(k,m,False) for m in ('first','main','paired','tools','deep','app','mention','theory')]+[s['request'],a['check'],s['page'],s['exercise'],s['reuse'],s['beside'],s['links'],s['mode'],m['page'],m['title'],m['concept'],m['theory'],m['question']]+['']*13)
        doc+=['## 章末回看',a['check'],'本页由 247 页版分工表生成。原稿保存在同目录的 `manuscript-247.md` 中，材料进入[研究记录](../../../research/README.md)。']
        md(CH+f'{n:02}/README.md',doc)
    md(CH+'README.md',index)
    methods()
    md('docs/outline-247.md',overview)
    header='篇,篇使命,章,章题,主张,节号,节题,本节论证,判断,概念初见（含主讲时初见）,独立概念,联读词,章内工具,深化应用,概念重点应用,概念提及（含初见）,学理主讲,优先调取材料,章末回看,合订稿页,本节判断练习,可回用学理,随文或编写参考,取材依据链接,体例,方法页,方法页标题,联读概念,联读学理,协作问题,材料类别,资料题名,发布者,版本与日期,原件链接与页码,可支持的原句或数据,统计单位或适用范围,不能说明什么,反例或替代解释,公开或使用条件,经手人,复核人,处理意见'
    sheet('sections',header.split(','),data)


def catalog():
    doc=['# 证据示范与原文定位','247 页版资料索引。节号及正文链接均对应[原工作本](../book/current/workbook-247.md)。','[如何入库](README.md) · [政治经济学分析](political-economy.md)','S 编号标识原件，E 编号指向可核查的判断，L 编号链接至题录及核读范围。[第一轮正文](../book/current/round1.md)对应 E04 至 E16。']
    for k,v in E.items():
        doc+=['## '+k,'**'+v['title']+'**　'+'、'.join(v['sections'])+'　·　'+v['status'],
              '**材料**　'+v['observation'],'**判断边界**　'+v['interpretation'],'**继续核对**　'+v['check'],
              f"原件 [{v['source']}　{S[v['source']]['title']}]({S[v['source']]['url']})"]
        if v.get('term'):
            term = v['term']
            ch = 1 if term=='T01' else int((C.get(term) or T[term])['main'].split('.')[0])
            doc+= [f"[{term}　返回正文](../book/chapters/{ch:02}/manuscript-247.md#{term.lower()}) · "+'　'.join(f"[{i}](literature/README.md#{i.lower()})" for i in v['literature'])]
    doc+=['## 资料目录',table(['编号','原文','定位与用途'],[[k,'['+v['title']+']('+v['url']+')',v['note']]for k,v in S.items()])]
    md('research/catalog.md',doc)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',help='只检查，不写文件')
    parser.add_argument('--chapter',type=int,choices=range(1,17),help='预览一章，不写文件')
    parser.add_argument('--proof', type=Path, help='核对当前 308 页版原件的 SHA-256')
    parser.add_argument('--proof-247', type=Path, help='核对历史 247 页版原件的 SHA-256')
    args=parser.parse_args()
    for path, version, pages in [(args.proof,'workbook',308), (args.proof_247,'workbook-247',247)]:
        if path:
            proof=read(BOOK+version)
            require(proof['pages']==pages, f'{version}.json 应为 {pages} 页版')
            require(hashlib.sha256(path.read_bytes()).hexdigest()==proof['sha256'],f'{pages} 页版工作本校验值不符')
            print(f"{pages} 页版原件 · {proof['edition']} · SHA-256 核验通过")
    check()
    matrices()
    work()
    catalog()
    if args.chapter:
        print(outputs[CH+f'{args.chapter:02}/README.md'].decode())
        return
    stale=[]
    for name,content in outputs.items():
        path=ROOT/name
        if not path.exists() or path.read_bytes().replace(b'\r\n',b'\n')!=content.replace(b'\r\n',b'\n'):
            if args.check:
                stale.append(name)
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(content)
    if stale:
        sys.exit('下列文件需运行 python tools/baseline.py 同步\n'+'\n'.join(stale))
    print(f"247 页版资料索引 · {len(parts)} 篇 · {len(chapters)} 章 · {len(keys)} 节 · {sum(v['role'] in ('统领','独立') for v in C.values())} 概念 + {sum(v['role']=='联读' for v in C.values())} 联读 + 2 工具 · {len(T)} 学理 · {len(S)} 来源 · {len(E)} 证据记录 · {len(outputs)} 份生成文件一致")


if __name__=='__main__':
    main()
