rs={}
for i,t,b,url in csvread('data/参考文献与原件.csv')[1:]:
 if i not in rs:rs[i]=[t,[]]
 rs[i][1].append(a(url,b))
def bibitems(k,j):return ''.join(f'<div id="r{i}" class="item"><b>[{i}]</b>'+t+''.join(ls)+'</div>' for i,(t,ls) in list(rs.items())[k-1:j])
page(16,'参考文献与推荐阅读',head('参考文献与推荐阅读')+
div('bib',grid(bibitems(1,16),bibitems(17,31)))+
box('推荐阅读','从一份材料开始',no('想读定义，可对照〔3〕和〔4〕。想了解企业如何组织协作，读〔10〕第 3 章和〔11〕。想读数据，比较〔29〕第 x 页的三张地图与〔12〕第 41 页的窗口和图形。研究人工智能政策，可把〔16〕与〔21〕〔22〕分开读，分别标出政策部署和作者建议。'))+
src('照片与许可　'+a(photo,'章首照片')+'、'+a('https://commons.wikimedia.org/wiki/File:Sony_Ericsson_W810i_-_camera_module_-_CCD-4875.jpg','图 1-1 原照')+'及其标注或裁切版本均遵循 '+a(cc,'CC BY-SA 4.0')+'。图 1-2 至 1-4 及 1-6 为本书绘制。'),cl='references')

