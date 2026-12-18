/* Due date from LMP — Naegele's rule (280 days from LMP).
   Also accepts conception date (+266 days) or known due date.

   Step 3 v3 (2026-04-26-round3): renderer rewritten to populate the new
   pl-result panel + pl-result-visual SVG timeline + pl-next-steps block.
   Computation is unchanged. */
(function () {
  'use strict';
  var form = document.getElementById('dd-form');
  if (!form) return;
  var result = document.getElementById('dd-result');
  var visual = document.getElementById('dd-visual');
  var nextSteps = document.getElementById('dd-next-steps');

  // due_date_result_shown one-shot guard, per round-3.5 research-AI
  // review 2026-04-28 (Q2b must-fix). Fires once per page load on the
  // first successful Due Date result render, aligning with
  // affiliate_card_view which also fires once per page load. The
  // ratio affiliate_card_view / due_date_result_shown then measures
  // "fraction of page loads where a valid result was shown that
  // scrolled far enough to see the affiliate card."
  var dueDateResultShownFired = false;
  function trackDueDateResultShown() {
    if (dueDateResultShownFired) return;
    dueDateResultShownFired = true;
    // Privacy-safe: tool name only. No due date, LMP, cycle length,
    // week-along value, result text, or other user-derived value.
    if (typeof window.gtag === 'function') {
      try {
        window.gtag('event', 'due_date_result_shown', {
          tool: 'due-date'
        });
      } catch (e) {}
    }
  }
  var resultBig = document.getElementById('dd-big');
  var resultDay = document.getElementById('dd-day');
  var resultSub = document.getElementById('dd-sub');
  var statAlong = document.getElementById('dd-stat-along');
  var statTri = document.getElementById('dd-stat-trimester');
  var statTerm = document.getElementById('dd-stat-term');
  var milestoneEl = document.getElementById('dd-milestone');
  var weeknoteEl = document.getElementById('dd-weeknote');
  var weeknoteP = document.getElementById('dd-weeknote-p');
  var weeknoteIllo = document.getElementById('dd-weeknote-illo');
  var progressEl = document.getElementById('dd-progress');
  var progressFill = document.getElementById('dd-progress-fill');
  var progressMid = document.getElementById('dd-progress-mid');

  /* Phase 1 result delight (2026-07-04). Weekly size comparisons use the
     familiar, deliberately approximate fruit-and-veg convention and are
     labeled as playful in the UI. Companion lines are warm and
     non-clinical by design; the one movement mention (week 18) matches
     the NHS 18-24 week first-movement window already cited on the
     week-by-week pages. No user-derived values leave the browser. */
  var WEEK_NOTES = {
    4:  ['a poppy seed', 'Tiny but mighty. This is where the story starts.'],
    5:  ['a sesame seed', 'Easy to miss, impossible to forget.'],
    6:  ['a lentil', 'Small and busy. Early days, big changes.'],
    7:  ['a blueberry', 'One quiet day at a time.'],
    8:  ['a raspberry', 'Growing steadily, week by week.'],
    9:  ['a cherry', 'Little by little, taking shape.'],
    10: ['a strawberry', 'Double digits. A milestone of its own.'],
    11: ['a fig', 'Nearly through the first trimester.'],
    12: ['a plum', 'The first big chapter is almost complete.'],
    13: ['a pea pod', 'The edge of the second trimester.'],
    14: ['a lemon', 'A fresh trimester begins.'],
    15: ['an apple', 'Many parents find a little energy returning around now.'],
    16: ['an avocado', 'A favorite stretch of pregnancy for many.'],
    17: ['a pear', 'Growing gracefully.'],
    18: ['a sweet potato', 'Many parents feel the first movements somewhere between 18 and 24 weeks.'],
    19: ['a mango', 'Halfway is just around the corner.'],
    20: ['a banana', 'Halfway there. Take a moment — you have come a long way.'],
    21: ['a carrot', 'The second half begins.'],
    22: ['a papaya', 'Steady weeks of quiet growth.'],
    23: ['a grapefruit', 'Every week from here is another small win.'],
    24: ['an ear of corn', 'A meaningful milestone week for many families.'],
    25: ['a cauliflower', 'Growing room is getting cozier.'],
    26: ['a head of lettuce', 'The second trimester is winding down.'],
    27: ['a cabbage', 'Third trimester, nearly. Deep breaths.'],
    28: ['an eggplant', 'Welcome to the third trimester.'],
    29: ['a butternut squash', 'The home stretch begins.'],
    30: ['a large cabbage', 'Thirty weeks in. Roughly ten to go.'],
    31: ['a coconut', 'Hospital bag not packed yet? No rush — but soon.'],
    32: ['a napa cabbage', 'Every week from here counts double.'],
    33: ['a pineapple', 'Sweet weeks, big growth.'],
    34: ['a cantaloupe', 'Closer every day.'],
    35: ['a honeydew melon', 'Single-digit weeks remaining.'],
    36: ['a head of romaine lettuce', 'Nearly at term.'],
    37: ['a bunch of Swiss chard', 'Early term. Baby could arrive any week now.'],
    38: ['a leek', 'Any day now. Rest when you can.'],
    39: ['a mini watermelon', 'So close. Your bag, your plan, your people — ready.'],
    40: ['a small pumpkin', 'Due week. Few babies keep to the schedule, and that is normal.'],
    41: ['a small pumpkin', 'Going past the due date is common. Your care team keeps watch from here.']
  };

  function renderDelight(daysPreg, weeks, dueDate, lmp, today) {
    var inRange = daysPreg >= 0 && daysPreg <= 294;
    var daysToGo = PL.diffDays(dueDate, today);

    if (milestoneEl) {
      var badge = '';
      if (inRange) {
        if (weeks >= 41) badge = 'Past your due date — hang in there';
        else if (weeks >= 40) badge = '🎉 Due any day now';
        else if (weeks >= 39) badge = 'Full term';
        else if (weeks >= 37) badge = 'Early term, almost there';
        else if (weeks >= 28) badge = 'Third trimester — the home stretch';
        else if (weeks >= 21) badge = 'Past halfway — ' + Math.max(0, daysToGo) + ' days to go';
        else if (weeks === 20) badge = '🎉 Halfway there';
        else if (weeks >= 14) badge = 'Second trimester';
        else badge = 'First trimester — early days';
      }
      milestoneEl.textContent = badge;
      milestoneEl.classList.toggle('hidden', !badge);
    }

    if (weeknoteEl && weeknoteP) {
      var note = (inRange && weeks >= 4 && weeks <= 41) ? WEEK_NOTES[weeks] : null;
      if (note && weeks >= 4) {
        weeknoteP.textContent = 'Around week ' + weeks + ', your baby is about the size of ' +
          note[0] + '. ' + note[1];
        weeknoteEl.classList.remove('hidden');
        /* Weekly illustration (style C set, 2026-07-04). Decorative:
           empty alt, aria-hidden container. Hidden again if the asset
           fails to load so the card never shows a broken image. */
        if (weeknoteIllo) {
          var wk = Math.min(41, weeks);
          var pad = wk < 10 ? '0' + wk : String(wk);
          weeknoteIllo.innerHTML = '';
          var illoImg = document.createElement('img');
          illoImg.alt = '';
          illoImg.loading = 'lazy';
          illoImg.onerror = function () { weeknoteIllo.classList.add('hidden'); };
          illoImg.src = '/assets/weeks/week-' + pad + '.webp';
          weeknoteIllo.appendChild(illoImg);
          weeknoteIllo.classList.remove('hidden');
        }
      } else {
        weeknoteEl.classList.add('hidden');
        if (weeknoteIllo) weeknoteIllo.classList.add('hidden');
      }
    }

    if (progressEl && progressFill) {
      if (inRange) {
        var total = PL.diffDays(dueDate, lmp);
        var pct = Math.round(Math.min(100, Math.max(0, (daysPreg / total) * 100)));
        progressEl.classList.remove('hidden');
        if (progressMid) progressMid.textContent = 'You are here — ' + pct + '%';
        /* Set width on the next frame so the CSS transition animates
           from 0 after the panel becomes visible. */
        progressFill.style.width = '0%';
        window.requestAnimationFrame(function () {
          window.requestAnimationFrame(function () {
            progressFill.style.width = Math.max(2, pct) + '%';
          });
        });
      } else {
        progressEl.classList.add('hidden');
      }
    }
  }
  var errMsg = document.getElementById('dd-err');
  var modeInputs = form.querySelectorAll('input[name="mode"]');
  var fieldLmp = document.getElementById('dd-field-lmp');
  var fieldConc = document.getElementById('dd-field-conc');
  var fieldDd = document.getElementById('dd-field-dd');
  var cycleInput = document.getElementById('dd-cycle');

  function setMode(m) {
    fieldLmp.classList.toggle('hidden', m !== 'lmp');
    fieldConc.classList.toggle('hidden', m !== 'conception');
    fieldDd.classList.toggle('hidden', m !== 'duedate');
    if (cycleInput) cycleInput.parentElement.classList.toggle('hidden', m !== 'lmp');
  }
  var shownMode = 'lmp';
  var _setMode = setMode;
  setMode = function (m) { shownMode = m; _setMode(m); };
  function checkedMode() {
    var c = form.querySelector('input[name="mode"]:checked');
    return c ? c.value : 'lmp';
  }
  /* The browser can restore a different radio and old field values after
     Back or Forward without firing a change event. The visible fields must
     always follow the radio that is actually checked. */
  function syncMode() { if (checkedMode() !== shownMode) { setMode(checkedMode()); return true; } return false; }
  modeInputs.forEach(function (r) { r.addEventListener('change', function () { setMode(checkedMode()); invalidate(); }); });
  form.addEventListener('input', function (e) { if (e.target && e.target.name !== 'mode' && e.target.id !== 'dd-remember') invalidate(); });
  function invalidate() { errMsg.textContent = ''; hideResultBlocks(); }
  setMode(checkedMode());
  window.addEventListener('pageshow', function () {
    syncMode();
    setTimeout(syncMode, 0);
    setTimeout(syncMode, 250);
  });

  function hideResultBlocks() {
    if (result) result.classList.add('hidden');
    if (visual) visual.classList.add('hidden');
    if (nextSteps) nextSteps.classList.add('hidden');
  }

  function setX(ids, x, attr) {
    ids.forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.setAttribute(attr, x);
    });
  }

  /* SVG positions for the Due Date timeline.
     Axis: x = 20 .. 700 (680px wide), representing weeks 0..40 from LMP.
     Today marker visible only when 0 <= daysPreg <= 280. */
  function populateSvg(data) {
    var lmp = data.lmp, dueDate = data.dueDate;
    var daysPreg = data.daysPreg, weeks = data.weeks, days = data.days;

    var lmpDate = document.getElementById('dd-svg-lmp-date');
    if (lmpDate) lmpDate.textContent = PL.shortDate(lmp);

    var dueLabel = document.getElementById('dd-svg-due-date');
    if (dueLabel) dueLabel.textContent = PL.shortDate(dueDate) + ' · estimate';

    var todayG = document.getElementById('dd-svg-today');
    var todayXVisible = null;
    if (todayG) {
      if (daysPreg >= 0 && daysPreg <= 280) {
        var weeksSinceLmp = daysPreg / 7;
        var todayX = 20 + (weeksSinceLmp / 40) * 680;
        todayXVisible = todayX;
        todayG.style.display = '';
        setX(['dd-svg-today-halo', 'dd-svg-today-ring', 'dd-svg-today-dot', 'dd-svg-today-pulse'], todayX, 'cx');
        setX(['dd-svg-today-label', 'dd-svg-today-weeks'], todayX, 'x');
        var stem = document.getElementById('dd-svg-today-stem');
        if (stem) { stem.setAttribute('x1', todayX); stem.setAttribute('x2', todayX); }
        var todayWeeks = document.getElementById('dd-svg-today-weeks');
        if (todayWeeks) todayWeeks.textContent = weeks + 'w ' + days + 'd';
        /* Q1 (Step 3.2): when Today is too close to LMP (< 64px), the
           "Today / 0w 0d" labels collide with the "LMP / <date>" labels.
           Suppress the Today text labels in that range — the pulsing halo
           over the LMP marker still communicates the "you are here"
           position visually. The stem and marker geometry stay visible. */
        var todayLabel = document.getElementById('dd-svg-today-label');
        var todayWeeksEl = document.getElementById('dd-svg-today-weeks');
        /* Q2 extension (2026-07-04): also suppress Today text when it
           would collide with the "Due date" label block on the right
           (weeks ~38-40). The pulsing halo still marks the position. */
        var hideTodayLabels = (todayX - 20) < 64 || (700 - todayX) < 76;
        if (todayLabel) todayLabel.style.display = hideTodayLabels ? 'none' : '';
        if (todayWeeksEl) todayWeeksEl.style.display = hideTodayLabels ? 'none' : '';
      } else {
        todayG.style.display = 'none';
      }
    }

    /* Q2 (2026-07-04, owner screenshot report): when the Today stem lands
       near a trimester label center, the stem strikes through the label
       text (e.g. 20w0d vs "Trimester 2" at x=368). Nudge that
       trimester's title + weeks text away from the stem; reset all
       others to their default centers so repeat submits stay clean. */
    var TRI_CENTERS = [130, 368, 598];
    var triTitles = document.getElementById('dd-svg-tri-titles');
    var triWeeks = document.getElementById('dd-svg-tri-weeks');
    if (triTitles && triWeeks) {
      for (var ti = 0; ti < 3; ti++) {
        var triX = TRI_CENTERS[ti];
        if (todayXVisible !== null && Math.abs(todayXVisible - triX) < 58) {
          triX = (triX <= todayXVisible) ? (todayXVisible - 62) : (todayXVisible + 62);
          triX = Math.max(64, Math.min(656, triX));
        }
        if (triTitles.children[ti]) triTitles.children[ti].setAttribute('x', triX);
        if (triWeeks.children[ti]) triWeeks.children[ti].setAttribute('x', triX);
      }
    }

    var srDesc = document.querySelector('#dd-tl-desc');
    if (srDesc) {
      srDesc.textContent =
        'Horizontal timeline. From left to right: dating start, the due date minus 280 days (' + PL.formatDate(lmp) + '), ' +
        'estimated fertile window in weeks 2 to 3, trimester 1 (weeks 0-13), ' +
        'trimester 2 (weeks 14-27), trimester 3 (weeks 28-40), and estimated due date (' +
        PL.formatDate(dueDate) + ')' +
        (daysPreg >= 0 && daysPreg <= 280 ? '. Today marker positioned at ' + weeks + ' weeks ' + days + ' days.' : '.');
    }
  }

  function populateFallbackTable(data) {
    var lmp = data.lmp, dueDate = data.dueDate, cycle = data.cycle;
    var tbody = document.querySelector('#dd-fallback-table tbody');
    if (!tbody) return;
    /* Derived once from the estimated conception date (due date minus
       266 days), so all three input methods give the same window. */
    var conceptionStart = PL.addDays(data.conception, -3);
    var conceptionEnd   = PL.addDays(data.conception, 3);
    var t1End   = PL.addDays(lmp, 14 * 7 - 1);
    var t2Start = PL.addDays(lmp, 14 * 7);
    var t2End   = PL.addDays(lmp, 28 * 7 - 1);
    var t3Start = PL.addDays(lmp, 28 * 7);
    tbody.innerHTML =
      '<tr><td>Dating start (due date minus 280 days)</td><td>0</td><td>' + PL.shortDate(lmp) + '</td></tr>' +
      '<tr><td>Estimated fertile window</td><td>2–3</td><td>' + PL.shortDate(conceptionStart) + ' – ' + PL.shortDate(conceptionEnd) + '</td></tr>' +
      '<tr><td>Trimester 1</td><td>0–13</td><td>' + PL.shortDate(lmp) + ' – ' + PL.shortDate(t1End) + '</td></tr>' +
      '<tr><td>Trimester 2</td><td>14–27</td><td>' + PL.shortDate(t2Start) + ' – ' + PL.shortDate(t2End) + '</td></tr>' +
      '<tr><td>Trimester 3</td><td>28–40</td><td>' + PL.shortDate(t3Start) + ' – ' + PL.shortDate(dueDate) + '</td></tr>' +
      '<tr><td>Estimated due date</td><td>40</td><td>' + PL.shortDate(dueDate) + '</td></tr>';
    var caption = document.getElementById('dd-fallback-caption');
    if (caption) caption.textContent = 'Estimated pregnancy timeline (40 weeks from the dating start, ' + PL.shortDate(lmp) + ')';
  }

  /* Optional, opt-in saving (2026-12). Nothing is stored unless the
     reader ticks "Remember my dates on this device". What is stored is
     one small record in this browser only: the estimated due date and
     the day it was saved. It expires after 300 days, is never sent
     anywhere, and "Forget" removes it. The pre-December key that was
     written without asking is deleted on load. */
  var ANCHOR_KEY = 'ddl_anchor_v1';
  var lastEddIso = null;
  var rememberBox = document.getElementById('dd-remember');
  var forgetBtn = document.getElementById('dd-forget');
  function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { window.localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function lsDel(k) { try { window.localStorage.removeItem(k); } catch (e) {} }
  lsDel('ddl_lmp');
  function readAnchor() {
    try {
      var a = JSON.parse(lsGet(ANCHOR_KEY) || 'null');
      if (!a || a.v !== 1 || !window.DDLCore.isIso(a.edd) || !window.DDLCore.isIso(a.savedAt)) return null;
      if (window.DDLCore.diffDays(window.DDLCore.todayIso(), a.savedAt) >= 300) { lsDel(ANCHOR_KEY); return null; }
      return a;
    } catch (e) { return null; }
  }
  function syncRemember() {
    if (!rememberBox) return;
    if (rememberBox.checked && lastEddIso) {
      var ok = lsSet(ANCHOR_KEY, JSON.stringify({ v: 1, edd: lastEddIso, savedAt: window.DDLCore.todayIso() }));
      if (!ok) {
        rememberBox.checked = false;
        var note = document.querySelector('.pl-remember-note');
        if (note) note.textContent = 'This browser is blocking storage, so your dates cannot be saved here. The calculator still works; nothing was stored.';
      }
    } else if (!rememberBox.checked) {
      lsDel(ANCHOR_KEY);
    }
    if (forgetBtn) forgetBtn.classList.toggle('hidden', !readAnchor());
  }
  if (rememberBox) {
    rememberBox.checked = !!readAnchor();
    rememberBox.addEventListener('change', syncRemember);
  }
  if (forgetBtn) {
    forgetBtn.classList.toggle('hidden', !readAnchor());
    forgetBtn.addEventListener('click', function () {
      lsDel(ANCHOR_KEY);
      if (rememberBox) rememberBox.checked = false;
      forgetBtn.classList.add('hidden');
    });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    errMsg.textContent = '';
    // Reset all panels before validation so a previous result doesn't linger.
    hideResultBlocks();

    if (syncMode()) {
      errMsg.textContent = 'The form was restored by your browser. Check the date shown, then calculate again.';
      return;
    }
    var mode = checkedMode();
    var C = window.DDLCore;
    var eddIso = null, enteredLmpIso = null, enteredConcIso = null;
    var cycle = 28;

    if (mode === 'lmp') {
      enteredLmpIso = form.elements['lmp'].value;
      if (!enteredLmpIso) { errMsg.textContent = 'Pick the first day of your last period.'; return; }
      cycle = Number(cycleInput.value);
      if (!C.validCycle(cycle)) { errMsg.textContent = 'Cycle length should be a whole number between 21 and 45 days.'; return; }
      eddIso = C.eddFromLmp(enteredLmpIso, cycle);
    } else if (mode === 'conception') {
      enteredConcIso = form.elements['conception'].value;
      if (!enteredConcIso) { errMsg.textContent = 'Pick an estimated conception date.'; return; }
      eddIso = C.eddFromConception(enteredConcIso);
    } else {
      eddIso = form.elements['duedate'].value;
      if (!eddIso) { errMsg.textContent = 'Pick your due date.'; return; }
      if (isNaN(C.toDayNum(eddIso))) eddIso = null;
    }

    if (!eddIso) { errMsg.textContent = 'That date doesn\u2019t look right.'; return; }

    /* One convention for every derived value: the dating origin is the
       estimated due date minus 280 days (see pregnancy-core.js). With a
       cycle other than 28 days this differs from the entered last period,
       which is shown only as the reader's own input. */
    var st = C.status(eddIso, C.todayIso());
    var ms = C.milestones(eddIso);
    var dueDate = C.localDate(eddIso);
    var lmp = C.localDate(ms.origin);
    var conception = C.localDate(ms.estimatedConception);
    var today = C.localDate(C.todayIso());
    var daysPreg = st.days;
    var weeks = st.weeks;
    var days = st.day;
    var trimester = st.trimester || 1;
    lastEddIso = eddIso;

    /* Render — populate new structure (R15: all values computed from current
       inputs, no frozen mock dates). */
    resultBig.textContent = PL.formatDate(dueDate);
    if (resultDay) resultDay.textContent = dueDate.toLocaleDateString('en-US', { weekday: 'long' });

    if (resultSub) {
      if (mode === 'lmp') {
        resultSub.textContent = 'Based on a last period starting ' + PL.formatDate(C.localDate(enteredLmpIso)) + ' and a ' + cycle + '-day cycle.';
      } else if (mode === 'conception') {
        resultSub.textContent = 'Based on an estimated conception date of ' + PL.formatDate(C.localDate(enteredConcIso)) + '.';
      } else {
        resultSub.textContent = 'Based on the due date you entered.';
      }
    }

    if (statAlong) {
      if (daysPreg < 0) {
        statAlong.textContent = 'Not yet';
      } else if (daysPreg > 294) {
        statAlong.textContent = 'Past 42w';
      } else {
        statAlong.textContent = weeks + 'w ' + days + 'd';
      }
    }

    /* Dynamic weeks-to-months deep-link per round 1.5 reply Q6:
       deep-link the journey card to /pregnancy/weeks-to-months/N/ when
       gestational age is in [1, 42]. Hub fallback for out-of-range.

       Per round 4 reviewer F3 must-fix: user-facing href stays exact,
       but the analytics fields must NOT include the user-derived week
       number. The GA4 result_next_step_click handler reads
       data-destination-path, so we set that to a generic placeholder
       and bucket the deep-link as 'leaf' (no week suffix). */
    var w2mLink = document.getElementById('dd-w2m-link');
    if (w2mLink) {
      w2mLink.setAttribute('href', '/pregnancy/weeks-to-months/');
      w2mLink.setAttribute('data-destination-path', '/pregnancy/weeks-to-months/');
    }
    if (statTri) statTri.textContent = (daysPreg < 0) ? '—' : ('Trimester ' + trimester);

    if (statTerm) {
      statTerm.textContent = PL.shortDate(C.localDate(ms.earlyTermStart)) + ' \u2013 ' +
        PL.shortDate(C.localDate(ms.postTermStart));
    }

    populateSvg({ lmp: lmp, dueDate: dueDate, daysPreg: daysPreg, weeks: weeks, days: days, cycle: cycle });
    populateFallbackTable({ lmp: lmp, conception: conception, dueDate: dueDate, cycle: cycle });
    renderDelight(daysPreg, weeks, dueDate, lmp, today);

    /* One-shot reveal animation; re-trigger cleanly on repeat submits. */
    result.classList.remove('pl-reveal');
    void result.offsetWidth;
    result.classList.add('pl-reveal');

    result.classList.remove('hidden');
    if (visual) visual.classList.remove('hidden');
    if (nextSteps) nextSteps.classList.remove('hidden');

    trackDueDateResultShown();

    syncRemember();

    result.scrollIntoView({ behavior: 'smooth', block: 'start' });

    /* GA4 event: only fires if gtag was loaded and consent is granted.
       Only the static `tool` string is sent. User inputs (LMP date, conception
       date, due date, cycle length, chosen mode, computed trimester) never
       leave the browser, honoring the methodology privacy claim. */
    if (window.gtag) {
      window.gtag('event', 'calculator_submit', { tool: 'due-date' });
    }
  });

  var tryagain = document.getElementById('dd-tryagain');
  if (tryagain) tryagain.addEventListener('click', function (e) {
    e.preventDefault();
    hideResultBlocks();
    form.reset();
    setMode('lmp');
    window.PL.scrollToTop();
  });
})();
