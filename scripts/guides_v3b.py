"""Second pass on the pilot guides (8, 11, 16): cut to one job each, with the
safety section rewritten emergency-first from NHS pages checked 2026-12-18.
Also reorders the bleeding callout emergency-first on every other guide.
Run once: python3 scripts/guides_v3b.py && python3 scripts/build.py"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY, TODAY_LONG = "2026-12-18", "December 18, 2026"
def c(n): return '<sup class="pl-cite"><a href="#source-%d">[%d]</a></sup>' % (n, n)
BLEED_SRC = '<a href="https://www.nhs.uk/pregnancy/common-symptoms/vaginal-bleeding/">Vaginal bleeding in pregnancy</a>: NHS. Emergency and urgent routes for bleeding. Last verified 2026-12-18.'
def bleed(n):
    return ('<div class="dl-urgent" role="note" aria-label="Bleeding in pregnancy"><h3>Bleeding</h3>'
            '<p><b>Call 999 if you are pregnant and bleeding and</b> you have severe tummy pain, pain in your shoulder, you feel sick, faint or dizzy, you lose consciousness, or the bleeding is heavy enough to soak a pad soon after putting it on.' + c(n) + ' Outside the UK, call your local emergency number.</p>'
            '<p><b>Get urgent help for light bleeding or spotting.</b> Call your maternity unit if you have the number. If you are less than 20 weeks pregnant, an early pregnancy unit may be able to help. If you cannot reach either, call NHS 111.' + c(n) + ' Bleeding in pregnancy is not always serious, but it can need urgent treatment.</p></div>')
DIRECTORY = '<p>These are the routes for England. For who to contact where you live, see <a href="/pregnancy/is-this-normal/">where to get medical advice in pregnancy</a>.</p>'
def close(w):
    prev = '<a href="/pregnancy/week-by-week/%d-weeks-pregnant/">week %d</a>' % (w - 1, w - 1)
    nxt = '<a href="/pregnancy/week-by-week/%d-weeks-pregnant/">week %d</a>' % (w + 1, w + 1)
    return ('<h2 id="your-dates">More dates</h2>\n<p>See every week with its dates in the <a href="/pregnancy/calendar/">pregnancy calendar</a>, or check a single day with the <a href="/pregnancy/date-calculator/">date calculator</a>. Guides: %s, %s.</p>' % (prev, nxt))
def sources(items):
    return ('<h2 id="sources">Sources</h2>\n<div class="pl-sources">\n  <ol>\n' + ''.join('    <li id="source-%d">%s</li>\n' % (i + 1, t) for i, t in enumerate(items)) + '  </ol>\n</div>\n')

G = {}
G[11] = dict(
  lead='With a July 13, 2027 due date, a scan on December 24, 2026 falls at 11 weeks and 2 days, written 11+2. This page shows how to work that out for your own appointment.',
  tool_edits=[(re.compile(r'<li>An appointment on Thursday, December 24.*?</li>\s*', re.S), ''),
              (re.compile(r'<p><b>If your due date changes\.</b>.*?</p>', re.S), '')],
  after='''<h2 id="if-your-dates-change">If your dates change, and what to bring</h2>
<p>A scan can lead your care team to revise the due date. Every week then shifts by the same number of days. A due date that moves three days later makes the same appointment three days earlier in the count, so 11+2 becomes 10+6. Run the tool again with the date your care team has agreed.</p>
<p>Keep three dates written down and separate: the first day of your last period, the date of any scan, and the due date you were given. Hospitals in England usually offer a dating scan between 8 and 14 weeks.''' + c(1) + '''</p>

<h2 id="this-week">Week 11 in brief</h2>
<p>Your baby is about 41 mm from head to bottom, about the size of a fig. The fingers and toes are separating, and tiny fingernails and ears are in place. Your baby is already moving, but you will not feel it for several weeks yet.''' + c(1) + '''</p>

<h2 id="when-to-get-help">When to get help</h2>
''' + bleed(2) + '''
<p><b>Pain.</b> See a midwife or doctor as soon as possible if stomach pain hurts a lot.''' + c(1) + '''</p>
''' + DIRECTORY,
  src=['<a href="https://www.nhs.uk/best-start-in-life/pregnancy/week-by-week-guide-to-pregnancy/1st-trimester/week-11/">Week 11</a>: NHS Best Start in Life. Size, development, scan window and pain advice. Last verified 2026-04-30.', BLEED_SRC])
G[8] = dict(
  lead='Two calculators can use the same October 2 period date and give due dates four days apart if they assume different cycle lengths. This page shows why, and lets you check your own dates.',
  tool_edits=[(re.compile(r'<p>Around week 8 many people notice.*?</p>', re.S), '<p>The example uses a last period that started on October 2, 2026.</p>'),
              (re.compile(r'<p>The four extra days in the cycle.*?</p>\s*<p><b>Recorded period and dating start are different things\.</b>.*?</p>', re.S),
               '<p>The four extra days in the cycle move every date four days later. October 2 stays in your record as the date you remember. The calculation starts from the dating start, which is the due date minus 280 days: October 6 in the 32-day example. That is why a count made from the calendar date of your period can run a few days ahead.</p>'),
              (re.compile(r'<p><b>Dates worth taking to a booking appointment\.</b>.*?</p>', re.S),
               '<p><b>Dates worth taking to a booking appointment.</b> In England the booking appointment usually happens between 8 and 12 weeks.' + c(5) + ' Having these written down makes the dating conversation quicker:</p>'),
              (re.compile(r'<p>Your care team decides which date to use\..*?</p>', re.S),
               '<p>Your care team decides which date to use. A dating scan is offered around 10 to 14 weeks in England,' + c(6) + ' and a due date from a scan replaces the estimate from your period.</p>')],
  after='''<h2 id="this-week">Week 8 in brief</h2>
<p>Your baby is around 16 mm long. The arms, legs and head are growing, and the placenta is getting ready to take over supplying nutrients and oxygen.''' + c(1) + ''' Tiredness, sickness and needing to pee more often are common now.''' + c(1) + ''' Symptoms vary a lot between people and from day to day. Nausea is very common in early pregnancy and usually clears by weeks 16 to 20.''' + c(2) + '''</p>

<h2 id="when-to-get-help">When to get help</h2>
''' + bleed(3) + '''
<p><b>Vomiting.</b> Call your midwife, GP or 111 if you are vomiting and you have very dark urine or have not had a pee in more than 8 hours, cannot keep food or fluids down for 24 hours, feel very weak, dizzy or faint when standing up, have tummy pain, a high temperature, vomit blood or have lost weight.''' + c(2) + '''</p>
<p><b>Ectopic pregnancy.</b> Symptoms usually develop between the 4th and 12th weeks of pregnancy.''' + c(4) + ''' A website cannot tell you the cause of a symptom. Act on the bleeding and pain signs above and get advice.</p>
''' + DIRECTORY,
  src=['<a href="https://www.nhs.uk/best-start-in-life/pregnancy/week-by-week-guide-to-pregnancy/1st-trimester/week-8/">Week 8</a>: NHS Best Start in Life. Size, development and common symptoms. Last verified 2026-04-30.',
       '<a href="https://www.nhs.uk/pregnancy/common-symptoms/vomiting-and-morning-sickness/">Vomiting and morning sickness</a>: NHS. Timing of nausea and when to call. Last verified 2026-12-18.',
       BLEED_SRC,
       '<a href="https://www.nhs.uk/conditions/ectopic-pregnancy/symptoms/">Symptoms, ectopic pregnancy</a>: NHS. Symptom timing. Last verified 2026-04-30.',
       '<a href="https://www.nhs.uk/pregnancy/your-pregnancy-care/your-antenatal-appointments/">Your antenatal appointments</a>: NHS. Booking appointment timing. Last verified 2026-04-30.',
       '<a href="https://www.nhs.uk/pregnancy/your-pregnancy-care/12-week-scan/">12-week scan</a>: NHS. Dating scan window and purpose. Last verified 2026-04-30.'])
G[16] = dict(
  lead='Use your due date to put weeks 16, 18 and 20 on your calendar. Add appointments only when your care team confirms them.',
  tool_edits=[(re.compile(r'<p>By week 16 the next few weeks are easier to plan if they have real dates\. '), '<p>'),
              (re.compile(r'<p><b>This is a calendar, not a care schedule\.</b>.*?</p>', re.S), '<p><b>This is a calendar, not a care schedule.</b> The rows show when each week falls, not what should happen in it.</p>'),
              (re.compile(r'<p>For every week through to your due date.*?</p>', re.S), '')],
  after='''<h2 id="using-the-rows">How to use the rows</h2>
<p>Write in a visit only once your care team has confirmed it. Not every row needs an appointment, and timings differ between countries and services. You may see a midwife around week 16, who will check your blood pressure and a urine sample.''' + c(1) + ''' In England a scan is offered between 18 and 21 weeks.''' + c(5) + ''' Use the notes column for questions as you think of them, so they are to hand on the day.</p>

<h2 id="this-week">Week 16 in brief</h2>
<p>Your baby is around 11.6 cm from head to bottom, about the size of an avocado, and growing quickly. The nervous system is developing, so your baby can start to move their arms and legs.''' + c(1) + '''</p>

<h2 id="when-to-get-help">When to get help</h2>
''' + bleed(2) + '''
<div class="dl-urgent" role="note" aria-label="Symptoms that need checking"><h3>Headache, vision, swelling or feeling very unwell</h3>
<p><b>Get urgent medical help</b> if you have a severe headache that does not go away with simple painkillers, vision problems such as blurring or flashing lights, pain below the ribs, sudden swelling of your face, hands or feet, vomiting, or you feel very unwell. Call your maternity unit if you have the number, or 111 if you cannot. These can be signs of pre-eclampsia and need to be checked immediately. It is most likely from 20 weeks but can happen at any point in pregnancy.''' + c(3) + '''</p></div>
<div class="dl-urgent" role="note" aria-label="Your baby's movements"><h3>Your baby's movements</h3>
<p>You should start to feel your baby move between 16 and 24 weeks. With a first baby it may not be until after 20 weeks. Tell your midwife if you have felt nothing by 24 weeks.''' + c(4) + '''</p>
<p><b>Once you know your baby's usual pattern, call your midwife or maternity unit immediately</b> if your baby is moving less than usual, you cannot feel your baby moving, or the pattern changes. Do not wait until the next day, even if it is the middle of the night.''' + c(4) + '''</p></div>
''' + DIRECTORY,
  src=['<a href="https://www.nhs.uk/best-start-in-life/pregnancy/week-by-week-guide-to-pregnancy/2nd-trimester/week-16/">Week 16</a>: NHS Best Start in Life. Size, development and routine checks. Last verified 2026-04-30.',
       BLEED_SRC,
       '<a href="https://www.nhs.uk/conditions/pre-eclampsia/">Pre-eclampsia</a>: NHS. Symptoms that need checking and who to call. Last verified 2026-12-18.',
       '<a href="https://www.nhs.uk/pregnancy/keeping-well/your-babys-movements/">Your baby\'s movements</a>: NHS. When movements start and what to do if they change. Last verified 2026-12-18.',
       '<a href="https://www.nhs.uk/pregnancy/your-pregnancy-care/your-antenatal-appointments/">Your antenatal appointments</a>: NHS. Scan window at 18 to 21 weeks. Last verified 2026-04-30.'])

for w, g in G.items():
    p = ROOT / f'pregnancy/week-by-week/{w}-weeks-pregnant/index.html'; s = p.read_text()
    if 'id="when-to-get-help"' in s: print(w, 'already cut'); continue
    a = s.index('<article class="pl-legal"'); b = s.index('</article>', a); art = s[a:b]
    head = re.search(r'^.*?<div class="pl-article-meta">.*?</div>', art, re.S).group(0)
    head = re.sub(r'<span>\d+ min read</span>', '<span>3 min read</span>', head)
    tool = re.search(r'<h2 id="(?:what-week-on-scan-day|why-do-my-dates-disagree|what-dates-to-put-in-my-calendar)">.*?(?=<h2[ >])', art, re.S).group(0)
    for rx, rep in g['tool_edits']:
        tool, n = rx.subn(lambda m: rep, tool, count=1)
        if not n: print('  edit miss', w, rx.pattern[:40])
    # each tool's alert gets an id and its inputs point at it
    eid = 'gt-err-%d' % w
    tool = tool.replace('<p class="dl-err" role="alert"></p>', '<p class="dl-err" id="%s" role="alert"></p>' % eid)
    tool = re.sub(r'(<input class="dl-input"[^>]*?)>', r'\1 aria-describedby="%s">' % eid, tool)
    art = head + '\n\n<p>' + g['lead'] + '</p>\n\n' + tool.rstrip() + '\n\n' + g['after'] + '\n\n' + close(w) + '\n\n' + sources(g['src'])
    s = s[:a] + art + s[b:]
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (i, re.sub(r'<[^>]+>', '', t)) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', art))
    s = re.sub(r'(<summary>On this page</summary><ol>).*?(</ol>)', lambda m: m.group(1) + toc + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'<time datetime="[0-9-]+">Last updated [A-Za-z]+ \d+, \d+</time>', '<time datetime="%s">Last updated %s</time>' % (TODAY, TODAY_LONG), s, count=1)
    words = len(re.sub(r'<[^>]+>', ' ', art[:art.index('<h2 id="sources">')]).split())
    p.write_text(s); print(w, 'cut to', words, 'words incl. meta')

# Other guides: emergency route first in the bleeding callout.
OLD_EARLY = re.compile(r'If you are pregnant and have light bleeding or spotting, contact your maternity unit if you have one, an early pregnancy unit if you are under 20 weeks and have access to one, or NHS 111 if you cannot reach those services\. Call emergency services for bleeding with severe tummy pain, shoulder pain, faintness, dizziness, loss of consciousness, or heavy bleeding that soaks a pad soon after putting it on\.')
NEW = ('Call 999 if you are pregnant and bleeding and you have severe tummy pain, pain in your shoulder, you feel sick, faint or dizzy, you lose consciousness, or the bleeding is heavy enough to soak a pad soon after putting it on. '
       'For light bleeding or spotting, get urgent help: call your maternity unit if you have the number, an early pregnancy unit if you are less than 20 weeks pregnant and have access to one, or NHS 111 if you cannot reach those services.')
OLD_MID = re.compile(r'If you have bleeding or spotting, NHS says to get advice from a healthcare professional; call your maternity unit if you have the number, use an early pregnancy unit if you are under 20 weeks and have access to one, or call NHS 111 if you cannot reach those services\.')
for w in range(4, 18):
    if w in G: continue
    p = ROOT / f'pregnancy/week-by-week/{w}-weeks-pregnant/index.html'; s = p.read_text()
    t, n1 = OLD_EARLY.subn(NEW, s); t, n2 = OLD_MID.subn(NEW, t)
    if t != s: p.write_text(t)
    print(w, 'callout updated' if n1 + n2 else 'CALLOUT NOT MATCHED')
