"""DueDateLab chrome v2 (2026-12): header, mobile menu and footer.

One source for every page. Rendered between marker comments so build.py
can replace it reliably:
    <!-- ddl:header --> ... <!-- /ddl:header -->
    <!-- ddl:footer --> ... <!-- /ddl:footer -->
"""

CALCULATORS = [
    ("/", "Due Date Calculator", "From last period, conception or a known date"),
    ("/pregnancy/calendar/", "Pregnancy Calendar", "All 40 weeks with your dates, to print or export"),
    ("/pregnancy/date-calculator/", "Pregnancy Date Calculator", "Week to date, and date to week"),
    ("/pregnancy/weeks-to-months/", "Weeks to Months", "How many months is each pregnancy week"),
    ("/conception-calculator", "Conception Calculator", "Estimate when conception happened"),
    ("/ovulation-calculator", "Ovulation Calculator", "Estimated fertile window"),
    ("/period-calculator", "Period Calculator", "Next period and cycle calendar"),
    ("/baby-percentile", "Baby Percentile", "WHO growth standards"),
    ("/sleep-needs-by-age", "Sleep Needs by Age", "Recommended sleep, 0 to 18 years"),
    ("/chinese-gender-chart", "Chinese Gender Chart", "For fun, not evidence-based"),
]
PRIMARY = [
    ("/pregnancy/week-by-week/", "Week by week"),
    ("/articles/", "Articles"),
    ("/about", "About"),
]
FOOTER = [
    ("Calculators", [
        ("/", "Due Date Calculator"),
        ("/pregnancy/calendar/", "Pregnancy Calendar"),
        ("/pregnancy/date-calculator/", "Pregnancy Date Calculator"),
        ("/pregnancy/weeks-to-months/", "Weeks to Months"),
        ("/conception-calculator", "Conception Calculator"),
        ("/ovulation-calculator", "Ovulation Calculator"),
        ("/period-calculator", "Period Calculator"),
        ("/calculators/", "All calculators"),
    ]),
    ("Pregnancy", [
        ("/pregnancy/week-by-week/", "Week by week"),
        ("/articles/", "Articles"),
        ("/methodology/", "How the calculators work"),
        ("/pregnancy/is-this-normal/", "Where to get medical advice"),
    ]),
    ("DueDateLab", [
        ("/about", "About"),
        ("/editorial-policy", "Editorial policy"),
        ("/privacy", "Privacy"),
        ("/terms", "Terms"),
        ("/disclaimer", "Disclaimer"),
        ("/contact", "Contact"),
    ]),
]

LOGO = ('<a class="dl-logo" href="/" aria-label="DueDateLab home">'
        '<svg width="30" height="30" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
        '<path d="M8 46 Q 22 46, 28 32 T 50 14" stroke="currentColor" stroke-width="5" stroke-linecap="round" fill="none"/>'
        '<circle class="dl-logo-dot" cx="50" cy="14" r="7"/><circle cx="8" cy="46" r="3.5" fill="currentColor"/></svg>'
        '<span>DueDate<em>Lab</em></span></a>')


def _cur(url, current):
    return ' aria-current="page"' if url.rstrip("/") == current.rstrip("/") and (url != "/" or current == "/") else ""


def header(current):
    calc_items = "".join(
        '<li><a href="%s"%s>%s<small>%s</small></a></li>' % (u, _cur(u, current), t, d) for u, t, d in CALCULATORS)
    primary = "".join('<a href="%s"%s>%s</a>' % (u, _cur(u, current), t) for u, t in PRIMARY)
    burger = ('<li class="dl-burger-h">Calculators</li>'
              + "".join('<li><a href="%s"%s>%s</a></li>' % (u, _cur(u, current), t) for u, t, _ in CALCULATORS)
              + '<li class="dl-burger-h">More</li>'
              + "".join('<li><a href="%s"%s>%s</a></li>' % (u, _cur(u, current), t) for u, t in PRIMARY))
    return ('<!-- ddl:header -->'
            '<a class="dl-skip" href="#main">Skip to content</a>'
            '<header class="dl-header"><div class="dl-wrap dl-header-in">' + LOGO +
            '<nav class="dl-nav" aria-label="Main">'
            '<details class="dl-menu"><summary>Calculators</summary><ul class="dl-menu-list">' + calc_items + '</ul></details>'
            + primary + '</nav>'
            '<details class="dl-burger"><summary aria-label="Menu"><span class="dl-burger-ico"></span></summary>'
            '<ul class="dl-burger-list">' + burger + '</ul></details>'
            '</div></header>'
            '<!-- /ddl:header -->')


def footer(current):
    cols = "".join(
        '<div><h2>%s</h2><ul>%s</ul></div>' % (
            h, "".join('<li><a href="%s">%s</a></li>' % (u, t) for u, t in items))
        for h, items in FOOTER)
    return ('<!-- ddl:footer -->'
            '<footer class="dl-footer"><div class="dl-wrap dl-footer-in">'
            '<div>' + LOGO + '<p>A private pregnancy calendar and calculators. No account, and your dates are calculated on your device.</p>'
            '<p>Made by one independent creator, not a clinician. <a href="/about">About DueDateLab</a>.</p></div>'
            + cols + '</div>'
            '<div class="dl-wrap dl-footer-base">&copy; 2026 DueDateLab. Information for planning, not medical advice. '
            'For anything about your health, contact your midwife, doctor or <a href="/pregnancy/is-this-normal/">local services</a>.</div>'
            '<div class="pl-cookie" data-cookie role="region" aria-label="Cookie consent">'
            '<div class="pl-cookie-text">We use analytics cookies to measure traffic, only if you accept. '
            'Your calculator dates are never collected. See our <a href="/privacy">Privacy Policy</a>.</div>'
            '<button class="pl-cookie-btn" data-cookie-dismiss type="button">Decline</button>'
            '<button class="pl-cookie-btn accept" data-cookie-dismiss type="button">Accept</button>'
            '</div></footer>'
            '<!-- /ddl:footer -->')
