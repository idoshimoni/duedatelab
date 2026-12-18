/* Small date tools inside the week guides (2026-12). Each guide shows a
   worked example in static HTML; these forms let a reader substitute their
   own dates. Everything runs on this device with pregnancy-core.js.
   Nothing is saved, sent or put in a URL. */
(function () {
  'use strict';
  var C = window.DDLCore;
  if (!C) return;
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  function d(iso) { return C.localDate(iso); }
  function longDate(iso) { var x = d(iso); return MONTHS[x.getMonth()] + ' ' + x.getDate() + ', ' + x.getFullYear(); }
  function shortDate(iso) { var x = d(iso); return MONTHS[x.getMonth()].slice(0, 3) + ' ' + x.getDate(); }
  function range(a, b) { var ya = d(a).getFullYear(), yb = d(b).getFullYear(); return shortDate(a) + (ya !== yb ? ', ' + ya : '') + ' to ' + shortDate(b) + ', ' + yb; }
  function valid(iso) { return !!iso && !isNaN(C.toDayNum(iso)); }
  function wire(form, run) {
    var err = form.querySelector('.dl-err'), out = form.parentNode.querySelector('.dl-gtool-out');
    function reset() { out.hidden = true; err.textContent = ''; form.querySelectorAll('[aria-invalid]').forEach(function (i) { i.removeAttribute('aria-invalid'); }); }
    form.addEventListener('input', reset);
    form.addEventListener('submit', function (e) {
      e.preventDefault(); reset();
      run(function fail(input, msg) { err.textContent = msg; input.setAttribute('aria-invalid', 'true'); input.focus(); },
          function show(html) { out.textContent = ''; html.forEach(function (line) { var p = document.createElement('p'); if (line[1]) p.className = line[1]; p.textContent = line[0]; out.appendChild(p); }); out.hidden = false; });
    });
  }

  /* Week 11: what week will I be on scan day? */
  var scan = document.getElementById('gt-scan');
  if (scan) wire(scan, function (fail, show) {
    var edd = scan.elements.edd, on = scan.elements.on;
    if (!valid(edd.value)) return fail(edd, 'Choose your estimated due date.');
    if (!valid(on.value)) return fail(on, 'Choose the appointment date.');
    var st = C.status(edd.value, on.value);
    if (!st.started) return fail(on, 'That date is before the start of this timeline.');
    if (st.days > 300) return fail(on, 'That date is more than 42 weeks into this timeline.');
    show([[st.weeks + ' weeks, ' + st.day + (st.day === 1 ? ' day' : ' days') + ' (' + st.weeks + '+' + st.day + ')', 'dl-gtool-big'],
          ['On ' + DAYS[d(on.value).getDay()] + ', ' + longDate(on.value) + ', counted from a due date of ' + longDate(edd.value) + '.']]);
  });

  /* Week 8: why do my dates disagree? */
  var cyc = document.getElementById('gt-cycle');
  if (cyc) wire(cyc, function (fail, show) {
    var lmp = cyc.elements.lmp, cycle = cyc.elements.cycle, n = Number(cycle.value);
    if (!valid(lmp.value)) return fail(lmp, 'Choose the first day of your last period.');
    if (cycle.value === '' || !C.validCycle(n)) return fail(cycle, 'Cycle length should be a whole number from 21 to 45 days.');
    var a = C.eddFromLmp(lmp.value, 28), b = C.eddFromLmp(lmp.value, n), shift = n - 28;
    var lines = [[longDate(b), 'dl-gtool-big'], ['Estimated due date with a ' + n + '-day cycle.']];
    if (shift === 0) lines.push(['A 28-day cycle is the standard assumption, so there is no adjustment.']);
    else lines.push(['With the standard 28-day assumption the date would be ' + longDate(a) + '. Your cycle moves it ' + Math.abs(shift) + (Math.abs(shift) === 1 ? ' day ' : ' days ') + (shift > 0 ? 'later' : 'earlier') + '.']);
    lines.push(['Recorded last period: ' + longDate(lmp.value) + '. Calculated dating start: ' + longDate(C.origin(b)) + '.']);
    show(lines);
  });

  /* Week 16: what dates should I put in my calendar now? */
  var plan = document.getElementById('gt-plan');
  if (plan) {
    var rows = [].slice.call(document.querySelectorAll('#gt-plan-table tbody tr'));
    var cap = document.getElementById('gt-plan-cap');
    wire(plan, function (fail, show) {
      var edd = plan.elements.edd;
      if (!valid(edd.value)) return fail(edd, 'Choose your estimated due date.');
      var o = C.origin(edd.value);
      rows.forEach(function (tr) { var w = +tr.getAttribute('data-week'); tr.querySelector('.gt-dates').textContent = range(C.addDays(o, w * 7), C.addDays(o, w * 7 + 6)); });
      cap.textContent = 'Your dates, from a due date of ' + longDate(edd.value) + '.';
      show([['The table now shows your dates.']]);
    });
    plan.addEventListener('input', function () {
      rows.forEach(function (tr) { tr.querySelector('.gt-dates').textContent = tr.getAttribute('data-example'); });
      cap.textContent = 'Example dates, from a due date of July 13, 2027.';
    });
    var pr = document.getElementById('gt-plan-print');
    if (pr) pr.addEventListener('click', function () { document.documentElement.classList.add('print-plan'); window.print(); setTimeout(function () { document.documentElement.classList.remove('print-plan'); }, 500); });
  }
})();
