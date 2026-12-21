#!/usr/bin/env python3
"""Put a next step near the top and one mid-page on every guide, tool and blog page (the pages on styles.css),
so a reader who does not scroll to the dark box at the bottom still sees what to do next. Safe to rerun.
- top: right after the opening paragraph (class="lead"): the free look on your own CRM, and the 15-minute call.
  Skipped on pages that already carry a .cm-look line there.
- mid: before the heading nearest the middle of the page: send one question, or book the 15 minutes.
Run after scripts/guide_look.py and before scripts/add_ask_cta.py.
Usage: python3 scripts/guide_next_step.py [page.html ...]   (no arguments: every page that has the bottom .cta box)"""
import glob, html, os, re, sys, urllib.parse
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
TS, TE = '<!-- next-step:top -->', '<!-- /next-step:top -->'
MS, ME = '<!-- next-step:mid -->', '<!-- /next-step:mid -->'
BOOK = 'https://calendly.com/amr-magdy-crm/15-minute-climbmark-setup-help'
SKIP = {'404.html', 'book.html', 'crm-revenue-audit-terms.html', 'sample-audit-report.html', 'theme-check.html'}
EV = "if(window.gtag)gtag('event','contact_click',{method:'%s',page_path:location.pathname})"


def topic(s):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    t = re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', ' ', m.group(1))) if m else ''
    t = re.sub(r'\s+', ' ', html.unescape(t)).strip().rstrip('.')
    return t if len(t) <= 70 else t[:67].rsplit(' ', 1)[0] + '...'


def top(page):
    slug = page[:-5].replace('-', '_')
    look = ('https://climbmark.com/app?utm_source=amrmagdy&amp;utm_medium=referral&amp;utm_campaign=%s&amp;utm_content=top_next_step#owner' % slug)
    return (f'{TS}<p class="cm-look nextstep">Already on GoHighLevel or Salesforce? See which of your lead sources turned into fees over the last 13 weeks, '
            f'once your fees are matched in setup. <a href="{look}" target="_blank" rel="noopener">Connect your CRM free</a> '
            f'<a href="{BOOK}" target="_blank" rel="noopener" data-book>Or book 15 minutes</a></p>{TE}')


def mid(page, short):
    subj = urllib.parse.quote(f'Question about: {short}')
    body = urllib.parse.quote(f'Hi Amr,\n\nI read https://amrmagdy.com/{page[:-5]} and have a question about our setup:\n\n')
    return (f'{MS}<p class="cm-look nextstep">Stuck on this in your own setup? Send me one question and I will answer it straight. '
            f'<a href="mailto:info@amrmagdy.com?subject={subj}&amp;body={body}" onclick="{EV % "email"}">Email a question</a> '
            f'<a href="{BOOK}" target="_blank" rel="noopener" data-book>Or book 15 minutes</a></p>{ME}')


def strip(s):
    s = re.sub(re.escape(TS) + '.*?' + re.escape(TE), '', s, flags=re.S)
    return re.sub(re.escape(MS) + '.*?' + re.escape(ME), '', s, flags=re.S)


def process(p):
    s0 = open(p, encoding='utf-8').read()
    if 'class="cta"' not in s0 or 'styles.css' not in s0:
        return None
    s = strip(s0)
    h1 = s.find('</h1>')
    end = s.find('<footer')
    if end < 0: end = len(s)
    if h1 < 0:
        return None
    # mid: the heading nearest the middle of the readable text between the first paragraph and the questions/sources
    body_start = s.find('<h2', h1)
    cands = [m.start() for m in re.finditer(r'<h2[ >]', s[h1:end])]
    cands = [h1 + c for c in cands]
    cands = [c for c in cands if not re.match(r'<h2[^>]*>\s*(Questions|Sources|Related|Every free tool)', s[c:c + 120])]
    cands = [c for c in cands if 'class="cta"' not in s[max(0, c - 200):c]]
    if len(cands) >= 4:
        text_len = lambda a, b: len(re.sub(r'<[^>]+>', '', s[a:b]))
        total = text_len(h1, cands[-1])
        c = min(cands, key=lambda x: abs(text_len(h1, x) - total / 2))
        s = s[:c] + mid(p, topic(s)) + s[c:]
    # top: after the first lead paragraph, unless a .cm-look line already follows it
    m = re.compile(r'<p class="lead".*?</p>', re.S).search(s, h1)
    if m and not re.match(r'\s*<p class="cm-look"', s[m.end():m.end() + 60]) and not re.match(r'\s*<p class="cm-look"', s[m.end():]):
        s = s[:m.end()] + top(p) + s[m.end():]
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s)
    return s != s0


pages = sys.argv[1:] or sorted(glob.glob('*.html'))
n = 0
for p in pages:
    if p in SKIP: continue
    r = process(p)
    if r: n += 1
print(f'{n} pages updated')
