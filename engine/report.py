# 作った人だけに渡すメモ: python engine/report.py <id> → reports/<id>.html（1枚で完結。公開しない）
import json,sys,pathlib,html,base64
ROOT=pathlib.Path(__file__).parent.parent; sys.stdout.reconfigure(encoding='utf8'); h=html.escape
i=sys.argv[1]; g=json.loads((ROOT/f'data/games/{i}.json').read_text('utf8')); r=g['review']; T=r['times']; D=ROOT/'runs'/i/'shots'; M=[ROOT/'pending'/i,ROOT/'site/m'/i]
A=[x for x in (json.loads(p.read_text('utf8')) for p in (ROOT/'data/games').glob('*.json')) if x.get('traits') and x['source']!='own']
mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
def pic(n):
    for f in [D/f'{n:03d}.jpg',*[m/f'{n:03d}.webp' for m in M]]:
        if f.exists(): return f'<img src="data:image/{"jpeg" if f.suffix==".jpg" else "webp"};base64,{base64.b64encode(f.read_bytes()).decode()}">'
    return ''
row=lambda x,k='':f'<section><h3>{mm(T[x["shot"]-1]) if 1<=x["shot"]<=len(T) else ""}　{k}</h3><p>{h(x["text"])}</p>{pic(x["shot"])}</section>'
W=[(x,k) for x,k in zip(r['stuck'],g['traits']['stuck_kinds'] if g.get('traits') else ['']*99) if x['cause']!='AIの限界']; L=[x for x in r['stuck'] if x['cause']=='AIの限界']
f=T[g['traits']['first_shot']-1] if g.get('traits') else 0; fs=sorted(x['review']['times'][x['traits']['first_shot']-1] for x in A)
o=ROOT/'reports'; o.mkdir(exist_ok=True); o=o/f'{i}.html'
o.write_text(f'''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{h(r["title"])} 初めて触った記録</title><style>body{{max-width:760px;margin:0 auto;padding:30px 20px 80px;background:#f3efe4;color:#26231d;font:17px/1.9 "BIZ UDPGothic","Hiragino Sans",sans-serif}}h1{{font-size:30px;line-height:1.5}}h2{{margin-top:54px;border-bottom:2px solid}}h3{{margin:34px 0 0;color:#c8321f}}img{{width:100%;border:8px solid #fff;box-shadow:0 2px 8px #0003}}</style>
<h1>{h(r["title"])}<br>初めて触った記録</h1><p>このメモは作った方だけにお渡ししています。サイトには載せていません。文章も画面も、自由に使ってください。</p>
<h2>直すと効きそうな所</h2>{"".join(row(x,h(k)) for x,k in W) or "<p>作品の側で迷った所は、今回はありませんでした。</p>"}
<h2>よかった所</h2>{"".join(row(x) for x in r["good"])}
{"" if f else "<!--"}<h2>面白い場面が最初に出るまで</h2><p><b>{f:.0f}秒</b>。同じ条件で遊んだ{len(A)}本のうち、早いほうから{1+sum(x<f for x in fs)}番目です。ゲームの中の時計で数えています。</p>{"" if f else "-->"}
<h2>どこまで遊んだか</h2><p>{h(r["how_far"])}</p><p>確かめていないこと: {h(r["limits"])}</p>
{"<h2>参考: 遊んだ側の都合でできなかったこと</h2><p>AIが遊んだための制約で、作品の問題ではなさそうです。</p><ul>"+"".join(f"<li>{h(x['text'])}</li>" for x in L)+"</ul>" if L else ""}
<p>AIが画面を見て1回遊んだ記録です。人が遊ぶと違う所で迷うこともあります。</p></html>''','utf8'); print(o,o.stat().st_size//1024,'KB')
