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
    function read(path) {
      return fetch(base + path).then(function (r) {
        if (!r.ok) { throw new Error('Search index unavailable'); }
        return r.json();
      });
    }
    return Promise.all([read('/search-index.json'), read('/dukla-search.json').catch(function () { return []; })])
      .then(function (data) { entries = data[0].concat(data[1]); return entries; });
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
    var he = rows.length === 1 ? 'תוצאה' : 'תוצאות';
    var en = rows.length === 1 ? 'result' : 'results';
    status.textContent = rows.length + ' ' + en + ' · ' + rows.length + ' ' + he;
    if (!rows.length) { out.innerHTML = ''; return; }
    var pages = rows.filter(function (r) { return !!r.t; });
    var names = rows.filter(function (r) { return !r.t; });
    var html = '';
    if (pages.length) {
      html += '<h3>Dukla book and scan pages</h3><ul>';
      pages.slice(0, 200).forEach(function (r) {
        html += '<li><a href="' + esc(base + '/' + r.u) + '">' + esc(r.t) + '</a></li>';
      });
      html += '</ul>';
    }
    if (!names.length) { out.innerHTML = html; return; }
    html += '<table><thead><tr>' +
      '<th scope="col" lang="en">Surname</th>' +
      '<th scope="col" lang="en">Given name</th>' +
      '<th scope="col" lang="en">Year</th>' +
      '<th scope="col" lang="en">Act (karty/pozycyj)</th>' +
      '<th scope="col" lang="en">Scan</th></tr></thead><tbody>';
    names.slice(0, 200).forEach(function (r) {
      html += '<tr><td><a href="' + esc(base + '/' + r.u) + '">' + esc(r.s) + unc(r, 'surname') + '</a></td><td>' + esc(r.g) + unc(r, 'given') +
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
          return (r.t || (r.s + ' ' + r.g)).toLowerCase().indexOf(q) !== -1;
        }));
      }).catch(function () { status.textContent = 'Search index failed to load.'; });
    }, 150);
  });
}());
