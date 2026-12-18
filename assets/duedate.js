/* Due Date Calculator, homepage (v3, 2026-12): the 40-week dial.
   All date logic lives in pregnancy-core.js. This file reads the form,
   draws the dial and the week explorer, and handles the optional
   "remember" record. Nothing typed here is sent anywhere. Analytics, when
   the visitor has accepted it, receives only the fixed tool name.

   State: `personal` is the calculated timeline (or null, which shows the
   labelled example). `sel` is the week being viewed. Browsing weeks never
   changes `personal` and never touches storage. */
(function () {
  'use strict';
  var form = document.getElementById('dd-form');
  var C = window.DDLCore;
  if (!form || !C) return;
  function $(id) { return document.getElementById(id); }
  var NOTES = {"4": "a poppy seed", "5": "a sesame seed", "6": "a lentil", "7": "a blueberry", "8": "a raspberry", "9": "a cherry", "10": "a strawberry", "11": "a fig", "12": "a plum", "13": "a pea pod", "14": "a lemon", "15": "an apple", "16": "an avocado", "17": "a pear", "18": "a sweet potato", "19": "a mango", "20": "a banana", "21": "a carrot", "22": "a papaya", "23": "a grapefruit", "24": "an ear of corn", "25": "a cauliflower", "26": "a head of lettuce", "27": "a cabbage", "28": "an eggplant", "29": "a butternut squash", "30": "a large cabbage", "31": "a coconut", "32": "a napa cabbage", "33": "a pineapple", "34": "a cantaloupe", "35": "a honeydew melon", "36": "a head of romaine lettuce", "37": "a bunch of Swiss chard", "38": "a leek", "39": "a mini watermelon", "40": "a small pumpkin", "41": "a small pumpkin"};
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var TRI = ['', 'First trimester', 'Second trimester', 'Third trimester'];
  var EXAMPLE = { edd: '2027-07-09', today: '2026-12-18' };
  var MINW = 4, MAXW = 41;
  function parts(iso) { return C.localDate(iso); }
  function longDate(iso) { var d = parts(iso); return MONTHS[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear(); }
  function shortDate(iso) { var d = parts(iso); return MONTHS[d.getMonth()].slice(0, 3) + ' ' + d.getDate(); }
  function range(a, b) { var ya = parts(a).getFullYear(), yb = parts(b).getFullYear(); return shortDate(a) + (ya !== yb ? ', ' + ya : '') + ' to ' + shortDate(b) + ', ' + yb; }
  function reduced() { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  function narrow() { return window.matchMedia && window.matchMedia('(max-width: 1023px)').matches; }

  var fields = { lmp: $('dd-field-lmp'), conception: $('dd-field-conc'), duedate: $('dd-field-dd') };
  var inputs = { lmp: $('dd-lmp'), conception: $('dd-conc'), duedate: $('dd-dd') };
  var cycleField = $('dd-field-cycle'), cycleInput = $('dd-cycle'), cycleHint = $('dd-cycle-hint');
  var err = $('dd-err'), submit = $('dd-submit'), panel = $('dd-panel'), status = $('dd-status');
  var arc = $('dd-arc'), nowDot = $('dd-now'), viewMark = $('dd-view-mark'), illo = $('dd-illo');
  var tiles = [].slice.call(document.querySelectorAll('#dd-weeks li'));
  var select = $('dd-week-select');

  var personal = null;      // { edd, basis }
  var sel = 11;             // week being viewed
  var shownP = 0.275;       // progress currently drawn, 0 to 1
  var raf = 0;

  /* ---------- Dial geometry: 270 degrees, week 0 lower left, week 40 lower right ---------- */
  function pos(p, r) {
    var t = (225 + 270 * p) * Math.PI / 180;
    return [200 + r * Math.sin(t), 200 - r * Math.cos(t)];
  }
  function drawProgress(p, showDot) {
    shownP = p;
    arc.setAttribute('stroke-dasharray', (p * 1000).toFixed(1) + ' 1000');
    arc.style.visibility = p > 0 ? 'visible' : 'hidden';
    var xy = pos(p, 174);
    nowDot.setAttribute('cx', xy[0].toFixed(2)); nowDot.setAttribute('cy', xy[1].toFixed(2));
    if (showDot) nowDot.removeAttribute('hidden'); else nowDot.setAttribute('hidden', '');
  }
  function animateTo(p, showDot) {
    cancelAnimationFrame(raf);
    if (reduced() || !window.requestAnimationFrame) return drawProgress(p, showDot);
    var from = shownP, t0 = null;
    raf = requestAnimationFrame(function step(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / 240), e = 1 - Math.pow(1 - k, 3);
      drawProgress(from + (p - from) * e, showDot);
      if (k < 1) raf = requestAnimationFrame(step);
    });
  }

  /* ---------- What "today" is for the current timeline ---------- */
  function ctx() {
    var edd = personal ? personal.edd : EXAMPLE.edd;
    var today = personal ? C.todayIso() : EXAMPLE.today;
    var st = C.status(edd, today), ms = C.milestones(edd);
    var inScale = st.started && st.days <= 280;
    var hasWeek = st.started && st.days < 294 && st.weeks >= MINW && st.weeks <= MAXW;
    return { edd: edd, today: today, st: st, ms: ms, inScale: inScale, hasWeek: hasWeek,
             p: st.started ? Math.min(1, st.days / 280) : 0 };
  }
  function ageText(st) {
    return st.weeks + (st.weeks === 1 ? ' week, ' : ' weeks, ') + st.day + (st.day === 1 ? ' day' : ' days');
  }
  function guideHref(w) { return w >= 4 && w <= 17 ? '/pregnancy/week-by-week/' + w + '-weeks-pregnant/' : null; }
  function weekSrc(w) { return '/assets/weeks/week-' + (w < 10 ? '0' : '') + w + '.webp'; }

  /* ---------- Week view: dial centre, captions, tiles ---------- */
  var imgToken = 0;
  function setFruit(w) {
    var src = weekSrc(w), token = ++imgToken;
    if (illo.getAttribute('src') === src) { illo.hidden = false; return; }
    var pre = new Image();
    pre.onload = function () {
      if (token !== imgToken) return;
      illo.src = src; illo.hidden = false;
      if (!reduced()) { illo.classList.remove('dl-swap'); void illo.offsetWidth; illo.classList.add('dl-swap'); }
    };
    pre.src = src;
  }
  function visibleCount() { return window.matchMedia && window.matchMedia('(max-width: 767px)').matches ? 3 : 5; }
  function drawWeek() {
    var c = ctx(), todayWeek = c.hasWeek ? c.st.weeks : null;
    var browsing = todayWeek === null || sel !== todayWeek;
    var along = $('dd-along'), tri = $('dd-tri'), fine = $('dd-fruit-fine');

    // Line above the dial: always the real (or example) age, never the browsed week.
    var who = personal ? 'Today' : 'Example';
    if (!c.st.started) {
      along.textContent = 'This timeline starts on ' + longDate(c.ms.origin);
    } else if (c.st.days >= 294) {
      along.textContent = 'Past 42 weeks · This due date was ' + (c.st.days - 280) + ' days ago';
    } else {
      var term = { 'early-term': ', early term', 'full-term': ', full term', 'late-term': ', late term' }[c.st.term] || '';
      along.textContent = who + ' · ' + ageText(c.st) + ' · ' + TRI[c.st.trimester] + term + (c.st.pastDue ? ' · Past estimated due date' : '');
    }

    // The gap of the dial and the line under it describe the fruit shown.
    $('dd-gap').textContent = (browsing ? 'Viewing week ' : 'Week ') + sel;
    var under = 'About the size of ' + NOTES[sel];
    if (browsing && personal) under = range(C.addDays(c.ms.origin, sel * 7), C.addDays(c.ms.origin, sel * 7 + 6)) + ' · ' + under;
    tri.textContent = under;
    if (browsing && sel <= 40) {
      var near = c.inScale && Math.abs(sel / 40 - c.p) < 0.035;
      var xy = pos(sel / 40, near ? 198 : 174);
      viewMark.setAttribute('transform', 'translate(' + xy[0].toFixed(2) + ' ' + xy[1].toFixed(2) + ') rotate(45)');
      viewMark.removeAttribute('hidden');
    } else { viewMark.setAttribute('hidden', ''); }

    setFruit(sel);
    fine.hidden = false;

    [$('dd-reset'), $('dd-reset2')].forEach(function (r) {
      r.hidden = !browsing || todayWeek === null;
      r.textContent = personal ? 'Back to today' : 'Reset example';
    });
    $('dd-prev').disabled = $('dd-prev2').disabled = sel <= MINW;
    $('dd-next').disabled = $('dd-next2').disabled = sel >= MAXW;
    select.value = String(sel);

    // Explorer tiles: a window of 5 (3 on phones) around the viewed week.
    var n = visibleCount(), start = Math.max(MINW, Math.min(MAXW - n + 1, sel - Math.floor(n / 2)));
    tiles.forEach(function (li) {
      var w = +li.getAttribute('data-week'), btn = li.firstChild, flag = btn.querySelector('.dl-tile-flag');
      li.hidden = w < start || w >= start + n;
      btn.setAttribute('aria-pressed', w === sel ? 'true' : 'false');
      var isToday = w === todayWeek;
      li.classList.toggle('is-today', isToday);
      flag.textContent = isToday ? (personal ? 'Today' : 'Example') : w === sel ? 'Viewing' : '';
    });
    var cap = $('dd-cap'), href = guideHref(sel);
    cap.textContent = 'Week ' + sel + ': about the size of ' + NOTES[sel] + '. ';
    if (personal) cap.appendChild(document.createTextNode(range(C.addDays(c.ms.origin, sel * 7), C.addDays(c.ms.origin, sel * 7 + 6)) + '. '));
    if (href) { var l = document.createElement('a'); l.href = href; l.textContent = 'Read the week ' + sel + ' guide'; cap.appendChild(l); }
    cap.hidden = false;
  }
  function setWeek(w, say) {
    sel = Math.max(MINW, Math.min(MAXW, w));
    drawWeek();
    if (say) status.textContent = 'Viewing week ' + sel + ', about the size of ' + NOTES[sel] + '.';
  }
  $('dd-prev').addEventListener('click', function () { setWeek(sel - 1, true); });
  $('dd-next').addEventListener('click', function () { setWeek(sel + 1, true); });
  $('dd-prev2').addEventListener('click', function () { setWeek(sel - 1, true); });
  $('dd-next2').addEventListener('click', function () { setWeek(sel + 1, true); });
  select.addEventListener('change', function () { setWeek(+select.value, true); });
  tiles.forEach(function (li) {
    li.firstChild.addEventListener('click', function () { setWeek(+li.getAttribute('data-week'), true); });
  });
  function resetWeek(focusEl) {
    var c = ctx(); setWeek(c.hasWeek ? c.st.weeks : 11, false);
    status.textContent = personal ? 'Back to today.' : 'Example restored.';
    focusEl.focus();
  }
  $('dd-reset').addEventListener('click', function () { resetWeek($('dd-next')); });
  $('dd-reset2').addEventListener('click', function () { resetWeek(select); });
  $('dd-explore-nav').hidden = false;
  var rz = 0;
  window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(drawWeek, 120); });

  /* ---------- Timeline header: example or personal ---------- */
  function drawTimeline(animate) {
    var c = ctx();
    panel.setAttribute('data-state', personal ? 'result' : 'example');
    $('dd-tag').hidden = !!personal;
    $('dd-kicker-t').textContent = personal ? 'Your estimated due date' : 'Estimated due date';
    /* The heading's accessible name must never outlive the result it described. */
    if (personal) $('dd-kicker').removeAttribute('aria-label'); else $('dd-kicker').setAttribute('aria-label', 'Example estimated due date');
    $('dd-day').textContent = DAYS[parts(c.edd).getDay()];
    $('dd-big').textContent = longDate(c.edd);
    $('dd-sub').hidden = !!personal;
    $('dd-basis').textContent = personal ? personal.basis : '';
    $('dd-edit').hidden = !personal;
    (animate ? animateTo : drawProgress)(c.p, c.inScale);
    sel = c.hasWeek ? c.st.weeks : (personal ? Math.max(MINW, Math.min(MAXW, c.st.started ? c.st.weeks : MINW)) : 11);
    drawWeek();
    drawDates(c);
  }
  function drawDates(c) {
    var band = $('dd-dates');
    if (!personal) { band.hidden = true; return; }
    var ms = c.ms, d = c.st.started ? c.st.days : 0;
    var k = d < 98 ? ['Second trimester starts', ms.trimester2, '14 weeks 0 days.']
          : d < 196 ? ['Third trimester starts', ms.trimester3, '28 weeks 0 days.']
          : ['Third trimester started', ms.trimester3, '28 weeks 0 days.'];
    $('dd-k1-l').textContent = k[0]; $('dd-k1').textContent = longDate(k[1]); $('dd-k1-n').textContent = k[2];
    $('dd-fullterm').textContent = range(ms.fullTermStart, ms.fullTermEnd);
    $('dd-window').textContent = range(ms.earlyTermStart, ms.postTermStart);
    var rows = [
      ['Dating start (due date minus 280 days)', longDate(ms.origin)],
      ['Estimated conception', longDate(ms.estimatedConception)],
      ['Second trimester starts (14w 0d)', longDate(ms.trimester2)],
      ['Third trimester starts (28w 0d)', longDate(ms.trimester3)],
      ['Early term starts (37w 0d)', longDate(ms.earlyTermStart)],
      ['Full term (39w 0d to 40w 6d)', range(ms.fullTermStart, ms.fullTermEnd)],
      ['Estimated due date (40w 0d)', longDate(c.edd)],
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
    band.hidden = false;
  }

  /* ---------- Form ---------- */
  function mode() { return form.querySelector('input[name="mode"]:checked').value; }
  function clearErr() {
    err.textContent = '';
    [inputs.lmp, inputs.conception, inputs.duedate, cycleInput].forEach(function (i) { i.removeAttribute('aria-invalid'); });
  }
  /* Any edit clears every trace of the personal result at once: header,
     dial, key dates, tiles and the announcement. */
  function clearPersonal() {
    if (!personal) return;
    personal = null; status.textContent = '';
    cancelAnimationFrame(raf);
    drawTimeline(false);
  }
  function setMode() {
    var m = mode();
    Object.keys(fields).forEach(function (k) { fields[k].hidden = k !== m; });
    cycleField.hidden = cycleHint.hidden = m !== 'lmp';
    submit.textContent = m === 'duedate' ? 'Show my timeline' : 'Calculate due date';
    clearErr(); clearPersonal();
  }
  form.querySelectorAll('input[name="mode"]').forEach(function (r) { r.addEventListener('change', setMode); });
  [inputs.lmp, inputs.conception, inputs.duedate, cycleInput].forEach(function (i) {
    i.addEventListener('input', function () { clearErr(); clearPersonal(); });
  });
  /* Back and Forward can restore a different radio and old values without a
     change event. Keep the visible fields on the method actually checked. */
  function inSync() { return !fields[mode()].hidden; }
  window.addEventListener('pageshow', function () {
    [0, 250].forEach(function (t) { setTimeout(function () { if (!inSync()) setMode(); }, t); });
  });
  $('dd-edit-link').addEventListener('click', function (e) {
    e.preventDefault(); var i = inputs[mode()]; i.focus();
    try { i.scrollIntoView({ block: 'center', behavior: reduced() ? 'auto' : 'smooth' }); } catch (x) {}
  });
  function fail(input, msg) {
    err.textContent = msg;
    input.setAttribute('aria-invalid', 'true');
    input.focus();
  }

  /* ---------- Optional saving: one record, this browser only, opt-in, 300 days ---------- */
  var KEY = 'ddl_anchor_v1';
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
  function save(edd) { return lsSet(KEY, JSON.stringify({ v: 1, edd: edd, savedAt: C.todayIso() })); }
  remember.addEventListener('change', function () {
    if (remember.checked && personal) {
      if (!save(personal.edd)) {
        rememberNote.textContent = 'This browser is blocking storage, so your dates cannot be saved here. The calculator still works; nothing was stored.';
      }
    } else { lsDel(KEY); }
    syncSaved();
  });
  forget.addEventListener('click', function () { lsDel(KEY); syncSaved(); remember.focus(); });

  var tracked = false;
  function track() {
    if (tracked || typeof window.gtag !== 'function') return;
    tracked = true;
    try { window.gtag('event', 'due_date_result_shown', { tool: 'due-date' }); } catch (e) {}
  }

  function show(edd, basis, explicit) {
    var keep = remember.checked;
    personal = { edd: edd, basis: basis };
    drawTimeline(explicit);
    if (keep) save(edd);
    syncSaved();
    if (!explicit) return;
    var c = ctx();
    var summary = 'Your estimated due date is ' + DAYS[parts(edd).getDay()] + ', ' + longDate(edd) + '. ' +
      (c.st.started && c.st.days < 294 ? 'Today you are ' + ageText(c.st) + '.' : $('dd-along').textContent + '.');
    var head = $('dd-kicker');
    if (narrow()) {
      /* On phones the result is below the form: move focus to its heading,
         which carries the same summary, and keep the live region silent. */
      head.setAttribute('aria-label', summary);
      try { head.scrollIntoView({ block: 'start', behavior: reduced() ? 'auto' : 'smooth' }); } catch (e) {}
      head.focus({ preventScroll: true });
    } else {
      head.removeAttribute('aria-label');
      status.textContent = ''; setTimeout(function () { status.textContent = summary; }, 30);
    }
    track();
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
    show(edd, basis, true);
  });

  /* ---------- First paint ---------- */
  (function init() {
    var m = mode();
    Object.keys(fields).forEach(function (k) { fields[k].hidden = k !== m; });
    cycleField.hidden = cycleHint.hidden = m !== 'lmp';
    submit.textContent = m === 'duedate' ? 'Show my timeline' : 'Calculate due date';
    drawTimeline(false);
    var saved = readAnchor();
    syncSaved();
    /* A visitor who chose to save their dates sees their timeline straight away. */
    if (saved) {
      form.querySelector('input[value="duedate"]').checked = true;
      Object.keys(fields).forEach(function (k) { fields[k].hidden = k !== 'duedate'; });
      cycleField.hidden = cycleHint.hidden = true;
      submit.textContent = 'Show my timeline';
      inputs.duedate.value = saved.edd;
      show(saved.edd, 'From the dates you saved on this device.', false);
    }
  })();
})();
