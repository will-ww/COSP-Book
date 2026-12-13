"""《开源通识读本》版面共用尺寸、字形、页眉、书签和交互区域。单位为 0.1 mm。"""
from pathlib import Path
import json,html,base64,re,subprocess,functools,csv,os,math
from lxml import etree as et
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[1]
art=R/'art'
D=json.loads((R.parent/'v3.0/data/baseline.json').read_text(encoding='utf8'))
parts=D['parts']; chapters=D['chapters']; terms=D['concepts']
refs=json.loads((R/'data/sources.json').read_text(encoding='utf8'))
S='Noto Serif CJK SC'; N='Noto Sans CJK SC'; L='Liberation Sans'; T='Liberation Serif'
jade='#173D33'; ink='#192E29'; mute='#48645A'; rust='#A23824'; light='#D3DFD8'; border='#9BAFA3'; paper='#FAF8F1'; wash='#EFF4F0'; sand='#F7F2E7'
c1='#425B97'; c2='#356F69'; c3='#906127'; hues=[c1,c2,c3]
colors=['#216246','#36548B','#006B72','#955312','#5D691F','#AA392B']
qs=['能拿到什么？','可以怎样用？','谁在一起做？','改动怎样被采纳？','怎样长久运转？','谁从中受益？']
cn='零一二三四五六七八九十'; romans='0 i ii iii iv v vi vii viii ix x xi xii xiii'.split()
def part(n):return parts[n-1]
def field(n):return next(p for p in parts if p['start']<=n<=p['end'])
def co(x):return colors[int(x['id'][:2])-1]
def dest(x):return 'gloss1' if int(x['id'][:2])<=3 else 'gloss2'
def find(n,k='main'):return sorted([x for x in terms if int(x[k].split('.')[0])==n],key=lambda x:x[k])
def toc(n):return 'full'+str((field(n)['n']+1)//2)
def csvs(p):return list(csv.reader((R/'data'/p).read_text(encoding='utf-8-sig').splitlines()))[1:]
def esc(t):return html.escape(str(t),quote=True)
@functools.lru_cache(None)
def font(f,b):
    file,idx=subprocess.check_output(['fc-match',f+(':style=Bold' if b else ''),'-f','%{file}|%{index}']).decode().split('|')
    v=TTFont(file,fontNumber=int(idx or '0'),lazy=True)
    up=v['head'].unitsPerEm
    metrics=v['hmtx'].metrics
    return {chr(k):metrics[z][0]/up for k,z in v.getBestCmap().items()}
def measure(t,s,f=N,b=False):
    widths=font(f,bool(b))
    return sum(widths.get(a,1) for a in str(t))*s
def lines(t,w,s,f=S,b=False,indent=0):
    res=[]
    for q in t.split('\n'):
        buf='';limit=w-indent
        for item in re.findall(r'[A-Za-z0-9]+(?:[.,+/:×—-][A-Za-z0-9]+)*[%％]?|.',q):
            if measure(buf+item,s,f,b)>limit and buf and item not in '。，、；：？！）》”〕）》」…' and buf[-1] not in '（“《〔「':
                res.append(buf.rstrip());buf=item.lstrip();limit=w
            else:buf+=item
        if buf:res.append(buf)
    return res
@functools.lru_cache(None)
def svgasset(path):
    root=et.parse(str(art/(path+'.svg'))).getroot()
    vb=root.get('viewBox').split()
    return float(vb[2]),float(vb[3]),' '.join(vb),''.join(et.tostring(t,encoding='unicode') for t in root if et.QName(t).localname not in ('title','desc'))
class Page:
    def __init__(self,key,title,head='',num='',other='开源通识读本',foot='全球视野下的中国开源之路',center='全书简目',link='short',box=0):
        self.key=key;self.title=title;self.links=[];self.objs=[];self.curr=0
        self.box(0,0,1980,2800,'#F9F8F2' if key=='cover' else '#FFFFFF')
        if head:
            self.txt(147,105,head,32,N,jade,1);self.txt(1832,105,other,32,N,jade,1,'end')
            self.txt(1832-measure(other,32,N,True)-40,105,'COSP',34,L,rust,1,'end')
            self.line(145,140,1835,140,border,3)
            self.line(145,2660,1835,2660,border,3)
            self.txt(145,2727,num,43,T if str(num).isascii() else N,jade,1)
            self.txt(1835,2724,foot,30,N,mute,0,'end')
            if center:
                self.txt(990,2724,center,31,N,c2,0,'middle')
                if link:self.tap(690,2665,600,103,link)
            self.tap(1350,35,490,99,'short')
            if box:self.tab(box)
    def draw(self,x):self.objs.append(x)
    def box(self,x,y,w,h,col,stroke=None,sw=2,r=0):
        self.draw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" rx="{r}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def line(self,x,y,x2,y2,col=light,sw=2): self.draw(f'<path d="M{x} {y} L{x2} {y2}" stroke="{col}" stroke-width="{sw}" fill="none"/>')
    def circle(self,x,y,r,col,stroke=None,sw=2):self.draw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def txt(self,x,y,t,s=40,f=N,col=ink,b=0,a='start',mx=0,spacing=0):
        if not t:return 0
        t=str(t);v=measure(t,s,f,b)+len(t)*spacing
        if mx and v>mx:
            if mx/v<.84:print('缩字',self.key,round(mx/v,2),t[:44])
            s=round(s*(mx-2)/v,2);v=measure(t,s,f,b)+len(t)*spacing
        if x+v*({'start':1,'end':0,'middle':.5}[a])>1870 and x<1840:print('越界',self.key,t[:32])
        self.draw(f'<text x="{x}" y="{y}" font-family="{f}" text-anchor="{a}" font-size="{s}" font-weight="{700 if b else 400}" letter-spacing="{spacing}" fill="{col}">{esc(t)}</text>')
        return v
    def p(self,x,y,t,w=1690,s=43,lh=71,f=S,col=ink,b=0,ind=0,cap=0):
        rows=lines(t,w,s,f,b,ind)
        if cap and len(rows)>cap:print('溢行',self.key,cap,len(rows),rows)
        for j,u in enumerate(rows):
            off=ind if j==0 else 0; self.txt(x+off,y+lh*j,u,s,f,col,b,mx=w-off)
        return y+lh*len(rows)
    def titleline(self,t,y=287,s=79,x=145,mx=1688): self.txt(x,y,t,s,S,jade,1,mx=mx)
    def h(self,y,t,s=51):
        self.txt(145,y,t,s,S,jade,1,mx=1684);self.line(145,y+33,1835,y+33,jade,3.4)
    def tab(self,n):
        y=177+(n-1)*355
        self.box(1913,y,67,162,jade)
        self.txt(1947,y+94,f'{n:02}',35,L,'white',1,'middle')
    def place(self,path,x,y,w,h=None,white=None):
        iw,ih,v,raw=svgasset(path);h=h or w*ih/iw
        if white:raw=raw.replace(white,'#FFFFFF')
        self.curr+=1
        for ref in set(re.findall(' id="([^"]+)"',raw)):
            new=f'k{self.curr}-'+ref
            raw=raw.replace('id="'+ref+'"','id="'+new+'"').replace('url(#'+ref+')','url(#'+new+')').replace('href="#'+ref+'"','href="#'+new+'"')
        self.draw(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{v}" preserveAspectRatio="xMidYMid meet">{raw}</svg>')
    def icon(self,x,id_,l,t,w,white=False):
        self.place('concepts/'+id_,l,t,w,w,co(x) if white else None)
    def pic(self,file,x,y,w,h):
        data=base64.b64encode((art/file).read_bytes()).decode()
        self.draw(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{data}"/>')
    def tap(self,x,y,w,h,where):self.links.append([round(x,2),round(y,2),round(w,2),round(h,2),where])
    def dot(self,i,x,y,r=26,col=None):
        self.circle(x,y,r,col or hues[i-1]);self.txt(x,y+.49*r,str(i),1.36*r,L,'white',1,'middle')
    def hero(self,i,t):
        self.place(f'parts/{i:02}',145,193,125,125)
        self.txt(312,238,f'第{cn[i]}篇　 /　{part(i)["title"]}',34,N,rust,1)
        self.txt(313,342,t,76,S,jade,1,mx=1523)
        self.tap(140,177,1680,187,'full'+str((i+1)//2))
    def write(self,d):
        d.mkdir(parents=True,exist_ok=True)
        start='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="198mm" height="280mm" viewBox="0 0 1980 2800" xml:lang="zh-CN">'
        src=start+'<title>'+esc(self.title)+'</title>\n'+'\n'.join(self.objs)+'</svg>'
        et.fromstring(src.encode())
        (d/(self.key+'.svg')).write_text(src,encoding='utf8')
def front(key,title,label,n,cl='全书简目',d='short'):
    return Page(key,title,label,romans[n],center=cl,link=d)
