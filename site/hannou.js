// ひと押しの反応。ホームページの気持ちスタンプと同じく GoatCounter のイベントで数え、公開カウンタを読む。見張りもサーバーもいらない
// 数の置き場は gofun/han/<作品>/<キー>。キーを変えると数がゼロに戻る。言語が違っても同じ数を使う
(function () {
  var _ = function (s) { return (window.L || {})[s] || s; };
  var f = document.getElementById('han'), m = document.getElementById('hmsg'), K = 'gofun_han', P;
  if (!f) return;
  try { P = JSON.parse(localStorage.getItem(K) || '{}') || {}; } catch (e) { P = {}; }
  function show(b, n) { var s = b.querySelector('span'); b.dataset.n = n; s.textContent = n > 0 ? n : ''; }
  function send(p, ok, ng) {
    var i = 0; (function go() {
      var g = window.goatcounter;
      if (g && g.count) { try { g.count({ path: p, title: document.title, event: true }); ok(); } catch (e) { ng(); } return; }
      if (++i < 20) setTimeout(go, 250); else ng();
    })();
  }
  [].forEach.call(f.querySelectorAll('button'), function (b) {
    var p = 'gofun/han/' + f.dataset.id + '/' + b.dataset.k;
    if (P[p]) b.setAttribute('aria-pressed', 'true');
    // まだ誰も押していないと 404 が返る。そのときは数字を出さない
    fetch('https://viewsengineer.goatcounter.com/counter/' + encodeURIComponent(p) + '.json').then(function (r) { return r.ok ? r.json() : { count: '0' }; })
      .then(function (j) { var n = +String(j.count).replace(/\D/g, '') || 0; show(b, Math.max(n, b.getAttribute('aria-pressed') === 'true' ? 1 : 0, +b.dataset.n || 0)); }).catch(function () {});
    b.onclick = function () {
      if (b.getAttribute('aria-pressed') === 'true') { m.textContent = _('もう届いています。ありがとうございます。'); return; }
      b.setAttribute('aria-pressed', 'true'); show(b, (+b.dataset.n || 0) + 1);
      send(p, function () { P[p] = 1; try { localStorage.setItem(K, JSON.stringify(P)); } catch (e) {} m.textContent = _('届きました。作った人の力になります。'); },
        function () { b.setAttribute('aria-pressed', 'false'); show(b, b.dataset.n - 1); m.textContent = _('送れませんでした。通信を確かめて、もう一度押してください。'); });
    };
  });
})();
