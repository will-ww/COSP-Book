'use strict';
const {records,items,sections,policies,links,readingIds=[],primer}=window.CATALOG;
const reading=new Set(readingIds);
const proseLink=(path,label,cls='ghost')=>'<a class="'+cls+'" href="reading/'+h(path)+'">'+label+'</a>';
const group=(xs,k='id')=>new Map(xs.map(x=>[x[k],x]));
// Section numbers belong to an edition. Only the editorial crosswalk connects them.
const bookParts=primer?.parts||[],bookChapters=bookParts.flatMap(part=>part.chapters);
const bookSections=bookChapters.flatMap(ch=>ch.sections.map(s=>({...s,n:ch.n})));
const bookSummary=()=> '五篇十六章 · '+bookSections.length+' 节 · 148 目 · '+primer.pages+' 页';
const chapterPath=(n,page)=>'ch'+String(n).padStart(2,'0')+'.html#p'+page;
const currentTag=s=>proseLink(chapterPath(s.n,s.page),h(s.id+' '+s.title),'tag');
const relatedSections=ids=>bookSections.filter(s=>s.related.some(id=>ids.includes(id)));
const oldIndex=(label='前版资料索引 · '+sections.length+' 节',cls='ghost')=>hit('chapters',label,cls,{edition:'247'});
const companionLink=(code,label)=>{
 const page=primer?.readingPages?.[code];
 if(!page&&!reading.has(code))return '';
 return proseLink(code+'.html',label+(page?' · 第 '+page+' 页':''));
};
// This edition has its own page numbers. Do not reuse the 49-section crosswalk.
const strategyLink=(page,label,cls='ghost')=>proseLink('strategy/index.html'+(page?'#p'+page:''),label,cls);
const strategyIndex=Object.entries(window.CATALOG.strategy?.pages||{});
const bookLinks=()=>primer?'<div class="buttons bookLinks">'+proseLink('index.html',icon('book')+'五篇十六章 · '+primer.pages+' 页','btn')+strategyLink(0,'三篇九章 · 100 页')+
 hit('chapters','按章阅读','ghost')+proseLink('introduction.html','导论 · 基本原理与方法')+
 proseLink('shelf.html','榕下书架 · 18 种')+oldIndex()+hit('archive','全文库与补件','ghost')+'</div>':'';
const bookFeature=()=>primer?'<section class="panel">'+
 rowHead('开源通识读本',hit('chapters','按章阅读 '+arrow,'more'))+
 '<p>'+pill('合订评审稿')+'　'+bookSummary()+'</p>'+
 '<p>开源如何将人类知识的积累，转化为社会创新能力的积累？</p>'+
 '<div class="buttons bookLinks">'+proseLink('index.html',icon('book')+'读五篇十六章','btn')+
 proseLink('introduction.html#p21','导论 · 开源创新的基本规律')+
 proseLink('afterword2.html#p304','五种网络各能说明什么')+
 proseLink('afterword2.html#p305','从网络的位置，到作出选择的能力')+
 proseLink('shelf.html','榕下书架')+'</div>'+
 '<hr class="editionRule"><p>'+pill('印刷本')+'　三篇九章 · 27 节 · 54 目 · 100 页</p>'+
 '<p>国家为什么要大力发展开源？企业为什么要持续投入？各方怎样依托开放原子共建开源生态？</p>'+
 '<div class="buttons bookLinks">'+strategyLink(0,icon('book')+'读三篇九章','btn')+
 strategyLink(6,'全书知识总图')+strategyLink(87,'三个问题的回答')+strategyLink(91,'十组案例对读')+'</div>'+
 '<div class="tags">'+oldIndex(undefined,'tag')+'<a class="tag" href="cases/index.html">前版案例与出处</a>'+
 hit('archive','全文库与补件','tag')+'</div></section>':'';
const R=group(records), I=group(items,'key'), S=group(sections), P=group(policies), T=group(TOPICS), A=group(PATHS);
const distinct=xs=>Array.from(new Set(xs)), chapters=distinct(sections.map(x=>x.chapter)), parts=distinct(sections.map(x=>x.part));
const families=distinct(records.map(x=>x.family)),types=distinct(items.map(x=>x.typ));
const gaps=items.filter(x=>x.classic.every(y=>R.get(y.id).level.startsWith('题录')));
const priority=distinct(gaps.flatMap(x=>x.classic.map(y=>y.id)));
const usage=id=>links.filter(x=>x.id===id);
const queue=priority.map(x=>R.get(x)).sort((a,b)=>b.related.length-a.related.length);
const base='https://github.com/will-ww/COSP-Book';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const h=x=>String(x??'').replace(/[&<>"']/g,t=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[t]));
const sym={
 search:'<circle cx="10.5" cy="10.5" r="7.2"/><path d="m16 16 5 5"/>',
 plus:'<path d="M5 12h14M12 5v14"/>',
 arrow:'<path d="M4 12h16m-6-6 6 6-6 6"/>',
 go:'<path d="M5 19 19 5M5 5h14v14"/>',
 next:'<path d="m9 5 7 7-7 7"/>',
 back:'<path d="M20 12H4m7 7-7-7 7-7"/>',
 download:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V3H4v12h1"/>',
 menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',
 github:'<path fill="currentColor" stroke="none" d="M12 .7a11.6 11.6 0 0 0-3.7 22.6c.58.1.8-.25.8-.55v-2.2c-3.26.7-3.96-1.4-3.96-1.4-.52-1.36-1.29-1.71-1.29-1.71-1.04-.7.09-.7.09-.7 1.17.08 1.78 1.18 1.78 1.18 1.04 1.8 2.74 1.27 3.4.96.11-.75.41-1.27.75-1.56-2.62-.3-5.37-1.31-5.37-5.81 0-1.29.46-2.34 1.22-3.15-.12-.3-.53-1.5.12-3.12 0 0 1-.32 3.22 1.2a11.12 11.12 0 0 1 5.88 0c2.24-1.52 3.22-1.2 3.22-1.2.64 1.62.24 2.83.12 3.12a4.54 4.54 0 0 1 1.22 3.15c0 4.51-2.76 5.51-5.4 5.8.43.36.81 1.07.81 2.17v3.26c0 .31.21.67.81.55A11.6 11.6 0 0 0 12 .7Z"/>',
 book:'<path d="M12 6C9 4 6 4 2 4v14c4 0 7 0 10 2 3-2 6-2 10-2V4c-4 0-7 0-10 2v14"/>',
 wiki:'<circle cx="12" cy="12" r="9.6"/><ellipse cx="12" cy="12" rx="4.6" ry="9.6"/><path d="M2.5 12h19"/>',
 course:'<path d="m2 9 10-5 10 5-10 5zm4 2v6c4 3 8 3 12 0v-6m4-2v7"/>',
 report:'<path d="M4 3v18h17M9 16v-5m5 5V5m5 11V8"/>',
 travel:'<circle cx="12" cy="12" r="9.5"/><path d="m7 17 3-7 7-3-3 7z"/>',
 graph:'<circle cx="12" cy="5" r="3"/><circle cx="5" cy="18" r="3"/><circle cx="19" cy="18" r="3"/><path d="M8 18h8M6 15l5-7m2 0 5 7"/>',
 people:'<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0M16 5a4 4 0 0 1 0 7m2 3q4 1 4 6"/>',
 sparkle:'<path d="M10 3Q11 12 19 13 11 14 10 22 9 14 1 13 9 12 10 3ZM19 1v7m-3.5-3.5h7"/>',
 layers:'<path d="M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
 bookmark:'<path d="M6 3h12v18l-6-4-6 4Z"/>',saved:'<path fill="currentColor" d="M6 3h12v18l-6-4-6 4Z"/>',
 pause:'<path d="M9 6v12m6 0V6"/>',play:'<path d="M7 4v16l12-8Z"/>'
};
const icon=(key,size=18)=>'<svg width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+sym[key]+'</svg>';
const ext=(url,label,cls='')=>/^https?:\/\//i.test(url)?'<a class="'+cls+'" target="_blank" rel="noopener noreferrer" href="'+h(url)+'">'+label+icon('go',15)+'</a>':'';
const arrow=icon('arrow'), next=icon('next',14);
const option=(v,label,sel)=>'<option value="'+h(v)+'" '+(String(v)===sel?'selected':'')+'>'+h(label)+'</option>';
const pick=(k,label,vs,sel,rename=x=>x)=>'<select aria-label="'+label+'" name="'+k+'">'+option('',label,sel)+vs.map(x=>option(x,rename(x),sel)).join('')+'</select>';
const join=(xs,fn)=>xs.map(fn).join('');
const route=(dest,o={})=>{const ps=new URLSearchParams();for(const [k,v] of Object.entries(o)) if(v) ps.set(k,v);return '#/'+dest+(ps.size?'?'+ps:'')};
const go=(dest,o)=>{let s=route(dest,o);if(location.hash===s)render();else location.hash=s};
const hit=(dest,label,cls='',o={})=>'<a class="'+cls+'" href="'+h(route(dest,o))+'">'+label+'</a>';
const pill=(label='')=>'<span class="pill">'+h(label)+'</span>';
const ik=id=>I.has(id)?hit('item/'+id,h(I.get(id).name),'tag'):'';
const sk=id=>S.has(id)?hit('section/'+id,h('前版 '+id+' '+S.get(id).title),'tag'):'';
const tags=(ids,fn)=>'<div class="tags">'+join(ids,fn)+'</div>';
const relatedReading=ids=>{
 const related=relatedSections(ids);
 return related.length?'<div class="matches"><b>新版读本联读</b>'+tags(related,currentTag)+'</div>':'';
};
const rowHead=(title,more='')=>'<div class="rowHead"><h2>'+title+'</h2>'+more+'</div>';
const block=(title,body,more='')=>'<section class="block">'+rowHead(title,more)+body+'</section>';
const panel=(title,body)=>'<section class="panel"><h3>'+h(title)+'</h3>'+body+'</section>';
const button=(id,label,cls='ghost')=>'<button type="button" class="'+cls+'" id="'+id+'">'+label+'</button>';
const memo=new Set();try{JSON.parse(localStorage.getItem('osa-list')||'[]').forEach(id=>{if(R.has(id))memo.add(id)})}catch{}
const pinned=id=>'<button class="save '+(memo.has(id)?'on':'')+'" data-save="'+id+'" title="'+(memo.has(id)?'移出书架':'收入书架')+'" aria-label="'+(memo.has(id)?'移出书架':'收入书架')+'" aria-pressed="'+memo.has(id)+'">'+icon(memo.has(id)?'saved':'bookmark',19)+'</button>';
const header=(active)=>{
  let nav=[['','探索'],['library','资料库'],['stories','数据故事'],['news','资讯'],['map','知识图谱'],['topics','专题导读'],['join','参与共建']];
  $('#bar').innerHTML='<div class="wrap navbar">'+hit('','<img src="mark.svg" alt="" width="41" height="41">开源知识库','brand')+
    '<nav id="nav">'+join(nav,([url,t])=>hit(url,t,url===active?'active':''))+'</nav><div class="actions"><a target="_blank" rel="noopener" aria-label="GitHub 仓库" class="gh" href="'+base+'">'+icon('github',22)+'</a>'+
    hit('propose',icon('plus')+'贡献资料','btn small')+'<button id="menu" aria-expanded="false" aria-label="导航" aria-controls="nav">'+icon('menu',24)+'</button></div></div>';
  $('#menu').onclick=()=>$('#menu').setAttribute('aria-expanded',$('#nav').classList.toggle('open'));
};
$('footer').innerHTML='<div class="wrap"><div><strong>开源知识库</strong> &nbsp; Open Source Atlas <p>源自《开源通识读本》 · 由开源社区共同维护</p></div><div class="actions">'+hit('about','收录说明')+hit('chapters','按章阅读')+hit('join','参与共建')+ext(base,'GitHub')+'</div></div>';
let current=[],recent=[],currentDoc='',params=new URLSearchParams(),tabKey='';
const plain=(label,desc='',flag='OPEN SOURCE ATLAS')=>'<div class="intro"><div class="overline">'+h(flag)+'</div><h1>'+h(label)+'</h1>'+(desc?'<p>'+h(desc)+'</p>':'')+'</div>';
const wrap=(body,cls='')=>'<div class="wrap inner '+cls+'">'+body+'</div>';
const bread=(links,label)=>'<div class="bread">'+hit('','探索')+join(links,([dest,t])=>next+hit(dest,t))+next+h(label)+'</div>';
const search=(value='')=>'<form role="search" class="search">'+icon('search',23)+'<input name="q" type="search" maxlength="160" autocapitalize="off" aria-label="搜索开源知识库" placeholder="搜索资料、数据故事、资讯或概念" value="'+h(value)+'"><kbd>/</kbd><button class="btn">搜索</button></form>';
const day=n=>String(n+1).padStart(2,'0');
const covers=TOPICS.map((x,j)=>'<a class="feature c'+j+'" href="#/topic/'+x.id+'"><div class="art">'+cover(j)+'</div><div class="fcat"><span>0'+(j+1)+'</span> '+['基金会治理','开源评价','创新能力','能力建设'][j]+'</div><h3>'+['谁能决定项目的<br>技术方向？','贡献榜上，谁的<br>工作看不见？','原团队离开后，<br>谁能接手？','谁能提出<br>下一个问题？'][j]+'</h3><div class="fend">'+new Set(x.parts.flatMap(p=>p.refs.map(y=>y.id))).size+' 条资料 '+arrow+'</div></a>');
const shelf=()=>StoryDesk.entry()+dataEntry()+'<div class="features">'+covers.join('')+'</div>';
const paths=()=>'<div class="paths">'+join(PATHS,x=>hit('path/'+x.id,icon(x.id,26)+'<strong>'+x.name+'</strong><span>'+x.title+'</span>'+arrow))+'</div>';
function home(){
  const pins=[['C39',16,42,'#57d7ff'],['C51',48,15,'#ab94ff'],['C57',80,27,'#46caff'],['C58',67,70,'#d195fe'],['C60',29,82,'#69ecd5']];
  const stats=[[records.length,'资料','library'],[items.length,'知识条目','map'],[links.length,'知识与资料关联','map'],[primer?bookSections.length:sections.length,primer?'五篇十六章版小节':'资料索引','chapters']];
  return '<div class="space"><div class="wrap hero"><div class="universe"><canvas id="galaxy" aria-hidden="true"></canvas>'+
  join(pins,([id,x,y,c])=>'<a class="pin" href="#/item/'+id+'" style="left:'+x+'%;top:'+y+'%;--pin:'+c+'"><i></i><span>'+h(I.get(id).name)+'</span></a>')+
  '<button id="motion" aria-label="暂停星图">'+icon('pause',16)+'</button></div><div class="heroText"><div class="kicker"><i></i> OPEN SOURCE ATLAS</div><h1>探索<span>开源世界</span></h1>'+
  '<p>从经典研究、政策法规与项目原件，读懂开源如何运行。</p>'+search()+
  '<div class="popular">探索主题'+join(['能力建设','开源运营','OpenRank','开放权重'],q=>hit('library',q,'',{q}))+
  '</div></div><div class="stats">'+join(stats,([n,t,u])=>hit(u,'<b>'+n.toLocaleString('en-US')+'</b><span>'+t+'</span>'))+'</div></div></div>'+
  '<div class="wrap landing">'+bookFeature()+block('精选专题',shelf(),hit('topics','全部专题 '+arrow,'more'))+
  block('按用途找资料',paths(),hit('chapters','按读本章节浏览 '+arrow,'more'))+
  '<div class="homeGrid">'+block('从一份原件开始',list(['L501','L62','L420','L500'].map(id=>R.get(id))),hit('library','进入资料库 '+arrow,'more'))+
  '<div class="invite"><span class="overline">CONTRIBUTE</span><h2>一起补全这条线索</h2><p>一篇研究可以同时影响多个判断。先从技术标准这组材料入手，核对一页原文，说明它适用于什么条件。</p>'+hit('record/L141','L141 · Standardization, Compatibility, and Innovation '+next,'sample')+hit('join','查看共建任务 '+arrow,'btn')+'</div></div></div>';
}
function sky(){
  const c=$('#galaxy');if(!c)return;
  paintAtlas(c);
  const pref=matchMedia('(prefers-reduced-motion: reduce)');
  $('#motion').hidden=pref.matches;
  const set=paused=>{
    c.parentNode.classList.toggle('still',paused);
    $('#motion').innerHTML=icon(paused?'play':'pause',16);
    $('#motion').setAttribute('aria-label',paused?'播放星图':'暂停星图');
  };
  set(pref.matches);$('#motion').onclick=()=>set(!c.parentNode.classList.contains('still'));
}
function line(r,note='',tag=''){
  return '<article class="ref"><div><div class="meta"><span class="code">'+r.id+'</span>'+h(r.kind)+'<i>·</i>'+h(r.year)+(tag?pill(tag):'')+pill(r.level)+pill(fileLabel[fileState(r.id)])+'</div>'+
   hit('record/'+r.id,h(r.title),'refTitle')+'<p>'+h(r.author)+'</p>'+(note?'<p class="note">'+h(note)+'</p>':'')+'</div><div class="tools">'+pinned(r.id)+ext(r.url,'原址','external')+'</div></article>';
}
const list=xs=>'<div class="list">'+join(xs,x=>line(x))+'</div>';
const empty=(txt='没有找到匹配内容。可缩短关键词，或清除筛选。')=>'<div class="empty">'+h(txt)+'<div class="buttons">'+hit('library','查看全部资料','ghost')+hit('propose','推荐新资料','btn')+'</div></div>';
const fmt=z=>String(z??'').normalize('NFKC').toLowerCase().replace(/https?:\/\/(dx\.)?doi.org\//g,'').replace(/[\s·，。—–_\-]/g,'');
const bag=new Map();
for(const r of records){
 const p=P.get(r.id);
 bag.set(r.id,fmt([r.id,r.author,r.title,r.kind,r.family,r.doi,r.locator,r.scope,r.limit,r.year,r.subject,...r.sections,...r.related.flatMap(id=>[id,I.get(id)?.name,I.get(id)?.eq]),p?.key,p?.topic,p?.type].join(' ')));
}
// The series registry and the issue archive share chapter and bibliographic IDs.
const {sources,issues}=window.CATALOG.news;
const feeds=group(sources),bulletins=group(issues);
const filesFor=sid=>issues.filter(r=>r.source===sid);
// 2022 年第二期只标年。与同年首期排在一起，以总期号定先后。
const issueOrder=r=>r.id==='oa-02'?'2022-12':r.period;
const byIssue=(a,b)=>issueOrder(b).localeCompare(issueOrder(a))||b.id.localeCompare(a.id);
const issueSections=r=>r.sections.length?r.sections:feeds.get(r.source).sections;
const serial=r=>['oa','ccf','ruyi','sh'].includes(r.source)?'总第'+Number(r.id.split('-').at(-1))+'期':'';
const newsWords=x=>fmt([x.id,x.name,x.id==='oa'?'OpenAtom 开放原子国际开源基金会':'',x.publisher,x.cadence,x.language,x.scope,x.region,x.status].join(' '));
const issueIndex=new Map(issues.map(r=>[r.id,newsWords(feeds.get(r.source))+' '+fmt([r.id,r.title,r.period,r.date,r.note,r.record,r.level,serial(r)].join(' '))]));
const matchesNews=(r,tokens)=>tokens.every(k=>issueIndex.get(r.id).includes(k));
const seriesLink=s=>hit('news',h(s.name),'code',{source:s.id});
const issueLink=r=>hit('issue/'+r.id,h(r.title),'refTitle');
const sourceLinks=s=>ext(s.url,s.status==='仅订阅'?'订阅说明':s.id==='brief'?'查阅样刊':'来源入口','more')+
 (s.related?ext(s.related,h(s.relatedLabel),'more'):'');
const newsLabels={'目录':'仅核目录','发布页':'发布页','原刊':'原刊','公告':'公告','转载':'转载','署名刊载':'署名刊载'};
function sourceBadge(s){
 return '<span class="newsStatus '+(s.status==='历史归档'?'past':s.status==='持续跟踪'?'tracking':'')+'">'+h(s.status)+'</span>';
}
function newsTabs(active){
 return '<div class="newsTabs">'+hit('news','刊期与动态 <small>'+issues.length+'</small>',active==='news'?'active':'')+
  hit('sources','资讯源 <small>'+sources.length+'</small>',active==='sources'?'active':'')+
  hit('news','历史归档',active==='history'?'active':'',{status:'历史归档'})+hit('archive','全文库与补件','',{cat:'资讯'})+'</div>';
}
function newsSearch(q,label){
 return '<form class="search" role="search">'+icon('search',21)+'<input aria-label="'+label+'" placeholder="'+label+'" type="search" maxlength="160" name="q" value="'+h(q)+'"><button class="btn">搜索</button></form>';
}
function newsSwitch(){
 return '<div class="newsCross">'+hit('news','浏览资讯 '+arrow,'more')+hit('sources','全部资讯源','more')+'</div>';
}
function newsMatches(q,tokens){
 if(!q)return newsSwitch();
 const found=issues.filter(x=>matchesNews(x,tokens)).sort(byIssue);
 const count=sources.filter(s=>tokens.every(t=>newsWords(s).includes(t))).length;
 if(!found.length&&!count)return '';
 return '<div class="matches newsHits">'+(found.length?hit('news','另有 '+found.length+' 条相关资讯 '+arrow,'more',{q}):'')+
  (count?hit('sources',count+' 个相关资讯源','more',{q}):'')+
  join(found.slice(0,2),r=>'<div>'+seriesLink(feeds.get(r.source))+' · '+hit('issue/'+r.id,h(r.title))+'</div>')+'</div>';
}
function newsLead(){
 const dates=sources.map(s=>s.checked).sort();
 return '<div class="newsIntro"><div><div class="overline">OPEN SOURCE ATLAS　/　NEWS</div>'+
 '<h1>开源资讯</h1><p>查阅月报、周报和专题刊，追溯不同社区怎样讨论同一议题。</p></div>'+
 '<div class="newsDate">最近整理　'+h(dates.at(-1))+'</div></div>';
}
function sourceCard(s){
 const rows=filesFor(s.id).sort(byIssue);
 return '<article class="sourceCard"><div class="meta">'+sourceBadge(s)+'<span>'+h(s.region)+' · '+h(s.language)+' · '+h(s.cadence)+'</span></div>'+
 '<h2>'+hit('news',h(s.name)+next,'',{source:s.id})+'</h2><p>'+h(s.scope)+'</p>'+
 '<div class="sourceMeta">'+(rows.length?'收录 '+rows.length+' 条　最近刊期 '+h(rows[0].period):'仅登记订阅入口')+'</div>'+
 '<div class="sourceTools">'+hit('news',rows.length?'浏览刊期':'查看说明','more',{source:s.id})+sourceLinks(s)+'</div></article>';
}
function newsPage(registry=false){
 const dest=registry?'sources':'news',v=k=>params.get(k)||'',q=v('q').trim(),tokens=q.split(/\s+/).map(fmt).filter(Boolean);
 const status=v('status'),s=feeds.get(v('source')),section=S.get(v('sec'));
 const jump=(o,t,cls='')=>hit(dest,t,cls,{...Object.fromEntries(params),page:'',...o});
 const eligible=x=>(!status||x.status===status)&&(!v('cadence')||x.cadence===v('cadence'))&&(!v('lang')||x.language===v('lang'));
 const series=sources.filter(x=>eligible(x)&&tokens.every(t=>newsWords(x).includes(t)));
 const allYears=distinct((s?filesFor(s.id):issues).map(x=>x.period.slice(0,4))).sort().reverse();
 const rows=issues.filter(x=>eligible(feeds.get(x.source))&&(!v('source')||x.source===v('source'))&&
  (!v('year')||x.period.startsWith(v('year')))&&(!v('level')||v('level')===x.level)&&
  (!v('sec')||issueSections(x).includes(v('sec')))&&matchesNews(x,tokens)).sort(byIssue);
 const size=20,m=Math.ceil(rows.length/size),n=Math.max(1,Math.min(m,parseInt(v('page'))||1));
 current=registry?series:rows;
 const controls='<div class="selects">'+(registry?'':pick('source','全部来源',sources.map(x=>x.id),v('source'),k=>feeds.get(k).name)+
  pick('year','全部年份',allYears,v('year')))+
  pick('cadence','全部刊型',distinct(sources.map(x=>x.cadence)),v('cadence'))+
  pick('lang','全部语言',distinct(sources.map(x=>x.language)),v('lang'))+
  pick('status','跟踪方式',distinct(sources.map(x=>x.status)),status)+
  (registry?'':pick('level','查阅层次',distinct(issues.map(x=>x.level)),v('level'),k=>newsLabels[k]))+hit(dest,'重置','more')+'</div>';
 const suggestions=registry?'':!params.size?'<div class="newsPicks"><span>从这里开始</span>'+
  join(['oa','sh','ccf','eu'],id=>hit('news',h(feeds.get(id).name),'tag',{source:id}))+'</div>':'';
 const tools='<div class="results"><strong>'+current.length+(registry?' 个资讯源':' 条记录')+'</strong>'+
  (current.length?button('export',icon('download',16)+' 导出 JSON','bare'):'')+'</div>';
 const pager=m>1?'<div class="pager">'+(n>1?jump({page:n-1},'上一页'):'')+
  join(distinct([1,n-1,n,n+1,m]).filter(i=>i>0&&i<=m).sort((a,b)=>a-b),i=>jump({page:i},i,i===n?'chosen':''))+
  (n<m?jump({page:n+1},'下一页'):'')+'</div>':'';
 let intro=registry?'<p class="newsHint">点开刊名查看收录范围、出版方和相关章节。跟踪方式表示整理计划，刊期以原站为准。</p>':'';
 if(!registry&&s){
  intro='<section class="seriesIntro"><div class="meta">'+sourceBadge(s)+h(s.publisher)+' · '+h(s.cadence)+'</div>'+
   '<h2>'+h(s.name)+'</h2><p>'+h(s.scope)+'</p><p>'+h(s.coverage)+'</p>'+
   '<div class="sourceTools">'+sourceLinks(s)+jump({source:'',year:''},'取消来源筛选 ×','more')+'</div>'+
   tags(s.sections,sk)+'</section>';
 }else if(!registry&&status==='历史归档'){
  intro='<p class="newsHint">保留原刊名、期号和当时的讨论。引用政策、许可或项目现状时，请另查最新原件。</p>';
 }
 if(section)intro+='<div class="tags">'+jump({sec:''},h('前版资料索引 '+section.id+' '+section.title)+' ×','tag picked')+'</div>';
 const emptyState='<div class="empty">'+(s?.status==='仅订阅'?'目前只有订阅入口。'+hit('news','查阅公开活动新闻','more',{source:'events'}):
  '未找到相符记录。'+hit(dest,'清除筛选','more'))+'</div>';
 const body=!current.length?emptyState:registry?'<div class="sourceGrid">'+join(series,sourceCard)+'</div>':
  '<div>'+join(rows.slice((n-1)*size,n*size),r=>issueRow(r))+'</div>'+pager;
 return wrap(newsLead()+newsTabs(!registry&&(s?.status||status)==='历史归档'?'history':dest)+newsSearch(q,registry?'搜索刊名、机构或关注领域':'搜索刊名、期号、议题或日期')+controls+
  suggestions+intro+tools+body+'<div class="sourceTools newsEnd">'+propose('推荐新资料',s?.name||'开源资讯','推荐来源或补期','more')+
  ext(base+'/blob/main/research/library/news.md','收录与更新说明','more')+'</div>','newsPage');
}
function displayDate(r){
 const label=r.dateLabel||({'转载':'转载','署名刊载':'刊载','公告':'公告','目录':'页面日期'}[r.level]||'发布');
 return r.date&&r.date!==r.period?h(label)+' '+h(r.date):'';
}
function issueRow(r){
 const s=feeds.get(r.source);
 return '<article class="issueRow"><div class="issueDate">'+h(r.period)+'<small>'+displayDate(r)+'</small></div><div>'+
  '<div class="meta">'+seriesLink(s)+pill(fileLabel[fileState(r.id)])+(s.status==='历史归档'?sourceBadge(s):'')+'</div>'+
  issueLink(r)+(r.note?'<p>'+h(r.note)+'</p>':'')+'</div>'+
  (r.level==='目录'?hit('issue/'+r.id,'查目录','external'):ext(r.url,r.level==='转载'?'看转载':r.level==='发布页'?'发布页':r.level==='公告'?'看公告':r.url.endsWith('.pdf')?'读 PDF':'原文','external'))+'</article>';
}
function issuePage(r){
 const s=feeds.get(r.source),rows=filesFor(s.id).sort(byIssue),i=rows.indexOf(r);
 const primary=r.level==='目录'?'目录所列链接':r.level==='转载'?'查阅转载':r.level==='发布页'?'原发布页':r.url.endsWith('.pdf')?'阅读原刊 PDF':'阅读原文';
 currentDoc=(r.level==='目录'&&isNeed(r.id)?'【仅核目录】':'')+s.publisher+'，'+r.title+'，'+r.period+'。 '+r.url;
 const notice=r.level==='目录'&&isNeed(r.id)?'只核到目录或题名，单期链接和正文仍待核对。可从来源入口按题名、年月回查。':
  r.level==='转载'?'转载页可以追溯线索。引用其中的政策或数据，请核对原发布方。':
  s.status==='历史归档'?'本期按史料编目。技术状态、规则和机构名称反映当时的情况。':'';
 return wrap(bread([['news','开源资讯'],['news?source='+s.id,h(s.name)]],r.id)+
  plain(r.title,r.note||'',s.name+'　/　'+r.period)+
  '<div class="buttons">'+ext(r.url,primary,'btn')+(r.related?ext(r.related,h(r.relatedLabel),'ghost'):'')+
  button('citation',icon('copy',16)+'复制出处')+'</div>'+
  (notice?'<p class="newsHint">'+h(notice)+'</p>':'')+
  (r.record?panel('本期文章',hit('record/'+r.record,r.record+'　'+h(R.get(r.record).title)+' '+arrow,'more')):'')+
  archiveInfo(r)+'<dl class="facts">'+dt('主办或编发',s.publisher)+dt('期次或报道期',r.period)+dt('日期说明',displayDate(r))+
  dt('初编依据',newsLabels[r.level]+' · '+s.status)+dt('整理时点',s.checked)+'</dl>'+
  panel('收录范围与来源','<p>'+h(s.coverage)+'</p><div class="sourceTools">'+seriesLink(s)+sourceLinks(s)+'</div>')+
  relatedReading(issueSections(r))+block('关联资料索引',tags(issueSections(r),sk))+
  '<div class="buttons">'+(i+1<rows.length?hit('issue/'+rows[i+1].id,'前一条','ghost'):'')+
  (i?hit('issue/'+rows[i-1].id,'后一条','ghost'):'')+hit('news','浏览本刊','ghost',{source:s.id})+propose('更正资料',r.id+'　'+r.title,'更正或补充','more')+'</div>','reading');
}

// Public receipts contain no article text. Full text is loaded from a local, version-pinned file.
const {archive}=window.CATALOG;
const archiveById=new Map();
for(const d of archive.docs){
 if(!archiveById.has(d.id))archiveById.set(d.id,[]);
 archiveById.get(d.id).push(d);
}
const receipts=id=>archiveById.get(id)||[];
const fileState=id=>['pdf','text','part'].find(v=>receipts(id).some(x=>x.state===v))||'missing';
const fileLabel={pdf:'已存 PDF 与 Markdown',text:'已存正文',part:'仅有部分材料',missing:'未取得正文'};
const isNeed=id=>['missing','part'].includes(fileState(id));
const filePriority=id=>id.startsWith('ccf-')?0:/^L59[6-9]$/.test(id)?1:id.startsWith('brief-')?2:
 ['L409','L410','L411','L412'].includes(id)?3:['L560','L566','L592','L501','L168'].includes(id)?4:5;
const specialNeed={L28:'调查报告原件及方法，已存发布方解读',L566:'本案裁判文书或原编目案例全文，已有裁判要旨第 94、95 项',
 L592:'带日期的公开进度页或脱敏导出，不含个人资料',L560:'国科大原报道或原始发布页副本',L501:'UNDP 原版指南及术语表',
 L607:'所列版次或引用章节，已有三个英文选章',L101:'原提案、审查与合并记录',L102:'原提案、审查及修改过程'};
function materialNeeded(r){
 if(!isNeed(r.id))return '';
 if(specialNeed[r.id])return specialNeed[r.id];
 if(r.source==='ccf')return '本期整刊 PDF 或完整电子刊';
 if(r.source==='brief')return '本期首发原文或原始推送，现存转载';
 if(r.kind==='作者文章')return '作者原稿、原网页存档或有效链接';
 if(r.kind==='推荐性国家标准')return '对应版次的标准正文及附录';
 if(r.kind==='书架读物')return '可供查阅的版本或引用章节，注明版次、页码';
 if(r.doi)return '正式版 PDF 或作者存档稿，注明版本';
 if(fileState(r.id)==='part')return '完整原文或记录，核对节选及附件';
 if(r.family==='政策与法规')return '正式文件及所引附件，注明发布日和版本';
 if(r.family==='原始材料')return '一手记录、完整网页或公开项目存档';
 return '原文、可查阅的电子版或有效正文链接';
}
const archives=[...issues,...records].map(r=>{
 const id=r.id,news=bulletins.has(id),docs=receipts(id);
 return {id,title:r.title,url:r.url,category:news?'资讯':r.family,source:news?r.source:'',
  by:news?feeds.get(r.source).name:r.author,locator:news?r.period:r.locator,doi:r.doi||'',
  sections:news?issueSections(r):r.sections,status:fileLabel[fileState(id)],need:materialNeeded(r),documents:docs};
}).sort((a,b)=>Number(!!b.need)-Number(!!a.need)||(a.need?filePriority(a.id)-filePriority(b.id):0)||
 (a.need&&filePriority(a.id)===5?b.sections.length-a.sections.length:0)||a.id.localeCompare(b.id,'en',{numeric:true}));
const archiveRoute=id=>(bulletins.has(id)?'issue/':'record/')+id;
const sourceCount=archive.docs.filter(d=>d.type==='pdf').length;
const fileSummary=d=>h(d.key)+'　'+(d.type==='pdf'?d.units+' 页 PDF':d.units.toLocaleString('zh-CN')+' 个正文段')+
 (d.ocr?' · OCR '+d.ocr+' 页':'')+(d.thin?' · 少文字 '+d.thin+' 页':'')+(d.review?' · 重点核字':'');
function archiveInfo(r){
 const docs=receipts(r.id),need=materialNeeded(r),state=fileState(r.id);
 return '<section class="arcInfo"><div class="meta">'+pill(fileLabel[state])+'资料归档　'+h(archive.date)+'</div>'+
 (need?'<p>待补　'+h(need)+'</p>':'')+
 (docs.length?'<details><summary>'+docs.length+' 份文档 · 查看页段与版本</summary>'+
 join(docs,d=>'<div class="arcDetail">'+fileSummary(d)+(d.origin?'　'+ext(d.origin,'取文原址','more'):'')+
 '<small>原件 SHA-256　'+h(d.sha256)+'</small><small>Markdown SHA-256　'+h(d.mdHash)+'</small></div>')+
 '</details><p>已存内容供编写组查阅。引用前须核对版本、原句及上下文。</p>':'')+
 '<div class="sourceTools">'+hit('archive','在全文库查看 '+arrow,'more',{q:r.id})+
 (need?hit('archive','查看补件清单','more',{view:'need'}):'')+'</div></section>';
}
function archiveLine(r){
 const d=r.documents,tot=d.reduce((n,x)=>n+x.units,0);
 const saved=d.length?d.length+' 份 · '+tot.toLocaleString('zh-CN')+(d[0].type==='pdf'?' 页':' 段'):'';
 const caution=d.some(x=>x.review||x.ocr);
 return '<article class="arcRow"><div class="arcMark '+(r.need?'want':'found')+'"><strong>'+h(r.id)+'</strong>'+
 '<span>'+h(r.status)+'</span><small>'+h(saved)+(caution?' · 核字':'')+'</small></div><div>'+
 hit(archiveRoute(r.id),h(r.title),'refTitle')+'<p>'+h([r.by,r.locator].filter(Boolean).join(' · '))+'</p>'+
 (r.need?'<p class="arcNeed">待补　'+h(r.need)+'</p>':'')+
 '<div class="sourceTools">'+ext(r.url,'原始出处','more')+
 (d.length===1&&d[0].origin?ext(d[0].origin,d[0].type==='pdf'?'PDF 来源':'取文来源','more'):'')+
 (r.sections.length?'<small>前版索引 '+h(r.sections.slice(0,5).join('、'))+(r.sections.length>5?' 等 '+r.sections.length+' 节':'')+'</small>':'')+
 '</div></div></article>';
}
let localDocs=null;
const localBox=()=>'<details class="localBox"'+(localDocs?' open':'')+'><summary>编写组 · 在本机检索全文'+(localDocs?'　已载入 '+localDocs.length+' 份文档':'')+'</summary>'+
 '<p>选择内部全文包中的 COSP.jsonl。文件只在此页内存中读取，查词不进入网址。刷新页面或清除即可移除。</p>'+
 '<div class="localTools"><input id="arcFile" type="file" accept=".jsonl" aria-label="选择本地 COSP.jsonl">'+button('arcClear','清除','bare')+'</div>'+
 '<p id="arcMsg" role="status"></p><form id="arcQuery"><input type="search" autocomplete="off" maxlength="160" aria-label="本地正文检索" placeholder="输入原文词句或编号和页段">'+
 '<button class="btn">查正文</button></form><div id="arcHits"></div></details>';
const localNorm=t=>t.toLowerCase().replace(/\s+/gu,'');
function localMatches(q,docs){
 const word=localNorm(q),hits=[];
 if(!word)return hits;
 for(const d of docs){
  for(const [loc,t,how] of d.parts){
   const ref=d.key+'#'+loc;
   const pos=t.toLowerCase().indexOf(q.toLowerCase());
   if(pos<0&&localNorm(ref)!==word&&!localNorm(t).includes(word))continue;
   const start=Math.max(0,pos-52),end=start+Math.max(168,q.length+84);
   const label=(d.state==='part'?' · 部分材料':'')+(how==='ocr'||d.review?' · 回原件核字':'');
   hits.push('<article class="locHit"><strong>'+h(ref+label)+'</strong> '+hit(archiveRoute(d.id),h(d.title),'more')+
    '<p>'+h((start?'…':'')+t.slice(start,end)+(end<t.length?'…':''))+'</p>'+
    '<details><summary>核对页段及版本</summary><p>'+h(t)+'</p><small>'+h(d.scope)+'　SHA-256　'+h(d.sha256)+'</small></details></article>');
   if(hits.length===40)return hits;
  }
 }
 return hits;
}
async function readPrivate(file){
 if(file.size>128*1024*1024)throw new Error('索引过大，请核对文件版本。');
 const bytes=await file.arrayBuffer();
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 if(hash!==archive.hash&&hash!==DR.previous)throw new Error('版本与本页不匹配。可用同包的离线 index.html 检索。');
 return new TextDecoder('utf-8',{fatal:true}).decode(bytes).trim().split('\n').map(line=>JSON.parse(line));
}
let readSerial=0;
function bindLocal(){
 const input=$('#arcFile'),form=$('#arcQuery'),msg=$('#arcMsg'),out=$('#arcHits');
 function clearLocal(){readSerial++;localDocs=null;input.value='';form.reset();out.innerHTML='';msg.textContent='已清除本机索引。';$('.localBox summary').textContent='编写组 · 在本机检索全文'}
 $('#arcClear').onclick=clearLocal;
 input.onchange=async()=>{
  const file=input.files[0];if(!file)return;
  const serial=++readSerial;
  localDocs=null;out.innerHTML='';msg.textContent='正在核对索引版本…';
  try{
   const docs=await readPrivate(file);
   if(serial!==readSerial)return;
   localDocs=docs;msg.textContent='已校验 '+docs.length+' 份文档。'+(docs.length===archive.docs.length?'试搜“L615#P0147”或“L513#B0014”。':'首轮索引未含新入库的两份报告、附件和指标文档。');
   $('.localBox summary').textContent='编写组 · 在本机检索全文　已载入 '+docs.length+' 份文档';
  }catch(err){if(serial===readSerial)msg.textContent=err.message}
 };
 form.onsubmit=e=>{
  e.preventDefault();out.innerHTML='';
  if(!localDocs){msg.textContent='请先选择本地索引。';return}
  const q=form.querySelector('input').value.trim();
  if(!q){msg.textContent='请输入正文关键词或页段编号。';return}
  const found=localMatches(q,localDocs);
  msg.textContent=found.length===40?'显示前 40 个匹配页段，缩小关键词或使用离线包浏览全部。':'匹配 '+found.length+' 个页段。引用前请核对原件。';
  out.innerHTML=found.join('');
 };
}
function archivePage(){
 const v=k=>params.get(k)||'', q=v('q').trim(), words=q.split(/\s+/).map(fmt).filter(Boolean);
 const view=v('view'), filters={'':'全部',need:'待补件',priority:'优先补件',missing:'缺正文',part:'部分材料',pdf:'有 PDF',text:'网页与文本',review:'重点核字'};
 const matches=(r,k)=>k==='priority'?r.need&&filePriority(r.id)<5:k==='need'?!!r.need:k==='review'?r.documents.some(d=>d.review||d.ocr):
  k==='pdf'?r.documents.some(d=>d.type==='pdf'):!k||fileState(r.id)===k;
 const exact=archives.find(r=>fmt(r.id)===fmt(q));
 const pool=archives.filter(r=>(!v('src')||v('src')===r.source)&&(!v('cat')||v('cat')===r.category)&&
  (!v('ch')||r.sections.some(s=>s.split('.')[0]===v('ch')))&&
  (exact?r.id===exact.id:words.every(w=>(bag.get(r.id)||issueIndex.get(r.id)||'').includes(w)||fmt(r.need).includes(w)||r.documents.some(d=>fmt(d.key).includes(w)))));
 current=pool.filter(r=>matches(r,view));
 const size=15,m=Math.ceil(current.length/size),n=Math.max(1,Math.min(m,parseInt(v('page'))||1));
 const change=(o,label,cls='')=>hit('archive',label,cls,{...Object.fromEntries(params),page:'',...o});
 const count=k=>pool.filter(r=>matches(r,k)).length;
 const tabs='<div class="arcTabs">'+join(Object.keys(filters),k=>change({view:k},filters[k]+' <small>'+count(k)+'</small>',view===k?'chosen':''))+'</div>';
 const select='<div class="selects">'+pick('cat','全部类别',['资讯',...families],v('cat'))+
  pick('src','全部资讯源',sources.map(s=>s.id),v('src'),id=>feeds.get(id).name)+
  pick('ch','前版资料章节',chapters,v('ch'),c=>'前版第 '+c+' 章')+hit('archive','重置','more')+'</div>';
 const stats=[[archives.length,'条编目',''],[archive.docs.length,'份 Markdown',''],[sourceCount,'份 PDF 原件','pdf'],[archives.filter(r=>r.need).length,'条待补','need']];
 const intro='<div class="arcHero"><div class="overline">OPEN SOURCE ATLAS　/　'+h(archive.date)+'</div><h1>全文库与补件</h1>'+
  '<p>从书目或刊期追到原件。公开目录展示来源和保存进度，编写组可在本机检索正文。</p>'+
  '<div class="arcStats">'+join(stats,([val,t,k])=>hit('archive','<b>'+val.toLocaleString('zh-CN')+'</b>'+t,'',{view:k}))+'</div></div>';
 const pager=m>1?'<div class="pager">'+(n>1?change({page:n-1},'上一页'):'')+
  join(distinct([1,n-1,n,n+1,m]).filter(i=>i>0&&i<=m).sort((a,b)=>a-b),i=>change({page:i},i,i===n?'chosen':''))+
  (n<m?change({page:n+1},'下一页'):'')+'</div>':'';
 const note=['need','priority','part','missing'].includes(view)?'按优先级和关联小节数排列。请提供原件、可用的原文链接或获准查阅的副本，并注明编号。受限材料请交编写组，勿公开上传。':
  '一个编号可对应多份分册。部分材料与 PDF 原件可能重叠。保存状态与事实核验分开，检索命中不代表案例已通过核查。';
 return wrap(bread([['library','资料库']],'全文库')+intro+localBox()+newsSearch(q,'按编号、标题、机构、作者或 DOI 搜目录')+tabs+select+
  '<p class="newsHint">'+note+'</p><div class="results"><strong>'+current.length+' 条记录</strong>'+
  (current.length?button('export',icon('download',16)+' 导出当前清单 JSON','bare'):'')+'</div>'+
  (current.length?join(current.slice((n-1)*size,n*size),archiveLine):'<p class="newsHint">此条件下没有记录。'+hit('archive','查看全部','more')+'</p>')+pager,'reading');
}

function library(){
 const v=k=>params.get(k)||'', q=v('q').trim(),tokens=q.split(/\s+/).map(fmt).filter(Boolean);
 const exact=fmt(q), valid=s=>tokens.every(t=>s.includes(t)), kw=x=>valid(fmt(x));
 const relevant=items.filter(x=>q&&kw([x.key,x.name,x.eq,x.q,x.definition].join(' '))).sort((a,b)=>Number(fmt(b.name).includes(exact))-Number(fmt(a.name).includes(exact)));
 const sc=S.has(q)?[S.get(q)]:sections.filter(x=>q&&kw([x.id,x.title,x.question,x.chapterTitle].join(' ')));
 const strategic=strategyIndex.filter(([n,title])=>q&&(
   /^\d+\.\d+$/.test(q)?title.startsWith(q+'　'):
   kw(title+' '+(n==='1'?'三篇九章 印刷本 100 页 COSP-20261226-100 决策 基金会版':''))
 ));
 const matches=bookSections.filter(s=>q&&(/^\d+\.\d+$/.test(q)?q===s.id:kw(s.id+' '+s.title)));
 const exactId=records.find(r=>fmt(r.id)===exact||(r.pcode&&fmt(r.pcode)===exact)||(r.doi&&fmt(r.doi)===exact));
 const ranked=r=>[r.id,P.get(r.id)?.key,r.doi,r.title].some(x=>fmt(x)===exact)?5:fmt(r.title).includes(exact)?4:fmt(r.author).includes(exact)?3:2;
 current=records.filter(r=>(!v('family')||v('family')===r.family)&&(!v('level')||v('level')===r.level)&&(!v('kind')||v('kind')===r.kind)&&(!v('ch')||r.sections.some(s=>s.split('.')[0]===v('ch')))&&(!v('sec')||r.sections.includes(v('sec')))&&(!v('saved')||memo.has(r.id))&&(exactId?r.id===exactId.id:S.has(q)?r.sections.includes(q):I.has(q.toUpperCase())?r.related.includes(q.toUpperCase()):valid(bag.get(r.id))));
 if(v('sort')==='year')current.sort((a,b)=>(parseInt(b.year)||0)-(parseInt(a.year)||0));else if(q)current.sort((a,b)=>ranked(b)-ranked(a));
 const m=Math.ceil(current.length/12),n=Math.max(1,Math.min(m,parseInt(v('page'))||1));
 const change=(o,t,active=false)=>hit('library',t,active?'chosen':'',{...Object.fromEntries(params),page:'',...o});
 const f='<div class="filters">'+join(['',...families],k=>change({family:k,saved:''},(k||'全部资料')+' <small>'+records.filter(r=>!k||r.family===k).length+'</small>',!v('saved')&&v('family')===k))+change({saved:1,family:''},icon('bookmark',16)+'书架 '+memo.size,!!v('saved'))+'</div>';
 const select='<div class="selects">'+pick('kind','全部类型',distinct(records.map(x=>x.kind)),v('kind'))+pick('ch','前版资料章节',chapters,v('ch'),k=>'前版第 '+k+' 章')+
 pick('level','查阅层次',distinct(records.map(x=>x.level)),v('level'))+pick('sort','默认排序',['year'],v('sort'),()=>'年份从新到旧')+hit('library','重置','more')+'</div>';
 const focus=!v('saved')&&(matches.length||strategic.length||relevant.length||sc.length)?'<div class="matches">'+
 (matches.length?'<b>五篇十六章</b>'+tags(matches.slice(0,5),currentTag):'')+
 (strategic.length?'<b>三篇九章</b>'+tags(strategic.slice(0,5),([n,title])=>strategyLink(n,h(title)+' · '+n+' 页','tag')):'')+
 (relevant.length?'<b>相关知识</b>'+tags(relevant.slice(0,8).map(x=>x.key),ik):'')+
 (sc.length?'<b>前版资料索引</b>'+tags(sc.slice(0,3).map(x=>x.id),sk):'')+'</div>':'';
 return wrap(plain('资料库','检索研究、法规和项目记录。每条资料标注查阅层次、适用范围与引用限制。','LIBRARY')+bookLinks()+search(q)+StoryDesk.refs('q',q)+newsMatches(q,tokens)+dataRelated(q)+f+select+
 (v('sec')?change({sec:''},'前版资料索引 '+h(v('sec'))+' ×')+relatedReading([v('sec')]):'')+focus+
 '<div class="results"><strong>'+current.length+' 条结果</strong>'+(v('saved')?'<span>书架只保存在当前浏览器</span>':'')+(current.length?button('export',icon('download',16)+' 导出 JSON','bare'):'')+'</div>'+
 (current.length?list(current.slice((n-1)*12,n*12)):empty(v('saved')&&!memo.size?'点击资料右侧的书签图标，把想读的资料收到书架。':undefined))+
 (m>1?'<div class="pager">'+(n>1?change({page:n-1},'上一页'):'')+join(distinct([1,n-1,n,n+1,m]).filter(i=>i>0&&i<=m).sort((a,b)=>a-b),i=>change({page:i},i,i===n))+(n<m?change({page:n+1},'下一页'):'')+'</div>':''),'reading');
}
function neighbors(x){
 const related=new Set(links.filter(l=>l.item===x.key).map(l=>l.id));
 return items.filter(y=>y!==x).map(y=>({y,ids:links.filter(l=>l.item===y.key&&related.has(l.id)).map(l=>l.id)})).filter(a=>a.ids.length).sort((a,b)=>b.ids.length-a.ids.length);
}
function graph(x){
 const others=neighbors(x).slice(0,8);
 const a=others.map(({y,ids},j)=>{
  const theta=(j/others.length)*Math.PI*2-Math.PI/2;
  return {y,ids,X:50+33*Math.cos(theta),Y:50+37*Math.sin(theta)};
 });
 return '<div class="relation"><div class="diagram"><svg aria-hidden="true" viewBox="0 0 600 420" preserveAspectRatio="none">'+
 join(a,({X,Y,ids})=>'<line x1="300" y1="210" x2="'+6*X+'" y2="'+4.2*Y+'" stroke="#7ba8ff" opacity=".65" stroke-width="'+(1+ids.length*.45)+'" />')+'</svg>'+
 join(a,({y,X,Y,ids})=>'<a href="#/map/'+y.key+'" class="bubble" style="left:'+X+'%;top:'+Y+'%" title="'+h(y.name+' · 共读 '+ids.length+' 条')+'"><span>'+h(y.name)+'</span> <b>'+ids.length+'</b></a>')+
 hit('item/'+x.key,h(x.name),'bubble centerNode')+'</div><div class="graphSide"><div class="overline">RELATED KNOWLEDGE</div><h2>'+h(x.name)+'</h2><p>'+h(x.definition||x.q)+'</p>'+hit('item/'+x.key,'阅读条目与配读资料 '+arrow,'btn')+
 '<p class="caption">连线表示两个条目引用相同的资料，数字是共读篇数。选外围条目切换中心，最多显示八项。</p></div></div>';
}
function atlas(id){
 const x=I.get(id)||I.get('C57');
 return wrap(plain('知识图谱','沿着相同的参考资料，看看不同的概念与学理怎样联系起来。','KNOWLEDGE MAP')+
 graph(x)+'<details class="inspect"><summary>查看与“'+h(x.name)+'”共读的具体资料</summary>'+join(neighbors(x),({y,ids})=>'<div class="relatedRow">'+ik(y.key)+join(ids,id=>hit('record/'+id,id,'more'))+'</div>')+'</details>'+block('知识条目','<div class="selects"><input type="search" id="filterI" placeholder="筛选名称或编号" aria-label="筛选名称或编号">'+pick('typ','全部类别',types,'')+pick('ch','前版资料章节',chapters,'',k=>'前版第 '+k+' 章')+'</div><div id="ig"></div>',hit('chapters','按章阅读 '+arrow,'more')));
}
function drawItems(){
 const q=fmt($('#filterI').value),typ=$('[name=typ]').value,ch=$('[name=ch]').value;
 let a=items.filter(x=>(!typ||x.typ===typ)&&(!ch||x.s.split('.')[0]===ch)&&fmt(x.key+x.name+x.eq+x.definition).includes(q));
 $('#ig').innerHTML=a.length?'<div class="igrid">'+join(a,x=>'<div class="inode"><div class="meta">'+h(x.typ)+' · '+(S.has(x.key)?'前版资料号 ':'')+x.key+'</div>'+
 hit('item/'+x.key,h(x.name),'refTitle')+hit('map/'+x.key,icon('graph',18)+' 查看关联','more')+'</div>')+'</div>':empty('未匹配到条目，可尝试更短的关键词。');
}
const propose=(action,ref,label='提交建议',cls='ghost')=>hit('propose',h(label)+arrow,cls,{action,ref});
function itemPage(x){
 const groupList=gs=>'<div class="list">'+join(gs,y=>line(R.get(y.id),y.role))+'</div>';
 const more=distinct([...x.additionalResearch,...x.additionalEvidence]);
 const near=neighbors(x).slice(0,8);
 return wrap(bread([['map','知识图谱']],x.key)+plain(x.name,x.eq,x.typ+'   /   '+(S.has(x.key)?'前版资料号 ':'')+x.key)+(x.q?'<h2 class="question">'+h(x.q)+'</h2>':'')+
 '<div class="definition">'+h(x.definition||x.disc)+'</div>'+(x.disc&&x.definition?'<p>'+h(x.disc)+'</p>':'')+
 tags([x.s],sk)+(x.seeAlso.length?'<div class="tags">联读 '+join(x.seeAlso,ik)+'</div>':'')+
 '<div class="buttons">'+companionLink(x.key,x.typ==='综合应用'?'阅读同题综合论述':'阅读合订本释义')+hit('map/'+x.key,'在图谱中查看','ghost')+propose('补充证据',x.key,'补充资料','btn')+'</div>'+
 relatedReading([x.s])+
 block('经典研究','<p class="caption">经典研究和直接配读有交叉，两组共 '+x.nDistinct+' 条不同资料。查阅层次为“题录”或“题录导读”的资料需要回到原文核验。</p>'+groupList(x.classic))+
 block('直接配读',groupList(x.direct))+(more.length?block('补充研究与原件',list(more.map(id=>R.get(id)))):'')+
 (near.length?block('共读资料的条目',join(near,({y,ids})=>'<div class="relatedRow">'+ik(y.key)+join(ids,id=>hit('record/'+id,id,'more'))+'</div>')):'')
 ,'reading');
}
function chaptersPage(){
 if(!primer||params.get('edition')==='247')return legacyIndex();
 const card=ch=>panel(ch.title,
   '<div class="tags">'+proseLink(chapterPath(ch.n,ch.page),'章图 · 第 '+ch.page+' 页','tag')+
   proseLink(chapterPath(ch.n,ch.method),'基本原理与方法 · 第 '+ch.method+' 页','tag')+'</div>'+
   join(ch.sections,s=>proseLink(chapterPath(ch.n,s.page),'<span>'+h(s.id+'　'+s.title)+'</span><small class="more">第 '+s.page+' 页 '+next+'</small>','chapter'))+
   '<details class="inspect"><summary>查阅本章选材与出处</summary>'+
   join(ch.sections,s=>'<div class="relatedRow"><strong>'+h(s.id)+'</strong>'+join(s.related,sk)+'</div>')+'</details>');
 return wrap(plain('按章阅读','《开源通识读本》现行评审稿　'+bookSummary(),primer.edition)+
 '<div class="buttons">'+proseLink('index.html',icon('book')+'五篇十六章目录','btn')+strategyLink(0,'三篇九章印刷本 · 100 页')+
 proseLink('introduction.html','认识开源的基本原理与方法')+proseLink('shelf.html','榕下书架')+oldIndex()+'</div>'+
 '<p class="caption">点选节题进入正文。各章的选材与出处按主题关联前版资料索引，前后两版的节号可能不同。</p>'+
 join(bookParts,(part,i)=>block(h(part.title),join(part.chapters,card),proseLink('part'+(i+1)+'.html','篇图 '+arrow,'more')))+
 block('卷末联读','<div class="buttons">'+proseLink('conclusion.html','结论 · 开源与人类创新组织方式的演化')+
 proseLink('afterword2.html','后记二 · 从协作网络看开源')+
 proseLink('afterword2.html#p304','五种网络各能说明什么')+proseLink('afterword2.html#p305','从网络的位置，到作出选择的能力')+'</div>'),'reading');
}
function legacyIndex(){
 return wrap(plain('前版资料索引','保留原有 '+sections.length+' 节的选材、案例和引用关系。节号沿用前版，查阅新版请按题名进入正文。','SOURCE INDEX · 247')+
 '<div class="buttons">'+(primer?hit('chapters','新版读本 · '+bookSections.length+' 节','btn'):'')+
 '<a class="ghost" href="cases/index.html">前版案例与出处</a>'+hit('archive','全文库与补件','ghost')+'</div>'+
 join(parts,(part,i)=>block('第'+['一','二','三','四','五'][i]+'篇　'+h(part),join(chapters.filter(k=>sections.find(s=>s.chapter===k).part===part),k=>{
   const a=sections.filter(s=>s.chapter===k);
   return panel('第 '+k+' 章　'+a[0].chapterTitle,join(a,x=>hit('section/'+x.id,'<span>'+x.id+'　'+h(x.title)+'</span>'+next,'chapter')));
 }))) ,'reading');
}
function sectionPage(x){
 const sectionFeeds=sources.filter(s=>issues.some(r=>r.source===s.id&&issueSections(r).includes(x.id)));
 const all=records.filter(r=>r.sections.includes(x.id));
 const leading=distinct([...x.priorityNew,...x.primary,...x.policy.map(id=>policies.find(p=>p.key===id)?.id)]).filter(z=>R.has(z));
 const rest=all.filter(r=>!leading.includes(r.id)),seq=sections.indexOf(x),adj=k=>sections[k];
 return wrap(bread([['chapters?edition=247','前版资料索引']],x.id)+plain(x.title,x.question,'前版资料索引   /   '+x.id)+
 relatedReading([x.id])+
 tags([...x.groups,...x.extended],ik)+
 '<div class="buttons"><a class="ghost" href="cases/index.html#s'+x.id.replace('.','-')+'">前版案例与出处</a>'+companionLink(x.id,'同题综合论述')+
 (x.id==='8.1'?companionLink('T41','信息不对称与信号传递'):'')+hit('library','筛选相关资料 · '+all.length+' 条','btn',{sec:x.id})+propose('补充证据','前版资料索引 '+x.id,'补充资料')+'</div>'+
 StoryDesk.refs('sec',x.id)+
 (sectionFeeds.length?block('相关资讯源',tags(sectionFeeds,s=>hit('news',h(s.name),'tag',{source:s.id,sec:x.id})),hit('news','按刊期查找 '+arrow,'more',{sec:x.id})):'')+
 (leading.length?block('优先查阅',list(leading.map(id=>R.get(id)))):'')+
 (rest.length?block('相关研究与材料',list(rest)):'')+
 '<div class="rowHead">'+(adj(seq-1)?hit('section/'+adj(seq-1).id,'上一条索引 '+adj(seq-1).id,'more'):'')+(adj(seq+1)?hit('section/'+adj(seq+1).id,'下一条索引 '+adj(seq+1).id+arrow,'more'):'')+'</div>','reading');
}
const dt=(k,v)=>v?'<div><dt>'+h(k)+'</dt><dd>'+h(v)+'</dd></div>':'';
// Dedicated reading room for source material. It has no chapter or narrative assignments.
const DS=window.CATALOG.datasets, DR=DS.registry, tablesByKey=group(DR.files,'key'), directions=group(DR.directions);
const dataRoute='topic/data';
const datap=(name,fallback='')=>params.get(name)||fallback;
const datago=(tab,label,cls='',opts={})=>hit(dataRoute,label,cls,{tab,...opts});
const dataEntry=()=>hit(dataRoute,'<div><small>GOSD　 /　 COSD　 /　 OpenDigger</small><strong>数据与指标库</strong>'+
 '<span>核对两份年度报告，查阅指标口径与仓库月度数据。</span></div><b>进入专题 '+arrow+'</b>','dataEntry');
const datatabs=[['','来源与底表'],['metrics','指标字典'],['monthly','仓库月度数据'],['models','模型索引'],['verify','核对数据']];
const groupNames={G:'OSDI 候选指标',C:'中国观察量',O:'OpenDigger 月度指标'};
const dataBack=(tab,opts={})=>datago(tab,'清除筛选','more',opts);
const dataQuery=(...s)=>datap('q').trim().split(/\s+/).map(fmt).every(q=>fmt(s.join(' ')).includes(q));
const dataResult=(label)=>'<div class="results"><strong>'+h(label)+'</strong>'+
  (current.length?button('export',icon('download',16)+' 导出当前结果','bare'):'')+'</div>';
const dataNo=()=>'<p class="dzBlank">没有相符的记录。可调整条件或清除筛选。</p>';
function dataRef(ref){
 const [key,part]=ref.split('#P'),id=key.split('-')[0];
 const caption=part&&key===id?' · 印刷第 '+(Number(part)-(key==='L614'?24:17))+' 页':'';
 return hit('record/'+id,h(ref+caption),'tag');
}
const publicTable=k=>{
 const r=tablesByKey.get(k);
 return r.url?ext(r.url,h(k+' '+r.name)+' ↗','tag'):datago('',h(k+' '+r.name),'tag',{table:k});
};
function dataPage(){
 const t=datap('tab'),tab=datatabs.some(x=>x[0]===t)?t:'';
 const top=bread([['topics','专题导读']],'数据与指标库')+
  '<header class="dzHeader"><div><div class="overline">OPEN SOURCE ATLAS　/　DATA</div><h1>数据与指标库</h1>'+
  '<p>读本的数据案例和数据故事只从这三项来源取证。先查版本、统计期与口径，再回到原表核数。</p></div>'+
  '<aside><small>归档于 '+h(DR.date)+'</small>'+hit('stories','读数据故事 '+arrow,'ghost')+hit('archive','在本机检索全文 '+arrow,'ghost')+'</aside></header>'+
  '<div class="dzTabs" aria-label="专题栏目">'+join(datatabs,([k,text])=>datago(k,text,k===tab?'chosen':''))+'</div>';
 const body=tab==='metrics'?metricsView():tab==='monthly'?monthlyView():tab==='models'?modelsView():tab==='verify'?verifyView():sourcesView();
 return wrap(top+body+'<div class="dzFoot">定位码中的 P 表示从封面起算的 PDF 物理页，B 表示归档段落。图表和估算请回查存档原件。'+
   ext(base+'/tree/main/research/library/data','查看取证规则 '+arrow,'more')+'</div>','dz');
}
function sourcesView(){
 const sources=[
  ['L614','GOSD','全球开源发展报告','中文精要版 v1.12 · 科协版','常规统计期为 2025 年 7 月至 2026 年 6 月。另列的模型快照按各表日期查阅。','166 页 · 1 份数据包','G'],
  ['L615','COSD','中国开源发展报告','精要版 v1.0 · 电子查阅版','国内常规实测至 2026 年 11 月底。全年测算含 12 月估计。按 12 月 9 日送审版定位。','152 页 · 1 份数据包 · 37 页附件','C'],
  ['L616','OpenDigger','开源数据与指标服务','官方说明与仓库快照','按平台和仓库保存月值。各序列覆盖时段不同，缺失月份留空。首次收录 7 个仓库。','14 份文档 · 54 份 JSON','O']
 ];
 const chosen=tablesByKey.get(datap('table'));
 current=chosen?[chosen]:DR.files;
 const nav=[['metrics','29 + 18 + 8','候选指标、观察量与月度指标'],['monthly','5,263','条月度读数'],['models','889','个模型版本与 8 期百强榜'],['verify','6','组原表与页码对照']];
 return '<div class="dzGrid">'+join(sources,([id,code,title,edition,note,amount,type])=>{
  const r=R.get(id),url=code==='OpenDigger'?'https://github.com/X-lab2017/open-digger':r.url;
  return '<article class="dzCard"><div class="dzCap"><b>'+code+'</b><span>'+id+' / '+h(r.source)+'</span></div><h2>'+title+'</h2><strong>'+edition+'</strong><p>'+note+'</p>'+
    '<small>'+amount+'</small><div class="buttons">'+hit('record/'+id,'查看档案','ghost')+datago('metrics','查指标 '+next,'more',{family:type})+'</div>'+
    '<div class="dzVersion">'+ext(r.url,'原始来源 ↗','more')+ext(url+'/tree/'+DR.heads[code],'仓库版本 '+DR.heads[code].slice(0,8),'more')+'</div></article>';
 })+'</div><div class="dzStats">'+join(nav,([k,n,label])=>datago(k,'<strong>'+n+'</strong><span>'+label+' '+next+'</span>'))+
 '</div><div class="dzIntro"><h2>报告底表</h2><p>有公开版本的表可直接打开。其余表按下列路径在编写组资料包的 Data 目录内查找。G04 与 C11、G05 与 C07 分别共用一份底表。</p></div>'+
 dataResult(current.length+' 个底表入口')+(chosen?datago('','显示全部底表','more'):'')+
 '<div class="dzFiles">'+join(current,r=>'<details'+(chosen?' open':'')+'><summary><b>'+h(r.key)+'</b> '+h(r.name)+'<span>'+r.rows.toLocaleString('zh-CN')+' 行</span></summary>'+
 '<p>'+hit('record/'+r.source,h(r.source),'more')+'　Data/'+(r.source==='L614'?'GOSD':'COSD')+'/'+h(r.path)+'</p><code>SHA-256　'+h(r.sha256)+'</code>'+
 (r.url?ext(r.url,'打开固定版本 ↗','more'):'<small>随刊数据包</small>')+'</details>')+'</div>'+
 '<details class="dzAttach"><summary>核对原始附件指纹</summary>'+join(DR.attachments,a=>'<p>'+dataRef(a.id)+' '+h(a.name)+'<code>SHA-256　'+h(a.sha256)+'</code></p>')+'</details>';
}
function metricsView(){
 const family=datap('family'),dim=datap('dim'),status=datap('status');
 const dimTitle=k=>directions.get(k).name;
 current=DS.metrics.filter(m=>(!family||m.group===family)&&(!dim||m.dims.includes(dim))&&(!status||m.status===status)&&
  dataQuery(m.id,m.name,m.note,m.status,m.role,m.unit,m.ref,m.stage,m.calendar,m.quality,groupNames[m.group],m.dims.join(' '),...m.dims.map(k=>directions.get(k).pillar+' '+dimTitle(k))));
 const controls=newsSearch(datap('q'),'搜索指标名、代码、方向或口径')+
  '<div class="selects">'+pick('family','全部来源',Object.keys(groupNames),family,k=>groupNames[k])+pick('dim','报告的十个方向',[...directions.keys()],dim,dimTitle)+
  pick('status','全部状态',distinct(DS.metrics.map(m=>m.status)),status)+dataBack('metrics')+'</div>';
 return '<div class="dzIntro"><h2>指标字典</h2><p>两份报告共用 29 项 OSDI 候选指标。中国报告另列 18 项观察量，按原表关联到十个方向。8 项 OpenDigger 指标按仓库查阅。建议口径不能当作实测值。</p></div>'+
  controls+dataResult(current.length+' 条口径')+(current.length?'<div class="dzPairs">'+join(current,m=>{
   const d=m.dims.map(k=>directions.get(k).pillar+' · '+dimTitle(k)).join(' / ');
   return '<article class="dzItem"><div class="dzCap"><b>'+h(m.id)+'</b>'+pill(m.status)+'</div><h3>'+h(m.name)+'</h3><small>'+h(groupNames[m.group]+'　·　'+m.role)+'</small>'+
   (d?'<p>'+h(d)+'</p>':'')+'<p>'+h(m.note)+'</p><p class="dzUnit">'+(m.group==='G'?'拟议单位':'单位与口径')+'　'+h(m.unit)+'</p>'+
   (m.stage?'<details><summary>年度条件与核查提示</summary><p>'+h([m.stage,m.calendar,m.quality].join('。'))+'</p></details>':'')+
   '<div class="tags">'+dataRef(m.ref)+(m.group==='O'?ext(m.url,'指标原文 ↗','tag')+datago('monthly','查看月值 '+next,'tag',{metric:m.id}):
    publicTable(m.table)+pill('数据行 '+m.row)+(m.group==='G'?publicTable('C01'):publicTable('C03')))+'</div></article>';
  })+'</div>':dataNo());
}
function monthlyView(){
 const metrics=DS.metrics.filter(x=>x.group==='O'),repos=distinct(DS.monthly.map(r=>r.repo));
 const repo=repos.includes(datap('repo'))?datap('repo'):'github/pytorch/pytorch';
 const m=metrics.find(r=>r.id===datap('metric'))||metrics[0];
 const row=DS.monthly.find(r=>r.repo===repo&&r.metric===m.id);
 const intervals=[['report','全球报告年度 · 2025.07–2026.06'],['all','所有已存月份']];
 for(let y=2026;y>=2015;y--)intervals.push([String(y),y===2026?'2026 年 · 至 11 月':y+' 年']);
 const span=intervals.some(x=>x[0]===datap('period'))?datap('period'):'report';
 const select=(name,label,entries,selected)=>'<select name="'+name+'" aria-label="'+label+'">'+join(entries,([v,t])=>option(v,t,selected))+'</select>';
 const pickers='<div class="selects">'+select('repo','平台与仓库',repos.map(x=>[x,x]),repo)+select('metric','月度指标',metrics.map(x=>[x.id,x.name]),m.id)+select('period','时间范围',intervals,span)+'</div>';
 const url='https://oss.open-digger.cn/'+repo+'/'+m.id+'.json';
 const prefix='<div class="dzIntro"><h2>OpenDigger 月度快照</h2><p>按平台、仓库和月份查找。保留下载时的数值，最晚收至 2026 年 11 月。缺月用空格标记，已记录的零值照原样显示。</p></div>'+
  pickers+'<h3>'+h(repo)+'　'+h(m.name)+'</h3><p class="dzNote">'+h(m.note)+' '+ext(m.url,'查看定义 ↗','more')+'</p>';
 current=[];
 if(!row)return prefix+'<p class="dzBlank">本次未取到该仓库的此项序列，无法判断各月数值。请改选仓库或指标。</p>';
 const months=Object.keys(row.months).sort();
 const first=span==='report'?'2025-07':span==='all'?months[0]:span+'-01';
 const end=span==='report'?'2026-06':span==='all'?months.at(-1):span==='2026'?'2026-11':span+'-12';
 const cells=[];
 for(let k=first;k<=end;){
  let v=row.months[k];
  cells.push([k,v]);
  if(v!==undefined)current.push({source:'L616',repo,metric:m.id,unit:m.unit,month:k,value:v,url,sha256:row.sha256,date:DR.date});
  const [y,n]=k.split('-').map(Number);
  k=n===12?(y+1)+'-01':y+'-'+String(n+1).padStart(2,'0');
 }
 const max=Math.max(...current.map(x=>x.value),1e-8);
 return prefix+dataResult(current.length+' / '+cells.length+' 个月有记录 · 单位为'+m.unit)+
  (current.length?'<div class="dzBars">'+join(cells,([k,v])=>'<div><time>'+k+'</time><span>'+(v===undefined?'':'<i style="width:'+100*v/max+'%"></i>')+'</span><b>'+(v===undefined?'缺值':v.toLocaleString('zh-CN',{maximumFractionDigits:10}))+'</b></div>')+'</div>':
  '<p class="dzBlank">所选期间没有记录。'+datago('monthly','查看此序列全部月份','more',{repo,metric:m.id,period:'all'})+'</p>')+
  '<div class="dzSource">此序列已存 '+months[0]+' 至 '+months.at(-1)+' 的 '+months.length+' 个月份。平台不同的同名仓库分别保存。'+
  '<code>SHA-256　'+row.sha256+'</code>'+ext(url,'查看上游 JSON（可能更新）↗','more')+'　'+dataRef(m.ref)+'</div>';
}
function modelsView(){
 const ranking=datap('view')==='rank',view=ranking?'rank':'grade';
 const month=DS.rankmonths.find(x=>x.month===datap('month'))||DS.rankmonths[5];
 const switcher='<div class="dzTabs small">'+datago('models','OpenGauge 分级',ranking?'':'chosen')+datago('models','ModelRank 百强',ranking?'chosen':'',{view:'rank'})+'</div>';
 const caption=ranking?'按 2026 年 1–8 月的各月名次查找版本。只在 6 月显示已核对的冻结分值与派生数。':'2026 年 11 月 11 日快照。按版本计，L 表示训练材料，O 表示许可。13 个版本的分项与等级仍需复核，保留原表记录。';
 const head='<div class="dzIntro"><h2>模型版本索引</h2><p>'+caption+'</p></div>'+switcher+newsSearch(datap('q'),'输入完整或部分模型标识');
 const opts=Object.fromEntries(params);
 const filters=ranking?'<select name="month" aria-label="月榜">'+join(DS.rankmonths,x=>option(x.month,x.month,month.month))+'</select>':
   pick('grade','全部等级',distinct(DS.models.map(x=>x.grade)).sort(),datap('grade'))+pick('place','全部发布地',distinct(DS.models.map(x=>x.place)),datap('place'))+
   pick('task','全部任务',distinct(DS.models.map(x=>x.task)),datap('task'))+pick('review','全部状态',['check'],datap('review'),()=>'分项待复核');
 const controls='<div class="selects">'+filters+dataBack('models',{view})+'</div>';
 const tableKeys=ranking?(month.month==='2026-06'?['C12','C11','G04']:['C12']):['C08','C07','C09','G05'];
 const refs='<div class="tags">'+join(tableKeys,publicTable)+'</div>';
 const june=ranking&&month.month==='2026-06';
 current=ranking?month.ids.map((id,i)=>({id,position:i+1,...(june?DS.modelrank[i]:{}),month:month.month,source:'L615',tables:tableKeys})).filter(x=>dataQuery(x.id)):
  DS.models.filter(x=>dataQuery(x.id,x.grade,x.task,x.place)&&['grade','place','task'].every(k=>!datap(k)||datap(k)===x[k])&&
    (datap('review')!=='check'||x.check)).map(x=>({...x,ref:'L615-OpenGauge#P'+String(x.page).padStart(4,'0'),date:'2026-11-11',tables:tableKeys}));
 const per=16,count=Math.ceil(current.length/per),page=Math.max(1,Math.min(count,parseInt(datap('page'),10)||1));
 const jump=(i,label)=>datago('models',label,i===page?'chosen':'',{...opts,page:i});
 const pages=count<=1?'':'<div class="pager">'+(page>1?jump(page-1,'上一页'):'')+
 join(distinct([1,page-1,page,page+1,count]).filter(i=>i>=1&&i<=count).sort((a,b)=>a-b),i=>jump(i,i))+(page<count?jump(page+1,'下一页'):'')+'</div>';
 return head+controls+refs+dataResult(current.length+' 个版本')+(current.length?
 '<div class="dzModels">'+join(current.slice((page-1)*per,page*per),x=>'<article><b>'+h(ranking?'#'+x.position:x.grade)+'</b><div><strong>'+h(x.id)+'</strong><p>'+
   (ranking?month.month+'　'+(june?'ModelRank '+h(x.score)+' 分　派生数 '+h(x.derivatives):'按原月表名次'):
    h(x.place+'　·　'+x.task)+(x.check?'<em>分项待复核</em>':''))+'</p></div>'+
   (ranking?pill('C12 · '+x.month):dataRef(x.ref))+'</article>')+'</div>'+pages:dataNo());
}
function verifyView(){
 const formula={
  active:'基期设为 100，本期 ÷ 基期 × 100 = 109.3。',
  accounts:'地区基准加国内平台净补充，估计合计 387.1 万账号。',
  oh:'2026 年三个月合计 ÷ 上年同期合计 × 100 ≈ 136.6。基期为 100。',
  flow:'五项合计 10,943 对，其中中国占比为 5,888 ÷ 10,943 ≈ 53.8%。',
  gauge:'依次筛选 O ≥ 2、L ≥ 3，得到两层子集。三个计数不能相加。',
  rank:'以完整模型标识匹配六月冻结表，再按同月百强表核对名次。'
 };
 current=DS.facts.map(f=>({...f,method:formula[f.id]}));
 return '<div class="dzIntro"><h2>原表与页码对照</h2><p>以下六组保留原始读数、计算方法和适用范围。点击表号可查底表，定位码可在编写组全文包中检索。</p></div>'+
 dataResult(current.length+' 组核对记录')+'<div class="dzPairs">'+join(current,f=>'<article class="dzItem"><div class="dzCap"><b>'+h(f.period)+'</b>'+pill(f.kind)+'</div>'+
 '<h3>'+h(f.title)+'</h3><small>单位　'+h(f.unit)+'</small><dl>'+join(f.values,([label,value])=>'<div><dt>'+h(label)+'</dt><dd>'+h(value)+'</dd></div>')+'</dl>'+
 '<p>'+h(f.method)+'</p><p class="dzUnit">'+h(f.limit)+'</p><div class="tags">'+join(f.refs,dataRef)+join(f.tables,publicTable)+'</div></article>')+'</div>';
}
function dataRelated(q){
 if(!fmt(q))return '';
 const count=DS.metrics.filter(r=>dataQuery(r.id,r.name,r.note,r.ref,groupNames[r.group])).length;
 const models=DS.models.filter(r=>dataQuery(r.id,r.grade,r.task,r.place)).length;
 const matches=DS.rankmonths.some(r=>r.ids.some(id=>dataQuery(id)));
 return !count&&!models&&!matches?'':'<div class="matches"><b>数据与指标库</b><div class="tags">'+
  (count?datago('metrics',count+' 条相关口径','tag',{q}):'')+(models?datago('models',models+' 个分级版本','tag',{q}):'')+
  join(DS.rankmonths.filter(r=>r.ids.some(id=>dataQuery(id))).slice(-1),r=>datago('models','查 '+r.month+' 百强榜','tag',{q,view:'rank',month:r.month}))+'</div></div>';
}

function recordPage(r){
 const p=P.get(r.id);
 currentDoc=r.author+'. '+r.title+'. '+r.year+'. '+(r.doi?'https://doi.org/'+r.doi:r.url);
 const used=usage(r.id),mentions=[...TOPICS,...PATHS].filter(x=>(x.refs||x.parts.flatMap(y=>y.refs)).some(y=>y.id===r.id));
 return wrap(bread([['library','资料库']],r.id)+plain(r.title,[r.author,r.year,r.kind].join('　·　'),r.id+'   /   '+r.family+(p?'   /   '+p.key:''))+
 '<div class="buttons">'+ext(r.url,'查看来源','btn')+button('citation',icon('copy',16)+'复制题录')+pinned(r.id)+join(r.evidenceLinks,z=>ext(z.url,h(z.label),'more'))+'</div>'+
 join(issues.filter(z=>z.record===r.id),z=>panel('收录本篇的原刊',issueLink(z)))+
 archiveInfo(r)+'<dl class="facts">'+dt('初编查阅层次',r.level+(r.level.startsWith('题录')?'　请先核对原文，再引用研究结论。':''))+dt('原件定位',r.locator)+dt('查阅方向',r.scope)+dt('使用边界',r.limit)+dt('DOI',r.doi)+dt('目录记录日期',r.accessed)+'</dl>'+
 (p?panel(p.key+' · '+p.type,'<dl class="facts">'+dt('版本与时期',p.period)+dt('查找位置',p.match)+dt('适用范围',p.scope)+dt('复核提示',p.review)+'</dl><p class="caption">引用前请到发布机关确认现行文本和适用日期。</p>'):'')+
 (used.length?block('如何使用这条资料',join(used,y=>'<div class="relatedRow">'+ik(y.item)+'<span>'+h([y.classicRole,y.directRole].filter(Boolean).join(' · ')||y.role)+'</span></div>')):'')+
 (r.topic==='data'?StoryDesk.refs('src',r.id)+dataEntry():'')+relatedReading(r.sections)+
 (r.sections.length?block('前版选材与出处',tags(r.sections,sk),oldIndex('全部索引 '+arrow,'more')):'')+(mentions.length?block('专题与选材路径',join(mentions,y=>hit((y.parts?'topic/':'path/')+y.id,h(y.title)+next,'chapter'))):'')+
 panel('参与维护','<p>修订本条可能影响 '+used.length+' 个知识条目和 '+r.sections.length+' 条前版资料索引。请附可复查的页码、条文或记录。</p><div class="buttons">'+join(['补充证据','更正资料','推荐展示','替换或撤下'],a=>propose(a,r.id,a))+'</div>')+
 '<div class="buttons">'+button('prev',icon('back')+' 返回')+hit('library','浏览全部','more')+'</div>','reading');
}
function guides(){
 return wrap(plain('专题导读','从真实的开源问题出发，沿着来源读下去。','READING COLLECTIONS')+shelf()+
 block('五种选材路径',paths())+block('专题共建','<p>发现两份原件说法不同，或想追踪一个长期变化的问题？欢迎把资料和你的判断一起带来。</p>'+propose('推荐展示','','提议专题','btn')));
}
function guide(x){
 const topic=!!x.parts,refs=xs=>'<div class="list">'+join(xs,y=>line(R.get(y.id),y.why))+'</div>';
 return wrap(bread([['topics','专题导读']],x.category||x.name)+plain(x.title,x.intro,x.category||x.name)+
 (topic?'<div class="definition">'+h(x.lead)+'</div>'+join(x.parts,(p,i)=>block(day(i)+'　'+h(p.title),'<p class="story">'+h(p.body)+'</p>'+refs(p.refs))):
 block('选材建议',refs(x.refs)))+
 panel('你也可以试试','<p>'+h(x.challenge)+'</p><div class="buttons">'+propose('补充证据',x.title,'提供线索','btn')+
 (x.id==='book'&&primer?proseLink('index.html','查看五篇十六章')+strategyLink(0,'查看三篇九章')+oldIndex():x.url?ext(x.url,x.id==='travel'?'去看游学记':'查看读本目录','ghost'):'')+'</div>')+
 block('继续探索',tags(x.items,ik)+relatedReading(x.sections)+tags(x.sections,sk),hit('topics','全部专题 '+arrow,'more')),'reading');
}

const actions=['推荐新资料','补充证据','更正资料','推荐展示','替换或撤下'];
function joinPage(){
 const targets=params.get('target'), ids=gaps.find(x=>x.key===targets)?.classic.map(z=>z.id);
 const visible=queue.filter(r=>!ids||ids.includes(r.id));
 return wrap(plain('参与共建','推荐一本好书，补上一处原文，或提出一个反例。每条建议都可以从一个具体问题开始。','CONTRIBUTE')+
 '<div class="buttons">'+hit('propose',icon('plus')+'贡献资料','btn')+ext(base+'/issues','查看公开讨论','ghost')+ext(base+'/tree/main/research/library','维护指南','ghost')+'</div>'+
 block('优先查证','<p>以下 '+gaps.length+' 个条目的经典研究目前都只有题录导读。去重后共 '+priority.length+' 条资料。选择一个条目，找出原文中最能支持或限制判断的那一段。</p>'+
 '<div class="tags">'+hit('join','全部 '+priority.length,'tag'+(!ids?' picked':''))+join(gaps,x=>hit('join',h(x.name),'tag'+(targets===x.key?' picked':''),{target:x.key}))+'</div>'+
 '<div class="tasks">'+join(visible,r=>'<article class="task"><div class="meta">'+r.id+' · '+h(r.year)+' · 关联 '+r.related.length+' 项</div>'+hit('record/'+r.id,h(r.title),'refTitle')+'<p>'+h(r.scope)+'</p><div class="buttons">'+ext(r.url,'查原址','more')+propose('补充证据',r.id,'提交查证','more')+'</div></article>')+'</div>')+
 block('资料如何进入目录','<ol class="steps"><li>先检索，再提出建议。注明公开来源、版次和可复核的位置。</li><li>维护者对照原文和反例，检查适用范围、重复记录与受影响的条目。</li><li>经审阅合并后，网站自动校验并发布。替换或撤下的理由保留在公开讨论与版本记录中。</li></ol>'+ext(base+'/blob/main/research/catalog.md','查看读本的论断与证据示范','more')));
}
function proposePage(){
 const ref=(params.get('ref')||'').slice(0,96),selected=params.get('action')||actions[0],r=R.get(ref);
 const label=r?r.id+' · '+r.title:ref;
 return wrap(bread([['join','参与共建']],'贡献资料')+plain('贡献资料','先在这里整理建议，预览后再前往 GitHub 确认提交。请只填写可以公开的信息。','CONTRIBUTE')+
 '<form id="draft" class="panel"><label>建议类型<select name="action">'+join(actions,v=>option(v,v,selected))+'</select></label>'+
 '<label>题名或关联条目<input name="subject" required maxlength="210" value="'+h(label.slice(0,210))+'" placeholder="资料名称、编号或相关问题"></label>'+
 '<label>公开来源网址<input type="url" pattern="https?://.+" name="source" maxlength="350" placeholder="https://…" value="'+h(r?.url||'')+'"></label>'+
 '<label>原件定位<input name="where" maxlength="160" placeholder="版次、页码、条文、日期或记录编号"></label>'+
 '<label>建议及依据<textarea name="reason" required maxlength="1000" rows="5" placeholder="这条资料能说明什么？哪些条件下不适用？如果建议撤下，请说明理由和替代来源。"></textarea></label>'+
 '<button class="btn">预览建议 '+arrow+'</button></form><div id="preview" aria-live="polite"></div>','reading');
}
function preview(ev){
 ev.preventDefault();const a=Object.fromEntries(new FormData(ev.target));
 if(!a.subject.trim()||!a.reason.trim()){notify('请填写题名和具体建议');return}
 const label='[知识库 · '+a.action+'] '+a.subject.trim(),body='### 关联资料或问题\n'+a.subject.trim()+'\n\n### 公开来源\n'+(a.source||'待补充')+'\n\n### 定位\n'+(a.where.trim()||'待核实')+'\n\n### 建议及依据\n'+a.reason.trim();
 currentDoc=label+'\n\n'+body;
 const url=base+'/issues/new?'+new URLSearchParams({title:label,body});
 $('#preview').innerHTML=panel('核对公开内容','<pre>'+h(currentDoc)+'</pre><p class="caption">'+(url.length>6000?'建议较长，请先复制内容，再到 GitHub 粘贴。':'点击前往 GitHub 将把上方内容带入公开 Issue 草稿。登录后仍需在 GitHub 确认提交。')+'</p><div class="buttons">'+button('citation',icon('copy')+'复制建议')+ext(url.length>6000?base+'/issues/new':url,'前往 GitHub','btn')+'</div>');
 $('#preview').scrollIntoView({block:'center'});
}
function about(){
 return wrap(plain('收录说明','开源知识库面向所有想了解、讲解和研究开源的人。','ABOUT THE ATLAS')+
 (primer?panel('读本与资料索引','<p>《开源通识读本》三篇九章印刷本共 100 页。五篇十六章合订评审稿共 '+primer.pages+' 页，'+bookSections.length+' 节、148 目。前版的 '+sections.length+' 节资料索引沿用原编号，保留选材、案例与证据之间的联系。新版联读按主题对应，同号章节的内容可能不同。</p>'+bookLinks()):'')+
 panel('资料从哪里来','<p>资料库收录研究与论述、项目原件、法律政策与标准。读本、百科、课程、专题报告和《开源游学记》可共用题录与编号。五条选材路径供创作者使用。</p>')+
 panel('知识条目与配读','<p>本版包含 '+join(types,t=>items.filter(y=>y.typ===t).length+' 个'+t+'、').slice(0,-1)+'。这是增订资源库的口径，仓库中的历次编写工作本另行留存。每个条目至少对应五条经典研究。直接配读回答具体问题，可以与经典研究交叉。一个条目与一份资料只计一次关联。</p><p>首页星系为主题索引示意。知识图谱中的连接由共读资料计算，不代表因果或评价排名。</p>')+
 panel('全文归档与原件核查','<p>原件与 Markdown 分开保存。可按资料号、来源、章节和补件状态筛选。内部索引只在本机读取。案例和现场须先核对库内原文、版本与页段。</p>'+hit('archive','全文库与补件 '+arrow,'more'))+
 panel('资讯与历史资料','<p>资讯按来源和刊期单列。原刊、发布页、转载与只核到目录的记录分开标注。历史归档用于考察当时的讨论。可按年份、刊型、语言与查阅层次检索。</p>'+newsSwitch())+
 panel('使用前先查原件','<p>查阅层次沿用入库记录。题录导读、摘要、节选和原文的证据范围不同。本站提供检索线索和出处，未逐一重审全文。引用政策请复核发布机构、修订和实施日期。原作权利与使用条件以来源为准。</p>')+
 panel('公开参与','<p>检索在浏览器中完成，书架保存在本机。贡献资料时请勿提交私人信息和受限全文。建议由维护者审阅，再通过 GitHub 更新。发现失效链接或不同解释，欢迎留下可核查的记录。</p><div class="buttons">'+hit('join','参与共建','btn')+ext(base+'/tree/main/research/library','数据与修订说明','ghost')+'</div>'),'reading');
}
let timer;
function notify(t){clearTimeout(timer);$('#notice').textContent=t;$('#notice').classList.add('on');timer=setTimeout(()=>$('#notice').classList.remove('on'),2800)}
async function copy(){
 try{await navigator.clipboard.writeText(currentDoc);notify('已复制')}catch{window.prompt('可手动复制以下内容',currentDoc)}
}
function download(){
 const data=tabKey==='stories'?{asOf:DR.date,collection:'COSP / 开源数据故事库',stories:current}:tabKey==='data'?{asOf:DR.date,collection:'COSP / 数据与指标库',tab:datap('tab','sources'),
   sources:['L614','L615','L616'].map(id=>({id,title:R.get(id).title,url:R.get(id).url,reference:R.get(id).source})),
   registry:DR,results:current}:tabKey==='news'?{sources:sources.filter(s=>current.some(r=>r.source===s.id)),issues:current}:current;
 const a=document.createElement('a'),href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=href;a.download='open-source-atlas-'+tabKey+'-'+current.length+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(href),1000);
}
let last='',pos=new Map();
function render(){
 const hash=location.hash||'#/',[path,q]=hash.slice(2).split('?'),[view,id]=path.split('/');
 if(hash==='#main'){location.replace('#/');return}
 const restore=last&&recent.at(-1)===hash;
 if(last&&last!==hash){pos.set(last,scrollY);if(restore)recent.pop();else recent.push(last)}
 last=hash;params=new URLSearchParams(q);currentDoc='';tabKey=view;
 const known={item:I,section:S,record:R,topic:T,path:A,issue:bulletins};
 const v=Object.hasOwn(known,view)?known[view].get(id):undefined;
 let page,active=view;
 switch(view){
  case '':page=home();break;
  case 'library':page=library();break;
  case 'stories':page=StoryDesk.index();break;
  case 'story':page=StoryDesk.detail(id||'');active='stories';break;
  case 'archive':page=archivePage();active='library';break;
  case 'news':page=newsPage();break;
  case 'sources':page=newsPage(true);active='news';break;
  case 'issue':page=v&&issuePage(v);active='news';break;
  case 'map':page=atlas(id);break;
  case 'chapters':page=chaptersPage();active='map';break;
  case 'item':page=v&&itemPage(v);active='map';break;
  case 'section':page=v&&sectionPage(v);active='map';break;
  case 'record':page=v&&recordPage(v);active='library';break;
  case 'topics':page=guides();break;
  case 'topic':if(id==='data'){tabKey='data';page=dataPage()}else page=v&&guide(v);active='topics';break;
  case 'path':page=v&&guide(v);active='topics';break;
  case 'join':page=joinPage();break;
  case 'propose':page=proposePage();active='join';break;
  case 'about':page=about();break;
 }
 header(active);
 $('#main').innerHTML=page||wrap(empty('未找到这个页面，请检查链接或返回资料库。'));
 document.title=(view?($('#main h1')?.textContent||'探索')+' · ':'')+'开源知识库 · Open Source Atlas';
 if(!view)sky();
 if(view==='map')drawItems();
 if(view==='archive')bindLocal();else readSerial++;
 if($('#draft'))$('#draft').oninput=()=>{$('#preview').innerHTML=''};
 const searchBar=$('.search');if(searchBar)searchBar.onsubmit=e=>{
   e.preventDefault();
   const q=new FormData(e.target).get('q').trim();
   if(tabKey==='data')go(dataRoute,{...Object.fromEntries(params),page:'',q});
   else if(view==='stories'||view==='news'||view==='sources'||view==='archive')go(view,{...Object.fromEntries(params),page:'',q});
   else go('library',{...Object.fromEntries(params),saved:'',page:'',sec:'',q});
 };
 if(restore)scrollTo(0,pos.get(hash)||0);else scrollTo(0,0);
 $('#main').focus({preventScroll:true});
}
document.addEventListener('submit',e=>{if(e.target.id==='draft')preview(e)});
document.addEventListener('click',e=>{
 const b=e.target.closest('button');
 if(b?.dataset.save){
  const id=b.dataset.save;memo.has(id)?memo.delete(id):memo.add(id);
  let msg=memo.has(id)?'已收入书架':'已移出书架';
  try{localStorage.setItem('osa-list',JSON.stringify([...memo]))}catch{msg+='，仅本次有效'}
  notify(msg);
  if(tabKey==='library'&&params.get('saved')){let y=scrollY;render();scrollTo(0,y)}
  else{$$('[data-save="'+id+'"]').forEach(el=>el.outerHTML=pinned(id));let link=$('.filters a:last-child');if(link)link.innerHTML=icon('bookmark',16)+'书架 '+memo.size}
 }
 if(b?.id==='citation')copy();
 if(b?.id==='export')download();
 if(b?.id==='prev')recent.length?history.back():go('library');
 if(e.target.closest('#nav a')){$('#nav').classList.remove('open');$('#menu').setAttribute('aria-expanded','false')}
 if(e.target.closest('.skip')){e.preventDefault();$('#main').focus()}
});
document.addEventListener('change',e=>{
 if(e.target.matches('.selects select')){
  if(tabKey==='map')drawItems();
  else if(tabKey==='data')go(dataRoute,{...Object.fromEntries(params),page:'',[e.target.name]:e.target.value});
  else if(tabKey==='stories')go('stories',{...Object.fromEntries(params),page:'',[e.target.name]:e.target.value});
  else if(tabKey==='archive'){
   const field=e.target.name;
   go('archive',{...Object.fromEntries(params),page:'',...(field==='cat'?{src:''}:field==='src'&&e.target.value?{cat:'资讯'}:{}),[field]:e.target.value});
  }else if(tabKey==='news'||tabKey==='sources'){
   const field=e.target.name;
   go(tabKey,{...Object.fromEntries(params),page:'',...(field==='source'?{year:'',status:'',lang:'',cadence:'',sec:'',level:''}:{}),[field]:e.target.value});
  }else go('library',{...Object.fromEntries(params),page:'',sec:e.target.name==='ch'?'':params.get('sec'),[e.target.name]:e.target.value});
 }
});
document.addEventListener('input',e=>{if(e.target.id==='filterI')drawItems()});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){$('#nav').classList.remove('open');$('#menu').setAttribute('aria-expanded','false')}
 if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.target.matches('input,textarea,select')){
  e.preventDefault();if(!$('.search input'))go('library');setTimeout(()=>$('.search input')?.focus(),30)
 }
});
history.scrollRestoration='manual';
addEventListener('hashchange',render);
render();
