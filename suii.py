# 載っている作品の数の推移。build.py が呼ぶ。線は SVG、文字は HTML（幅が変わっても字が縮まない）
import json,datetime as D
from html import escape as h
def suii(gs,add,t,L):
    now=D.datetime.now().replace(microsecond=0); T=lambda g:D.datetime.fromisoformat(add[g['id']]) if g['id'] in add else now
    ev=sorted((T(g),g.get('kind')=='service') for g in gs)
    if len(ev)<2: return ''
    t0,t1=ev[0][0],ev[-1][0]; t0-=(t1-t0)*.02; W=(t1-t0).total_seconds() or 1; X=lambda d:round((d-t0).total_seconds()/W*100,2)
    n=len(ev); st=next(s for s in(5,10,20,25,50,100,200,250,500,1000,2000,5000) if n/s<=4.4); top=(n//st+1)*st; Y=lambda v:round(100-v/top*100,2)
    pts=[]; a=b=0
    for d,s in ev:
        a+=not s; b+=s
        if pts and pts[-1][0]==d: pts[-1]=(d,a,b)
        else: pts.append((d,a,b))
    def line(k):
        p=f'M0 {Y(0)}'; 
        for q in pts: p+=f'H{X(q[0])}V{Y(q[k])}'
        return p+'H100'
    fd=(lambda d:f'{d.day} {d:%b}') if L=='en' else (lambda d:f'{d.month}/{d.day}')
    days=[]; d=D.datetime(t0.year,t0.month,t0.day)+D.timedelta(1)
    while d<=t1: days.append(d); d+=D.timedelta(1)
    k=-(-len(days)//5) or 1; days=[(X(x),fd(x),'') for x in days[::-1][::k] if 18<X(x)<82]+[(0,fd(ev[0][0]),' class="a"')]+([(100,fd(t1),' class="z"')] if fd(t1)!=fd(ev[0][0]) else [])
    day={}
    for q in pts: day[q[0].date()]=q
    rows=''.join(f'<tr><th scope="row">{fd(x)}</th><td>{q[1]}</td><td>{q[2]}</td><td>{q[1]+q[2]}</td></tr>' for x,q in sorted(day.items(),reverse=True))
    dat=json.dumps([[X(q[0]),fd(q[0])+f' {q[0]:%H:%M}',q[1],q[2],Y(q[1]),Y(q[2])] for q in pts],ensure_ascii=False,separators=(',',':'))
    G,S=t('ゲーム'),t('サービス')
    return f'''<section class="su" id="suii"><h2>{t("載っている作品の数")}</h2><p class="sn"><b class="n">{n}</b><span>{G} {a}　{S} {b}</span></p>
<div class="sg" role="img" aria-label="{h(t("載っている作品の数の推移。いまはゲーム{a}本、サービス{b}本。",a=a,b=b))}"><div class="sy" aria-hidden="true">{"".join(f'<i style="top:{Y(v)}%">{v}</i>' for v in range(0,top+1,st))}</div>
<div class="sp0" aria-hidden="true">{"".join(f'<u style="top:{Y(v)}%"></u>' for v in range(0,top+1,st))}<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path class="lg" d="{line(1)}"/><path class="ls2" d="{line(2)}"/></svg>{"".join(f'<em{c} style="left:{x}%">{y}</em>' for x,y,c in days)}<div class="sx" hidden><s></s><s></s><p></p></div></div>
<div class="se" aria-hidden="true"><b style="top:{Y(a)}%">{G} {a}</b><b class="s2" style="top:{Y(b)}%">{S} {b}</b></div></div>
<details><summary>{t("数字の表を見る")}</summary><table><thead><tr><th scope="col">{t("日付")}</th><th scope="col">{G}</th><th scope="col">{S}</th><th scope="col">{t("合計")}</th></tr></thead><tbody>{rows}</tbody></table></details>
<script>(function(){{var D={dat},N={json.dumps([G,S],ensure_ascii=False)},p=document.querySelector('#suii .sp0'),x=p.querySelector('.sx'),d=x.querySelectorAll('s'),q=x.querySelector('p');function m(e){{var r=p.getBoundingClientRect(),v=(e.clientX-r.left)/r.width*100,i=0;while(i<D.length-1&&D[i+1][0]<=v)i++;var c=D[i];x.hidden=false;x.style.left=Math.max(0,Math.min(100,v))+'%';d[0].style.top=c[4]+'%';d[1].style.top=c[5]+'%';q.textContent=c[1]+'\\n'+N[0]+' '+c[2]+'\\n'+N[1]+' '+c[3];q.className=v>55?'l':''}}p.addEventListener('pointermove',m);p.addEventListener('pointerdown',m);p.addEventListener('pointerleave',function(){{x.hidden=true}})}})()</script></section>'''
