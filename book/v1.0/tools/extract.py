"""导出便于逐行审稿的 Markdown。印刷版式以 index.html 与 plan.html 为准。"""
from core import *
from lxml import html as H
def t(n):return ''.join(n.itertext()).strip()
def table(rows):
 rows=[[x.replace('|','／').replace('\n',' ') for x in r] for r in rows]
 rows.insert(1,['---']*len(rows[0]))
 return '\n'+'\n'.join('| '+' | '.join(r)+' |' for r in rows)+'\n\n'
def md(n):
 c=n.get('class','').strip().split(' ')[0]
 tg=n.tag
 if tg=='img' and n.get('class')=='bookmark-logo':
  return '\n\n<img src="art/cosp-mark.png" alt="COSP　大榕书" width="144"/>\n\n'
 if tg=='img':return '\n\n!['+n.get('alt','')+']('+n.get('src')+')\n\n'
 if tg=='table':return table([[t(c) for c in r] for r in n.xpath('.//tr')])
 if tg=='a':
  u=n.get('href')
  return '['+t(n)+']('+u+')'
 if c=='item':return '<a id="'+n.get('id')+'"></a>**'+t(n[0])+'** '+(n[0].tail or '')+'　'+'　'.join(md(c) for c in list(n)[1:])+'\n\n'
 if c=='tocrow':return '- '+md(n[0]).strip()+'　'+(md(n[1]).strip() if len(n)>1 else '')+'\n'
 if c=='short':return '### '+t(n[0])+'\n\n'+'\n'.join('- '+t(x[0][0])+'　'+''.join(x[0].itertext()).split(t(x[0][0]),1)[-1] for x in n[1])+'\n\n'
 if c=='atop':return '### '+'　'.join(t(x) for x in n)+'\n\n'
 if c=='bars':return table([['地区','值']]+[[t(r[0]),t(r[2])] for r in n])
 if c=='pairtable':return table([[t(n[j+i]) for i in range(3)] for j in (0,3,6)])
 if c in ('band','numtitle','path','aleg','tblcap'):return '\n**'+t(n[0])+'**　'+(n[0].tail or '')+''.join(t(x) for x in list(n)[1:])+'\n\n'
 if c=='tocpart':return '\n### '+t(n)+'\n\n'
 if tg=='strong':return '**'+t(n)+'**'
 if tg=='i':return t(n)+'　'
 if tg=='b':return t(n)+'　' if len(n)==0 else ''.join(md(x) for x in n)
 s=((n.text or '')+''.join(md(z)+(z.tail or '') for z in n)).strip()
 if tg in ['h1','h2','h3','h4']:return '\n'+'#'*(2+int(tg[1]))+' '+s+'\n\n'
 if tg in ['p','div','aside','figure','figcaption']:return s+'\n\n'
 return s
for fn,title,out in [('index','开源通识读本 · 全球视野下的中国开源之路','卷首与第一章.md'),('plan','第一章教学与评审手册','第一章教学与评审手册.md')]:
 data='# '+title+'\n\nv1.0　出版样张\n\n'
 for el in H.parse(fn+'.html').xpath('//section'):
  pg=el.xpath('footer/b/text()')
  data+='<a id="'+el.get('id')+'"></a>\n\n## '+((pg[0]+'　') if pg else '')+el.get('data-title')+'\n\n'+md(el.find('main'))+'\n\n'
 write(out,re.sub(r'\n{3,}','\n\n',data))

