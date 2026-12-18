/* Week-by-week page interactivity (Phase 2, 2026-07-09).
   Three features, all device-local, nothing leaves the browser:
   1. "Your week" banner, only when the reader opted in to saving
      their dates in the Due Date Calculator. Includes a visible
      "Forget" control that clears the record.
   2. Midwife-questions checklist — tick state persists per week in
      this browser's local storage (disclosed on the privacy page).
   3. Week navigator — highlights the current page's week (set
      server-side via aria-current; JS only scrolls it into view).
   All storage access is wrapped in try/catch: private-mode failures
   degrade silently to a static page. */
(function () {
  'use strict';

  function store(key, val) {
    try {
      if (val === undefined) return window.localStorage.getItem(key);
      if (val === null) { window.localStorage.removeItem(key); return null; }
      window.localStorage.setItem(key, val);
      return val;
    } catch (e) { return null; }
  }

  var m = window.location.pathname.match(/\/(\d+)-weeks-pregnant/);
  var pageWeek = m ? parseInt(m[1], 10) : null;

  /* 1. Your-week banner. Shown only if the reader chose "Remember my
     dates on this device" in the Due Date Calculator. The saved record
     holds an estimated due date and the day it was saved, expires after
     300 days, and never leaves this browser. The key written before
     December 2026 without asking is deleted here. */
  store('ddl_lmp', null);
  var ANCHOR_KEY = 'ddl_anchor_v1';
  var banner = document.getElementById('wk-mine');
  var anchor = null;
  try { anchor = JSON.parse(store(ANCHOR_KEY) || 'null'); } catch (e) { anchor = null; }
  function dayNum(iso) {
    if (typeof iso !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) return NaN;
    return Math.round(Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10)) / 86400000);
  }
  var now = new Date();
  var todayNum = Math.round(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000);
  if (anchor && (anchor.v !== 1 || isNaN(dayNum(anchor.edd)) || isNaN(dayNum(anchor.savedAt)) ||
      todayNum - dayNum(anchor.savedAt) >= 300)) {
    store(ANCHOR_KEY, null);
    anchor = null;
  }
  if (banner && anchor) {
    var days = todayNum - (dayNum(anchor.edd) - 280);
    var wk = Math.floor(days / 7);
    if (days >= 0 && days <= 294) {
      var html = '';
      if (pageWeek !== null && wk === pageWeek) {
        html = '<strong>This is your week.</strong> You are around ' + wk + ' weeks today.';
      } else if (wk >= 4 && wk <= 17) {
        html = 'You are around <strong>week ' + wk + '</strong> today. <a href="/pregnancy/week-by-week/' + wk + '-weeks-pregnant/">See your week</a>';
      } else if (wk >= 1 && wk <= 42) {
        html = 'You are around <strong>week ' + wk + '</strong> today. <a href="/pregnancy/weeks-to-months/">What that means in months</a>';
      }
      if (html) {
        banner.innerHTML = html +
          ' <span class="pl-mine-meta">From the dates you chose to save on this device · <button type="button" id="wk-forget">Forget</button></span>';
        banner.classList.remove('hidden');
        var forget = document.getElementById('wk-forget');
        if (forget) forget.addEventListener('click', function () {
          store(ANCHOR_KEY, null);
          banner.classList.add('hidden');
        });
      }
    }
  }

  /* 2. Checklist persistence */
  var list = document.querySelector('.pl-checklist');
  if (list && pageWeek !== null) {
    var key = 'ddl_check_w' + pageWeek;
    var saved = (store(key) || '').split(',');
    list.querySelectorAll('input[type="checkbox"]').forEach(function (cb) {
      if (saved.indexOf(cb.getAttribute('data-ck')) !== -1) cb.checked = true;
      cb.addEventListener('change', function () {
        var on = [];
        list.querySelectorAll('input[type="checkbox"]').forEach(function (c) {
          if (c.checked) on.push(c.getAttribute('data-ck'));
        });
        store(key, on.join(','));
      });
    });
  }

  /* 3. Scroll current week into view in the navigator */
  var current = document.querySelector('.pl-weekstrip-list a[aria-current="page"]');
  if (current && current.scrollIntoView) {
    try { current.scrollIntoView({ block: 'nearest', inline: 'center' }); } catch (e) {}
  }
})();


/* Week motion figure (Phase 2.3 pilot, 2026-07-10). Replaces the static
   at-a-glance illustration with a gentle 5s loop on pages that ship one.
   Decorative only (aria-hidden, muted, no controls). Honors
   prefers-reduced-motion: users who ask for less motion keep the still
   poster. Source attaches only at runtime, so no video bytes load for
   reduced-motion users. Fails silently to the poster image everywhere. */
(function () {
  var v = document.querySelector('.pl-weekglance video[data-motion-webm], .pl-weekglance video[data-motion-mp4]');
  if (!v) return;
  try {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    v.muted = true;
    ['webm', 'mp4'].forEach(function (fmt) {
      var url = v.getAttribute('data-motion-' + fmt);
      if (!url) return;
      var s = document.createElement('source');
      s.src = url;
      s.type = 'video/' + fmt;
      v.appendChild(s);
    });
    v.load();
    var p = v.play();
    if (p && typeof p.catch === 'function') p.catch(function () {});
  } catch (e) {}
})();
