// どっちを遊びたい？ 動いている2本から、やりたいほうを押すだけ。3回で好みに近い3本を出す。選んだ内容はどこにも送らない
(function () {
  var box = document.getElementById('do'), d = document.getElementById('dd'); if (!box || !d) return;
  var _ = function (s) { return (window.L || {})[s] || s; }, RT = document.documentElement.dataset.rt || '', G = JSON.parse(d.textContent);
  var two = box.querySelector('.dp'), dots = box.querySelectorAll('.dt i'), no = box.querySelector('.dn'), out = document.getElementById('dr');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData), FE = [], GE = [];
  var el = function (t, c, s) { var e = document.createElement(t); if (c) e.className = c; if (s) e.textContent = s; return e; }, m = function (g) { return RT + 'm/' + g.id + '/'; };
  G.forEach(function (g) { g.f.forEach(function (x) { if (FE.indexOf(x) < 0) FE.push(x); }); if (GE.indexOf(g.g) < 0) GE.push(g.g); });
  // 作品を数の並びにする: いそがしさ・考える深さ・気分・種類
  G.forEach(function (g) { g.z = [g.x[0] / 100 * 1.4, g.x[1] / 100 * 1.4].concat(FE.map(function (x) { return g.f.indexOf(x) >= 0 ? .45 : 0; }), GE.map(function (x) { return g.g === x ? .4 : 0; })); });
  var far = function (a, b) { return Math.sqrt(a.reduce(function (s, v, i) { return s + (v - b[i]) * (v - b[i]); }, 0)); };
  var mid = function (A) { return A[0].z.map(function (_, i) { return A.reduce(function (s, g) { return s + g.z[i]; }, 0) / A.length; }); };
  var yes, bad, seen, now, busy, live;
  function pick() {
    // 1回目は正反対の2本。2回目からは、好みの近くで、まだ違いの大きい2本
    var P = G.filter(function (g) { return seen.indexOf(g) < 0; }), best, top = -1e9, c = yes.length ? mid(yes) : null;
    for (var n = 0; n < 160; n++) {
      var a = P[Math.random() * P.length | 0], b = P[Math.random() * P.length | 0]; if (a === b) continue;
      var s = far(a.z, b.z) - (c ? 1.1 * (far(a.z, c) + far(b.z, c)) / 2 : 0) - (a.l ? 0 : .5) - (b.l ? 0 : .5) + Math.random() * .3;
      if (s > top) { top = s; best = [a, b]; }
    }
    return best;
  }
  function show() {
    now = pick(); seen = seen.concat(now); busy = false; two.textContent = '';
    dots.forEach(function (e, i) { e.className = i < yes.length ? 'on' : ''; });
    now.forEach(function (g) {
      var b = el('button', 'db'), p = el('span', 'ph'), i = el('img'); b.type = 'button'; b.style.cssText = g.s;
      i.src = m(g) + g.c + '.webp'; i.alt = ''; i.width = 640; i.height = 360; p.append(i);
      if (!still) { var v = el('video'); v.muted = v.loop = v.playsInline = true; v.setAttribute('playsinline', ''); v.oncanplay = function () { v.classList.add('on'); }; v.dataset.v = m(g) + 'v.mp4'; p.append(v); }
      b.append(p, el('b', '', g.t)); b.onclick = function () { choose(g, b); }; two.append(b);
    });
    play();
  }
  function play() { two.querySelectorAll('video').forEach(function (v) { if (!live) { v.pause(); return; } if (!v.src) v.src = v.dataset.v; v.play().catch(function () {}); }); }
  function choose(g, b) {
    if (busy) return; busy = true; b.classList.add('ok'); two.classList.add('kime');
    yes.push(g); bad = bad.concat(now.filter(function (x) { return x !== g; }));
    dots.forEach(function (e, i) { e.className = i < yes.length ? 'on' : ''; });
    // 入口の「好きそうな作品」にも使う
    try { var S = JSON.parse(localStorage.getItem('gofun_konomi') || '{}') || {}; S[g.id] = Math.min(5, (S[g.id] || 0) + 1); localStorage.setItem('gofun_konomi', JSON.stringify(S)); } catch (e) {}
    setTimeout(function () { two.classList.remove('kime'); if (yes.length < 3) show(); else end(); }, still ? 0 : 420);
  }
  function end() {
    // 平均すると好みがぼやけるので、選んだ1本ごとに、いちばん近い1本を出す
    var c = mid(yes), R = [];
    yes.forEach(function (y) {
      var o = G.filter(function (g) { return yes.indexOf(g) < 0 && bad.indexOf(g) < 0 && !R.some(function (r) { return r.g === g; }); })
        .map(function (g) { return { g: g, y: y, s: far(g.z, y.z) + .15 * far(g.z, c) + (g.l ? 0 : .6) }; }).sort(function (a, b) { return a.s - b.s; });
      if (o[0]) R.push(o[0]);
    });
    out.textContent = ''; var h = el('h3', 'dh', _('この3本が合いそうです')); h.tabIndex = -1; out.append(h);
    var w = el('div', 'grid');
    R.forEach(function (r) {
      var g = r.g, a = el('a', 'item'), p = el('div', 'ph'), i = el('img'), k = el('div', 'cap'), t = el('div'); a.href = 'g/' + g.id + '.html'; a.style.cssText = g.s; a.dataset.v = m(g) + 'v.mp4';
      i.src = m(g) + 't' + g.c + '.webp'; i.alt = ''; i.width = 640; i.height = 360; p.append(i); t.append(el('p', 'why', _('「{t}」を選んだあなたに').replace('{t}', r.y.t)), el('h3', '', g.t), el('p', '', g.p));
      var f = g.f.filter(function (x) { return r.y.f.indexOf(x) >= 0; }).map(_); if (f.length) t.append(el('p', 'why', _('合う所: ') + f.join(_('、'))));
      t.append(el('p', 'why', _('最初の見せ場まで{n}秒').replace('{n}', g.e))); k.append(t); a.append(p, k); w.append(a);
    });
    var y = el('p', 'dy', _('選んだ3本: ')); yes.forEach(function (g, i) { var a = el('a', '', g.t); a.href = 'g/' + g.id + '.html'; if (i) y.append(' / '); y.append(a); });
    var ac = el('p', 'act'), b = el('button', 'go', _('もう一度えらぶ')); b.type = 'button'; b.onclick = function () { start(); box.scrollIntoView({ block: 'center' }); }; ac.append(b);
    out.append(w, y, ac); out.hidden = false; box.hidden = true; two.textContent = ''; h.focus({ preventScroll: true });
    if (out.getBoundingClientRect().top < 0) out.scrollIntoView({ block: 'start' });
  }
  function start() { yes = []; bad = []; seen = []; out.hidden = true; box.hidden = false; show(); }
  no.onclick = function () { if (busy) return; bad = bad.concat(now); if (G.length - seen.length < 8) seen = yes.slice(); show(); };
  // 見えているときだけ動かす
  new IntersectionObserver(function (e) { live = e[e.length - 1].isIntersecting; play(); }, { rootMargin: '120px' }).observe(box);
  start();
})();
