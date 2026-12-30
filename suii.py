# 載っている作品の数の推移（1日1本の棒）と、新着の一覧。build.py がトップで呼ぶ
import datetime as D
from html import escape as h
fd=lambda d,L:f'{d.day} {d:%b}' if L=='en' else f'{d.month}/{d.day}'
def suii(gs,add,t,L):
    ds=sorted(D.datetime.fromisoformat(add[g['id']]).date() for g in gs)
    if not ds: return ''
    end=max(D.date.today(),ds[-1]); n=(end-ds[0]).days+1; k=-(-n//14) # 棒は14本まで。長くなったら何日かおきに間引き、右端は必ず最新
    days=[end-D.timedelta(i) for i in range(0,n,k)][::-1]; N=lambda d:sum(x<=d for x in ds); top=len(ds)
    bar=''.join(f'<li><b>{N(d)}</b><i style="height:{N(d)/top*100:.1f}%"></i><span>{fd(d,L)}</span></li>' for d in days)
    return f'''<section class="su" id="suii"><div class="sh"><h2>{t("載っている作品の数")}</h2></div><p class="sn">{t("{d}に{a}本で始まり、いま{b}本。",d=fd(ds[0],L),a=f"<b>{N(ds[0])}</b>",b=f"<b>{top}</b>")}</p><ol class="sb">{bar}</ol></section>'''
def shinchaku(gs,add,t,L,title,one):
    r=''
    for g in gs:
        d=D.datetime.fromisoformat(add[g['id']])
        r+=f'<li><a href="g/{g["id"]}.html"><time datetime="{d:%Y-%m-%dT%H:%M}+09:00">{fd(d,L)}<br>{d:%H:%M}</time><span><b>{h(title(g))}</b><em>{h(one(g))}</em></span><i>{h(g.get("author") or "")}</i></a></li>'
    return f'<section id="shinchaku"><div class="sh"><h2>{t("新着")}</h2><a class="sub" href="itiran.html">{t("新しい順にぜんぶ見る")}</a></div><ol class="nl">{r}</ol></section>'
