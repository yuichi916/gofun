# data/games/*.json からサイト（site/）を作る。日本語は site/ の直下、ほかの言語は site/en/ などに同じ形で並べる
# python build.py          … 全部作る（訳の無い言葉が残っていたら止まる）
# python build.py --words  … 画面の言葉を tmp/words.json に書き出すだけ（engine/yaku.py ui が訳す）
import json,html,pathlib,sys,shutil,re,hashlib,datetime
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
from suii import suii,shinchaku # 載っている作品の数の推移（トップ）
G=[json.loads(p.read_text('utf8')) for p in sorted((R/'data/games').glob('*.json'))]
WAIT={g['id'] for g in G if not g.get('review')} # いま遊んでいる途中の作品。画像を消さない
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
    if not WORDS:
        im=Image.open(f).convert('RGB'); im.save(C/'og.jpg',quality=85); th=C/f't{g["review"]["cover"]:03d}.webp' # 一覧で使う小さい絵
        cr=g['review'].get('crop')
        if cr: x,y,w=(v*im.width/640 for v in cr); im=im.crop((int(x),int(y),int(x+w),int(y+w*9/16)))
        if cr or not th.exists(): [x.unlink() for x in C.glob('t*.webp')]; im.resize((640,360),Image.LANCZOS).save(th,quality=80,method=6)
    p=R/f'data/yaku/{g["id"]}.json'; y=json.loads(p.read_text('utf8')) if p.exists() else {}
    g['tr']={l:y[l] for l in LANGS if l in y and len(y[l]['good'])==len(g['review']['good'])}
# 載った順。初めて組み立てたときの時刻を覚える
AP=R/'data/added.json'; ADD=json.loads(AP.read_text('utf8')) if AP.exists() else {}
for g in ALL:
    if g['id'] not in ADD: ADD[g['id']]=datetime.datetime.fromtimestamp(min(f.stat().st_mtime for f in (S/'m'/g['id']).glob('[0-9]*.webp'))).isoformat(timespec='seconds')
if not WORDS: AP.write_text(json.dumps(ADD,ensure_ascii=False,indent=1),'utf8')
NEW=sorted((g for g in ALL if g['source']!='own'),key=lambda g:ADD[g['id']],reverse=True)
# 種類ごとのページ: (アドレス, 短い名前, 見出し, 選び方)。6本に満たない種類はページを作らない
GM=[g for g in ALL if g.get('kind')!='service']; tq=lambda k,v:lambda g:(g.get('traits') or {}).get(k)==v; gq=lambda v:lambda g:g['review']['genre']==v
KIND=[('action','アクション','ブラウザで遊べる、個人制作のアクションゲーム',gq('アクション')),('puzzle','パズル','ブラウザで遊べる、個人制作のパズルゲーム',gq('パズル')),('relax','のんびり','ブラウザで遊べる、個人制作ののんびりしたゲーム',gq('のんびり')),('strategy','作戦','ブラウザで遊べる、個人制作の作戦を練るゲーム',gq('作戦')),('story','物語','ブラウザで遊べる、個人制作の物語を楽しむゲーム',gq('物語')),('experiment','実験','ブラウザで遊べる、個人制作の変わったゲーム',gq('実験')),
 ('one-minute','1分くらい','1分くらいで遊べる、個人制作のブラウザゲーム',tq('session','1分くらい')),('no-words','言葉がいらない','文字を読まずに遊べる、個人制作のブラウザゲーム',tq('words','言葉がいらない')),('mouse','マウスだけ','マウスだけで遊べる、個人制作のブラウザゲーム',tq('hands','マウスだけ'))]
KIND=[(a,b,c,[g for g in NEW+own if g in GM and f(g)]) for a,b,c,f in KIND]; KIND=[k for k in KIND if len(k[3])>=6 or WORDS]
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
XK=json.loads((R/'data/xkoe.json').read_text('utf8')) if (R/'data/xkoe.json').exists() else []
XK=sorted((k for k in XK if k['ok']),key=lambda k:int(k['no']),reverse=True) # X に届いた声。新しい順。書かれた言葉のまま、元の投稿へつなぐ
SENT=json.loads((R/'data/x/sent.json').read_text('utf8')) if (R/'data/x/sent.json').exists() else {}
SENT={k:v for k,v in SENT.items() if v.startswith('https://x.com/')} # 送信中は「送信」という仮の印が入る
XME='https://x.com/ViewsEngineer'; KOKUCHI=XME+'/status/2138093562965512560' # 返信を集めている告知
HP=lambda:'https://yuichi916.github.io/'+('' if L=='ja' else 'en/')
# 日本語の見出しの約物を詰める。書体（Google 配信）に詰めの情報が無いので、余白の側だけを負の余白で消す
KU=lambda s:re.sub('([、。，．」』）】])(?=[^<\\s])',r'<i class="ya">\1</i>',re.sub('([「『（【])',r'<i class="yb">\1</i>',s))
def kumi(b): return re.sub(r'(<(h1|h2|h3|dt|b)(?: [^>]*)?>)(.*?)(</\2>)',lambda m:m[1]+''.join(x if x.startswith('<') else KU(x) for x in re.split('(<[^>]*>)',m[3]))+m[4],b,flags=re.S)
CJ='[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]'
tsu=lambda s:re.sub(r'\s*\n\s*',' ',re.sub(f'(?<={CJ})\\s*\\n\\s*(?={CJ})','',s)) # 投稿の改行をならす
def xk(k,to=''): return f'<blockquote><p>{h(tsu(k["text"]))}</p><cite><b>{h(re.split("[|｜／/@＠]",k["name"])[0].strip() or k["name"])}</b><a href="https://x.com/{h(k["xid"])}/status/{k["no"]}" rel="nofollow ugc noopener">@{h(k["xid"])}</a>{to}</cite></blockquote>'
def xwa(g):
    # 作品ページ: 作った人が X に書いた声と、X で話せる場所
    M=''.join(xk(k) for k in XK if k['id']==g['id']); u=SENT.get(g['id'])
    return f'<section class="two"><h2>{t("Xの声")}</h2><div>{M}'+(f'<p class="act">'+f'<a class="sub" href="{h(u)}" rel="noopener">{t("この作品の話を、Xで続ける")}</a></p>' if u else '')+'</div></section>' if M or u else ''
KI=json.loads((R/'data/kiroku.json').read_text('utf8')) if (R/'data/kiroku.json').exists() else {}
CH=[g for g in rank+rest+own if KI.get(g['id'],{}).get('ok') and KI[g['id']]['date']==g['review']['date']] # AIの記録に挑める作品
def han(g,sv,rt):
    # 押すだけの反応。0人のときは数字を出さない（作った人がさびしくならないように）
    B=[('omoshiroi',t('便利だった') if sv else t('面白かった')),('mata',t('また使いたい') if sv else t('またやりたい')),('suki',t('雰囲気が好き')),('ouen',t('応援してる'))]
    bt=lambda B:''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{x}<span></span></button>' for k,x in B)
    cho=''
    if g in CH:
        k=KI[g['id']]; url=f'{BASE}{LANGS[L][2]}g/{g["id"]}.html'; sh='https://x.com/intent/post?text='+quote(t('{x} で、AIの記録 {k} に勝ちました。',x=f'「{g["review"]["title"]}」' if L=='ja' else g['review']['title'],k=k['value'][L]))+'&url='+quote(url)
        cho=f'<section class="cho" id="chousen"><h2>{t("AIの記録に挑戦")}</h2><p class="kr"><b>{h(k["value"][L])}</b><span>{h(k["what"][L])}</span></p><p class="hint">{t("初めて遊んだAIの記録です。考えるあいだは時計を止めています。")}</p><div class="han" data-id="{g["id"]}" role="group" aria-label="{h(t("挑戦の結果"))}">{bt([("katta",t("勝った")),("maketa",t("負けた"))])}<a class="sub kachi" href="{h(sh)}" rel="noopener" hidden>{t("Xで自慢する")}</a><p role="status" class="hm"></p></div></section>'
    return f'<div class="han" data-id="{g["id"]}" role="group" aria-label="{h(t("ひと押しで伝える"))}"><p>{t("使ってみて、どうでしたか" if sv else "遊んでみて、どうでしたか")}</p>'+bt(B)+f'<p role="status" class="hm"></p></div><p class="mnk"><a href="../minna.html">{t("押された数で「みんなのランキング」が決まります")}</a></p>{cho}<script src="{rt}hannou.js" defer></script>'
def sodatsu(g,rt):
    # 直して、もう一度遊んだ記録。なくなったと画面で確かめられた所だけを出す。残っている所は作った人にだけ渡す
    H=[x for x in g.get('history',[]) if x.get('checked')]
    if not H: return ''
    F=[(x['checked'],y) for x in H for y in x['result'] if y['state']=='なくなった' and y['now'].get(L)]; f0=H[-1].get('first'); tr=g.get('traits'); f1=round(g['review']['times'][tr['first_shot']-1]) if tr else None
    d=' → '.join(x.replace('-','/') for x in [*[x['date'] for x in H],g['review']['date']])
    return f'<section class="two"><h2>{t("直して、もう一度遊びました")}</h2><div><p class="n so">{d}</p>'+(f'<p style="margin-top:12px">{t("面白い場面が最初に出るまで、{a}秒から{b}秒になりました。",a=f0,b=f1)}</p>' if f0 and f1 is not None and f1<f0 else '')+(f'<h3 style="margin-top:26px">{t("よくなった所")}</h3><ul class="yo">'+''.join(f'<li>{h(y["now"][L])}</li>' for _,y in F)+'</ul>' if F else '')+'</div></section>'
QUAD=['のんびりで、よく考える','いそがしくて、よく考える','のんびりで、考えずに手が動く','いそがしくて、考えずに手が動く']
JSW=[w for f in('touroku.js','koe.js','sagasu.js','hannou.js','itiran.js','chousen.js','konomi.js','docchi.js') for w in re.findall(r"_\('([^']+)'\)",(R/f).read_text('utf8'))]+['前に来てから{n}本ふえました。好みに近い順です。','前に来てから{n}本ふえました。']
FEEL=['すっきりしたい','頭を使いたい','のんびりしたい','点を競いたい','物語や景色にひたりたい']; SES=['1分くらい','5分くらい','じっくり']; WD=['言葉がいらない','日本語で遊べる','英語が読めれば']; HAND=['マウスだけ','キーボードも使う']
PEN={} # ページごとの、在る言語
OUT={}; LOC={'ja':'ja_JP','en':'en_US','zh':'zh_CN','zh-hant':'zh_TW','ko':'ko_KR'}
LD=lambda *a:''.join('<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**x},ensure_ascii=False).replace('<','\\u003c')+'</script>' for x in a)
U=lambda p:BASE+LANGS[L][2]+p
crumb=lambda *a:{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':U(p)} for i,(n,p) in enumerate(a,1)]}
lst=lambda gs:{'@type':'ItemList','numberOfItems':len(gs),'itemListElement':[{'@type':'ListItem','position':i,'name':g['review']['title'],'url':U(f'g/{g["id"]}.html')} for i,g in enumerate(gs,1)]}
def page(path,title,desc,body,og='shoken.jpg',ld='',langs=None):
    d=LANGS[L][2]; deep=path.count('/'); up='../'*deep; rt=up+('../' if d else ''); at=lambda l:BASE+LANGS[l][2]+path.replace('index.html',''); url=at(L); ls=langs or list(LANGS)
    alt=''.join(f'<link rel="alternate" hreflang="{LANGS[l][0]}" href="{at(l)}">' for l in ls)+f'<link rel="alternate" hreflang="x-default" href="{at("ja")}">'
    here=path.split('/')[0]; lk=lambda l,c='':f'<a href="{rt}{LANGS[l][2]}{path}" lang="{LANGS[l][0]}" hreflang="{LANGS[l][0]}">{LANGS[l][1]}</a>'
    nav=''.join(f'<a href="{up}{p}"{" aria-current=page" if p==here else ""}>{x}</a>' for p,x in(('itiran.html',t('作品一覧')),('chousen.html',t('挑戦')),('docchi.html',t('どっち？')),('touroku.html',t('作品を送る'))))
    js=''.join((json.dumps({w:t(w) for w in dict.fromkeys(JSW+FEEL+SES+WD+HAND)},ensure_ascii=False).replace('<','\\u003c'),)) if L!='ja' or WORDS else ''
    # 日本語のページを、ほかの言語の人が開いたときだけ、その言語の案内を1行出す。勝手には移さない
    bar='''<script>(()=>{const n=(navigator.languages||[navigator.language])[0].toLowerCase(),k=/^ja/.test(n)?0:/^zh.*(tw|hk|mo|hant)/.test(n)?'zh-hant':/^zh/.test(n)?'zh':/^ko/.test(n)?'ko':'en',m=%s;if(!k||!m[k])return;const p=document.createElement('p');p.className='kotoba';const a=document.createElement('a');a.href=m[k][0];a.lang=k;a.textContent=m[k][1];p.append(a);document.body.prepend(p)})()</script>'''%json.dumps({l:[rt+LANGS[l][2]+path,x] for l,x in(('en','Read this page in English'),('zh','阅读简体中文版'),('zh-hant','閱讀繁體中文版'),('ko','한국어로 보기')) if l in ls},ensure_ascii=False) if L=='ja' else ''
    OUT[d+path]=f'''<!doctype html>
<html lang="{LANGS[L][0]}" data-rt="{rt}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{url}">{alt}<meta property="og:type" content="website"><meta property="og:locale" content="{LOC[L]}"><meta name="robots" content="max-image-preview:large,max-video-preview:-1"><meta property="og:site_name" content="{SITE[L]}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:image" content="{BASE}{og}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@ViewsEngineer"><link rel="icon" href="{rt}icon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Zen+Kaku+Gothic+New:wght@400;700;900{FONT[L]}&display=swap"><link rel="stylesheet" href="{rt}style.css">{ld}{f"<script>window.L={js}</script>" if js else ""}</head>
<body>{bar}<header><a class="logo" href="{up}index.html" aria-label="{h(t("初見 入口へ"))}"><b lang="ja">初見</b>{"<i>Shoken</i>" if L in ("en","ko") else ""}<span>{t("個人制作ゲームの紹介サイト")}</span></a><nav>{nav}</nav><details class="lang"><summary>{LANGS[L][1]}</summary><div>{"".join(lk(l) for l in ls if l!=L)}</div></details></header>
<main>{kumi(body) if L=="ja" else body}</main>
<footer><a href="{up}minna.html">{t("みんなのランキング")}</a><a href="{up}sagasu.html">{t("気分から1本さがす")}</a><a href="{up}matome.html">{t("作る人のための集計")}</a><a href="{up}shikumi.html">{t("このサイトのしくみ（遊んで書いているのはAIです）")}</a><a href="{up}touroku.html#hazusu">{t("掲載を直す・外す")}</a><span>{t("運営")} <a href="{HP()}">Views Engineer</a>（<a href="{XME}" rel="me noopener">X @ViewsEngineer</a>）</span><nav class="ls" aria-label="Language">{"".join(lk(l) for l in ls if l!=L)}</nav></footer><script src="{rt}ugoki.js" defer></script><script data-goatcounter="https://viewsengineer.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body></html>'''
mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
def img(g,n,rt,lazy=True,alt=''): return f'<img src="{rt}m/{g["id"]}/{n:03d}.webp" alt="{h(g["review"]["title"]+(" — "+alt if alt else ""))}" width="1280" height="720"{" loading=lazy" if lazy else ""}>'
gloss=lambda g:f'<span class="g">{h(g["tr"][L]["title_sub"])}</span>' if L!='ja' and g['tr'][L].get('title_sub') and g['tr'][L]['title_sub']!=g['review']['title'] else ''
vid=lambda g,rt:f' data-v="{rt}m/{g["id"]}/v.mp4"' if g['review']['video'] else ''
def tile(g,up,rt,i=None,data=False):
    # 棚と一覧の小さい札。題と一行だけ。下の色は作品の色
    r=g['review']; f=g.get('traits') or {}; s=' '.join([r['title'],T(g,'one_line'),g.get('author') or '',(g['tr'].get(L) or {}).get('title_sub') or '']).lower()
    D=f' data-g="{h(r["genre"] if g.get("kind")!="service" else "サービス")}" data-w="{h(f.get("words",""))}" data-s="{h(f.get("session",""))}" data-q="{h(s)}"' if data else ''
    return f'<a class="tile item" style="{sty(g)}" href="{up}g/{g["id"]}.html"{vid(g,rt)}{D}><div class="ph"><img src="{rt}m/{g["id"]}/t{r["cover"]:03d}.webp" alt="" width="640" height="360" loading="lazy">{f"<span class=n>{i}</span>" if i else ""}</div><div class="tc"><h3>{h(r["title"])}</h3><p>{h(T(g,"one_line"))}</p></div></a>'
# みんなのランキング。人が押した反応の数だけで並べる（engine/ninki.py が毎日集める）。AI の点は入れない
NK=json.loads((R/'data/ninki.json').read_text('utf8')) if (R/'data/ninki.json').exists() else {}
NMIN,NTOP=3,5 # 反応が3つ集まったら順位に入る。5作品そろったらトップページにも出る
npt=lambda g:sum(NK.get(g['id'],{}).values())
MIN=sorted((g for g in ALL if g['source']!='own' and npt(g)>=NMIN),key=lambda g:(-npt(g),-NK[g['id']].get('mata',0),g['id']))
def mno(gs): # 同じ数は同じ順位
    o={}
    for i,g in enumerate(gs,1): o[g['id']]=next((o[x['id']] for x in gs[:i-1] if npt(x)==npt(g)),i)
    return o
def mitem(g,i,up,rt):
    n=NK[g['id']]; sv=g.get('kind')=='service'; B=[('omoshiroi','便利だった' if sv else '面白かった'),('mata','また使いたい' if sv else 'またやりたい'),('suki','雰囲気が好き'),('ouen','応援してる')]
    return f'<a class="item" style="{sty(g)}" href="{up}g/{g["id"]}.html"{vid(g,rt)}><div class="ph"><img src="{rt}m/{g["id"]}/t{g["review"]["cover"]:03d}.webp" alt="" width="640" height="360" loading="lazy"></div><div class="cap"><span class="n no">{i}</span><h3>{h(g["review"]["title"])}{gloss(g)}</h3><span class="pt"><b class="n">{npt(g)}</b></span><p class="hk">'+''.join(f'<span>{t(x)} {n[k]}</span>' for k,x in B if n.get(k))+'</p></div></a>'
def pick(gs,n=8):
    # 入口の段は、同じ作者を2本まで（まとめて届いた日に1人で埋まらないように）
    c=Counter(); o=[]
    for g in gs:
        k=g.get('xid') or g.get('author') or g['id']; c[k]+=1
        if c[k]<=2: o.append(g)
    return o[:n]
wall=lambda gs,up,rt,c='',data=False:f'<div class="wall {c}">'+''.join(tile(g,up,rt,data=data) for g in gs)+'</div>'
def item(g,i,up,rt):
    r=g['review']; pt=f'<span class="pt"><b class="n">{r["total"]}</b>/40</span>' if i else ''
    return f'<a class="item" style="{sty(g)}" href="{up}g/{g["id"]}.html"{vid(g,rt)}><div class="ph"><img src="{rt}m/{g["id"]}/t{r["cover"]:03d}.webp" alt="" width="640" height="360" loading="lazy"></div><div class="cap">{f"""<span class="n no">{i}</span>""" if i else ""}<h3>{h(r["title"])}{gloss(g)}</h3>{pt}<p>{h(T(g,"praise"))}</p></div></a>'
def detail(g,rt):
    sv=g.get('kind')=='service'; r=g['review']; X=r['times']; up='../'; C=S/'m'/g['id']; ok=lambda n:(C/f'{n:03d}.webp').exists(); i=NO.get(g['id']); f=g.get('traits') or {}
    med=f'<video src="{rt}m/{g["id"]}/v.mp4" poster="{rt}m/{g["id"]}/{r["cover"]:03d}.webp" width="1280" height="720" autoplay muted loop playsinline controls></video>' if r['video'] else img(g,r['cover'],rt,False)
    good=''.join(f'<figure>{img(g,x["shot"],rt,alt=T(g,f"good.{n}"))}<figcaption><time class="n">{mm(X[x["shot"]-1])}</time><p>{h(T(g,f"good.{n}"))}</p></figcaption></figure>' for n,x in sorted(enumerate(r['good']),key=lambda a:a[1]['shot']) if 1<=x['shot']<=len(X) and ok(x['shot']))
    score=f'<section><h2>{t("点数")}</h2><div class="jd">'+''.join(f'<div><span class="n">{r["judges"][k]["score"]}</span><b>{t(n)}</b><p>{h(T(g,f"judges.{k}"))}</p></div>' for k,n in J.items())+'</div></section>' if i else ''
    tag=f'<a class="rk" href="{up}index.html">{t("{i}位",i=i)}　<b class="n">{r["total"]}</b>/40</a>' if i else (f'<span class="rk">{t("運営者の作品（順位には入れていません）")}</span>' if g['source']=='own' else '')
    F=[(t('作った人'),f'<a href="https://github.com/{h(g["author"])}" rel="noopener">{h(g["author"])}</a>' if g['source']=='github' else h(g.get('author') or ('@'+g['xid'] if g.get('xid') else t('登録した方'))))]
    if g['source']=='github': F.append((t('公開元'),f'<a href="https://github.com/{h(g["repo"])}" rel="noopener">GitHub</a>（{h(g["license"])}）'))
    if g.get('xid'): F.append(('X',f'<a href="https://x.com/{h(g["xid"])}" rel="nofollow ugc noopener" data-goatcounter-click="x-{g["id"]}">@{h(g["xid"])}</a>'))
    if g.get('web'): F.append((t('Webサイト'),f'<a href="{h(g["web"])}" rel="nofollow ugc noopener" data-goatcounter-click="web-{g["id"]}">{h(re.sub("^https?://(www[.])?","",g["web"]).strip("/")[:40])}</a>'))
    kp=lambda n:next((k for k in KIND if g in k[3] and k[1]==n),None); kl=lambda n:f'<a href="{up}j/{kp(n)[0]}.html">{t(n)}</a>' if kp(n) else t(n)
    if not sv: F.append((t('種類'),kl(r['genre'])))
    F.append((t('言語'),h(re.split('[（(]',T(g,'languages'))[0].strip()[:90 if L=='en' else 40])+(f'<br>{kl("言葉がいらない")}' if kp('言葉がいらない') else '')))
    if f.get('session'): F.append((t('1回の長さ'),kl(f['session'])))
    if f.get('hands') in HAND: F.append((t('操作'),kl(f['hands'])))
    fact='<dl class="fact">'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in F)+'</dl>'
    pr=f'<section class="two"><h2>{t("作った人から")}</h2><p class="pr">{h(g["pr"])}</p></section>' if g.get('pr') else ''
    url=f'{BASE}{LANGS[L][2]}g/{g["id"]}.html'; share='https://x.com/intent/post?text='+quote((f'「{r["title"]}」' if L=='ja' else r['title']+' — ')+T(g,'praise'))+'&url='+quote(url)
    like=f'<section><h2>{t("これが好きなら")}</h2><div class="grid">'+''.join(item(x,None,up,rt) for x in near(g))+'</div></section>' if f and len(TR)>3 else ''
    c=CATCH.get(g['id'],{}).get(L,''); ct=f'{r["title"]}\n{c+chr(10) if c else ""}{T(g,"praise")}\n\n{T(g,"story")}\n\n{g["url"]}'
    free=f'<section class="two"><h2>{t("作った方へ")}</h2><div><p class="story">{t("このページの紹介文、画面、動画は、自由に転載できます。連絡も、出どころの表記もいりません。")}</p><p class="act"><button class="go" type="button" id="cp" data-c="{h(ct)}" data-a="{h(t("コピーしました"))}" data-b="{h(t("コピーできませんでした"))}">{t("紹介文をコピー")}</button>'+(f'<a class="sub" href="{rt}m/{g["id"]}/v.mp4" download="{g["id"]}.mp4">{t("動画を保存")}</a>' if r['video'] else '')+f'<a class="sub" href="{rt}m/{g["id"]}/og.jpg" download="{g["id"]}.jpg">{t("画面を保存")}</a></p></div></section><script>cp.onclick=()=>navigator.clipboard.writeText(cp.dataset.c).then(()=>cp.textContent=cp.dataset.a,()=>cp.textContent=cp.dataset.b)</script>'
    k0=kp(r['genre']); me=f'g/{g["id"]}.html'; de=T(g,'one_line')+('. ' if L=='en' else '。' if L!='ko' else '. ')+T(g,'praise'); de=de+' '+t('遊んだ動画と画面、作った人へのリンクつき。' if not sv else '使った動画と画面、作った人へのリンクつき。')
    who={'@type':'Person','name':g.get('author') or (g['xid'] and '@'+g['xid'] if g.get('xid') else r['title'])}
    app={'@type':'WebApplication' if sv else 'VideoGame','name':r['title'],'description':T(g,'one_line'),'url':g['url'],'image':f'{BASE}m/{g["id"]}/og.jpg','operatingSystem' if sv else 'gamePlatform':'Web browser','author':who}
    if sv: app['applicationCategory']='WebApplication'
    else: app['genre']=t(r['genre'])
    mv=[{'@type':'VideoObject','name':r['title'],'description':T(g,'praise'),'thumbnailUrl':f'{BASE}m/{g["id"]}/og.jpg','contentUrl':f'{BASE}m/{g["id"]}/v.mp4','uploadDate':ADD[g['id']]+'+09:00'}] if r['video'] else []
    ld=LD(app,crumb((SITE[L],''),(t('作品一覧'),'itiran.html'),*([(t(k0[1]),f'j/{k0[0]}.html')] if k0 and not sv else []),(r['title'],me)),*mv)
    pan=f'<nav class="pan"><a href="{up}itiran.html">{t("作品一覧")}</a>'+(f'<a href="{up}j/{k0[0]}.html">{t(k0[1])}</a>' if k0 and not sv else '')+f'{tag}</nav>'
    made=t('{d} に、AIが{m}使って書きました。' if sv else '{d} に、AIが{m}遊んで書きました。',d=h(r['date'].replace('-','/')),m=mm(r['played']))
    yk=t('このページは、日本語の紹介文をAIが訳したものです。'); yk='' if L=='ja' else f'<p>{yk}</p>'
    page(f'g/{g["id"]}.html',f'{t("{x} の紹介と感想",x=r["title"])}｜{T(g,"one_line")}｜{SITE[L]}',de,f'''<div style="{sty(g)}"><div class="band on-c">{pan}<h1>{h(c or T(g,"praise"))}<span class="lead"><b>{h(r["title"])}</b>{h(T(g,"one_line"))}</span></h1>{f'<p class="say">{h(T(g,"praise"))}</p>' if c else ''}</div>
<div class="pw"><div class="big">{med}</div><p class="act"><a class="go" href="{h(g["url"])}" rel="noopener" data-goatcounter-click="asobu-{g["id"]}">{t("使ってみる" if sv else "遊んでみる")}</a><a class="sub" href="{h(share)}" rel="noopener">{t("Xで教える")}</a></p>
{han(g,sv,rt)}<section class="read"><div><h2>{t("使ってみた" if sv else "遊んでみた")}</h2><p class="story" style="margin-top:26px">{h(T(g,"story"))}</p><p class="story" style="margin-top:26px"><b>{t("こんな人に")}</b><br>{h(T(g,"for_whom"))}</p></div>{fact}</section>
{pr}{score}<section><h2>{t("よかったところ")}</h2><div class="good">{good}</div></section>
{sodatsu(g,rt)}{koe(g,rt)}{xwa(g)}{like}{free}<div class="note"><p>{made} {h(T(g,"how_far"))}</p><p>{t("確かめていないこと: ")}{h(T(g,"limits"))}</p>{yk}</div></div></div>''',f'm/{g["id"]}/og.jpg',ld,[l for l in LANGS if l=='ja' or l in g['tr']])
def spots(gs,rt): return f'<div class="field"><div class="mw"><span class="t">{t("じっくり考える")}</span><span class="v">{t("のんびり")}</span><div class="map">'+''.join(f'<a class="sp" style="{sty(g)}" data-id="{g["id"]}" data-x="{g["traits"]["tempo"]}" data-y="{g["traits"]["think"]}" href="g/{g["id"]}.html" data-t="{h(g["review"]["title"])}" aria-label="{h(g["review"]["title"])}"><img src="{rt}m/{g["id"]}/t{g["review"]["cover"]:03d}.webp" alt="" loading="lazy" width="640" height="360"></a>' for g in gs)+f'<b class="tip" hidden></b></div><span class="v">{t("いそがしい")}</span><span class="b">{t("考えずに手が動く")}</span></div></div>'
WORRY=[('AIを使って作ったけど、出していいのかな','AIを使って作ったものは、すべて歓迎です。絵も、音楽も、プログラムも。隠さなくて大丈夫です。'),('作ったのに、誰にも遊ばれない','送ると、まず1回遊ばれます。フォロワーの数は関係ありません。'),('紹介文も動画も、作る気力が残っていない','見どころ動画と感想のページができます。文も画面も動画も、自由に転載できます。'),('どこでつまずかれるのか、自分では分からない','初めて触って迷った所を、画面つきのメモで作った人にだけ渡します。'),('海外の人にも遊んでほしい','紹介ページは、日本語のほかに英語、中国語、韓国語でもできます。'),('好きそうな人に、届かない','気分や時間を選んだ人に、合うゲームとして出ます。順位も人気も関係ありません。')]
def build():
    d=LANGS[L][2]; rt='../' if d else ''; A=lambda gs:[g for g in gs if has(g)]; tr=A(TR); n=len(TR); names={g['id']:g['review']['title'] for g in A(ALL)}
    for g in A(ALL): detail(g,'../'+rt)
    js_=lambda x:json.dumps(x,ensure_ascii=False).replace('<','\\u003c'); th=lambda g:f't{g["review"]["cover"]:03d}'
    nd=js_([dict(id=g['id'],t=g['review']['title'],p=T(g,'one_line'),c=th(g),s=sty(g),v=int(bool(g['review']['video'])),a=int(datetime.datetime.fromisoformat(ADD[g['id']]).timestamp()*1000),**(dict(x=[g['traits']['tempo'],g['traits']['think']],f=g['traits']['feel']) if g.get('traits') else {})) for g in A(NEW)])
    cd=js_([dict(id=g['id'],t=g['review']['title'],c=f'{g["review"]["cover"]:03d}',s=sty(g),v=int(bool(g['review']['video'])),k=KI[g['id']]['value'][L],w=KI[g['id']]['what'][L]) for g in A(CH)])
    def dai(g): x=h(g["review"]["title"]); return f'<span lang="ja">{x}</span>' if L!='ja' and re.search('[ぁ-んァ-ヶ]',x) else x # 日本語の題名だと示す
    def kyou(g,rt): return f'<a class="ichi kyou item" id="kyou" style="{sty(g)}" href="g/{g["id"]}.html#chousen"{vid(g,rt)}><div class="ph">{img(g,g["review"]["cover"],rt)}</div><div class="in"><h3>{dai(g)}</h3><p class="ka">{t("AIの記録")}</p><p class="kv">{h(KI[g["id"]]["value"][L])}</p><p class="kw">{h(KI[g["id"]]["what"][L])}</p></div></a>'
    can={'en':'英語','zh':'中国語','zh-hant':'中国語','ko':'韓国語'}.get(L,'日本語')
    dg=[g for g in tr if g['review']['video']]
    dd=js_([dict(id=g['id'],t=g['review']['title'],p=T(g,'one_line'),c=f'{g["review"]["cover"]:03d}',s=sty(g),x=[g['traits']['tempo'],g['traits']['think']],f=g['traits']['feel'],g=g['review']['genre'],l=int(g['traits']['words']=='言葉がいらない' or can in g['review']['languages']),e=max(1,round(g['review']['times'][g['traits']['first_shot']-1]))) for g in dg])
    DO=f'<p class="lead dl">{t("あなたの好みを知るための質問です。作品の優劣を決めるものではありません。")}</p><div id="do"><div class="dp"></div><div class="db2"><span class="dt" aria-hidden="true"><i></i><i></i><i></i></span><button type="button" class="dn">{t("どっちもちがう")}</button></div></div><div id="dr" aria-live="polite" hidden></div><noscript><p><a href="itiran.html">{t("作品一覧")}</a></p></noscript><script id="dd" type="application/json">{dd}</script>'
    # 入口
    vs=[g for g in A(rank) if g['review']['video']]; vs=[g for g in vs if g['id']=='overrush']+[g for g in vs if g['id']!='overrush']; vs=vs[:6]; a=vs[0]
    sd=json.dumps([dict(v=f'{rt}m/{g["id"]}/v.mp4',p=f'{rt}m/{g["id"]}/{g["review"]["cover"]:03d}.webp',u=f'g/{g["id"]}.html',t=g['review']['title'],s=sty(g)) for g in vs],ensure_ascii=False).replace('<','\\u003c')
    hero=f'''<section class="stage on-c" style="{sty(a)}"><div class="say"><h1>{t("作ったのに<br>遊ばれない、を<br>終わらせる。")}</h1><p>{t("個人で作ったゲームやサービスに、最初の紹介ページを。アドレスを送るだけ、無料です。<b>AIを使って作ったものも、すべてOK。</b>")}</p><p class="act"><a class="go" href="touroku.html">{t("作品を送る")}</a><a class="sub" href="#docchi">{t("遊ぶ1本をさがす")}</a></p></div><div class="scr"><video class="on" src="{rt}m/{a["id"]}/v.mp4" poster="{rt}m/{a["id"]}/{a["review"]["cover"]:03d}.webp" muted loop playsinline aria-hidden="true"></video><video muted loop playsinline aria-hidden="true"></video><div class="now"><a href="g/{a["id"]}.html">{h(a["review"]["title"])}</a><button type="button" data-a="{h(t("止める"))}" data-b="{h(t("動かす"))}">{t("止める")}</button></div></div></section><script id="sd" type="application/json">{sd}</script>'''
    wor=f'<section class="two"><h2>{t("ひとりで作っていると")}</h2><dl class="wor">'+''.join(f'<div><dt>{"「"+x+"」" if L=="ja" else t(x)}</dt><dd>{t(y)}</dd></div>' for x,y in WORRY)+'</dl></section>'
    [t(x) for x,_ in WORRY]
    r1=A(rank)[0]; ichi=f'<a class="ichi item" style="{sty(r1)}" href="g/{r1["id"]}.html"{vid(r1,rt)}><div class="ph">{img(r1,r1["review"]["cover"],rt)}</div><div class="in"><span class="n">{NO[r1["id"]]}</span><h3>{h(r1["review"]["title"])}{gloss(r1)}</h3><p>{h(T(r1,"praise"))}</p><span class="pt"><b class="n">{r1["review"]["total"]}</b>/40</span></div></a>'
    sh=lambda ti,m='',i='':f'<div class="sh"><h2{i}>{ti}</h2>{m}</div>'; go=lambda u,x,a='':f'<a class="sub" href="{u}"{a}>{x}</a>'; sec=lambda ti,b,m='':f'<section>{sh(ti,m)}{b}</section>'; grid=lambda gs,c='':f'<div class="grid {c}">'+''.join(item(g,NO.get(g['id']),'',rt) for g in gs)+'</div>'
    xs=[xk(k,f'<a href="g/{k["id"]}.html">{h(names[k["id"]])}</a>' if k['id'] in names else '') for k in XK][:6]
    XV=sec(t("Xに届いた声"),f'<div class="vo">{"".join(xs)}</div>',go(KOKUCHI,t("Xでほかの声を読む・返信する"),' rel="noopener"')) if xs else ''
    UN=f'<section class="two un" id="unei"><h2>{t("運営している人")}</h2><div><p class="odt">Views Engineer</p><p style="margin-top:14px">{t("「初見」は人の名前ではなく、このサイトの名前です。「しょけん」と読みます。")}<br>{t("作って動かしているのは Views Engineer。自分でもゲームや動画を作り、公開しています。")}</p><p class="act"><a class="go" href="{XME}" rel="me noopener">{t("Xで話しかける")}　@ViewsEngineer</a><a class="sub" href="{HP()}" rel="me">{t("Views Engineer のホームページ")}</a></p>'+(f'<h3 class="ow">{t("運営者が作ったゲーム")}</h3>'+wall(A(own),"",rt,"row") if A(own) else "")+'</div></section>'
    page('index.html',f'{SITE[L]}{"（しょけん）" if L=="ja" else ""}｜{t("個人制作のブラウザゲームとサービスの紹介")}',t('個人で作ったゲームやサービスのアドレスを送ると、見どころ動画と感想のついた紹介ページができ、好みの合う人の前に出ます。無料。'),hero+'<div class="w">'+f'<section>{sh(t("あたらしく載った作品"),go("itiran.html",t("全部の作品を見る（{n}本）",n=len(A(ALL)))),chr(32)+"id=nh")}'+wall(pick(A(NEW)),'',rt,'eight')+f'<p class="hint" id="nw" hidden>{t("好みは、この端末の中だけで覚えています。")} <button type="button" class="lk">{t("忘れる")}</button></p></section>'
      +(sec(t('きょうの挑戦'),kyou(A(CH)[0],rt),go("chousen.html",t("ほかの記録に挑戦する（{n}本）",n=len(A(CH))))) if A(CH) else '')
      +sec(t('トップ10'),ichi+f'<div class="grid ten">'+''.join(item(g,NO[g['id']],'',rt) for g in A(rank)[1:])+'</div>',go('minna.html',t('みんなのランキング')))
      +(sec(t('みんなのランキング'),f'<div class="grid ten">'+''.join(mitem(g,mno(A(MIN))[g['id']],'',rt) for g in A(MIN)[:9])+'</div>',go('minna.html',t('順位の決まりを見る'))) if len(A(MIN))>=NTOP else '')
      +f'<section class="dw" id="docchi">{sh(t("どっちを遊びたい？"),go("sagasu.html",t("気分から1本さがす")))}{DO}</section>'
      +f'<section>{sh(t("種類でえらぶ"))}<div class="tanas">'+''.join(f'<div class="tana"><h3><a href="j/{a}.html">{t(b)}<span class="n">{len(A(gs))}</span></a></h3>{wall([g for g in A(gs) if g not in NEW[:8]][:4],"",rt,"row")}</div>' for a,b,_,gs in KIND[:5] if A(gs))
      +(f'<div class="tana"><h3><a href="itiran.html">{t("ゲーム以外のサービス")}<span class="n">{len(A(SV))}</span></a></h3>{wall(A(SV)[-4:],"",rt,"row")}</div>' if A(SV) else '')+'</div><p class="also">'+''.join(f'<a href="j/{a}.html">{t(b)}<span class="n">{len(A(gs))}</span></a>' for a,b,_,gs in KIND[5:] if A(gs))+'</p></section>'
      +f'<div class="duo">{shinchaku(A(NEW)[:8],ADD,t,L,lambda g:g["review"]["title"],lambda g:T(g,"one_line"))}{suii(ALL,ADD,t,L)}</div>'+XV+wor
      +f'</div><section class="call"><h2>{t("次は、あなたの作品を。")}</h2><a class="go" href="touroku.html">{t("作品を送る")}</a></section><div class="w">'+UN+f'</div><script id="nd" type="application/json">{nd}</script><script id="cd" type="application/json">{cd}</script><script src="{rt}konomi.js" defer></script><script src="{rt}chousen.js" defer></script><script src="{rt}docchi.js" defer></script>',
      ld=LD({'@type':'WebSite','name':SITE[L],'url':U(''),'inLanguage':LANGS[L][0],'publisher':{'@type':'Person','name':'Views Engineer','url':HP(),'sameAs':[XME]}},lst(A(NEW)[:8])))
    # 全部の作品。しぼり込みは itiran.js。動かなくても全部の作品へのリンクが並ぶ
    allw=A(NEW)+A(own); ct=Counter(g['review']['genre'] if g.get('kind')!='service' else 'サービス' for g in allw)
    chip=lambda n,v,x,c='':f'<label class="op"><input type="radio" name="{n}" value="{h(v)}"{c}><span>{x}</span></label>'
    [t(x) for x in('アクション','パズル','のんびり','作戦','物語','実験','サービス')] if WORDS else 0
    page('itiran.html',f'{t("作品一覧。個人制作のブラウザゲームとサービス")}｜{SITE[L]}',t('個人で作られた、ブラウザで遊べるゲームとサービスの一覧。種類、長さ、言葉でしぼれます。新しく載った順。'),f'''<div class="w"><div class="hd"><h1>{t("作品一覧")}</h1></div><form id="fl" class="fl"><label class="kw"><span>{t("題や作った人でさがす")}</span><input type="search" name="q" autocomplete="off"></label><div class="ops" role="group" aria-label="{h(t("種類"))}">{chip("g","",t("すべて")," checked")}{"".join(chip("g",k,f"{t(k)} {ct[k]}") for k in ("アクション","パズル","のんびり","作戦","物語","実験","サービス") if ct[k])}</div><div class="ops ck2"><label class="op"><input type="checkbox" name="s" value="1分くらい"><span>{t("1分くらい")}</span></label><label class="op"><input type="checkbox" name="w" value="言葉がいらない"><span>{t("言葉がいらない")}</span></label>{f'<label class="op"><input type="checkbox" name="w" value="日本語で遊べる"><span>{t("日本語で遊べる")}</span></label>' if L=="ja" else ""}</div></form><p id="cnt" role="status" class="cnt">{t("{n}本",n=len(allw))}</p>{wall(allw,"",rt,"all",True)}<p class="cnt" id="zero" hidden>{t("合う作品がありません。条件を1つ外してください。")}</p></div><script src="{rt}itiran.js" defer></script>''',ld=LD(crumb((SITE[L],''),(t('作品一覧'),'itiran.html')),lst(allw)))
    # みんなのランキング。まだ数が無くてもページは置き、集まりしだい自動で並ぶ
    [t(x) for x in('便利だった','また使いたい','面白かった','またやりたい','雰囲気が好き','応援してる','順位の決まりを見る','みんなのランキング')] if WORDS else 0
    ml=A(MIN)[:50]; mo=mno(ml)
    page('minna.html',f'{t("みんなのランキング")}｜{SITE[L]}',t('遊んだ人が押した反応の数だけで決まる、個人制作のブラウザゲームとサービスのランキング。'),f'''<div class="w"><div class="hd"><h1>{t("みんなのランキング")}</h1><p class="lead">{t("遊んだ人が押した反応の数だけで決まります。AIの点は入っていません。")}</p></div>'''+(f'<div class="grid ten">{"".join(mitem(g,mo[g["id"]],"",rt) for g in ml)}</div>' if ml else f'<div class="mada"><p class="odt">{t("1位は、まだ空いています。")}</p><p>{t("遊んだら、作品のページで「面白かった」や「またやりたい」を押してください。反応が{n}つ集まった作品から、ここに並びます。",n=NMIN)}</p><p class="act"><a class="go" href="itiran.html">{t("遊ぶ作品をえらぶ")}</a><a class="sub" href="docchi.html">{t("どっちを遊びたい？")}</a></p></div>')+f'<div class="note"><p>{t("「面白かった」「またやりたい」「雰囲気が好き」「応援してる」が押された数の合計で並べます。{n}つ以上集まった作品が対象です。",n=NMIN)}</p><p>{t("同じ端末からは、1つのボタンにつき1回だけ数えます。毎日1回、朝に入れ替わります。運営者の作品は入れていません。")}</p></div></div>',ld=LD(crumb((SITE[L],''),(t('みんなのランキング'),'minna.html')),lst(ml)) if ml else LD(crumb((SITE[L],''),(t('みんなのランキング'),'minna.html'))))
    # AIの記録に挑戦
    if A(CH) or WORDS:
        rows=''.join(f'<a class="tile item" style="{sty(g)}" href="g/{g["id"]}.html#chousen"{vid(g,rt)}><div class="ph"><img src="{rt}m/{g["id"]}/{th(g)}.webp" alt="" width="640" height="360" loading="lazy"><span class="n ks" data-id="{g["id"]}" hidden></span></div><div class="tc"><h3>{h(g["review"]["title"])}</h3><p class="kv2">{h(KI[g["id"]]["value"][L])}</p><p>{h(KI[g["id"]]["what"][L])}</p></div></a>' for g in A(CH))
        page('chousen.html',f'{t("AIの記録に挑戦できるブラウザゲーム")}｜{SITE[L]}',t('AIが初めて遊んだときの記録に、あなたは勝てるか。個人制作のブラウザゲームで、毎日1本の挑戦。'),f'''<div class="w"><div class="hd"><h1>{t("AIの記録に、勝てますか。")}</h1><p class="lead">{t("AIが初めて遊んだときの記録です。きょうの1本は、日本時間の0時に替わります。")}</p><p id="seiseki" class="lead" hidden></p></div>{kyou(A(CH)[0],rt) if A(CH) else ''}<section style="margin-top:60px"><h2>{t("全部の記録")}</h2><div class="wall all">{rows}</div></section><div class="note"><p>{t("AIは考えるあいだ、ゲームの時計を止めています。人と同じ条件ではないので、遊びとして楽しんでください。勝ち負けは自己申告です。")}</p></div></div><script id="cd" type="application/json">{cd}</script><script src="{rt}chousen.js" defer></script>''',ld=LD(crumb((SITE[L],''),(t('挑戦'),'chousen.html')),lst(A(CH))))
    # どっちを遊びたい？ 選んだ3本から、好みに近い3本を出す（docchi.js）
    page('docchi.html',f'{t("どっちを遊びたい？ 3回えらぶと合うゲームが見つかる")}｜{SITE[L]}',t('動いている2本から、やりたいほうを押すだけ。3回で、好みに近い個人制作のブラウザゲームが3本見つかります。'),f'''<div class="w dw"><h1>{t("どっちを遊びたい？")}</h1>{DO}<p class="src">{t("選んだ結果は、あなたに合いそうなゲームをすすめる材料としてだけ使います。票として数えたり、作品の点数や順位に使ったりはしません。")}</p><p class="src">{t("{n}本を同じ条件で遊んだ記録から、いそがしさ、考える深さ、気分の近いものを選んでいます。選んだ内容はどこにも送りません。",n=len(dg))}</p></div><script src="{rt}docchi.js" defer></script>''',ld=LD(crumb((SITE[L],''),(t('どっちを遊びたい？'),'docchi.html'))))
    # 種類ごとのページ
    for a,b,c,gs in KIND:
        gs=A(gs)
        if not gs and not WORDS: continue
        ot=''.join(f'<a href="{x[0]}.html"{" aria-current=page" if x[0]==a else ""}>{t(x[1])}<span class="n">{len(A(x[3]))}</span></a>' for x in KIND if A(x[3]))
        page(f'j/{a}.html',f'{t(c)} {t("{n}本",n=len(gs))}｜{SITE[L]}',t(c)+('. ' if L in('en','ko') else '。')+t('{n}本を、遊んだ動画と画面つきで紹介。インストールはいりません。',n=len(gs)),f'''<div class="w"><nav class="pan"><a href="../itiran.html">{t("作品一覧")}</a></nav><div class="hd"><h1>{t(c)}</h1><p class="lead">{t("{n}本を、遊んだ動画と画面つきで紹介。インストールはいりません。",n=len(gs))}</p></div><p class="also">{ot}</p>{wall(gs,"../","../"+rt,"all")}</div>''',ld=LD(crumb((SITE[L],''),(t('作品一覧'),'itiran.html'),(t(b),f'j/{a}.html')),lst(gs)))
    # 1本さがす。値は日本語のまま、見せる言葉だけ訳す
    words=[(x,t(x)) for x in('英語は読みたくない','簡単な英語なら読む')] if L=='ja' else []
    w2=[('読まない',t('文字を読まずに遊びたい')),('読める',{'en':t('英語で遊べればいい'),'zh':t('中国語で遊べればいい'),'zh-hant':t('中国語で遊べればいい'),'ko':t('韓国語で遊べればいい')}.get(L,''))]
    [t(x) for x in('英語で遊べればいい','中国語で遊べればいい','韓国語で遊べればいい')] if WORDS else 0
    Q=[('feel',t('どんな気分'),[(x,t(x)) for x in FEEL]),('session',t('あそぶ時間'),[(x,t(x)) for x in SES]),('words',t('ことば'),words or w2),('hands',t('操作'),[('マウスだけ',t('マウスだけ'))])]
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
    if WORDS: [t(x) for x in(*QUAD,'直して、もう一度遊びました','面白い場面が最初に出るまで、{a}秒から{b}秒になりました。','よくなった所')]; [t(x) for x in('説明が足りない','次に何をするか分からない','画面が見切れる・ふさがる','文字や印が見えにくい','操作が思いどおりにいかない','進みがゆっくり','難しさの加減','言葉の壁','動きや表示の不具合')]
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
# お題のページはやめた。前のアドレスで来た人を移す
for d in LANGS.values(): (S/d[2]/'odai.html').write_text('<!doctype html><meta charset="utf-8"><title>初見</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=docchi.html"><a href="docchi.html">docchi.html</a>','utf8')
(S/'style.css').write_text(CSS,'utf8'); [shutil.copy(R/f,S/f) for f in('touroku.js','sagasu.js','koe.js','hannou.js','ugoki.js','itiran.js','chousen.js','konomi.js','docchi.js')]; (S/'.nojekyll').write_text('')
(S/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#101214"/><text x="32" y="49" font-size="48" font-weight="900" font-family="Zen Kaku Gothic New,Yu Gothic,Hiragino Sans,sans-serif" text-anchor="middle" fill="#fff">初</text></svg>','utf8')
# 共有されたときの絵（X は画像のアドレスごとに絵を覚える。大きく変えたら名前も変える）: 名前と、いま載っている作品の画面
if rank:
    im=Image.new('RGB',(1280,720),(16,18,20)); dr=ImageDraw.Draw(im); ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',s)
    for k,g in enumerate(rank[:6]): im.paste(Image.open(S/'m'/g['id']/f'{g["review"]["cover"]:03d}.webp').convert('RGB').resize((427,240)),(426+k%2*427,k//2*240))
    dr.rectangle((0,0,425,720),fill=rank[0]['iro'][0]); dr.text((52,250),'初見',font=ft(150),fill=rank[0]['iro'][1]); dr.text((58,436),'まだ誰も知らない\nゲームに、会いにいく。',font=ft(30),fill=rank[0]['iro'][1],spacing=14); im.save(S/'shoken.jpg',quality=88)
alts={}; LP=R/'data/lastmod.json'; LM=json.loads(LP.read_text('utf8')) if LP.exists() else {}; BY={g['id']:g for g in ALL}; x1=lambda s:html.escape(str(s),quote=False)
for p,b in OUT.items():
    # 更新日は、本文の文字が変わった日だけ動かす（近い作品の並びと数の変化は数えない）
    k=hashlib.md5(re.sub(r'\s+|\d+','',re.sub(r'<[^>]+>','',re.sub(r'<(script|style|nav)\b.*?</\1>|<a class="(?:tile )?item".*?</a>','' if '/g/' in '/'+p else ' ',re.search(r'<main>(.*)</main>',b,re.S)[1],flags=re.S))).encode()+(''.join(re.findall(r'href="([^"]*g/[^"]+)"',b)).encode() if '/g/' not in '/'+p else b'')).hexdigest()
    if LM.get(p,[''])[0]!=k: LM[p]=[k,datetime.date.today().isoformat()]
    l=next((l for l in LANGS if LANGS[l][2] and p.startswith(LANGS[l][2])),'ja'); alts.setdefault(p[len(LANGS[l][2]):],{})[l]=(BASE+p.replace('index.html',''),LM[p][1])
LP.write_text(json.dumps({p:LM[p] for p in OUT},indent=0),'utf8')
def media(base,l):
    g=BY.get(base[2:-5]) if base.startswith('g/') else None
    if not g: return ''
    r=g['review']; m=f'{BASE}m/{g["id"]}/'; y=r if l=='ja' else g['tr'][l]
    return f'<image:image><image:loc>{m}og.jpg</image:loc></image:image>'+(f'<video:video><video:thumbnail_loc>{m}og.jpg</video:thumbnail_loc><video:title>{x1(r["title"])}</video:title><video:description>{x1(y["praise"])}</video:description><video:content_loc>{m}v.mp4</video:content_loc><video:publication_date>{ADD[g["id"]]}+09:00</video:publication_date></video:video>' if r['video'] else '')
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod>'+''.join(f'<xhtml:link rel="alternate" hreflang="{LANGS[k][0]}" href="{v[0]}"/>' for k,v in m.items())+media(b,l)+'</url>\n' for b,m in alts.items() for l,(u,d) in m.items())+'</urlset>','utf8')
# 載せない作品の画像と動画は、公開する側から消す（手元の記録は data/ に残る）
for d in (S/'m').iterdir():
    if d.name not in {g['id'] for g in ALL}|WAIT: shutil.rmtree(d)
print('順位',[(g['id'],g['review']['total']) for g in rank],'点なし',[g['id'] for g in rest],'訳',{l:sum(l in g['tr'] for g in ALL) for l in LANGS if l!='ja'},'/',len(ALL))
