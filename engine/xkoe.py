# X に届いた声。本人が消した・書き直した投稿は、毎日の自動運転がこちらの写しにも反映する
#   python engine/xkoe.py add <投稿のURL> ...  … 載せる（作品は X の ID から自動で結びつく）
#   python engine/xkoe.py list                 … 一覧
#   python engine/xkoe.py off <番号>           … 取り下げる（作者から頼まれたとき。check でも戻らない）
#   python engine/xkoe.py check                … 今もあるか、文が変わっていないかを確かめる
import json,sys,re,html,pathlib,urllib.request,urllib.error,datetime
R=pathlib.Path(__file__).parent.parent; P=R/'data/xkoe.json'
load=lambda: json.loads(P.read_text('utf8')) if P.exists() else []
def save(K): P.write_text(json.dumps(K,ensure_ascii=False,indent=1),'utf8')
def kiku(xid,no):
    # 公式の埋め込み情報。消えた投稿は None。通信の失敗は例外のまま返し、消えたとは見なさない
    try: d=json.load(urllib.request.urlopen(f'https://publish.x.com/oembed?omit_script=1&dnt=1&url=https://x.com/{xid}/status/{no}',timeout=20))
    except urllib.error.HTTPError as e:
        if e.code in(403,404): return None
        raise
    m=re.search(r'<p[^>]*>(.*?)</p>',d['html'],re.S); s=re.sub(r'<br\s*/?>','\n',m[1]); s=html.unescape(re.sub(r'<[^>]+>','',s))
    s=re.sub(r'\s*(https://t\.co/\w+|pic\.\S+)','',s); s=re.sub(r'^(@\w+\s+)+','',s).strip()
    return dict(name=d['author_name'],text=s)
def jikoku(no): return datetime.datetime.fromtimestamp(((int(no)>>22)+1288834974657)/1000,datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
def check(K):
    for k in K:
        if k.get('off'): continue
        try: v=kiku(k['xid'],k['no'])
        except Exception as e: print('確かめられず。そのまま',k['xid'],str(e)[:60]); continue
        k['ok']=bool(v)
        if v: k.update(v)
        else: print('消えていたので外した',k['xid'],k['no'])
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8'); K=load(); c=sys.argv[1]
    if c=='add':
        X={}
        for p in (R/'data/games').glob('*.json'):
            g=json.loads(p.read_text('utf8'))
            if g.get('xid') and g.get('review') and not g.get('hidden'): X.setdefault(g['xid'].lower(),[]).append(p.stem)
        for u in sys.argv[2:]:
            xid,no=re.search(r'([A-Za-z0-9_]+)/status/(\d+)',u).groups()
            if any(k['no']==no for k in K): print('もうある',u); continue
            v=kiku(xid,no)
            if not v or not v['text']: print('読めない',u); continue
            i=X.get(xid.lower(),[]); K.append(dict(xid=xid,no=no,id=i[0] if len(i)==1 else '',ok=True,date=jikoku(no),**v)); print(xid,i,v['text'][:50].replace('\n',' '))
        save(K)
    elif c=='off': K[int(sys.argv[2])].update(ok=False,off=True); save(K)
    elif c=='check': check(K); save(K); print('残り',sum(k['ok'] for k in K))
    else: [print(n,'載せる' if k['ok'] else '外した',k['xid'],k['id'],k['text'][:60].replace('\n',' ')) for n,k in enumerate(K)]
