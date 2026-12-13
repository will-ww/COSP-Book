"""校正 PDF 字符映射，组装离线读本并适配中文字体。"""
import unicodedata
from types import SimpleNamespace
from folio import *
def correct_map(d):
    # 一些系统字体把汉字与字典部首共用一个字形。仅在复制、搜索时还原正文用字。
    special={'⺟':'母','⻬':'齐','⻅':'见','⻆':'角','⻓':'长','⻔':'门','⻚':'页','⻛':'风','―':'—'}
    def replace(m):
        c=chr(int(m[1],16))
        v=special.get(c,unicodedata.normalize('NFKC',c) if 0x2F00<=ord(c)<=0x2FD5 else c)
        return ('<%04X>'%ord(v)).encode()
    refs=set()
    for page in d:
        for x in page.get_fonts(full=True):
            k,ref=d.xref_get_key(x[0],'ToUnicode')
            if k=='xref':refs.add(int(ref.split()[0]))
    for r in refs:
        src=d.xref_stream(r)
        lines=src.splitlines(keepends=True)
        dst=b''.join(re.sub(rb'<([0-9A-Fa-f]{4})>(?=\s*$)',replace,t) if t.startswith(b'<') and b'> <' in t else t for t in lines)
        if dst!=src:d.update_stream(r,dst)

def getpages(loc):
    return [SimpleNamespace(**item) for item in json.loads((loc/'menu.json').read_text(encoding='utf8'))]
def together():
    loc=R/'pages'
    main=getpages(loc/'reader')
    blocks=getpages(loc/'brand')[-20:]
    group=main[:14]
    for i,pt in enumerate(parts):
        group.append(main[14+i])
        group.extend(blocks[pt['start']-1:pt['end']])
    group.extend(main[-2:])
    for p in group:
        k=p.key
        def direct(n):return 'ch%02d'%n
        if k.startswith('ch'):
            for a in p.links:
                if a[-1]=='vis8':a[-1]='short'
            pt=field(int(k[2:]))
            p.links.append([145,177,198,223,'part'+str(pt['n'])])
        elif k=='questions':
            for a,t in zip([a for a in p.links if a[-1].startswith('full')],[int(t.split('.')[0]) for g in D['guide'] for t in g['sections']]):
                a[-1]=direct(t)
        elif k.startswith('full'):
            first=2*int(k[-1])-1
            ns=iter(range(part(first)['start'],part(first+1)['end']+1))
            for a in p.links:
                if a[3]==80:a[-1]=direct(next(ns))
        elif k.startswith('part'):
            i=int(k[-1]);n=part(i)['start']
            for a in p.links:
                if a[1]==2529:a[-1]=direct(n);n+=1
        elif k=='matrix':
            for a in p.links:
                if a[-1].startswith('full'):
                    if a[0]<706:n=int(terms[round((a[1]-585)/52)]['main'].split('.')[0])
                    else:n=round((a[0]-707)/56.4)+1
                    a[-1]=direct(n)
        elif k.startswith('gloss'):
            entries=terms[:18] if k=='gloss1' else terms[18:]
            for a,t in zip([a for a in p.links if a[-1].startswith('full')],[e[z] for e in entries for z in ['main','use']]):
                a[-1]=direct(int(t.split('.')[0]))
        elif k=='use':
            for a in p.links:
                if a[-1]=='full3':a[-1]='ch19'
    return group


def adapt(s):
    def swap(m):
        txt=m[0]
        args=dict(re.findall(r'([-a-z]+)="([^"]*)"',txt))
        family=args.get('font-family')
        if family not in [S,N,L,T]:return txt
        fallbacks={S:'Source Han Serif SC, Songti SC, SimSun, serif', N:'Source Han Sans SC, PingFang SC, Microsoft YaHei, sans-serif',L:'Arial, sans-serif',T:'Times New Roman, serif'}
        txt=txt.replace('font-family="'+family+'"','font-family="'+family+', '+fallbacks[family]+'"')
        if 'letter-spacing' in args and args['letter-spacing']=='0' and 'textLength' not in txt:
            value=html.unescape(txt.split('>')[1].split('<')[0])
            if len(value)>3:
                width=measure(value,float(args['font-size']),family,args.get('font-weight')=='700')
                txt=txt.replace('<text ',f'<text lengthAdjust="spacingAndGlyphs" textLength="{width:.2f}" ',1)
        return txt
    return re.sub(r'<text [^>]*>[^<]*</text>',swap,s)
