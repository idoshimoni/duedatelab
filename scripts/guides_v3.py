"""Rebuilds the three pilot week guides (11, 8, 16) around one job each,
with a worked example in static HTML and a small date tool. Idempotent.
Run: python3 scripts/guides_v3.py && python3 scripts/build.py"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY, TODAY_LONG = "2026-12-18", "December 18, 2026"
NOTE = '<p class="dl-gtool-note">Runs on this device. Nothing is saved or sent.</p>'

TOOLS = {
11: ('what-week-on-scan-day', 'What week will I be on scan day?', '''
<p>Appointments are often described by week, and scan reports write your stage as weeks plus days. Here is how that maps to a calendar, using an example due date of July 13, 2027.</p>
<ul>
<li>Week 11 runs from <b>December 22 to December 28, 2026</b>. That is 11+0 to 11+6.</li>
<li>An appointment on Thursday, December 24 falls at <b>11 weeks, 2 days</b>, written 11+2.</li>
<li>One on Tuesday, December 29 falls at <b>12 weeks, 0 days</b>, written 12+0. A new week starts on the same weekday every time.</li>
</ul>
<div class="dl-gtool"><h3>Check your own appointment date</h3>
<form id="gt-scan" method="dialog" novalidate>
<div class="dl-row dl-row-2"><div class="dl-field"><label class="dl-label" for="gt-scan-edd">Estimated due date</label><input class="dl-input" type="date" id="gt-scan-edd" name="edd"></div>
<div class="dl-field"><label class="dl-label" for="gt-scan-on">Appointment date</label><input class="dl-input" type="date" id="gt-scan-on" name="on"></div></div>
<p class="dl-err" role="alert"></p><button type="submit" class="dl-btn dl-btn-inline">Show my week on that day</button></form>
<div class="dl-gtool-out" role="status" hidden></div>''' + NOTE + '''</div>
<p><b>Reading the notation.</b> The first number is completed weeks and the second is extra days, from 0 to 6. So 11+2 means eleven full weeks and two days. "Week 11" covers all seven days from 11+0 to 11+6.</p>
<p><b>If your due date changes.</b> A scan can lead your care team to revise the due date. Every week then shifts by the same number of days. A due date that moves three days later makes the same appointment three days earlier in the count, so 11+2 becomes 10+6. Enter the new due date above to see it. For other dates, use the <a href="/pregnancy/date-calculator/">pregnancy date calculator</a> or the full <a href="/pregnancy/calendar/">pregnancy calendar</a>.</p>'''),
8: ('why-do-my-dates-disagree', 'Why do my dates disagree?', '''
<p>Around week 8 many people notice two different answers for how far along they are. The usual reason is cycle length. Here is an example with a last period that started on October 2, 2026.</p>
<div class="pl-table-scroll"><table class="pl-compare-table"><caption class="dl-sr">How cycle length changes the due date for the same last period</caption>
<thead><tr><th scope="col">Cycle length</th><th scope="col">Estimated due date</th><th scope="col">Week 8 runs</th></tr></thead>
<tbody><tr><th scope="row">28 days</th><td>July 9, 2027</td><td>Nov 27 to Dec 3, 2026</td></tr>
<tr><th scope="row">32 days</th><td>July 13, 2027</td><td>Dec 1 to Dec 7, 2026</td></tr></tbody></table></div>
<p>The four extra days in the cycle move everything four days later. A calculator that assumes 28 days and one that asks for your cycle length will disagree by exactly that amount.</p>
<p><b>Recorded period and dating start are different things.</b> Your recorded last period is the date you remember, October 2 in this example. The dating start is a calculated date, the due date minus 280 days. With a 32-day cycle that is October 6. Week counts run from the dating start, which is why a count made from the calendar date of your period can be a few days ahead.</p>
<div class="dl-gtool"><h3>Try your own dates</h3>
<form id="gt-cycle" method="dialog" novalidate>
<div class="dl-row dl-row-2"><div class="dl-field"><label class="dl-label" for="gt-cycle-lmp">First day of last period</label><input class="dl-input" type="date" id="gt-cycle-lmp" name="lmp"></div>
<div class="dl-field"><label class="dl-label" for="gt-cycle-n">Cycle length, in days</label><input class="dl-input" type="number" id="gt-cycle-n" name="cycle" value="28" min="21" max="45" step="1" inputmode="numeric"></div></div>
<p class="dl-err" role="alert"></p><button type="submit" class="dl-btn dl-btn-inline">Compare the two dates</button></form>
<div class="dl-gtool-out" role="status" hidden></div>''' + NOTE + '''</div>
<p><b>Dates worth taking to a booking appointment.</b> Having these written down makes the dating conversation quicker:</p>
<ul><li>The first day of your last period, and how sure you are of it.</li><li>Your usual cycle length, and whether it varies.</li><li>The date of your first positive test.</li><li>A conception or embryo transfer date, if you know one.</li><li>The date and result of any scan you have already had.</li></ul>
<p>Your care team decides which date to use. If they give you a due date from a scan, that date replaces the estimate from your period. See <a href="/articles/due-date-vs-conception-date">due date vs conception date</a> for how the two reference points relate.</p>'''),
16: ('what-dates-to-put-in-my-calendar', 'What dates should I put in my calendar now?', '''
<p>By week 16 the next few weeks are easier to plan if they have real dates. This is a planning table for weeks 16, 18 and 20, shown with an example due date of July 13, 2027. Enter your own due date to replace the example.</p>
<div class="dl-gtool"><h3>Use your own due date</h3>
<form id="gt-plan" method="dialog" novalidate>
<div class="dl-field"><label class="dl-label" for="gt-plan-edd">Estimated due date</label><input class="dl-input" type="date" id="gt-plan-edd" name="edd"></div>
<p class="dl-err" role="alert"></p><button type="submit" class="dl-btn dl-btn-inline">Put my dates in the table</button></form>
<div class="dl-gtool-out" role="status" hidden></div>''' + NOTE + '''</div>
<div class="pl-table-scroll" id="gt-plan-print-area"><table class="pl-compare-table" id="gt-plan-table"><caption id="gt-plan-cap">Example dates, from a due date of July 13, 2027.</caption>
<thead><tr><th scope="col">Week</th><th scope="col">Dates</th><th scope="col">Appointment or plan</th><th scope="col">Notes</th></tr></thead>
<tbody><tr data-week="16" data-example="Jan 26 to Feb 1, 2027"><th scope="row">Week 16</th><td class="gt-dates">Jan 26 to Feb 1, 2027</td><td></td><td></td></tr>
<tr data-week="18" data-example="Feb 9 to Feb 15, 2027"><th scope="row">Week 18</th><td class="gt-dates">Feb 9 to Feb 15, 2027</td><td></td><td></td></tr>
<tr data-week="20" data-example="Feb 23 to Mar 1, 2027"><th scope="row">Week 20</th><td class="gt-dates">Feb 23 to Mar 1, 2027</td><td></td><td></td></tr></tbody></table></div>
<p><button type="button" class="dl-btn dl-btn-inline dl-btn-forest" id="gt-plan-print">Print this table</button></p>
<p><b>This is a calendar, not a care schedule.</b> The table shows when each week falls. It does not say what should happen in those weeks. Your midwife or doctor sets your appointments, and timings differ between countries and services. Write in what your own care team has told you.</p>
<p>For every week through to your due date, with the same dates, open the full <a href="/pregnancy/calendar/">pregnancy calendar</a>. It prints, and it can add your key dates to your own calendar.</p>'''),
}
REMOVE = {11: ['Use our Due Date Calculator'], 8: ['Use our Due Date Calculator'], 16: ['Use our Due Date Calculator', 'Booking your antenatal care']}

for w, (tid, title, body) in TOOLS.items():
    p = ROOT / f'pregnancy/week-by-week/{w}-weeks-pregnant/index.html'; s = p.read_text()
    if 'dl-gtool' in s: print(w, 'already rebuilt'); continue
    a = s.index('<article class="pl-legal"'); b = s.index('</article>', a); art = s[a:b]
    # 1. Tool section after the opening paragraph.
    m = re.search(r'(<div class="pl-article-meta">.*?</div>\s*<p>.*?</p>)', art, re.S)
    art = art.replace(m.group(1), m.group(1) + '\n\n<h2 id="%s">%s</h2>%s\n' % (tid, title, body), 1)
    # 2. Remove repeated sections.
    removed = []
    for t in REMOVE[w]:
        mm = re.search(r'<h2 id="([^"]+)">%s</h2>.*?(?=<h2[ >])' % re.escape(t), art, re.S)
        if mm: removed.append(mm.group(1)); art = art.replace(mm.group(0), '')
    # 3. Safety: keep the sourced callout and the cited paragraph, drop the commentary, add the directory link.
    ms = re.search(r'(<h2 id="safety[^"]*">.*?</h2>.*?)(<p>A weekly symptom list.*?</p>\s*)(?=<h2[ >])', art, re.S)
    if ms: art = art.replace(ms.group(2), '<p>For who to contact where you live, see <a href="/pregnancy/is-this-normal/">where to get medical advice in pregnancy</a>.</p>\n\n')
    else: print('  safety commentary not found in', w)
    s = s[:a] + art + s[b:]
    # 4. Contents list.
    for rid in removed: s = re.sub(r'<li><a href="#%s">.*?</a></li>' % re.escape(rid), '', s)
    s = s.replace('<summary>On this page</summary><ol>', '<summary>On this page</summary><ol><li><a href="#%s">%s</a></li>' % (tid, title), 1)
    # 5. Dates and scripts.
    s = re.sub(r'<time datetime="[0-9-]+">Last updated [A-Za-z]+ \d+, \d+</time>', '<time datetime="%s">Last updated %s</time>' % (TODAY, TODAY_LONG), s, count=1)
    s = re.sub(r'"dateModified":"[0-9-]+"', '"dateModified":"%s"' % TODAY, s)
    if 'guide-tools.js' not in s:
        s = s.replace('<script src="/assets/weekpage.js', '<script src="/assets/pregnancy-core.js?v=1"></script>\n<script src="/assets/guide-tools.js?v=1"></script>\n<script src="/assets/weekpage.js', 1)
    p.write_text(s); print(w, 'rebuilt, removed', removed)
