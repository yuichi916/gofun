import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent/'engine'))
import kakunin

def game(root,i,title,url,published=False,**kw):
    g=dict(id=i,source='touroku',url=url,review=dict(title=title,ok_to_publish=True,real_play='遊べた',one_line='x'),**kw)
    (root/'data/games').mkdir(parents=True,exist_ok=True); (root/f'data/games/{i}.json').write_text(json.dumps(g,ensure_ascii=False),'utf8')
    if published: (root/'site/g').mkdir(parents=True,exist_ok=True); (root/f'site/g/{i}.html').write_text('x','utf8')
def load(root,i): return json.loads((root/f'data/games/{i}.json').read_text('utf8'))
def original(g): return dict(mane=False,moto='',why='独自')
def never(g): raise AssertionError('調べなくてよい作品を調べた')

def test_別のリンクの同じ題は保留(tmp_path):
    game(tmp_path,'inseki','隕石おはじき','https://riku-game.com/inseki/',published=True)
    game(tmp_path,'t-new','隕石　おはじき！','https://inseki.riku-game.workers.dev/')
    assert kakunin.check(tmp_path,never)==['t-new']
    g=load(tmp_path,'t-new'); assert g['hidden'] and 'inseki' in g['note']
    assert not load(tmp_path,'inseki').get('hidden')

def test_同じ回に届いた2本は片方だけ通す(tmp_path):
    game(tmp_path,'a','Same Game','https://a.example/'); game(tmp_path,'b','same game','https://b.example/')
    assert kakunin.check(tmp_path,original)==['b']
    assert not load(tmp_path,'a').get('hidden')

def test_まねと判定されたら保留(tmp_path):
    game(tmp_path,'t-copy','生まれた日','https://copy.example/')
    assert kakunin.check(tmp_path,lambda g:dict(mane=True,moto='https://moto.example/',why='同じ題と中身'))==['t-copy']
    g=load(tmp_path,'t-copy'); assert g['hidden'] and 'https://moto.example/' in g['note']

def test_問題なければ通して二度調べない(tmp_path):
    game(tmp_path,'t-ok','ほかにない題','https://ok.example/')
    assert kakunin.check(tmp_path,original)==[]
    assert not load(tmp_path,'t-ok').get('hidden')
    assert kakunin.check(tmp_path,never)==[]

def test_公開済みと運営者と非表示は調べない(tmp_path):
    game(tmp_path,'old','古い作品','https://old.example/',published=True)
    game(tmp_path,'mine','自分の作品','https://me.example/'); g=load(tmp_path,'mine'); g['source']='own'; (tmp_path/'data/games/mine.json').write_text(json.dumps(g),'utf8')
    game(tmp_path,'no','見送り','https://no.example/',hidden=True,note='依頼主の判断')
    assert kakunin.check(tmp_path,never)==[]
    assert load(tmp_path,'no')['note']=='依頼主の判断'

def test_調べに失敗したら出さずに次の回で調べ直す(tmp_path):
    game(tmp_path,'t-err','調べられない','https://err.example/')
    def broken(g): raise RuntimeError('timeout')
    assert kakunin.check(tmp_path,broken)==['t-err']
    assert load(tmp_path,'t-err')['hidden']
    assert kakunin.check(tmp_path,original)==[]
    assert not load(tmp_path,'t-err').get('hidden')
