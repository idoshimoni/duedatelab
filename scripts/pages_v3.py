"""Generates the Phase 2 pages: /pregnancy/calendar/, /pregnancy/date-calculator/
and the week explorer section of /pregnancy/week-by-week/.
Run: python3 scripts/pages_v3.py && python3 scripts/build.py"""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTES = json.load(open(ROOT / "scripts/week-notes.json"))
TODAY, TODAY_LONG = "2026-12-18", "December 18, 2026"
PERSON = '{"@type":"Person","@id":"https://duedatelab.com/about#noa-lind","name":"Noa Lind","url":"https://duedatelab.com/about#noa-lind"}'

def head(path, title, desc, name, crumbs):
    url = "https://duedatelab.com" + path
    bc = ",".join('{"@type":"ListItem","position":%d,"name":"%s","item":"https://duedatelab.com%s"}' % (i + 1, n, u) for i, (n, u) in enumerate(crumbs))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<link rel="canonical" href="{url}"/>
<meta name="robots" content="index,follow"/>
<link rel="icon" href="/favicon.svg" type="image/svg+xml"/>
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32"/>
<link rel="icon" href="/favicon-16.png" type="image/png" sizes="16x16"/>
<link rel="apple-touch-icon" href="/apple-touch-icon-180.png"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<link rel="manifest" href="/site.webmanifest"/>
<meta name="theme-color" content="#182D29"/>
<meta property="og:type" content="website"/>
<meta property="og:title" content="{title} | DueDateLab"/>
<meta property="og:description" content="{desc}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="https://duedatelab.com/og-image.png"/>
<meta property="og:image:width" content="1200"/>
<meta property="og:image:height" content="630"/>
<meta property="og:image:alt" content="DueDateLab, the illustrated pregnancy calendar"/>
<meta property="og:site_name" content="DueDateLab"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="{title} | DueDateLab"/>
<meta name="twitter:description" content="{desc}"/>
<meta name="twitter:image" content="https://duedatelab.com/og-image.png"/>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":["WebApplication","WebPage"],"name":"{name}","description":"{desc}","url":"{url}","inLanguage":"en","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","isAccessibleForFree":true,"offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}},"datePublished":"{TODAY}","dateModified":"{TODAY}","author":{PERSON},"publisher":{{"@type":"Organization","name":"DueDateLab","url":"https://duedatelab.com/"}}}}</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{bc}]}}</script>
<title>{title} | DueDateLab</title>
<meta name="description" content="{desc}"/>
<link rel="stylesheet" href="/assets/styles.css?v=38">
</head>
<body class="dl" data-calculator="{path.strip('/').split('/')[-1]}">
<!-- ddl:header --><!-- /ddl:header -->
'''

FOOT = '''
<!-- ddl:footer --><!-- /ddl:footer -->
<script src="/assets/app.js?v=22"></script>
<script src="/assets/pregnancy-core.js?v=1"></script>
<script src="/assets/calendar.js?v=2"></script>
<script src="/assets/ddl.js?v=4" defer></script>
</body>
</html>
'''
BYLINE = f'<p class="pl-byline">Created by <a href="/about#noa-lind">Noa Lind, creator of DueDateLab</a> · Last updated <time datetime="{TODAY}">{TODAY_LONG}</time></p>'
SOURCES = '''<section class="pl-sources"><h2>Sources</h2><ol>
<li><a href="https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2017/05/methods-for-estimating-the-due-date" target="_blank" rel="noopener">ACOG: Methods for Estimating the Due Date (Committee Opinion 700)</a></li>
<li><a href="https://www.nichd.nih.gov/ncmhep/initiatives/know-your-terms/moms" target="_blank" rel="noopener">NICHD: Know Your Terms (early, full, late and post-term)</a></li>
<li><a href="https://www.nhs.uk/pregnancy/finding-out/due-date-calculator/" target="_blank" rel="noopener">NHS: Due date calculator</a></li>
</ol></section>'''

def stage_label(w):
    return "Early term" if w in (37, 38) else "Full term" if w in (39, 40) else "Late term" if w == 41 else "Post-term" if w == 42 else ""
def tri(w): return 1 if w < 14 else 2 if w < 28 else 3

# ---------- Calendar ----------
rows = "".join('<tr data-week="%d"><th scope="row">Week %d</th><td class="cal-meta">Trimester %d%s</td><td class="cal-size">%s</td><td class="cal-dates"></td></tr>' % (
    w, w, tri(w), (" · " + stage_label(w)) if stage_label(w) else "", NOTES[str(w)][0].capitalize() if str(w) in NOTES else "", ) for w in range(1, 43))
calendar = head("/pregnancy/calendar/", "Pregnancy Calendar: Every Week With Dates",
    "Turn a due date into a week-by-week pregnancy calendar with real dates. Print it, or add the key dates to your own calendar. Runs on your device.",
    "Pregnancy Calendar", [("Home", "/"), ("Pregnancy", "/pregnancy/"), ("Pregnancy Calendar", "/pregnancy/calendar/")]) + '''
<main id="main" class="pl-page dl-v3">
<section class="dl-stage dl-calcstage"><div class="dl-wrap dl-calc">
<div class="dl-card">
  <h1 class="dl-h1">Pregnancy calendar</h1>
  <p class="dl-lede">Enter a due date to put real dates on every week.</p>
  <form id="cal-form" method="dialog" novalidate>
    <div class="dl-field"><label class="dl-label" for="cal-edd">Estimated due date</label>
    <input class="dl-input" type="date" id="cal-edd" name="edd" aria-describedby="cal-err"></div>
    <p class="dl-hint" id="cal-saved-note" hidden>Filled in from the date you chose to save on this device.</p>
    <p class="dl-err" id="cal-err" role="alert"></p>
    <button type="submit" class="dl-btn">Build my calendar</button>
    <p class="dl-privacy">No account. Dates stay on this device. Do not know your due date? <a href="/">Calculate it first</a>.</p>
    <noscript><p class="dl-privacy">Adding your dates needs JavaScript. The week table below works without it.</p></noscript>
  </form>
</div>
<aside class="dl-calc-side" aria-label="What you get"><p class="dl-tag">What you get</p>
<p class="dl-calc-answer">Every week from 1 to 42 with its dates, trimester and term stage. Print it, or add five key dates to your own calendar.</p></aside>
</div></section>
<section class="dl-band-apricot dl-calout" id="cal-out" hidden aria-labelledby="cal-out-h"><div class="dl-wrap">
  <h2 class="dl-sr" id="cal-out-h">Your key dates</h2>
  <dl class="dl-keydates dl-keydates-4">
    <div><dt>Estimated due date</dt><dd id="cal-due"></dd></div>
    <div><dt>Second trimester starts</dt><dd id="cal-t2"></dd></div>
    <div><dt>Third trimester starts</dt><dd id="cal-t3"></dd></div>
    <div><dt>Full term</dt><dd id="cal-ft"></dd></div>
  </dl>
  <div class="dl-calactions">
    <button type="button" class="dl-btn dl-btn-inline" id="cal-print">Print this calendar</button>
    <button type="button" class="dl-btn dl-btn-inline dl-btn-forest" id="cal-ics">Add key dates to my calendar (.ics)</button>
    <label class="dl-check"><input type="checkbox" id="cal-discreet"> Use discreet event names, for shared calendars</label>
  </div>
  <p class="dl-sr" id="cal-status" role="status" aria-atomic="true"></p>
</div></section>
<div class="dl-body dl-body-wide">
  <h2 id="weeks">All 42 weeks</h2>
  <p>Week numbers are completed weeks, counted from the dating start, which is the due date minus 280 days. Week 10 covers 10 weeks 0 days to 10 weeks 6 days. The due date falls at 40 weeks 0 days, and the calendar continues through week 42. Size comparisons are playful, not measurements.</p>
  <div class="pl-table-scroll"><table class="pl-compare-table" id="cal-table"><caption class="dl-sr">Pregnancy weeks with trimester, stage, size comparison and dates</caption>
  <thead><tr><th scope="col">Week</th><th scope="col">Trimester and stage</th><th scope="col">Size comparison</th><th scope="col" class="cal-dates-h">Your dates</th></tr></thead>
  <tbody>''' + rows + '''</tbody></table></div>
  <h2>How the calendar is built</h2>
  <p>Everything is counted from one starting point. The second trimester starts at 14 weeks 0 days and the third at 28 weeks 0 days. Early term is 37 weeks 0 days to 38 weeks 6 days, full term is 39 weeks 0 days to 40 weeks 6 days, late term is 41 weeks 0 days to 41 weeks 6 days, and post-term starts at 42 weeks 0 days.<sup class="pl-cite"><a href="#source-2">[2]</a></sup> The same rules drive the <a href="/">due date calculator</a>, and the formulas and test cases are on the <a href="/methodology/due-date-calculator">methodology page</a>.</p>
  <p>A due date is an estimate. A first-trimester ultrasound is the most accurate way to date a pregnancy,<sup class="pl-cite"><a href="#source-1">[1]</a></sup> so if your care team has given you a date from a scan, use that date here.</p>
  <h2>About the calendar file</h2>
  <p>The .ics file is created in your browser and holds five all-day entries: the start of the second and third trimesters, the start of early term and full term, and the estimated due date. Nothing is uploaded. If your calendar is shared with other people, tick the discreet names option before you download.</p>
  <h2>Related tools</h2>
  <ul><li><a href="/pregnancy/date-calculator/">Pregnancy date calculator</a>: what date is a given week, or how far along on a given date.</li><li><a href="/pregnancy/weeks-to-months/">Weeks to months</a>: how many months each week is.</li><li><a href="/pregnancy/week-by-week/">Week by week</a>: an illustrated explorer for weeks 4 to 41.</li></ul>
  ''' + SOURCES.replace('<li>', '<li id="source-X">').replace('id="source-X"', 'id="source-1"', 1).replace('id="source-X"', 'id="source-2"', 1).replace('id="source-X"', 'id="source-3"', 1) + '''
  <p>This tool is for planning, not diagnosis. For anything about your health, see <a href="/pregnancy/is-this-normal/">where to get medical advice</a>.</p>
  ''' + BYLINE + '''
</div>
</main>
''' + FOOT

# ---------- Date calculator ----------
datecalc = head("/pregnancy/date-calculator/", "Pregnancy Date Calculator: Week to Date and Date to Week",
    "What date will I be 20 weeks? How far along will I be on a given day? Convert between pregnancy weeks and calendar dates from your due date.",
    "Pregnancy Date Calculator", [("Home", "/"), ("Pregnancy", "/pregnancy/"), ("Pregnancy Date Calculator", "/pregnancy/date-calculator/")]) + '''
<main id="main" class="pl-page dl-v3">
<section class="dl-stage dl-calcstage"><div class="dl-wrap dl-calc">
<div class="dl-card">
  <h1 class="dl-h1">Pregnancy date calculator</h1>
  <p class="dl-lede">Convert between pregnancy weeks and calendar dates.</p>
  <form id="dc-form" method="dialog" novalidate>
    <div class="dl-field"><label class="dl-label" for="dc-edd">Estimated due date</label>
    <input class="dl-input" type="date" id="dc-edd" name="edd" aria-describedby="dc-err"></div>
    <p class="dl-hint" id="dc-saved-note" hidden>Filled in from the date you chose to save on this device.</p>
    <fieldset class="dl-seg"><legend>What do you want to know?</legend>
      <div class="dl-seg-track dl-seg-2">
        <label><input type="radio" name="q" value="week" checked>The date of a week</label>
        <label><input type="radio" name="q" value="date">The week on a date</label>
      </div></fieldset>
    <div class="dl-row dl-row-2" id="dc-field-week">
      <div class="dl-field"><label class="dl-label" for="dc-week">Weeks</label><input class="dl-input" type="number" id="dc-week" name="week" value="20" min="0" max="42" step="1" inputmode="numeric" aria-describedby="dc-err"></div>
      <div class="dl-field"><label class="dl-label" for="dc-day">Days</label><input class="dl-input" type="number" id="dc-day" name="day" value="0" min="0" max="6" step="1" inputmode="numeric" aria-describedby="dc-err"></div>
    </div>
    <div class="dl-field" id="dc-field-date" hidden><label class="dl-label" for="dc-date">Date to check</label>
    <input class="dl-input" type="date" id="dc-date" name="date" aria-describedby="dc-err"></div>
    <p class="dl-err" id="dc-err" role="alert"></p>
    <button type="submit" class="dl-btn">Calculate</button>
    <p class="dl-privacy">No account. Dates stay on this device. Do not know your due date? <a href="/">Calculate it first</a>.</p>
    <noscript><p class="dl-privacy">This calculator needs JavaScript. The method and worked example below work without it.</p></noscript>
  </form>
</div>
<aside class="dl-calc-side" aria-label="Result">
  <div id="dc-out" hidden><p class="dl-tag">Result</p><p class="dl-date" id="dc-big"></p><p class="dl-calc-note" id="dc-sub"></p></div>
  <div id="dc-intro"><p class="dl-tag">Example</p><p class="dl-calc-answer">With a due date of July 13, 2027, 20 weeks 0 days falls on Tuesday, February 23, 2027.</p></div>
  <p class="dl-sr" id="dc-status" role="status" aria-atomic="true"></p>
</aside>
</div></section>
<div class="dl-body">
  <h2>How the conversion works</h2>
  <p>Pregnancy weeks are counted from a dating start, which is the estimated due date minus 280 days. A week and day converts to a date by adding (weeks × 7 + days) to that start. A date converts to a week by counting the days from the start and dividing by 7. The whole number is the completed weeks and the remainder is the days.</p>
  <h2>Worked example</h2>
  <p>A due date of July 13, 2027 gives a dating start of October 6, 2026. Twenty weeks is 140 days, and October 6, 2026 plus 140 days is February 23, 2027. Going the other way, December 18, 2026 is 73 days after the start, which is 10 weeks and 3 days.</p>
  <h2>When this is useful</h2>
  <ul><li>Working out the date range for an appointment your care team has described by week.</li><li>Checking how far along you will be on a trip, a work deadline or a family event.</li><li>Comparing two due dates, for example one from your last period and one from a scan, by entering each in turn.</li></ul>
  <p>If your due date changes after a scan, enter the new date. A first-trimester ultrasound is the most accurate way to date a pregnancy.<sup class="pl-cite"><a href="#source-1">[1]</a></sup></p>
  <h2>Related tools</h2>
  <ul><li><a href="/pregnancy/calendar/">Pregnancy calendar</a>: all 42 weeks with dates, to print or add to your calendar.</li><li><a href="/pregnancy/weeks-to-months/">Weeks to months</a>.</li><li><a href="/">Due date calculator</a>.</li></ul>
  ''' + SOURCES.replace('<li>', '<li id="source-X">').replace('id="source-X"', 'id="source-1"', 1).replace('id="source-X"', 'id="source-2"', 1).replace('id="source-X"', 'id="source-3"', 1) + '''
  <p>This tool is for planning, not diagnosis. For anything about your health, see <a href="/pregnancy/is-this-normal/">where to get medical advice</a>.</p>
  ''' + BYLINE + '''
</div>
</main>
''' + FOOT

for path, html in (("pregnancy/calendar/index.html", calendar), ("pregnancy/date-calculator/index.html", datecalc)):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(html); print("wrote", path)

# ---------- Week explorer on the hub ----------
cards = []
for w in range(4, 42):
    name, cap = NOTES[str(w)]
    st = stage_label(w)
    link = '<a href="/pregnancy/week-by-week/%d-weeks-pregnant/">Read the week %d guide</a>' % (w, w) if w <= 17 else ''
    cards.append('<li id="week-%d" data-week="%d"><img src="/assets/weeks/week-%02d.webp" alt="" width="112" height="112" loading="lazy">'
                 '<div><h3>Week %d</h3><p class="wk-meta">Trimester %d%s</p><p>About the size of %s. %s</p><p class="wk-dates"></p>%s</div></li>'
                 % (w, w, w, w, tri(w), " · " + st if st else "", name, cap, link))
explorer = ('<!-- wk-explorer -->\n<section class="dl-stage dl-wkx" id="wk-explorer" aria-labelledby="wkx-h"><div class="dl-wrap">'
            '<h2 class="dl-h2" id="wkx-h">Every week from 4 to 41</h2>'
            '<p class="dl-wkx-lede">A size comparison for each week, with the trimester and term stage. Weeks 4 to 17 link to a full guide. '
            'Size comparisons are playful, not measurements.</p>'
            '<p class="dl-wkx-lede" id="wk-saved-note" hidden>Dates are shown from the due date you chose to save on this device.</p>'
            '<p class="dl-wkx-jump">Jump to: <a href="#week-4">weeks 4 to 13</a> <a href="#week-14">weeks 14 to 27</a> <a href="#week-28">weeks 28 to 41</a> '
            '<a href="/pregnancy/calendar/">Calendar with your dates</a></p>'
            '<ul class="dl-wkx-list">' + "".join(cards) + '</ul></div></section>\n<!-- /wk-explorer -->')
p = ROOT / "pregnancy/week-by-week/index.html"; s = p.read_text()
if 'wk-explorer' in s: print('hub already built'); raise SystemExit
s = re.sub(r'(<main id="main" class="pl-page)(?: dl-v3)?(">)', r'\1 dl-v3\2\n' + explorer.replace('\\', '\\\\'), s, count=1)
s = s.replace('<title>Pregnancy Week by Week: Weeks 4 to 17 | DueDateLab</title>', '<title>Pregnancy Week by Week: Every Week From 4 to 41 | DueDateLab</title>')
for src in ('pregnancy-core.js?v=1', 'calendar.js?v=2'):
    if src not in s: s = s.replace('<script src="/assets/ddl.js', '<script src="/assets/%s"></script>\n<script src="/assets/ddl.js' % src, 1)
s = re.sub(r'(<time datetime=")[0-9-]+(">Last updated )[A-Za-z]+ \d+, \d+', r'\g<1>%s\g<2>%s' % (TODAY, TODAY_LONG), s, count=1)
s = re.sub(r'"dateModified":"[0-9-]+"', '"dateModified":"%s"' % TODAY, s, count=1)
p.write_text(s); print("hub explorer written")
