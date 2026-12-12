"""为样书输出封一和内文单页文件。需要 Inkscape、Poppler、pikepdf，以及 sRGB ICC。"""
import os, re, subprocess, concurrent.futures
from pathlib import Path
import pikepdf as p
K=Path(__file__).resolve().parents[1]
Q=K.parent/'qa'
F=K.parent/'press'
F.mkdir(exist_ok=True)
A=K/'art'/'editable'
mm=72/25.4
icc=Path(os.getenv('SRGB_ICC','/usr/share/color/icc/ghostscript/srgb.icc')).read_bytes()
assert icc[16:20]==b'RGB ' and icc[36:40]==b'acsp'
def run(*args):subprocess.run([str(v) for v in args],check=True)
def outline(stem):
 dest=Q/(stem+'.pdf')
 run('inkscape',A/(stem+'.svg'),'--export-text-to-path','-o',dest)
 return p.open(dest)
def neutral(m):
 # 仅把明确的灰阶改为单黑。正文 #191919 映射到 100% K。
 a=float(m[1])
 v=1.0 if a<=.10 else 1-a
 return ('0 0 0 '+('%0.5f'%v).rstrip('0').rstrip('.')+' '+('K' if m[2]==b'RG' else 'k')).encode()
def write(data,filename,bleed):
 profile=data.make_stream(icc)
 profile.N=3
 profile.Alternate=p.Name.DeviceRGB
 rgb=p.Array([p.Name.ICCBased,profile])
 W,H=(198+bleed*2)*mm,(280+bleed*2)*mm
 for x in data.pages:
  x.contents_coalesce()
  raw=x.Contents.read_bytes()
  raw=re.sub(rb'(?<![.\d])([.\d]+) \1 \1 (rg|RG)\b',neutral,raw)
  _,_,w,h=map(float,x.MediaBox)
  assert abs(w-W)<1 and abs(h-H)<1
  x.Contents=data.make_stream((f'q {W/w:.9f} 0 0 {H/h:.9f} 0 0 cm\n').encode()+raw+b'\nQ\n')
  for key in ('/Annots','/StructParents','/Tabs','/ArtBox','/AA'):
   if key in x.obj:del x.obj[key]
  x.MediaBox=[0,0,W,H]
  x.BleedBox=x.CropBox=x.MediaBox
  x.TrimBox=[bleed*mm,bleed*mm,W-bleed*mm,H-bleed*mm]
  if '/ColorSpace' not in x.Resources:x.Resources.ColorSpace=p.Dictionary()
  x.Resources.ColorSpace.DefaultRGB=rgb
 for im in data.objects:
  if isinstance(im,p.Stream) and im.get('/Subtype')==p.Name.Form:
   raw=re.sub(rb'(?<![.\d])([.\d]+) \1 \1 (rg|RG)\b',neutral,im.read_bytes())
   im.write(raw)
   if '/ColorSpace' not in im.Resources:im.Resources.ColorSpace=p.Dictionary()
   im.Resources.ColorSpace.DefaultRGB=rgb
 data.docinfo['/Title']='开源通识读本 · v1.0 · '+filename
 data.save(F/(filename+'.pdf'),compress_streams=True,object_stream_mode=p.ObjectStreamMode.generate, min_version='1.6')
with outline('cover-bleed') as cover:
 write(cover,'01_封一_四边出血3mm',3)
# 去掉跳转、书签和标注再转曲。内文首张半扉代替电子版封面，使第一章在右页开始。
src=p.open(Q/'index.pdf')
assert len(src.pages)==24
def to_paths(i):
 stem=Q/('vec%02d'%i)
 svg=stem.with_suffix('.svg')
 run('pdftocairo','-svg','-f',i,'-l',i,Q/'index.pdf',svg)
 raw=svg.read_text(encoding='utf-8')
 raw=re.sub(r'width="[0-9.]+" height="[0-9.]+" viewBox=', 'width="198mm" height="280mm" preserveAspectRatio="none" viewBox=', raw, count=1)
 svg.write_text(raw,encoding='utf-8')
 run('inkscape',svg,'-o',stem.with_suffix('.pdf'))
 return stem.with_suffix('.pdf')
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 files=list(pool.map(to_paths,range(2,len(src.pages)+1)))
with outline('half-title') as half:
  result=p.Pdf.new()
  result.pages.append(half.pages[0])
  for file in files:
   with p.open(file) as curves:
    assert len(curves.pages)==1
    result.pages.append(curves.pages[0])
  # 保留原始图像流和嵌入的色彩配置，避免图像重复编码。
  for n,x in enumerate(result.pages):
   if n==0:continue
   orig={(im.Width,im.Height):im for im in src.pages[n].images.values()}
   found=set()
   def reattach(resources):
    for nm,im in list(resources.get('/XObject',{}).items()):
     if im.get('/Subtype')==p.Name.Form:
      reattach(im.Resources)
     elif im.get('/Subtype')==p.Name.Image:
      found.add((im.Width,im.Height))
      resources.XObject[nm]=result.copy_foreign(orig[im.Width,im.Height])
   reattach(x.Resources)
   assert found==set(orig),(n,found)
  write(result,'02_内文_含半扉24页',0)
for filename in sorted(F.glob('0[12]*pdf')):
 with p.open(filename) as d:
  assert not (d.check_pdf_syntax() if hasattr(d,"check_pdf_syntax") else d.check())
  assert not any(isinstance(o,p.Dictionary) and o.get('/Type')==p.Name.Font for o in d.objects)
  assert all('/Annots' not in x.obj for x in d.pages)
  print(filename.name, len(d.pages), '页 · 转曲 · 无链接批注')

