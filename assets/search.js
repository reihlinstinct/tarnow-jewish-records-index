(function () {
  'use strict';
  var box = document.getElementById('name-search-box');
  if (!box) { return; }
  var status = document.getElementById('name-search-status');
  var out = document.getElementById('search-results');
  var entries = null;
  var base = (document.querySelector('script[src$="search.js"]') || {}).src || '';
  base = base.replace(/\/assets\/search\.js.*$/, '');

  function load() {
    if (entries) { return Promise.resolve(entries); }
    return fetch(base + '/search-index.json').then(function (r) { return r.json(); })
      .then(function (data) { entries = data; return entries; });
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function unc(r, field) {
    var fields = (r.x || '').split(' ');
    return fields.indexOf(field) !== -1 ? ' [?]' : '';
  }

  function render(query, rows) {
    var he = 'תוצאות', en = 'results';
    status.textContent = rows.length + ' ' + en + ' · ' + rows.length + ' ' + he;
    if (!rows.length) { out.innerHTML = ''; return; }
    var html = '<table><thead><tr>' +
      '<th scope="col" lang="en">Surname</th>' +
      '<th scope="col" lang="en">Given name</th>' +
      '<th scope="col" lang="en">Year</th>' +
      '<th scope="col" lang="en">Act (karty/pozycyj)</th>' +
      '<th scope="col" lang="en">Scan</th></tr></thead><tbody>';
    rows.slice(0, 200).forEach(function (r) {
      html += '<tr><td><a href="' + esc(r.u) + '">' + esc(r.s) + unc(r, 'surname') + '</a></td><td>' + esc(r.g) + unc(r, 'given') +
        '</td><td>' + esc(r.y) + '</td><td>' + esc(r.k) + unc(r, 'karty') + '/' + esc(r.p) + unc(r, 'pozycyj') +
        '</td><td><a href="' + esc(r.o) + '" lang="en">scan ' + esc(r.n) + '</a></td></tr>';
    });
    out.innerHTML = html + '</tbody></table>';
  }

  var timer = null;
  box.addEventListener('input', function () {
    var q = box.value.trim().toLowerCase();
    if (timer) { clearTimeout(timer); }
    if (q.length < 2) { out.innerHTML = ''; status.textContent = ''; return; }
    timer = setTimeout(function () {
      load().then(function (data) {
        render(q, data.filter(function (r) {
          return (r.s + ' ' + r.g).toLowerCase().indexOf(q) !== -1;
        }));
      }).catch(function () { status.textContent = 'Search index failed to load.'; });
    }, 150);
  });
}());
