"""从当版的目录、写作任务和样书同步公开索引。默认要求阅读 PDF 已生成。"""
from pathlib import Path
import brand
from collections import defaultdict
import csv, shutil,sys
root=Path(__file__).resolve().parents[1]
K=root/'book/v1.0'
def rows(name):
 with (K/'data'/(name+'.csv')).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
def put(path,content):(root/path).write_text(content+'\n',encoding='utf-8')
group=defaultdict(list)
for row,ct in zip(rows('逐节写作任务'),rows('全书目录'),strict=True):
 assert row['节']==ct['节'] and row['小节']==ct['标题'] and row['篇']==ct['篇']
 group[int(row['节'].split('.')[0])].append(row)
g=rows('十五章数说开源')
assert len(group)==len(g)==15
out=['# 目录与写作任务 · 五篇十五章',
'第 1 章见[出版样张](../book/v1.0/卷首与第一章.md#p1)。第 2—15 章列出编写方向与待查证的选题。涉及数量、政策和条款的线索在成文前重查。各章根据问题安排篇幅。',
'相关工作表　[逐节任务](../book/v1.0/data/逐节写作任务.csv) · [数说开源](../book/v1.0/data/十五章数说开源.csv) · [知识点分布](../book/v1.0/data/知识点分布.csv)']
for i,ls in group.items():
 x=ls[0];h=g[i-1]
 assert h['章名']==x['章名'] and int(h['章'])==i and h['所在节'] in [t['节'] for t in ls]
 if i%3==1:out.append('## 第'+'一二三四五'[(i-1)//3]+'篇　'+x['篇'])
 out+=['### 第 '+str(i)+' 章　'+x['章名'],x['本章中心问题'],'**开篇**　'+x['本章开篇'],
   '| 节 | 标题 | 该节要讲清的事 |\n| --- | --- | --- |\n'+'\n'.join(f"| {a['节']} | {a['小节']} | {a['该节要讲清的事']} |" for a in ls),
   '**政策与案例**　'+x['政策与案例'],'**数说开源　'+h['所在节']+'**　'+h['问题']+'　'+h['读图任务'],
   '**章末任务**　'+x['章末交付'],'**复核**　'+x['核稿提醒']]
put('docs/outline.md','\n\n'.join(out))
shutil.copyfile(K/'编写宪法.md',root/'docs/constitution.md')
# 封面和标志都从同一套图元更新。预览必须使用当版重建的 PDF。
brand.build(previews='--no-preview' not in sys.argv)
for a,b in [('cover','01-cover'),('cover-bleed','cover-bleed'),('half-title','half-title'),('institutions','institutions')]:
 shutil.copyfile(K/'art/editable'/(a+'.svg'),root/'brand/templates'/(b+'.svg'))
for a,b in [('cosp-openatom','openatom'),('singularity','singularity')]:
 shutil.copyfile(K/'art/editable'/(a+'.svg'),root/'brand/partners'/(b+'.svg'))
print(len(group),'chapters',sum(map(len,group.values())),'sections')
if '--no-preview' in sys.argv:sys.exit(0)
import fitz
from PIL import Image
pdf=Path(sys.argv[1]) if len(sys.argv)>1 else K.parent/'out/开源通识读本_卷首与第一章_v1.0.pdf'
d=fitz.open(pdf)
assert len(d)==24
if '大榕书' not in d[1].get_text():
 raise ValueError('请先重建包含大榕书扉页的阅读版，再同步公开预览。')
d[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(root/'brand/cover.jpg',jpg_quality=95)
def picture(page,w):
 m=w/d[page].rect.width
 p=d[page].get_pixmap(matrix=fitz.Matrix(m,m))
 return Image.frombytes('RGB',(p.width,p.height),p.samples)
pages=[1,7,8,11,13,22]
w,h=picture(pages[0],720).size
sp=18
canvas=Image.new('RGB',(3*w+4*sp,2*h+3*sp),'#dae2dd')
for i,n in enumerate(pages):
 canvas.paste(picture(n,720),(sp+i%3*(w+sp),sp+i//3*(h+sp)))
canvas.save(root/'brand/preview.jpg',quality=94,subsampling=0)

