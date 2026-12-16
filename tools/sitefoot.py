#!/usr/bin/env python3
"""Site-wide footer links, grouped by property type (one place to edit).

Run from the site root:  python3 tools/sitefoot.py   (seo.py runs it last, after every sync.)
Writes the same footer block into every page, between <!--site:footer--> markers:
- project pages and the home page: in place of the old <p class="xlink"> link row
- guide pages and About: in place of the link line inside <footer>
Safe to re-run: only the content between the markers is rewritten.

Adding a project: add it to its group in GROUPS below. Keep each group short (the
priority projects only); the group's "See all" link goes to the buyer guide that
lists every project of that type. Adding a guide: add it to guide_common.GUIDES
(the guides hub lists them all) and, if it is a priority, to the Buyer guides group.
"""
import os, re, sys, html

SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
MSG = 'https://m.me/bryanfausto.filinvest'
FB = 'https://www.facebook.com/bryanfausto.filinvest'

# (heading, [(href, label)], (see-all href, see-all label) or None)
GROUPS = [
    ('Lots', [('hampton-orchards.html', 'Hampton Orchards Phase 2'), ('claremont-phase-5.html', 'Claremont Phase 5')],
     ('affordable-lots-pampanga.html', 'See all lots')),
    ('House & lot', [('claremont-phase-4.html', 'Claremont Phase 4')],
     ('affordable-house-and-lot-pampanga.html', 'See all house & lot')),
    ('Condominiums', [('100west.html', '100 West Makati')],
     ('affordable-condo-makati.html', 'See all condos')),
    ('Buyer guides', [('affordable-lots-pampanga.html', 'Affordable lots in Pampanga'),
                      ('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga'),
                      ('affordable-condo-makati.html', 'Affordable condo in Makati'),
                      ('real-estate-investment-pampanga-makati.html', 'Real estate investment')],
     ('guides.html', 'All buyer guides')),
    ('Bryan Eduard Fausto', [('about.html', 'About Bryan'), (MSG, 'Message me on Messenger'), (FB, 'Follow my Facebook Page')], None),
]

CSS = ('nav.sf{display:block;gap:0;grid-column:1/-1;font:15px/1.5 Inter,system-ui,sans-serif;color:#E2E8F0;text-align:left}'
       '.sf .cols{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:32px}'
       '.sf details{margin:0;padding:0;border:0;background:none}'
       '.sf summary{list-style:none;cursor:default;margin:0 0 12px;font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#B7C6DE}'
       '.sf summary::-webkit-details-marker{display:none}.sf summary::after{content:""}'
       '.sf ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}'
       '.sf a{color:#fff;font-weight:500;text-decoration:none}.sf a:hover{text-decoration:underline}'
       '.sf a[aria-current]{color:#B7C6DE}.sf .all{color:#F3C969;font-weight:600;font-size:14px}'
       '.sf .bar{margin:28px 0 0;padding-top:16px;border-top:1px solid rgba(255,255,255,.18);display:flex;flex-wrap:wrap;gap:20px;font-size:13px}'
       '.sf .bar a{color:#B7C6DE}'
       '@media(max-width:900px){.sf .cols{grid-template-columns:repeat(3,minmax(0,1fr))}}'
       '@media(max-width:700px){.sf .cols{display:block}.sf details{border-bottom:1px solid rgba(255,255,255,.18)}'
       '.sf summary{cursor:pointer;margin:0;min-height:52px;display:flex;justify-content:space-between;align-items:center;font-size:16px;letter-spacing:0;text-transform:none;color:#fff}'
       '.sf summary::after{content:"+";font-size:20px;color:#B7C6DE}.sf details[open] summary::after{content:"\\2212"}'
       '.sf details ul{padding:0 0 18px}.sf .bar{border-top:0;margin-top:16px}}')

# open on wide screens, folded on phones (links stay in the page either way)
JS = ("(()=>{const m=matchMedia('(max-width:700px)'),d=document.querySelectorAll('.sf details');"
      "const s=()=>d.forEach(x=>x.open=!m.matches);s();m.addEventListener('change',s)})()")

def esc(s): return html.escape(str(s), quote=True)

def block(current):
    cols = []
    for head, links, more in GROUPS:
        lis = ''.join(f'<li><a href="{esc(h)}"' + (' aria-current="page"' if h == current else '')
                      + (' target="_blank" rel="noopener"' if h.startswith('http') else '') + f'>{esc(t)}</a></li>'
                      for h, t in links)
        if more:
            lis += f'<li><a class="all" href="{esc(more[0])}">{esc(more[1])} →</a></li>'
        cols.append(f'<details open><summary>{esc(head)}</summary><ul>{lis}</ul></details>')
    return ('<!--site:footer--><nav class="sf" aria-label="Site links"><style>' + CSS + '</style>'
            '<div class="cols">' + ''.join(cols) + '</div>'
            '<p class="bar"><a href="./">← All projects</a><a href="guides.html">All buyer guides</a></p>'
            '<script>' + JS + '</script></nav><!--/site:footer-->')

def apply(h, current):
    b = block(current)
    if '<!--site:footer-->' in h:
        return re.sub(r'<!--site:footer-->.*?<!--/site:footer-->', lambda m: b, h, count=1, flags=re.S)
    h2, n = re.subn(r'<p class="xlink"[^>]*>.*?</p>', lambda m: b, h, count=1, flags=re.S)
    if n: return h2
    h2, n = re.subn(r'(<footer><div class="wrap">\s*)<p style="margin:0 0 8px">.*?</p>', lambda m: m.group(1) + b, h, count=1, flags=re.S)
    if n: return h2.replace('<footer><div class="wrap">', '<footer><div class="wrap" style="padding-top:40px">', 1)
    return None

if __name__ == '__main__':
    for f in sorted(os.listdir(SITE)):
        if not f.endswith('.html') or f.startswith('google'): continue
        p = os.path.join(SITE, f); h = open(p, encoding='utf-8').read()
        out = apply(h, f)
        if out is None:
            print('sitefoot: no footer slot in', f); continue
        if out != h: open(p, 'w', encoding='utf-8').write(out)
        print('sitefoot:', f)
