"""One-time, idempotent restructure of the inner templates for design v3.
Calculators: forest stage with the form on a paper card and the short answer
beside it. Week pages: forest spread with a static 40-week dial. Field labels
are tied to their inputs. Run: python3 scripts/templates_v3.py"""
import json, math, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTES = json.load(open(ROOT / "scripts/week-notes.json"))
TRI = {1: "First trimester", 2: "Second trimester", 3: "Third trimester"}

def pt(a, r):
    t = math.radians(a); return 200 + r * math.sin(t), 200 - r * math.cos(t)

def dial(week):
    ticks = []
    for w in range(41):
        a = 225 + w * 6.75; mj = w in (0, 14, 28, 40)
        x1, y1 = pt(a, 162); x2, y2 = pt(a, 174 - (30 if mj else 21))
        ticks.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (x1, y1, x2, y2, ' class="mj"' if mj else ''))
    nums = "".join('<span style="left:%.1f%%;top:%.1f%%">%d</span>' % (pt(225 + w * 6.75, 124)[0] / 4, pt(225 + w * 6.75, 124)[1] / 4, w) for w in (0, 14, 28, 40))
    sx, sy = pt(225, 174); ex, ey = pt(495, 174)
    arc = "M%.2f %.2f A174 174 0 1 1 %.2f %.2f" % (sx, sy, ex, ey)
    p = min(1, week / 40); dx, dy = pt(225 + 270 * p, 174)
    return ('<figure class="dl-dial dl-dial-static"><svg viewBox="0 0 400 400" aria-hidden="true" focusable="false">'
            '<path class="dl-dial-track" d="%s"/><g class="dl-dial-ticks">%s</g>'
            '<path class="dl-dial-fill" d="%s" pathLength="1000" stroke-dasharray="%.1f 1000"/>'
            '<circle class="dl-dial-now" r="13" cx="%.2f" cy="%.2f"/></svg>'
            '<div class="dl-dial-nums" aria-hidden="true">%s<span class="dl-dial-unit">Weeks</span></div>'
            '<div class="dl-dial-disc"><img src="/assets/weeks/week-%02d.webp" alt="" width="208" height="208" fetchpriority="high"></div>'
            '</figure>') % (arc, "".join(ticks), arc, p * 1000, dx, dy, nums, week)

def label_fields(s):
    n = [0]
    def fix(m):
        block = m.group(0)
        if re.search(r'<label[^>]*\sfor=', block) or '<label' not in block: return block
        ctrls = re.findall(r'<(?:input|select)\b[^>]*>', block)
        ctrls = [c for c in ctrls if 'type="radio"' not in c and 'type="checkbox"' not in c and 'type="hidden"' not in c]
        if len(ctrls) != 1: return block
        c = ctrls[0]; mid = re.search(r'\sid="([^"]+)"', c)
        if mid: cid = mid.group(1)
        else:
            nm = re.search(r'\sname="([^"]+)"', c); n[0] += 1
            cid = 'f-' + (nm.group(1) if nm else str(n[0]))
            block = block.replace(c, c.replace('<input', '<input id="%s"' % cid, 1).replace('<select', '<select id="%s"' % cid, 1), 1)
        return re.sub(r'<label(?=[\s>])', '<label for="%s"' % cid, block, count=1)
    return re.sub(r'<div class="pl-field"[^>]*>.*?</div>', fix, s, flags=re.S)

def calculator(s):
    if 'dl-calcstage' in s or '<div class="pl-card">' not in s: return s
    m = re.search(r'<main id="main" class="pl-page">\s*<div class="pl-card">(.*?</form>)\s*</div>\s*(<div class="pl-answer"[^>]*>(.*?)</div>)', s, re.S)
    if not m: return s
    card, answer = m.group(1), m.group(3).strip()
    card = re.sub(r'<div class="pl-card-hero".*?</div>\s*', '', card, flags=re.S)
    by = re.search(r'\s*<p class="pl-byline"[^>]*>.*?</p>', card, re.S)
    byline = by.group(0).strip() if by else ''
    if by: card = card.replace(by.group(0), '')
    card = card.replace('<h1 class="pl-h1">', '<h1 class="pl-h1 dl-h1">').replace('<p class="pl-sub">', '<p class="pl-sub dl-lede">')
    answer = re.sub(r'^<strong>Short answer:</strong>\s*', '', answer)
    stage = ('<main id="main" class="pl-page dl-v3">\n<section class="dl-stage dl-calcstage"><div class="dl-wrap dl-calc">\n'
             '<div class="dl-card">' + card + '\n</div>\n'
             '<aside class="dl-calc-side" aria-label="Short answer"><p class="dl-tag">Short answer</p>'
             '<p class="dl-calc-answer">' + answer + '</p></aside>\n</div></section>\n<div class="dl-body">')
    s = s[:m.start()] + stage + s[m.end():]
    end = s.rfind('</main>')
    s = s[:end] + (byline + '\n' if byline else '') + '</div>\n' + s[end:]
    return s

def week(s, w):
    if 'dl-weekstage' in s: return s
    m = re.search(r'<main id="main" class="pl-page">\s*<article class="pl-legal">\s*(<nav class="pl-article-breadcrumb".*?</nav>)\s*(<div class="pl-mine[^>]*></div>)\s*<h1>.*?</h1>\s*<div class="pl-weekglance">.*?</div></div>\s*<nav class="pl-weekstrip".*?</nav>', s, re.S)
    if not m: print('  week pattern miss', w); return s
    tri = 1 if w < 14 else 2 if w < 28 else 3
    name, cap = NOTES[str(w)]
    prev = '<a class="dl-ghost" href="/pregnancy/week-by-week/%d-weeks-pregnant/">Week %d</a>' % (w - 1, w - 1) if w > 4 else ''
    nxt = ('<a class="dl-ghost" href="/pregnancy/week-by-week/%d-weeks-pregnant/">Week %d</a>' % (w + 1, w + 1) if w < 17
           else '<a class="dl-ghost" href="/#wk-h">Explore later weeks</a>')
    stage = ('<main id="main" class="pl-page dl-v3">\n<section class="dl-stage dl-weekstage"><div class="dl-wrap dl-weekhero">\n<div>'
             + m.group(1) +
             '<h1 class="dl-h1">%d weeks pregnant</h1>'
             '<p class="dl-weekline"><img class="dl-weekmini" src="/assets/weeks/week-%02d.webp" alt="" width="112" height="112">'
             '<span><b>%s · Guide week %d of 40</b>About the size of %s. A playful comparison, not a measurement.</span></p>'
             '<nav class="dl-dialnav dl-weeknav" aria-label="Browse weeks">%s<a class="dl-linkbtn" href="/pregnancy/week-by-week/">All weeks</a>%s</nav>'
             '</div>\n<div class="dl-weekdial">%s</div>\n</div></section>\n'
             '<article class="pl-legal">\n    %s') % (w, w, TRI[tri], w, name, prev, nxt, dial(w), m.group(2))
    return s[:m.start()] + stage + s[m.end():]

n = 0
for p in sorted(ROOT.rglob('*.html')):
    rel = p.relative_to(ROOT).as_posix()
    if rel.startswith(('node_modules', '.git')): continue
    s = t = p.read_text()
    t = label_fields(t)
    if rel != 'index.html': t = calculator(t)
    mw = re.match(r'pregnancy/week-by-week/(\d+)-weeks-pregnant/index.html', rel)
    if mw: t = week(t, int(mw.group(1)))
    t = re.sub(r'\s*<div class="pl-card-hero" aria-hidden="true">.*?</div>', '', t, flags=re.S)
    if t != s: p.write_text(t); n += 1; print(rel)
print(n, 'files')
