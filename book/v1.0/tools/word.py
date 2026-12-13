"""将同目录上层的 index.html 转为保留正文、图表、注号及双向定位的 DOCX。
依赖 Python 3.10+ 与 python-docx、lxml、Pillow、PyMuPDF。SVG 缺少 PNG 时经由 PyMuPDF 渲染。
建议安装 Noto Serif CJK SC、Noto Sans CJK SC。默认写在源文件夹内的 build 目录。
用法 python tools/word.py [输出目录]。也可附加 --root 来指定含有 index.html 和 art 的源文件目录。
word.py 与网页共用同一个正文。书中文字、表格、数值、图注及链接均为文档原生对象。
地图使用 SVG 生成。数据条采用与 HTML 一致的比例，源数据变化后应重新生成书稿。
文中原版页码用于对照成书 PDF，页脚 Word 页码随增删文字重排。
"""
from pathlib import Path
from urllib.parse import unquote
import sys, re, tempfile, argparse, fitz
from zipfile import ZipFile
from lxml import etree as E, html as H
from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT as TA, WD_CELL_VERTICAL_ALIGNMENT as VA
from docx.enum.text import WD_ALIGN_PARAGRAPH as PA, WD_TAB_ALIGNMENT as TAB
from docx.enum.style import WD_STYLE_TYPE as ST
from docx.shared import Mm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

BASE=Path(__file__).resolve().parents[1]
if not (BASE/'index.html').exists(): BASE=BASE/'kit'
parser=argparse.ArgumentParser()
parser.add_argument('out',nargs='?')
parser.add_argument('--root',type=Path,default=BASE)
args=parser.parse_args()
ROOT=args.root.resolve()
OUT=Path(args.out) if args.out else ROOT/'build'
VERSION=re.search(r'v[0-9]+\.[0-9]+(?:[-.a-zA-Z0-9]+)?',(ROOT/'index.html').read_text('utf-8'))
VERSION=VERSION.group() if VERSION else 'v1.0'
NAME=f'开源通识读本_卷首与第一章_批注稿_{VERSION}.docx'
T='Noto Serif CJK SC'; S='Noto Sans CJK SC'
INK='192C26'; DARK='133E37'; G='25604D'; WARM='9F3A24'; DIM='546B63'
RULE='C1D1C8'; SOFT='EDF3EE'
WIDTH=172

def w(tagname,**props):
    nd=OxmlElement('w:'+tagname)
    for k,v in props.items(): nd.set(qn('w:'+k),str(v))
    return nd

def tag(z):
    return z.tag.rsplit('}',1)[-1] if isinstance(z.tag,str) else 'comment'

def classes(z):
    return set(z.get('class','').split())

def rgb(c):
    return RGBColor.from_string(c)

def rule(p,side='bottom',color=RULE):
    a=w('pBdr');a.append(w(side,val='single',sz=5,color=color,space=3));p._p.get_or_add_pPr().append(a)

def normalize(t):
    return re.sub(r'[\t\n\r ]+',' ',t or '')

class Book:
    def __init__(self,source,tmp):
        self.src=source;self.temp=tmp;self.doc=Document();self.ids={};self.need=[]
        self.page=0;self.ident='';self.order=0;self.anchors=set();self.table_num=0
        self.sect=s=self.doc.sections[0]
        s.page_width=Mm(210);s.page_height=Mm(297)
        s.left_margin=Mm(19);s.right_margin=Mm(210-WIDTH-19)
        s.top_margin=Mm(20.5);s.bottom_margin=Mm(19)
        s.header_distance=Mm(9.5);s.footer_distance=Mm(9.5)
        s.different_first_page_header_footer=True;self.meta=self.doc.core_properties
        self.meta.title='开源通识读本　卷首与第一章';self.meta.subject=f'全球视野下的中国开源之路　可批注稿 {VERSION}'
        self.meta.author='《开源通识读本》编写组';self.meta.comments=''
        self.styles();self.running()

    def styles(self):
        def style(name,size,lead,col=INK,font=T,bold=False,before=0,after=0,keep=False):
            st=self.doc.styles
            a=st[name] if name in st else st.add_style(name,ST.PARAGRAPH)
            if name!='Normal': a.base_style=st['Normal']
            a.font.name=font;a.font.size=Pt(size);a.font.bold=bold;a.font.italic=False;a.font.color.rgb=rgb(col)
            pr=a.element.get_or_add_rPr();rf=pr.rFonts
            for k in list(rf.attrib):
                if 'theme' in k.lower():del rf.attrib[k]
            for k in ['eastAsia','hAnsi','ascii','cs']:rf.set(qn('w:'+k),font)
            pr.append(w('lang',val='zh-CN',eastAsia='zh-CN'))
            pf=a.paragraph_format;pf.space_before=Pt(before);pf.space_after=Pt(after)
            pf.widow_control=True;pf.keep_together=keep;pf.keep_with_next=keep;pf.line_spacing=Pt(lead)
            pp=a.element.get_or_add_pPr();pp.append(w('snapToGrid',val=0))
            for b in pp.xpath('./w:pBdr'):pp.remove(b)
            return pf
        style('Normal',11.5,19.5,INK,T,False,0,5)
        style('Title',32,49,DARK,T,True,14,8,True)
        style('Heading 1',22,34,DARK,T,True,2,8,True)
        style('Heading 2',15,24,DARK,T,True,7,4,True)
        style('Heading 3',12.5,20,DARK,S,True,4,3,True)
        style('Heading 4',11,18,WARM,S,True,4,2,True)
        style('TextBody',11.5,19.5,INK,T,False,0,5).first_line_indent=Pt(23)
        style('GuideLine',9,14,DIM,S,False,0,0)
        style('ProofPage',9,14,WARM,S,True,10,3,True)
        style('Minor',9.5,15,DIM,S,False,1,3.5)
        style('ReadMe',12.5,21,DARK,T,False,2,6)
        style('PhotoCaption',9.5,15,DIM,S,False,1,5)
        style('Minihead',10.5,16,DARK,S,True,5,2,True)
        style('MapRead',9.5,15.6,INK,T)
        style('MapData',9.5,17.2,INK,S)
        style('BodyTable',10,15.5,INK,S)
        style('HeadTable',10,15.5,'FFFFFF',S,True)
        style('ChapterNumber',11,18,WARM,S,True,4,2,True)
        style('SideTitle',11.5,18.5,WARM,S,True,5,2,True)
        style('Side',10.5,17,INK,T,False,0,4)
        style('ContentsPart',12,19,DARK,S,True,6,2,True)
        style('ContentsChapter',11,17,DARK,S,True,4,2,True)
        style('ContentsItem',10,15.5,INK,S,False,0,1.5)
        style('Reference',9.5,13.5,INK,S,False,0,2.3)
        style('Bulleted',11,18,INK,T,False,1,4)
        style('EquationShow',12.5,22,DARK,S,True,3,5)

    def running(self):
        for area,foot in [(self.sect.header,False),(self.sect.footer,True)]:
            p=area.paragraphs[0];p.style='GuideLine';p.paragraph_format.tab_stops.add_tab_stop(Mm(WIDTH-.2),TAB.RIGHT)
            rule(p,'top' if foot else 'bottom')
            if foot:
                p.add_run(f'可批注稿　{VERSION}　　　文中页码对应 PDF 版\tWord 稿　')
                p._p.append(w('fldSimple',instr='PAGE'))
            else:
                r=p.add_run('COSP　　开源通识读本');r.bold=True;r.font.color.rgb=rgb(DARK)
                p.add_run('\t全球视野下的中国开源之路')

    def bname(self,k):
        if k not in self.ids:
            self.ids[k]='cosp_'+str(1+len(self.ids))+'_'+re.sub(r'[^A-Za-z0-9_]','_',k)[:24]
        return self.ids[k]

    def mark(self,p,key):
        if not key or key in self.anchors:return
        self.anchors.add(key);self.order+=1
        p._p.append(w('bookmarkStart',id=self.order,name=self.bname(key)))
        p._p.append(w('bookmarkEnd',id=self.order))

    def paragraph(self,sty='Normal',where=None,used=False):
        if where is None:p=self.doc.add_paragraph(style=sty)
        elif used:p=where.add_paragraph(style=sty)
        else:p=where.paragraphs[0];p.style=sty
        while self.need:self.mark(p,self.need.pop(0))
        return p

    def run(self,p,t,em=False,sup=False,url='',c='',italic=False):
        if not t:return
        r=p.add_run(t)
        if em:r.bold=True
        if italic:r.italic=True
        if not c and p.style.name!='HeadTable':
            if sup:c=WARM
            elif url:c=G
            elif em:c=DARK
        if c:r.font.color.rgb=rgb(c)
        if sup:r.font.superscript=True
        if url:
            a=w('hyperlink',history=1)
            if url.startswith('#'):a.set(qn('w:anchor'),self.bname(unquote(url[1:])))
            else:
                a.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
                if not sup:r.underline=True
            a.append(r._r);p._p.append(a)
        return r

    def fill(self,p,z,em=False,sup=False,url='',c='',italic=False):
        if isinstance(z,str):self.run(p,z,em,sup,url,c,italic);return
        name=tag(z);cls=classes(z);self.mark(p,z.get('id'))
        if name=='br':p.add_run().add_break();return
        if name in ('script','style','comment'):return
        if name=='a':url=z.get('href','')
        if name in ('strong','b'):em=True
        if name=='sup' or 'cite' in cls:sup=True
        if name=='em':italic=True
        if name=='img':self.image(z);return
        if z.text:self.run(p,normalize(z.text),em,sup,url,c,italic)
        for child in z:
            if self.ident=='p9' and name=='td' and tag(child)=='strong' and child is not z[0]:p.add_run().add_break()
            self.fill(p,child,em,sup,url,c,italic)
            if child.tail:
                if tag(child)=='b' and name in ('h1','h2','h3','h4','p','div') and child is z[0] and not child.tail[0].isspace():self.run(p,'　')
                self.run(p,normalize(child.tail),em,sup,url,c,italic)

    def par(self,z,sty='Normal',where=None,used=False):
        p=self.paragraph(sty,where,used);self.fill(p,z)
        return p

    def asset(self,z):
        f=ROOT/unquote(z.get('src','').split('?')[0])
        if f.suffix.lower()!='.svg':return f
        for pic in [f.with_suffix('.png'),ROOT/'art'/(f.stem+'.png')]:
            if pic.exists() and (not f.exists() or pic.stat().st_mtime>=f.stat().st_mtime):return pic
        out=self.temp/(f.stem+'.png')
        if not out.exists():
            with fitz.open(f) as doc:
                doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(out)
        return out

    def image(self,z,cover=False,caption=False,cell=None,size=None):
        f=self.asset(z)
        with Image.open(f) as im:ratio=im.width/im.height
        p=self.paragraph(where=cell);p.alignment=PA.CENTER;pf=p.paragraph_format
        pf.line_spacing=1.;pf.space_before=Pt(0 if cover else 3);pf.space_after=Pt(0 if cover else 2);pf.keep_with_next=caption
        wi=min(WIDTH-.8,ratio*(248 if cover else (73 if f.suffix.lower() in ('.jpg','.jpeg') else 82)))
        if 'cosp-openatom' in f.stem:wi=94
        if f.stem=='cosp-mark':wi=40
        if f.stem=='institutions':wi=124.43
        if size:wi=size
        sh=p.add_run().add_picture(str(f),width=Mm(wi));sh._inline.docPr.set('descr',z.get('alt',''))
        return p


    def table_setup(self,t,widths,border=True,hmargin=105,vmargin=75):
        t.alignment=TA.CENTER;t.autofit=False;pr=t._tbl.tblPr;mb=w('tblCellMar')
        for side,v in [('left',hmargin),('right',hmargin),('top',vmargin),('bottom',vmargin)]:
            mb.append(w(side,w=v,type='dxa'))
        lines=w('tblBorders')
        for side in ['top','left','bottom','right','insideH','insideV']:
            lines.append(w(side,val='single' if border and side in ('top','bottom','insideH') else 'nil',color=RULE,sz=5))
        pr.append(lines);pr.append(mb)
        for j,wi in enumerate(widths):t.columns[j].width=Mm(wi)
        for row in t.rows:
            if border:row._tr.get_or_add_trPr().append(w('cantSplit'))
            for j,cell in enumerate(row.cells):
                cell.width=Mm(widths[j]);cell.vertical_alignment=VA.CENTER if border else VA.TOP

    def table(self,z):
        self.table_num+=1
        cap=z.find('caption')
        if cap is not None:self.par(cap,'Minihead')
        rows=z.xpath('./thead/tr | ./tbody/tr | ./tfoot/tr | ./tr')
        count=max(sum(int(k.get('colspan',1)) for k in r) for r in rows)
        widths=[]
        for col in z.xpath('./colgroup/col'):
            match=re.search(r'width\s*:\s*([\d.]+)%',col.get('style',''))
            if match:widths.append(float(match[1]))
        if len(widths)!=count:
            widths={2:[29,71],3:[24,38,38],4:[25,25,25,25],5:[24,19,19,19,19]}.get(count,[1]*count)
        ws={'p5':[16,44,40],'p9':[16,27,28,29]}.get(self.ident)
        if ws and len(ws)==count:widths=ws
        widths=[(WIDTH-.3)*x/sum(widths) for x in widths]
        t=self.doc.add_table(rows=len(rows),cols=count)
        self.table_setup(t,widths,vmargin=100 if self.ident in ['p5','p7','p9'] else 75)
        numbers=set()
        for j in range(count):
            data=[normalize(r[j].text_content()).strip() for r in rows[1:] if len(r)>j]
            if data and all(re.fullmatch(r'[+\-−–,\d.×%％\s]+',d) for d in data):numbers.add(j)
        for i,rr in enumerate(rows):
            hdr=tag(rr.getparent())=='thead' or all(tag(k)=='th' for k in rr)
            if hdr:t.rows[i]._tr.get_or_add_trPr().append(w('tblHeader'))
            j=0
            for zc in rr:
                if tag(zc) not in ('td','th'):continue
                ce=t.cell(i,j);span=int(zc.get('colspan',1))
                if span>1:ce=ce.merge(t.cell(i,j+span-1))
                if hdr or i%2==0:ce._tc.get_or_add_tcPr().append(w('shd',val='clear',fill=DARK if hdr else SOFT))
                q=self.par(zc,'HeadTable' if hdr else 'BodyTable',ce)
                if self.ident=='p9' and not hdr:q.paragraph_format.line_spacing=Pt(16)
                if j in numbers:q.alignment=PA.RIGHT
                if hdr:q.paragraph_format.keep_with_next=True
                j+=span

    def contents(self,z):
        widths=[86.5,85.3]
        t=self.doc.add_table(rows=1,cols=2)
        self.table_setup(t,widths,False,130,40)
        for j,grp in enumerate(z):
            ce=t.cell(0,j);used=False
            for item in grp.xpath('./div[@class="tocpart"] | ./div[@class="tocitem"]/h3 | ./div[@class="tocitem"]/div | ./p'):
                if 'tocpart' in classes(item):p=self.par(item,'ContentsPart',ce,used)
                elif tag(item)=='h3':p=self.par(item,'ContentsChapter',ce,used)
                elif tag(item)=='p':p=self.par(item,'ContentsItem',ce,used)
                else:
                    p=self.paragraph('ContentsItem',ce,used)
                    self.tocrow(p,item,widths[j]-5)
                used=True
                if 'ft' in classes(item):
                    p.paragraph_format.left_indent=Mm(4)
                    for r in p.runs:r.font.color.rgb=rgb(DIM);r.font.size=Pt(9.5)
                if self.ident=='contents':
                    p.paragraph_format.space_after=Pt(5)
                    if p.style.name=='ContentsItem':p.paragraph_format.line_spacing=Pt(17)
                elif self.ident=='contents2':
                    p.paragraph_format.space_after=Pt(4)
                    if p.style.name=='ContentsItem':p.paragraph_format.line_spacing=Pt(16.5)

    def tocrow(self,p,z,width=WIDTH-.5):
        p.paragraph_format.tab_stops.add_tab_stop(Mm(width),TAB.RIGHT)
        if z[0].find('i') is not None:
            self.run(p,z[0][0].text_content()+'　',True,c=G)
            self.run(p,z[0][0].tail)
        else:self.fill(p,z[0])
        if z[1].text_content():
            self.run(p,'\t'); self.fill(p,z[1])

    def short(self,z):
        p=self.par(z[0][0].text_content()+'　'+z[0][1].text_content(),'ContentsPart')
        rule(p,'bottom')
        p.paragraph_format.space_after=Pt(5)
        for item in z[1]:
            p=self.paragraph('ContentsItem');p.paragraph_format.left_indent=Mm(5)
            p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=Pt(18)
            self.tocrow(p,item)

    def opener(self,z):
        t=self.doc.add_table(rows=1,cols=2)
        self.table_setup(t,[43.8,127.9],False,100,50)
        for c in t.rows[0].cells:c.vertical_alignment=VA.CENTER
        photo=self.image(z[0],cell=t.cell(0,0),size=36)
        shape=self.doc.inline_shapes[-1]
        shape.height=Mm(36*49/46)
        b=photo._p.xpath('.//pic:blipFill')[0]
        crop=OxmlElement('a:srcRect');crop.set('t','8245');crop.set('b','11863');b.insert(1,crop)
        for j,item in enumerate(z[1]):
            self.par(item,['ChapterNumber','Heading 1','ReadMe'][j],t.cell(0,1),j!=0)

    def pictext(self,fig,nodes,wi=73):
        t=self.doc.add_table(rows=1,cols=2)
        self.table_setup(t,[wi,WIDTH-.3-wi],False,95,45)
        self.image(fig.find('img'),cell=t.cell(0,0),size=wi-4.5,caption=True)
        self.par(fig.find('figcaption'),'PhotoCaption',t.cell(0,0),True)
        for i,n in enumerate(nodes):self.par(n,'TextBody',t.cell(0,1),i!=0)

    def chart(self,z):
        rows=list(z)
        a,b=[float(re.search(r'[\d.]+',line.find('span').get('style'))[0]) for line in rows]
        t=self.doc.add_table(rows=3,cols=5);self.table_setup(t,[32,a,b-a,100-b,39.6],False,40,0)
        for i,line in enumerate(rows):
            row=i*2
            left,right=t.cell(row,0),t.cell(row,4)
            self.par(line[0],'BodyTable',left)
            self.par(line[-1].text_content(),'BodyTable',right).alignment=PA.RIGHT
            for j in range(1,4):
                ce=t.cell(row,j)
                ce._tc.get_or_add_tcPr().append(w('shd',val='clear',fill=(DARK if i else '679583') if j<=i+1 else SOFT))
                ce.paragraphs[0].style='BodyTable'
        for cell in t.rows[1].cells:
            p=cell.paragraphs[0];p.paragraph_format.line_spacing=Pt(4);p.paragraph_format.space_after=Pt(0)

    def bar(self,p,width,height,tone):
        """图条的宽度以与源图相同的线性比例设置。图注、单位和数值保留为可编辑文字。"""
        from io import BytesIO
        pic=BytesIO()
        Image.new('RGB',(12,12),'#'+tone).save(pic,format='PNG')
        sh=p.add_run().add_picture(pic,width=Mm(width),height=Pt(height))
        sh._inline.docPr.set('descr','')
    def mapline(self,z):
        p=self.paragraph('Minor')
        p.paragraph_format.tab_stops.add_tab_stop(Mm(WIDTH-1),TAB.RIGHT)
        self.fill(p,z[0]);self.run(p,'\t');self.fill(p,z[1]);rule(p)
        p.paragraph_format.space_after=Pt(7)
    def mapblock(self,z):
        tone=re.search(r'#[0-9a-fA-F]{6}',z.get('style'))[0][1:].upper()
        label=z.find('div')
        p=self.paragraph('Minihead')
        pf=p.paragraph_format; pf.tab_stops.add_tab_stop(Mm(48));pf.tab_stops.add_tab_stop(Mm(WIDTH-1),TAB.RIGHT)
        pf.space_before=Pt(3.5);pf.space_after=Pt(3)
        self.run(p,label[0].text_content()+'　'+label[1].text_content(),True,c=tone)
        self.run(p,'\t'+label[2].text_content(),True,c=DARK)
        r=self.run(p,'\t'+label[3].text_content(),c=DIM); r.bold=False;r.font.size=Pt(9)
        pane=z[1];rows=pane[1].xpath('./div')
        t=self.doc.add_table(rows=len(rows),cols=5);self.table_setup(t,[56.8,11,28.7,14.8,60.5],False,38,0)
        # 合并地图、解说所占的五行，数据和国名单独保留。
        for j in (0,4):
            c=t.cell(0,j).merge(t.cell(len(rows)-1,j))
            c.vertical_alignment=VA.CENTER
            if j==0:self.image(pane[0],cell=c,size=52.4)
            else:
                q=self.par(pane[2],'MapRead',c)
                q.paragraph_format.left_indent=Pt(5)
                for r in q.runs:
                    if r.bold:r.font.color.rgb=rgb(tone)
        for i,r in enumerate(rows):
            t.rows[i]._tr.get_or_add_trPr().append(w('cantSplit'))
            for j in (1,2,3):
                ce=t.cell(i,j);ce.vertical_alignment=VA.CENTER
                q=self.paragraph('MapData',ce)
                if j==2:
                    percent=float(re.search(r'([\d.]+)\s*%',r[1][0].get('style'))[1])/100
                    self.bar(q,25.9*percent,7.5,tone)
                else:
                    self.run(q,r[0 if j==1 else -1].text_content(),i==1,c=tone if i==1 else INK)
                    q.alignment=PA.RIGHT if j==3 else PA.CENTER
    def pairtable(self,z):
        n=len(z);assert n%3==0
        t=self.doc.add_table(rows=n//3,cols=3)
        self.table_setup(t,[29,71.4,71.4],True,95,58)
        for i,r in enumerate(t.rows):
            for j,c in enumerate(r.cells):
                node=z[i*3+j]
                if not i:
                    p=self.par(node,'HeadTable',c);c._tc.get_or_add_tcPr().append(w('shd',val='clear',fill=DARK))
                    p.paragraph_format.keep_with_next=True
                elif not j:
                    p=self.par(node,'BodyTable',c)
                else:
                    tne=G if j==1 else WARM
                    p=self.paragraph('BodyTable',c)
                    p.paragraph_format.tab_stops.add_tab_stop(Mm(66),TAB.RIGHT)
                    percent=float(re.search(r'([\d.]+)\s*%',node[0].get('style'))[1])/100
                    self.bar(p,51*percent,8.5,tne)
                    self.run(p,'\t'+node[1].text_content(),True,c=tne)
    def learnchart(self,z):
        for child in z:
            if 'numtitle' in classes(child):
                p=self.paragraph('SideTitle')
                p.paragraph_format.space_before=Pt(9);rule(p,'top',G)
                self.run(p,child[0].text_content(),True,c=WARM)
                self.run(p,'　'+child[1].text_content(),True,c=DARK)
            elif 'pairtable' in classes(child):self.pairtable(child)
            else:self.visit(child,True)

    def visit(self,z,sidebar=False):
        name=tag(z);cls=classes(z)
        if name in ('script','style','comment','link'):return
        if z.get('id'):self.need.append(z.get('id'))
        if 'goals' in cls and z.xpath('./div/p/strong'):
            self.visit(z[0],True)
            for g in z.xpath('./div/p'):
                p=self.paragraph('Side')
                pf=p.paragraph_format;pf.left_indent=Mm(4.5);pf.line_spacing=Pt(19);pf.space_after=Pt(5)
                for v in (12,44,65):pf.tab_stops.add_tab_stop(Mm(v),TAB.LEFT)
                self.run(p,g[0].text_content(),True,c=WARM);self.run(p,'\t')
                lbl=g[1].text_content().strip().split('　',1)
                self.run(p,'\t'.join(lbl),True,c=DARK);self.run(p,'\t'+g[1].tail.strip())
            return
        if 'aleg' in cls:self.mapline(z);return
        if 'aplate' in cls:self.mapblock(z);return
        if 'learnchart' in cls:self.learnchart(z);return
        if 'tocgrid' in cls:self.contents(z);return
        if 'bib' in cls:
            entries=z.xpath('./div[@class="grid"]/div')
            t=self.doc.add_table(rows=1,cols=len(entries))
            self.table_setup(t,[(WIDTH-.3)/len(entries)]*len(entries),False,75,25)
            for j,grp in enumerate(entries):
                ce=t.cell(0,j)
                for i,item in enumerate(grp):
                    p=self.paragraph('Reference',ce,i>0)
                    self.mark(p,item.get('id'))
                    pf=p.paragraph_format
                    pf.first_line_indent=Pt(-22.5);pf.left_indent=Pt(22.5);pf.tab_stops.add_tab_stop(Pt(22.5))
                    self.run(p,item[0].text_content(),True,c=G);self.run(p,'\t')
                    tail=item[0].tail
                    if item.get('id')=='r12' and tail: tail=tail.replace('第 xv','\n第 xv')
                    self.run(p,tail)
                    if item.get('id') in ('r1','r10','r12','r15','r17','r23','r26','r27'):p.add_run().add_break()
                    for a in list(item)[1:]:
                        if a is not item[1]:self.run(p,'　')
                        self.fill(p,a)
                        if a.tail:self.run(p,a.tail)
            return
        if 'short' in cls:self.short(z);return
        if 'tocrow' in cls:
            p=self.paragraph('ContentsItem')
            p.paragraph_format.line_spacing=Pt(18)
            self.tocrow(p,z);return
        if 'opener' in cls:self.opener(z);return
        if 'plot' in cls:self.chart(z);return
        if 'path' in cls:
            p=self.paragraph('ContentsItem');p.paragraph_format.tab_stops.add_tab_stop(Mm(63),TAB.LEFT)
            self.fill(p,z[0]);self.run(p,'\t');self.fill(p,z[1])
            p.paragraph_format.space_after=Pt(6);rule(p);return
        if self.ident=='p2' and name=='main' and z.find('figure') is not None:
            k=list(z).index(z.find('figure'))
            self.visit(z[0]);self.pictext(z[k],list(z)[1:k],73)
            for item in list(z)[k+1:]:self.visit(item)
            return
        if self.ident=='p3' and z.find('figure') is not None and (name=='main' or 'case' in cls):
            k=list(z).index(z.find('figure'));end=k+1
            while end<len(z) and tag(z[end])=='p' and end<=k+2:end+=1
            for item in list(z)[:k]:self.visit(item)
            self.pictext(z[k],list(z)[k+1:end],77 if name=='main' else 82)
            for item in list(z)[end:]:self.visit(item)
            return
        if name=='img':self.image(z);return
        if name=='figure':
            for item in z:
                if tag(item)=='img':self.image(item,caption=bool(z.xpath('./figcaption')))
                else:self.visit(item,sidebar)
            return
        if name=='table':self.table(z);return
        if name=='aside' or 'case' in cls:sidebar=True
        if name in ('main','aside','section','article','ol','ul','div','blockquote','dl') and any(
            tag(k) in ('div','h1','h2','h3','h4','p','figure','ul','ol','li','img','aside','table','section','article','dt','dd','blockquote','figcaption') for k in z):
            if (z.text or '').strip():self.par(z.text.strip(),'Side' if sidebar else 'Normal')
            for child in z:
                self.visit(child,sidebar)
                if (child.tail or '').strip():self.par(child.tail.strip(),'Side' if sidebar else 'Normal')
            return
        if not z.text_content().strip():return
        sty={'h1':'Heading 1','h2':'Heading 2','h3':'Heading 3','h4':'Heading 4',
             'h5':'Minihead','figcaption':'PhotoCaption','dt':'Minihead','li':'Bulleted','small':'Minor'}.get(name,'TextBody' if name=='p' else 'Normal')
        if cls & {'caption','credit','note','small','source','tiny','line','fine'}:sty='Minor'
        if cls & {'deck','intro','lead'}:sty='ReadMe'
        if cls & {'ref','refrow','bib'}:sty='Reference'
        if cls & {'equation','eq','math'}:sty='EquationShow'
        if cls & {'kicker','eyebrow','label','labeltitle','tag','fhead','figtitle','tabtitle'}:sty='Minihead'
        if 'no' in cls:sty='Normal'
        if 'tocpart' in cls:sty='ContentsPart'
        if 'band' in cls:sty='SideTitle'
        if 'tblcap' in cls:sty='Minihead'
        if 'src' in cls:sty='Minor'
        if 'key' in cls:sty='ReadMe'
        if self.ident=='title' and name=='h1':sty='Title'
        if self.ident=='title' and name=='h2':sty='Heading 2'
        if self.ident=='short' and name=='p':sty='ContentsItem'
        if self.ident.startswith('p') and re.fullmatch('p[0-9]+',self.ident):
            if sty=='Heading 1':sty='Heading 2'
            elif sty=='Heading 2':sty='Heading 3'
        if sidebar and sty!='Minor':sty='SideTitle' if sty.startswith('Heading') or sty in ('Minihead','SideTitle') else 'Side'
        p=self.par(z,sty);pf=p.paragraph_format
        if self.ident=='title' and sty=='Title':
            p._p.get_or_add_pPr().append(w('outlineLvl',val=0))
        if self.ident in ('p1','p4','p5','p6','p7','p8','p9','p10') and name=='h2' and sty=='Heading 3':
            for r in p.runs:r.font.size=Pt(13.5)
        if self.ident=='short' and 'tocpart' in cls:
            rule(p);pf.space_after=Pt(5)
        if 'sig' in cls:p.alignment=PA.RIGHT
        if 'src' in cls:pf.space_before=Pt(4)
        if 'band' in cls:rule(p,'top',G);pf.space_before=Pt(8)
        if self.ident=='title':
            if name in ['h1'] or cls & {'key','tag'}:p.alignment=PA.CENTER
            if 'tag' in cls:
                pf.space_before=Pt(0)
                for r in p.runs:
                    r.font.name='Liberation Sans'
                    rf=r._r.get_or_add_rPr().rFonts
                    rf.set(qn('w:eastAsia'),'Liberation Sans');rf.set(qn('w:hint'),'default')
            if 'key' in cls:pf.space_after=Pt(25)
            if name=='h2':pf.space_before=Pt(70)
            if 'no' in cls:
                p.style='Minor'
                if 'edition' in classes(z.getparent()) and z is z.getparent()[0]:
                    pf.space_before=Pt(58);rule(p,'top')
        if self.ident=='part':
            if sty in ('Normal','TextBody'):pf.line_spacing=Pt(19.2);pf.space_after=Pt(4.5)
            if 'src' in cls:
                pf.line_spacing=Pt(13.8)
                for r in p.runs:r.font.size=Pt(9)
        if self.ident in ['pref','guide'] and sty=='TextBody':
            pf.line_spacing=Pt(22.5);pf.space_after=Pt(8)
        if sty=='TextBody' and self.ident in ('p1','p2','p4','p5','p6','p7','p8','p9','p10'):
            pf.line_spacing=Pt(21.8);pf.space_after=Pt(7)
        if sty=='TextBody' and self.ident in ('p6','p7','p8','p9','p10'):
            pf.line_spacing=Pt(21.9);pf.space_after=Pt(8)
        if sty=='TextBody' and self.ident=='p2':
            pf.line_spacing=Pt(21);pf.space_after=Pt(6.5)
        if sty=='TextBody' and self.ident=='p4':
            pf.line_spacing=Pt(22.4);pf.space_after=Pt(8.5)
        if sty=='Side' and self.ident in ('p1','p4','p6','p9','p10'):
            pf.line_spacing=Pt(19);pf.space_after=Pt(6)
        if sty=='Side' and self.ident in ('p6','p9'):
            pf.line_spacing=Pt(20);pf.space_after=Pt(7)
            for r in p.runs:r.font.size=Pt(11)
        if self.ident=='p3' and sty=='TextBody':pf.line_spacing=Pt(21.5)
        if sty=='SideTitle' and 'band' not in cls:rule(p,'top',RULE);pf.space_before=Pt(8)
        if self.ident=='p1' and sty=='Side':pf.space_after=Pt(5)
        if self.ident=='p1' and sty=='ReadMe':pf.space_after=Pt(4)
        if self.ident=='title' and sty=='TextBody':pf.line_spacing=Pt(22.5);pf.space_after=Pt(9)
        if sty=='TextBody' and self.ident in ('p1','p3','p10'):
            for r in p.runs:r.font.size=Pt(12)
        if sty in ('Normal','TextBody') and self.ident in ('p11','p12','p13'):
            pf.line_spacing=Pt(21.5);pf.space_after=Pt(6.5)
        if sty=='Side' and self.ident in ('p11','p12','p13'):
            pf.line_spacing=Pt(18.5);pf.space_after=Pt(4.5)
        if self.ident=='p11' and sty=='Side':
            for r in p.runs:
                r.font.size=Pt(11)
        if sty=='TextBody' and self.ident in ('p8','p10'):
            pf.line_spacing=Pt(19.5);pf.space_after=Pt(4)
        if sty=='TextBody' and self.ident=='p1':
            pf.line_spacing=Pt(20.2);pf.space_after=Pt(5.5)
        if sty=='Side' and self.ident=='p10':
            pf.line_spacing=Pt(17);pf.space_after=Pt(4)
        if self.ident=='p16' and sty in ('Side','Minor'):
            pf.line_spacing=Pt(14);pf.space_after=Pt(3)
            for r in p.runs:r.font.size=Pt(9.5)
        if sty=='TextBody' and self.ident=='p2':pf.line_spacing=Pt(21.5);pf.space_after=Pt(6.5)
        if sty=='TextBody' and self.ident=='p9':pf.line_spacing=Pt(20.6);pf.space_after=Pt(5)
        if self.ident=='guide' and sty=='ReadMe':pf.right_indent=Mm(5)
        if self.ident=='p8' and sty=='TextBody':pf.line_spacing=Pt(21);pf.space_after=Pt(6)
        if self.ident=='p10' and sty=='TextBody':pf.line_spacing=Pt(20.3);pf.space_after=Pt(5.8)
        if self.ident=='p14' and sty in ('Normal','TextBody'):pf.line_spacing=Pt(21.7);pf.space_after=Pt(8)
        if self.ident=='p14' and sty=='Side':pf.line_spacing=Pt(19.5);pf.space_after=Pt(6)
        # 引文末尾的注号随文，避免注号单独占一行。
        if name=='p' and ((self.ident=='p10' and z.xpath('./sup/a[@href="#r16"]')) or
                          (self.ident=='p13' and z.xpath('./sup/a[@href="#r26"]')) or
                          (self.ident in ('p8','p11') and z.xpath('./sup/a[@href="#r25"]'))):
            for r in p.runs:
                if self.ident=='p13':
                    pf.right_indent=Mm(10)
                elif not r.font.superscript:r._r.get_or_add_rPr().append(w('spacing',val=(6 if self.ident=='p8' else -7)))
        if self.ident=='p13' and sty=='TextBody':
            pf.line_spacing=Pt(20.8);pf.space_after=Pt(5)
        if 'math' in cls:
            p.style='EquationShow';p.alignment=PA.CENTER;pf.line_spacing=Pt(20)
        if 'goals' in cls:rule(p,'top')
        if sidebar:pf.left_indent=Mm(4.5);pf.right_indent=Mm(4.5)
        s=z.text_content()
        if self.ident=='p14' and '8,219' in s:pf.right_indent=Mm(18)
        if self.ident=='p8' and '表 1-2' in s:pf.right_indent=Mm(10)
        if self.ident=='p6' and '组间可能重合' in s:pf.right_indent=Mm(24)
        if self.ident=='p10' and '不重复原则' in s:pf.right_indent=Mm(26)
        if self.ident=='p15' and '14 万余套' in s:pf.right_indent=Mm(11)
        if self.ident=='guide' and '城市行动计划' in s:pf.right_indent=Mm(12)
        if self.ident=='p12' and '多份解法' in s:pf.right_indent=Mm(23)
        if self.ident=='guide' and sty=='Side':pf.right_indent=Mm(26)
        if self.ident=='title' and '资料核对至' in s:pf.right_indent=Mm(26)
        if self.ident=='contents' and '本册从' in s:pf.right_indent=Mm(20)
        if self.ident=='p10' and '两份材料' in s:pf.right_indent=Mm(13)
        if self.ident=='p1' and '商业产品' in s:pf.right_indent=Mm(7)
        if self.ident=='p5' and sty=='TextBody' and ('上例中' in s or '许可证允许' in s):pf.right_indent=Mm(8)
        if self.ident=='p5' and sty=='Side' and '少走这段弯路' in s:pf.right_indent=Mm(13)
        if self.ident=='p9' and '最后看' in s:pf.right_indent=Mm(10)
        if sty=='EquationShow':p.alignment=PA.CENTER
        if sty in ('PhotoCaption','Reference'):pf.keep_together=True
        if sty=='Bulleted':pf.left_indent=Mm(6);pf.first_line_indent=Mm(-6)

    def render(self):
        pages=self.src.xpath('//section[not(ancestor::section)]')
        for self.page,sec in enumerate(pages,1):
            self.ident=sec.get('id','')
            if self.ident:self.need.append(self.ident)
            self.table_num=0
            if self.ident=='cover' or 'cover' in classes(sec):
                self.image(sec.xpath('.//img')[0],cover=True);continue
            start=re.fullmatch(r'p(\d+)',self.ident)
            folio='正文　第 '+start[1]+' 页' if start else '卷首　'+sec.find('footer').find('b').text_content()
            p=self.par('原版　'+folio,'ProofPage')
            p.paragraph_format.page_break_before=True
            p.paragraph_format.space_before=Pt(0)
            m=sec.xpath('./main')[0]
            self.visit(m)
            # 三页及以后允许图文并排，逐页核对汉字、数字及标点字频，不要求排版空白一致。
            from collections import Counter
            words=''.join(n.text or '' for n in self.doc.element.body.iter(qn('w:t')))
            if hasattr(self,'last_content'):
                now=words[len(self.last_content):]
            else:now=words
            self.last_content=words
            def chars(s): return Counter(re.sub(r'\s+','',s))
            expected=chars('原版'+folio+m.text_content());observed=chars(now)
            if observed!=expected:raise ValueError(('版面文字核对',self.ident,'缺',expected-observed,'增',observed-expected))
        missing=set(self.ids)-self.anchors
        if missing:raise ValueError(('需核对内链定位',sorted(missing)))

    def save(self,out):
        self.doc.save(out)
        with ZipFile(out) as z:
            tree=E.fromstring(z.read('word/document.xml'))
            ns={'w':qn('w:document')[1:].split('}')[0]}
            links=tree.xpath('//w:hyperlink',namespaces=ns)
            anchors=tree.xpath('//w:bookmarkStart',namespaces=ns)
            keyed={self.bname(k):k for k in self.anchors}
            from collections import Counter
            html_links=Counter((a.get('href'),a.text_content().strip()) for a in self.src.xpath('//main//a'))
            actual=Counter()
            for link in links:
                name=link.get(qn('w:anchor'))
                target='#'+keyed[name] if name else self.doc.part.rels[link.get(qn('r:id'))].target_ref
                actual[(target,''.join(link.xpath('.//w:t/text()',namespaces=ns)).strip())]+=1
            if actual!=html_links:raise ValueError(('链接对照',html_links-actual,actual-html_links))
            print('内嵌图形（含数据条）',len(self.doc.inline_shapes),'表格（含编排表）',len(self.doc.tables),
                  '链接',len(links),'其中外链',len([k for k in links if k.get(qn('r:id'))]),'书签',len(anchors))
            print(out)

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        b=Book(H.fromstring((ROOT/'index.html').read_text(encoding='utf-8')),Path(work))
        b.render();b.save(OUT/NAME)

