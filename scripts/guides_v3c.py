"""Safety wording pass on the week guides, checked against NHS pages on
2026-12-18 (bleeding, pre-eclampsia, movements, vomiting, ectopic symptoms,
stomach pain). Run once: python3 scripts/guides_v3c.py && python3 scripts/build.py"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / 'pregnancy/week-by-week'
TODAY, TODAY_LONG = "2026-12-18", "December 18, 2026"
def c(n): return '<sup class="pl-cite"><a href="#source-%d">[%d]</a></sup>' % (n, n)
def num(s, frag):
    m = re.search(r'<li id="source-(\d+)"><a href="[^"]*%s' % re.escape(frag), s)
    return int(m.group(1)) if m else None
EMERG = 'you have severe tummy pain, pain in your shoulder, you feel sick, faint or dizzy, you lose consciousness, or the bleeding is heavy enough to soak a pad soon after putting it on.'
def bleed(n, ectopic=None):
    e = ''
    if ectopic:
        e = ('<p><b>Call 999 or go to A&amp;E immediately</b> if you might be pregnant and you have a sharp, sudden and intense pain in your tummy together with feeling very dizzy or fainting, or feeling sick. Do not wait for bleeding.' + c(ectopic) + '</p>')
    return ('<div class="dl-urgent" role="note" aria-label="Bleeding in pregnancy"><h3>Bleeding</h3>'
            '<p><b>Call 999 if you are pregnant and bleeding and</b> ' + EMERG + c(n) + ' Outside the UK, call your local emergency number.</p>' + e +
            '<p><b>Get urgent help for light bleeding or spotting</b>, even without pain. Call your maternity unit if you have its number. Before 20 weeks, an early pregnancy unit may also be able to help. If you do not yet have a maternity unit or cannot get through to an early pregnancy unit, call NHS 111.' + c(n) + ' Bleeding in pregnancy is not always serious, but it can need urgent treatment.</p></div>')
def pre(n):
    return ('<div class="dl-urgent" role="note" aria-label="Possible signs of pre-eclampsia"><h3>Possible signs of pre-eclampsia</h3>'
            '<p><b>Get urgent medical help</b> if you have any of these symptoms during pregnancy. Call your maternity unit now if you have its number. If you cannot call your maternity unit, call NHS 111.</p>'
            '<ul><li>A severe headache that does not go away with simple painkillers</li><li>Vision problems, such as blurring or seeing flashing lights</li><li>Pain below your ribs</li>'
            '<li>Sudden swelling of your face, hands or feet</li><li>Feeling very unwell</li><li>Heartburn that does not go away with heartburn medicines</li><li>Vomiting</li></ul>'
            '<p>Any of these can be serious and needs to be checked immediately. Pre-eclampsia is most likely from 20 weeks onwards but can happen at any point in pregnancy.' + c(n) + '</p></div>')
def move(n):
    return ('<div class="dl-urgent" role="note" aria-label="Your baby\'s movements"><h3>Your baby\'s movements</h3>'
            '<p><b>Call your midwife or maternity unit immediately</b> if your baby is moving less than usual, you cannot feel your baby moving anymore, or your baby\'s usual pattern of movements changes. Call even if it is the middle of the night. Do not wait until the next day.' + c(n) + '</p>'
            '<p>Most people first feel movement between 16 and 24 weeks. With a first baby you might not feel it until after 20 weeks. If you have not felt your baby move by 24 weeks, tell your midwife.' + c(n) + '</p></div>')
def ectopic(n):
    return ('<p><b>Ectopic pregnancy.</b> Symptoms usually develop between the 4th and 12th weeks of pregnancy. Get medical advice right away for shoulder tip pain, felt where your shoulder ends and your arm begins. '
            'If you think you might be pregnant and have a combination of symptoms such as tummy pain low down on one side and vaginal bleeding, contact your GP or call NHS 111, even if you have not had a positive pregnancy test. If an emergency sign above applies, call 999.' + c(n) + '</p>')
DIRECTORY = '<p>These are the routes for England. For who to contact where you live, see <a href="/pregnancy/is-this-normal/">where to get medical advice in pregnancy</a>.</p>'
def touch(s):
    s = re.sub(r'<time datetime="[0-9-]+">Last updated [A-Za-z]+ \d+, \d+</time>', '<time datetime="%s">Last updated %s</time>' % (TODAY, TODAY_LONG), s, count=1)
    return re.sub(r'"dateModified":"[0-9-]+"', '"dateModified":"%s"' % TODAY, s)
def verify(s, frags):
    for f in frags:
        s = re.sub(r'(<li id="source-\d+"><a href="[^"]*%s[^<]*</a>[^<]*?Last verified )\d{4}-\d{2}-\d{2}' % re.escape(f), r'\g<1>' + TODAY, s)
    return s
def section(s, rx):
    m = re.search(rx, s, re.S); assert m, rx; return m

for w in range(4, 18):
    p = R / f'{w}-weeks-pregnant/index.html'; s = p.read_text(); o = s
    b = num(s, 'common-symptoms/vaginal-bleeding')
    if w in (14, 15, 17):
        m = section(s, r'(<h2 id="safety[^"]*">.*?</h2>).*?(?=<h2[ >])')
        s = s.replace(m.group(0), m.group(1) + '\n' + bleed(b) + '\n' + pre(num(s, 'conditions/pre-eclampsia')) + '\n' + move(num(s, 'your-babys-movements')) + '\n' + DIRECTORY + '\n\n')
        s = verify(s, ['common-symptoms/vaginal-bleeding', 'conditions/pre-eclampsia', 'your-babys-movements'])
    elif w == 16:
        m = section(s, r'<div class="dl-urgent" role="note" aria-label="Bleeding in pregnancy">.*?(?=<p>These are the routes for England)')
        s = s.replace(m.group(0), bleed(b) + '\n' + pre(num(s, 'conditions/pre-eclampsia')) + '\n' + move(num(s, 'your-babys-movements')) + '\n')
    elif w == 8:
        e = num(s, 'ectopic-pregnancy/symptoms')
        m = section(s, r'<div class="dl-urgent" role="note" aria-label="Bleeding in pregnancy">.*?</div>')
        s = s.replace(m.group(0), bleed(b, e))
        m = section(s, r'<p><b>Ectopic pregnancy\.</b>.*?</p>')
        s = s.replace(m.group(0), ectopic(e)); s = verify(s, ['ectopic-pregnancy/symptoms'])
    elif w == 11:
        m = section(s, r'<div class="dl-urgent" role="note" aria-label="Bleeding in pregnancy">.*?</div>')
        s = s.replace(m.group(0), bleed(b))
        m = section(s, r'<p><b>Pain\.</b>.*?</p>')
        s = s.replace(m.group(0), '<p><b>Pain.</b> If you have severe tummy pain with bleeding, call 999. Call your maternity unit immediately if you have stomach pain that is severe, or that does not go away after you have rested for 30 to 60 minutes. If your maternity unit is not available, call NHS 111. Before 20 weeks you may need to contact your GP or an early pregnancy unit, depending on what is available in your area.' + c(3) + '</p>')
        s = s.replace('  </ol>\n</div>', '    <li id="source-3"><a href="https://www.nhs.uk/pregnancy/common-symptoms/stomach-pain/">Stomach pain in pregnancy</a>: NHS. When to call your maternity unit. Last verified 2026-12-18.</li>\n  </ol>\n</div>', 1)
    else:  # early guides with the single-paragraph callout
        m = section(s, r'(<h2 id="safety[^"]*">.*?</h2>)(.*?)(?=<h2[ >])')
        body = m.group(2)
        e = num(s, 'ectopic-pregnancy/symptoms')
        # keep any paragraph that carries other sourced advice (vomiting etc.), drop the old callout and commentary
        keep = []
        for para in re.findall(r'<p>.*?</p>', re.sub(r'<div[^>]*class="pl-callout".*?</div>', '', body, flags=re.S), re.S):
            if 'where to get medical advice' in para or 'callout' in para.lower(): continue
            keep.append(para)
        new = m.group(1) + '\n' + bleed(b, e) + '\n' + (ectopic(e) + '\n' if e else '') + ''.join(k + '\n' for k in keep) + DIRECTORY + '\n\n'
        s = s.replace(m.group(0), new)
        s = verify(s, ['common-symptoms/vaginal-bleeding'] + (['ectopic-pregnancy/symptoms'] if e else []))
        print('  ', w, 'kept paragraphs:', len(keep), '| ectopic source:', e)
    if s != o: p.write_text(touch(s)); print(w, 'updated')
