/* Due Date Calculator, homepage (v2, 2026-12).
   All date logic lives in pregnancy-core.js. This file reads the form,
   renders the result panel, and handles the optional "remember" record.
   Nothing typed here is sent anywhere. Analytics, when the visitor has
   accepted it, receives only the fixed tool name, never a date. */
(function () {
  'use strict';
  var form = document.getElementById('dd-form');
  var C = window.DDLCore;
  if (!form || !C) return;
  function $(id) { return document.getElementById(id); }
  var NOTES = {"4": "a poppy seed", "5": "a sesame seed", "6": "a lentil", "7": "a blueberry", "8": "a raspberry", "9": "a cherry", "10": "a strawberry", "11": "a fig", "12": "a plum", "13": "a pea pod", "14": "a lemon", "15": "an apple", "16": "an avocado", "17": "a pear", "18": "a sweet potato", "19": "a mango", "20": "a banana", "21": "a carrot", "22": "a papaya", "23": "a grapefruit", "24": "an ear of corn", "25": "a cauliflower", "26": "a head of lettuce", "27": "a cabbage", "28": "an eggplant", "29": "a butternut squash", "30": "a large cabbage", "31": "a coconut", "32": "a napa cabbage", "33": "a pineapple", "34": "a cantaloupe", "35": "a honeydew melon", "36": "a head of romaine lettuce", "37": "a bunch of Swiss chard", "38": "a leek", "39": "a mini watermelon", "40": "a small pumpkin", "41": "a small pumpkin"};
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  function parts(iso) { return C.localDate(iso); }
  function longDate(iso) { var d = parts(iso); return MONTHS[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear(); }
  function shortDate(iso) { var d = parts(iso); return MONTHS[d.getMonth()].slice(0, 3) + ' ' + d.getDate(); }
  function range(a, b) { return shortDate(a) + ' to ' + shortDate(b) + ', ' + parts(b).getFullYear(); }

  var fields = { lmp: $('dd-field-lmp'), conception: $('dd-field-conc'), duedate: $('dd-field-dd') };
  var inputs = { lmp: $('dd-lmp'), conception: $('dd-conc'), duedate: $('dd-dd') };
  var cycleField = $('dd-field-cycle'), cycleInput = $('dd-cycle');
  var err = $('dd-err'), submit = $('dd-submit');
  var example = $('dd-example'), result = $('dd-result');

  function mode() { return form.querySelector('input[name="mode"]:checked').value; }
  function clearErr() {
    err.textContent = '';
    [inputs.lmp, inputs.conception, inputs.duedate, cycleInput].forEach(function (i) { i.removeAttribute('aria-invalid'); });
  }
  function showExample() { result.hidden = true; example.hidden = false; }
  function setMode() {
    var m = mode();
    Object.keys(fields).forEach(function (k) { fields[k].hidden = k !== m; });
    cycleField.hidden = m !== 'lmp';
    submit.textContent = m === 'duedate' ? 'Show my timeline' : 'Calculate due date';
    clearErr(); showExample();
  }
  form.querySelectorAll('input[name="mode"]').forEach(function (r) { r.addEventListener('change', setMode); });
  /* Editing an input clears a stale result so the panel never shows dates
     that no longer match the form. */
  [inputs.lmp, inputs.conception, inputs.duedate, cycleInput].forEach(function (i) {
    i.addEventListener('input', function () { clearErr(); if (!result.hidden) showExample(); });
  });
  setMode();
  /* Back and Forward can restore a different radio and old values without a
     change event. Keep the visible fields on the method actually checked. */
  function inSync() { return !fields[mode()].hidden; }
  window.addEventListener('pageshow', function () {
    [0, 250].forEach(function (t) { setTimeout(function () { if (!inSync()) setMode(); }, t); });
  });

  function fail(input, msg) {
    err.textContent = msg;
    input.setAttribute('aria-invalid', 'true');
    input.focus();
  }

  /* Optional saving: one record, this browser only, opt-in, 300 days. */
  var KEY = 'ddl_anchor_v1', lastEdd = null;
  var remember = $('dd-remember'), rememberNote = $('dd-remember-note');
  var savedBar = $('dd-saved'), forget = $('dd-forget');
  function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { window.localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function lsDel(k) { try { window.localStorage.removeItem(k); } catch (e) {} }
  lsDel('ddl_lmp');
  function readAnchor() {
    try {
      var a = JSON.parse(lsGet(KEY) || 'null');
      if (!a || a.v !== 1 || !C.isIso(a.edd) || !C.isIso(a.savedAt)) return null;
      if (C.diffDays(C.todayIso(), a.savedAt) >= 300) { lsDel(KEY); return null; }
      return a;
    } catch (e) { return null; }
  }
  function syncSaved() {
    var has = !!readAnchor();
    savedBar.hidden = !has;
    remember.checked = has;
  }
  remember.addEventListener('change', function () {
    if (remember.checked && lastEdd) {
      if (!lsSet(KEY, JSON.stringify({ v: 1, edd: lastEdd, savedAt: C.todayIso() }))) {
        rememberNote.textContent = 'This browser is blocking storage, so your dates cannot be saved here. The calculator still works; nothing was stored.';
      }
    } else { lsDel(KEY); }
    syncSaved();
  });
  forget.addEventListener('click', function () { lsDel(KEY); syncSaved(); });

  var shown = false;
  function track() {
    if (shown || typeof window.gtag !== 'function') return;
    shown = true;
    try { window.gtag('event', 'due_date_result_shown', { tool: 'due-date' }); } catch (e) {}
  }

  function render(edd, basis, announce) {
    var today = C.todayIso();
    var st = C.status(edd, today), ms = C.milestones(edd);
    lastEdd = edd;
    $('dd-day').textContent = DAYS[parts(edd).getDay()];
    $('dd-big').textContent = longDate(edd);
    $('dd-sub').textContent = basis;

    var along = $('dd-along'), tri = $('dd-tri'), fruit = $('dd-fruit'), fine = $('dd-fruit-fine'), illo = $('dd-illo');
    var wkLink = $('dd-week-link');
    var triNames = ['', 'First trimester', 'Second trimester', 'Third trimester'];
    if (!st.started) {
      along.textContent = 'Not started yet';
      tri.textContent = 'This timeline starts on ' + longDate(ms.origin) + '.';
    } else if (st.days >= 294) {
      along.textContent = 'Past 42 weeks';
      tri.textContent = 'This due date was ' + (st.days - 280) + ' days ago.';
    } else {
      along.textContent = st.weeks + (st.weeks === 1 ? ' week, ' : ' weeks, ') + st.day + (st.day === 1 ? ' day' : ' days');
      var term = { 'early-term': ', early term', 'full-term': ', full term', 'late-term': ', late term' }[st.term] || '';
      tri.textContent = triNames[st.trimester] + term + (st.pastDue ? '. Past the estimated due date.' : '');
    }
    var wk = st.weeks;
    var hasFruit = st.started && st.days < 294 && wk >= 4 && wk <= 41;
    illo.hidden = !hasFruit; fruit.hidden = !hasFruit; fine.hidden = !hasFruit;
    if (hasFruit) {
      illo.src = '/assets/weeks/week-' + (wk < 10 ? '0' : '') + wk + '.webp';
      fruit.textContent = 'About the size of ' + NOTES[wk];
    }
    if (hasFruit && wk <= 17) {
      wkLink.href = '/pregnancy/week-by-week/' + wk + '-weeks-pregnant/';
      wkLink.textContent = 'Read about week ' + wk;
    } else {
      wkLink.href = '/pregnancy/week-by-week/';
      wkLink.textContent = 'Explore week by week';
    }

    var pct = st.started ? Math.min(100, st.days / 280 * 100) : 0;
    $('dd-rail-fill').style.width = pct + '%';
    var now = $('dd-rail-now');
    now.hidden = !st.started || st.days > 280;
    now.style.left = pct + '%';
    $('dd-t1').textContent = 'to ' + shortDate(C.addDays(ms.trimester2, -1));
    $('dd-t2').textContent = 'from ' + shortDate(ms.trimester2);
    $('dd-t3').textContent = 'from ' + shortDate(ms.trimester3);
    $('dd-rail-note').textContent = !st.started ? 'Today is before the start of this timeline.'
      : st.days > 280 ? 'Today is past the estimated due date.'
      : 'Today is ' + (Math.round(pct * 10) / 10) + '% of the way from the dating start to the due date, by the calendar.';

    $('dd-fullterm').textContent = range(ms.fullTermStart, ms.fullTermEnd);
    $('dd-window').textContent = range(ms.earlyTermStart, ms.postTermStart);

    var rows = [
      ['Dating start (due date minus 280 days)', longDate(ms.origin)],
      ['Estimated conception', longDate(ms.estimatedConception)],
      ['Second trimester starts (14w 0d)', longDate(ms.trimester2)],
      ['Third trimester starts (28w 0d)', longDate(ms.trimester3)],
      ['Early term starts (37w 0d)', longDate(ms.earlyTermStart)],
      ['Full term (39w 0d to 40w 6d)', range(ms.fullTermStart, ms.fullTermEnd)],
      ['Estimated due date (40w 0d)', longDate(edd)],
      ['Late term starts (41w 0d)', longDate(ms.lateTermStart)],
      ['Post-term from (42w 0d)', longDate(ms.postTermStart)]
    ];
    var tb = document.querySelector('#dd-table tbody');
    tb.textContent = '';
    rows.forEach(function (r) {
      var tr = document.createElement('tr'), th = document.createElement('th'), td = document.createElement('td');
      th.scope = 'row'; th.textContent = r[0]; td.textContent = r[1];
      tr.appendChild(th); tr.appendChild(td); tb.appendChild(tr);
    });

    /* Highlight the visitor's week in the strip below. */
    document.querySelectorAll('#dd-weeks a').forEach(function (a) {
      var on = hasFruit && +a.getAttribute('data-week') === wk;
      a.classList.toggle('is-current', on);
      if (on && announce && a.scrollIntoView) {
        try { a.parentNode.parentNode.scrollLeft = a.parentNode.offsetLeft - 140; } catch (e) {}
      }
    });

    example.hidden = true;
    result.hidden = false;
    result.classList.remove('dl-fade'); void result.offsetWidth; result.classList.add('dl-fade');
    if (remember.checked) lsSet(KEY, JSON.stringify({ v: 1, edd: edd, savedAt: C.todayIso() }));
    syncSaved();
    if (announce) {
      if (window.matchMedia && window.matchMedia('(max-width: 1023px)').matches) {
        try { result.scrollIntoView({ block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } catch (e) {}
      }
      track();
    }
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    clearErr();
    if (!inSync()) { setMode(); err.textContent = 'The form was restored by your browser. Check the date shown, then calculate again.'; return; }
    var m = mode(), edd = null, basis = '';
    if (m === 'lmp') {
      var lmp = inputs.lmp.value;
      if (!lmp || isNaN(C.toDayNum(lmp))) return fail(inputs.lmp, 'Choose the first day of your last period.');
      var cycle = Number(cycleInput.value);
      if (cycleInput.value === '' || !C.validCycle(cycle)) return fail(cycleInput, 'Cycle length should be a whole number from 21 to 45 days.');
      edd = C.eddFromLmp(lmp, cycle);
      basis = 'From a last period starting ' + longDate(lmp) + ' and a ' + cycle + '-day cycle.';
    } else if (m === 'conception') {
      var c = inputs.conception.value;
      if (!c || isNaN(C.toDayNum(c))) return fail(inputs.conception, 'Choose an estimated conception date.');
      edd = C.eddFromConception(c);
      basis = 'From an estimated conception date of ' + longDate(c) + '.';
    } else {
      edd = inputs.duedate.value;
      if (!edd || isNaN(C.toDayNum(edd))) return fail(inputs.duedate, 'Choose your due date.');
      basis = 'From the due date you entered.';
    }
    render(edd, basis, true);
  });

  /* A visitor who chose to save their dates sees their timeline straight away. */
  var saved = readAnchor();
  syncSaved();
  if (saved) {
    form.querySelector('input[value="duedate"]').checked = true;
    setMode();
    inputs.duedate.value = saved.edd;
    render(saved.edd, 'From the dates you saved on this device.', false);
  }
})();
