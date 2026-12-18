#!/usr/bin/env python3
"""DueDateLab build and release check (2026-12).

    python3 scripts/build.py           # regenerate chrome on every page + sitemap.xml
    python3 scripts/build.py --check   # verify only; exit 1 on any problem

Run --check before every deploy, whichever path the deploy takes.

What it owns:
- Header, mobile drawer and footer on EVERY .html file (from canonical_block.py).
- sitemap.xml: one entry per indexable page, URL taken from the page's own
  canonical tag, lastmod taken from the page's own significant-change date
  (JSON-LD dateModified, else the visible "Last updated" date). Pages with
  no known date get no lastmod. Dates are never advanced for chrome changes.
- Release checks: internal links resolve, no retired claims or scripts,
  no form can submit by GET, date-engine tests pass.
"""
import os, re, sys, json, glob, subprocess, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import chrome  # noqa: E402

SITE = "https://duedatelab.com"
MONTHS = {m: i + 1 for i, m in enumerate(
    "January February March April May June July August September October November December".split())}
FORBIDDEN = [
    (r"adsbygoogle|googlesyndication", "advertising loader"),
    (r"amazon\.com|Amazon Associate\b|tag=duedatelab-20", "retired affiliate claim"),
    (r"DueDateLab Editorial", "retired anonymous byline"),
    (r"MedicalWebPage|\"reviewedBy\"|\"lastReviewed\"", "medical/review schema"),
    (r"37&ndash;42 weeks is full term", "wrong full-term wording"),
    (r"ddl_lmp'\s*,\s*iso|setItem\('ddl_lmp'", "silent date storage"),
]

def pages():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(f, ROOT)
        if rel.startswith(("node_modules", ".git")):
            continue
        out.append(rel)
    return out

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()

def canonical_of(html):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return m.group(1) if m else None

def is_indexable(html):
    m = re.search(r'<meta name="robots" content="([^"]*)"', html)
    return not (m and "noindex" in m.group(1))

def change_date(html):
    dates = re.findall(r'"dateModified":"(\d{4}-\d{2}-\d{2})', html)
    if dates:
        return max(dates)
    m = re.search(r"Last updated:?\s*(?:<time[^>]*>)?\s*([A-Z][a-z]+) (\d{1,2}), (\d{4})", html)
    if m and m.group(1) in MONTHS:
        return "%s-%02d-%02d" % (m.group(3), MONTHS[m.group(1)], int(m.group(2)))
    return None

def url_path(rel):
    """Clean URL path a file is served at on Cloudflare Pages."""
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[:-len("index.html")]
    return "/" + rel[:-len(".html")]

HEAD_ASSETS = ('<link rel="preload" href="/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>'
               '\n<link rel="stylesheet" href="/assets/styles.css?v=38">'
               '\n<link rel="stylesheet" href="/assets/ddl.css?v=10">')


def apply_chrome(rel, html):
    """Header, footer, shared head assets and body class on every page.
    First run migrates the pre-2026-12 chrome (pl-header / pl-drawer /
    pl-footer); later runs replace between the ddl markers."""
    url = "/404" if rel == "404.html" else url_path(rel)
    h, f = chrome.header(url), chrome.footer(url)
    if "<!-- ddl:header -->" in html:
        html = re.sub(r"<!-- ddl:header -->.*?<!-- /ddl:header -->", lambda m: h, html, flags=re.S)
    else:
        html, n = re.subn(r'<header class="pl-header".*?</header>\s*(?:<header class="pl-mobile-header".*?</header>\s*)?'
                          r'<nav id="mobile-navigation".*?</nav>', lambda m: h, html, count=1, flags=re.S)
        if not n:
            return html, False
    if "<!-- ddl:footer -->" in html:
        html = re.sub(r"<!-- ddl:footer -->.*?<!-- /ddl:footer -->", lambda m: f, html, flags=re.S)
    else:
        html, n = re.subn(r'<footer class="pl-footer".*?</footer>', lambda m: f, html, count=1, flags=re.S)
        if not n:
            return html, False
    # Head: self-hosted fonts, one stylesheet pair, no Google Fonts request.
    html = re.sub(r'<link rel="preconnect" href="https://fonts\.g[^>]*>\n?', "", html)
    html = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>\n?', "", html)
    html = re.sub(r'(?:<link rel="preload" href="/assets/fonts/inter-var\.woff2"[^>]*>\n)?<link rel="stylesheet" href="/assets/styles\.css\?v=\d+">(?:\n<link rel="stylesheet" href="/assets/ddl\.css\?v=\d+">)?',
                  lambda m: HEAD_ASSETS, html, count=1)
    # Body class and main landmark id.
    def body(m):
        tag = m.group(0)
        if re.search(r'class="[^"]*\bdl\b', tag):
            return tag
        if 'class="' in tag:
            return tag.replace('class="', 'class="dl ', 1)
        return tag[:-1] + ' class="dl">'
    html = re.sub(r"<body[^>]*>", body, html, count=1)
    if 'id="main"' not in html:
        html = re.sub(r"<main\b", '<main id="main"', html, count=1)
    if "/assets/ddl.js" not in html:
        html = html.replace("</body>", '<script src="/assets/ddl.js?v=4" defer></script>\n</body>', 1)
    return html, True


def build_sitemap():
    rows = []
    for rel in pages():
        if rel == "404.html":
            continue
        html = read(rel)
        canon = canonical_of(html)
        if not canon or not is_indexable(html):
            continue
        if canon != SITE + url_path(rel):
            continue  # alternate of another URL
        rows.append((canon, change_date(html)))
    rows.sort(key=lambda r: (r[0].count("/"), r[0]))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lm in rows:
        out.append("  <url><loc>%s</loc>%s</url>" % (loc, "<lastmod>%s</lastmod>" % lm if lm else ""))
    out.append("</urlset>")
    return "\n".join(out) + "\n", rows

def redirect_sources():
    src = set()
    p = os.path.join(ROOT, "_redirects")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            parts = line.split()
            if len(parts) >= 2 and parts[0].startswith("/"):
                src.add(parts[0])
    return src

def check_links(problems):
    served = set()
    for rel in pages():
        u = url_path(rel)
        served.add(u)
        served.add(u.rstrip("/") or "/")
    files = set()
    for f in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True):
        if os.path.isfile(f):
            files.add("/" + os.path.relpath(f, ROOT))
    redirects = redirect_sources()
    for rel in pages():
        html = re.sub(r"<script.*?</script>", "", read(rel), flags=re.S)
        for href in set(re.findall(r'(?:href|src)="(/[^"#?]*)', html)):
            if href.startswith("//"):
                continue
            if href in served or href.rstrip("/") in served or href in files or href in redirects:
                continue
            if href.startswith("/cdn-cgi/"):
                continue
            problems.append("dead internal link in %s -> %s" % (rel, href))

def main():
    check = "--check" in sys.argv
    problems = []
    for rel in pages():
        html = read(rel)
        new, ok = apply_chrome(rel, html)
        if "ddl.css" not in new:
            ok = False
        if not ok:
            problems.append("chrome markers missing in %s" % rel)
        if new != html:
            if check:
                problems.append("chrome is stale in %s (run build.py)" % rel)
            else:
                open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(new)
    sm, rows = build_sitemap()
    cur = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "sitemap.xml")) else ""
    if sm != cur:
        if check:
            problems.append("sitemap.xml is stale (run build.py)")
        else:
            open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    # Inventory guard: the set of sitemap URLs may only change deliberately.
    inv_path = os.path.join(ROOT, "scripts", "sitemap-inventory.txt")
    inv_now = "\n".join(sorted(r[0] for r in rows)) + "\n"
    inv_old = open(inv_path, encoding="utf-8").read() if os.path.exists(inv_path) else None
    if inv_old != inv_now:
        if "--accept-inventory" in sys.argv:
            open(inv_path, "w", encoding="utf-8").write(inv_now)
        else:
            old = set((inv_old or "").split()); new = set(inv_now.split())
            problems.append("sitemap inventory changed: +%s -%s (re-run with --accept-inventory if intended)" % (sorted(new - old)[:5], sorted(old - new)[:5]))
    # Stylesheets must parse: a stray brace silently drops the rule after it (brace balance).
    for css in ("assets/ddl.css", "assets/styles.css"):
        txt = re.sub(r"/\*.*?\*/", "", open(os.path.join(ROOT, css)).read(), flags=re.S)
        depth = 0
        for ln, line in enumerate(txt.split("\n"), 1):
            depth += line.count("{") - line.count("}")
            if depth < 0:
                problems.append("unmatched } in %s near line %d" % (css, ln)); break
        if depth > 0:
            problems.append("unclosed { in %s" % css)
    # Every page must carry a canonical, and every local script must exist.
    for rel in pages():
        html = read(rel)
        if rel != "404.html" and not canonical_of(html):
            problems.append("no canonical in %s" % rel)
        for src in re.findall(r'<script[^>]*\ssrc="(/[^"?]+)', html):
            if not os.path.exists(os.path.join(ROOT, src.lstrip("/"))):
                problems.append("missing script %s in %s" % (src, rel))
    today = datetime.date.today().isoformat()
    for loc, lm in rows:
        if lm and lm > today:
            problems.append("future lastmod for %s" % loc)
    for rel in pages():
        html = read(rel)
        for pat, label in FORBIDDEN:
            if re.search(pat, html):
                problems.append("%s in %s" % (label, rel))
        for m in re.finditer(r"<form\b[^>]*>", html):
            if 'method="dialog"' not in m.group(0):
                problems.append("form without method=dialog in %s" % rel)
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                json.loads(m.group(1))
            except Exception as e:
                problems.append("invalid JSON-LD in %s: %s" % (rel, e))
    for js in glob.glob(os.path.join(ROOT, "assets", "*.js")):
        s = open(js, encoding="utf-8").read()
        if re.search(r"setItem\('ddl_lmp'", s):
            problems.append("silent date storage in %s" % os.path.relpath(js, ROOT))
    check_links(problems)
    for t in sorted(glob.glob(os.path.join(ROOT, "tests", "*.test.js"))):
        r = subprocess.run(["node", t], capture_output=True, text=True)
        if r.returncode != 0:
            problems.append("test failed: %s\n%s" % (os.path.relpath(t, ROOT), r.stdout[-500:]))
    print("pages: %d | sitemap URLs: %d | with lastmod: %d" % (len(pages()), len(rows), sum(1 for r in rows if r[1])))
    if problems:
        print("\nPROBLEMS (%d):" % len(problems))
        for p in problems[:80]:
            print("  -", p)
        return 1
    print("OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
