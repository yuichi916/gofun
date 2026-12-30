// 地図の置き場所（重なったら少しずつ離す）と、気分から3本を選ぶ仕組み。選んだ内容はどこにも送らない
const _=s=>(window.L||{})[s]||s,RT=document.documentElement.dataset.rt||''
const map=document.querySelector('.map'),sp=[...document.querySelectorAll('.sp')]
function lay(){
  const W=map.clientWidth,H=map.clientHeight,k=sp.length,w=Math.max(30,Math.min(W<600?62:104,Math.sqrt(W*H*.3/k)*1.33)),h=w*.6,x0=w/2,y0=h/2
  map.style.setProperty('--w',w+'px')
  const P=sp.map(e=>({x:x0+(W-2*x0)*e.dataset.x/100,y:y0+(H-2*y0)*(1-e.dataset.y/100)}))
  for(let n=0;n<300;n++)for(let i=0;i<k;i++)for(let j=i+1;j<k;j++){
    const a=P[i],b=P[j],dx=b.x-a.x,dy=b.y-a.y,ox=w+6-Math.abs(dx),oy=h+6-Math.abs(dy)
    if(ox>0&&oy>0){if(ox/w<oy/h){const s=(dx<0?-1:1)*ox/4;a.x-=s;b.x+=s}else{const s=(dy<0?-1:1)*oy/4;a.y-=s;b.y+=s}}
    for(const p of[a,b]){p.x=Math.min(W-x0,Math.max(x0,p.x));p.y=Math.min(H-y0,Math.max(y0,p.y))}}
  sp.forEach((e,i)=>{e.style.left=P[i].x+'px';e.style.top=P[i].y+'px'})
}
lay();addEventListener('resize',lay)
const tip=document.querySelector('.tip')
for(const e of sp){const on=()=>{tip.textContent=e.dataset.t;tip.hidden=false;const W=map.clientWidth,w=tip.offsetWidth/2;tip.style.left=Math.min(W-w,Math.max(w,parseFloat(e.style.left)))+'px';tip.style.top=parseFloat(e.style.top)+e.offsetHeight*.75+'px'},off=()=>tip.hidden=true
  e.onmouseenter=e.onfocus=on;e.onmouseleave=e.onblur=off}
const gd=document.getElementById('gd')
if(gd){
  const G=JSON.parse(gd.textContent),q=document.getElementById('q'),res=document.getElementById('res'),rh=document.getElementById('rh'),more=document.getElementById('more')
  G.forEach(g=>g.r=Math.random())
  const KS=['feel','session','words','hands'],W={feel:4,session:2,words:3,hands:1};let from=0
  const hit=(g,k,v)=>k=='feel'?g.feel.includes(v):k=='words'?(v=='読まない'?g.words=='言葉がいらない':v=='読める'?g.words=='言葉がいらない'||g.l:v!='英語は読みたくない'||g.words!='英語が読めれば'):g[k]==v
  const el=(t,c,s)=>{const e=document.createElement(t);if(c)e.className=c;if(s)e.textContent=s;return e}
  function go(keep){
    if(!keep)from=0
    const A=KS.map(k=>[k,q.elements[k].value]).filter(a=>a[1])
    const L=G.map(g=>({g,ok:A.filter(([k,v])=>hit(g,k,v))})).sort((a,b)=>b.ok.reduce((s,[k])=>s+W[k],0)-a.ok.reduce((s,[k])=>s+W[k],0)||a.g.r-b.g.r)
    const full=L.filter(x=>x.ok.length==A.length).length
    if(from>=L.length)from=0
    const S=L.slice(from,from+3);res.textContent=''
    rh.textContent=(!A.length?_('まずは、この3本'):S.every(x=>x.ok.length==A.length)?_('ぴったりの{n}本'):_('近いのは、この{n}本')).replace('{n}',S.length)
    for(const {g,ok} of S){
      const a=el('a','item');a.href='g/'+g.id+'.html';a.style.cssText=g.s;a.dataset.v=RT+'m/'+g.id+'/v.mp4';const ph=el('div','ph'),im=el('img');im.src=`${RT}m/${g.id}/${String(g.c).padStart(3,'0')}.webp`;im.alt=g.t;im.width=1280;im.height=720;ph.append(im)
      const c=el('div','cap'),d=el('div');d.append(el('h3','',g.t),el('p','',g.p));if(ok.length)d.append(el('p','why',_('合う所: ')+ok.map(([k,v])=>_(k=='words'?g.words:v)).join(_('、'))));c.append(d);a.append(ph,c);res.append(a)}
    sp.forEach(e=>{const x=L.find(x=>x.g.id==e.dataset.id);e.classList.toggle('off',A.length>0&&x.ok.length<A.length);e.classList.toggle('on',S.includes(x)&&A.length>0)})
    history.replaceState(null,'',A.length?'#'+new URLSearchParams(A):location.pathname)
  }
  for(const [k,v] of new URLSearchParams(location.hash.slice(1)))for(const r of q.querySelectorAll('input'))if(r.name==k&&r.value==v)r.checked=true
  q.onchange=()=>go();more.onclick=()=>{from+=3;go(true);rh.scrollIntoView({behavior:'smooth',block:'start'})};go()
}
