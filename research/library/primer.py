"""Render the current book from its editable page anchors, independently of case IDs."""
import posixpath
import re
import shutil
from html import escape
from urllib.parse import urlsplit

from reading_pages import BOOK, CURRENT, SITE, annotated_shelf, citations, link, load, write_page

EDITION = 'COSP-20261225-308'
PAGE = re.compile(r'(?m)^<a id="p([0-9]+)"></a>$')
TERM = re.compile(r'(?m)^<a id="((?:c|t)\d+|s\d+-\d+)"></a>$')
REF = re.compile(r'\[([^\[\]\n]+)\]\(([^()\s]+)\)')
FIGURES = {'theory.svg', 'cycle.svg'}


def require(ok, detail):
    if not ok:
        raise ValueError('合订本 · ' + str(detail))


def read(data):
    ed = load(CURRENT / 'workbook.json')
    require(ed['edition'] == EDITION and ed['pages'] == 308 and len(ed['contents']) == 426,
            '印本和书签不符')
    pages = {}
    for entry in ed['files']:
        src = entry['source']
        require(re.fullmatch(r'current/(?:front/)?[a-z0-9]+\.md|chapters/\d\d/manuscript\.md', src), src)
        require(re.fullmatch('[a-z0-9]+', entry['slug']), entry['slug'])
        chunks = PAGE.split((BOOK / src).read_text(encoding='utf8'))[1:]
        for no, chunk in zip(chunks[::2], chunks[1::2]):
            n = int(no)
            require(entry['start'] <= n <= entry['end'] and n not in pages, src + no)
            aliases = TERM.findall(chunk)
            h, *rows = TERM.sub('', chunk).strip().split('\n\n')
            require(h.startswith(f'## {no}　') and rows, f'{src} P{n}')
            pages[n] = dict(src=src, slug=entry['slug'], aliases=aliases,
                            title=h.split('　', 1)[1], rows=rows)
    # Each foreword is represented by one authorized reading note.
    require(list(pages) == [n for n in range(1,309) if n not in (6,8)], '缺页或乱序')
    chapters = [c for a in ed['parts'] for c in a['chapters']]
    sections = [s for c in chapters for s in c['sections']]
    require((len(ed['parts']), len(chapters), len(sections)) == (5,16,49), '篇章节')
    require(len({x['id'] for x in sections}) == 49, '重复节号')
    require(set(ed['readingPages']) == set(data['readingIds']) and
            len(set(ed['readingPages'].values())) == 83, '主讲页或联读编号缺失')
    for ch in chapters:
        p = ch['method']
        require(pages[ch['page']]['title'] == ch['title'] and
                '基本原理与方法' in pages[p]['rows'][0], ch['title'])
    keys = {s['id'] for s in data['sections']}
    topics = []
    for sec in sections:
        p = sec['page']
        require(pages[p]['title'] == sec['id'] + ' ' + sec['title'] and
                sec['related'] and set(sec['related']) <= keys, sec['title'])
        topics.extend((p, v[4:]) for v in pages[p]['rows'] if v.startswith('### '))
    approved = [(t['page'], t['label']) for t in ed['contents'] if t['level'] == 4 and
                t['page'] in {s['page'] for s in sections}]
    require(topics == approved and len(topics) == 148, '目题与书签不一致')
    return ed, pages


def page_url(pages, n):
    return pages[n]['slug'] + '.html#p' + str(n)


def inline(text, pages, src):
    """Accept local page citations and HTTPS URLs only. Never evaluate HTML or scripts."""
    def render(m):
        label, to = m.groups()
        if to.startswith('https://'):
            u = urlsplit(to)
            require(u.hostname and not u.username and not u.password and '\\' not in to, to)
        else:
            dest, sep, loc = to.partition('#p')
            require(sep and loc.isdecimal() and int(loc) in pages, to)
            n = int(loc)
            target = posixpath.normpath(posixpath.join(posixpath.dirname(src), dest)) if dest else src
            require(pages[n]['src'] == target, f'{src} → {to}')
            to = page_url(pages, n)
        return link(to, label)

    def fragment(v):
        parts, i = [], 0
        for m in REF.finditer(v):
            parts.extend([escape(v[i:m.start()]), render(m)])
            i = m.end()
        parts.append(escape(v[i:]))
        return ''.join(parts)
    emphasis = text.split('**')
    require(len(emphasis) % 2 == 1, text[:100])
    html = ''.join('<strong>'+fragment(t)+'</strong>' if i % 2 else fragment(t)
                   for i, t in enumerate(emphasis))
    require('](' not in html, '链接格式 ' + text[:150])
    return html


def render_page(n, pages, shelf):
    pg = pages[n]
    def fmt(text):
        return inline(text, pages, pg['src'])
    html = [f'<section class="leaf" id="p{n}">']
    html.extend(f'<span id="{alias}"></span>' for alias in pg['aliases'])
    group_id = ''
    if 293 <= n <= 296:
        group_id = ' id="group' + next(k for k, v in shelf.items() if v['page'] + 59 == n) + '"'
    html.append(f'<a class="folio" href="#p{n}">第 {n} 页</a>')
    html.append('<h2' + group_id + '>' + escape(pg['title']) + '</h2>')
    for row in pg['rows']:
        if row.startswith('| '):
            cells = [[v.strip() for v in r.strip('|').split('|')] for r in row.splitlines()]
            require(all(len(r)==len(cells[0]) for r in cells) and
                    set(cells[1])=={'---'}, f'表头 {n}')
            html.append('<div class="scrollTable" role="region" tabindex="0" aria-label="' +
                        escape(pg['title']) + '"><table><thead><tr>' +
                        ''.join('<th scope="col">'+fmt(t)+'</th>' for t in cells[0]) +
                        '</tr></thead><tbody>')
            for r in cells[2:]:
                html.append('<tr><th scope="row">'+fmt(r[0])+'</th>'+
                            ''.join('<td data-title="'+escape(cells[0][j])+'">'+fmt(t)+'</td>'
                                    for j,t in enumerate(r[1:], 1))+'</tr>')
            html.append('</tbody></table></div>')
        elif row.startswith('!['):
            m = re.fullmatch(r'!\[([^\]]+)\]\(\.\./figures/([\w-]+\.svg)\)',row)
            require(m and m[2] in FIGURES, row)
            title = escape(m[1])
            description = '箭头表示有条件发生的变化' if m[2]=='cycle.svg' else '七个统领概念与九项统领学理'
            alt = ('共同积累支持多路独立探索，第三方可以接续、重组，'
                   '再把新问题、改进和检验办法留给后来者。' if n==21 else title)
            html.append(f'<figure><figcaption>{title}　<small>{description}</small></figcaption>'
                        f'<a href="{m[2]}"><img width="960" src="{m[2]}" alt="{alt}"></a></figure>')
        elif row.startswith('### ') and 293 <= n <= 296:
            m = re.fullmatch(r'### \[(\d\d) ([^\]]+)\]\((https://[^ ]+)\)', row)
            require(m, row)
            b = shelf[m[1]]
            require(b['url']==m[3] and b['page']+59==n, row)
            html.append('<h3 id="b'+m[1]+'">'+fmt(row[4:])+'</h3>')
            html.append('<details><summary>联读　'+escape(b['lens'])+'</summary><p>'+
                        escape(b['question'])+'</p><p>'+link('../#/record/'+b['id'],'查阅书目')+
                        ' · '+' · '.join(link('../#/item/'+i,i) for i in b['items'])+'</p></details>')
        else:
            for prefix, tag in [('#### ','h4'),('### ','h3'),('> ','blockquote'),('- ','aside'),('','p')]:
                if row.startswith(prefix):
                    html.append(f'<{tag}>'+fmt(row[len(prefix):])+f'</{tag}>')
                    break
    return ''.join(html)+'</section>'


def publish(out, ed, pages, data, entries):
    for image in FIGURES:
        shutil.copyfile(CURRENT/'figures'/image, out/image)
    shelf = {b['no']:b for b in annotated_shelf()}
    chapters = [c for a in ed['parts'] for c in a['chapters']]
    sections = {s['page']:s for c in chapters for s in c['sections']}
    old = {x['id']:x for x in data['sections']}
    items = {p:k for k,p in ed['readingPages'].items()}
    pair = {r['code']:r for r in entries}
    def ref(n, name=None):
        return link(page_url(pages,n), name or pages[n]['title'])
    def stamp():
        return '<p class="caption">开源通识读本　·　'+EDITION+'</p>'
    def bar(n):
        return link('index.html#ch%02d'%n, '第 %d 章'%n, 'ghost')
    def jump(nums):
        return '<div class="jump">'+'　·　'.join(ref(n) for n in nums)+'</div>'
    rendered = {}
    for n in pages:
        markup = render_page(n, pages, shelf)
        if n in sections:
            sources = sections[n]['related']
            markup += ('<div class="guideRefs">相关资料　'+ ' · '.join(
                link('../#/section/'+k, old[k]['title']) for k in sources) + '</div>')
        if n in items:
            code = items[n]
            markup += '<div class="guideRefs">'+link('../#/item/'+code,'配读资料与知识图谱')+'　·　'+link(code+'.html','双页联读与书目')+'</div>'
        rendered[n] = markup
    files = ed['files']
    for i, f in enumerate(files):
        nums = [n for n in pages if f['start'] <= n <= f['end']]
        slug = f['slug']
        src = SITE + f['source']
        if re.fullmatch('ch[0-9]{2}', slug):
            ch = chapters[int(slug[2:])-1]
            pins = [s['page'] for s in ch['sections']] + [ch['method']]
        else:
            pins = nums[1:] if len(nums)>2 else []
        body = stamp() + (jump(pins) if pins else '')
        leaves = [rendered[n] for n in nums]
        if f['title'].endswith(pages[nums[0]]['title']) and slug != 'shelf':
            leaves[0] = leaves[0].replace('<h2>'+escape(pages[nums[0]]['title'])+'</h2>', '', 1)
        body += '<div class="primer">'+''.join(leaves)+'</div>'
        prev = link(files[i-1]['slug']+'.html','前文　'+files[i-1]['title']) if i else ''
        nxt = link(files[i+1]['slug']+'.html','接读　'+files[i+1]['title']) if i+1<len(files) else ''
        body += '<div class="chapterTurn">'+prev+nxt+'</div>'
        body += '<p class="caption">'+link(src,'查看本篇 Markdown 原文')+'　·　'+link('index.html','返回读本目录')+'</p>'
        write_page(out, slug, f['title'], body)
    # Existing URLs now offer the current text and the stable catalogue bibliography.
    for code,n in ed['readingPages'].items():
        oldpair = pair[code]
        require(oldpair['title']==pages[n]['title'], f'条目与配读页不符 {code} {n}')
        body = stamp() + '<p>'+ref(n,'回到本章')+' · '+link('../#/item/'+code,'资料与图谱')+'</p>'
        body += '<div class="primer">'+rendered[n]+rendered[n+1]+'</div>'
        body += citations(oldpair['refs'], '资料库配读') + citations(oldpair['extra'], '其他材料')
        write_page(out,code,pages[n]['title'],body,bar(int(pages[n]['slug'][2:])))
    for ch in chapters:
        n = ch['method']
        body = stamp() + '<p>基本原理与方法　·　'+ref(n,'本章全文')+'　·　'+link('introduction.html','卷首导论')+'</p>'
        write_page(out,'method-%02d'%ch['n'],pages[n]['title'],body+rendered[n],bar(ch['n']))
    body = [stamp(), '<p class="caption">另册　'+link('strategy/index.html','三篇九章印刷本 · 100 页')+'　两册章节与页码分别编排。</p>', '<p>五篇十六章，49 节、148 目。沿着核心概念、重点学理和基本原理与方法三条线索，考察开源怎样把知识的积累转化为社会创新能力的积累。</p>',
            '<div class="featuredRead"><b>从一次合作出发</b><br>'+
            ref(21,'开源创新的基本规律')+'　·　'+ref(304)+'　·　'+ref(305)+'</div>',
            '<h2>卷首</h2>',jump([2,4,5,9,12,14,16,17,23,24,25,26,27,28,32]),
            '<h2>五篇十六章</h2><div class="jump">'+
            '　·　'.join(link('#part'+str(i),p['title'].split(' ',1)[1]) for i,p in enumerate(ed['parts'],1))+'　·　'+link('#tail','卷末')+'</div>']
    for i, part in enumerate(ed['parts'],1):
        body.append('<h2 class="partHead" id="part'+str(i)+'">'+ref(part['page'])+'</h2>')
        for ch in part['chapters']:
            body.append('<section id="ch%02d"><h3>'%ch['n']+ref(ch['page'])+'</h3>')
            for s in ch['sections']:
                n = s['page']
                body.append('<div class="tocEntry">'+ref(n)+'<span>'+str(n)+'</span></div>')
            body.append('<p class="caption">'+ref(ch['method'],'基本原理与方法　'+pages[ch['method']]['title'])+'</p></section>')
    body.extend(['<h2 id="tail">卷末</h2>',jump([285,290,291,292,293,297,302]),
                 '<p class="caption">'+link('index-247.html','前版与 57 节取材索引')+'　·　'+
                 link(SITE+'current/workbook.json','合订本版本与书签')+'</p>'])
    write_page(out,'index','开源通识读本',''.join(body))
