"""Build the 100-page, three-part edition without using the 308-page chapter IDs."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import hashlib
import json
import re
import shutil

HERE = Path(__file__).with_name("strategy")
SOURCE = 'will-ww/COSP-Foundation'
REF = '16d3d08b41e845497f5562b140615c71abf4abd0/editions/2026-12-26/strategy-100'
MARK = re.compile(r'(?m)^<a id="p(\d+)"></a>\n## 第 (\d+) 页　([^\n]+)$')
INLINE = re.compile(r'\[([^\]\n]+)\]\(([^()\s]+)\)|\*\*([^*]+)\*\*')
PLATES = (6,7,11,12,22,31,39,40,47,54,63,64,72,78,87)
SECTIONS = {1:'卷首',11:'第一篇　国家战略',39:'第二篇　企业与产业',63:'第三篇　中国实践与共同治理',
            87:'结论',91:'案例对读',97:'后记与资料'}
NAV = {1:'开源通识读本',2:'前言',4:'引论',6:'知识总图',7:'开源知识树',
       11:'第一篇　国家战略',12:'自主创新',22:'产业技术体系',31:'国际竞争力',
       39:'第二篇　企业与产业',40:'技术选择权',47:'市场与回报',54:'企业创新能力',62:'电鸿与电力行业',
       63:'第三篇　中国实践与共同治理',64:'共同规则',72:'规模应用',78:'专业运营',86:'从校园走进社区',
       87:'结论　三个问题的回答',91:'十组案例对读',97:'后记',99:'主要资料与阅读说明'}

def check(condition, detail):
    if not condition:
        raise ValueError('三篇九章印刷本 · '+str(detail))

def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def inline(text):
    result, prev = [], 0
    for match in INLINE.finditer(text):
        result.append(escape(text[prev:match.start()]))
        label, url, strong = match.groups()
        if strong:
            result.append('<strong>'+inline(strong)+'</strong>')
        else:
            u = urlsplit(url)
            check(re.fullmatch('#p(?:[1-9][0-9]?|100)', url) or
                  (u.scheme == 'https' and u.hostname and not u.username and not u.password),url)
            result.append('<a href="'+escape(url)+'">'+escape(label)+'</a>')
        prev=match.end()
    return ''.join(result)+escape(text[prev:])

def block(row,n):
    if row.startswith('!['):
        alt, file = re.fullmatch(r'!\[(.*?)\]\((plates/p\d+\.png)\)',row).groups()
        check(file == f'plates/p{n}.png' and n in PLATES, file)
        return (f'<figure><a href="{file}"><img loading="lazy" width="1406" height="1988" '
                f'alt="{escape(alt)}" src="{file}"></a><figcaption>第 {n} 页　·　点击图版查看原图</figcaption></figure>')
    if row.startswith('|'):
        lines = [line.strip('| ').split('|') for line in row.splitlines()]
        check(len(lines)>2 and all(len(line)==len(lines[0]) for line in lines),n)
        def cells(line,tag):
            return '<tr>'+''.join('<'+tag+'>'+inline(t.strip())+'</'+tag+'>' for t in line)+'</tr>'
        return ('<div class="table" tabindex="0"><table><thead>'+cells(lines[0],'th')+'</thead><tbody>'+
                ''.join(cells(line,'td') for line in lines[2:])+'</tbody></table></div>')
    if row.startswith('### '):
        return '<h3>'+inline(row[4:])+'</h3>'
    if row.startswith('> '):
        return '<blockquote>'+inline(row[2:])+'</blockquote>'
    cls = 'note' if row.startswith(('**研读','**参阅','**思考','**联读')) else 'links' if '[' in row else 'text'
    return '<p class="'+cls+'">'+inline(row)+'</p>'

def publish(out):
    info = json.loads((HERE/'edition.json').read_text(encoding='utf8'))
    check(info['edition']=='COSP-20261226-100' and info['pages']==100, '版本号或页数有误')
    source = HERE/'full.md'
    check(info['text_sha256']==digest(source),'逐页正文校验失败')
    fields = MARK.split(source.read_text(encoding='utf8'))[1:]
    content = {}
    for anchor,num,title,prose in zip(*[iter(fields)]*4):
        check(int(num)==len(content)+1 and anchor==num and prose.strip(),num)
        content[int(num)] = (title, prose.strip())
    check(len(content)==100 and len(info['bookmarks'])==98,'页码或书签有误')
    check(all(content[row['page']][0]==row['title'] for row in info['bookmarks']),'目录与印本不符')
    titles={n:v[0] for n,v in content.items()}
    check(sum(bool(re.match(r'^\d\.\d　',s)) for s in titles.values())==27,'节号有误')
    (out/'plates').mkdir(exist_ok=True,parents=True)
    for n in PLATES:
        p = HERE/'plates'/f'p{n}.png'
        check(digest(p)==info['plates'][str(n)],str(p))
        shutil.copyfile(p, out/'plates'/p.name)
    for name in ['reader.css','reader.js','edition.json','full.md']:
        shutil.copyfile(HERE/name,out/name)
    nav = ''.join(f'<a href="#p{n}" class="{"part" if n in SECTIONS else "item"}"><span>{escape(t)}</span><small>{n}</small></a>' for n,t in NAV.items())
    chunks = []
    for n,(title,text) in content.items():
        heading = escape(title)
        chunks.append(f'<article id="p{n}" tabindex="-1" data-title="{heading}"><a class="no" href="#p{n}">第 {n} 页</a>')
        if n==1:
            chunks.append('<div class="edition">三篇九章　·　印刷本　 /　100 页</div><h1>开源通识读本</h1><h2>全球视野下的中国开源之路</h2>')
        else:
            chunks.append('<h2>'+heading+'</h2>')
        chunks.extend(block(row,n) for row in re.split(r'\n\s*\n',text))
        chunks.append('</article>')
    markup = ''.join(chunks)
    check(markup.count('<figure>')==len(PLATES) and '**' not in markup and '](' not in markup,'图版或段落未正确转换')
    html = (HERE/'reader.html').read_text(encoding='utf8')
    values = {'NAV':nav, 'TEXT':markup, 'PDF':'https://raw.githubusercontent.com/'+SOURCE+'/'+REF+'/COSP-20261226-100.pdf',
              'GITHUB':'https://github.com/'+SOURCE+'/tree/'+REF}
    html = re.sub(r'@@(NAV|TEXT|GITHUB|PDF)@@',lambda m:values[m[1]],html)
    (out/'index.html').write_text(html,encoding='utf8')
    return {'edition':info['edition'],'pages':titles}

if __name__=='__main__':
    import sys
    publish(Path(sys.argv[1]))
