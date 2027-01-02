# 使い捨ての試作: ゲームを開いて、命令を受けて操作する。考えている間は時計を止める
import sys, json, time, base64, pathlib
from http.server import HTTPServer, BaseHTTPRequestHandler
from playwright.sync_api import sync_playwright
url, name, port = sys.argv[1], sys.argv[2], int(sys.argv[3])
BUDGET = float(sys.argv[4]) if len(sys.argv) > 4 else 300
W, H = 1280, 720
out = pathlib.Path(__file__).parent.parent / 'runs' / name
(out/'shots').mkdir(parents=True, exist_ok=True); (out/'frames').mkdir(exist_ok=True)
S = dict(run=False, played=0.0, n=0, f=0, done=False, frozen=False)
import os, socket, ipaddress
# 盤が画面に収まらない作品だけ、ブラウザの縮小表示と同じことをする（GOFUN_ZOOM=2 で50%表示）。ふだんは1。画像の大きさと座標は1280x720のまま
Z = float(os.environ.get('GOFUN_ZOOM', '1'))
from urllib.parse import urlparse
_h = {}
def allowed(u):
    q = urlparse(u)
    if q.scheme in ('data', 'blob', 'about'): return True
    if q.scheme not in ('https', 'http', 'wss') or any(x in u for x in BLOCK): return False
    # 取り寄せた体験版を手元で開くときだけ、指定した1つの行き先を通す（ふだんは空）
    if os.environ.get('GOFUN_LOCAL') and f'{q.scheme}://{q.netloc}' == os.environ['GOFUN_LOCAL']: return True
    h = q.hostname or ''
    if h not in _h:
        try: _h[h] = all(ipaddress.ip_address(a[4][0]).is_global for a in socket.getaddrinfo(h, None))
        except Exception: _h[h] = False
    return _h[h]
frames, log, errors, acks = [], [], [], []
BLOCK = ('goatcounter', 'google-analytics', 'googletagmanager', 'docs.google.com', 'clarity.ms')
# 作品ごとに止める通信（ランキングへの自動の登録を禁じている作品では GOFUN_TOMERU=/api/ とする）。ふだんは空
BLOCK += tuple(x for x in os.environ.get('GOFUN_TOMERU', '').split(',') if x)
assert allowed(url) and (url.startswith('https://') or os.environ.get('GOFUN_LOCAL')), 'url'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--autoplay-policy=no-user-gesture-required'])
    c = b.new_context(viewport=dict(width=round(W*Z), height=round(H*Z)), locale='ja-JP', accept_downloads=False)
    c.route('**/*', lambda r: r.continue_() if allowed(r.request.url) else r.abort())
    JITSU = os.environ.get('GOFUN_JITSU') # 時計を止めると固まる大きな作品（読み込みが終わらない等）は、実時間のまま遊ぶ
    if not JITSU: c.clock.install()
    pg = c.new_page()
    c.on('page', lambda q: q.close() if q != pg else None)
    pg.on('pageerror', lambda e: errors.append(str(e)[:300]))
    pg.on('dialog', lambda d: d.accept())
    cdp = c.new_cdp_session(pg)
    def onf(e):
        acks.append(e['sessionId'])
        if S['run']:
            S['f'] += 1; fn = f"{S['f']:06d}.jpg"
            (out/'frames'/fn).write_bytes(base64.b64decode(e['data']))
            frames.append([fn, S['played'] + time.time() - S['t0']])
    cdp.on('Page.screencastFrame', onf)
    t = time.time(); pg.goto(url, wait_until='load', timeout=60000); load = time.time() - t
    pg.wait_for_timeout(2500)
    cdp.send('Page.startScreencast', dict(format='jpeg', quality=82, maxWidth=W, maxHeight=H, everyNthFrame=2))
    def tick(ms):
        # 受け取りの返事は、ここ（処理の外）でまとめて送る
        e = time.time() + ms / 1000
        while True:
            while acks: cdp.send('Page.screencastFrameAck', {'sessionId': acks.pop(0)})
            left = e - time.time()
            if left <= 0: return
            pg.wait_for_timeout(min(15, left * 1000))
    def tr(x): print(round(time.time() % 1000, 2), x, flush=True)
    def freeze():
        if JITSU: return
        try: c.clock.pause_at((pg.evaluate('Date.now()') + 30) / 1000); S['frozen'] = True
        except Exception as e: errors.append('freeze:' + str(e)[:200])
    def act(a):
        k = a[0]
        if k == 'click': pg.mouse.click(float(a[1])*Z, float(a[2])*Z)
        elif k == 'move': pg.mouse.move(float(a[1])*Z, float(a[2])*Z, steps=6)
        elif k == 'drag':
            q = [float(x)*Z for x in a[1:]]
            pg.mouse.move(q[0], q[1]); pg.mouse.down()
            for i in range(2, len(q), 2): pg.mouse.move(q[i], q[i+1], steps=10); tick(30)
            pg.mouse.up()
        elif k == 'press': # 長押し: press x y ms [x2 y2 ...]（押したまま ms 待ち、続きの点があればなぞってから離す）
            pg.mouse.move(float(a[1])*Z, float(a[2])*Z); pg.mouse.down(); tick(min(int(a[3]), 5000))
            for i in range(4, len(a), 2): pg.mouse.move(float(a[i])*Z, float(a[i+1])*Z, steps=10); tick(30)
            pg.mouse.up()
        elif k == 'key':
            for x in a[1:]: pg.keyboard.press(x, delay=45); tick(45)
        elif k == 'hold': pg.keyboard.down(a[1]); tick(int(a[2])); pg.keyboard.up(a[1])
        elif k == 'rclick': pg.mouse.click(float(a[1])*Z, float(a[2])*Z, button='right')
        elif k == 'type': pg.keyboard.type(' '.join(a[1:])[:60], delay=30)
        elif k == 'keys':  # 同時押し: keys 800 ArrowRight Space
            [pg.keyboard.down(x) for x in a[2:]]; tick(int(a[1])); [pg.keyboard.up(x) for x in a[2:]]
        elif k == 'scroll': pg.mouse.wheel(0, float(a[1]))
        elif k == 'wait': tick(min(int(a[1]), 15000))
        else: raise ValueError('unknown ' + k)
    def shot():
        S['n'] += 1; f = out/'shots'/f"{S['n']:03d}.jpg"
        r = cdp.send('Page.captureScreenshot', dict(format='jpeg', quality=85, **(dict(clip=dict(x=0, y=0, width=round(W*Z), height=round(H*Z), scale=1/Z)) if Z != 1 else {})))
        f.write_bytes(base64.b64decode(r['data'])); return str(f).replace('\\', '/')
    def save():
        (out/'log.json').write_text(json.dumps(dict(url=url, load_sec=round(load, 1), played=S['played'], log=log, frames=frames, errors=errors), ensure_ascii=False, indent=1), encoding='utf8')
    def do(cmd):
        if S['played'] >= BUDGET: return dict(over=True, msg='持ち時間が終わりました。まとめを書いてください', shot=shot())
        msg = ''
        if S['frozen']: c.clock.resume(); S['frozen'] = False
        S['t0'] = time.time(); S['run'] = True
        try:
            for a in cmd: act([str(x) for x in a])
            tick(350)
        except Exception as e: msg = str(e)[:200]
        S['run'] = False; S['played'] += time.time() - S['t0']; tr('acted'); freeze(); tr('frozen')
        s = shot(); tr('shot'); log.append(dict(cmd=cmd, played=round(S['played'], 1), shot=s, err=msg)); save()
        return dict(played_sec=round(S['played']), left_sec=round(BUDGET - S['played']), shot=s, err=msg, url=pg.url)
    class Hd(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if d.get('stop'): S['done'] = True; r = dict(ok=1)
            else: r = do(d['cmd'])
            self.send_response(200); self.end_headers(); self.wfile.write(json.dumps(r, ensure_ascii=False).encode())
    tr('start'); freeze(); tr('frozen0'); srv = HTTPServer(('127.0.0.1', port), Hd); srv.timeout = 0.02; print('ready', flush=True)
    end = time.time() + 1500
    while not S['done'] and time.time() < end: srv.handle_request(); tick(5)
    save(); b.close()
