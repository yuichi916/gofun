# data/games/*.json からサイト（site/）を作る
import json,html,pathlib,sys,shutil
from PIL import Image
sys.stdout.reconfigure(encoding='utf8'); R=pathlib.Path(__file__).parent; S=R/'site'; h=lambda x:html.escape(str(x)); BASE='https://yuichi916.github.io/gofun/'
TOP=10 # 順位と点を出すのは上位だけ。ほかは点を出さずに全部載せる
J=dict(again='またやりたいか',fresh='ほかにない所',look='見た目と仕上がり',easy='入りやすさ')
CSS=(R/'style.css').read_text('utf8')
G=[json.loads(p.read_text('utf8')) for p in sorted((R/'data/games').glob('*.json'))]
G=[g for g in G if g.get('review') and g['review']['ok_to_publish'] and g['review']['real_play']!='遊べなかった' and not g.get('hidden')]
SV=sorted([g for g in G if g.get('kind')=='service'],key=lambda g:g['review']['date'],reverse=True); G=[g for g in G if g.get('kind')!='service'] # サービスは順位に入れず、別に並べる
own=[g for g in G if g['source']=='own']; G=[g for g in G if g['source']!='own']
order=json.loads((R/'data/order.json').read_text('utf8')) if (R/'data/order.json').exists() else []
rank=sorted(G,key=lambda g:(-g['review']['total'],order.index(g['id']) if g['id'] in order else 999,-g['review']['judges']['again']['score']))[:TOP]
rest=sorted([g for g in G if g not in rank],key=lambda g:g['review']['date'],reverse=True)
TR=[g for g in rank+rest if g.get('traits')] # 地図・出会い・集計に使う作品（運営者の作品は入れない）
def near(g,n=3):
    # 好みの近い作品。点数や順位は使わない
    a=g['traits']; d=lambda b:((a['tempo']-b['tempo'])**2+(a['think']-b['think'])**2)**.5-18*len(set(a['feel'])&set(b['feel']))
    return sorted((x for x in TR if x['id']!=g['id']),key=lambda x:d(x['traits']))[:n]
KOE=json.loads((R/'data/koe.json').read_text('utf8')) if (R/'data/koe.json').exists() else []
KOE=[k for k in KOE if k['ok']][::-1]
def koe(g):
    # 人の感想。AI が書いた文とは分けて出す
    L=[k for k in KOE if k['id']==g['id']]; one=lambda k:f'<blockquote class="{"own" if k["owner"] else ""}"><p>{h(k["text"])}</p><cite>{"運営者" if k["owner"] else h(k["name"] or "名前なし")}　{h(k["date"].replace("-","/"))}</cite></blockquote>'
    mine=''.join(one(k) for k in L if k['owner']); oth=''.join(one(k) for k in L if not k['owner'])[:200000]
    return (f'<h2>運営者の感想</h2>{mine}' if mine else '')+f'''<h2 id="koe">遊んだ人の感想</h2>{oth or '<p>まだありません。最初のひとりになってください。</p>'}
<form id="kf" class="kf" data-id="{g["id"]}" novalidate><label>あなたの感想<textarea name="text" rows="3" maxlength="300" placeholder="ひとことでも、作った人の力になります"></textarea></label><label>お名前<i>任意</i><input type="text" name="name" maxlength="30" autocomplete="nickname"></label><div class="hp" aria-hidden="true"><input type="text" name="site" tabindex="-1" autocomplete="off"></div><p class="hint">人が遊んだ感想だけを載せています。内容を確かめてから、このページに載せます。</p><p><button class="go" type="submit">感想を送る</button></p><p id="kmsg" role="status"></p></form><script src="../koe.js" defer></script>'''
def page(path,title,desc,body,og='og.jpg',ld=''):
    up='../' if '/' in path else ''; url=BASE+path.replace('index.html','')
    (S/path).parent.mkdir(parents=True,exist_ok=True)
    (S/path).write_text(f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="初見"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:image" content="{BASE}{og}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{up}icon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Klee+One:wght@600&family=Shippori+Mincho:wght@800&family=Zen+Kurenaido&display=swap"><link rel="stylesheet" href="{up}style.css">{ld}</head>
<body><div class="w"><header><a class="logo" href="{up}index.html" aria-label="初見 入口へ"><b>初見</b><span>まだ誰も知らないゲームに、会いにいく。</span></a><nav><a href="{up}sagasu.html">1本さがす</a><a href="{up}matome.html">作る人のための集計</a><a href="{up}touroku.html">作品を送る</a></nav></header>
<main>{body}</main>
<footer><a href="{up}shikumi.html">このサイトのしくみ（遊んで書いているのはAIです）</a>　<a href="{up}touroku.html#hazusu">掲載を直す・外す</a>　運営 <a href="https://yuichi916.github.io/">Views Engineer</a></footer></div><script data-goatcounter="https://viewsengineer.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body></html>''','utf8')
mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
def img(g,n,up,cls='',lazy=True): return f'<img class="{cls}" src="{up}m/{g["id"]}/{n:03d}.webp" alt="{h(g["review"]["title"])}の画面" width="1280" height="720"{" loading=lazy" if lazy else ""}>'
def item(g,i=None,cls='',up=''):
    r=g['review']; n=f'<span class="no">{i}</span>' if i else ''; pt=f'<span class="pt"><b>{r["total"]}</b>/40</span>' if i else ''
    return f'<a class="item {cls}" href="{up}g/{g["id"]}.html"><div class="ph">{img(g,r["cover"],up,lazy=(i or 9)>1)}</div><div class="cap">{n}<div><h2>{h(r["title"])}</h2><p class="pen">{h(r["praise"])}</p></div>{pt}</div></a>'
def detail(g,i=None):
    sv=g.get('kind')=='service'; do='使ってみ' if sv else '遊んでみ'
    r=g['review']; T=r['times']; up='../'; C=S/'m'/g['id']; ok=lambda n:(C/f'{n:03d}.webp').exists()
    Image.open(C/f'{r["cover"]:03d}.webp').convert('RGB').save(C/'og.jpg',quality=85)
    med=f'<video src="{up}m/{g["id"]}/v.mp4" poster="{up}m/{g["id"]}/{r["cover"]:03d}.webp" width="1280" height="720" autoplay muted loop playsinline controls></video>' if r['video'] else img(g,r['cover'],up)
    good=''.join(f'<div class="log"><time>{mm(T[x["shot"]-1])}</time><p>{h(x["text"])}</p><div class="ph">{img(g,x["shot"],up)}</div></div>' for x in sorted(r['good'],key=lambda x:x['shot']) if 1<=x['shot']<=len(T) and ok(x['shot']))
    show=i is not None
    score=f'<h2>点数</h2><div class="jd">'+''.join(f'<div><span class="s">{r["judges"][k]["score"]}</span><p><b>{n}</b><br>{h(r["judges"][k]["comment"])}</p></div>' for k,n in J.items())+f'</div>' if show else ''
    tag=f'<a class="rk" href="{up}index.html">{i}位　<b>{r["total"]}</b>/40</a>' if show else ('<span class="rk">運営者の作品（順位には入れていません）</span>' if g['source']=='own' else '')
    src=f'作った人 <a href="https://github.com/{h(g["author"])}" rel="noopener">{h(g["author"])}</a>（<a href="https://github.com/{h(g["repo"])}" rel="noopener">公開元</a>・{h(g["license"])}）' if g['source']=='github' else f'作った人 {h(g.get("author") or ("@"+g["xid"] if g.get("xid") else "登録した方"))}'
    if g.get('xid'): src+=f'　<a href="https://x.com/{h(g["xid"])}" rel="nofollow ugc noopener" data-goatcounter-click="x-{g["id"]}">X @{h(g["xid"])}</a>'
    if g.get('web'): src+=f'　<a href="{h(g["web"])}" rel="nofollow ugc noopener" data-goatcounter-click="web-{g["id"]}">Webサイト</a>'
    pr=f'<h2>作った人から</h2><p class="story pr pen">{h(g["pr"])}</p>' if g.get('pr') else ''
    from urllib.parse import quote
    share='https://x.com/intent/post?text='+quote(f'「{r["title"]}」{r["praise"]}')+'&url='+quote(f'{BASE}g/{g["id"]}.html')
    like='<h2>これが好きなら</h2><div class="grid">'+''.join(item(x,None,'third','../') for x in near(g))+'</div>' if g.get('traits') and len(TR)>3 else ''
    ct=f'{r["title"]}\n{r["praise"]}\n\n{r["story"]}\n\n{g["url"]}'
    free=f'<h2>作った方へ</h2><p class="story">このページの紹介文、画面、動画は、自由に転載できます。連絡も、出どころの表記もいりません。</p><p class="act"><button class="go" type="button" id="cp" data-c="{h(ct)}">紹介文をコピー</button>'+(f'<a class="sub" href="{up}m/{g["id"]}/v.mp4" download="{g["id"]}.mp4">動画を保存</a>' if r['video'] else '')+f'<a class="sub" href="{up}m/{g["id"]}/og.jpg" download="{g["id"]}.jpg">画面を保存</a></p><script>cp.onclick=()=>navigator.clipboard.writeText(cp.dataset.c).then(()=>cp.textContent="コピーしました",()=>cp.textContent="コピーできませんでした")</script>'
    ld='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'WebApplication' if sv else 'VideoGame','name':r['title'],'description':r['one_line'],'url':g['url'],'applicationCategory' if sv else 'genre':r['genre'],'image':f'{BASE}m/{g["id"]}/og.jpg','operatingSystem' if sv else 'gamePlatform':'Web browser','author':{'@type':'Person','name':g.get('author') or ''}},ensure_ascii=False).replace('<','\\u003c')+'</script>'
    page(f'g/{g["id"]}.html',f'{r["title"]}｜{r["one_line"]}｜初見',r['praise'],f'''<div class="hd">{tag}<h1>{h(r["praise"])}</h1><p class="lead"><b>{h(r["title"])}</b>　{h(r["one_line"])}</p></div>
<div class="ph big">{med}</div><p class="act"><a class="go" href="{h(g["url"])}" rel="noopener" data-goatcounter-click="asobu-{g["id"]}">{do}る</a><a class="sub" href="{share}" rel="noopener">Xで教える</a></p><p class="src">{src}　言語 {h(r["languages"].split("（")[0][:30])}</p>{pr}
<h2>{do}た</h2><p class="story">{h(r["story"])}</p>{score}<h2>よかったところ</h2>{good}<h2>こんな人に</h2><p class="story">{h(r["for_whom"])}</p>
{koe(g)}{like}{free}<div class="note">{h(r["date"].replace("-","/"))} に、AIが{mm(r["played"])}{"使って" if sv else "遊んで"}書きました。{h(r["how_far"])}<br>確かめていないこと: {h(r["limits"])}</div>''',f'm/{g["id"]}/og.jpg',ld)
for i,g in enumerate(rank,1): detail(g,i)
for g in rest+own+SV: detail(g)
top=''.join(item(g,i,'first' if i==1 else 'third') for i,g in enumerate(rank,1))
hero=next((g for g in rank if g['id']=='twang'),rank[0])
def spots(gs,cls=''): return f'<div class="map {cls}" aria-label="ゲームの地図"><i class="ax t">じっくり考える</i><i class="ax b">考えずに手が動く</i><i class="ax l">のんびり</i><i class="ax r">いそがしい</i>'+''.join(f'<a class="sp" data-id="{g["id"]}" data-x="{g["traits"]["tempo"]}" data-y="{g["traits"]["think"]}" href="g/{g["id"]}.html" data-t="{h(g["review"]["title"])}" aria-label="{h(g["review"]["title"])}"><img src="m/{g["id"]}/{g["review"]["cover"]:03d}.webp" alt="" loading="lazy" width="1280" height="720"></a>' for g in gs)+'<b class="tip" hidden></b></div>'
ex=next((g for g in rank if g['id']=='unreadable'),rank[0])
WORRY=[('AIを使って作ったけど、出していいのかな','AIを使って作ったものは、すべて歓迎です。絵も、音楽も、プログラムも。隠さなくて大丈夫です'),('作ったのに、誰にも遊ばれない','送ると、まず1回遊ばれます。フォロワーの数は関係ありません'),('紹介文も動画も、作る気力が残っていない','見どころ動画と感想のページができます。文も画面も動画も、自由に転載できます'),('どこでつまずかれるのか、自分では分からない','初めて触って迷った所を、画面つきのメモで作った人にだけ渡します'),('告知しても、その日のうちに流れて消える','ページはずっと残ります。地図と「1本さがす」から、あとからでも見つかります'),('好きそうな人に、届かない','気分や時間を選んだ人に、合うゲームとして出ます。順位も人気も関係ありません')]
T={g['id']:g['review']['title'] for g in rank+rest+own+SV}
vo=[f'<blockquote><p>{h(k["text"])}</p><cite>{"運営者" if k["owner"] else h(k["name"] or "名前なし")}　<a href="g/{k["id"]}.html">{h(T[k["id"]])}</a></cite></blockquote>' for k in KOE if k['id'] in T][:4]
page('index.html','初見（しょけん）｜個人制作のゲームの紹介。作ったのに遊ばれない、を終わらせる','個人で作ったゲームやサービスのアドレスを送ると、見どころ動画と感想のついた紹介ページができ、好みの合う人の前に出ます。無料。',f'''<section class="hero"><div><h1>作ったのに<br>遊ばれない、を<br>終わらせる。</h1><p>個人で作ったゲームやサービスに、最初の紹介ページを。アドレスを送るだけ、無料です。<b>AIを使って作ったものも、すべてOK。</b></p><p class="act"><a class="go" href="touroku.html">作品を送る</a><a class="sub" href="sagasu.html">遊ぶ1本をさがす</a></p></div><a class="ph" href="g/{hero["id"]}.html"><video src="m/{hero["id"]}/v.mp4" poster="m/{hero["id"]}/{hero["review"]["cover"]:03d}.webp" width="1280" height="720" autoplay muted loop playsinline></video><span class="pen">「{h(hero["review"]["title"])}」のページ</span></a></section>
<h2 class="sec">ひとりで作っていると</h2><dl class="wor">{"".join(f'<div><dt class="pen">{a}</dt><dd>{b}</dd></div>' for a,b in WORRY)}</dl>
<h2 class="sec">いま載っている{len(TR)}本の地図</h2>{spots(TR)}<p class="act"><a class="go" href="sagasu.html">気分から1本さがす</a><a class="sub" href="matome.html">作る人のための集計</a></p>
'''+(f'<h2 class="sec">遊んだ人の感想</h2><div class="vo">{"".join(vo)}</div>' if vo else '')+f'''<h2 class="sec">トップ10</h2><div class="grid">{top}</div>'''+(f'<h2 class="sec">ほかの作品</h2><div class="grid">{"".join(item(g,None,"third") for g in rest)}</div>' if rest else '')+(f'<h2 class="sec">ゲーム以外のサービス</h2><div class="grid">{"".join(item(g,None,"third") for g in SV)}</div>' if SV else '')+f'''<div class="call"><p>次は、あなたの作品を。</p><a class="go" href="touroku.html">作品を送る</a></div><h2 class="sec">運営者が作ったゲーム</h2><div class="grid">{"".join(item(g,None,"half" if len(own)==2 else "third") for g in own)}</div><script src="sagasu.js" defer></script>''')
# 1本さがす
Q=[('feel','どんな気分',['すっきりしたい','頭を使いたい','のんびりしたい','点を競いたい','物語や景色にひたりたい']),('session','あそぶ時間',['1分くらい','5分くらい','じっくり']),('words','ことば',['英語は読みたくない','簡単な英語なら読む']),('hands','操作',['マウスだけ'])]
data=json.dumps([dict(id=g['id'],t=g['review']['title'],p=g['review']['praise'],c=g['review']['cover'],u=g['url'],w=g['review']['for_whom'],**{k:g['traits'][k] for k in('feel','session','words','hands')}) for g in TR],ensure_ascii=False).replace('<','\\u003c')
page('sagasu.html','気分から1本さがす｜初見','気分と時間を選ぶと、個人制作のゲームから合う3本を出します。人気や順位は使いません。',f'''<div class="hd"><h1>いま、どんな気分ですか。</h1><p class="lead">個人で作られた{len(TR)}本から、合う3本を出します。</p></div><form id="q">{"".join(f'<fieldset><legend>{l}</legend>'+"".join(f'<label class="op"><input type="radio" name="{k}" value="{o}"><span>{o}</span></label>' for o in O)+f'<label class="op"><input type="radio" name="{k}" value="" checked><span>どれでも</span></label></fieldset>' for k,l,O in Q)}</form>
<h2 id="rh" aria-live="polite">この3本</h2><div class="grid" id="res"></div><p class="act"><button class="go" id="more" type="button">ほかの3本</button></p>
<h2>地図で見る</h2><p>選んだ気分に合う作品だけが、はっきり残ります。</p>{spots(TR)}<p class="src">人気も点数も使わず、好みだけで選んでいます。同じくらい合う作品は、開くたびに順番が変わります。</p><script id="gd" type="application/json">{data}</script><script src="sagasu.js" defer></script>''')
# 作る人のための集計。作品名は出さない
from collections import Counter
import statistics as st
n=len(TR); kc=Counter(k for g in TR for k in {k for k,s in zip(g['traits']['stuck_kinds'],g['review']['stuck']) if s['cause']=='作品'})
fs=sorted(g['review']['times'][g['traits']['first_shot']-1] for g in TR); med=st.median(fs)
def bars(c,unit='本'):
    m=max(c.values()); return '<table class="bars">'+''.join(f'<tr><th>{h(k)}</th><td><span style="width:{v/m*82:.1f}%"></span><b>{v}{unit}</b></td></tr>' for k,v in c.items())+'</table>'
quad=Counter({k:0 for k in('のんびりで、よく考える','いそがしくて、よく考える','のんびりで、考えずに手が動く','いそがしくて、考えずに手が動く')})
for g in TR: quad[('のんびりで、' if g['traits']['tempo']<50 else 'いそがしくて、')+('よく考える' if g['traits']['think']>=50 else '考えずに手が動く')]+=1
gap=min(quad,key=quad.get)
B=[('10秒まで',0,10),('30秒まで',10,30),('1分まで',30,60),('2分まで',60,120),('それより後',120,1e9)]
only=lambda k,O:{o:sum(g['traits'][k]==o for g in TR) for o in O}
page('matome.html','作る人のための集計｜初見',f'個人制作のゲーム{n}本を同じ条件で遊んで集めた、つまずいた所と、面白くなるまでの時間。',f'''<div class="hd"><h1>みんな、どこで<br>つまずかれているのか。</h1><p class="lead">載っている{n}本を、同じ5分・同じ画面の大きさで初めて遊んだ記録です。作品名は出していません。</p></div>
<h2>迷った所があった作品の数</h2>{bars(dict(sorted(((k,v) for k,v in kc.items() if k!='そのほか'),key=lambda x:-x[1])))}
<h2>面白い場面が最初に出るまで</h2><p class="big1"><b>{med:.0f}</b>秒<span>まん中の作品</span></p>{bars({a:sum(lo<x<=hi for x in fs) for a,lo,hi in B})}
<h2>まだ空いている場所</h2><p>いちばん少ないのは「{gap}」ゲームで、{n}本のうち{quad[gap]}本です。</p>{spots(TR)}<h2>1回の長さ</h2>{bars(only('session',['1分くらい','5分くらい','じっくり']))}<h2>ことば</h2>{bars(only('words',['言葉がいらない','日本語で遊べる','英語が読めれば']))}
<div class="call"><p>あなたのゲームは、どこで迷われるでしょう。</p><a class="go" href="touroku.html">作品を送る</a></div>
<div class="note">1本を1回ずつ、AIが日本語の人の立場で遊んだ記録からの集計です。{n}本とまだ少なく、選び方にも偏りがあるので、世の中のゲーム全体の割合ではありません。時間はゲームの中の時計で数え、読んだり考えたりした時間は入っていません。作品が増えるたびに、自動で数え直します。</div><script src="sagasu.js" defer></script>''')
for n,t,d in(('touroku','作品を送る｜初見','作ったゲームやサービスのアドレスを送ると、見どころ動画と感想のついた紹介ページができます。無料です。'),('shikumi','このサイトのしくみ｜初見','どう遊び、どう点をつけ、何を載せないかの決まり。')): page(n+'.html',t,d,(R/f'{n}.html').read_text('utf8'))
(S/'style.css').write_text(CSS,'utf8'); [shutil.copy(R/f,S/f) for f in('touroku.js','sagasu.js','koe.js')]; (S/'.nojekyll').write_text('')
(S/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#f3efe4"/><rect x="4" y="4" width="56" height="56" rx="5" fill="#c8321f"/><text x="32" y="48" font-size="44" font-weight="800" font-family="Shippori Mincho,Yu Mincho,Hiragino Mincho ProN,serif" text-anchor="middle" fill="#f3efe4">初</text></svg>','utf8')
if rank: Image.open(S/'m'/rank[0]['id']/f'{rank[0]["review"]["cover"]:03d}.webp').convert('RGB').save(S/'og.jpg',quality=86)
P=['','sagasu.html','matome.html','touroku.html','shikumi.html']+[f'g/{g["id"]}.html' for g in rank+rest+own+SV]
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{p}</loc></url>' for p in P)+'</urlset>')
for f in (S/'g').glob('*.html'):
    if f.stem not in {g['id'] for g in rank+rest+own+SV}: f.unlink()
# 載せない作品の画像と動画は、公開する側から消す（手元の記録は data/ に残る）
for d in (S/'m').iterdir():
    if d.name not in {g['id'] for g in rank+rest+own+SV}: shutil.rmtree(d)
print('順位',[(g['id'],g['review']['total']) for g in rank],'点なし',[g['id'] for g in rest])
