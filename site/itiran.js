// 作品一覧のしぼり込み。選んだ条件はアドレスに残るので、そのまま人に渡せる。どこにも送らない
(function () {
  var _ = function (s) { return (window.L || {})[s] || s; };
  var f = document.getElementById('fl'), A = [].slice.call(document.querySelectorAll('.wall.all .tile')), c = document.getElementById('cnt'), z = document.getElementById('zero');
  var H = new URLSearchParams(location.hash.slice(1)), one = function (n) { var e = f.querySelector('[name=' + n + ']:checked'); return e ? e.value : ''; };
  if (H.get('q')) f.elements.q.value = H.get('q');
  [].forEach.call(f.querySelectorAll('[name=g],[name=s],[name=w]'), function (e) { if (H.get(e.name) === e.value) e.checked = true; });
  function go() {
    var q = f.elements.q.value.trim().toLowerCase(), g = one('g'), s = one('s'), w = one('w'), n = 0;
    A.forEach(function (a) { var d = a.dataset, ok = (!g || d.g === g) && (!s || d.s === s) && (!w || d.w === w) && (!q || q.split(/\s+/).every(function (k) { return d.q.indexOf(k) >= 0; })); a.hidden = !ok; if (ok) n++; });
    c.textContent = _('{n}本').replace('{n}', n); z.hidden = n > 0;
    var u = new URLSearchParams(); if (q) u.set('q', q); if (g) u.set('g', g); if (s) u.set('s', s); if (w) u.set('w', w);
    history.replaceState(null, '', String(u) ? '#' + u : location.pathname);
  }
  f.addEventListener('change', function (e) { // 言葉の条件は1つだけ
    if (e.target.name === 'w' && e.target.checked) [].forEach.call(f.querySelectorAll('[name=w]'), function (x) { if (x !== e.target) x.checked = false; });
    go();
  });
  f.elements.q.addEventListener('input', go); f.addEventListener('submit', function (e) { e.preventDefault(); }); go();
})();
