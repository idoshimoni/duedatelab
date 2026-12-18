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
/* Contents list: open beside the text on wide screens, collapsed above it on narrow ones. */
(function () {
  var d = document.querySelector('.dl-toc details');
  if (!d || !window.matchMedia) return;
  if (window.matchMedia('(max-width: 1119px)').matches) d.open = false;
})();
/* Calculators: an edit clears the previous answer, so a result on screen
   always matches the inputs beside it. A validation message moves focus
   to the field it is about. */
(function () {
  var form = document.querySelector('#ov-form, #con-form, #pe-form, #cgc-form, #pct-form, #sleep-form, #w2m-form');
  if (!form) return;
  var p = form.id.replace('-form', '');
  var err = document.getElementById(p + '-err');
  function clear() {
    [p + '-result', p + '-visual', p + '-next-steps'].forEach(function (id) {
      var el = document.getElementById(id); if (el) el.classList.add('hidden');
    });
    if (err) { err.textContent = ''; err.removeAttribute('data-field'); }
    form.querySelectorAll('[aria-invalid]').forEach(function (i) { i.removeAttribute('aria-invalid'); });
  }
  form.addEventListener('input', clear);
  form.addEventListener('change', clear);
  if (err) {
    err.setAttribute('role', 'alert');
    form.querySelectorAll('input, select').forEach(function (i) {
      if (i.type !== 'radio' && i.type !== 'checkbox') i.setAttribute('aria-describedby', ((i.getAttribute('aria-describedby') || '') + ' ' + err.id).trim());
    });
    form.addEventListener('submit', function () { err.removeAttribute('data-field'); }, true);
    form.addEventListener('submit', function () {
      setTimeout(function () {
        /* Each validation branch names the field at fault. No guessing. */
        var name = err.textContent ? err.getAttribute('data-field') : null;
        var target = name ? form.elements[name] : null;
        if (target && target.length && !target.tagName) target = target[0];
        if (target && target.focus) { target.setAttribute('aria-invalid', 'true'); target.focus(); }
      }, 0);
    });
  }
})();
