#!/usr/bin/env python3
"""Fold hidden near-duplicate pages into the kept page that answers the same search, and stop linking to them.

Why (index recovery plan, amr-growth-docs analytics/2026-12-21/index-recovery-plan.md): after the November 2026
core update Google dropped most of this site to "Crawled - currently not indexed". Pages that only repeat a kept
page are better as redirects than as noindexed copies: a redirect passes their links and history to the kept page
and takes a near-duplicate out of the crawl. GitHub Pages can't send a 301, so a stub does the same job the way
the site's other stubs do (canonical + location.replace + noscript meta refresh, noindex).

What it does, safe to rerun:
1. Rewrites each page in REDIRECTS as a stub that points at its kept page (title and share text kept).
2. Repoints every link on every real page that lands on any stub (these and the older ones) straight at the
   stub's target, so no page links to a redirect. Fragments are dropped because they belonged to the old page.
3. Drops the stubs from sitemap.xml and llms.txt if they are still listed.

Run order: this, then guide_next_step.py, build_llms_full.py, and clean_urls.py last.
Usage: python3 scripts/consolidate.py
"""
import glob, html, re

SITE = 'https://amrmagdy.com/'

# hidden page -> kept page with the same search intent (the kept page already holds the folded content)
REDIRECTS = {
    # folded into the lead manager guide by #124
    'new-lead-manager-checklist': 'lead-manager-training-first-30-days',
    'seller-calls-to-practice-before-day-one': 'lead-manager-training-first-30-days',
    'role-play-seller-calls-new-reps': 'lead-manager-training-first-30-days',
    'how-to-score-seller-calls': 'lead-manager-training-first-30-days',
    # folded by #126, #125, #127, #128
    'salesforce-edition-picker': 'salesforce-edition-real-estate-investors',
    'salesforce-features-real-estate-investors': 'salesforce-features-real-estate',
    'questions-from-wholesalers': 'salesforce-real-estate-faq',
    'do-i-need-a-crm-wholesaling': 'best-crm-for-wholesalers',
    # same question as a kept page
    'wholesaling-crm': 'best-crm-for-wholesalers',
    'salesforce-vs-investor-crms': 'best-crm-for-wholesalers',
    'crm-for-we-buy-houses-company': 'real-estate-crm-guide',
    # batch 2 (content lane's pick, Dec 21): same question as a kept guide
    'salesforce-vs-resimpli': 'switch-to-salesforce-real-estate-investors',
    'salesforce-vs-gohighlevel': 'switch-to-salesforce-real-estate-investors',
    'blog-salesforce-kpis-real-estate': 'blog-salesforce-real-estate-pipeline-dashboard',
    'blog-zapier-salesforce-real-estate': 'salesforce-automation-monitoring',
    'blog-migrate-zapier-to-salesforce-real-estate': 'salesforce-automation-monitoring',
}

BAR = ("<script>if(/\\.html$/.test(location.pathname))try{history.replaceState(null,'',"
       "location.pathname.replace(/(^|\\/)index\\.html$/,'$1').replace(/\\.html$/,'')+location.search+location.hash)}catch(e){}</script>")


def read(p):
    return open(p, encoding='utf-8').read()


def is_stub(h):
    return 'http-equiv="refresh"' in h or ('location.replace' in h and '<h1' not in h)


def meta(h, attr, name):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(name)), h)
    return m.group(1) if m else ''


def stub(src_html, target, label):
    title = re.search(r'<title>(.*?)</title>', src_html, re.S)
    title = title.group(1).strip() if title else label
    ogt = meta(src_html, 'property', 'og:title') or title
    ogd = meta(src_html, 'property', 'og:description') or meta(src_html, 'name', 'description')
    url = SITE + target
    return f"""<!doctype html><html lang="en-US"><head>
{BAR}<meta charset="utf-8">
<title>{title}</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{ogd}">
<meta property="og:image" content="https://amrmagdy.com/imgs/og-card.jpg?v=4">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Amr Magdy, Salesforce for real estate investors and wholesalers">
<meta property="og:site_name" content="Amr Magdy">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ogt}">
<meta name="twitter:description" content="{ogd}">
<meta name="twitter:image" content="https://amrmagdy.com/imgs/og-card.jpg?v=4">
<script>location.replace('{url}'+location.search+(location.hash||''));</script>
<noscript><meta http-equiv="refresh" content="0; url={url}"></noscript>
</head><body><p>Moved to <a href="{target}">{label}</a>.</p></body></html>
"""


def stub_target(h):
    m = re.search(r'<link rel="canonical" href="https://amrmagdy\.com/([a-z0-9-]*)"', h)
    return m.group(1) if m else None


# 1 write the new stubs
made = 0
for src, target in REDIRECTS.items():
    p = src + '.html'
    h = read(p)
    if is_stub(h):
        continue
    t = read(target + '.html')
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
    label = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else target.replace('-', ' ')
    label = html.unescape(label).rstrip('.')
    open(p, 'w', encoding='utf-8').write(stub(h, target, html.escape(label, quote=False)))
    made += 1

# 2 map every stub (old and new) to its final target, following chains
stubs = {}
for p in glob.glob('*.html'):
    h = read(p)
    if is_stub(h):
        tgt = stub_target(h)
        if tgt is not None:
            stubs[p[:-5]] = tgt
for k in list(stubs):
    seen, t = {k}, stubs[k]
    while t in stubs and t not in seen:
        seen.add(t); t = stubs[t]
    stubs[k] = t

LINK = re.compile(r'\bhref=(["\'])(https://amrmagdy\.com/|/|\./)?([a-z0-9][a-z0-9-]*)(?:\.html)?(#[^"\']*|\?[^"\']*)?\1')
MARK = ' data-moved="1"'


def repoint(m):
    q, prefix, slug = m.group(1), m.group(2) or '', m.group(3)
    if slug not in stubs:
        return m.group(0)
    t = stubs[slug]
    if prefix.startswith('https://'):
        return f'href={q}{SITE}{t}{q}{MARK}'
    return f'href={q}{t or "./"}{q}{MARK}'


def card_text(slug):
    """Title and one line for a related-guide card, from the kept page itself."""
    h = read((slug or 'index') + '.html')
    t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    t = re.sub(r'<[^>]+>', '', t.group(1)).strip() if t else slug
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    d = d.group(1) if d else ''
    d = d.split('. ')[0].rstrip('.') + '.' if d else ''
    return t, d


A = r'<a href="([^"]*)"(?: data-moved="1")?[^>]*>'


def href_of(a):
    m = re.match(r'<a href="(?:https://amrmagdy\.com/)?([^"#?]*)', a)
    return (m.group(1) if m else '').replace('.html', '').strip('./')


def tidy(h, self_slug):
    """Remove self-links and links that now repeat a link in the same list, card row or paragraph."""
    def keep_unique(items, get_href):
        seen, out = set(), []
        for it in items:
            moved = MARK in it
            t = get_href(it)
            if moved and (t == self_slug or t in seen):
                continue
            if not moved or t:
                seen.add(t)
            out.append(it)
        # a moved item that came before its unmoved twin: drop the moved one
        hrefs = [get_href(i) for i in out if MARK not in i]
        out = [i for i in out if not (MARK in i and get_href(i) in hrefs)]
        return out

    # blog cards: <a href=".." class="ac">..</a>; a moved card goes if the kept page already has a card
    cards = re.findall(r'<a href="([^"]*)"(?: data-moved="1")? class="ac">', h)
    have = {c for c, m in zip(cards, re.findall(r'<a href="[^"]*"( data-moved="1")? class="ac">', h)) if not m}
    seen_ac = set()

    def ac(m):
        t = m.group(1)
        if t in have or t in seen_ac or t == self_slug:
            return ''
        seen_ac.add(t)
        return m.group(0)
    h = re.sub(r'\s*<a href="([^"]*)" data-moved="1" class="ac">.*?</a>', ac, h, flags=re.S)

    # cards: <div class="rel2"><a ...><b>..</b><span>..</span></a>...</div>
    def rel2(m):
        cards = re.findall(r'<a [^>]*>.*?</a>', m.group(2), re.S)
        cards = keep_unique(cards, href_of)
        fixed = []
        for c in cards:
            if MARK in c:
                t, d = card_text(href_of(c))
                c = re.sub(r'<b>.*?</b>', '<b>' + t + '</b>', c, flags=re.S)
                c = re.sub(r'<span>.*?</span>', '<span>' + d + '</span>', c, flags=re.S)
            fixed.append(c)
        return m.group(1) + ''.join(fixed) + '</div>'
    h = re.sub(r'(<div class="rel2">)(.*?)</div>', rel2, h, flags=re.S)

    # lists: drop <li> items that now repeat or point at this page; rename a surviving moved item
    def ul(m):
        items = re.findall(r'\s*<li>.*?</li>', m.group(2), re.S)
        rest = re.sub(r'\s*<li>.*?</li>', '', m.group(2), flags=re.S)
        def lh(i):
            a = re.search(r'<a [^>]*>', i)
            return href_of(a.group(0)) if a else None
        items = keep_unique(items, lh)
        out = []
        for i in items:
            if MARK in i and re.fullmatch(r'\s*<li><a [^>]*>[^<]*</a></li>', i):
                t, _ = card_text(lh(i))
                i = re.sub(r'(<a [^>]*>)[^<]*(</a>)', lambda x: x.group(1) + LABELS.get(lh(i), short(t)) + x.group(2), i)
            out.append(i)
        return m.group(1) + ''.join(out) + rest + m.group(3)
    h = re.sub(r'(<ul[^>]*>)(.*?)(\s*</ul>)', ul, h, flags=re.S)

    # " · " link rows and prose: unwrap a moved link that points here or repeats one in the same paragraph
    def para(m):
        body = m.group(2)
        if ' · ' in body and body.count('<a ') > 2:
            parts = body.split(' · ')
            parts = keep_unique(parts, lambda x: href_of(re.search(r'<a [^>]*>', x).group(0)) if '<a ' in x else None)
            return m.group(1) + ' · '.join(parts) + m.group(3)
        seen = set(href_of(a) for a in re.findall(r'<a [^>]*>', body) if MARK not in a)
        def one(a):
            t = href_of(a.group(1))
            if t == self_slug or t in seen:
                return a.group(2)
            seen.add(t)
            return a.group(0)
        body = re.sub(r'(<a [^>]*data-moved="1"[^>]*>)(.*?)</a>', one, body, flags=re.S)
        return m.group(1) + body + m.group(3)
    h = re.sub(r'(<(?:p|td|li)[^>]*>)(.*?)(</(?:p|td|li)>)', para, h, flags=re.S)
    return h.replace(MARK, '')


LABELS = {  # list names for kept pages that take over a moved link
    'best-crm-for-wholesalers': 'Best CRM for wholesalers',
    'real-estate-crm-guide': 'Real estate CRM guide',
    'lead-manager-training-first-30-days': 'Lead manager training',
    'salesforce-edition-real-estate-investors': 'Which Salesforce edition',
    'salesforce-features-real-estate': 'Salesforce features for investors',
    'salesforce-real-estate-faq': 'Salesforce for investors: 50 questions',
    'switch-to-salesforce-real-estate-investors': 'Switch to Salesforce',
    'blog-salesforce-real-estate-pipeline-dashboard': 'Pipeline dashboard',
    'salesforce-automation-monitoring': 'When automations fail',
}


def short(t):
    t = re.split(r'[:(]| \? ', t)[0].strip()
    return t[:1].upper() + t[1:]


fixed = files = 0
for p in sorted(glob.glob('*.html')):
    h = read(p)
    if is_stub(h):
        continue
    n = [0]

    def sub(m):
        r = repoint(m)
        if r != m.group(0):
            n[0] += 1
        return r
    t = LINK.sub(sub, h)
    if t != h:
        t = tidy(t, '' if p == 'index.html' else p[:-5])
        open(p, 'w', encoding='utf-8').write(t)
        fixed += n[0]; files += 1

# 3 stubs never belong in the sitemap or llms.txt
for p in ('sitemap.xml', 'llms.txt'):
    s = read(p)
    t = s
    for slug in stubs:
        if p == 'sitemap.xml':
            t = re.sub(r'\s*<url>\s*<loc>%s%s</loc>.*?</url>' % (re.escape(SITE), re.escape(slug)), '', t, flags=re.S)
        else:
            t = re.sub(r'^.*\(%s%s(?:\.html)?\).*\n' % (re.escape(SITE), re.escape(slug)), '', t, flags=re.M)
    if t != s:
        open(p, 'w', encoding='utf-8').write(t)

print(f'{made} new stubs, {len(stubs)} stubs in all, {fixed} links repointed in {files} pages')
