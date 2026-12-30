# 公開前の検査: リンク切れ・画像の抜け・横はみ出し・動画の再生・訳し忘れ
import pathlib,sys,re,functools,threading,concurrent.futures as cf
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); S=pathlib.Path(__file__).parent.parent/'site'
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
ThreadingHTTPServer.request_queue_size=256 # 既定の5では画像の多い一覧ページで接続を断られる
v=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(S))); threading.Thread(target=v.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{v.server_port}/'
ng=[]; LG=['','en/','zh/','zh-hant/','ko/']; P=[p.relative_to(S).as_posix() for p in S.rglob('*.html') if p.name!='odai.html']; TX={p:(S/p).read_text('utf8') for p in P}
for p,t in TX.items():
    for u in re.findall(r'(?:src|href|poster|data-v)="([^"]+)"',t):
        if re.match(r'https?:|#|data:|mailto:',u): continue
        f=(S/p).parent/u.split('#')[0].split('?')[0]
        if u.split('#')[0] and not f.exists(): ng.append((p,'切れ',u))
fix=[p for p in P if 'g/' not in p]; jp=[p for p in fix if 'j/' in p]; fx2=[p for p in fix if p not in jp]+[p for i,p in enumerate(sorted(jp)) if p.startswith('j/') or i%4==0]
for p in fix:
    # ほかの言語の固定ページに、訳し忘れた日本語が残っていないか（作品名の出る入口は除く）
    if '/' in p and not p.startswith('j/') and 'index' not in p:
        t=re.sub(r'五分あそび|しょけん|<(script|style)\b.*?</\1>|<a [^>]*lang="ja".*?</a>|<span lang="ja">.*?</span>|<a class="tile.*?</a>|<[^>]+>','',TX[p],flags=re.S); m=re.search('[ぁ-ん]{2,}',t)
        if m: ng.append((p,'日本語が残る',t[max(0,m.start()-10):m.end()+10]))
# 検索向け: 題と説明が空でなく、同じ言語の中で重ならない。大見出しは1つ。構造の情報が読める。サイトマップと実物が合う
import json; T1={}; sm=(S/'sitemap.xml').read_text('utf8'); __import__('xml.dom.minidom').dom.minidom.parseString(sm.encode())
for p,t in TX.items():
    l=next((x for x in LG[1:] if p.startswith(x)),''); ti=re.search('<title>(.*?)</title>',t)[1]; de=re.search('name="description" content="(.*?)"',t)[1]
    if len(ti)<5 or len(de)<15: ng.append((p,'題か説明が短い',ti,de))
    for k in((l,ti),(l,de)):
        if k in T1: ng.append((p,'題か説明が重なる',T1[k],k[1][:40]))
        T1[k]=p
    if t.count('<h1')!=1: ng.append((p,'h1 の数',t.count('<h1')))
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>',t,re.S): json.loads(j)
    c=re.search('rel="canonical" href="(.*?)"',t)[1]
    if f'<loc>{c}</loc>' not in sm: ng.append((p,'サイトマップに無い',c))
if sm.count('<url>')!=len(P): ng.append(('sitemap','数が違う',sm.count('<url>'),len(P)))
if not (S/'shoken.jpg').exists(): ng.append('shoken.jpg がない')
if sum(f.stat().st_size for f in S.rglob('*') if f.is_file())>900e6: ng.append('大きさが900MBを超えた。動画の置き場を移す')
# 画面で見るのは、固定ページを全部と、作品のページを新しい順に（新しい8本は2言語、その先は言語を替えながら1つずつ）
age=lambda p:max((f.stat().st_mtime for f in (S/'m'/pathlib.Path(p).stem).iterdir() if f.name!='og.jpg'),default=0)
new=fx2+[x for i,p in enumerate(sorted((p for p in P if p.startswith('g/')),key=age,reverse=True)[:30]) for x in ((p,LG[i%4+1]+p) if i<8 else (LG[i%5]+p,)) if x in TX]
def see(w):
    bad=[]; er=[]
    with sync_playwright() as q:
        b=q.chromium.launch(channel='chrome'); g=b.new_page(viewport=dict(width=w,height=800)); g.route('**/*',lambda r:r.abort() if 'goatcounter' in r.request.url or 'zgo.at' in r.request.url else r.continue_()); g.on('pageerror',lambda e:er.append((g.url[-40:],str(e)[:80])))
        for p in new:
            g.goto(B+p,wait_until='load'); g.wait_for_timeout(150); x=g.evaluate("document.documentElement.scrollWidth-innerWidth")
            if x>0: bad.append((p,w,'横はみ出し',x))
            if '<video' in TX[p] and w==1280:
                try: g.wait_for_function("document.querySelector('video').readyState>=2",timeout=8000)
                except Exception: bad.append((p,'動画'))
        b.close()
    return bad+([(w,er[:3])] if er else [])
with cf.ThreadPoolExecutor(2) as x: ng+=sum(x.map(see,(1280,390)),[])
print(len(P),'ページ、うち画面で見たもの',len(new),ng or '合格'); sys.exit(bool(ng))
