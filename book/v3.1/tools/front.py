"""卷首与资料索引，目录和概念释义取自 v3.0 基线。"""
from folio import *
import openers

def cover():
    p=Page('cover','开源通识读本')
    p.pic('cover.png',0,0,1980,2800);p.tap(0,0,1980,2800,'short')
    return p

def title():
    p=Page('title','写给读者')
    p.place('mark',799,157,382)
    p.txt(990,532,'开源通识读本',132,S,jade,1,'middle',1560,9)
    p.txt(990,653,'China’s Open Source Primer',61,T,jade,0,'middle',1500,3)
    p.txt(990,796,'全球视野下的中国开源之路',47,N,rust,0,'middle',1380,7)
    p.line(145,977,1835,977,border,2)
    p.txt(145,1115,'写给读者',58,S,jade,1)
    p.p(145,1245,'一份软件可以免费下载。采购清单上，为什么还会有一笔不小的服务费？',1175,46,78,cap=2)
    p.p(145,1470,'如果你要签下这笔支出，至少得看清三件事。团队已经可以自己做什么？还有哪些工作要委托别人？合同到期后，谁能接手？',1170,43,72,cap=3)
    p.place('Duo-COSP',1347,1170,497)
    p.p(145,1760,'顺着这些问题，我们会从一份软件走到一群共同维护它的人，再看企业如何靠它提供服务，政府为何支持它，新的人工智能模型又给使用者带来了哪些选择。',1690,44,73,ind=88,cap=3)
    p.p(145,2016,'读这本书，无须会写程序。带着一项你关心的决定翻开它就好。',1690,44,73,ind=88,cap=2)
    p.line(145,2225,1835,2225,border,2)
    p.txt(145,2325,'《开源通识读本》　卷首与六篇导读',38,N,jade,1)
    p.txt(1835,2325,'2026 年 12 月　 /　样书 3.1',36,N,mute,0,'end')
    p.txt(145,2422,'牵头单位　开放原子国际开源基金会',35,N,mute)
    p.txt(1835,2422,'参与单位　奇点智能研究院',35,N,mute,0,'end')
    p.place('institutions',294,2512,1392)
    p.tap(140,969,1700,1250,'pref')
    return p

def preface():
    p=front('pref','前言　一次改动，谁能从中受益？','前言',2,'怎样使用这本书　 /　从问题出发','intro')
    p.titleline('一次改动，谁能从中受益？')
    y=435
    def add(t,limit=5):
        nonlocal y
        y=p.p(145,y,t,1690,44,74,S,ink,ind=88,cap=limit)+31
    add('照着说明书做，怎么也得不到书上写的结果。你回头逐行核对，终于发现，错在说明书里的例子。拿笔在自己的书上改过来，今天的问题就解决了。明天，另一个人翻开他手里那一本，又会怎样？')
    add('在开源鸿蒙项目里，我们能看到另一种改法。2025 年 3 月 26 日，陶金沛把改好的示例交给了编写文档的团队。他还指出哪些旧写法已经不再推荐使用，附上了一张检查结果的截图。后来，这份改动被收入项目的共同版本。〔1〕')
    add('改了几个地方，能省下多少时间？这取决于多少人读到新版，多少人原本会卡在这里。我们可以查到改动，也能核对谁检查过它。要知道读者后来是否少走了弯路，还得去看他们实际使用的情形。')
    p.txt(145,y+44,'从看得见的改动，走到需要作出的决定',53,S,jade,1)
    p.line(145,y+82,1835,y+82,jade,3);y+=177
    add('把一本说明书换成许多单位共用的基础软件，问题就更迫切了。某家企业付钱改好了一个功能。如果把改动送回共同项目，同行也能用。企业为什么还愿意做？如果一直留在内部，以后每次升级，谁来保证这个功能仍然管用？')
    add('一家企业眼里的维护费，可能是另一家企业的服务收入，也可能支撑着许多机构依赖的一项公共服务。理解开源，需要同时看见这几本账，还要弄清由谁决定下一版改什么，谁为交到用户手里的产品负责。')
    add('到了人工智能领域，同样的问题有了新的问法。模型可以下载，能否在自己的设备上运行？屏幕上出现了流利的回答，读者就能顺利办完一件事吗？我们把这些问题分开来看，因为每往前走一步，所要付出的成本和需要核对的证据都会改变。')
    add('中国的团队在使用全球开发者共同创造的成果，也在发起项目、接受各地的改进。我们把这两种方向放在一起观察。读到最后，希望你能为自己所在的单位写下一页建议，说清怎样参与、值得付出什么代价，以及看到什么结果时愿意改变原来的决定。')
    print('前言终点',y)
    return p

def brief():
    p=front('short','全书简目','目录',3,'卷首十问　 /　按问题选读','questions')
    p.titleline('全书简目')
    p.txt(1835,279,f"六篇　·　二十章　·　{sum(len(ch['sections']) for ch in chapters)} 节",35,N,rust,1,'end')
    for j,(t,dest_) in enumerate([('前言　ii','pref'),('详细目录　iv—vi','full1'),('怎样使用这本书　vii','intro'),('开源知识树　x','tree'),('概念矩阵　xi','matrix')]):
        x=[145,370,752,1160,1550][j];p.txt(x,398,t,37,N,c2,1);p.tap(x,330,[210,360,391,367,280][j],95,dest_)
    y=470
    for part_ in parts:
        i=part_['n'];n=part_['start'];p.line(145,y,1835,y,border,2.4)
        p.place(f'parts/{i:02}',145,y+55,142)
        p.txt(328,y+101,f'第{cn[i]}篇',35,N,rust,1)
        p.txt(328,y+181,part_['title'],47,S,jade,1,mx=465)
        p.txt(329,y+257,'读本篇导读',31,N,c2)
        p.tap(140,y+6,643,287,f'part{i}')
        for k in range(n,part_['end']+1):
            z=y+81+78*(k-n)
            p.txt(854,z,f'{k:02}',41,L,rust,1)
            p.txt(956,z,chapters[k-1]['title'],41,S,ink,0,mx=875)
            p.tap(835,z-56,1004,72,toc(k))
        y+=369 if i<3 else 319
    p.line(145,y,1835,y,border,2.4)
    p.txt(145,y+85,'点篇名读导读，点章名查节题。',33,N,mute)
    for x,t,d in [(775,'概念查阅  ix','use'),(1108,'概念速查  xii—xiii','gloss1'),(1540,'图表与资料来源','sources1')]:
        p.txt(x,y+85,t,34,N,c2,1)
        p.tap(x,y+23,301,92,d)
    return p
def detailed(k):
    p=front(f'full{k}',f'详细目录　第{cn[2*k-1]}、{cn[2*k]}篇','详细目录',k+3,'全书简目　 /　查看六篇','short')
    p.titleline('详细目录',s=72)
    p.txt(1835,274,f'{k:02}　/　03',40,L,rust,1,'end')
    p.line(990,380,990,2490,light,2.2)
    for col in range(2):
        i=2*k-1+col;pt=part(i);x=145+887*col;w=802
        p.place(f'parts/{i:02}',x,386,133)
        p.txt(x+175,425,'第'+cn[i]+'篇',35,N,rust,1)
        p.txt(x+175,507,pt['title'],53,S,jade,1,mx=622)
        p.txt(x,612,pt['full'].split('：')[-1] if i<5 else ['从模型开放、产业采用到实际受益','从公共目标、成效评价到组织决策'][i-5],37,N,mute,mx=w)
        p.tap(x,355,w,278,f'part{i}')
        p.line(x,671,x+w,671,jade,4)
        group=chapters[pt['start']-1:pt['end']]
        nsec=sum(len(c['sections']) for c in group)
        # 长章名按正副标题分行，保留节题的可读字号。
        wrap={ch['n'] for ch in group if '：' in ch['title'] and measure(ch['title'],40.5,N,True)>(w-90)/.84}
        gap=(1797-len(group)*174-len(wrap)*52)/(nsec-len(group))
        y=773
        for ch in group:
            n=ch['n']
            p.txt(x,y,f'{n:02}',40,L,rust,1)
            title_lines=ch['title'].split('：',1) if n in wrap else [ch['title']]
            for k_line,line in enumerate(title_lines):
                p.txt(x+90,y+52*k_line,line,40.5,N,jade,1,mx=w-90)
            extra=52*(len(title_lines)-1)
            p.tap(x,y-56,w,80+extra,f'part{i}');y+=81+extra
            for j,ss in enumerate(ch['sections']):
                p.txt(x,y,ss['id'],33,L,c2,1)
                p.txt(x+93,y,ss['title'].replace('（也可放在附录中）',''),36,S,ink,mx=w-94)
                if j<len(ch['sections'])-1:y+=gap
            if n<pt['end']:p.line(x,y+47,x+w,y+47,light,2)
            y+=93
        p.txt(x,2585,'本篇导读　 /　'+openers.titles[i-1],33,N,c2,1,mx=w)
        p.tap(x,2524,w,108,f'part{i}')
    return p

def introduction():
    p=front('intro','怎样使用这本书　从问题出发','怎样使用这本书',7,'十个问题，十条阅读路线','questions')
    p.titleline('怎样使用这本书')
    y=p.p(145,423,'从你关心的问题读起。多选一家供应商，能分散多少风险？先用下面的图弄清两家共同依靠谁，再读两份规划，看看政府为什么支持共同维护。下一页还有十个问题，可以按节号选读。',1690,44,72,ind=88,cap=3)
    p.h(716,'先把产品拆开看')
    p.txt(145,835,'设想一家医院在比较两套预约系统。',39,N,mute)
    for j,(t,sub) in enumerate([('甲公司的预约系统','与院内排班系统连接'),('乙公司的预约系统','提供多种语言的界面')]):
        x=145+883*j
        p.box(x,904,806,180,wash)
        p.txt(x+403,978,t,44,N,jade,1,'middle');p.txt(x+403,1046,sub,38,S,ink,0,'middle')
        p.line(x+403,1084,x+403,1152,c2,4)
    p.box(145,1150,1689,137,jade)
    p.txt(990,1237,'共同依赖　 /　同一个开源数据库',48,S,'white',1,'middle')
    p.p(145,1383,'开源软件允许人们按许可取得源代码、使用、修改和再分发。〔2〕假如数据库停止维护，谁有能力修正问题，谁能把修改送回共同项目，谁保证医院明天还能正常挂号？',1690,43,70,ind=86,cap=3)
    p.tap(145,1311,1689,87,'sources1')
    p.h(1658,'再把视线从一家单位移到整个行业')
    p.p(145,1775,'当许多机构都需要同一种能力，共同维护就有了公共意义。把两份规划放在一起读，可以看到，除了支持人们聚在一起开发，还要考虑合作怎样长久运转。',1690,43,69,ind=86,cap=3)
    for j,(a,b,txt) in enumerate([('“十四五”规划纲要','第十五章第一节　〔3〕','支持数字技术开源社区等创新联合体发展，完善开源知识产权和法律体系。'),('“十五五”规划纲要','第十三章第一节　〔4〕','推进开源体系建设，完善开源运行机制。')]):
        x=145+j*870
        p.line(x,2021,x+819,2021,c2,3)
        p.txt(x,2102,a,41,N,jade,1)
        p.txt(x,2160,b,32,N,mute)
        p.p(x,2252,txt,802,41,68,S,ink,cap=3)
        p.tap(x,2020,819,390,'sources1')
    p.box(145,2442,1690,166,sand)
    p.p(182,2510,'读到“支持”，还可以追问一句。假如只能多安排一笔经费，是采购本院的服务，还是和其他医院一起支持数据库维护？两种选择要核对的结果有什么不同？',1615,38,60,N,jade,cap=2)
    return p

def route():
    p=front('questions','怎样使用这本书　十个问题，十条阅读路线','怎样使用这本书',8,'怎样查找一个概念','use')
    p.titleline('十个问题，十条阅读路线')
    p.p(145,409,'如果你正要作一项决定，可以从左栏选一个最接近的问题。沿着节号往下读，再试试能不能交出右栏所列的结果。',s=43,lh=70,cap=2)
    p.box(145,570,1690,99,jade)
    for x,t in [(179,'问题'),(310,'你需要判断什么'),(1112,'选读节次'),(1457,'读完可以做什么')]:p.txt(x,635,t,35,N,'white',1)
    for i,g in enumerate(D['guide']):
        y=669+167*i
        if i%2==0:p.box(145,y,1690,167,'#F3F6F3')
        p.txt(182,y+98,f'{i+1:02}',44,T,rust,1)
        t=g['q']
        rows=lines(t,765,40,S)
        p.p(310,y+(76 if len(rows)>1 else 99),t,765,40,57,S,jade,cap=2)
        for j,s in enumerate(g['sections']):
            x=1112+108*j
            p.txt(x,y+98,s,37,L,c2,1)
            p.tap(x-7,y,94,162,toc(int(s.split('.')[0])))
        t=g['output']
        p.p(1457,y+67,t,349,34,55,N,ink,cap=2)
        p.line(145,y+167,1835,y+167,border,2)
    p.p(145,2445,'例如，考虑把一款模型接入现有业务，可以先读第七问。核查能取得的材料和许可，做一次接近真实工作的测试，再接上第八问，看看还有谁用不上这项服务。',1690,42,68,ind=84,cap=3)
    return p

def study():
    p=front('use','怎样使用这本书　怎样查找一个概念','怎样使用这本书',9,'开源知识树　 /　按词查阅','tree')
    p.titleline('怎样查找一个概念')
    p.p(145,422,'你可以照着简目从头读，也可以把这本书放在一份方案旁边。遇到拿不准的词，先查含义，再看看它放到实际工作里会改变哪项判断。',1690,44,72,cap=2)
    p.h(652,'拿“贡献者”试一次')
    p.place('Xiaobai-Ask',150,765,296)
    p.txt(514,812,'小白问',34,N,rust,1)
    p.p(514,903,'只改了说明书，连一行程序都没写，也算贡献者吗？',1298,48,74,S,jade,1,cap=2)
    for k,(left,right) in enumerate([('查图标和编号','在知识树的“参与者”一枝找到 03-2。这个编号记的是词在树上的位置。'),('找主讲节','在矩阵里读这一行。方块落在第 4 章，主讲节是 4.1。帮助项目的人可以写代码，也可以改文档、报告问题、答疑。'),('换个场景再试','空心圆落在第 19 章。到了 19.3 节，要回答的是怎样判断贡献。谁指出了错误？谁写了修订稿？谁验证过改法？分别能找到什么记录？')]):
        y=1085+k*262
        p.line(145,y,1835,y,border,2.4)
        if k==0:
            node=terms[13];p.icon(node,'03-2',145,y+53,65);p.txt(235,y+106,'03-2',43,L,colors[2],1)
        else:p.txt(145,y+104,['','■　4.1','○　19.3'][k],43,N, [rust,rust,c2][k],1)
        p.txt(145,y+195,left,41,N,jade,1)
        p.p(572,y+84,right,1258,40,62,S,ink,cap=3)
        p.tap(145,y,1660,260,['tree','matrix','full3'][k])
    p.line(145,1871,1835,1871,border,2)
    p.place('Xiaorong-COSP',1496,1920,307)
    p.txt(145,1980,'源小榕提示',34,N,c2,1)
    p.p(145,2074,'翻回前言，找到文档修订的那条记录。它能帮助你确认谁提出了改动、改动有没有被采纳。想知道多少人因此少出错，还要有读者实际使用的记录。',1305,41,65,S,jade,cap=4)
    p.box(145,2369,1690,215,wash);p.txt(181,2449,'我来添一叶',41,N,jade,1)
    p.p(180,2525,'圈出一句难懂的话，写下你的改法，再请一位没有读过这本书的人试读。',1600,39,56,S,ink,cap=1)
    return p

def tree():
    p=front('tree','开源知识树','怎样使用这本书',10,'概念与章节矩阵','matrix')
    p.titleline('开源知识树')
    p.txt(1835,278,'六个问题，三十六个概念',38,N,rust,1,'end')
    p.p(145,406,'从树根左侧的“开源软件”开始。右边的许可说明可以怎样使用它。沿枝条向上看，谁在改进它，谁来维护它，最后又有谁能从中受益？',s=43,lh=67,cap=2)
    p.place('tree',145,570,1690)
    for i,x in enumerate(terms):
        j=i//6;xx=145+(j%2)*1180; yy=570+(163+(2-j//2)*465+i%6*51.4)*1690/1640
        p.tap(xx,yy-40,509,52,dest(x))
    p.h(2178,'读一条路径　 /　一次改进怎样走到用户手里？',48)
    for j,(k,t) in enumerate([(13,'提出改法'),(20,'检查改动'),(22,'让用户得到新版')]):
        x=145+j*578;term=terms[k];p.icon(term,term['id'],x,2280,89)
        p.txt(x+111,2341,term['id']+'  '+term['name'],39,N,co(term),1)
        p.txt(x+110,2427,t,38,S,ink)
        if j<2:
            p.line(x+455,2330,x+538,2330,border,4);p.draw(f'<path d="M{x+520} 2314 l18 16 -18 16" fill="none" stroke="{border}" stroke-width="4"/>')
        p.tap(x,2231,470,217,dest(term))
    p.p(145,2560,'一处改动被采纳后，还要确认它随哪个版本发布，使用者又安装了哪个版本。',1690,39,58,S,ink,cap=1)
    return p

def matrix():
    p=front('matrix','核心概念与章节矩阵','怎样使用这本书',11,'核心概念速查　 /　释义与节号','gloss1')
    p.titleline('核心概念与章节矩阵',s=73)
    p.txt(1835,274,'36 个概念　×　20 章',39,N,rust,1,'end')
    p.txt(145,396,'■　主讲',37,N,rust,1)
    p.txt(400,396,'○　重点应用',37,N,c2,1)
    p.txt(749,396,'·　简要提及',37,N,ink,1)
    p.txt(1835,396,'横读查一个词，竖读查一章。',36,S,mute,0,'end')
    x0=145;x1=225;x2=585;x3=707;x4=1835;dx=(x4-x3)/20
    y=465;rh=52;yy=y+120;btm=yy+36*rh
    p.box(x0,y,x4-x0,120,wash)
    p.txt(185,y+75,'枝',31,N,jade,1,'middle')
    p.txt(246,y+75,'编号与名称',33,N,jade,1)
    p.txt(646,y+75,'主讲节',32,N,jade,1,'middle')
    for pt in parts:
        x=x3+(pt['start']-1)*dx;w=dx*(pt['end']-pt['start']+1)
        p.box(x,y,w,61,[jade,'#3A5F54'][(pt['n']-1)%2])
        p.txt(x+w/2,y+43,'第'+cn[pt['n']]+'篇',32,N,'white',1,'middle')
        p.tap(x,y,w,61,'part'+str(pt['n']))
    for j in range(20):
        p.txt(x3+dx*(j+.5),y+102,str(j+1),34,L,jade,1,'middle')
        p.tap(x3+dx*j,y+61,dx,59,toc(j+1))
    for i,t in enumerate(terms):
        y1=yy+rh*i;k=i//6;tone=colors[k]
        if i%2:p.box(x1,y1,x4-x1,rh,'#F3F6F3')
        if i%6==0:
            p.box(x0,y1,x1-x0,rh*6,tone)
            branch=t['branch'];off=(4-len(branch))*24
            p.txt(185,y1+57+off,f'{k+1:02}',34,L,'white',1,'middle')
            for j,ch in enumerate(branch):p.txt(185,y1+116+off+j*49,ch,35,N,'white',1,'middle')
        p.icon(t,t['id'],x1+6,y1+7,38)
        p.txt(277,y1+38,t['id'],30,L,tone,1)
        p.txt(347,y1+38,t['name'],32,N,ink,mx=232)
        p.txt(646,y1+38,t['main'],32,L,tone,1,'middle')
        p.tap(x1,y1,x2-x1,rh,dest(t));p.tap(x2,y1,x3-x2,rh,toc(int(t['main'].split('.')[0])))
        for n in range(1,21):
            x=x3+dx*(n-.5);yc=y1+rh/2
            if int(t['main'].split('.')[0])==n:p.box(x-12,yc-12,24,24,rust)
            elif int(t['use'].split('.')[0])==n:p.circle(x,yc,11,'none',c2,3.6)
            elif n in t['refs']:p.circle(x,yc,4.5,mute)
            else:continue
            p.tap(x-dx/2,y1,dx,rh,toc(n))
        p.line(x1,y1,x4,y1,border if i%6==0 else light,2 if i%6==0 else 1.4)
    for x in [x0,x2,x3,x4]:p.line(x,y,x,btm,border,1.8)
    for i in range(1,20):
        cut=i in [4,8,11,14,17];p.line(x3+dx*i,y+61,x3+dx*i,btm,border if cut else light,2.1 if cut else 1.25)
    p.line(x0,y,x4,y,border);p.line(x0,btm,x4,btm,border)
    p.txt(145,2540,'读一行',35,N,rust,1);p.txt(310,2540,'05-4 开源软件供应链在 7.6 主讲，到 20.4 再用于审查本单位的依赖。',35,S,ink)
    p.txt(145,2600,'读一列',35,N,rust,1);p.txt(310,2600,'第 14 章的四个空心圆指向同一项任务，判断一项捐赠该怎样安排。',35,S,ink)
    return p
def glossary(which):
    p=front(f'gloss{which}','核心概念速查　'+('01—03' if which==1 else '04—06'),'怎样使用这本书',11+which,'概念矩阵　 /　按章查阅','matrix')
    p.titleline('核心概念速查',s=72)
    p.txt(1835,278,'分枝 01—03' if which==1 else '分枝 04—06',36,N,rust,1,'end')
    y=376
    for j in range(3):
        k=(which-1)*3+j;col=colors[k];tt=terms[6*k:6*k+6]
        p.txt(145,y+27,f'{k+1:02}　'+tt[0]['branch'],41,N,col,1)
        p.txt(543,y+25,qs[k],36,S,mute)
        p.txt(1573,y+25,'主讲节',32,N,rust,1,'middle');p.txt(1758,y+25,'应用节',32,N,c2,1,'middle')
        p.line(145,y+55,1835,y+55,col,3.5)
        for i,x in enumerate(tt):
            z=y+55+i*104
            p.icon(x,x['id'],145,z+19,65);p.txt(235,z+43,x['name'],36,N,ink,1,mx=272)
            p.txt(236,z+84,x['id'],32,L,col,1)
            p.p(543,z+42,x['def'],920,35.7,46,S,ink,cap=2)
            p.tap(145,z,1329,103,'matrix')
            for a,u,wr in [(1573,'main',rust),(1758,'use',c2)]:
                p.txt(a,z+65,x[u],37,L,wr,1,'middle');p.tap(a-85,z,170,102,toc(int(x[u].split('.')[0])))
            p.line(145,z+104,1835,z+104,light,1.6)
        y+=755
    return p
def sources(i):
    p=Page('sources'+str(i),'图表与资料来源　'+str(i),'图表与资料来源',f'资料 0{i}',center='全书简目',link='short')
    p.titleline('图表与资料来源',s=71)
    p.txt(1835,281,['卷首与第一至三篇','第四至六篇'][i-1],36,N,rust,1,'end')
    p.txt(145,404,'点击标题可查原件。规划和项目文件按公布时的名称著录，引用数字以所列观察期为准。',36,N,mute,mx=1690)
    a,b=(0,10) if i==1 else (10,18);dy=202 if i==1 else 238
    for j in range(a,b):
        tag,t,s,url=refs[j];y=486+(j-a)*dy
        p.line(145,y,1835,y,border,2)
        p.txt(145,y+80,f'{j+1:02}',46,T,rust,1)
        p.txt(145,y+142,tag,32,N,mute,1)
        p.txt(380,y+83,t,42,S,jade,1,mx=1335)
        p.txt(380,y+149,s,35,N,ink,mx=1450)
        p.draw(f'<path d="M1774 {y+83}l36 -36 m-33 0h33v33" stroke="{c2}" stroke-width="4" fill="none"/>')
        p.tap(363,y+6,1470,dy-12,url)
        back=['pref','gloss1','intro','intro','part1','part2','part2','part3','part3','part3','part4','part4','part4','part5','part5','part6','part6','part6'][j]
        p.tap(145,y+5,211,dy-10,back)
    v=486+(b-a)*dy;p.line(145,v,1835,v,border,2)
    if i==1:p.txt(145,2595,'导读中的医院、学校与图书馆情境供读者练习判断。引用的项目数据与假设情境分别标明。',34,N,mute,mx=1688)
    else:
        p.p(145,2490,'资料核对至 2026 年 12 月 13 日。封面、图记与角色沿用“大榕书”品牌，本书标志及相关项目名称、标识的权利归各权利人所有。',1690,35,54,N,mute,cap=2)
    return p

def make():
    return [cover(),title(),preface(),brief(),detailed(1),detailed(2),detailed(3),introduction(),route(),study(),tree(),matrix(),glossary(1),glossary(2)]+openers.make()+[sources(1),sources(2)]
