"""从公开书目与工作本生成导读、分节索引和 RIS。只用 Python 标准库。"""
import argparse
import datetime
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / 'book/current/data'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def render_ris(entries):
    result = []
    for item in entries:
        kind = {'学术论文':'JOUR', '研究资料':'RPRT', '经典著作':'BOOK', '书架读物':'BOOK',
                '法律':'STAT', '工作论文':'RPRT', '政策与论述':'GOVDOC'}.get(item['kind'], 'ELEC')
        if item['id'] in ('L72','L99'):
            kind = 'CPAPER'
        if item['id'] == 'L40':
            kind = 'BOOK'
        result += ['TY  - '+kind, 'ID  - '+item['id'], 'TI  - '+item['title']]
        authors = item['author'].replace('（编）', '')
        for author in re.split(' / |、', authors):
            m = re.fullmatch(r'((?:[A-Z]\. )+)(.+)', author)
            if m:
                author = m[2]+', '+m[1].strip()
            result.append(('ED  - ' if '（编）' in item['author'] else 'AU  - ')+author)
        if item['year'].isdigit():
            result.append('PY  - '+item['year'])
        if item['doi']:
            result.append('DO  - '+item['doi'])
        j = re.match(r'([^0-9]+?)\s*(\d+)(?:\((\d+)\))?[,，]\s*(S?\d+)–(S?\d+)', item['locator'])
        if j and kind == 'JOUR':
            result.extend(['JO  - '+j[1].strip('《》'), 'VL  - '+j[2]])
            if j[3]:
                result.append('IS  - '+j[3])
            result.extend(['SP  - '+j[4], 'EP  - '+j[5]])
        if item['id'] == 'L24':
            result += ['JO  - Journal of Law, Economics, and Organization','VL  - 7',
                       'IS  - special issue','SP  - 24','EP  - 52']
        if item['id'] == 'L72':
            result += ['T2  - Proceedings of the 11th Working Conference on Mining Software Repositories',
                       'SP  - 92','EP  - 101']
        if item['id']=='L99':
            result += ['T2  - 2022 55th IEEE/ACM International Symposium on Microarchitecture (MICRO)', 'SP  - 1178']
        if item.get('companion'):
            result += ['L2  - '+item['companion']]
        result += ['UR  - '+item['url'], 'Y2  - '+item['accessed'].replace('-','/'),
                   'KW  - '+item['subject']]
        result += ['KW  - '+i for i in item['related']]
        result.append('N1  - {id}　{locator}。{scope}。{limit}。核对层次为{level}。'.format(**item))
        result += ['ER  -', '']
    return '\n'.join(result)


def build():
    entries = read(HERE/'records.json')
    chapters = read(DATA/'outline.json')['chapters']
    sections = {s['id']:s for c in chapters for s in c['sections']}
    terms = {e['id']:e for e in read(DATA/'concepts.json')['items'] + read(DATA/'theories.json')}
    extra = {e['id']:e for e in read(DATA/'index.json')}
    sources = {e['id'] for e in read(HERE.parent/'sources.json')}
    names, links, mapping, cited = set(), set(), set(), Counter()
    for item in entries:
        k = item['id']
        require(re.fullmatch(r'L[0-9]{2,}', k) and k not in names, k)
        names.add(k)
        for key in 'title kind year subject author locator scope limit'.split():
            require(item[key].strip(), (k,key))
        require(item['level'] in {'原文','节选','摘要','题录'}, k)
        datetime.date.fromisoformat(item['accessed'])
        for url in [item['url']] + ([item['companion']] if item.get('companion') else []):
            u = urlsplit(url)
            require(u.scheme=='https' and u.netloc and not any(ch.isspace() for ch in url), url)
        require(item['url'] not in links, k)
        links.add(item['url'])
        if item['doi']:
            require(re.fullmatch(r'10\.\d{4,9}/\S+', item['doi']), k)
            if u.netloc == 'doi.org':
                require(u.path[1:].casefold() == item['doi'].casefold(), k)
        if item['source']:
            require(item['source'] in sources and item['source'] not in mapping, k)
            mapping.add(item['source'])
        ids = item['related']
        require(ids and len(ids)==len(set(ids)), k)
        main = set()
        for key in ids:
            if key in terms:
                cited[key]+=1
                main.add(terms[key]['main'])
                if 'continued' in terms[key]:
                    main.add(terms[key]['continued'])
            else:
                require(key in extra, (k,key))
                main.update(extra[key]['sections'])
        require(item['sections']==[s for s in sections if s in main], (k, main))
    require(set(cited)==set(terms), '未关联文献的条目 '+str(set(terms)-set(cited)))
    catalog = read(HERE.parent/'library/catalog.json')
    public = {r['id']:r for r in catalog['records']}
    for item in entries:
        require(item['id'] in public and item['url']==public[item['id']]['url'] and item['doi']==public[item['id']].get('doi',''), item['id']+' 请对齐总库定位')
    levels = Counter(x['level'] for x in entries)
    info = f"""# 开源通识读本 · 学术文献资源库

[按节查找](sections.md) · [下载 RIS 书目](COSP.ris) · [结构化题录](records.json) · [研究工作区](../README.md)

[完整资源库与跨章证据](../library/README.md)共 {len(public)} 条。这里是供编写组逐条核读的选目，收录 {len(entries)} 条文献与原始材料，含 {len(mapping)} 项已有 S 记录。{len(terms)} 个概念、联读词、工具和学理条目与文献之间有 {sum(cited.values())} 处关联。随文辨析另计。关联供找材料，不能代替具体论断的独立复核。

## 怎样使用

- 从问题进入。[逐节索引](sections.md)给出工作本的取证问题，区分本节主讲和跨节查阅。点 L 编号看原件和使用边界。
- 按材料性质判断。经典著作核对概念，论文检查样本、方法和结论，法律与标准检查版本和适用范围，政策对照实施记录，社区材料另找行为证据。
- 原文 {levels['原文']} 条，表示查到所列条款或段落。节选 {levels['节选']} 条，须补读上下文。摘要 {levels['摘要']} 条，供追查原文。题录 {levels['题录']} 条，仅作检索线索。建档日不等于发表日期，记录的是所用版本，不能据此推定最新效力。
- L 是检索编号。核对原件后沿用或新建 S，再为具体论断登记 E，写明原文位置、观察单位、替代解释和复核意见。示范见 [E01](../catalog.md#e01)。经典原著的年份与所链接译本的出版年份要分开。
- RIS 可导入 Zotero，含题名、链接、标签和使用提示。正式引文请依实际使用版本补齐版次、译者和页码。专题只作主分类。书目仅保留公开指针与编写提示，不收录受限全文。

## 怎样维护

在 `records.json` 增补记录，沿用稳定的 L 编号。related 填概念或学理编号，sections 填对应主讲节号或辨析节号。运行 `python research/literature/catalog.py` 重新生成书目，再加 `--check` 检查编号、原件指针格式、关联及派生文件。程序不判断外链是否仍能打开，也不代替学术审查。
"""
    for sub in dict.fromkeys(e['subject'] for e in entries):
        subset = [item for item in entries if item['subject']==sub]
        info += f'\n## {sub}（{len(subset)}）\n'
        for item in subset:
            k=item['id']
            url = item['url'].replace('(', '%28').replace(')', '%29')
            info += f"\n### {k}\n\n**[{item['title']}]({url})**　{item['author']}，{item['year']}。{item['locator']}。"
            if 'companion' in item:
                info += ' [联读]('+item['companion']+')'
            info += f"\n\n{item['kind']} · {item['level']} · "+'、'.join(item['related'])
            if item['source']:
                info+=' · '+item['source']
            info+=f"\n\n{item['scope'].rstrip('。')}。{item['limit'].rstrip('。')}。\n"
    tab = """# 从节题查文献

[专题书目](README.md) · [编写分工](../../book/current/README.md)

“主讲”按本节独立条目检索。“联读”通过联读词、初见、应用、深化、提及、回用与辨析检索，排除左栏已列材料。每个栏目按编号排列。以下是选材起点，文献可能只支持某一概念的辨析，正文仍须另查该节事实与反证。
"""
    for n, chapter in enumerate(chapters,1):
        tab+=f"\n## 第 {n} 章　{chapter['title']}\n\n| 节题与查证方向 | 主讲 | 联读 |\n| --- | --- | --- |\n"
        for sec in chapter['sections']:
            s=sec['id']
            main={k for k,d in terms.items() if s in (d['main'], d.get('continued')) and d.get('role') not in ('联读', '工具')}
            nearby={k for k,d in terms.items() if s in [d.get('first'),d.get('app'),*d.get('deep',[]),*d.get('mentions',[]),*d.get('reuse',[]),d['main'] if d.get('role') in ('联读','工具') else None]}
            nearby.update(k for k,d in extra.items() if s in d['sections'])
            def refs(keys):
                return [i['id'] for i in entries if keys.intersection(i['related'])]
            def fmt(ids):
                return ' '.join(f'[{k}](README.md#{k.lower()})' for k in ids) or '—'
            a=refs(main)
            b=[k for k in refs(nearby) if k not in a]
            tab+=f"| **{s}　{sec['title']}**<br>{sec['request']} | {fmt(a)} | {fmt(b)} |\n"
    return {'README.md': info, 'sections.md':tab, 'COSP.ris':render_ris(entries)}


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    for name, text in build().items():
        dest=HERE/name
        if args.check:
            require(dest.read_text(encoding='utf-8')==text, name+' 需要重新生成')
        else:
            dest.write_text(text, encoding='utf-8')
    print('文献、条目、主讲节位、逐节索引与 RIS 一致。')
