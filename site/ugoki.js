// 入口の動画を切り替え、色も作品に合わせる。一覧の画面は、触れると動く
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches
const st=document.querySelector('.stage')
if(st){
  const D=JSON.parse(document.getElementById('sd').textContent),V=[...st.querySelectorAll('video')],cap=st.querySelector('.now a'),bt=st.querySelector('.now button');let i=0,on=!calm,tm
  const put=(v,d)=>{v.poster=d.p;v.src=d.v;v.load()}
  function next(){
    if(!on||document.hidden){tm=setTimeout(next,1500);return}
    i=(i+1)%D.length;const d=D[i],a=V[0],b=V[1]
    b.play().catch(()=>{});b.classList.add('on');a.classList.remove('on');a.pause();V.reverse()
    st.style.cssText=d.s;cap.href=d.u;cap.textContent=d.t
    setTimeout(()=>put(V[1],D[(i+1)%D.length]),700);tm=setTimeout(next,5200)
  }
  const lab=()=>{bt.textContent=on?bt.dataset.a:bt.dataset.b}
  bt.onclick=()=>{on=!on;lab();on?V[0].play():V[0].pause()};lab()
  if(calm)V[0].pause();else V[0].play().catch(()=>{})
  if(D.length>1){put(V[1],D[1]);tm=setTimeout(next,5200)}
}
if(!calm&&matchMedia('(hover:hover)').matches){
  let cur
  const off=()=>{if(cur){cur.remove();cur=null}}
  document.addEventListener('mouseover',e=>{
    const a=e.target.closest&&e.target.closest('.item[data-v]');if(cur&&cur.host===a)return;off();if(!a||!a.dataset.v)return
    const v=document.createElement('video');v.muted=v.loop=v.playsInline=true;v.src=a.dataset.v;v.host=a;v.oncanplay=()=>v.classList.add('on');a.querySelector('.ph').append(v);v.play().catch(()=>{});cur=v})
}
if(calm)document.querySelectorAll('video[autoplay]').forEach(v=>v.pause())
