// 登録: 依頼フォームと同じ Google フォームへ直接送る。サーバーは持たない
(function () {
  var _ = function (s) { return (window.L || {})[s] || s; };
  var URL_ = 'https://docs.google.com/forms/d/e/1FAIpQLSd0WUokcR0niZOxNHjgecKuNDGaL8Kq4KslaOXOQZLczzbx8w/formResponse';
  var f = document.getElementById('f'), m = document.getElementById('msg'), t0 = Date.now(), b = f.querySelector('button');
  [].forEach.call(f.elements.mou, function (r) { r.onchange = function () { document.getElementById('mh').hidden = !f.elements.mou.value; }; });
  if (location.hash === '#odai') f.elements.odai.checked = true;
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var v = {}; ['url', 'name', 'x', 'web', 'pr', 'contact', 'site', 'seek'].forEach(function (k) { v[k] = f.elements[k].value.trim(); });
    if (v.site) { m.textContent = _('受け取りました。'); return; }
    var u; try { u = new URL(v.url); } catch (e) {}
    if (!u || u.protocol !== 'https:' || u.hostname.indexOf('.') < 0) { m.textContent = _('https:// から始まる、作品のアドレスを入れてください。'); f.elements.url.focus(); return; }
    var x = v.x.replace(/^(https?:\/\/)?((www|mobile)\.)?(x|twitter)\.com\//i, '').replace(/^[@＠]/, '').replace(/[\/?#].*$/, '');
    if (v.x && !/^\w{1,15}$/.test(x)) { m.textContent = _('X は @ID の形で入れてください。空でもかまいません。'); f.elements.x.focus(); return; }
    var w = ''; if (v.web) { try { w = new URL(/^https?:\/\//i.test(v.web) ? v.web : 'https://' + v.web); } catch (e) {}
      if (!w || !/^https?:$/.test(w.protocol) || w.hostname.indexOf('.') < 0) { m.textContent = _('Webサイトのアドレスを確かめてください。空でもかまいません。'); f.elements.web.focus(); return; } }
    if (!f.elements.ok.checked) { m.textContent = _('載せてよいか、チェックを入れてください。'); f.elements.ok.focus(); return; }
    if (Date.now() - t0 < 3000) { m.textContent = _('まだ送っていません。もう一度「送る」を押してください。'); return; }
    var p = new URLSearchParams();
    p.set('entry.692179555', '頼みたいこと');
    p.set('entry.1718590606', '【初見登録】\nURL: ' + u.href + '\n種類: ' + (f.elements.kind.value === 'service' ? 'サービス' : 'ゲーム') + '\n名前: ' + v.name + '\nX: ' + x + '\nサイト: ' + (w ? w.href : '') + '\n言語: ' + document.documentElement.lang + '' + (f.elements.mou.value ? '\n今回: もう一度' : '') + (f.elements.odai.checked ? '\nお題: はい' : '') + (v.seek ? '\nさがしている人: ' + v.seek : '') + '\n掲載に同意: はい' + (v.pr ? '\n作った人から:\n' + v.pr : ''));
    p.set('entry.137694437', v.contact || 'なし');
    p.set('entry.1150882893', 'いいえ');
    if (v.name) p.set('entry.2142079161', v.name);
    b.disabled = true; m.textContent = _('送っています…');
    fetch(URL_, { method: 'POST', mode: 'no-cors', body: p }).then(function () {
      f.reset(); document.getElementById('mh').hidden = true; m.textContent = _('受け取りました。順番に遊んで、ページを作ります。');
    }).catch(function () { m.textContent = _('送れませんでした。通信を確かめて、もう一度押してください。'); }).then(function () { b.disabled = false; });
  });
})();
