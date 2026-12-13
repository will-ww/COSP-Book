"""同步现行编写目录和历史样书品牌资产。单独更新编写目录可运行 tools/baseline.py。"""
from pathlib import Path
import shutil
import sys
import baseline
import brand

root = Path(__file__).resolve().parents[1]
K = root / 'book/v1.0'
# v1.0 只为封面和试读样张提供素材，不能覆盖现行编写宪法与目录。
baseline.sync()
# 封面和标志都从同一套图元更新。预览必须使用当版重建的 PDF。
brand.build(previews='--no-preview' not in sys.argv)
for a,b in [('cover','01-cover'),('cover-bleed','cover-bleed'),('half-title','half-title'),('institutions','institutions')]:
 shutil.copyfile(K/'art/editable'/(a+'.svg'),root/'brand/templates'/(b+'.svg'))
for a,b in [('cosp-openatom','openatom'),('singularity','singularity')]:
 shutil.copyfile(K/'art/editable'/(a+'.svg'),root/'brand/partners'/(b+'.svg'))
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

