"""Deterministic conversion of a verified source. No script execution or subresource requests."""
import re
import subprocess
import unicodedata
from urllib.parse import urljoin, urlsplit, quote

STRIP = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b\u202a-\u202e\u2066-\u2069\ufeff]')
CLEAN = re.compile(r'(?<=[\u3400-\u9fff])[ \t]+(?=[\u3400-\u9fff])')


def clean(s):
    return STRIP.sub('', unicodedata.normalize('NFC',s)).replace('\xa0',' ').strip()


def pagetext(text, is_ocr=False):
    """Preserve explicit page boundaries and paragraph breaks, join wrapped lines."""
    parts=[]
    line=''
    for source in text.splitlines()+['']:
        t=re.sub(r'[ \t]{2,}', ' ', clean(source))
        if is_ocr:
            t=CLEAN.sub('',t)
        if not t:
            if line:
                parts.append(line)
            line=''
        elif not line:
            line=t
        else:
            boundary=' ' if re.search(r'[A-Za-z0-9,.;:)%]$',line) and re.match(r'[A-Za-z0-9(]',t) else ''
            if (len(line)<23 and not re.search('[，、：,]$',line)) or re.search(r'[。！？：]$',line) and len(t)<26:
                parts.append(line)
                line=t
            else:
                line+=boundary+t
    return '\n\n'.join(parts)


def pdf_pages(path):
    """Return physical pages, including covers and blank pages."""
    info=subprocess.run(['pdfinfo',str(path)],check=True,capture_output=True,timeout=60).stdout.decode(errors='replace')
    count=int(re.search(r'Pages:\s+(\d+)',info)[1])
    def read(flags):
        text=subprocess.run(['pdftotext','-enc','UTF-8',*flags,str(path),'-'],
                            capture_output=True,check=True,timeout=180).stdout.decode(errors='replace')
        return text.removesuffix('\f').split('\f')
    pages=read([])
    if len(pages)!=count:
        raise ValueError('PDF 页数与文字层不符')
    other=read(['-layout'])
    def score(t):
        return len(re.findall(r'[A-Za-z0-9\u4e00-\u9fff]',t))-2*len(re.findall('[\ufffd\ue000-\uf8ff]',t))
    if len(other)==count:
        factor=.93 if path.name.startswith(('ccf-','oa-')) else 1.15
        for i,(a,b) in enumerate(zip(pages,other)):
            if score(b)>factor*score(a):
                pages[i]=b
    return pages


def html_body(raw, selectors):
    from lxml import html
    latin = re.search(br'charset=.{0,2}(?:iso-8859-1|windows-1252)',raw[:4096],re.I)
    for enc in (['utf-8-sig','cp1252','gb18030'] if latin else ['utf-8-sig','gb18030','cp1252']):
        try:
            value=raw.decode(enc)
            break
        except UnicodeError:
            continue
    else:
        raise ValueError('网页编码待核对')
    root=html.fromstring(re.sub(r'^\s*<\?xml.*?\?>','',value),
                         parser=html.HTMLParser(no_network=True,remove_comments=True))
    drop='//script|//style|//svg|//template|//noscript|//form|//iframe|//canvas|//nav|//button|//footer|//aside|//header[not(ancestor::article)]|//input|//object|//audio|//video|//head'
    for node in root.xpath(drop):
        if node.getparent() is not None:
            node.drop_tree()
    for node in root.xpath('//*[@hidden or @aria-hidden="true" or @id="comments" or @id="respond" or @role="navigation" or @class="headerlink" or @class="feedback" or @class="toc" or @class="sharedaddy"]'):
        if node.getparent() is not None:
            node.drop_tree()
    for selector in selectors:
        nodes=root.xpath(selector)
        if nodes:
            body=max(nodes,key=lambda e:len(e.text_content().strip()))
            if len(body.text_content().strip())>=60:break
    else:
        raise ValueError('未定位网页正文')
    return body,selector


def safe_link(raw,origin):
    try:
        url=urljoin(origin,raw.strip())
        part=urlsplit(url)
        if part.scheme not in ('http','https') or not part.hostname or part.username or part.password:
            return ''
        if re.search(r'(^|&)(token|access_token|auth|signature|password|key|x-amz-signature)=',part.query,re.I):
            return ''
        return quote(url,safe=";/?:@&=+$,#%[]!~*'-._")
    except ValueError:
        return ''


def web_blocks(body, origin):
    # Keep link labels, headings, lists, code and table rows. Do not embed remote images.
    split=set('p blockquote pre div section article ul ol li dl dt dd figure figcaption tr table h1 h2 h3 h4 h5 h6 main address hr center'.split())
    def raw(t):
        return re.sub(r'\s+',' ',t or '').replace('<','&lt;').replace('>','&gt;')
    def render(e):
        t=e.tag
        if not isinstance(t,str):return ''
        if t=='br':return '\n'
        if t=='img':return ''
        if t=='pre':
            val=clean(e.text_content())
            fence='~'*max(3,1+max((len(x) for x in re.findall('~+',val)),default=0))
            return '\n\n'+fence+'\n'+val+'\n'+fence+'\n\n'
        s=raw(e.text)+''.join(render(a)+raw(a.tail) for a in e)
        if not s.strip():return ' '
        if t=='a':
            label=s.strip()
            href=safe_link(e.get('href',''),origin) if e.get('href') else ''
            if href and '\n' not in label and label not in ['#','¶','↩']:
                return '['+label.replace('[',r'\[').replace(']',r'\]')+']('+href+')'
        if t in ('th','td'):return ' '+s.strip()+'  '
        if t=='li':s='- '+s.strip()
        if t in ('h1','h2','h3','h4','h5','h6'):s='#'*min(6,int(t[1])+1)+' '+s.strip()
        if t in split:return '\n\n'+s.strip()+'\n\n'
        return s
    return markdown_blocks(render(body))


def markdown_blocks(source):
    blocks=[];chunk=[];fence=None
    for line in source.splitlines()+['']:
        m=re.match(r'^\s*(\x60{3,}|~{3,})',line)
        if m:
            if not fence:fence=m[1]
            elif m[1].startswith(fence):fence=None
        if fence or line.strip():chunk.append(line)
        elif chunk:
            x=clean('\n'.join(chunk))
            if x and x not in {'|','•','¶','#','-','→'}:blocks.append(x)
            chunk=[]
    if chunk:blocks.append(clean('\n'.join(chunk)))
    return blocks


def body_text(s):
    text=re.sub(r'\[([^\]\n]*)\]\(https?://[^)\n]*\)',r'\1',s)
    return re.sub(r'(?m)^#{1,6} +','',text).replace('&lt;','<').replace('&gt;','>').strip()


def version_markdown(meta,blocks):
    header=['# '+meta['title'],'资料编号　'+meta['id']+'　｜　文档　'+meta['key'],
            '原始来源　'+meta['url'],'正文取自　'+meta['origin'],'保存日期　'+meta['date'],
            '原始文件 SHA-256　'+meta['sha256'],'查阅范围　'+meta['scope'],
            '定位使用 PDF 文件物理页序或本次保存的正文段号。文字识别、断行和表格顺序须回原件确认。','---']
    for loc,body,method in blocks:
        if loc.startswith('P'):
            header.append('## PDF 第 '+str(int(loc[1:]))+' 页'+(' · OCR 待核' if method=='ocr' else ''))
        header.append('<!-- '+meta['key']+'#'+loc+' -->\n'+body)
    return '\n\n'.join(header)+'\n'
