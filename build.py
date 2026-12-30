# data/games/*.json からサイト（site/）を作る。日本語は site/ の直下、ほかの言語は site/en/ などに同じ形で並べる
# python build.py          … 全部作る（訳の無い言葉が残っていたら止まる）
# python build.py --words  … 画面の言葉を tmp/words.json に書き出すだけ（engine/yaku.py ui が訳す）
import json,html,pathlib,sys,shutil,re
from collections import Counter
from urllib.parse import quote
import statistics as st
from PIL import Image,ImageDraw,ImageFont
from iro import iro
sys.stdout.reconfigure(encoding='utf8'); R=pathlib.Path(__file__).parent; S=R/'site'; h=lambda x:html.escape(str(x)); BASE='https://yuichi916.github.io/gofun/'
WORDS='--words' in sys.argv
CATCH=json.loads((R/'data/catch.json').read_text('utf8')) if (R/'data/catch.json').exists() else {} # 作品を一言で表すコピー。engine/kyatchi.py が作る。手で直してよい
LANGS={'ja':('ja','日本語',''),'en':('en','English','en/'),'zh':('zh-Hans','简体中文','zh/'),'zh-hant':('zh-Hant','繁體中文','zh-hant/'),'ko':('ko','한국어','ko/')} # 名前: (html の lang, 表に出す名前, 置き場)
FONT={'ja':'','en':'','zh':'&family=Noto+Sans+SC:wght@400;700;900','zh-hant':'&family=Noto+Sans+TC:wght@400;700;900','ko':'&family=Noto+Sans+KR:wght@400;700;900'}
SITE={'ja':'初見','en':'Shoken 初見','zh':'初見','zh-hant':'初見','ko':'Shoken 初見'}
UI=json.loads((R/'yaku/ui.json').read_text('utf8')) if (R/'yaku/ui.json').exists() else {}
L='ja'; USED={}; MISS=set()
def t(s,**k):
    USED[s]=1
    if L!='ja':
        if s in UI: s=UI[s][L]
        else: MISS.add(s)
    return s.format(**k) if k else s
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
ALL=rank+rest+own+SV; NO={g['id']:i for i,g in enumerate(rank,1)}
for g in ALL:
    C=S/'m'/g['id']; f=C/f'{g["review"]["cover"]:03d}.webp'; g['iro']=iro(str(f))
    if not WORDS: Image.open(f).convert('RGB').save(C/'og.jpg',quality=85)
    p=R/f'data/yaku/{g["id"]}.json'; y=json.loads(p.read_text('utf8')) if p.exists() else {}
    g['tr']={l:y[l] for l in LANGS if l in y and len(y[l]['good'])==len(g['review']['good'])}
def T(g,k):
    # 作品の文。k は 'praise' や 'judges.again' や 'good.0'
    a,_,b=k.partition('.')
    if L=='ja':
        r=g['review']; return r['judges'][b]['comment'] if a=='judges' else r['good'][int(b)]['text'] if a=='good' else r.get(a,'')
    y=g['tr'][L].get(a,''); return y[b] if a=='judges' else y[int(b)] if a=='good' else y
has=lambda g:L=='ja' or L in g['tr']
sty=lambda g:'--c:%s;--on:%s;--d:%s'%g['iro']
def near(g,n=3):
    # 好みの近い作品。点数や順位は使わない
    a=g['traits']; d=lambda b:((a['tempo']-b['tempo'])**2+(a['think']-b['think'])**2)**.5-18*len(set(a['feel'])&set(b['feel']))
    return sorted((x for x in TR if x['id']!=g['id'] and has(x)),key=lambda x:d(x['traits']))[:n]
KOE=json.loads((R/'data/koe.json').read_text('utf8')) if (R/'data/koe.json').exists() else []
KOE=[k for k in KOE if k['ok']][::-1]
def koe(g,rt):
    # 人の感想。AI が書いた文とは分けて出す。訳さず、書かれた言葉のまま
    M=[k for k in KOE if k['id']==g['id']]; one=lambda k:f'<blockquote><p>{h(k["text"])}</p><cite>{t("運営者") if k["owner"] else h(k["name"] or t("名前なし"))}　{h(k["date"].replace("-","/"))}</cite></blockquote>'
    mine=''.join(one(k) for k in M if k['owner']); oth=''.join(one(k) for k in M if not k['owner'])
    return (f'<section><h2>{t("運営者の感想")}</h2>{mine}</section>' if mine else '')+f'''<section class="two" id="koe"><h2>{t("遊んだ人の感想")}</h2><div>{oth or f'<p>{t("まだありません。最初のひとりになってください。")}</p>'}
<form id="kf" data-id="{g["id"]}" novalidate><label>{t("あなたの感想")}<textarea name="text" rows="3" maxlength="300" placeholder="{h(t("ひとことでも、作った人の力になります"))}"></textarea></label><label>{t("お名前")}<i>{t("任意")}</i><input type="text" name="name" maxlength="30" autocomplete="nickname"></label><div class="hp" aria-hidden="true"><input type="text" name="site" tabindex="-1" autocomplete="off"></div><p class="hint">{t("人が遊んだ感想だけを載せています。内容を確かめてから、このページに載せます。")}</p><p><button class="go" type="submit">{t("感想を送る")}</button></p><p id="kmsg" role="status"></p></form></div></section><script src="{rt}koe.js" defer></script>'''
def han(g,sv,rt):
    # 押すだけの反応。0人のときは数字を出さない（作った人がさびしくならないように）
    B=[('omoshiroi',t('便利だった') if sv else t('面白かった')),('mata',t('また使いたい') if sv else t('またやりたい')),('suki',t('雰囲気が好き')),('ouen',t('応援してる'))]
    return f'<div class="han" id="han" data-id="{g["id"]}" role="group" aria-label="{h(t("ひと押しで伝える"))}"><p>{t("使ってみて、どうでしたか" if sv else "遊んでみて、どうでしたか")}</p>'+''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{x}<span></span></button>' for k,x in B)+f'<p id="hmsg" role="status"></p></div><script src="{rt}hannou.js" defer></script>'
JSW=[w for f in('touroku.js','koe.js','sagasu.js','hannou.js') for w in re.findall(r"_\('([^']+)'\)",(R/f).read_text('utf8'))]
FEEL=['すっきりしたい','頭を使いたい','のんびりしたい','点を競いたい','物語や景色にひたりたい']; SES=['1分くらい','5分くらい','じっくり']; WD=['言葉がいらない','日本語で遊べる','英語が読めれば']; HAND=['マウスだけ','キーボードも使う']
PEN={} # ページごとの、在る言語
OUT={}
def page(path,title,desc,body,og='shoken.jpg',ld='',langs=None):
    d=LANGS[L][2]; deep=path.count('/'); up='../'*deep; rt=up+('../' if d else ''); at=lambda l:BASE+LANGS[l][2]+path.replace('index.html',''); url=at(L); ls=langs or list(LANGS)
    alt=''.join(f'<link rel="alternate" hreflang="{LANGS[l][0]}" href="{at(l)}">' for l in ls)+f'<link rel="alternate" hreflang="x-default" href="{at("ja")}">'
    here=path.split('/')[0]; lk=lambda l,c='':f'<a href="{rt}{LANGS[l][2]}{path}" lang="{LANGS[l][0]}" hreflang="{LANGS[l][0]}">{LANGS[l][1]}</a>'
    nav=''.join(f'<a href="{up}{p}"{" aria-current=page" if p==here else ""}>{x}</a>' for p,x in(('sagasu.html',t('1本さがす')),('matome.html',t('作る人のための集計')),('touroku.html',t('作品を送る'))))
    js=''.join((json.dumps({w:t(w) for w in dict.fromkeys(JSW+FEEL+SES+WD+HAND)},ensure_ascii=False).replace('<','\\u003c'),)) if L!='ja' or WORDS else ''
    # 日本語のページを、ほかの言語の人が開いたときだけ、その言語の案内を1行出す。勝手には移さない
    bar='''<script>(()=>{const n=(navigator.languages||[navigator.language])[0].toLowerCase(),k=/^ja/.test(n)?0:/^zh.*(tw|hk|mo|hant)/.test(n)?'zh-hant':/^zh/.test(n)?'zh':/^ko/.test(n)?'ko':'en',m=%s;if(!k||!m[k])return;const p=document.createElement('p');p.className='kotoba';const a=document.createElement('a');a.href=m[k][0];a.lang=k;a.textContent=m[k][1];p.append(a);document.body.prepend(p)})()</script>'''%json.dumps({l:[rt+LANGS[l][2]+path,x] for l,x in(('en','Read this page in English'),('zh','阅读简体中文版'),('zh-hant','閱讀繁體中文版'),('ko','한국어로 보기')) if l in ls},ensure_ascii=False) if L=='ja' else ''
    OUT[d+path]=f'''<!doctype html>
<html lang="{LANGS[L][0]}" data-rt="{rt}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{url}">{alt}<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE[L]}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:image" content="{BASE}{og}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{rt}icon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Zen+Kaku+Gothic+New:wght@400;700;900{FONT[L]}&display=swap"><link rel="stylesheet" href="{rt}style.css">{ld}{f"<script>window.L={js}</script>" if js else ""}</head>
<body>{bar}<header><a class="logo" href="{up}index.html" aria-label="{h(t("初見 入口へ"))}"><b lang="ja">初見</b>{"<i>Shoken</i>" if L in ("en","ko") else ""}<span>{t("まだ誰も知らないゲームに、会いにいく。")}</span></a><nav>{nav}</nav><details class="lang"><summary>{LANGS[L][1]}</summary><div>{"".join(lk(l) for l in ls if l!=L)}</div></details></header>
<main>{body}</main>
<footer><a href="{up}shikumi.html">{t("このサイトのしくみ（遊んで書いているのはAIです）")}</a><a href="{up}touroku.html#hazusu">{t("掲載を直す・外す")}</a><span>{t("運営")} <a href="https://yuichi916.github.io/{"" if L=="ja" else "en/"}">Views Engineer</a></span><nav class="ls" aria-label="Language">{"".join(lk(l) for l in ls if l!=L)}</nav></footer><script src="{rt}ugoki.js" defer></script><script data-goatcounter="https://viewsengineer.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body></html>'''
mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
def img(g,n,rt,lazy=True): return f'<img src="{rt}m/{g["id"]}/{n:03d}.webp" alt="{h(g["review"]["title"])}" width="1280" height="720"{" loading=lazy" if lazy else ""}>'
gloss=lambda g:f'<span class="g">{h(g["tr"][L]["title_sub"])}</span>' if L!='ja' and g['tr'][L].get('title_sub') and g['tr'][L]['title_sub']!=g['review']['title'] else ''
vid=lambda g,rt:f' data-v="{rt}m/{g["id"]}/v.mp4"' if g['review']['video'] else ''
def item(g,i,up,rt):
    r=g['review']; pt=f'<span class="pt"><b class="n">{r["total"]}</b>/40</span>' if i else ''
    return f'<a class="item" style="{sty(g)}" href="{up}g/{g["id"]}.html"{vid(g,rt)}><div class="ph">{img(g,r["cover"],rt)}{f"""<span class="n">{i}</span>""" if i else ""}</div><div class="cap"><div><h3>{h(r["title"])}{gloss(g)}</h3><p>{h(T(g,"praise"))}</p></div>{pt}</div></a>'
def detail(g,rt):
    sv=g.get('kind')=='service'; r=g['review']; X=r['times']; up='../'; C=S/'m'/g['id']; ok=lambda n:(C/f'{n:03d}.webp').exists(); i=NO.get(g['id']); f=g.get('traits') or {}
    med=f'<video src="{rt}m/{g["id"]}/v.mp4" poster="{rt}m/{g["id"]}/{r["cover"]:03d}.webp" width="1280" height="720" autoplay muted loop playsinline controls></video>' if r['video'] else img(g,r['cover'],rt,False)
    good=''.join(f'<figure>{img(g,x["shot"],rt)}<figcaption><time class="n">{mm(X[x["shot"]-1])}</time><p>{h(T(g,f"good.{n}"))}</p></figcaption></figure>' for n,x in sorted(enumerate(r['good']),key=lambda a:a[1]['shot']) if 1<=x['shot']<=len(X) and ok(x['shot']))
    score=f'<section><h2>{t("点数")}</h2><div class="jd">'+''.join(f'<div><span class="n">{r["judges"][k]["score"]}</span><b>{t(n)}</b><p>{h(T(g,f"judges.{k}"))}</p></div>' for k,n in J.items())+'</div></section>' if i else ''
    tag=f'<a class="rk" href="{up}index.html">{t("{i}位",i=i)}　<b class="n">{r["total"]}</b>/40</a>' if i else (f'<span class="rk">{t("運営者の作品（順位には入れていません）")}</span>' if g['source']=='own' else '')
    F=[(t('作った人'),f'<a href="https://github.com/{h(g["author"])}" rel="noopener">{h(g["author"])}</a>' if g['source']=='github' else h(g.get('author') or ('@'+g['xid'] if g.get('xid') else t('登録した方'))))]
    if g['source']=='github': F.append((t('公開元'),f'<a href="https://github.com/{h(g["repo"])}" rel="noopener">GitHub</a>（{h(g["license"])}）'))
    if g.get('xid'): F.append(('X',f'<a href="https://x.com/{h(g["xid"])}" rel="nofollow ugc noopener" data-goatcounter-click="x-{g["id"]}">@{h(g["xid"])}</a>'))
    if g.get('web'): F.append((t('Webサイト'),f'<a href="{h(g["web"])}" rel="nofollow ugc noopener" data-goatcounter-click="web-{g["id"]}">{h(re.sub("^https?://(www[.])?","",g["web"]).strip("/")[:40])}</a>'))
    F.append((t('言語'),h(re.split('[（(]',T(g,'languages'))[0].strip()[:40])))
    if f.get('session'): F.append((t('1回の長さ'),t(f['session'])))
    if f.get('hands') in HAND: F.append((t('操作'),t(f['hands'])))
    fact='<dl class="fact">'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in F)+'</dl>'
    pr=f'<section class="two"><h2>{t("作った人から")}</h2><p class="pr">{h(g["pr"])}</p></section>' if g.get('pr') else ''
    url=f'{BASE}{LANGS[L][2]}g/{g["id"]}.html'; share='https://x.com/intent/post?text='+quote((f'「{r["title"]}」' if L=='ja' else r['title']+' — ')+T(g,'praise'))+'&url='+quote(url)
    like=f'<section><h2>{t("これが好きなら")}</h2><div class="grid">'+''.join(item(x,None,up,rt) for x in near(g))+'</div></section>' if f and len(TR)>3 else ''
    c=CATCH.get(g['id'],{}).get(L,''); ct=f'{r["title"]}\n{c+chr(10) if c else ""}{T(g,"praise")}\n\n{T(g,"story")}\n\n{g["url"]}'
    free=f'<section class="two"><h2>{t("作った方へ")}</h2><div><p class="story">{t("このページの紹介文、画面、動画は、自由に転載できます。連絡も、出どころの表記もいりません。")}</p><p class="act"><button class="go" type="button" id="cp" data-c="{h(ct)}" data-a="{h(t("コピーしました"))}" data-b="{h(t("コピーできませんでした"))}">{t("紹介文をコピー")}</button>'+(f'<a class="sub" href="{rt}m/{g["id"]}/v.mp4" download="{g["id"]}.mp4">{t("動画を保存")}</a>' if r['video'] else '')+f'<a class="sub" href="{rt}m/{g["id"]}/og.jpg" download="{g["id"]}.jpg">{t("画面を保存")}</a></p></div></section><script>cp.onclick=()=>navigator.clipboard.writeText(cp.dataset.c).then(()=>cp.textContent=cp.dataset.a,()=>cp.textContent=cp.dataset.b)</script>'
    ld='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'WebApplication' if sv else 'VideoGame','name':r['title'],'description':T(g,'one_line'),'url':g['url'],'inLanguage':LANGS[L][0],'image':f'{BASE}m/{g["id"]}/og.jpg','operatingSystem' if sv else 'gamePlatform':'Web browser','author':{'@type':'Person','name':g.get('author') or ''}},ensure_ascii=False).replace('<','\\u003c')+'</script>'
    made=t('{d} に、AIが{m}使って書きました。' if sv else '{d} に、AIが{m}遊んで書きました。',d=h(r['date'].replace('-','/')),m=mm(r['played']))
    yk=t('このページは、日本語の紹介文をAIが訳したものです。'); yk='' if L=='ja' else f'<p>{yk}</p>'
    page(f'g/{g["id"]}.html',f'{r["title"]}｜{T(g,"one_line")}｜{SITE[L]}',T(g,'praise'),f'''<div style="{sty(g)}"><div class="band on-c">{tag}<h1>{h(c or T(g,"praise"))}</h1><p class="lead"><b>{h(r["title"])}</b>{h(T(g,"one_line"))}</p>{f'<p class="say">{h(T(g,"praise"))}</p>' if c else ''}</div>
<div class="pw"><div class="big">{med}</div><p class="act"><a class="go" href="{h(g["url"])}" rel="noopener" data-goatcounter-click="asobu-{g["id"]}">{t("使ってみる" if sv else "遊んでみる")}</a><a class="sub" href="{h(share)}" rel="noopener">{t("Xで教える")}</a></p>
{han(g,sv,rt)}<section class="read"><div><h2>{t("使ってみた" if sv else "遊んでみた")}</h2><p class="story" style="margin-top:26px">{h(T(g,"story"))}</p><p class="story" style="margin-top:26px"><b>{t("こんな人に")}</b><br>{h(T(g,"for_whom"))}</p></div>{fact}</section>
{pr}{score}<section><h2>{t("よかったところ")}</h2><div class="good">{good}</div></section>
{koe(g,rt)}{like}{free}<div class="note"><p>{made} {h(T(g,"how_far"))}</p><p>{t("確かめていないこと: ")}{h(T(g,"limits"))}</p>{yk}</div></div></div>''',f'm/{g["id"]}/og.jpg',ld,[l for l in LANGS if l=='ja' or l in g['tr']])
def spots(gs,rt): return f'<div class="field"><div class="mw"><span class="t">{t("じっくり考える")}</span><span class="v">{t("のんびり")}</span><div class="map">'+''.join(f'<a class="sp" style="{sty(g)}" data-id="{g["id"]}" data-x="{g["traits"]["tempo"]}" data-y="{g["traits"]["think"]}" href="g/{g["id"]}.html" data-t="{h(g["review"]["title"])}" aria-label="{h(g["review"]["title"])}"><img src="{rt}m/{g["id"]}/{g["review"]["cover"]:03d}.webp" alt="" loading="lazy" width="1280" height="720"></a>' for g in gs)+f'<b class="tip" hidden></b></div><span class="v">{t("いそがしい")}</span><span class="b">{t("考えずに手が動く")}</span></div></div>'
WORRY=[('AIを使って作ったけど、出していいのかな','AIを使って作ったものは、すべて歓迎です。絵も、音楽も、プログラムも。隠さなくて大丈夫です。'),('作ったのに、誰にも遊ばれない','送ると、まず1回遊ばれます。フォロワーの数は関係ありません。'),('紹介文も動画も、作る気力が残っていない','見どころ動画と感想のページができます。文も画面も動画も、自由に転載できます。'),('どこでつまずかれるのか、自分では分からない','初めて触って迷った所を、画面つきのメモで作った人にだけ渡します。'),('海外の人にも遊んでほしい','紹介ページは、日本語のほかに英語、中国語、韓国語でもできます。'),('好きそうな人に、届かない','気分や時間を選んだ人に、合うゲームとして出ます。順位も人気も関係ありません。')]
def build():
    d=LANGS[L][2]; rt='../' if d else ''; A=lambda gs:[g for g in gs if has(g)]; tr=A(TR); n=len(TR); names={g['id']:g['review']['title'] for g in A(ALL)}
    for g in A(ALL): detail(g,'../'+rt)
    # 入口
    vs=[g for g in A(rank) if g['review']['video']]; vs=[g for g in vs if g['id']=='overrush']+[g for g in vs if g['id']!='overrush']; vs=vs[:6]; a=vs[0]
    sd=json.dumps([dict(v=f'{rt}m/{g["id"]}/v.mp4',p=f'{rt}m/{g["id"]}/{g["review"]["cover"]:03d}.webp',u=f'g/{g["id"]}.html',t=g['review']['title'],s=sty(g)) for g in vs],ensure_ascii=False).replace('<','\\u003c')
    hero=f'''<section class="stage on-c" style="{sty(a)}"><div class="say"><h1>{t("作ったのに<br>遊ばれない、を<br>終わらせる。")}</h1><p>{t("個人で作ったゲームやサービスに、最初の紹介ページを。アドレスを送るだけ、無料です。<b>AIを使って作ったものも、すべてOK。</b>")}</p><p class="act"><a class="go" href="touroku.html">{t("作品を送る")}</a><a class="sub" href="sagasu.html">{t("遊ぶ1本をさがす")}</a></p></div><div class="scr"><video class="on" src="{rt}m/{a["id"]}/v.mp4" poster="{rt}m/{a["id"]}/{a["review"]["cover"]:03d}.webp" muted loop playsinline aria-hidden="true"></video><video muted loop playsinline aria-hidden="true"></video><div class="now"><a href="g/{a["id"]}.html">{h(a["review"]["title"])}</a><button type="button" data-a="{h(t("止める"))}" data-b="{h(t("動かす"))}">{t("止める")}</button></div></div></section><script id="sd" type="application/json">{sd}</script>'''
    wor=f'<section class="two"><h2>{t("ひとりで作っていると")}</h2><dl class="wor">'+''.join(f'<div><dt>{"「"+x+"」" if L=="ja" else t(x)}</dt><dd>{t(y)}</dd></div>' for x,y in WORRY)+'</dl></section>'
    [t(x) for x,_ in WORRY]
    r1=A(rank)[0]; ichi=f'<a class="ichi item" style="{sty(r1)}" href="g/{r1["id"]}.html"{vid(r1,rt)}><div class="ph">{img(r1,r1["review"]["cover"],rt)}</div><div class="in"><span class="n">{NO[r1["id"]]}</span><h3>{h(r1["review"]["title"])}{gloss(r1)}</h3><p>{h(T(r1,"praise"))}</p><span class="pt"><b class="n">{r1["review"]["total"]}</b>/40</span></div></a>'
    vo=[f'<blockquote><p>{h(k["text"])}</p><cite>{t("運営者") if k["owner"] else h(k["name"] or t("名前なし"))}　<a href="g/{k["id"]}.html">{h(names[k["id"]])}</a></cite></blockquote>' for k in KOE if k['id'] in names][:4]
    sec=lambda ti,b:f'<section><h2>{ti}</h2>{b}</section>'; grid=lambda gs,c='':f'<div class="grid {c}">'+''.join(item(g,NO.get(g['id']),'',rt) for g in gs)+'</div>'
    page('index.html',f'{SITE[L]}{"（しょけん）" if L=="ja" else ""}｜{t("個人制作のゲームの紹介。作ったのに遊ばれない、を終わらせる")}',t('個人で作ったゲームやサービスのアドレスを送ると、見どころ動画と感想のついた紹介ページができ、好みの合う人の前に出ます。無料。'),hero+'<div class="w">'+wor+sec(t('トップ10'),ichi+grid(A(rank)[1:]))
      +sec(t('いま載っている{n}本の地図',n=len(tr)),spots(tr,rt)+f'<p class="act"><a class="go" href="sagasu.html">{t("気分から1本さがす")}</a><a class="sub" href="matome.html">{t("作る人のための集計")}</a></p>')
      +(sec(t('遊んだ人の感想'),f'<div class="vo">{"".join(vo)}</div>') if vo else '')+(sec(t('ほかの作品'),grid(A(rest))) if A(rest) else '')+(sec(t('ゲーム以外のサービス'),grid(A(SV))) if A(SV) else '')
      +f'</div><section class="call"><p>{t("次は、あなたの作品を。")}</p><a class="go" href="touroku.html">{t("作品を送る")}</a></section><div class="w">'+(sec(t('運営者が作ったゲーム'),grid(A(own),'half' if len(own)==2 else '')) if A(own) else '')+f'</div><script src="{rt}sagasu.js" defer></script>')
    # 1本さがす。値は日本語のまま、見せる言葉だけ訳す
    words=[(x,t(x)) for x in('英語は読みたくない','簡単な英語なら読む')] if L=='ja' else []
    w2=[('読まない',t('文字を読まずに遊びたい')),('読める',{'en':t('英語で遊べればいい'),'zh':t('中国語で遊べればいい'),'zh-hant':t('中国語で遊べればいい'),'ko':t('韓国語で遊べればいい')}.get(L,''))]
    [t(x) for x in('英語で遊べればいい','中国語で遊べればいい','韓国語で遊べればいい')] if WORDS else 0
    Q=[('feel',t('どんな気分'),[(x,t(x)) for x in FEEL]),('session',t('あそぶ時間'),[(x,t(x)) for x in SES]),('words',t('ことば'),words or w2),('hands',t('操作'),[('マウスだけ',t('マウスだけ'))])]
    can={'en':'英語','zh':'中国語','zh-hant':'中国語','ko':'韓国語'}.get(L,'日本語')
    data=json.dumps([dict(id=g['id'],t=g['review']['title'],p=T(g,'praise'),c=g['review']['cover'],s=sty(g),l=can in g['review']['languages'],**{k:g['traits'][k] for k in('feel','session','words','hands')}) for g in tr],ensure_ascii=False).replace('<','\\u003c')
    op=lambda k,v,x,c='':f'<label class="op"><input type="radio" name="{k}" value="{v}"{c}><span>{x}</span></label>'
    page('sagasu.html',f'{t("気分から1本さがす")}｜{SITE[L]}',t('気分と時間を選ぶと、個人制作のゲームから合う3本を出します。人気や順位は使いません。'),f'''<div class="w"><div class="hd"><h1>{t("いま、どんな気分ですか。")}</h1><p class="lead">{t("個人で作られた{n}本から、合う3本を出します。",n=len(tr))}</p></div><form id="q">{"".join(f'<fieldset><legend>{l}</legend><div class="ops">'+op(k,'',t('どれでも'),' checked')+"".join(op(k,v,x) for v,x in O)+'</div></fieldset>' for k,l,O in Q)}</form>
<section style="margin-top:70px"><h2 id="rh" aria-live="polite">{t("この3本")}</h2><div class="grid" id="res"></div><p class="act"><button class="go" id="more" type="button">{t("ほかの3本")}</button></p></section>
<section><h2>{t("地図で見る")}</h2>{spots(tr,rt)}<p class="src">{t("選んだ気分に合う作品だけが、はっきり残ります。人気も点数も使わず、好みだけで選んでいます。")}</p></section></div><script id="gd" type="application/json">{data}</script><script src="{rt}sagasu.js" defer></script>''')
    # 作る人のための集計。作品名は出さない
    kc=Counter(k for g in TR for k in {k for k,s in zip(g['traits']['stuck_kinds'],g['review']['stuck']) if s['cause']=='作品'}); fs=sorted(g['review']['times'][g['traits']['first_shot']-1] for g in TR); med=st.median(fs)
    def bars(c):
        m=max(c.values()); return '<table class="bars">'+''.join(f'<tr><th>{h(t(k))}</th><td><span style="width:{v/m*80:.1f}%"></span><b class="n">{v}</b></td></tr>' for k,v in c.items())+'</table>'
    quad=Counter({k:0 for k in('のんびりで、よく考える','いそがしくて、よく考える','のんびりで、考えずに手が動く','いそがしくて、考えずに手が動く')})
    for g in TR: quad[('のんびりで、' if g['traits']['tempo']<50 else 'いそがしくて、')+('よく考える' if g['traits']['think']>=50 else '考えずに手が動く')]+=1
    [t(k) for k in quad]; gap=min(quad,key=quad.get); B=[('10秒まで',0,10),('30秒まで',10,30),('1分まで',30,60),('2分まで',60,120),('それより後',120,1e9)]
    if WORDS: [t(x) for x in('説明が足りない','次に何をするか分からない','画面が見切れる・ふさがる','文字や印が見えにくい','操作が思いどおりにいかない','進みがゆっくり','難しさの加減','言葉の壁','動きや表示の不具合')]
    only=lambda k,O:{o:sum(g['traits'][k]==o for g in TR) for o in O}
    page('matome.html',f'{t("作る人のための集計")}｜{SITE[L]}',t('個人制作のゲーム{n}本を同じ条件で遊んで集めた、つまずいた所と、面白くなるまでの時間。',n=n),f'''<div class="w"><div class="hd"><h1>{t("みんな、どこで<br>つまずかれているのか。")}</h1><p class="lead">{t("載っている{n}本を、同じ5分・同じ画面の大きさで初めて遊んだ記録です。作品名は出していません。",n=n)}</p></div>
<div class="two"><h2>{t("迷った所があった作品の数")}</h2>{bars(dict(sorted(((k,v) for k,v in kc.items() if k!='そのほか'),key=lambda x:-x[1])))}</div>
<section class="two"><h2>{t("面白い場面が最初に出るまで")}</h2><div><p class="big1"><b class="n">{med:.0f}</b>{t("秒")}<span>{t("まん中の作品")}</span></p>{bars({a:sum(lo<x<=hi for x in fs) for a,lo,hi in B})}</div></section>
<section><h2>{t("まだ空いている場所")}</h2><p style="margin-bottom:26px">{t("いちばん少ないのは「{k}」ゲームで、{n}本のうち{m}本です。",k=t(gap),n=n,m=quad[gap])}</p>{spots(tr,rt)}</section><section class="two"><h2>{t("1回の長さ")}</h2>{bars(only('session',SES))}</section><section class="two"><h2>{t("ことば")}</h2>{bars(only('words',WD))}</section>
</div><section class="call"><p>{t("あなたのゲームは、どこで迷われるでしょう。")}</p><a class="go" href="touroku.html">{t("作品を送る")}</a></section>
<div class="w"><div class="note" style="margin-top:50px"><p>{t("1本を1回ずつ、AIが日本語の人の立場で遊んだ記録からの集計です。{n}本とまだ少なく、選び方にも偏りがあるので、世の中のゲーム全体の割合ではありません。時間はゲームの中の時計で数え、読んだり考えたりした時間は入っていません。作品が増えるたびに、自動で数え直します。",n=n)}</p></div></div><script src="{rt}sagasu.js" defer></script>''')
    for k,ti,de in(('touroku','作品を送る','作ったゲームやサービスのアドレスを送ると、見どころ動画と感想のついた紹介ページができます。無料です。'),('shikumi','このサイトのしくみ','どう遊び、どう点をつけ、何を載せないかの決まり。')):
        f=R/f'{k}.html' if L=='ja' or WORDS else R/f'yaku/{k}.{L}.html'; page(k+'.html',f'{t(ti)}｜{SITE[L]}',t(de),'<div class="w">'+f.read_text('utf8').replace('src="touroku.js"',f'src="{rt}touroku.js"')+'</div>')
if WORDS:
    L='ja'; build(); (R/'tmp').mkdir(exist_ok=True); (R/'tmp/words.json').write_text(json.dumps(list(USED),ensure_ascii=False,indent=1),'utf8'); sys.exit(print('言葉',len(USED)))
for L in LANGS: build()
if MISS: sys.exit(f'訳の無い言葉がある。python build.py --words → python engine/yaku.py ui: {sorted(MISS)[:9]}')
for p in S.rglob('*.html'):
    if p.relative_to(S).as_posix() not in OUT: p.unlink()
for p,b in OUT.items(): (S/p).parent.mkdir(parents=True,exist_ok=True); (S/p).write_text(b,'utf8')
(S/'style.css').write_text(CSS,'utf8'); [shutil.copy(R/f,S/f) for f in('touroku.js','sagasu.js','koe.js','hannou.js','ugoki.js')]; (S/'.nojekyll').write_text('')
(S/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#101214"/><text x="32" y="49" font-size="48" font-weight="900" font-family="Zen Kaku Gothic New,Yu Gothic,Hiragino Sans,sans-serif" text-anchor="middle" fill="#fff">初</text></svg>','utf8')
# 共有されたときの絵（X は画像のアドレスごとに絵を覚える。大きく変えたら名前も変える）: 名前と、いま載っている作品の画面
if rank:
    im=Image.new('RGB',(1280,720),(16,18,20)); dr=ImageDraw.Draw(im); ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',s)
    for k,g in enumerate(rank[:6]): im.paste(Image.open(S/'m'/g['id']/f'{g["review"]["cover"]:03d}.webp').convert('RGB').resize((427,240)),(426+k%2*427,k//2*240))
    dr.rectangle((0,0,425,720),fill=rank[0]['iro'][0]); dr.text((52,250),'初見',font=ft(150),fill=rank[0]['iro'][1]); dr.text((58,436),'まだ誰も知らない\nゲームに、会いにいく。',font=ft(30),fill=rank[0]['iro'][1],spacing=14); im.save(S/'shoken.jpg',quality=88)
alts={}
for p in OUT:
    l=next((l for l in LANGS if LANGS[l][2] and p.startswith(LANGS[l][2])),'ja'); alts.setdefault(p[len(LANGS[l][2]):],{})[l]=BASE+p.replace('index.html','')
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(f'<url><loc>{u}</loc>'+''.join(f'<xhtml:link rel="alternate" hreflang="{LANGS[k][0]}" href="{v}"/>' for k,v in m.items())+'</url>' for m in alts.values() for u in m.values())+'</urlset>','utf8')
# 載せない作品の画像と動画は、公開する側から消す（手元の記録は data/ に残る）
for d in (S/'m').iterdir():
    if d.name not in {g['id'] for g in ALL}: shutil.rmtree(d)
print('順位',[(g['id'],g['review']['total']) for g in rank],'点なし',[g['id'] for g in rest],'訳',{l:sum(l in g['tr'] for g in ALL) for l in LANGS if l!='ja'},'/',len(ALL))
