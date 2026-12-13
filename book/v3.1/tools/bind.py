"""将已完成的各章正文接在指定章首页之后，按新的物理页序重建导航。"""
from pathlib import Path
import fitz,edition
from folio import R,field
OUT=R/'output'
def bind():
    a=fitz.open(OUT/'COSP_开源通识读本_卷首与六篇导读_v3.1.pdf')
    b=fitz.open(OUT/'COSP_大榕书_视觉规范与20章首页母版_v3.1.pdf')
    d=fitz.open()
    ordered=edition.together()
    offsets={};more=[];books=[];chapcount=0
    for p in ordered:
        key=p.key;offsets[key]=len(d)
        ischap=key.startswith('ch')
        src,i=(b,7+int(key[2:])) if ischap else (a,next(i for i,q in enumerate(edition.getpages(R/'pages/reader')) if q.key==key))
        d.insert_pdf(src,from_page=i,to_page=i,links=False,annots=False,final=0)
        books.append([2 if ischap else 1,p.title,len(d)])
        body=R/'body'/(key+'.pdf')
        if ischap and body.is_file():
            with fitz.open(body) as c:
                assert not c.needs_pass and len(c)>0,body.name
                start=len(d);d.insert_pdf(c)
                more.append((key,start,len(c)))
                chapcount+=1
                for level,t,j in c.get_toc():
                    if 1<=j<=len(c):books.append([level+2,t,start+j])
                print('接入正文',key,len(c))
    for p in ordered:
        page=d[offsets[p.key]]
        for x,y,w,h,target in p.links:
            rr=fitz.Rect(x,y,x+w,y+h)*fitz.Matrix(page.rect.width/1980,page.rect.height/2800)
            ln={'from':rr}
            if target.startswith('https://'):ln.update(kind=fitz.LINK_URI,uri=target)
            else:ln.update(kind=fitz.LINK_GOTO,page=offsets[target],to=fitz.Point(0,0))
            page.insert_link(ln)
    for key,start,count in more:
        pg=d[offsets[key]]
        pg.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(40,287,354,640),'page':start,'to':fitz.Point(0,0)})
    d.set_toc(books)
    d.set_page_labels([dict(startpage=0,prefix='封面'),dict(startpage=1,style='r',firstpagenum=1),dict(startpage=14,style='D',firstpagenum=1),dict(startpage=offsets['sources1'],style='D',prefix='资料 ',firstpagenum=1)])
    d.set_metadata(dict(title='开源通识读本 · 卷首、六篇导读与章首页',subject='全球视野下的中国开源之路',keywords='大榕书, COSP'))
    name='COSP_开源通识读本_全书试读_v3.1.pdf' if not chapcount else 'COSP_开源通识读本_合稿.pdf'
    d.save(OUT/name,garbage=4,deflate=True)
    print(name,len(d))
    d.close();a.close();b.close()
if __name__=='__main__':bind()
