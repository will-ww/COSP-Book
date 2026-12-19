"""从同一组目录和知识分工生成编写工作页。只使用 Python 3 标准库。"""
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
STATUS = '卷首与知识体系 · 209 页合订评审稿　｜　57 节 · 37 个核心概念（含 7 个统领概念） · 16 个联读词 · 2 项章内工具 · 27 项重点学理'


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
    for a in chapters:
        for i,s in enumerate(a['sections'],1):
            require(s['id'] == f"{a['n']}.{i}" and all(s[x] for x in ('title','task','judgment','request','exercise')) and a['page']==22+a['n']+2*sum(int(r['main'].split('.')[0])<a['n'] for r in [*C.values(),*T.values()]), s['id'])
    require(all(x['page']==23+int(x['main'].split('.')[0])+2*i for i,x in enumerate(sorted([*C.values(),*T.values()],key=lambda x:x['page']))), '条目顺序与合订稿页码')
    require(set(I)==set('C10 C19 C26 C36 T06 T07 T08 T09 T11 T18 T22 T23 T27 T28'.split()), '随文索引')
    require(set(C)=={f'C{i:02}' for i in range(1,61)}-set(I)-{'C44'},'概念编号')
    require({k for k,v in C.items() if v['role']=='联读'}==set('C08 C11 C16 C18 C24 C28 C34 C35 C41 C43 C45 C46 C52 C53 C54 C59'.split()), '联读边界')
    require(set(T)=={f'T{i:02}'for i in range(1,38)}-set(I) and len({v['main']for v in T.values()})==27,'学理分工')
    for reg in [C,T]:
        require(len(set(r['name'] for r in reg.values()))==len(reg), '重名')
        for k,v in reg.items():
            require(v['main'] in sections and v['en'].strip() and v['name'].strip(), k+' 主讲或双语名称')
            require(set(v.get('reuse',[]) + v.get('deep',[]))<=set(keys), k+' 复用与深化')
    require({k for k,v in C.items() if v['group']==1}=={k for k,v in C.items() if v['role']=='统领'}=={f'C{i:02}' for i in range(1,7)}|{'C60'},'统领概念')
    require(all(v['role'] in ['统领','联读','独立','工具'] for v in C.values()),'概念角色')
    require({k for k,v in C.items() if v['role']=='工具'}=={'C47','C48'},'章内工具')
    require((C['C60']['first'],C['C60']['main'],C['C60']['app'])==('1.1','12.3','16.3') and C['C51']['main']=='13.3' and C['C43']['main']=='7.2','跨章分工')
    leads = sorted(k for k,v in T.items() if v['lead'])
    require(leads == ['T01','T02','T05','T10','T12','T20','T25','T32','T36'], '九项统领学理')
    svg = (ROOT / BOOK / 'figures/theory.svg').read_text(encoding='utf8')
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
            item = C.get(term) or T.get(term)
            require(item and item['main'] in v['sections'], k+' 正文与主讲位置')
            lit = indexed(read('research/literature/records'))
            ids = v.get('literature', [])
            require(ids and set(ids) <= set(lit) and lit[ids[0]]['source']==v['source'], k+' 证据与文献主来源')
            chapter = int(item['main'].split('.')[0])
            article = ROOT / CH / f'{chapter:02}/manuscript.md'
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
        return sorted(t for t,v in T.items() if v['main']==k)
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
       '![开源知识树与学理脉络](../book/current/figures/theory.svg)',
       '上半图辨认七个统领概念。能力建设在 1.1 初见，12.3 主讲，16.3 重点应用。下半图从国家创新体系出发，追问知识怎样接续、谁能参加、谁支持下一轮投入。最终分别观察知识与人的成长。学理只列主讲，其他章节可以直接运用。']
    for lead,label in [(True,'九项统领学理'),(False,'十八项支撑学理')]:
        b += ['## '+label,table(['编号','学理与英文','学科来源','主讲','解释的关系'],[[k,v['name']+' · '+v['en'],v['domain'],v['main'],v['text']] for k,v in T.items() if v['lead']==lead])]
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
        ts.append([k,v['name'],v['en'],'统领' if v['lead'] else '支撑',v['domain'],v['main']]+['主' if v['main'].startswith(f'{i}.') else '' for i in range(1,17)]+[v['text'],v['question'],'、'.join(v['reuse']),v['concepts']])
    sheet('concepts',['编号','概念','英文','定位','深化应用','分组','初见','主讲','重点应用','其他提及']+cols+['释义','读者问题','联读对象','可调用学理','学理节位','简称','相关辨析','释义页'],cs)
    sheet('theories',['编号','学理','英文','分层','学科来源','主讲']+cols+['解释','问题','再用','关联概念'],ts)


def work():
    nums = "零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六".split()
    index=['# 十六章编写工作区',STATUS,'[编写宪法](../../docs/constitution.md) · [逐节取材表](../current/data/sections.csv) · [怎样核对材料](../../research/README.md) · [交稿方法](../../CONTRIBUTING.md)']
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
        doc=['# '+title,'[全部章节](../README.md) · [概念分工](../../current/concepts.md) · [学理分工](../../../docs/theory-matrix.md) · [交稿](../../../CONTRIBUTING.md)',
             p['title']+'　·　'+p['mission']+'　·　合订稿第 '+str(a['page'])+' 页',STATUS,
             '## '+a['question'],a['claim'],'> '+a['gold'],a['chain']]
        if a.get('opening'):doc.append(a['opening'])
        for s in a['sections']:
            k=s['id']
            doc += ['## '+k+'　'+s['title'],s['task'],'**待论证的判断**　'+s['judgment']]
            ids=[e['term'] for e in E.values() if e.get('term') and k in e['sections']]
            if ids:
                doc.append('**正文选读（待审）**　'+' · '.join(f"[{q}　{(C.get(q) or T[q])['name']}](manuscript.md#{q.lower()})" for q in ids))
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
            data.append([p['title'],p['mission'],n,a['title'],a['claim'],k,s['title'],s['task'],s['judgment']]+[terms_text(k,m,False) for m in ('first','main','paired','tools','deep','app','mention','theory')]+[s['request'],a['check'],a['page'],s['exercise'],s['reuse'],s['beside'],s['links']]+['']*13)
        doc+=['## 章末回看',a['check'],'本页由分工表生成。正文另存同目录 manuscript.md，材料进入[研究记录](../../../research/README.md)。']
        md(CH+f'{n:02}/README.md',doc)
    md(CH+'README.md',index)
    md('docs/outline.md',overview)
    header='篇,篇使命,章,章题,主张,节号,节题,本节论证,判断,概念初见（含主讲时初见）,独立概念,联读词,章内工具,深化应用,概念重点应用,概念提及（含初见）,学理主讲,优先调取材料,章末回看,合订稿页,本节判断练习,可回用学理,随文或编写参考,取材依据链接,材料类别,资料题名,发布者,版本与日期,原件链接与页码,可支持的原句或数据,统计单位或适用范围,不能说明什么,反例或替代解释,公开或使用条件,经手人,复核人,处理意见'
    sheet('sections',header.split(','),data)


def catalog():
    doc=['# 证据示范与原文定位','[如何入库](README.md) · [政治经济学分析](political-economy.md)','S 编号标识原件，E 编号指向可核查的判断，L 编号链接至题录及核读范围。[第一轮正文](../book/current/round1.md)对应 E04 至 E16。']
    for k,v in E.items():
        doc+=['## '+k,'**'+v['title']+'**　'+'、'.join(v['sections'])+'　·　'+v['status'],
              '**材料**　'+v['observation'],'**判断边界**　'+v['interpretation'],'**继续核对**　'+v['check'],
              f"原件 [{v['source']}　{S[v['source']]['title']}]({S[v['source']]['url']})"]
        if v.get('term'):
            term = v['term']
            ch = int((C.get(term) or T[term])['main'].split('.')[0])
            doc+= [f"[{term}　返回正文](../book/chapters/{ch:02}/manuscript.md#{term.lower()}) · "+'　'.join(f"[{i}](literature/README.md#{i.lower()})" for i in v['literature'])]
    doc+=['## 资料目录',table(['编号','原文','定位与用途'],[[k,'['+v['title']+']('+v['url']+')',v['note']]for k,v in S.items()])]
    md('research/catalog.md',doc)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',help='只检查，不写文件')
    parser.add_argument('--chapter',type=int,choices=range(1,17),help='预览一章，不写文件')
    parser.add_argument('--proof', type=Path, help='核对 209 页合订评审稿原件的 SHA-256')
    args=parser.parse_args()
    if args.proof:
        require(hashlib.sha256(args.proof.read_bytes()).hexdigest()==read(BOOK+'workbook')['sha256'],'工作本校验值不符')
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
    print(f"{len(parts)} 篇 · {len(chapters)} 章 · {len(keys)} 节 · {sum(v['role'] in ('统领','独立') for v in C.values())} 概念 + {sum(v['role']=='联读' for v in C.values())} 联读 + 2 工具 · {len(T)} 学理 · {len(S)} 来源 · {len(E)} 证据记录 · {len(outputs)} 份生成文件一致")


if __name__=='__main__':
    main()
