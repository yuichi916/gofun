# 公開前の検査: リンク切れ・画像の抜け・横はみ出し・動画の再生
import pathlib,sys,re,functools,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); S=pathlib.Path(__file__).parent.parent/'site'
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
v=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(S))); threading.Thread(target=v.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{v.server_port}/'
ng=[]; P=[p.relative_to(S).as_posix() for p in S.rglob('*.html')]
for p in P:
    t=(S/p).read_text('utf8')
    for u in re.findall(r'(?:src|href|poster)="([^"]+)"',t):
        if re.match(r'https?:|#|data:|mailto:',u): continue
        f=(S/p).parent/u.split('#')[0].split('?')[0]
        if u.split('#')[0] and not f.exists(): ng.append((p,'切れ',u))
if not (S/'og.jpg').exists(): ng.append('og.jpg がない')
if sum(f.stat().st_size for f in S.rglob('*') if f.is_file())>900e6: ng.append('大きさが900MBを超えた。動画の置き場を移す')
new=P if len(P)<40 else [p for p in P if '/' not in p]+sorted((p for p in P if '/' in p),key=lambda p:-(S/p).stat().st_mtime)[:20]
with sync_playwright() as q:
    b=q.chromium.launch(channel='chrome')
    for w in (1280,390):
        g=b.new_page(viewport=dict(width=w,height=800)); g.route('**/*',lambda r:r.abort() if 'goatcounter' in r.request.url or 'zgo.at' in r.request.url else r.continue_()); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:80]))
        for p in new:
            g.goto(B+p,wait_until='load'); g.wait_for_timeout(150); x=g.evaluate("document.documentElement.scrollWidth-innerWidth")
            if x>0: ng.append((p,w,'横はみ出し',x))
            if '<video' in (S/p).read_text('utf8') and w==1280:
                try: g.wait_for_function("document.querySelector('video').readyState>=2",timeout=8000)
                except Exception: ng.append((p,'動画'))
        if er: ng.append((w,er[:3]))
    b.close()
print(len(P),'ページ',ng or '合格'); sys.exit(bool(ng))
