// ひと押しの反応と、AIの記録への挑戦の結果。ホームページの気持ちスタンプと同じく GoatCounter のイベントで数え、公開カウンタを読む。見張りもサーバーもいらない
// 数の置き場は gofun/han/<作品>/<キー>。キーを変えると数がゼロに戻る。言語が違っても同じ数を使う
(function () {
  var _ = function (s) { return (window.L || {})[s] || s; }, K = 'gofun_han', P;
  function get(k) { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch (e) { return {}; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  P = get(K);
  // 好みは、この端末の中だけに覚える（konomi.js が入口の並びに使う）
  function like(id, n) { var S = get('gofun_konomi'); S[id] = Math.min(5, (S[id] || 0) + n); put('gofun_konomi', S); }
  function show(b, n) { var s = b.querySelector('span'); b.dataset.n = n; s.textContent = n > 0 ? n : ''; }
  function send(p, ok, ng) {
    var i = 0; (function go() {
      var g = window.goatcounter;
      if (g && g.count) { try { g.count({ path: p, title: document.title, event: true }); ok(); } catch (e) { ng(); } return; }
      if (++i < 20) setTimeout(go, 250); else ng();
    })();
  }
  [].forEach.call(document.querySelectorAll('.han[data-id]'), function (f) {
    var m = f.querySelector('[role=status]'), id = f.dataset.id, sh = f.querySelector('.kachi');
    [].forEach.call(f.querySelectorAll('button'), function (b) {
      var k = b.dataset.k, p = 'gofun/han/' + id + '/' + k;
      if (P[p]) { b.setAttribute('aria-pressed', 'true'); if (k === 'katta' && sh) sh.hidden = false; }
      // まだ誰も押していないと 404 が返る。そのときは数字を出さない
      fetch('https://viewsengineer.goatcounter.com/counter/' + encodeURIComponent(p) + '.json').then(function (r) { return r.ok ? r.json() : { count: '0' }; })
        .then(function (j) { var n = +String(j.count).replace(/\D/g, '') || 0; show(b, Math.max(n, b.getAttribute('aria-pressed') === 'true' ? 1 : 0, +b.dataset.n || 0)); }).catch(function () {});
      b.onclick = function () {
        if (b.getAttribute('aria-pressed') === 'true') { m.textContent = _('もう届いています。ありがとうございます。'); return; }
        b.setAttribute('aria-pressed', 'true'); show(b, (+b.dataset.n || 0) + 1);
        send(p, function () {
          P[p] = 1; put(K, P); like(id, k === 'maketa' ? 1 : 2);
          m.textContent = k === 'katta' ? _('おめでとうございます。') : k === 'maketa' ? _('おしい。勝てたら、また押しにきてください。') : _('届きました。作った人の力になります。');
          if (k === 'katta' && sh) sh.hidden = false;
        }, function () { b.setAttribute('aria-pressed', 'false'); show(b, b.dataset.n - 1); m.textContent = _('送れませんでした。通信を確かめて、もう一度押してください。'); });
      };
    });
  });
  var a = document.querySelector('[data-goatcounter-click^="asobu-"]'); if (a) a.addEventListener('click', function () { like(a.dataset.goatcounterClick.slice(6), 1); });
})();
