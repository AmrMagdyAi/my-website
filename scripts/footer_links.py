#!/usr/bin/env python3
"""Footer "Free tools" and "Learn" lists point only at pages Google can index.

Index recovery step 2c (amr-growth-docs analytics/2026-12-21/index-recovery-plan.md): every page's footer used to send
about 10 links to noindexed pages. The offer pages in "Work with me" and "Contact" stay as they are (they are for
visitors). Safe to rerun. Run before clean_urls.py.
Usage: python3 scripts/footer_links.py"""
import glob, re

TOOLS = [('assignment-vs-double-close-calculator', 'Assignment vs double close'),
         ('brrrr-calculator', 'BRRRR calculator'),
         ('cash-buyers-list-template', 'Cash buyers list template'),
         ('resources', 'All free tools')]
LEARN = [('real-estate-crm-guide', 'Real estate CRM guide'),
         ('best-crm-for-wholesalers', 'Best CRM for wholesalers'),
         ('free-crm-for-wholesalers', 'Free CRM for wholesalers'),
         ('speed-to-lead-real-estate-investors', 'Speed to lead'),
         ('seller-follow-up-message-templates', 'Seller follow-up templates'),
         ('podio-alternative-wholesalers', 'Moving off Podio'),
         ('blog', 'All guides')]


def ul(items):
    return '<ul>\n' + ''.join(f'      <li><a href="{h}">{t}</a></li>\n' for h, t in items) + '    </ul>'


n = 0
for p in sorted(glob.glob('*.html')):
    s = open(p, encoding='utf-8').read()
    t = re.sub(r'(<h2 id="f2">Free tools</h2>)<ul>.*?</ul>', lambda m: m.group(1) + ul(TOOLS), s, flags=re.S)
    t = re.sub(r'(<h2 id="f3">Learn</h2>)<ul>.*?</ul>', lambda m: m.group(1) + ul(LEARN), t, flags=re.S)
    if t != s:
        open(p, 'w', encoding='utf-8').write(t); n += 1
print(n, 'footers updated')
