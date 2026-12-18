/* Pregnancy calendar and date calculator (2026-12).
   Uses pregnancy-core.js for every date. Nothing typed here is sent
   anywhere or put in a URL. A saved due date (opt-in, set on the due date
   calculator) is read to prefill the field; these pages never write it. */
(function () {
  'use strict';
  var C = window.DDLCore;
  if (!C) return;
  function $(id) { return document.getElementById(id); }
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  function d(iso) { return C.localDate(iso); }
  function longDate(iso) { var x = d(iso); return MONTHS[x.getMonth()] + ' ' + x.getDate() + ', ' + x.getFullYear(); }
  function shortDate(iso) { var x = d(iso); return MONTHS[x.getMonth()].slice(0, 3) + ' ' + x.getDate(); }
  function range(a, b) { var ya = d(a).getFullYear(), yb = d(b).getFullYear(); return shortDate(a) + (ya !== yb ? ', ' + ya : '') + ' to ' + shortDate(b) + ', ' + yb; }
  function saved() {
    try {
      var a = JSON.parse(window.localStorage.getItem('ddl_anchor_v1') || 'null');
      if (!a || a.v !== 1 || !C.isIso(a.edd) || !C.isIso(a.savedAt)) return null;
      if (C.diffDays(C.todayIso(), a.savedAt) >= 300) return null;
      return a.edd;
    } catch (e) { return null; }
  }
  function valid(iso) { return !!iso && !isNaN(C.toDayNum(iso)); }
  function fail(input, err, msg) { err.textContent = msg; input.setAttribute('aria-invalid', 'true'); input.focus(); }
  function ok(input, err) { err.textContent = ''; input.removeAttribute('aria-invalid'); }

  /* ---------- Calendar page ---------- */
  var calForm = $('cal-form');
  if (calForm) {
    var eddIn = $('cal-edd'), calErr = $('cal-err'), out = $('cal-out'), status = $('cal-status');
    var rows = [].slice.call(document.querySelectorAll('#cal-table tbody tr'));
    var lastEdd = null;
    var s = saved(); if (s) { eddIn.value = s; $('cal-saved-note').hidden = false; }
    function clear() {
      lastEdd = null; out.hidden = true; status.textContent = '';
      document.documentElement.classList.remove('cal-personal');
      rows.forEach(function (tr) { tr.classList.remove('is-now'); tr.querySelector('.cal-dates').textContent = ''; });
    }
    eddIn.addEventListener('input', function () { ok(eddIn, calErr); clear(); });
    calForm.addEventListener('submit', function (e) {
      e.preventDefault(); ok(eddIn, calErr);
      var edd = eddIn.value;
      if (!valid(edd)) return fail(eddIn, calErr, 'Choose your estimated due date.');
      var ms = C.milestones(edd), st = C.status(edd, C.todayIso());
      lastEdd = edd;
      rows.forEach(function (tr) {
        var w = +tr.getAttribute('data-week');
        tr.querySelector('.cal-dates').textContent = range(C.addDays(ms.origin, w * 7), C.addDays(ms.origin, w * 7 + 6));
        tr.classList.toggle('is-now', st.started && st.days < 301 && st.weeks === w);
      });
      $('cal-due').textContent = DAYS[d(edd).getDay()] + ', ' + longDate(edd);
      $('cal-t2').textContent = longDate(ms.trimester2);
      $('cal-t3').textContent = longDate(ms.trimester3);
      $('cal-ft').textContent = range(ms.fullTermStart, ms.fullTermEnd);
      document.documentElement.classList.add('cal-personal');
      out.hidden = false;
      status.textContent = 'Calendar updated for a due date of ' + longDate(edd) + '.';
    });
    $('cal-print').addEventListener('click', function () { window.print(); });
    $('cal-ics').addEventListener('click', function () {
      if (!lastEdd) return;
      var ms = C.milestones(lastEdd), discreet = $('cal-discreet').checked;
      var ev = [
        ['Second trimester starts (14 weeks 0 days)', ms.trimester2],
        ['Third trimester starts (28 weeks 0 days)', ms.trimester3],
        ['Early term starts (37 weeks 0 days)', ms.earlyTermStart],
        ['Full term starts (39 weeks 0 days)', ms.fullTermStart],
        ['Estimated due date (40 weeks 0 days)', lastEdd]
      ];
      function ymd(iso) { return iso.replace(/-/g, ''); }
      var stamp = ymd(C.todayIso()) + 'T000000Z';
      var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:' + (discreet ? '-//Calendar//Dates//EN' : '-//DueDateLab//Pregnancy calendar//EN'), 'CALSCALE:GREGORIAN'];
      ev.forEach(function (x, i) {
        lines.push('BEGIN:VEVENT', 'UID:' + (discreet ? 'd-' : 'ddl-') + i + '-' + ymd(x[1]) + (discreet ? '@local' : '@duedatelab.com'), 'DTSTAMP:' + stamp,
          'DTSTART;VALUE=DATE:' + ymd(x[1]), 'DTEND;VALUE=DATE:' + ymd(C.addDays(x[1], 1)),
          'SUMMARY:' + (discreet ? 'Milestone ' + (i + 1) : x[0]),
          'DESCRIPTION:' + (discreet ? 'Planning date.' : 'An estimate for planning\\, not a prediction.'),
          'TRANSP:TRANSPARENT', 'END:VEVENT');
      });
      lines.push('END:VCALENDAR');
      var blob = new Blob([lines.join('\r\n') + '\r\n'], { type: 'text/calendar' });
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = discreet ? 'dates.ics' : 'pregnancy-dates.ics';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      status.textContent = 'Calendar file downloaded with five dates.';
    });
  }

  /* ---------- Date calculator page ---------- */
  var dcForm = $('dc-form');
  if (dcForm) {
    var dcEdd = $('dc-edd'), dcErr = $('dc-err'), dcOut = $('dc-out'), dcStatus = $('dc-status');
    var s2 = saved(); if (s2) { dcEdd.value = s2; $('dc-saved-note').hidden = false; }
    var fW = $('dc-field-week'), fD = $('dc-field-date');
    function mode() { return dcForm.querySelector('input[name="q"]:checked').value; }
    function sync() { fW.hidden = mode() !== 'week'; fD.hidden = mode() !== 'date'; dcOut.hidden = true; dcStatus.textContent = ''; dcErr.textContent = ''; }
    dcForm.querySelectorAll('input[name="q"]').forEach(function (r) { r.addEventListener('change', sync); });
    dcForm.addEventListener('input', function (e) { if (e.target.name !== 'q') { dcOut.hidden = true; dcStatus.textContent = ''; } });
    window.addEventListener('pageshow', function () { setTimeout(sync, 0); });
    sync();
    dcForm.addEventListener('submit', function (e) {
      e.preventDefault();
      [dcEdd, $('dc-week'), $('dc-day'), $('dc-date')].forEach(function (i) { i.removeAttribute('aria-invalid'); }); dcErr.textContent = '';
      var edd = dcEdd.value;
      if (!valid(edd)) return fail(dcEdd, dcErr, 'Choose your estimated due date.');
      var ms = C.milestones(edd), big, sub;
      if (mode() === 'week') {
        var wv = $('dc-week').value, dv = $('dc-day').value, w = Number(wv), dd = Number(dv);
        if (wv === '' || w !== Math.floor(w) || w < 0 || w > 42) return fail($('dc-week'), dcErr, 'Weeks should be a whole number from 0 to 42.');
        if (dv === '' || dd !== Math.floor(dd) || dd < 0 || dd > 6) return fail($('dc-day'), dcErr, 'Days should be a whole number from 0 to 6.');
        var on = C.addDays(ms.origin, w * 7 + dd);
        big = DAYS[d(on).getDay()] + ', ' + longDate(on);
        sub = w + ' weeks, ' + dd + (dd === 1 ? ' day' : ' days') + ' falls on this date. Week ' + w + ' runs ' + range(C.addDays(ms.origin, w * 7), C.addDays(ms.origin, w * 7 + 6)) + '.';
      } else {
        var on2 = $('dc-date').value;
        if (!valid(on2)) return fail($('dc-date'), dcErr, 'Choose the date you want to check.');
        var st = C.status(edd, on2);
        if (!st.started) { big = 'Before the dating start'; sub = 'This timeline starts on ' + longDate(ms.origin) + ', which is the due date minus 280 days.'; }
        else {
          big = st.weeks + (st.weeks === 1 ? ' week, ' : ' weeks, ') + st.day + (st.day === 1 ? ' day' : ' days');
          var tri = ['', 'First trimester', 'Second trimester', 'Third trimester'][st.trimester];
          sub = 'On ' + DAYS[d(on2).getDay()] + ', ' + longDate(on2) + '. ' + (st.days > 280 ? 'This is ' + (st.days - 280) + ' days past the estimated due date.' : tri + ', ' + (280 - st.days) + ' days before the estimated due date.');
        }
      }
      $('dc-big').textContent = big; $('dc-sub').textContent = sub; dcOut.hidden = false;
      dcStatus.textContent = big + '. ' + sub;
    });
  }

  /* ---------- Week explorer hub: show the visitor's dates if they saved them ---------- */
  var hub = $('wk-explorer');
  if (hub) {
    var e2 = saved();
    if (e2) {
      var ms2 = C.milestones(e2), st2 = C.status(e2, C.todayIso());
      hub.querySelectorAll('li[data-week]').forEach(function (li) {
        var w = +li.getAttribute('data-week'), slot = li.querySelector('.wk-dates');
        slot.textContent = range(C.addDays(ms2.origin, w * 7), C.addDays(ms2.origin, w * 7 + 6));
        if (st2.started && st2.weeks === w && st2.days < 294) { li.classList.add('is-now'); slot.textContent = 'This week for you · ' + slot.textContent; }
      });
      $('wk-saved-note').hidden = false;
    }
  }
})();
