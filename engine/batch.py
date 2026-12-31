# まだ遊んでいない作品を同時に N 本ずつ: python engine/batch.py N [上限]
import json,sys,subprocess,pathlib,concurrent.futures as cf
sys.stdout.reconfigure(encoding='utf8',errors='replace'); R=pathlib.Path(__file__).parent.parent; n=int(sys.argv[1]); lim=int(sys.argv[2]) if len(sys.argv)>2 else 99; skip=sys.argv[3:]
L=[p.stem for p in sorted((R/'data/games').glob('*.json')) if p.stem not in skip and not json.loads(p.read_text('utf8')).get('review') and not json.loads(p.read_text('utf8')).get('failed') and not json.loads(p.read_text('utf8')).get('hidden')][:lim]
def f(i):
    try: r=subprocess.run([sys.executable,'engine/pipeline.py',i],cwd=R,capture_output=True,encoding='utf8',errors='replace',timeout=2400); o=r.stdout+r.stderr[-900:]
    except subprocess.TimeoutExpired: o='時間切れ'
    (R/'tmp').mkdir(exist_ok=True); (R/f'tmp/{i}.log').write_text(o,'utf8'); print(i,o.strip().splitlines()[-1:] ,flush=True)
with cf.ThreadPoolExecutor(n) as ex: list(ex.map(f,L))
