# GitHub の公式検索で、許諾つき・ブラウザで遊べる・まだ知られていないゲームを探す
import subprocess,json,concurrent.futures as cf,urllib.request,pathlib,sys
Q=['topic:html5-game','topic:browser-game','topic:canvas-game','topic:puzzle-game topic:javascript','topic:threejs topic:game','topic:indie-game','topic:web-game','topic:phaser3 topic:game']
seen={}
def q(a):
    t,lic=a
    r=subprocess.run(['gh','api','-X','GET','search/repositories','-f',f'q={t} license:{lic} stars:0..25 pushed:>2026-03-01','-f','sort=updated','-f','per_page=60'],capture_output=True,encoding='utf8')
    return json.loads(r.stdout).get('items',[]) if r.returncode==0 else []
with cf.ThreadPoolExecutor(3) as ex:
    for its in ex.map(q,[(t,l) for t in Q for l in ('mit','cc0-1.0')]):
        for i in its:
            u=i.get('homepage') or (f"https://{i['owner']['login'].lower()}.github.io/{i['name']}/" if i['has_pages'] else '')
            if not u.startswith('https://') or any(b in u for b in('itch.io','youtube','npmjs','apple.com','google.com','steam','unityroom','github.com')): continue
            if i['fork'] or i['archived'] or i['owner']['login']=='yuichi916': continue
            seen[i['full_name']]=dict(repo=i['full_name'],url=u,desc=i['description'] or '',stars=i['stargazers_count'],license=i['license']['spdx_id'],author=i['owner']['login'],pushed=i['pushed_at'][:10])
def ok(x):
    try:
        r=urllib.request.urlopen(urllib.request.Request(x['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=10); return x if r.status==200 and 'html' in r.headers.get('content-type','') else None
    except Exception: return None
with cf.ThreadPoolExecutor(16) as ex: L=[x for x in ex.map(ok,seen.values()) if x]
pathlib.Path('data/candidates.json').write_text(json.dumps(L,ensure_ascii=False,indent=1),'utf8'); print(len(seen),len(L))
