"""Folds five methodology pages into their calculators as a visible
"How this is calculated" section (id="method"), written from the live code,
keeps each page's method sources, removes the old pages and adds 301s.
Idempotent. Run: python3 scripts/method_v3.py && python3 scripts/build.py --accept-inventory"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
M = {
'period-calculator': '''
<p>The calculator does date arithmetic on two numbers you enter. It does not use any other information about you.</p>
<ul>
<li><b>Next period</b> = first day of last period + cycle length. Following cycles repeat the same step.</li>
<li><b>Estimated ovulation</b> = first day of last period + (cycle length − 14 days). This assumes the time from ovulation to the next period is about 14 days.</li>
<li><b>Fertile window</b> = the five days before estimated ovulation, plus ovulation day.</li>
<li><b>Cycle days</b> are counted inclusively. Day 1 is the first day of your period.</li>
</ul>
<h3>Worked example</h3>
<p>A period that starts on December 1, 2026 with a 28-day cycle gives a next period on December 29, then January 26 and February 23, 2027. Estimated ovulation is December 15, shown as cycle day 15, and the fertile window is December 10 to 15. With a 32-day cycle every date moves four days later.</p>
<h3>Limits of the inputs</h3>
<p>Cycle length must be a whole number from 21 to 45 days. Period length is used only to draw the calendar. It defaults to 5 days and is kept between 2 and 8. A last period date in the future is rejected.</p>
<h3>What this cannot know</h3>
<p>The forecast assumes every cycle is the same length. Real cycles vary, so each later cycle is less certain than the one before, and a one-day change in cycle length moves the third forecast by three days. It is a planning aid, not contraception and not a pregnancy test.</p>''',
'ovulation-calculator': '''
<p>The estimate comes from two numbers you enter.</p>
<ul>
<li><b>Estimated ovulation</b> = first day of last period + (cycle length − 14 days). The 14 days are the usual gap between ovulation and the next period.</li>
<li><b>Fertile window</b> = the five days before estimated ovulation, plus ovulation day, six days in total.</li>
<li><b>Cycle days</b> in the result are counted inclusively. Day 1 is the first day of your period, so a date 14 days after it is shown as cycle day 15.</li>
</ul>
<h3>Worked example</h3>
<p>A period that starts on December 1, 2026 with a 28-day cycle gives an estimated ovulation on December 15 and a fertile window of December 10 to 15, shown as days 10 to 15 of the cycle. With a 35-day cycle ovulation moves to December 22 and the window to December 17 to 22, days 17 to 22.</p>
<h3>Limits of the inputs</h3>
<p>Cycle length must be a whole number from 21 to 35 days. The range is narrower than on the period calculator because a fixed 14-day estimate is only reasonable for regular cycles. Outside that range, dates alone are a poor guide to ovulation.</p>
<h3>What this cannot know</h3>
<p>This is a calendar estimate. It does not detect ovulation, and the day varies between people and between cycles. It is not contraception. Ovulation tests or advice from a clinician are better guides if timing matters to you.</p>''',
'sleep-needs-by-age': '''
<p>The tool is a lookup, not a calculation. It converts the age you enter to months and returns the recommended range for that age band.</p>
<div class="pl-table-scroll"><table class="pl-compare-table"><caption class="dl-sr">Recommended total sleep in 24 hours by age band</caption>
<thead><tr><th scope="col">Age band</th><th scope="col">Total sleep in 24 hours</th></tr></thead><tbody>
<tr><th scope="row">0 to 3 months</th><td>14 to 17 hours</td></tr><tr><th scope="row">4 to 11 months</th><td>12 to 16 hours</td></tr>
<tr><th scope="row">1 to 2 years</th><td>11 to 14 hours</td></tr><tr><th scope="row">3 to 5 years</th><td>10 to 13 hours</td></tr>
<tr><th scope="row">6 to 12 years</th><td>9 to 12 hours</td></tr><tr><th scope="row">13 to 18 years</th><td>8 to 10 hours</td></tr></tbody></table></div>
<p>Ranges for 4 months and older follow the American Academy of Sleep Medicine consensus endorsed by the American Academy of Pediatrics. The newborn range follows the National Sleep Foundation recommendation. Both are listed in the method sources below.</p>
<h3>Units and boundaries</h3>
<p>An age in years is multiplied by 12. A child of 12 months falls in the 1 to 2 years band, and a child of exactly 3 years (36 months) falls in the 3 to 5 years band. Ages from 0 months to 18 years are accepted.</p>
<h3>What this cannot know</h3>
<p>These are population ranges for healthy children. Individual children differ, and the split between night sleep and naps shown in the result is a typical pattern, not a target. Talk to your child's doctor about persistent sleep problems.</p>''',
'conception-calculator': '''
<p>The calculator offers four starting points. Each one is date arithmetic on what you enter.</p>
<ul>
<li><b>Last menstrual period.</b> Conception = first day of last period + 14 days + (cycle length − 28). Due date = first day of last period + 280 days + (cycle length − 28).</li>
<li><b>Ultrasound scan.</b> The scan date minus the measured age (weeks × 7 + days) gives an equivalent dating start. Conception = that start + 14 days. Due date = that start + 280 days.</li>
<li><b>IVF transfer.</b> Conception = transfer date − embryo age (3 or 5 days). Due date = conception + 266 days.</li>
<li><b>Child's birth date.</b> Conception = birth date − 266 days. This assumes a birth at exactly 40 weeks, so it is the roughest of the four.</li>
</ul>
<p>In every case the fertile window shown is the five days before the estimated conception date, plus that day.</p>
<h3>Worked examples</h3>
<p>A last period on October 2, 2026 with a 32-day cycle gives a conception estimate of October 20, 2026 and a due date of July 13, 2027. A scan on December 18, 2026 measuring 10 weeks and 3 days gives a dating start of October 6, a conception estimate of October 20 and the same due date.</p>
<h3>Limits of the inputs</h3>
<p>Cycle length must be a whole number from 21 to 45 days. Scan age must be whole weeks from 4 to 42 and extra days from 0 to 6. Anything else is rejected and no result is shown.</p>
<h3>What this cannot know</h3>
<p>Outside IVF, the day of conception is not observed. It is inferred, and the true day can differ by several days. A first-trimester ultrasound is the most accurate basis for dating, and your care team's dates take priority over this estimate.</p>''',
'chinese-gender-chart': '''
<p>This is a novelty lookup. It has no predictive value, and the evidence is covered in <a href="/articles/chinese-gender-chart-accuracy">Chinese gender chart accuracy</a>.</p>
<ul>
<li><b>Conception date.</b> Either the date you enter, or first day of last period + (cycle length − 14 days).</li>
<li><b>Lunar age.</b> Age in completed years at conception, plus one. One more year is added when conception falls before about January 20 to February 20, as an approximation of the lunar new year.</li>
<li><b>Lunar month.</b> The calendar month of the conception date shifted back by about 20 days.</li>
<li><b>Lookup.</b> The chart cell for that age and month gives the traditional "boy" or "girl" answer.</li>
</ul>
<h3>Limits</h3>
<p>The chart covers lunar ages 18 to 45. Lunar age and month are approximations, not a true lunar calendar conversion, so results near the lunar new year or a month boundary can differ from other versions of the chart. Cycle length, when used, must be a whole number from 21 to 45 days.</p>''',
}
redirects = []
for slug, body in M.items():
    mp = ROOT / 'methodology' / (slug + '.html'); cp = ROOT / (slug + '.html')
    c = cp.read_text()
    if 'id="method"' in c: print(slug, 'already merged'); continue
    ms = mp.read_text()
    src = re.search(r'<h2[^>]*>Sources</h2>\s*<section class="pl-sources">\s*(<ol>.*?</ol>)', ms, re.S).group(1)
    section = ('<section class="dl-method" id="method" aria-labelledby="method-h">\n<h2 id="method-h">How this is calculated</h2>' + body +
               '\n<h3>Method sources</h3>\n<div class="dl-method-sources">' + src + '</div>\n</section>\n')
    i = c.find('<section class="pl-sources"', c.index('<main'))
    if i == -1: i = c.rfind('<p class="pl-byline"')
    c = c[:i] + section + c[i:]
    c = re.sub(r'"dateModified":"[0-9-]+"', '"dateModified":"2026-12-18"', c)
    c = re.sub(r'(<p class="pl-byline">.*?Last updated <time datetime=")[0-9-]+(">)[A-Za-z]+ \d+, \d+', r'\g<1>2026-12-18\g<2>December 18, 2026', c, flags=re.S)
    cp.write_text(c); mp.unlink(); print(slug, 'merged')
    redirects += ['/methodology/%s  /%s#method  301' % (slug, slug), '/methodology/%s.html  /%s#method  301' % (slug, slug)]
# Internal links everywhere.
n = 0
for p in ROOT.rglob('*.html'):
    s = p.read_text(); t = s
    for slug in M:
        t = t.replace('https://duedatelab.com/methodology/' + slug, 'https://duedatelab.com/' + slug + '#method')
        t = re.sub(r'href="/methodology/%s(?:\.html)?"' % re.escape(slug), 'href="/%s#method"' % slug, t)
    if t != s: p.write_text(t); n += 1
print(n, 'files relinked')
if redirects:
    r = ROOT / '_redirects'; r.write_text(r.read_text().rstrip('\n') + '\n\n# Methodology pages folded into their calculators (2026-12).\n' + '\n'.join(redirects) + '\n')
