# 毎日1回: 登録を取り込む → 新しい候補を選ぶ → 遊ぶ → 同点を比べる → 公開。どこかが失敗しても、できた分だけ出す
import subprocess,sys,pathlib,time,json,shutil
R=pathlib.Path(__file__).parent.parent; NEW=2; MAX=5; LOG=R/'tmp/daily.log'; LOG.parent.mkdir(exist_ok=True); LOCK=R/'tmp/daily.lock'
PY=sys.executable.replace('pythonw','python')
def run(*a,t=600):
    # 黒い画面を出さない。子の子にも引き継がれる
    try: r=subprocess.run([PY,*a] if a[0].endswith('.py') else a,cwd=R,capture_output=True,encoding='utf8',errors='replace',timeout=t,creationflags=0x08000000); c,o=r.returncode,r.stdout[-700:]+('\n[err] '+r.stderr[-400:] if r.stderr else '')
    except Exception as e: c,o=1,str(e)[:300]
    with LOG.open('a',encoding='utf8') as f: f.write(f'[{time.strftime("%m/%d %H:%M")}] {a[0]} {c} {o}\n')
    return c
if LOCK.exists() and time.time()-LOCK.stat().st_mtime<4*3600: sys.exit('ほかの回が動いている')
LOCK.write_text(''); 
try:
    run('engine/touroku.py',t=900); C=R/'data/candidates.json'
    if not C.exists() or time.time()-C.stat().st_mtime>7*86400: run('engine/collect.py')
    run('engine/pick.py',str(NEW),t=1200); run('engine/batch.py','2',str(MAX),t=3*3600)
    run('engine/mouichido.py','2',t=3600) # 直したので、もう一度
    # 3回失敗した作品はあきらめる
    for p in (R/'data/games').glob('*.json'):
        g=json.loads(p.read_text('utf8'))
        if not g.get('review') and (R/f'tmp/{p.stem}.log').exists():
            g['tries']=g.get('tries',0)+1; g['failed']=g['tries']>=3; p.write_text(json.dumps(g,ensure_ascii=False,indent=1),'utf8')
    kakunin=run('engine/kakunin.py',t=3600) # 二重登録とまねを公開の前に確かめる。失敗したら公開しない
    run('engine/traits.py',t=1200); run('engine/duel.py',t=1200); run('engine/kiroku.py',t=1200); run('engine/xkoe.py','check'); run('engine/ninki.py',t=900); run('engine/yaku.py','games',t=1800); run('engine/kyatchi.py',t=1800) # 訳せなかった作品は日本語だけで出し、次の日にまた試す
    if kakunin==0 and run('build.py')==0 and run('engine/kensa.py',t=300)==0:
        run('git','add','-A'); run('git','commit','-m','きょうの分\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>'); run('git','push',t=300)
    for d in (R/'runs').glob('*'):
        if time.time()-d.stat().st_mtime>14*86400: shutil.rmtree(d,ignore_errors=True)
finally: LOCK.unlink(missing_ok=True)
