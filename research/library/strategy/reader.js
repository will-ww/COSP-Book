'use strict';
{
  const byId=id=>document.getElementById(id);
  const input=byId('find'), hits=byId('hits'), nav=byId('catalog'), status=byId('status');
  const clean=s=>s.normalize('NFKC').toLowerCase().replace(/\s/g,'');
  const pages=Array.from(document.querySelectorAll('article'),el=>({
    id:el.id,title:el.dataset.title,body:clean(el.textContent)
  }));
  function search(){
    const q=clean(input.value);
    const no=q.match(/^(?:第|p)?([0-9]{1,3})页?$/);
    const found=pages.filter(p=>no?p.id==='p'+Number(no[1]):p.body.includes(q));
    nav.hidden=!!q;hits.hidden=!q;hits.replaceChildren();
    status.textContent=q?(found.length?'命中 '+found.length+' 页':'没有匹配页，请换一个词'):'';
    if(!q)return;
    for(const p of found){
      const a=document.createElement('a'), n=document.createElement('small'), label=document.createElement('span');
      a.href='#'+p.id;label.textContent=p.title;n.textContent=p.id.slice(1);
      a.append(label,n);hits.append(a);
    }
  }
  input.parentElement.hidden=false;
  input.addEventListener('input',search);
  input.addEventListener('keydown',e=>{
    if(e.key==='Enter'&&input.value&&hits.firstChild)hits.firstChild.click();
    if(e.key==='Escape'){input.value='';search()}
  });
  document.querySelector('.return').addEventListener('click',()=>{
    input.value='';search();input.focus({preventScroll:true});
  });
  const anchors=Array.from(nav.querySelectorAll('a'));
  const mark=()=>{
    const y=window.innerHeight*.25;
    const active=anchors.filter(a=>byId(a.hash.slice(1)).getBoundingClientRect().top<=y).pop()||anchors[0];
    for(const a of anchors)if(a===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');
  };
  let pending=false;
  window.addEventListener('scroll',()=>{if(!pending){pending=true;requestAnimationFrame(()=>{mark();pending=false})}},{passive:true});
  mark();
}
