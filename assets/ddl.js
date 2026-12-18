/* DueDateLab UI helpers v2: closes open header menus on outside click or Escape. */
(function () {
  'use strict';
  var menus = document.querySelectorAll('.dl-menu, .dl-burger');
  if (!menus.length) return;
  document.addEventListener('click', function (e) {
    menus.forEach(function (m) { if (m.open && !m.contains(e.target)) m.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    menus.forEach(function (m) { if (m.open) { m.open = false; var s = m.querySelector('summary'); if (s) s.focus(); } });
  });
})();
