from core import *
from playwright.sync_api import sync_playwright
import fitz,sys
from lxml import html as H
out=K.parent/'out'
q=K.parent/'qa'
q.mkdir(exist_ok=True);out.mkdir(exist_ok=True)
def render(which,save):
 book=which=='index'
 target=K/(which+'.html')
 pg.goto(target.as_uri(),wait_until='load',timeout=100000)
 pg.emulate_media(media='print')
 if book:
  pg.evaluate(r'''() => { for (const im of document.images) {const u=im.getAttribute('src'); if(/^art\/(cover|cosp-mark|institutions|adoption|oniro|camera|linux)\.png$/.test(u)){im.src=u.replace('art/','art/editable/').replace('.png','.svg')}}}''')
 pg.evaluate('document.fonts.ready')
 pg.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
 marks=pg.eval_on_selector_all('section',"""els=>els.map(s=>{
 const m=s.querySelector('main'),f=s.querySelector('footer'),r=m.getBoundingClientRect()
 const tail=[...m.querySelectorAll('*')].filter(e=>!e.matches('col,colgroup')).map(e=>e.getBoundingClientRect())
 return {id:s.id,title:s.dataset.title,lv:+s.dataset.lv,free:f?Math.round((f.getBoundingClientRect().top-Math.max(r.bottom,...tail.map(t=>t.bottom)))*25.4/96):0,dx:m.scrollWidth-m.clientWidth}
})""")
 pieces=H.parse(str(target)).xpath('//section')
 for p,e in zip(pieces,marks):
  raw=re.sub(r'\s+','',''.join(p.xpath('./main//text()')))
  e['han']=len(re.findall('[一-鿿]',raw));e['chars']=len(raw)
 print(' '.join(f"{e['id']}={e['free']}/{e['han']}"+('!'+str(e['dx']) if e['dx']>1 else '') for e in marks))
 write(q/(which+'.json'),json.dumps(marks,ensure_ascii=False,indent=1))
 if not save:return
 file=q/(which+'.pdf')
 pg.pdf(path=str(file),prefer_css_page_size=True,print_background=True,tagged=True)
 d=fitz.open(file)
 assert len(marks)==len(d)
 assert all(e["free"]>=4 and e["dx"]<=1 for e in marks if e["id"]!="cover"),"检查页脚余量或横向溢出"
 d.set_toc([[o['lv'],o['title'],j+1] for j,o in enumerate(marks)])
 if book:d.set_page_labels([dict(startpage=0,prefix='Cover'),dict(startpage=1,style='r',firstpagenum=1),dict(startpage=8,style='D',firstpagenum=1)])
 d.set_pagelayout('TwoPageRight' if book else 'SinglePage')
 d.set_metadata(dict(title=pg.title(),author='《开源通识读本》编写组',subject='全球视野下的中国开源之路　出版样张 v1.0'))
 d.save(out/('开源通识读本_'+('卷首与第一章' if book else '第一章教学与评审手册')+'_v1.0.pdf'),deflate=True,garbage=4)
 print(len(d),'pages',sum(len(p.get_links()) for p in d),'links')
if __name__=='__main__':
 with sync_playwright() as w:
  opts={'args':['--no-sandbox','--disable-dev-shm-usage','--allow-file-access-from-files']}
  if os.getenv('CHROMIUM'):opts.update(executable_path=os.getenv('CHROMIUM'))
  b=w.chromium.launch(**opts)
  pg=b.new_page()
  for z in sys.argv[1:]:
   if z in ['index','plan']:render(z,'quick' not in sys.argv)
  b.close()
