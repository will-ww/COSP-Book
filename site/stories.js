'use strict';
// Read-only views over the same catalogue that drives the archive and the book.
const StoryDesk=(()=>{
 const rows=window.CATALOG.stories, by=new Map(rows.map(s=>[s.id,s]));
 const groups=[...new Map(rows.map(s=>[s.topic,s.theme]))], key='osa-stories-v1';
 const names={L614:'全球报告',L615:'中国报告',L616:'OpenDigger'};
 const selected=new Set();
 try{for(const k of JSON.parse(localStorage.getItem(key)||'[]'))if(by.has(k))selected.add(k)}catch{}
 const labs=new Set(['DS10','DS16','DS23','DS27','DS29','DS44','DS77','DS88','DS89','DS90']);
 const batches=groups.map(([t])=>rows.filter(x=>x.topic===t));
 const deck=Array.from({length:Math.max(...batches.map(r=>r.length))},(_,i)=>batches.map(r=>r[i]).filter(Boolean)).flat();
 const path=s=>'story/'+s.id;
 const fullPage=s=>location.href.split('#')[0]+'#/'+path(s);
 const openLink=(id,cls='tag')=>hit(path(by.get(id)),h(id+'　'+by.get(id).title),cls);
 const toc=(caption,props={},cls='more')=>hit('stories',caption,cls,props);
 const nfmt=x=>String(x).replace(/^\d+/,digits=>digits.replace(/\B(?=(\d{3})+(?!\d))/g,','));
 const fav=s=>`<button class="dsFav" type="button" data-dspin="${s.id}" aria-label="${selected.has(s.id)?'移出选单':'加入选单'} ${s.id}" aria-pressed="${selected.has(s.id)}" title="${selected.has(s.id)?'移出选单':'加入选单'}">${icon(selected.has(s.id)?'saved':'bookmark',20)}</button>`;
 const textIndex=new Map();
 function filter(q,src=deck){
  q=q.trim();
  if(!q)return src;
  if(/^\d+\.\d+$/.test(q)&&S.has(q))return src.filter(r=>r.section===q);
  const terms=q.split(/\s+/).map(fmt).filter(Boolean);
  return src.filter(s=>{
   if(!textIndex.has(s.id)){
    textIndex.set(s.id,fmt([s.id,s.theme,s.section,s.sectionTitle,s.title,s.key,s.subtitle,...s.keywords,s.period,s.status,
     ...s.text,s.limit,s.question,s.note,s.calculation,s.chart.name,...s.chart.rows.flat(),...s.locators,...s.tables,
     ...s.sources.flatMap(k=>[k,names[k],R.get(k).source,k==='L614'?'GOSD':k==='L615'?'COSD':'OpenDigger']),...s.series.flat()].join(' ')));
   }
   return terms.every(t=>textIndex.get(s.id).includes(t));
  })
 }
 function refs(kind,v){
  if(!v)return '';
  const a=kind==='q'?filter(v):rows.filter(x=>kind==='sec'?x.section===v:x.sources.includes(v));
  if(!a.length)return '';
  return `<section class="dsRefs"><div class="rowHead"><h3>数据故事 · ${a.length} 则</h3>${toc('全部查看 '+next,{[kind]:v})}</div>${join(a.slice(0,3),r=>openLink(r.id,'dsMini'))}</section>`
 }
 function entry(){
  return toc(`<div>${icon('report',22)} <strong>开源数据故事库</strong><span>${rows.length} 则故事，沿原始数据追问开源如何运行</span></div><b>选一则读 ${arrow}</b>`,{},'dsEntry')
 }
 function histogram(start=0){
  const counts=new Map(),m=DS.rankmonths.slice(start);
  for(const t of m)for(const id of t.ids)counts.set(id,1+(counts.get(id)||0));
  const sizes=m.map((_,i)=>[...counts.values()].filter(x=>x===i+1).length);
  const max=Math.max(...sizes);
  return `<div class="dsHist">${join(sizes,(n,i)=>`<div><b>${n}</b><i style="height:${n/max*72}px"></i><small>${i+1}</small></div>`)}</div>
    <div class="dsAxis">上榜月数　/　柱顶为版本数 · 共 ${counts.size} 个版本</div>`
 }
 const revision=document.currentScript?.src.match(/\?v=[a-f0-9]{16}$/)?.[0]||'';
 const pack=()=>'<a href="stories/COSP-Data-Stories.zip'+revision+'" class="ghost" download>'+icon('download',16)+' 下载整库</a>';
 function lead(){
  return `<div class="dsHero"><div><small>OPEN SOURCE ATLAS　/　DATA STORIES</small>
    <h1>开源数据故事库</h1><p>${rows.length} 则故事，从数据看人、项目与组织如何协作。</p>
    <div class="buttons">${hit('topic/data','查数据与指标 '+arrow,'dsLight')}${pack()}</div></div>
    ${hit('story/DS88',`<small>本期选读　/　ModelRank · 2026.01–08</small><h2>八张百强榜，谁只出现了一次？ ${arrow}</h2>${histogram()}`,'dsHeroPick')}</div>`
 }
 function card(s){
  return `<article class="dsCard ds-${s.topic}"><div class="dsTop">${toc(h(s.theme),{topic:s.topic},'dsTheme')}
    <small>${s.id}${labs.has(s.id)?'　·　可互动':''}</small>${fav(s)}</div>${hit(path(s),`<h3>${h(s.title)}</h3>
    <strong>${h(s.key)}</strong><span>${h(s.subtitle)}</span><div class="dsSub">${s.sources.map(k=>names[k]).join(' / ')}　·　${h(s.status)} ${arrow}</div>`,'dsGo')}</article>`
 }
 function index(){
  const get=k=>params.get(k)||'',topic=get('topic'),src=get('src'),sec=get('sec'),show=get('show'),query=get('q');
  const update=(label,obj,cls)=>toc(label,{...Object.fromEntries(params),page:'',...obj},cls);
  current=filter(query).filter(s=>(!topic||s.topic===topic)&&(!sec||s.section===sec)&&(!src||s.sources.includes(src))&&
   (!show||(show==='saved'&&selected.has(s.id))||(show==='lab'&&labs.has(s.id))||(show==='new'&&Number(s.id.slice(2))>30)));
  if(get('order')==='id')current.sort((a,b)=>Number(a.id.slice(2))-Number(b.id.slice(2)));
  const count=current.length,max=Math.ceil(count/12),page=Math.max(1,Math.min(max,parseInt(get('page'),10)||1));
  const full=!topic&&!src&&!sec&&!show&&!query&&page===1;
  const secids=sections.filter(s=>rows.some(r=>r.section===s.id)).map(s=>s.id);
  const chips=join([['','全部'],...groups],([k,t])=>update(
   h(t)+' <small>'+(k?rows.filter(s=>s.topic===k).length:rows.length)+'</small>',
   {topic:k},k===topic?'dsOn':''));
  const pages=max>1?`<div class="pager">${page>1?update('上一页',{page:page-1},''):''}${join(distinct([1,page-1,page,page+1,max]).filter(i=>i>=1&&i<=max),(i)=>update(String(i),{page:i},i===page?'chosen':''))}${page<max?update('下一页',{page:page+1},''):''}</div>`:'';
  return wrap(`${bread([], '数据故事')}${full?lead():'<div class="dsRow"><h1>开源数据故事库</h1>'+pack()+'</div>'}
   <div class="dsTopics">${chips}</div><div class="dsTools">
   <form class="search" role="search">${icon('search',20)}<input type="search" name="q" aria-label="搜故事、项目、编号或小节" placeholder="搜故事、项目、编号或小节" maxlength="160" value="${h(query)}"><button class="btn">搜索</button></form>
   <div class="selects">${pick('src','全部来源',Object.keys(names),src,x=>names[x])}${pick('sec','读本小节',secids,sec,k=>k+' '+S.get(k).title)}
    ${pick('show','全部故事',['lab','saved','new'],show,k=>({lab:'互动复算',saved:'我的选单',new:'新增 70 则'})[k])}${pick('order','推荐顺序',['id'],get('order'),()=>'按编号')}</div></div>
   <div class="dsRow dsCount"><span>找到 <b>${count}</b> 则 ${toc('重置筛选',{},'more')}</span>
    <span>${update('我的选单 <b id="dsNum">'+selected.size+'</b>',{show:show==='saved'?'':'saved',topic:'',sec:'',src:'',q:''},'more')} ${count?button('export',icon('download',15)+' 导出结果 JSON','bare'):''}</span></div>
   ${count?'<div class="dsGrid">'+join(current.slice((page-1)*12,page*12),card)+'</div>':`<div class="empty">${show==='saved'?'这个选单中暂时没有符合条件的故事。点击书签即可在本机收藏。':'没有匹配的故事，请尝试更短的词或更换筛选条件。'}<div>${toc('回到全部故事')}</div></div>`}${pages}
   <div class="dsFoot">来源限 2026 全球开源发展报告、中国开源发展报告与 OpenDigger。数据快照 ${h(DR.date)}。当前关联 ${secids.length} 个读本小节，选单保存在本机。整库包含 Markdown、CSV、JSON 与来源指纹。${hit('topic/data','核对版本与底表 '+next,'more')}</div>`,'dsDesk')
 }
 function table(head,body){
  const cell=v=>/^\d+(\.\d+)?$/.test(String(v))&&!/^20\d\d$/.test(String(v))?nfmt(v):h(v);
  return `<div class="dsTable" tabindex="0" role="region" aria-label="数据对照表，可横向滚动"><table><thead><tr>${join(head,v=>'<th scope="col">'+h(v)+'</th>')}</tr></thead><tbody>${join(body,r=>'<tr>'+join(r,(v,i)=>i?'<td>'+cell(v)+'</td>':'<th scope="row">'+h(v)+'</th>')+'</tr>')}</tbody></table></div>`
 }
 function chart(c){
  if(c.kind==='表')return table(c.rows[0],c.rows.slice(1));
  const mx=Math.max(...c.rows.map(r=>Number(r[1])));
  return join(c.rows,([label,num])=>`<div class="dsBar"><span>${h(label)}</span><b>${nfmt(num)}${c.units==='%'?'':' '}${h(c.units)}</b><div><i style="width:${Number(num)/mx*100}%"></i></div></div>`)
 }
 const share=(a,b,places=1)=>`<output>${nfmt(a)} ÷ ${nfmt(b)} ≈ ${(a*100/b).toFixed(places)}%</output><div class="dsStripe"><i style="width:${100*a/b}%"></i></div>`;
 function config(s){
  const months=Array.from({length:7},(_,i)=>[i+1,(i+1)+' 月']);
  return ({
   DS10:['换一个仓库比较十月和十一月',['pytorch/pytorch','kubernetes/kubernetes','apache/echarts','riscv/riscv-isa-manual'].map(x=>[x,x])],
   DS16:['同样的 4,639 对，选择分母',s.id==='DS16'?s.chart.rows.slice(1).map(([t,v])=>[v,t]):[]],
   DS23:['117 个双高版本，放在哪个范围里？',[[617,'许可高开放版本'],[889,'全部受评版本']]],
   DS27:['固定比较七月和八月，从哪个月开始回查？',months],
   DS29:['扩大追踪范围，能找到多少个账号？',[[39,'只查参项仓库'],[153,'只查清单外其他所有者仓库'],[160,'两类合并、扣除交集']]],
   DS44:['两个月至少、至多有多少不同账号？',[[0,'只知道两个月的贡献者人数'],[13,'计入二月 13 个新贡献账号']]],
   DS77:['156 份提案，用哪个分母？',[[159,'地区已知的提案'],[304,'全部提案 · 确认下限']]],
   DS88:['上榜月数怎样分布？选择起点，终点固定为八月',months],
   DS89:['把一月的哪些版本跟踪到八月？',[100,50,20,10].map(x=>[x,'一月前 '+x+' 名'])],
   DS90:['换一张月榜，按发布账号合并版本',[6,1,2,3,4,5,7,8].map(x=>[x,x+' 月'])]
  })[s.id]
 }
 function result(id,v){
  const m=DS.rankmonths.map(t=>t.ids),z=Number(v);
  if(id==='DS16')return share(4639,z);
  if(id==='DS23')return share(117,z);
  if(id==='DS77')return share(156,z);
  if(id==='DS29')return share(z,185)+(z===160?'39 ＋ 153 − 32 ＝ 160。另有 25 个账号去向未归类。':'分母是追踪期内有合入的 185 个账号，两类之间存在交集。');
  if(id==='DS44')return `<output>${66+z} 至 116 个不同账号</output>一月 66 个，二月 50 个，交集最多为 ${50-z} 个。下限为总计数减去最大交集，上限假定两月没有重叠。`;
  if(id==='DS88')return histogram(z-1);
  if(id==='DS89'){
   const jan=m[0].slice(0,z),both=jan.filter(k=>m[7].includes(k)),all=both.filter(k=>m.every(t=>t.includes(k)));
   return `<output>首尾在榜 ${both.length} 个　·　月月在榜 ${all.length} 个</output>中途至少离榜一次的有 ${both.length-all.length} 个，占一月这组版本的 ${((both.length-all.length)/z*100).toFixed(1)}%。`
  }
  if(id==='DS90'){
   const counts=new Map();
   for(const x of m[z-1]){const a=x.split('/')[0];counts.set(a,(counts.get(a)||0)+1)}
   return `<output>100 个版本来自 ${counts.size} 个发布账号</output>`+table(['账号前五（同数按上榜先后）','席位'],[...counts].sort((a,b)=>b[1]-a[1]).slice(0,5));
  }
  if(id==='DS27'){
   const changed=m[7].filter(k=>!m[6].includes(k));
   const cells=changed.map(k=>[k,m.slice(z-1,6).some(a=>a.includes(k))?'回榜':'期内首次',...m.map(t=>t.includes(k)?t.indexOf(k)+1:'—')]);
   const count=cells.filter(t=>t[1]==='回榜').length;
   return `<output>回榜 ${count} 个　·　窗口内首次 ${changed.length-count} 个</output><details><summary>查看 ${changed.length} 个版本的八个月名次</summary><p>横线表示未进当月百强。改变起点只影响分类，原名次保留。</p>${table(['模型','分类',...m.map((_,i)=>i+1+' 月')],cells)}</details>`
  }
  if(id==='DS10'){
   const body=['activity','openrank'].map((metric,i)=>{
    const rec=DS.monthly.find(x=>x.repo==='github/'+v&&x.metric===metric),a=rec?.months['2026-10'],b=rec?.months['2026-11'];
    return [i?'全域 OpenRank':'活跃度',a?.toFixed(2)??'—',b?.toFixed(2)??'—',a>0&&b!=null?((b>a?'+':'')+((b/a-1)*100).toFixed(1)+'%'):'—']
   });
   return table(['GitHub · 分','10 月','11 月','环比'],body)+datago('monthly','查看此仓月表 '+next,'more',{repo:'github/'+v,period:'2026',metric:'activity'})
  }
  return ''
 }
 function lab(s){
  if(!labs.has(s.id))return '';
  const [name,options]=config(s);
  return `<section class="dsLab"><label for="dsChoice">${icon('report',19)} 动手复算　${h(name)}</label>
   <select id="dsChoice" data-key="${s.id}">${join(options,([v,t])=>option(v,t,''))}</select><div id="dsRecalc" aria-live="polite">${result(s.id,options[0][0])}</div></section>`
 }
 function source(s){
  const tabs=s.tables.map(k=>datago('',h(k+' · '+tablesByKey.get(k).name),'tag',{table:k}));
  const more=s.series.map(([repo,metric])=>datago('monthly',h(metric)+' 月表','tag',{repo,metric,period:2026}));
  if(['DS27','DS88','DS89','DS90','DS91'].includes(s.id))more.push(datago('models','按月查完整榜单','tag',{view:'rank',month:['DS90','DS91'].includes(s.id)?'2026-06':'2026-08'}));
  if(['DS14','DS23','DS98','DS99'].includes(s.id))more.push(datago('models','查 889 个分级版本','tag'));
  return `<section class="dsSource"><h2>回到原始数据</h2>${join(s.sources,k=>{
   const r=R.get(k),refs=s.locators.filter(p=>p.split('#')[0].split('-')[0]===k);
   return `<div>${hit('record/'+k,h(k+' / '+r.source+'　'+r.title),'more')} ${ext(r.url,'来源','more')}<p>${h(refs.join('　'))}</p></div>`
  })}<p>${h(s.note)}</p><div class="tags">${[...tabs,...more].join('')}</div>
   <small>快照 ${h(DR.date)}。P 从 PDF 封面计页，B 为归档段落，表号链接到版本和核对路径。公开页只提供读数与出处。</small>
   <div class="buttons">${hit('topic/data','数据与指标库','ghost')}${propose('更正资料',s.id+' '+s.locators[0],'补证或纠错')}</div></section>`
 }
 function detail(id){
  const s=by.get(id.toUpperCase());if(!s)return wrap('<h1>没有这个故事编号</h1>'+toc('回到故事库'));
  const k=rows.filter(x=>x.topic===s.topic),i=k.indexOf(s);
  currentDoc=`《${s.title}》｜开源数据故事库 ${s.id}。${s.period}，${s.status}。${s.sources.map(d=>R.get(d).title+' '+d+'/'+R.get(d).source).join('、')}。${s.locators.join('、')}。${s.note} ${s.limit} ${fullPage(s)}`;
  return wrap(`${bread([['stories','数据故事']],s.id)}
  <article class="dsRead ds-${s.topic}"><div class="dsTop">${toc(h(s.theme),{topic:s.topic},'dsTheme')}<small>${s.id}　·　${h(s.status)}　·　${h(s.period)}</small>${fav(s)}</div>
  <h1>${h(s.title)}</h1><div class="dsStat"><b>${h(s.key)}</b><span>${h(s.subtitle)}</span></div>
  <p>${h(s.text[0])}</p><section class="dsFigure"><h2>${h(s.chart.name)}</h2>${chart(s.chart)}<p>${h(s.calculation)}</p></section>
  <p>${h(s.text[1])}</p><div class="dsLimit"><b>解释边界</b>${h(s.limit)}</div>${lab(s)}
  <div class="dsAsk"><b>继续追问</b>${h(s.question)}</div>
  <div class="buttons">${button('citation',icon('copy',16)+' 复制出处')}<a href="stories/${s.id}.md${revision}" download class="ghost">${icon('download',16)} Markdown</a>${button('dsShare','复制故事链接')}</div>
  ${source(s)}<div class="dsRefs"><h3>读本联读</h3>${sk(s.section)}<h3>接着读</h3>${join(s.related,k=>openLink(k,'dsMini'))}</div>
  <div class="dsRow">${toc('全部故事')}${hit(path(k[(i+1)%k.length]),'本主题下一则 '+arrow,'more')}</div></article>`,'dsDetail')
 }
 document.addEventListener('change',e=>{
  if(e.target.id==='dsChoice')$('#dsRecalc').innerHTML=result(e.target.dataset.key,e.target.value)
 });
 document.addEventListener('click',async e=>{
  const b=e.target.closest('button');
  if(b?.id==='dsShare'){
   try{await navigator.clipboard.writeText(location.href);notify('故事链接已复制')}catch{window.prompt('复制故事链接',location.href)}
  }
  const id=b?.dataset.dspin;if(!id||!by.has(id))return;
  selected.has(id)?selected.delete(id):selected.add(id);
  let msg=selected.has(id)?'已加入故事选单':'已移出故事选单';
  try{localStorage.setItem(key,JSON.stringify([...selected]))}catch{msg+='，仅本次可用'}
  notify(msg);
  if(tabKey==='stories'&&params.get('show')==='saved'){const y=scrollY;render();scrollTo(0,y)}
  else{
   b.setAttribute('aria-pressed',String(selected.has(id)));b.innerHTML=icon(selected.has(id)?'saved':'bookmark',20);
   b.title=selected.has(id)?'移出选单':'加入选单';b.setAttribute('aria-label',b.title+' '+id);
   if($('#dsNum'))$('#dsNum').textContent=selected.size;
  }
 });
 return {index,detail,refs,entry}
})();
