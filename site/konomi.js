// 2回目からの入口。前に来てから増えた作品を、押した反応に近い順に並べる。覚えるのはこの端末の中だけで、どこにも送らない
(function () {
  var d = document.getElementById('nd'), W = document.querySelector('.wall.eight'), T = document.getElementById('nh'); if (!d || !W) return;
  var _ = function (s) { return (window.L || {})[s] || s; }, RT = document.documentElement.dataset.rt || '', G = JSON.parse(d.textContent), S = {}, V = {}, now = Date.now();
  try { S = JSON.parse(localStorage.getItem('gofun_konomi') || '{}') || {}; V = JSON.parse(localStorage.getItem('gofun_kita') || '{}') || {}; } catch (e) { return; }
  // 6時間あいたら、次の訪問として数える
  if (!V.now || now - V.now > 216e5) V = { mae: V.now || 0, now: now }; else V.now = now;
  try { localStorage.setItem('gofun_kita', JSON.stringify(V)); } catch (e) {}
  var L = G.filter(function (g) { return S[g.id] && g.x; }), nw = V.mae ? G.filter(function (g) { return g.a > V.mae; }) : [];
  var far = function (g) { // 小さいほど好みに近い
    if (!g.x || !L.length) return 999; var a = 0, b = 0;
    L.forEach(function (k) { var w = S[k.id], n = g.f.filter(function (x) { return k.f.indexOf(x) >= 0; }).length; a += w * (Math.hypot(g.x[0] - k.x[0], g.x[1] - k.x[1]) - 18 * n); b += w; }); return a / b;
  };
  var by = function (a, b) { return far(a) - far(b) || b.a - a.a; }, R, h;
  if (nw.length) { R = nw.slice().sort(by); h = _(L.length ? '前に来てから{n}本ふえました。好みに近い順です。' : '前に来てから{n}本ふえました。').replace('{n}', nw.length); }
  else if (L.length) { R = G.filter(function (g) { return !S[g.id] && g.x; }).sort(by); h = _('あなたが好きそうな作品'); }
  if (!R || !R.length) return;
  T.textContent = h; W.textContent = '';
  var el = function (t, c, s) { var e = document.createElement(t); if (c) e.className = c; if (s) e.textContent = s; return e; };
  R.slice(0, 8).forEach(function (g) {
    var a = el('a', 'tile item'), p = el('div', 'ph'), i = el('img'), c = el('div', 'tc'); a.href = 'g/' + g.id + '.html'; a.style.cssText = g.s; if (g.v) a.dataset.v = RT + 'm/' + g.id + '/v.mp4';
    i.src = RT + 'm/' + g.id + '/' + g.c + '.webp'; i.alt = ''; i.width = 640; i.height = 360; p.append(i); c.append(el('h3', '', g.t), el('p', '', g.p)); a.append(p, c); W.append(a);
  });
  if (L.length) { var w = document.getElementById('nw'); w.hidden = false; w.querySelector('button').onclick = function () { try { localStorage.removeItem('gofun_konomi'); } catch (e) {} location.reload(); }; }
})();
