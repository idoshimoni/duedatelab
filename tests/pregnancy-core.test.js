/* Run: node tests/pregnancy-core.test.js */
var C = require('../assets/pregnancy-core.js');
var n = 0, fail = 0;
function eq(a, b, msg) { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { fail++; console.log('FAIL', msg, 'got', a, 'want', b); } }
// Reference vector agreed at the plan gate.
var edd = C.eddFromLmp('2026-10-02', 32);
eq(edd, '2027-07-13', 'LMP 2 Oct 2026, 32-day cycle');
var s = C.status(edd, '2026-12-18');
eq([s.weeks, s.day], [10, 3], '10w3d on 18 Dec 2026');
var m = C.milestones(edd);
eq([m.fullTermStart, m.fullTermEnd], ['2027-07-06', '2027-07-19'], 'full term window');
// Known due date reproduces the same outputs.
var s2 = C.status('2027-07-13', '2026-12-18');
eq([s2.weeks, s2.day, C.milestones('2027-07-13').fullTermStart], [10, 3, '2027-07-06'], 'known EDD agrees');
// Conception method: conception = EDD - 266.
eq(C.eddFromConception(C.addDays(edd, -266)), edd, 'conception agrees');
// 28-day cycle, plain Naegele.
eq(C.eddFromLmp('2026-10-02', 28), '2027-07-09', 'Naegele 28-day');
// Trimester boundaries.
var e = '2027-07-09';
eq(C.status(e, C.dateAt(e, 13, 6)).trimester, 1, '13w6d is T1');
eq(C.status(e, C.dateAt(e, 14, 0)).trimester, 2, '14w0d is T2');
eq(C.status(e, C.dateAt(e, 27, 6)).trimester, 2, '27w6d is T2');
eq(C.status(e, C.dateAt(e, 28, 0)).trimester, 3, '28w0d is T3');
// Term boundaries.
eq(C.status(e, C.dateAt(e, 36, 6)).term, 'before-term', '36w6d');
eq(C.status(e, C.dateAt(e, 37, 0)).term, 'early-term', '37w0d');
eq(C.status(e, C.dateAt(e, 38, 6)).term, 'early-term', '38w6d');
eq(C.status(e, C.dateAt(e, 39, 0)).term, 'full-term', '39w0d');
eq(C.status(e, C.dateAt(e, 40, 6)).term, 'full-term', '40w6d');
eq(C.status(e, C.dateAt(e, 41, 0)).term, 'late-term', '41w0d');
eq(C.status(e, C.dateAt(e, 41, 6)).term, 'late-term', '41w6d');
eq(C.status(e, C.dateAt(e, 42, 0)).term, 'post-term', '42w0d');
eq(C.dateAt(e, 40, 0), e, '40w0d is the due date');
eq(C.status(e, C.addDays(e, 1)).pastDue, true, 'day after EDD is past due');
// Leap day and year boundaries.
eq(C.addDays('2028-02-28', 1), '2028-02-29', 'leap day exists in 2028');
eq(C.addDays('2027-02-28', 1), '2027-03-01', 'no leap day in 2027');
eq(C.eddFromLmp('2027-05-25', 28), '2028-02-29', 'EDD can land on a leap day');
eq(C.diffDays('2028-03-01', '2028-02-28'), 2, 'diff across leap day');
// DST: civil-date arithmetic is unaffected by clock changes (EU 2027-03-28, US 2027-03-14).
eq(C.diffDays('2027-03-29', '2027-03-27'), 2, 'across EU spring DST');
eq(C.addDays('2027-10-30', 2), '2027-11-01', 'across EU autumn DST');
// Before the origin and far outside the illustrated range.
var early = C.status(e, '2026-09-01');
eq([early.started, early.trimester], [false, null], 'date before origin');
eq(C.status(e, '2027-09-01').term, 'post-term', 'well past due stays post-term, not clamped');
// Input validation.
eq(C.eddFromLmp('2026-10-02', 20), null, 'cycle 20 rejected');
eq(C.eddFromLmp('2026-10-02', 46), null, 'cycle 46 rejected');
eq(C.eddFromLmp('2026-10-02', 28.5), null, 'fractional cycle rejected');
eq(C.eddFromLmp('2026-02-30', 28), null, 'impossible date rejected');
eq(C.eddFromLmp('02/10/2026', 28), null, 'non-ISO date rejected');
// todayIso uses the local civil date even just after local midnight.
eq(C.todayIso(new Date(2026, 11, 18, 0, 0, 1)), '2026-12-18', 'local midnight');
console.log(n - fail + '/' + n + ' passed');
process.exit(fail ? 1 : 0);
