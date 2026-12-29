# 候補を開いて最初の画面を撮り、ライセンスの但し書きを拾う
import json,sys,subprocess,base64,re,pathlib,concurrent.futures as cf
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); C=json.load(open('data/candidates.json',encoding='utf8')); I=[int(x) for x in sys.argv[1:]]
pathlib.Path('tmp').mkdir(exist_ok=True)
def one(i):
    x=C[i]; r=subprocess.run(['gh','api',f"repos/{x['repo']}/readme",'--jq','.content'],capture_output=True,encoding='utf8')
    try: t=base64.b64decode(r.stdout).decode('utf8','ignore')
    except Exception: t=''
    lic=[l.strip()[:200] for l in t.splitlines() if re.search(r'licen[sc]e|copyright|assets? (are|is)|all rights|not covered|CC[- ]BY|许可|授权|ライセンス',l,re.I) and 'badge' not in l][:5]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome',args=['--mute-audio','--use-angle=d3d11','--enable-gpu']); g=b.new_page(viewport=dict(width=1280,height=720),locale='ja-JP')
            g.goto(x['url'],timeout=20000,wait_until='domcontentloaded'); g.wait_for_timeout(4000); g.screenshot(path=f'tmp/p{i}.jpg',type='jpeg',quality=70,timeout=15000); b.close(); s='ok'
    except Exception as e: s='NG '+str(e)[:60]
    return i,x['repo'],x['license'],s,lic
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,I): print(*r[:4],'|',' / '.join(r[4]))
