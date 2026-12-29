# 登録フォームの回答を、ログイン済みの Chrome（9222）から読む。編集アドレスは公開しない（local.json に置く）
import json,sys,csv,io,re,pathlib,hashlib,urllib.request
from urllib.parse import urlparse
import websocket
R=pathlib.Path(__file__).parent.parent; K=json.loads((R/'local.json').read_text('utf8')); P=9222
sys.stdout.reconfigure(encoding='utf8')
t=json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{P}/json/new?{K["form_edit"]}',method='PUT'),timeout=10))
ws=websocket.create_connection(t['webSocketDebuggerUrl'],timeout=40,suppress_origin=True)
try:
    import time; time.sleep(6)
    js="fetch('%s').then(r=>r.arrayBuffer()).then(b=>{let s='';new Uint8Array(b).forEach(c=>s+=String.fromCharCode(c));return btoa(s)})"%(K['form_edit'].replace('/edit','/downloadresponses?tz_offset=32400000'))
    ws.send(json.dumps(dict(id=1,method='Runtime.evaluate',params=dict(expression=js,awaitPromise=True,returnByValue=True))))
    while True:
        m=json.loads(ws.recv())
        if m.get('id')==1: break
    x=m['result']['result'].get('value') or ''
finally:
    ws.close(); urllib.request.urlopen(f'http://127.0.0.1:{P}/json/close/{t["id"]}',timeout=10)
import base64,zipfile
raw=base64.b64decode(x)
if raw[:2]==b'PK':
    z=zipfile.ZipFile(io.BytesIO(raw)); raw=z.read(z.namelist()[0])
x=raw.decode('utf-8-sig','replace')
n=0; rows=list(csv.reader(io.StringIO(x)))
for r in rows:
    b=next((c for c in r if '【五分あそび登録】' in c),None)
    if not b or '動作確認（運営）' in b or '掲載に同意: はい' not in b: continue
    u=re.search(r'URL: (https://\S+)',b); a=re.search(r'名前: (.*)',b)
    if not u: continue
    i='t-'+hashlib.sha1(u[1].encode()).hexdigest()[:8]; f=R/f'data/games/{i}.json'
    if f.exists(): continue
    f.write_text(json.dumps(dict(id=i,source='touroku',url=u[1],author=(a[1].strip()[:60] if a else '')),ensure_ascii=False,indent=1),'utf8'); n+=1
print('回答',max(0,len(rows)-1),'新しい登録',n)
