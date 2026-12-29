# 合計点が同じ作品どうしを直接比べて順を決める（並びを入れ替えて2回。割れたら「またやりたいか」の点）
import json,pathlib,sys,functools,concurrent.futures as cf,itertools
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from pipeline import claude,sch,S,ROOT
O=ROOT/'data/duels.json'; D=json.loads(O.read_text('utf8')) if O.exists() else {}
G={p.stem:json.loads(p.read_text('utf8')) for p in (ROOT/'data/games').glob('*.json')}; G={k:g['review'] for k,g in G.items() if g.get('review') and g['source']!='own' and g.get('kind')!='service' and not g.get('hidden')}
def ask(a,b):
    def d(k): r=G[k]; return json.dumps(dict(title=r['title'],what=r['one_line'],story=r['story'],good=[x['text'] for x in r['good']],judges=r['judges']),ensure_ascii=False)
    M=lambda k:(ROOT/'site/m'/k/f"{G[k]['cover']:03d}.webp").as_posix()
    r,_=claude(f"2本の個人制作ゲームのうち、友だちに1本だけすすめるならどちらか。画面も見て決める。\nA: {d(a)}\nAの画面 {M(a)}\nB: {d(b)}\nBの画面 {M(b)}",sch(dict(win=dict(enum=['A','B']),why=S)),[f"Read(//{str(ROOT)[0].lower()}/{ROOT.as_posix()[3:]}/site/m/**)"],300)
    return a if r['win']=='A' else b
P=[p for p in itertools.combinations(sorted(G),2) if G[p[0]]['total']==G[p[1]]['total'] and '|'.join(p) not in D]
with cf.ThreadPoolExecutor(6) as ex:
    for (a,b),x,y in zip(P,ex.map(lambda p:ask(*p),P),ex.map(lambda p:ask(p[1],p[0]),P)):
        D[f'{a}|{b}']=x if x==y else max((a,b),key=lambda k:G[k]['judges']['again']['score'])
O.write_text(json.dumps(D,ensure_ascii=False,indent=1),'utf8')
win={k:sum(v==k for q,v in D.items() if all(z in G for z in q.split('|')) and G[q.split('|')[0]]['total']==G[q.split('|')[1]]['total']) for k in G}
(ROOT/'data/order.json').write_text(json.dumps(sorted(G,key=lambda k:(-G[k]['total'],-win[k],-G[k]['judges']['again']['score'],k)),indent=1),'utf8'); print(len(P),'組を比べた')
