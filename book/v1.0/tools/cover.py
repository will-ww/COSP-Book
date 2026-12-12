"""封面母版按毫米制作。内嵌原标路径，书名保留可编辑文字，印刷版随 Inkscape 输出转曲。"""
from pathlib import Path
import re,math,subprocess,sys
from lxml import etree as ET
from math import sin,cos,pi
R=Path(__file__).resolve().parents[1]/'art'
P=R/'editable'
def mark(name,x,y,w,h,vb):
 z=ET.parse(str(P/(name+'.svg'))).getroot()
 return f'<g transform="translate({x} {y}) scale({w/vb})" fill="none">'+''.join(ET.tostring(it,encoding='unicode') for it in z if str(it.tag).split('}')[-1] in ['path','g','defs','circle','rect','polygon','clipPath'])+'</g>'
def path(p,fill="none",stroke='none',width=1):
 return f'<path d="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'
def circle(x,y,r,c,stroke='none',sw=0):
 return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
def text(s,y,size,face,wt,letter,c):
 return f'<text x="{990+letter/2}" y="{y}" font-family="{face}" font-weight="{wt}" text-anchor="middle" font-size="{size}" letter-spacing="{letter}" fill="{c}">{s}</text>'
def rgb(a,b,f):return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-f)+int(b[i:i+2],16)*f):02x}' for i in [1,3,5])
def svg(w,h,vb,content,title):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}"><title>{title}</title>{content}</svg>'
dark='#103b33'; red='#af3827';gold='#b08343'; paper='#faf8f1'
org=mark('cosp-openatom',0,0,784,133,602.03)+path('M873 16V117',stroke='#a7b7aa',width=2.5)+mark('singularity',959,19,468,95,256)
(P/'institutions.svg').write_text(svg(1427,134,'0 0 1427 134',org,'开放原子国际开源基金会　奇点智能研究院'))
base=f'<rect x="-42" y="-42" width="2064" height="2884" fill="{paper}"/>'
s=base
s+='<g id="title-block">'
z=ET.parse(str(P/'cosp-mark.svg')).getroot()
s+='<g transform="translate(832 145) scale(1.34)" fill="'+dark+'">'+''.join(ET.tostring(q,encoding='unicode') for q in z if q.tag.endswith('}g'))+'</g>'
s+=text('开源通识读本',586,235,'Noto Serif CJK SC',700,20,dark)
s+=text('China’s Open Source Primer',731,80,'Liberation Serif',400,2,dark)
s+=text('全球视野下的中国开源之路',900,55,'Noto Sans CJK SC',500,14,'#945034')
s+='</g>'
s+='<g id="world" transform="translate(990 1548) rotate(-19)">'
rad=420
s+=circle(0,0,rad,paper,'#c39d61',4)
for angle in range(-80,81,10):
 y=rad*sin(angle*pi/180);r=rad*cos(angle*pi/180)
 s+=path(f'M{-r:.2f} {y:.2f}Q0 {y+.29*rad*(r/rad)**2:.2f} {r:.2f} {y:.2f}',stroke='#bd8c4e',width=2.05)
for angle in range(-80,81,10):
 t=sin(angle*pi/180)
 s+=path(f'M0 -420C{t*232:.2f} -420 {t*420:.2f} -232 {t*420:.2f} 0S{t*232:.2f} 420 0 420',stroke='#bd8c4e',width=2.05)
for lon,lat in [(0,-40),(30,-10),(-20,10),(-60,-10),(40,-40),(10,30),(-40,-40),(60,10)]:
 x=rad*sin(lon*pi/180)*cos(lat*pi/180)
 y=rad*sin(lat*pi/180)+.145*rad*cos(lat*pi/180)**2*(1-sin(lon*pi/180)**2)
 s+=circle(x,y,10,gold,paper,3.8)
s+='</g>'
s+='<g id="orbit" transform="translate(990 1548)">'
for rot,rx,ry in [(-26,642,180),(22,570,204)]:
 s+=f'<g transform="rotate({rot})"><ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{red}" stroke-width="4.7"/>'
 for m in ([0.17,3.72,5.50,4.69] if rot<0 else [0.9,3.58,4.15,5.72]):
  s+=circle(rx*cos(m),ry*sin(m),16,red,paper,4)
 s+='</g>'
s+='</g>'
# 沿书口向书脊作曲线。页线平滑改变厚度，中心留白。
for flip in [1,-1]:
 s+=f'<g id="{"right" if flip==1 else "left"}-leaf" transform="translate(990 0) scale({flip} 1)">'
 def leaf(t):
  return (5,2200-116*t,232-80*t,2028-471*t,565+20*t,2048-255*t,858-193*t**2,2062-702*t)
 def curve(t,rev=False):
  a,b,c,d,e,f,g,h=leaf(t)
  return (f'{g:.2f} {h:.2f} C{e:.2f} {f:.2f} {c:.2f} {d:.2f} {a:.2f} {b:.2f}' if rev else f'{a:.2f} {b:.2f} C{c:.2f} {d:.2f} {e:.2f} {f:.2f} {g:.2f} {h:.2f}')
 s+=path('M14 2220Q334 2046 883 2104 L893 2140Q395 2083 23 2264H14Z',dark)
 s+=path('M'+curve(0)+' L'+curve(1,True)+'Z',paper)
 for i in range(46):
  t=i/45; f=rgb(dark,'#328777',t) if flip==1 else rgb('#0d433d','#388d76',t)
  s+=path('M'+curve(t),stroke=f,width=8.5 if i%9!=0 else 12)
 for m in [0,1,2]:
  s+=path('M'+curve(.081+.246*m),stroke='#daaf6b',width=3.2)
 s+='</g>'
s+=circle(990,2233,34,red,paper,9)
s+='<g id="partner-marks" transform="translate(276.5 2500)">'+org+'</g>'
name='开源通识读本　全球视野下的中国开源之路'
for nm,w,h,vb in [('cover',198,280,'0 0 1980 2800'),('cover-bleed',204,286,'-30 -30 2040 2860')]:
 (P/(nm+'.svg')).write_text(svg(str(w)+'mm',str(h)+'mm',vb,s,name))
if '--art-only' not in sys.argv:
 for stem,wi in [('institutions',2600),('cover',2500)]:
  subprocess.run(['inkscape',str(P/(stem+'.svg')),'-w',str(wi),'-o',str(R/(stem+'.png'))],check=True)

