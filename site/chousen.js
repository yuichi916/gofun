// きょうの挑戦。日付と作品名から決めるので、毎日ひとりでに替わり、世界じゅうで同じ1本になる（日本時間）
(function () {
  var d = document.getElementById('cd'); if (!d) return;
  var _ = function (s) { return (window.L || {})[s] || s; }, RT = document.documentElement.dataset.rt || '', G = JSON.parse(d.textContent), P = {};
  try { P = JSON.parse(localStorage.getItem('gofun_han') || '{}') || {}; } catch (e) {}
  var day = new Date(Date.now() + 324e5).toISOString().slice(0, 10), h = function (s) { var x = 2166136261; for (var i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 16777619); } x ^= x >>> 15; x = Math.imul(x, 2246822507); return (x ^ x >>> 13) >>> 0; };
  var g = G.reduce(function (a, b) { return h(day + b.id) > h(day + a.id) ? b : a; }), t = document.getElementById('kyou');
  if (t && g) {
    var q = function (s) { return t.querySelector(s); };
    t.style.cssText = g.s; t.href = 'g/' + g.id + '.html#chousen'; t.dataset.v = g.v ? RT + 'm/' + g.id + '/v.mp4' : '';
    q('img').src = RT + 'm/' + g.id + '/' + g.c + '.webp'; q('h3').textContent = g.t; q('.kv').textContent = g.k; q('.kw').textContent = g.w;
  }
  var win = 0, all = 0;
  G.forEach(function (x) {
    var w = P['gofun/han/' + x.id + '/katta'], l = P['gofun/han/' + x.id + '/maketa'], e = document.querySelector('.ks[data-id="' + x.id + '"]'); if (w || l) all++; if (w) win++;
    if (e && (w || l)) { e.textContent = w ? _('勝った') : _('負けた'); e.hidden = false; }
  });
  var s = document.getElementById('seiseki'); if (s && all) { s.textContent = _('あなたの成績: {n}本に挑戦して、{m}勝').replace('{n}', all).replace('{m}', win); s.hidden = false; }
})();
