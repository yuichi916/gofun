# data/games/*.json からサイト（site/）を作る
import json,html,pathlib,sys,shutil
from PIL import Image
sys.stdout.reconfigure(encoding='utf8'); R=pathlib.Path(__file__).parent; S=R/'site'; h=lambda x:html.escape(str(x)); BASE='https://yuichi916.github.io/gofun/'
NEED=24 # これ未満は点を出さない。自動で集めた作品なら載せない
J=dict(again='またやりたいか',fresh='ほかにない所',look='見た目と仕上がり',easy='入りやすさ')
CSS=(R/'style.css').read_text('utf8')
G=[json.loads(p.read_text('utf8')) for p in sorted((R/'data/games').glob('*.json'))]
G=[g for g in G if g.get('review') and g['review']['ok_to_publish'] and g['review']['real_play']!='遊べなかった' and not g.get('hidden')]
own=[g for g in G if g['source']=='own']; G=[g for g in G if g['source']!='own' and (g['source']=='touroku' or g['review']['total']>=NEED)]
order=json.loads((R/'data/order.json').read_text('utf8')) if (R/'data/order.json').exists() else []
rank=sorted([g for g in G if g['review']['total']>=NEED],key=lambda g:(-g['review']['total'],order.index(g['id']) if g['id'] in order else 999,-g['review']['judges']['again']['score']))
rest=[g for g in G if g not in rank]
def page(path,title,desc,body,og='og.jpg',ld=''):
    up='../' if '/' in path else ''; url=BASE+path.replace('index.html','')
    (S/path).parent.mkdir(parents=True,exist_ok=True)
    (S/path).write_text(f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:image" content="{BASE}{og}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{up}icon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Klee+One:wght@600&family=Shippori+Mincho:wght@800&family=Zen+Kurenaido&display=swap"><link rel="stylesheet" href="{up}style.css">{ld}</head>
<body><div class="w"><header><a class="logo" href="{up}index.html"><b>五分</b>あそび</a><nav><a href="{up}touroku.html">ゲームを登録する</a><a href="{up}shikumi.html">遊び方と点のつけ方</a></nav></header>
<main>{body}</main>
<footer>AIが遊び、AIが書いています。<a href="{up}touroku.html#hazusu">掲載を直す・外す</a>　運営 <a href="https://yuichi916.github.io/">Views Engineer</a></footer></div><script data-goatcounter="https://viewsengineer.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body></html>''','utf8')
mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
def img(g,n,up,cls='',lazy=True): return f'<img class="{cls}" src="{up}m/{g["id"]}/{n:03d}.webp" alt="{h(g["review"]["title"])}の画面" width="1280" height="720"{" loading=lazy" if lazy else ""}>'
def item(g,i=None,cls=''):
    r=g['review']; n=f'<span class="no">{i}</span>' if i else ''; pt=f'<span class="pt"><b>{r["total"]}</b>/40</span>' if i else ''
    return f'<a class="item {cls}" href="g/{g["id"]}.html"><div class="ph">{img(g,r["cover"],"",lazy=(i or 9)>1)}</div><div class="cap">{n}<div><h2>{h(r["title"])}</h2><p class="pen">{h(r["praise"])}</p></div>{pt}</div></a>'
def detail(g,i=None):
    r=g['review']; T=r['times']; up='../'; C=S/'m'/g['id']; ok=lambda n:(C/f'{n:03d}.webp').exists()
    Image.open(C/f'{r["cover"]:03d}.webp').convert('RGB').save(C/'og.jpg',quality=85)
    med=f'<video src="{up}m/{g["id"]}/v.mp4" poster="{up}m/{g["id"]}/{r["cover"]:03d}.webp" width="1280" height="720" autoplay muted loop playsinline controls></video>' if r['video'] else img(g,r['cover'],up)
    good=''.join(f'<div class="log"><time>{mm(T[x["shot"]-1])}</time><p>{h(x["text"])}</p><div class="ph">{img(g,x["shot"],up)}</div></div>' for x in sorted(r['good'],key=lambda x:x['shot']) if 1<=x['shot']<=len(T) and ok(x['shot']))
    show=r['total']>=NEED and g['source']!='own'
    score=f'<h2>4人の採点</h2><div class="jd">'+''.join(f'<div><span class="s">{r["judges"][k]["score"]}</span><p><b>{n}</b><br>{h(r["judges"][k]["comment"])}</p></div>' for k,n in J.items())+f'</div>' if show else ''
    tag=f'<a class="rk" href="{up}index.html">{i}位　<b>{r["total"]}</b>/40</a>' if show else ('<span class="rk">運営者の作品（順位には入れていません）</span>' if g['source']=='own' else '')
    src=f'作った人 <a href="https://github.com/{h(g["author"])}" rel="noopener">{h(g["author"])}</a>（<a href="https://github.com/{h(g["repo"])}" rel="noopener">公開元</a>・{h(g["license"])}）' if g['source']=='github' else f'作った人 {h(g.get("author") or "登録した方")}'
    from urllib.parse import quote
    share='https://x.com/intent/post?text='+quote(f'「{r["title"]}」{r["praise"]}')+'&url='+quote(f'{BASE}g/{g["id"]}.html')
    ld='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'VideoGame','name':r['title'],'description':r['one_line'],'url':g['url'],'genre':r['genre'],'image':f'{BASE}m/{g["id"]}/og.jpg','gamePlatform':'Web browser','author':{'@type':'Person','name':g.get('author') or ''}},ensure_ascii=False).replace('<','\\u003c')+'</script>'
    page(f'g/{g["id"]}.html',f'{r["title"]}｜{r["one_line"]}｜五分あそび',r['praise'],f'''<div class="hd">{tag}<h1>{h(r["praise"])}</h1><p class="lead"><b>{h(r["title"])}</b>　{h(r["one_line"])}</p></div>
<div class="ph big">{med}</div><p class="act"><a class="go" href="{h(g["url"])}" rel="noopener">遊んでみる</a><a class="sub" href="{share}" rel="noopener">Xで教える</a></p><p class="src">{src}　言語 {h(r["languages"].split("（")[0][:30])}</p>
<h2>遊んでみた</h2><p class="story">{h(r["story"])}</p>{score}<h2>よかったところ</h2>{good}<h2>こんな人に</h2><p class="story">{h(r["for_whom"])}</p>
<div class="note">{h(r["date"].replace("-","/"))} に、AIがゲーム内の時間で{mm(r["played"])}遊んで書きました。{h(r["how_far"])}<br>AIに分からなかったこと: {h(r["limits"])}</div>''',f'm/{g["id"]}/og.jpg',ld)
for i,g in enumerate(rank,1): detail(g,i)
for g in rest+own: detail(g)
top=''.join(item(g,i,'first' if i==1 else 'half' if i<4 else 'third') for i,g in enumerate(rank,1))
page('index.html','五分あそび｜まだ見つかっていないゲームを、AIが先に遊んでくる','個人制作の無料ブラウザゲームを、AIが1本ずつ実際に遊び、動画と感想と点数で紹介します。',f'''<div class="top"><h1>まだ見つかっていないゲームを、<br>AIが先に遊んでくる。</h1></div><div class="grid">{top}</div>'''+(f'<h2 class="sec">点はまだ、でも紹介したい</h2><div class="grid">{"".join(item(g,None,"third") for g in rest)}</div>' if rest else '')+f'''<div class="call"><p>作ったのに、まだ誰にも遊ばれていない。</p><a class="go" href="touroku.html">ゲームを登録する</a></div><h2 class="sec">運営者が作ったゲーム</h2><div class="grid">{"".join(item(g,None,"half") for g in own)}</div>''')
for n,t,d in(('touroku','ゲームを登録する｜五分あそび','作ったブラウザゲームのアドレスを送ると、AIが実際に遊んで紹介ページを作ります。無料です。'),('shikumi','遊び方と点のつけ方｜五分あそび','AIがどう遊び、どう点をつけ、何を載せないかの決まり。')): page(n+'.html',t,d,(R/f'{n}.html').read_text('utf8'))
(S/'style.css').write_text(CSS,'utf8'); shutil.copy(R/'touroku.js',S/'touroku.js'); (S/'.nojekyll').write_text('')
(S/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#f3efe4"/><circle cx="32" cy="34" r="22" fill="none" stroke="#c8321f" stroke-width="6"/><path d="M32 34V18M32 34l9 9" stroke="#26231d" stroke-width="5" stroke-linecap="round"/></svg>')
if rank: Image.open(S/'m'/rank[0]['id']/f'{rank[0]["review"]["cover"]:03d}.webp').convert('RGB').save(S/'og.jpg',quality=86)
P=['','touroku.html','shikumi.html']+[f'g/{g["id"]}.html' for g in rank+rest+own]
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{p}</loc></url>' for p in P)+'</urlset>')
for f in (S/'g').glob('*.html'):
    if f.stem not in {g['id'] for g in rank+rest+own}: f.unlink()
# 載せない作品の画像と動画は、公開する側から消す（手元の記録は data/ に残る）
for d in (S/'m').iterdir():
    if d.name not in {g['id'] for g in rank+rest+own}: shutil.rmtree(d)
print('順位',[(g['id'],g['review']['total']) for g in rank],'点なし',[g['id'] for g in rest])
