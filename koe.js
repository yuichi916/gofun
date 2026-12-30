// 遊んだ人の感想を送る。登録と同じ Google フォームへ直接送る。運営者の合言葉は端末にだけ覚え、取り込むときに手元で照らす
(function () {
  var _ = function (s) { return (window.L || {})[s] || s; };
  var URL_ = 'https://docs.google.com/forms/d/e/1FAIpQLSd0WUokcR0niZOxNHjgecKuNDGaL8Kq4KslaOXOQZLczzbx8w/formResponse';
  var f = document.getElementById('kf'), m = document.getElementById('kmsg'), t0 = Date.now(), b = f.querySelector('button'), me = '';
  try {
    var k = new URLSearchParams(location.hash.slice(1)).get('me');
    if (k !== null) { if (k) localStorage.setItem('gofun_me', k); else localStorage.removeItem('gofun_me'); history.replaceState(null, '', location.pathname); }
    me = localStorage.getItem('gofun_me') || '';
  } catch (e) {}
  if (me) { b.textContent = _('運営者の感想として送る'); f.elements.name.closest('label').hidden = true; }
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var t = f.elements.text.value.trim(), n = f.elements.name.value.trim();
    if (f.elements.site.value) { m.textContent = _('受け取りました。'); return; }
    if (t.length < 5) { m.textContent = _('感想を5文字以上で書いてください。'); f.elements.text.focus(); return; }
    if (Date.now() - t0 < 3000) { m.textContent = _('まだ送っていません。もう一度押してください。'); return; }
    var p = new URLSearchParams();
    p.set('entry.692179555', '頼みたいこと');
    p.set('entry.1718590606', '【初見感想】\n作品: ' + f.dataset.id + '\n名前: ' + n + '\n合言葉: ' + me + '\n感想:\n' + t);
    p.set('entry.137694437', 'なし'); p.set('entry.1150882893', 'いいえ');
    b.disabled = true; m.textContent = _('送っています…');
    fetch(URL_, { method: 'POST', mode: 'no-cors', body: p }).then(function () { f.elements.text.value = ''; m.textContent = _('受け取りました。ふだんは翌朝の更新で載ります。ありがとうございます。'); })
      .catch(function () { m.textContent = _('送れませんでした。通信を確かめて、もう一度押してください。'); }).then(function () { b.disabled = false; });
  });
})();
