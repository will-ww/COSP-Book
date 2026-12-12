"""版面和原件路由自检，须先生成两份 PDF 和 Word 稿。"""
from core import *
from lxml import html as H,etree as E
import fitz
from zipfile import ZipFile
d=H.parse("index.html")
ss=d.xpath('//section')
assert len(ss)==24 and [x.get("id") for x in ss[8:]]==['p'+str(i) for i in range(1,17)]
for key,n in (('全书目录',60),('逐节写作任务',60),('知识点分布',24),('十五章数说开源',15)):
 a=csvread('data/'+key+'.csv');assert len(a)==n+1 and all(len(row)==len(a[0]) for row in a)
assert [r[2:4] for r in csvread('data/全书目录.csv')[1:]]==[r[2:4] for r in csvread('data/逐节写作任务.csv')[1:]]
ids=d.xpath('//@id')
assert len(ids)==len(set(ids))
assert all(x[1:] in ids for x in d.xpath('//a[starts-with(@href,"#")]/@href'))
assert all(Path(x).exists() for x in d.xpath('//img/@src'))
assert set(d.xpath('//a[starts-with(@href,"#r")]/@href'))=={'#r'+str(i) for i in range(1,32)}
assert set(d.xpath('//div[@class="item"]/a/@href'))==set(r[3] for r in csvread("data/参考文献与原件.csv")[1:])
assert all('代码仓库' not in ''.join(n.itertext()) for n in ss[7:])
for k,n in enumerate(ss[8:],1):
 if 2<=k<=12:assert '1.'+str(next(i+1 for i,l in enumerate((4,6,8,12)) if k<=l)) in n.find('header').text_content()
assert all(len(x.xpath('main//img'))>0 for x in [ss[0],ss[1],ss[8],ss[9],ss[10],ss[11],ss[22]])
for a in [ss[2],ss[3]]:
 for it in a.xpath('.//a[starts-with(@href,"#p")]'):
  if it.get('href')[2:].isdigit():assert it.get('href')[2:]==it.text_content()
assert len(ss[7].xpath('.//div[@class="aplate"]'))==3
for g in ss[7].xpath('.//div[@class="aplate"]'):
 assert len(g.xpath('.//div[@class="bars"]/div'))==5
for key,n in (('卷首与第一章','index'),('第一章教学与评审手册','plan')):
 mark=json.loads(read(K.parent/'qa'/(n+'.json')))
 assert all(e['id']=='cover' or e['free']>=4 and e['dx']<=1 for e in mark)
 pdf=fitz.open(K.parent/'out'/('开源通识读本_'+key+'_v1.0.pdf'))
 assert len(pdf)==len(mark)==(24 if n=='index' else 4)
 assert len(pdf.get_toc())==len(pdf)
 links=[x for page in pdf for x in page.get_links()]
 if n=='index':
  assert [p.get_label() for p in pdf]==['Cover','i','ii','iii','iv','v','vi','vii']+[str(i) for i in range(1,17)]
  for x in links:
   if 'nameddest' in x:
    name=x['nameddest']
    assert x['page']==next(i for i,y in enumerate(ss) if name==y.get('id') or y.xpath('.//*[@id=$nm]',nm=name))
  assert set(x['uri'] for x in links if 'uri' in x)==set(d.xpath('//a[starts-with(@href,"https:")]/@href'))
  print('PDF',len(pdf),'pages,',len(links),'link areas, all local destinations resolved')
 else:print('Handbook',len(pdf),'pages')
word=next((K.parent/'out').glob('*_批注稿_v1.0.docx'))
with ZipFile(word) as z:
 assert z.testzip()==None
 tree=E.fromstring(z.read('word/document.xml'))
 words=''.join(tree.itertext())
 for s in ('四条知识线索','Oniro','3,937','19.5','第 79261 号','润电鸿'):
  assert s in words,s
 print('Word manuscript checked')
print('15 chapters, 60 sections, 24 concepts, 31 source groups')

