"""Adds a contents list to long reading pages (articles, week guides,
methodology, legal). Idempotent. Run: python3 scripts/toc_v3.py"""
import re, pathlib, html as H
ROOT = pathlib.Path(__file__).resolve().parent.parent
def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', H.unescape(re.sub(r'<[^>]+>', '', t)).lower()).strip('-')[:60]
n = 0
for p in sorted(ROOT.rglob('*.html')):
    s = p.read_text()
    if 'class="dl-toc"' in s or '<article class="pl-legal"' not in s: continue
    a0 = s.index('<article class="pl-legal"'); a1 = s.index('</article>', a0)
    art = s[a0:a1]; used = set(re.findall(r'\sid="([^"]+)"', s)); items = []
    def fix(m):
        attrs, inner = m.group(1), m.group(2)
        if 'pl-callout-title' in attrs or 'dl-' in attrs: return m.group(0)
        mid = re.search(r'\sid="([^"]+)"', attrs)
        if mid: i = mid.group(1)
        else:
            i = slug(inner) or 'section'; k = i; c = 2
            while k in used: k = '%s-%d' % (i, c); c += 1
            i = k; used.add(i); attrs += ' id="%s"' % i
        items.append((i, re.sub(r'<[^>]+>', '', inner).strip()))
        return '<h2%s>%s</h2>' % (attrs, inner)
    art2 = re.sub(r'<h2([^>]*)>(.*?)</h2>', fix, art, flags=re.S)
    if len(items) < 4: continue
    toc = ('<nav class="dl-toc" aria-label="On this page"><details open><summary>On this page</summary><ol>'
           + ''.join('<li><a href="#%s">%s</a></li>' % it for it in items) + '</ol></details></nav>\n')
    s = s[:a0] + '<div class="dl-readgrid">\n' + toc + art2 + '</article>\n</div>' + s[a1 + len('</article>'):]
    p.write_text(s); n += 1
print(n, 'pages')
