from pathlib import Path
import json, re,html,os,csv
K=Path(__file__).resolve().parent.parent
os.chdir(K)
def read(p):return Path(p).read_text()
def write(p,s):Path(p).write_text(s)
def csvread(p):return list(csv.reader(open(p,encoding='utf-8-sig')))
def a(url,t):return f'<a href="{url}">{t}</a>'
def fm(s):
 s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
 def cite(m):return '<sup>〔'+'，'.join(a('#r'+e,e) for e in m[1].split(','))+'〕</sup>'
 return re.sub(r'@([0-9]+(?:,[0-9]+)*)',cite,s)
def div(c,s):return f'<div class="{c}">{s}</div>'
def P(s,cls=''):return ''.join(f'<p class="{cls}">{fm(e.strip())}</p>' for e in s.splitlines() if e.strip())
def lead(s):return P(s,'lead')
def no(s):return P(s,'no')
def H(s,tag,n=''):return f'<h{tag}>'+('<b>'+n+'</b>' if n else '')+fm(s)+f'</h{tag}>'
def head(s,n=''):return H(s,1,n)
def h(s,n=''):return H(s,2,n)
def sub(s,n=''):return H(s,3,n)
def src(s):return div('src',fm(s))
def eye(s):return div('eyebrow',s)
def fig(filename,alt,cap='',cls=''):
 return f'<figure class="{cls}"><img src="art/{filename}" alt="{alt}"/>'+('<figcaption>'+fm(cap)+'</figcaption>' if cap else '')+'</figure>'
def box(tag,title,s,c=''):return f'<aside class="{c}">'+sub(title,tag)+s+'</aside>'
def case(tag,title,s):return div('case',div('band','<b>'+tag+'</b>'+title)+s)
def grid(x,y):return div('grid','<div>'+x+'</div><div>'+y+'</div>')
def tbl(num,title,heads,rows,ws=None,cls=''):
 if type(rows)==str:rows=rows.strip().splitlines()
 x=div('tblcap','<b>'+num+'</b>'+title) if title else ''
 def row(r,k):
  if isinstance(r,str):r=r.split('|')
  return '<tr>'+''.join(f'<{k}>'+fm(txt)+f'</{k}>' for txt in r)+'</tr>'
 cols='<colgroup>'+''.join('<col style="width:'+str(w)+'%"/>' for w in ws)+'</colgroup>' if ws else ''
 return x+f'<table class="{cls}">'+cols+'<thead>'+row(heads,'th')+'</thead><tbody>'+''.join(row(r,'td') for r in rows)+'</tbody></table>'
def section(ident,title,top,side,foot,num,s,cls='',sty='',lv=1):
 return f'<section id="{ident}" class="{cls}" data-title="{title}" data-lv="{lv}" style="{sty}">'+(f'<header><b>{top}</b><span>{side}</span></header>' if top else '')+'<main>'+s+'</main>'+(f'<footer><span>{foot}</span><b>{num}</b></footer>' if foot else '')+'</section>\n'
def document(t,body,other=''):return '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+t+'</title><link rel="icon" type="image/svg+xml" href="art/editable/cosp-icon.svg"><link rel="stylesheet" href="style.css"><style>'+other+'</style></head><body>'+body+'</body></html>'
parts=[
('认识开源','谁有权改进软件，谁来决定共同版本？'),
('产业与市场','企业在哪些环节合作，又靠什么竞争？'),
('长期共建','谁出人出钱，谁保管资产，谁接班？'),
('人工智能与开放创新','有了模型，还需要哪些材料和能力？'),
('公共政策与行动','怎样把开放的可能变成持续的服务？')]
chs="""中国为什么需要开源|开源软件与共同底座|一项修改怎样成为共同成果|企业为什么既合作又竞争|从产业需求到国家战略
读懂一份开源许可|自由软件与开源定义|宽松许可与著佐权|从木兰看许可条款|组合使用与再发布
全球开源怎样协作，中国怎样参与|从 GNU 到 Linux|从使用者到维护者|从提议到公开发布|中国开发者与 SkyWalking
开源的成本与价值|重复开发与共同投入|兼容带来的收益|谁在分担维护成本|企业怎样共同创新
开源与商业模式|发行与订阅服务|软硬件怎样配合|云服务与商业边界|企业如何回馈项目
从试用到行业应用|行业需求与技术选择|电力终端的适配|迁移、验收与交接|供应链与持续保障
社区如何作决定|谁有权接纳修改|版本与发布规则|分歧、协商与开源文化|社区运营与新人交接
基金会怎样组织共建|基金会的公共职责|共用设施由谁维护|中外基金会怎样分工|从孵化到毕业与归档
企业怎样参与和捐赠|企业开源与权利核对|代码、商标与设施|资金和人力如何安排|捐赠后的治理与评价
从软件到数据与硬件|作品的开放许可|数据来源与使用条件|硬件设计与实物制造|不同成果的组合使用
人工智能模型开放了什么|模型、权重与推理|训练资料与方法|模型许可与开放程度|复用、验证与复现
人工智能与产业协作|千问与深度求索|算力、工具与适配|行业数据与场景评测|从模型到机器人
国家战略与公共服务|中国开源政策的演进|欧洲的公共投入|数字公共品与本地服务|公共采购与成果复用
怎样评价开源成效|参与、贡献与影响|社区能否持续运转|行业收益怎样衡量|读懂排名与数据局限
把开源纳入组织决策|政府的投入与问责|企业怎样培养开源人才|高校的课程与贡献评价|撰写一份决策建议""".splitlines()
chs=[s.split('|') for s in chs]
cn='一二三四五'
def exportmeta():
 with open('data/全书目录.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['篇','章','节','标题'])
  for i,c in enumerate(chs):
   for j,t in enumerate(c[1:],1):w.writerow([parts[i//3][0],f'第{i+1}章 '+c[0],f'{i+1}.{j}',t])

