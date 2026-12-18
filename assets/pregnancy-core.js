/* DueDateLab pregnancy date engine (pregnancy-core.js).
   One convention for the whole site:
   - All arithmetic is on civil dates (YYYY-MM-DD), never on timestamps,
     so time zones and daylight-saving changes cannot shift a result.
   - Estimated due date (EDD): last period + 280 days + (cycle - 28);
     conception + 266 days; or the due date the reader already has.
   - Dating origin = EDD - 280 days. Every week, trimester and term
     value is derived from the origin, so the three input methods agree.
   - Completed weeks: "10 weeks 3 days" means 73 days from the origin.
   - Trimester 2 starts at 14w0d, trimester 3 at 28w0d.
   - Term (ACOG/NICHD): early 37w0d-38w6d, full 39w0d-40w6d,
     late 41w0d-41w6d, post-term 42w0d and later.
   No input is stored or transmitted by this file. */
(function (root) {
  'use strict';
  var MS = 86400000;
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function isIso(s) { return typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s); }
  function toDayNum(iso) {
    if (!isIso(iso)) return NaN;
    var y = +iso.slice(0, 4), m = +iso.slice(5, 7), d = +iso.slice(8, 10);
    var t = Date.UTC(y, m - 1, d);
    var c = new Date(t);
    if (c.getUTCFullYear() !== y || c.getUTCMonth() !== m - 1 || c.getUTCDate() !== d) return NaN;
    return Math.round(t / MS);
  }
  function fromDayNum(n) {
    var c = new Date(n * MS);
    return c.getUTCFullYear() + '-' + pad(c.getUTCMonth() + 1) + '-' + pad(c.getUTCDate());
  }
  function addDays(iso, n) { return fromDayNum(toDayNum(iso) + n); }
  function diffDays(a, b) { return toDayNum(a) - toDayNum(b); }
  function todayIso(now) {
    var d = now || new Date();
    return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  }
  /* Local-midnight Date for display formatting only. */
  function localDate(iso) { return new Date(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10)); }
  function validCycle(c) { return typeof c === 'number' && c % 1 === 0 && c >= 21 && c <= 45; }

  function eddFromLmp(lmpIso, cycle) {
    if (isNaN(toDayNum(lmpIso)) || !validCycle(cycle)) return null;
    return addDays(lmpIso, 280 + (cycle - 28));
  }
  function eddFromConception(cIso) { return isNaN(toDayNum(cIso)) ? null : addDays(cIso, 266); }
  function origin(edd) { return addDays(edd, -280); }
  function dateAt(edd, weeks, days) { return addDays(origin(edd), weeks * 7 + (days || 0)); }

  function termOf(days) {
    if (days < 259) return 'before-term';
    if (days < 273) return 'early-term';
    if (days < 287) return 'full-term';
    if (days < 294) return 'late-term';
    return 'post-term';
  }
  function status(edd, onIso) {
    var days = diffDays(onIso, origin(edd));
    var out = { days: days, started: days >= 0, pastDue: days > 280 };
    if (days < 0) { out.weeks = 0; out.day = 0; out.trimester = null; out.term = null; return out; }
    out.weeks = Math.floor(days / 7);
    out.day = days - out.weeks * 7;
    out.trimester = out.weeks < 14 ? 1 : (out.weeks < 28 ? 2 : 3);
    out.term = termOf(days);
    out.daysToDue = 280 - days;
    out.percent = Math.max(0, Math.min(100, Math.round(days / 280 * 1000) / 10));
    return out;
  }
  function milestones(edd) {
    return {
      origin: origin(edd),
      estimatedConception: addDays(edd, -266),
      trimester2: dateAt(edd, 14, 0),
      trimester3: dateAt(edd, 28, 0),
      earlyTermStart: dateAt(edd, 37, 0),
      fullTermStart: dateAt(edd, 39, 0),
      fullTermEnd: dateAt(edd, 40, 6),
      lateTermStart: dateAt(edd, 41, 0),
      postTermStart: dateAt(edd, 42, 0),
      edd: edd
    };
  }
  var api = {
    isIso: isIso, toDayNum: toDayNum, fromDayNum: fromDayNum, addDays: addDays,
    diffDays: diffDays, todayIso: todayIso, localDate: localDate, validCycle: validCycle,
    eddFromLmp: eddFromLmp, eddFromConception: eddFromConception, origin: origin,
    dateAt: dateAt, status: status, milestones: milestones, termOf: termOf
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DDLCore = api;
})(typeof window !== 'undefined' ? window : this);
