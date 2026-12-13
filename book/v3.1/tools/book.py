"""生成 198 × 280 mm 分册、单页 SVG 与离线交互读本。"""
import sys,os,subprocess,tempfile
import fitz
from playwright.sync_api import sync_playwright
from folio import *
import front,openers,chapter,edition
OUT=R/'output'
pagesdir=R/'pages'
OUT.mkdir(exist_ok=True)
def bookdoc(items,folder):
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>@page{size:198mm 280mm;margin:0}html,body{padding:0;margin:0}img{width:198mm;height:279.95mm;display:block;break-after:page;object-fit:fill}img:last-child{break-after:auto}</style><body>'+''.join(f'<img src="{(folder/(p.key+".svg")).as_uri()}" alt="{esc(p.title)}">' for p in items)+'</body></html>'
def writepages(items,name):
    loc=pagesdir/name
    loc.mkdir(exist_ok=True,parents=True)
    for i,p in enumerate(items):p.write(loc)
    (loc/'menu.json').write_text(json.dumps([{'key':p.key,'title':p.title,'links':p.links} for p in items],ensure_ascii=False,indent=1),encoding='utf8')
    return loc

def outputpdf(browser,items,folder,name,section,split=False):
    pg=browser.new_page()
    pg.emulate_media(media='print')
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'book.html'
        file.write_text(bookdoc(items,folder),encoding='utf8')
        pg.goto(file.as_uri())
        pg.evaluate("async()=>{await Promise.all([...document.images].map(i=>i.decode()));await document.fonts.ready;}")
        pdf=pg.pdf(print_background=True,prefer_css_page_size=True,margin=dict(top='0',bottom='0',left='0',right='0'))
    pg.close()
    d=fitz.open(stream=pdf,filetype='pdf')
    assert len(d)==len(items),(name,len(d),len(items))
    dest={p.key:i for i,p in enumerate(items)}
    # 消除 Chromium 对纸张边长取整的亚毫米误差，统一成品尺寸。
    w,h=198*72/25.4,280*72/25.4
    for page in d:
        a,b=page.rect.width,page.rect.height
        if abs(w-a)>0.001 or abs(h-b)>0.001:
            page.wrap_contents()
            page.clean_contents()
            xref=page.get_contents()[0]
            d.update_stream(xref,(f'q {w/a:.10f} 0 0 {h/b:.10f} 0 0 cm\n').encode()+d.xref_stream(xref)+b'\nQ')
            page.set_mediabox(fitz.Rect(0,0,w,h))
    for i,p in enumerate(items):
        page=d[i]
        for x,y,pw,ph,target in p.links:
            if target not in dest and not target.startswith('https://'):
                if split:continue
                raise ValueError((p.key,target))
            rect=fitz.Rect(x*w/1980,y*h/2800,(x+pw)*w/1980,(y+ph)*h/2800)
            if target in dest:ln=dict(kind=fitz.LINK_GOTO,page=dest[target],to=fitz.Point(0,0))
            else:ln=dict(kind=fitz.LINK_URI,uri=target)
            ln['from']=rect
            page.insert_link(ln)
    d.set_toc([[1,p.title,i+1] for i,p in enumerate(items)])
    d.set_metadata(dict(title=section,subject='全球视野下的中国开源之路',keywords='COSP, 大榕书, 开源通识读本, v3.0'))
    if items[0].key=='cover':
        d.set_page_labels([dict(startpage=0,prefix='封面'),dict(startpage=1,style='r',firstpagenum=1),dict(startpage=14,style='D',firstpagenum=1,prefix='篇 '),dict(startpage=20,style='D',firstpagenum=1,prefix='资料 ')])
    if items[-1].key=='ch20':d.set_page_labels([dict(startpage=0,prefix='规范 ',style='D',firstpagenum=1),dict(startpage=len(items)-20,prefix='章 ',style='D',firstpagenum=1)])
    edition.correct_map(d)
    d.save(OUT/name,garbage=4,deflate=True,deflate_fonts=True)
    d.close()
    print(name,len(items))
def offline(name='COSP_开源通识读本_卷首六篇与20章首页_离线试读_v3.1.html'):
    items=edition.together()
    out=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>大榕书 · 开源通识读本</title><style>body{background:#e6ebe7;margin:0;font:16px "Noto Sans CJK SC",sans-serif;color:#153a30}nav{position:sticky;top:0;background:#163b31;color:white;padding:10px 3%;z-index:10;display:flex;gap:12px;align-items:center;justify-content:center}select,button{color:#113b32;border:0;background:#faf9f2;padding:8px 9px;font:inherit;border-radius:3px}a{color:#fff}select{max-width:46vw}section{position:relative;scroll-margin-top:76px;max-width:min(92vw,900px);margin:14px auto;background:white;box-shadow:0 3px 12px #25483825}section a{position:absolute}section a:hover,section a:focus{background:#7d9f9622;outline:1px solid #217a6288}svg{display:block}section>svg{width:100%;height:auto}@media(max-width:740px){nav{gap:7px}nav b{display:none}select{max-width:43vw}body{font-size:14px}section{max-width:99vw}}@media print{nav{display:none}body{background:white}@page{size:198mm 280mm;margin:0}section{margin:0;width:198mm;box-shadow:none;max-width:none;break-after:page}}</style><nav><b>大榕书</b><select aria-label="选页" onchange="location.hash=this.value">']
    names={p.key:p.title for p in items}
    for i,p in enumerate(items):out.append(f'<option value="{p.key}">{i+1:02}　{esc(p.title)}</option>')
    out.append('</select><a href="#short">目录</a><a href="#tree">知识树</a><a href="#matrix">矩阵</a><a href="#sources1">出处</a></nav>')
    for i,p in enumerate(items):
        folder=pagesdir/('brand' if p.key.startswith('ch') else 'reader')
        s=(folder/(p.key+'.svg')).read_text(encoding='utf8')
        s=edition.adapt(s)
        s=re.sub(r' id="([^"]+)"',lambda m:' id="'+p.key+'_'+m[1]+'"',s)
        s=s.replace('url(#','url(#'+p.key+'_').replace('href="#','href="#'+p.key+'_')
        out.append(f'<section id="{p.key}" aria-label="{esc(p.title)}">'+s)
        for x,y,w,h,dest in p.links:
            assert dest in names or dest.startswith('https://'),(p.key,dest)
            u='#'+dest if dest in names else dest
            out.append(f'<a aria-label="{esc(names.get(dest,"查原始材料"))}" href="{esc(u)}" style="left:{x/19.8:.4f}%;top:{y/28:.4f}%;width:{w/19.8:.4f}%;height:{h/28:.4f}%"></a>')
        out.append('</section>')
    out.append("""<script>
    const selector=document.querySelector('select'),pages=[...document.querySelectorAll('section')];
    const setActive=()=>{let p=pages.filter(e=>e.getBoundingClientRect().top<=innerHeight*.44).pop()||pages[0]; if(document.activeElement!==selector)selector.value=p.id};
    addEventListener('scroll',setActive,{passive:true});addEventListener('hashchange',()=>selector.blur());addEventListener('load',setActive);
    </script></html>""")
    code=''.join(out)
    (OUT/name).write_text(code,encoding='utf8')
    print(name,len(items))
def run():
    with sync_playwright() as pl:
        b=pl.chromium.launch(executable_path=os.environ.get('COSP_CHROME') or None,args=['--no-sandbox','--disable-dev-shm-usage','--allow-file-access-from-files'])
        if 'brand' not in sys.argv:
            if '--from-svg' in sys.argv:
                loc=pagesdir/'reader'
                main=edition.getpages(loc)
            else:
                main=front.make()
                loc=writepages(main,'reader')
            outputpdf(b,main,loc,'COSP_开源通识读本_卷首与六篇导读_v3.1.pdf','开源通识读本 · 卷首与六篇导读')
            # 独立导读的资料号分别链接原件，合卷时跳至完整来源页。
            leads=main[14:20]
            for p,ix in zip(leads,[5,7,9,13,15,16]):
                for r in p.links:
                    if r[-1].startswith('sources'):r[-1]=refs[ix-1][3]
            outputpdf(b,leads,loc,'COSP_六篇导读单页合辑_v3.1.pdf','开源通识读本 · 六篇导读',True)
        if 'reader' not in sys.argv:
            import brand
            if '--from-svg' in sys.argv:
                loc=pagesdir/'brand'
                group=edition.getpages(loc)
            else:
                ch=chapter.make()
                group=brand.make()+ch
                loc=writepages(group,'brand')
            outputpdf(b,group,loc,'COSP_大榕书_视觉规范与20章首页母版_v3.1.pdf','大榕书 · 视觉规范与 20 章首页母版')
        b.close()
    if (pagesdir/"brand/menu.json").exists() and (pagesdir/"reader/menu.json").exists():
        offline()
        if len(list(OUT.glob('*视觉*pdf'))) and len(list(OUT.glob('*卷首*pdf'))):
            from bind import bind
            bind()
if __name__=='__main__':run()
