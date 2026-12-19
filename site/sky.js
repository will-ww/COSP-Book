/* The points of light are an illustration. Named destinations are real entries.
   The evidence map is drawn separately in app.js from the catalogue links. */
function paintAtlas(canvas) {
  const ctx = canvas.getContext('2d');
  const width=1360, height=930, tau=2*Math.PI, sin=Math.sin, cos=Math.cos;
  canvas.width=width;canvas.height=height;
  let seed=70421;
  function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const noise=()=>rnd()+rnd()+rnd()-1.5;
  function blob(x,y,r,col,alpha){
    let gradient=ctx.createRadialGradient(x,y,0,x,y,r);
    gradient.addColorStop(0,'rgba('+col+','+alpha+')');
    gradient.addColorStop(.28,'rgba('+col+','+alpha*.48+')');
    gradient.addColorStop(1,'rgba('+col+',0)');
    ctx.fillStyle=gradient;ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  function dot(x,y,r,c,a){ctx.fillStyle='rgba('+c+','+a+')';ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fill()}
  const colors=['82,125,255','150,110,255','41,169,255','99,91,255','43,219,255','182,111,255','105,146,255','45,110,255'];
  const white='240,250,255', blue='97,174,255';
  function spark(x,y,s,col,flare){
    blob(x,y,7*s,col,.5);blob(x,y,3*s,col,.74);dot(x,y,s,white,.97);
    if(flare){ctx.beginPath();ctx.moveTo(x-s*7,y);ctx.lineTo(x+s*7,y);ctx.moveTo(x,y-s*8);ctx.lineTo(x,y+s*8);ctx.strokeStyle='rgba(205,234,255,.8)';ctx.lineWidth=.82;ctx.stroke()}
  }
  ctx.globalCompositeOperation='lighter';
  ctx.translate(693,465);
  for(let i=0;i<1550;i++){
    let x=(rnd()-.5)*width,y=(rnd()-.5)*height;
    dot(x,y,rnd()*1.44,blue,.18+rnd()*.7);
  }
  ctx.rotate(-.38);
  ctx.save();ctx.scale(1,.65);
  blob(5,0,640,'34,65,196',.44);blob(-260,-80,390,'39,96,200',.32);blob(240,118,430,'83,44,192',.48);
  ctx.restore();
  // Tapered spiral arms, with foreground dust and knots of bright stars.
  const hubs=[];
  for(let j=0;j<8;j++){
    for(let i=0;i<5200;i++){
      const u=rnd(), radius=35+520*Math.pow(u,1.21), a=j*tau/8+2.9*Math.log(1+radius/112)+.035*sin(15*u+j)+noise()*(.09+u*.13);
      const r=radius+noise()*(12+u*39);
      const x=r*cos(a),y=r*sin(a)*.51+noise()*(12+u*28);
      const fade=Math.pow(1-u,.72),col=colors[j],t=rnd();
      if(i%21===0)blob(x,y,16+u*65,col,.038*fade);
      if(t<.013&&u>.25)hubs.push([x,y]);
      if(t<.0028)spark(x,y,1.4+rnd()*1.8,col,false);
      else dot(x,y,.32+rnd()*(t<.05?2.25:1.18),rnd()>.8?white:col,fade*(.4+rnd()*.6));
    }
  }
  for(let i=0;i<6900;i++){
    let x=noise()*425,y=noise()*228;
    if(i%330===0)spark(x,y,rnd()*2+1,blue,true);
    else dot(x,y,rnd()*1.7,i%4?blue:white, .16+rnd()*.47);
  }
  // Web of constellations laid over the arms.
  ctx.lineWidth=1;
  for(let j=0;j<hubs.length;j++){
    let [x,y]=hubs[j];
    for(let k=j+1;k<hubs.length;k++){
      let [u,v]=hubs[k],d=(x-u)**2+(y-v)**2;
      if(d>10400||d<700||rnd()>.23)continue;
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);
      ctx.strokeStyle='rgba(92,178,255,'+(.39*(1-d/10800))+')';ctx.stroke();
    }
    if(j%3===1)spark(x,y,1.2+rnd()*2.25,colors[j%8],false);
  }
  for(let j=0;j<5;j++){
    const radius=[495,558,616,460,350][j],ry=[297,261,215,326,290][j],ang=[.28,-.09,.03,-.52,.92][j];
    ctx.save();ctx.rotate(ang);
    ctx.beginPath();ctx.ellipse(0,0,radius,ry,0,0,tau);
    if(j==4)ctx.setLineDash([4,9]);
    ctx.strokeStyle=['#648ae063','#4d9fff9e','#7490eb69','#8577ea67','#b8ceff54'][j];ctx.lineWidth=1.35;ctx.stroke();
    for(let i=0;i<4;i++){let a=(i+.28+rnd()*.5)*tau/4;spark(radius*cos(a),ry*sin(a),2+rnd()*3.1,i%2?'163,97,255':'60,153,255',i==1)}
    ctx.restore();
  }
  ctx.save();ctx.scale(1,.6);
  blob(0,0,200,'41,90,225',.8);blob(0,0,118,'97,163,255',.8);blob(0,0,58,'210,225,255',.97);
  ctx.restore();spark(0,0,6,white,true);
  for(let i=0;i<65;i++)spark(noise()*537,noise()*310,1+rnd()*2.3,colors[i%8],i%5==2);
}

/* Engraved topic covers and a globe with three connected learning sites. */
function cover(n){
  let p='',t=Math.PI*2;
  const path=(d,o=1,sw=1,fill='none')=>'<path d="'+d+'" opacity="'+o+'" stroke-width="'+sw+'" fill="'+fill+'"/>';
  const pt=(x,y)=>x.toFixed(1)+' '+y.toFixed(1);
  if(n==0){
    for(let i=0;i<4;i++){
      const y=133-i*29,pts=[[0,-46],[86,0],[0,46],[-86,0],[0,-46]];
      p+=path('M'+pts.map(([a,b])=>pt(a+106,b+y)).join('L')+'Z',.86,1.4,'url(#plate)');
      for(let j=1;j<12;j++){
        const dx=j*86/12,dy=j*46/12;
        p+=path('M'+pt(106-dx,y-46+dy)+'l86 46M'+pt(106+dx,y-46+dy)+'l-86 46',.45,.7)
      }
      for(const [x,b] of pts.slice(1,4))p+='<circle cx="'+(106+x)+'" cy="'+(y+b)+'" r="3" fill="white"/>';
    }
  }else if(n==1){
    for(let i=0;i<42;i++){
      let a=i/41,d=[];
      for(let j=0;j<75;j++){
        const b=j/74,x=2+172*b+72*a,y=112+73*a-39*b+17*Math.sin(t*(1.5*b-.56*a))-
         83*Math.exp(-((b-.54-.11*a)**2*31+(a-.27)**2*5))-48*Math.exp(-((b-.1)**2*22+(a-.75)**2*20));
        d.push(pt(x,y));
      }
      p+=path('M'+d.join('L'),.6+i*.007,1.2);
    }
  }else if(n===2){
    for(let i=0;i<33;i++){
      let a=i/33,d=[];
      for(let j=0;j<121;j++){
        let u=j*t/120,r=60+21*Math.cos(3*u+a*2.1),x=104+r*Math.cos(u+.45),y=91+r*Math.sin(u+.45)*.96+15*Math.sin(3*u+a*3.8);
        d.push(pt(x,y));
      }
      p+=path('M'+d.join('L')+'Z',.52,.96);
    }
  }else{
    p+='<g transform="rotate(-22 107 95)">';
    for(let i=-7;i<=7;i++){
      const a=i*Math.PI/16,r=75*Math.cos(a);
      p+='<ellipse cx="107" cy="'+(95+73*Math.sin(a))+'" rx="'+r+'" ry="'+r*.16+'" opacity=".58"/>';
      if(i>=0)p+='<ellipse cx="107" cy="95" rx="'+r+'" ry="75" opacity=".62"/>';
    }
    p+='</g>'+path('M42 122Q69 19 116 36Q176 39 175 119Q122 167 42 122Z',1,2);
    for(let [x,y] of [[42,122],[116,36],[175,119]])p+='<circle cx="'+x+'" cy="'+y+'" r="6" stroke-width="2.6" fill="white"/>';
  }
  return '<svg aria-hidden="true" viewBox="0 0 216 190" fill="none" stroke="currentColor"><defs><linearGradient id="plate" x1=".9" x2="0" y1=".85" y2=".15"><stop stop-color="currentColor" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity=".85"/></linearGradient></defs>'+p+'</svg>';
}
