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
    if (err) err.textContent = '';
    form.querySelectorAll('[aria-invalid]').forEach(function (i) { i.removeAttribute('aria-invalid'); });
  }
  form.addEventListener('input', clear);
  form.addEventListener('change', clear);
  if (err) {
    err.setAttribute('role', 'alert');
    form.querySelectorAll('input, select').forEach(function (i) {
      if (i.type !== 'radio' && i.type !== 'checkbox') i.setAttribute('aria-describedby', ((i.getAttribute('aria-describedby') || '') + ' ' + err.id).trim());
    });
    form.addEventListener('submit', function () {
      setTimeout(function () {
        var msg = (err.textContent || '').toLowerCase();
        if (!msg) return;
        var fields = [].slice.call(form.querySelectorAll('input:not([type=radio]):not([type=checkbox]), select')).filter(function (i) { return i.offsetParent !== null; });
        var target = null;
        fields.forEach(function (i) { if (!target && i.value === '') target = i; });
        if (!target) fields.forEach(function (i) {
          var lab = form.querySelector('label[for="' + i.id + '"]');
          var word = lab ? lab.textContent.toLowerCase().split(/[\s(]/)[0] : '';
          if (!target && word && msg.indexOf(word) !== -1) target = i;
        });
        target = target || fields[0];
        if (target) { target.setAttribute('aria-invalid', 'true'); target.focus(); }
      }, 0);
    });
  }
})();
