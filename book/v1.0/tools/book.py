from front import *
exportmeta()
pages=[]
def page(i,t,s,sty='',cl='',side=None):
 j=1 if i<5 else 2 if i<7 else 3 if i<9 else 4
 label=side or ('1.'+str(j)+'　'+chs[0][j] if 1<i<=12 else t)
 top='<i>第一篇</i> 认识开源' if i%2==0 or i==1 else '<i>第 1 章</i> 中国为什么需要开源'
 pages.append(section('p'+str(i),t,top,label,'开源通识读本　 /　'+('中国为什么需要开源' if i%2==0 else '全球视野下的中国开源之路'),str(i),s,cl,sty,1 if i==1 else 2))
for x in ('chapter','end','sources'):
 if Path('tools/'+x+'.py').exists():exec(read('tools/'+x+'.py'))
write('index.html',document('开源通识读本　卷首与第一章 · 出版样张 v1.0',''.join(f+pages),front_css))
