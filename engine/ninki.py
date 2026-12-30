# 人が押した反応（面白かった・またやりたい・雰囲気が好き・応援してる）の数を、GoatCounter の公開カウンタから集める。AI の点は使わない
# python engine/ninki.py → data/ninki.json。毎日の自動運転が呼ぶ。読めなかった分は前の数を残す
import json,pathlib,re,time,urllib.request,urllib.error,urllib.parse,concurrent.futures as cf,sys
sys.stdout.reconfigure(encoding='utf8'); R=pathlib.Path(__file__).parent.parent; P=R/'data/ninki.json'; KEYS=('omoshiroi','mata','suki','ouen')
old=json.loads(P.read_text('utf8')) if P.exists() else {}
def get(a):
    i,k=a; u='https://viewsengineer.goatcounter.com/counter/'+urllib.parse.quote(f'gofun/han/{i}/{k}',safe='')+'.json'
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'gofun-ninki'}),timeout=15) as r: v=int(re.sub(r'\D','',str(json.load(r)['count'])) or 0); break
        except urllib.error.HTTPError as e:
            if e.code==404: v=0; break # まだ誰も押していない
            time.sleep(5*(n+1))
        except Exception: time.sleep(2)
    else: return i,k,None
    time.sleep(.1); return i,k,v
if __name__=='__main__':
    ids=[g['id'] for f in sorted((R/'data/games').glob('*.json')) for g in [json.loads(f.read_text('utf8'))] if g.get('review') and not g.get('hidden') and g.get('source')!='own']
    out={}; ng=0
    with cf.ThreadPoolExecutor(6) as x:
        for i,k,v in x.map(get,[(i,k) for i in ids for k in KEYS]):
            if v is None: ng+=1; v=old.get(i,{}).get(k,0)
            if v: out.setdefault(i,{})[k]=v
    P.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8'); print(len(ids),'作品を見た。反応のある作品',len(out),'合計',sum(sum(v.values()) for v in out.values()),'読めなかった',ng)
