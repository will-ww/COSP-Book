"""从同一组目录和知识分工生成编写工作页。只使用 Python 3 标准库。"""
from pathlib import Path
import argparse
import csv
import io
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
BOOK = 'book/current/'
DATA = BOOK + 'data/'
CH = 'book/chapters/'
STATUS = '全书框架已通过。第一轮审议稿第 14 页起的逐项意见仍待审议，具体节位供试写。'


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
    require(len(keys) == 58 and len(terms['groups']) == 6, '节数或分组变动，先核准新基线')
    for a in chapters:
        for i,s in enumerate(a['sections'],1):
            require(s['id'] == f"{a['n']}.{i}" and all(s.values()), s['id'])
    require(set(I) == {'C10','C19','C26','C36','T18'}, '合讲、随文与辨析索引')
    for kind, count, reg in [('C',41,C),('T',28,T)]:
        expected = {f'{kind}{i:02}' for i in range(1,count+1)} - set(I)
        require(set(reg) == expected and len(set(r['name'] for r in reg.values())) == len(reg), kind+' 编号或名称')
        for k,v in reg.items():
            require(v['main'] in sections and v['en'].strip() and v['name'].strip(), k+' 主讲或双语名称')
    require([k for k,v in C.items() if v['group']==1] == [f'C{i:02}' for i in range(1,7)], '统领概念')
    leads = [k for k,v in T.items() if v['lead']]
    require(leads == ['T01','T02','T05','T10','T12','T20','T25'], '七项统领学理')
    svg = (ROOT / BOOK / 'figures/theory.svg').read_text(encoding='utf8')
    for k in leads:
        require(T[k]['name'] in svg and T[k]['main'] in svg, '请联动更新学理图 '+k)
    for k,v in C.items():
        require(1<=v['group']<=6 and v['definition'] and v['question'], k+' 释义')
        start,main,end = [keys.index(v[x]) for x in ['first','main','app']]
        require(start<=main<end, k+' 初见须不晚于主讲，重点应用须在主讲之后')
        require(len(set(v['mentions'])) == len(v['mentions']) and
                all(keys.index(r)>start and r not in (v['main'],v['app']) for r in v['mentions']), k+' 提及冲突')
    for k,v in I.items():
        require(v['sections'] and set(v['sections'])<=set(keys), k+' 索引')
    for k,v in S.items():
        require(v['url'].startswith(('https://','http://')) and v['title'] and v['note'], k+' 原件定位')
    for k,v in E.items():
        require(v['source'] in S and v['sections'] and set(v['sections'])<=set(keys), k+' 缺少有效来源或节号')
        require(all(v[x].strip() for x in ('observation','interpretation','check','status')), k+' 证据边界')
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
       '[取用章节矩阵 CSV](data/concepts.csv) · [七项统领学理与支撑学理](../../docs/theory-matrix.md) · [写法样例](samples.md)',
       '按六组查找。初见只回答眼前的问题，主讲建立共同定义，重点应用换场景检验。其余提及不重复设框。']
    for i,g in enumerate(terms['groups'],1):
        a += ['## '+g['name'],g['question']]
        for k,v in C.items():
            if v['group']!=i:
                continue
            a += [f"### {k}　{v['name']} · {v['en']}",v['definition'],v['question'],
                  f"初见 {v['first']}　主讲 {v['main']}　重点应用 {v['app']}"+('　其他提及 '+'、'.join(v['mentions']) if v['mentions'] else '')]
    a += ['## 随文解释、合讲与专项辨析']
    for k,v in I.items():
        a += [f"**{k}　{v['name']} · {v['en']}**　"+'、'.join(v['sections'])+'　'+v['text']]
    md(BOOK+'concepts.md',a)
    b=['# 重点学理与章节矩阵',STATUS,'[下载矩阵 CSV](../book/current/data/theories.csv) · [学理样例](../book/current/samples.md) · [政治经济学专题](../research/political-economy.md)',
       '![开源学理脉络](../book/current/figures/theory.svg)',
       '图从国家创新体系出发，沿三对侧脉追问知识怎样接续、谁能参加、谁支持下一轮投入。最终分别观察知识与人的成长。学理只列主讲，其他章节可以直接运用。']
    for lead,label in [(True,'七项统领学理'),(False,'二十项支撑学理')]:
        b += ['## '+label,table(['编号','学理与英文','学科来源','主讲','解释的关系'],[[k,v['name']+' · '+v['en'],v['domain'],v['main'],v['text']] for k,v in T.items() if v['lead']==lead])]
    b += ['**另作辨析**　T18 激励相容，见 8.4。'+I['T18']['text']]
    md('docs/theory-matrix.md',b)
    cs,ts=[],[]
    cols=[f'第{i}章' for i in range(1,17)]
    for k,v in C.items():
        marks=[[]for _ in cols]
        for role,symbol in [('first','初'),('main','主'),('app','用')]:
            marks[int(v[role].split('.')[0])-1].append(symbol)
        for n in v['mentions']:
            col=marks[int(n.split('.')[0])-1]
            if '提' not in col:
                col.append('提')
        cs.append([k,v['name'],v['en'],terms['groups'][v['group']-1]['name'],v['first'],v['main'],v['app'],'、'.join(v['mentions'])]+[''.join(x) for x in marks]+[v['definition'],v['question']])
    for k,v in T.items():
        ts.append([k,v['name'],v['en'],'统领' if v['lead'] else '支撑',v['domain'],v['main']]+['主' if v['main'].startswith(f'{i}.') else '' for i in range(1,17)]+[v['text']])
    sheet('concepts',['编号','概念','英文','分组','初见','主讲','重点应用','其他提及']+cols+['释义','读者问题'],cs)
    sheet('theories',['编号','学理','英文','分层','学科来源','主讲']+cols+['解释'],ts)


def work():
    index=['# 十六章编写工作区',STATUS,'[编写宪法](../../docs/constitution.md) · [逐节取材表](../current/data/sections.csv) · [怎样核对材料](../../research/README.md) · [交稿方法](../../CONTRIBUTING.md)']
    overview=['# 全书目录与逐节任务',STATUS,'[逐章工作页](../book/chapters/README.md) · [逐节取材表](../book/current/data/sections.csv) · [概念分工](../book/current/concepts.md) · [学理分工](theory-matrix.md)']
    data=[]
    for a in chapters:
        n=a['n']
        p=parts[a['partn']-1]
        if p['start']==n:
            mark=f"## 第{p['n']}篇　{p['title']}　·　{p['mission']}"
            index.append(mark)
            overview.append(mark)
        title=f"第{n}章　{a['title']}"
        index.append(f"**[{title}]({n:02}/README.md)**　"+a['question'])
        overview += [f"### [{title}](../book/chapters/{n:02}/README.md)",a['claim'],table(['节','节题','本节要解释什么'],[[s['id'],s['title'],s['task']]for s in a['sections']])]
        doc=['# '+title,'[全部章节](../README.md) · [概念分工](../../current/concepts.md) · [学理分工](../../../docs/theory-matrix.md) · [交稿](../../../CONTRIBUTING.md)',
             p['title']+'　·　'+p['mission']+'　·　工作本第 '+str(36+n)+' 页',STATUS,
             '## '+a['question'],a['claim'],'> '+a['gold'],a['chain']]
        for s in a['sections']:
            k=s['id']
            doc += ['## '+k+'　'+s['title'],s['task'],'**待论证的判断**　'+s['judgment']]
            for mode,label in [('main','概念主讲'),('app','重点应用'),('mention','提及与先行解释'),('theory','学理主讲'),('index','随文、合讲或辨析')]:
                v=terms_text(k,mode)
                if v:
                    doc.append('**'+label+'**　'+v)
            doc += ['**优先调取**　'+s['request']]
            for e in E.values():
                if k in e['sections']:
                    doc += [f"[{e['id']}　{e['title']}](../../../research/catalog.md#{e['id'].lower()})　{e['status']}"]
            data.append([p['title'],p['mission'],n,a['title'],a['claim'],k,s['title'],s['task'],s['judgment']]+[terms_text(k,m,False) for m in ('first','main','app','mention','theory')]+[s['request'],a['check'],36+n]+['']*13)
        doc+=['## 章末回看',a['check'],'本页由分工表生成。正文另存同目录 manuscript.md，材料进入[研究记录](../../../research/README.md)。']
        md(CH+f'{n:02}/README.md',doc)
    md(CH+'README.md',index)
    md('docs/outline.md',overview)
    header='篇,篇使命,章,章题,主张,节号,节题,本节论证,判断,概念初见（含主讲时初见）,概念主讲,概念重点应用,概念提及（含初见）,学理主讲,优先调取材料,章末回看,工作本页,材料类别,资料题名,发布者,版本与日期,原件链接与页码,可支持的原句或数据,统计单位或适用范围,不能说明什么,反例或替代解释,公开或使用条件,经手人,复核人,处理意见'
    sheet('sections',header.split(','),data)


def catalog():
    doc=['# 证据示范与原文定位','[如何入库](README.md) · [政治经济学分析](political-economy.md)','S 编号对应工作本第 76 页示例及专项审议的来源序号。概念与学理样例的独立出处表另见[样例](../book/current/samples.md)。']
    for k,v in E.items():
        doc+=['## '+k,'**'+v['title']+'**　'+'、'.join(v['sections'])+'　·　'+v['status'],
              '**材料**　'+v['observation'],'**判断边界**　'+v['interpretation'],'**继续核对**　'+v['check'],
              f"原件 [{v['source']}　{S[v['source']]['title']}]({S[v['source']]['url']})"]
    doc+=['## 资料目录',table(['编号','原文','定位与用途'],[[k,'['+v['title']+']('+v['url']+')',v['note']]for k,v in S.items()])]
    md('research/catalog.md',doc)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',help='只检查，不写文件')
    parser.add_argument('--chapter',type=int,choices=range(1,17),help='预览一章，不写文件')
    args=parser.parse_args()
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
    print(f'{len(parts)} 篇 · {len(chapters)} 章 · {len(keys)} 节 · {len(C)} 概念 · {len(T)} 学理 · {len(S)} 来源 · {len(E)} 证据记录 · {len(outputs)} 份生成文件一致')


if __name__=='__main__':
    main()
