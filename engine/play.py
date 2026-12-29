# 使い方: python play.py PORT "click 640 360; wait 1000; key ArrowLeft x"
import sys, json, urllib.request
sys.stdout.reconfigure(encoding='utf8')
port, s = sys.argv[1], sys.argv[2]
d = dict(stop=1) if s == 'stop' else dict(cmd=[x.split() for x in s.split(';') if x.strip()])
print(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}', json.dumps(d).encode()), timeout=40).read().decode())
