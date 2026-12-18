"""Builds the homepage <main> (hero with the 40-week dial, explorer, tools,
trust, questions). Run: python3 scripts/home_main.py  (rewrites index.html main)."""
import json, math, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTES = json.load(open(ROOT / "scripts/week-notes.json"))

def pt(a, r):
    t = math.radians(a)
    return 200 + r * math.sin(t), 200 - r * math.cos(t)

ticks = []
for w in range(41):
    a = 225 + w * 6.75
    major = w in (0, 14, 28, 40)
    x1, y1 = pt(a, 174 - 12); x2, y2 = pt(a, 174 - (30 if major else 21))
    ticks.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (x1, y1, x2, y2, ' class="mj"' if major else ''))
nums = []
for w in (0, 14, 28, 40):
    x, y = pt(225 + w * 6.75, 174 - 50)
    nums.append('<span style="left:%.1f%%;top:%.1f%%">%d</span>' % (x / 4, y / 4, w))
sx, sy = pt(225, 174); ex, ey = pt(495, 174)
ARC = "M%.2f %.2f A174 174 0 1 1 %.2f %.2f" % (sx, sy, ex, ey)

DIAL = ('<figure class="dl-dial" id="dd-dial">'
        '<svg viewBox="0 0 400 400" aria-hidden="true" focusable="false">'
        '<path class="dl-dial-track" d="%s"/><g class="dl-dial-ticks">%s</g>'
        '<path class="dl-dial-fill" id="dd-arc" d="%s" pathLength="1000" stroke-dasharray="275 1000"/>'
        '<rect class="dl-dial-view" id="dd-view-mark" x="-9" y="-9" width="18" height="18" hidden/>'
        '<circle class="dl-dial-now" id="dd-now" r="13" cx="0" cy="0"/>'
        '</svg>'
        '<div class="dl-dial-nums" aria-hidden="true">%s</div><p class="dl-dial-gap" id="dd-gap">Week 11</p>'
        '<div class="dl-dial-disc"><img id="dd-illo" src="/assets/weeks/week-11.webp" alt="" width="208" height="208" fetchpriority="high"></div>'
        '</figure>') % (ARC, "".join(ticks), ARC, "".join(nums))

tiles = []
for w in range(4, 42):
    tiles.append('<li data-week="%d" hidden><button type="button" aria-pressed="false">'
                 '<span class="dl-tile-disc"><img src="/assets/weeks/week-%02d.webp" alt="" width="128" height="128" loading="lazy"></span>'
                 '<b>Week %d</b><small>%s</small><i class="dl-tile-flag"></i></button></li>' % (w, w, w, NOTES[str(w)][0]))
opts = "".join('<option value="%d"%s>Week %d</option>' % (w, ' selected' if w == 11 else '', w) for w in range(4, 42))
guides = "".join('<li><a href="/pregnancy/week-by-week/%d-weeks-pregnant/">Week %d</a></li>' % (w, w) for w in range(4, 18))

MAIN = '''<main id="main" class="dl-main">
<section class="dl-stage" aria-labelledby="dd-h1">
  <div class="dl-wrap dl-hero">
    <div class="dl-card">
      <span class="dl-mini" aria-hidden="true"><svg viewBox="0 0 68 68"><path d="M14.2 53.8 A28 28 0 1 1 53.8 53.8" class="dl-dial-track"/><path d="M14.2 53.8 A28 28 0 0 1 11.4 19.5" class="dl-dial-fill"/></svg><img src="/assets/weeks/week-11.webp" alt="" width="44" height="44"></span>
      <h1 class="dl-h1" id="dd-h1">Due date <br class="dl-br">calculator</h1>
      <p class="dl-lede">Find your estimated due date and see where you are today.</p>
      <form id="dd-form" class="dl-form" method="dialog" novalidate>
        <fieldset class="dl-seg">
          <legend>Calculate from</legend>
          <div class="dl-seg-track">
            <label><input type="radio" name="mode" value="lmp" checked>Last period</label>
            <label><input type="radio" name="mode" value="conception">Conception</label>
            <label><input type="radio" name="mode" value="duedate">Known due date</label>
          </div>
        </fieldset>
        <div class="dl-row">
          <div class="dl-field" id="dd-field-lmp">
            <label class="dl-label" for="dd-lmp">First day of your last period</label>
            <input class="dl-input" type="date" id="dd-lmp" name="lmp" aria-describedby="dd-err">
          </div>
          <div class="dl-field" id="dd-field-conc" hidden>
            <label class="dl-label" for="dd-conc">Estimated conception date</label>
            <input class="dl-input" type="date" id="dd-conc" name="conception" aria-describedby="dd-err">
          </div>
          <div class="dl-field" id="dd-field-dd" hidden>
            <label class="dl-label" for="dd-dd">Your due date</label>
            <input class="dl-input" type="date" id="dd-dd" name="duedate" aria-describedby="dd-err">
          </div>
          <div class="dl-field" id="dd-field-cycle">
            <label class="dl-label" for="dd-cycle">Cycle length, in days</label>
            <input class="dl-input" type="number" id="dd-cycle" name="cycle" value="28" min="21" max="45" step="1" inputmode="numeric" aria-describedby="dd-cycle-hint dd-err">
          </div>
        </div>
        <p class="dl-hint" id="dd-cycle-hint">Leave the cycle at 28 if you are not sure.</p>
        <p class="dl-err" id="dd-err" role="alert"></p>
        <button type="submit" class="dl-btn" id="dd-submit">Calculate due date</button>
        <p class="dl-privacy">No account. Dates stay on this device.</p>
        <noscript><p class="dl-privacy">The calculator needs JavaScript. The example, the week guides and the method are available without it.</p></noscript>
      </form>
    </div>

    <div class="dl-cal" id="dd-panel" data-state="example">
      <p class="dl-tag" id="dd-tag">Example timeline · Dec 18, 2026</p>
      <h2 class="dl-kicker" id="dd-kicker" tabindex="-1" aria-label="Example estimated due date"><span id="dd-kicker-t">Estimated due date</span> · <span id="dd-day">Friday</span></h2>
      <p class="dl-date"><output id="dd-big" for="dd-lmp dd-conc dd-dd dd-cycle">July 9, 2027</output></p>
      <p class="dl-age" id="dd-along">Example · 11 weeks, 0 days · First trimester</p>
      <div class="dl-dialrow">
        <button type="button" class="dl-arrow" id="dd-prev" aria-label="Previous week">&#8592;</button>
        ''' + DIAL + '''
        <button type="button" class="dl-arrow" id="dd-next" aria-label="Next week">&#8594;</button>
      </div>
      <p class="dl-tri" id="dd-tri">About the size of a fig</p>
      <p class="dl-resetrow"><button type="button" class="dl-linkbtn" id="dd-reset" hidden>Reset example</button></p>
      <p class="dl-fine" id="dd-fruit-fine">Size comparison only. Every baby grows differently.</p>
      <p class="dl-basis" id="dd-sub">This is a sample. Enter your own date to see your calendar.</p>
      <p class="dl-edit" id="dd-edit" hidden><a href="#dd-form" id="dd-edit-link">Edit dates</a></p>
      <p class="dl-sr" id="dd-status" role="status" aria-atomic="true"></p>
    </div>
  </div>
</section>

<section class="dl-band dl-band-apricot" id="dd-dates" hidden aria-labelledby="dates-h">
  <div class="dl-wrap">
    <h2 class="dl-sr" id="dates-h">Your key dates</h2>
    <p class="dl-keybasis" id="dd-basis"></p>
    <dl class="dl-keydates">
      <div><dt id="dd-k1-l"></dt><dd id="dd-k1"></dd><p id="dd-k1-n"></p></div>
      <div><dt>Full term</dt><dd id="dd-fullterm"></dd><p>39 weeks 0 days to 40 weeks 6 days.</p></div>
      <div><dt>Broad birth window</dt><dd id="dd-window"></dd><p>37 weeks 0 days to 42 weeks 0 days. An estimate of timing, not a promise of a day.</p></div>
    </dl>
    <div class="dl-keymore">
      <details class="dl-table-alt">
        <summary>All dates as a table</summary>
        <table id="dd-table"><caption class="dl-sr">Your pregnancy dates</caption><tbody></tbody></table>
      </details>
      <div class="dl-remember">
        <label><input type="checkbox" id="dd-remember"> Remember my dates on this device</label>
        <small id="dd-remember-note">Off by default. If you tick it, your estimated due date is kept in this browser only, for up to 300 days, so the week pages can show your week. It is never sent anywhere.</small>
        <p id="dd-saved" hidden>Dates are saved on this device. <button type="button" class="dl-linkbtn" id="dd-forget">Forget saved dates</button></p>
      </div>
    </div>
  </div>
</section>

<section class="dl-stage dl-explore" aria-labelledby="wk-h">
  <div class="dl-wrap">
    <div class="dl-explore-head">
      <h2 class="dl-h2" id="wk-h">Explore your weeks</h2>
      <div class="dl-explore-nav" id="dd-explore-nav" hidden>
        <button type="button" class="dl-linkbtn" id="dd-reset2" hidden>Back to today</button>
        <button type="button" class="dl-arrow" id="dd-prev2" aria-label="Previous week">&#8592;</button>
        <label class="dl-sr" for="dd-week-select">Jump to week</label>
        <select id="dd-week-select" class="dl-select">''' + opts + '''</select>
        <button type="button" class="dl-arrow" id="dd-next2" aria-label="Next week">&#8594;</button>
      </div>
    </div>
    <ul class="dl-tiles" id="dd-weeks">''' + "".join(tiles) + '''</ul>
    <p class="dl-explore-cap" id="dd-cap" hidden></p>
    <details class="dl-guides"><summary>All week guides (4 to 17)</summary><ul>''' + guides + '''</ul></details>
    <p class="dl-explore-links"><a href="/pregnancy/week-by-week/">Week by week overview</a></p>
  </div>
</section>

<section class="dl-band dl-band-paper" aria-labelledby="tools-h">
  <div class="dl-wrap dl-split">
    <h2 class="dl-h2" id="tools-h">More date tools</h2>
    <ul class="dl-rows">
      <li><a href="/pregnancy/calendar/"><b>Pregnancy calendar</b><span>All 42 weeks with your dates. Print it, or add the key dates to your own calendar.</span></a></li>
      <li><a href="/pregnancy/date-calculator/"><b>Pregnancy date calculator</b><span>What date will I be 20 weeks? How far along on a given day?</span></a></li>
      <li><a href="/pregnancy/weeks-to-months/"><b>Weeks to months</b><span>How many months is 20 weeks? A converter and a full week 1 to 42 chart.</span></a></li>
      <li><a href="/conception-calculator"><b>Conception date</b><span>Work back from a due date or last period to when conception likely happened.</span></a></li>
      <li class="dl-rows-all"><a href="/calculators/"><b>All calculators</b></a></li>
    </ul>
  </div>
</section>

<section class="dl-band dl-band-mint" aria-labelledby="trust-h">
  <div class="dl-wrap">
    <h2 class="dl-sr" id="trust-h">About this calculator</h2>
    <div class="dl-trust">
      <div><h3>Who made this</h3><p>DueDateLab is made by one independent creator, not a clinician, writing as <a href="/about#noa-lind">Noa Lind</a>, a pen name. Pages are drafted with AI tools and checked against the sources they cite.</p></div>
      <div><h3>How dates are estimated</h3><p>The first day of your last period plus 280 days, adjusted for cycle length. Every week and trimester is counted from one starting point. <a href="/methodology/due-date-calculator">Formulas and test cases</a>.</p></div>
      <div><h3>What stays on this device</h3><p>The dates you type are never sent anywhere. Nothing is saved unless you tick "Remember my dates", which keeps one due date in this browser for up to 300 days. <a href="/privacy">Privacy policy</a>.</p></div>
    </div>
  </div>
</section>

<section class="dl-band dl-band-paper" aria-labelledby="faq-h">
  <div class="dl-wrap dl-split dl-split-read">
    <h2 class="dl-h2" id="faq-h">Questions and sources</h2>
    <div>
      <div class="dl-faq">
        <details><summary>How accurate is a due date calculator?</summary><p>A due date calculated from your last period is an estimate. Few babies arrive exactly on the predicted day. Pregnancy normally lasts 37 to 42 weeks from the first day of the last period.<sup><a href="#source-2">[2]</a></sup> An early ultrasound, especially in the first trimester, is the most precise way to date a pregnancy and is what your clinician will usually rely on.<sup><a href="#source-1">[1]</a></sup></p></details>
        <details><summary>What if my cycle is not 28 days?</summary><p>Enter your usual cycle length. A longer cycle shifts ovulation later, which moves the due date later by the same number of days; a shorter cycle moves it earlier. A 32-day cycle moves the due date 4 days later.</p></details>
        <details><summary>Is a last-period date or an ultrasound more accurate?</summary><p>A first-trimester ultrasound is the most accurate way to establish gestational age.<sup><a href="#source-1">[1]</a></sup> Last-period dating is close when cycles are regular, but it can be off by a week or more when cycles vary. This calculator does not take scan measurements. If your care team has given you a due date from a scan, choose "Known due date" and enter it.</p></details>
        <details><summary>What if I do not know my last period date?</summary><p>Use the conception option if you know when you conceived, or the known due date option if a clinician has already given you one. If you know neither, an early dating scan is the most reliable route.</p></details>
      </div>
      <div class="dl-sources">
        <strong>Sources</strong>
        <ol>
          <li id="source-1"><a href="https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2017/05/methods-for-estimating-the-due-date" target="_blank" rel="noopener">ACOG: Methods for Estimating the Due Date (Committee Opinion 700)</a></li>
          <li id="source-2"><a href="https://www.nhs.uk/pregnancy/finding-out/due-date-calculator/" target="_blank" rel="noopener">NHS: Due date calculator</a></li>
          <li id="source-3"><a href="https://www.nichd.nih.gov/ncmhep/initiatives/know-your-terms/moms" target="_blank" rel="noopener">NICHD: Know Your Terms (early, full, late and post-term)</a></li>
        </ol>
        <p>This tool is for planning, not diagnosis. Confirm your due date with your midwife or doctor, and see <a href="/pregnancy/is-this-normal/">where to get medical advice</a>. Created by <a href="/about#noa-lind">Noa Lind, creator of DueDateLab</a>. Last updated <time datetime="2026-12-18">December 18, 2026</time>.</p>
      </div>
    </div>
  </div>
</section>
</main>'''

p = ROOT / "index.html"
s = p.read_text()
s2 = re.sub(r'<main id="main".*?</main>', lambda m: MAIN, s, flags=re.S)
assert s2 != s or MAIN in s
p.write_text(s2)
print("main written", len(MAIN))
