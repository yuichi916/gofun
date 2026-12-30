# 作品の画面から、そのページの色を1つ拾う。色みのはっきりした大きな面を選び、上に載せる文字の色（墨か白）も決める
import colorsys,functools
from PIL import Image
INK=(16,18,20)
def lum(c): return sum(w*((v/255/12.92) if v/255<=.03928 else ((v/255+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),c))
def con(a,b): x,y=sorted((lum(a),lum(b)),reverse=True); return (x+.05)/(y+.05)
hx=lambda c:'#%02x%02x%02x'%tuple(c)
@functools.lru_cache(None)
def iro(path):
    im=Image.open(path).convert('RGB').resize((160,90)); q=im.quantize(24,method=Image.Quantize.MEDIANCUT); pal=q.getpalette(); best=None
    for n,i in q.getcolors():
        c=tuple(pal[i*3:i*3+3]); H,L,S=colorsys.rgb_to_hls(*(v/255 for v in c)); chroma=(max(c)-min(c))/255
        v=chroma**1.3*(n/14400)**.35*(1 if .2<L<.85 else .4)*(.4 if .01<H<.13 and chroma<.62 else 1)  # 茶色ばかりにならないように
        if best is None or v>best[0]: best=(v,H,L,S,chroma)
    _,H,L,S,ch=best
    if ch<.12: L,S=.2,min(S,.12)      # 色みの無い作品は墨に寄せる
    else: L=min(.78,max(.34,L)); S=min(.92,max(.45,S))
    rgb=lambda L:tuple(round(v*255) for v in colorsys.hls_to_rgb(H,L,S))
    c=rgb(L); on=INK if con(c,INK)>=con(c,(255,255,255)) else (255,255,255)
    while con(c,on)<5.2: L+=.01 if on==INK else -.01; c=rgb(L)
    # 白い地の上で文字や印に使う濃いほう
    D=min(L,.42); d=rgb(D)
    while con(d,(255,255,255))<4.8: D-=.01; d=rgb(D)
    return hx(c),hx(on),hx(d)
