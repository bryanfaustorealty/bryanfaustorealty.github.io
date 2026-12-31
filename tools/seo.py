#!/usr/bin/env python3
"""Build SEO parts of Bryan's property site from its data files.

Run from the site root:  python3 seo.py [SITE_DIR]
- <title>, meta description, canonical, Open Graph / Twitter tags, JSON-LD
  (between <!--seo:head--> markers, replaced on every run)
- a plain-HTML list of available units inside #grid (scripts replace it on load,
  search engines and no-JS readers see real units and prices)
- media/og-*.jpg share images (1200x630) from each page's hero-wide.jpg
- robots.txt and sitemap.xml
- loading="lazy" on below-the-fold images
Safe to re-run: only content between markers is rewritten.
"""
import json, os, re, sys, datetime, html
from PIL import Image

SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = 'https://bryanfaustorealty.github.io/'
# Bryan's official profiles: Google Business Profile, current Facebook, Instagram
SAME = ['https://share.google/mae2B3dtgJzcltWYS', 'https://www.facebook.com/bryanfausto.filinvest', 'https://www.instagram.com/bryaneduard.realty/', 'https://www.tiktok.com/@bryanfausto.realty', 'https://www.youtube.com/@bryanfausto.realty', 'https://www.threads.com/@bryaneduard.realty', 'https://ph.linkedin.com/in/befaustophpamp']
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()

def peso(n): return '₱' + f'{round(n):,}'
def mil(n): return '₱' + (f'{n/1e6:.2f}'.rstrip('0').rstrip('.')) + 'M'
def J(p): return json.load(open(os.path.join(SITE, p), encoding='utf-8'))
def esc(s): return html.escape(str(s), quote=True)

def until_txt(L):
    x = L.get('exclusive') or {}
    return f" until {x['untilText']}" if x.get('untilText') else ''  # no date in the data = no end date shown

def promo_on(L):
    x = L.get('exclusive')
    return bool(x and (not x.get('until') or TODAY <= datetime.date.fromisoformat(x['until'])))

PAGES = [
  dict(file='hampton-orchards.html', site='data/site.json', lots='data/lots.json', key='lots', hero='media/hero-wide.jpg', heroV='media/hero_0085_s001.jpg', cardSub='Lots for sale · Bacolor, Pampanga · Filinvest', yc=.42, og='media/og-hampton.jpg',
       title='Hampton Orchards Phase 2 Lots for Sale, Bacolor, Pampanga | Filinvest',
       kind='lot', town='Bacolor', what='residential lots', brand='Aspire by Filinvest', project='Hampton Orchards Phase 2',
       extra=' Low-density community with big lots, for upgraders.'),
  dict(file='claremont-phase-4.html', site='data/claremont-ph4/site.json', lots='data/claremont-ph4/lots.json', key='lots', hero='media/claremont-ph4/hero-wide.jpg', heroV='media/claremont-ph4/houses_0440_s011.jpg', cardSub='House and lot · Mabalacat, Pampanga · Filinvest', yc=.30, og='media/og-claremont-ph4.jpg',
       title='Claremont Phase 4 House and Lot for Sale, Mabalacat, Pampanga | Filinvest',
       kind='hl', town='Mabalacat City', what='Opal house-and-lot units', brand='Futura by Filinvest', project='Claremont Phase 4'),
  dict(file='claremont-phase-5.html', site='data/claremont-ph5/site.json', lots='data/claremont-ph5/lots.json', key='lots', hero='media/claremont-ph5/hero-wide.jpg', heroV='media/claremont-ph5/road_0437_t11.jpg', cardSub='Lots for sale · Mabalacat, Pampanga · Filinvest', yc=.35, og='media/og-claremont-ph5.jpg',
       title='Claremont Phase 5 Lots for Sale, Mabalacat, Pampanga | Filinvest',
       kind='lot', town='Mabalacat City', what='residential lots', brand='Futura by Filinvest', project='Claremont Phase 5'),
  dict(file='100west.html', site='data/100west/site.json', lots='data/100west/units.json', key='units', hero='media/100west/hero-wide.jpg', heroV='media/100west/tower_0503_s003.jpg', cardSub='Condo units · Gil Puyat Ave, Makati · Filinvest', yc=.45, og='media/og-100west.jpg',
       title='100 West Makati Condo for Sale, Gil Puyat Ave, Makati | Filinvest',
       kind='condo', town='Makati City', what='1BR and 2BR condo units', brand='Aspire by Filinvest', project='100 West Makati'),
]

def og_image(src, dst, title, sub, yc=0.45):
    """1200x630 share card: sharp landscape crop of the vertical hero frame + name strip."""
    from PIL import ImageDraw, ImageFont, ImageFilter
    im = Image.open(os.path.join(SITE, src)).convert('RGB')
    tw, th = 1200, 630; s = tw / im.width
    im = im.resize((tw, round(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    t = min(max(0, round(im.height * yc - th / 2)), im.height - th)
    card = im.crop((0, t, tw, t + th))
    grad = Image.new('L', (1, th)); grad.putdata([0 if y < th * .5 else min(235, int((y - th * .5) / (th * .5) * 260)) for y in range(th)])
    card.paste(Image.new('RGB', (tw, th), (11, 18, 32)), (0, 0), grad.resize((tw, th)))
    F = '/usr/share/fonts/opentype/inter/'
    d = ImageDraw.Draw(card)
    d.text((56, th - 150), title, font=ImageFont.truetype(F + 'Inter-Bold.otf', 60), fill='white')
    d.text((58, th - 76), sub, font=ImageFont.truetype(F + 'Inter-Medium.otf', 30), fill=(203, 213, 225))
    card.save(os.path.join(SITE, dst), 'JPEG', quality=82, progressive=True)

def unit_line(p, u, on=False):
    # Prices: official TCP plus Bryan's Excel promo only (never the price list's promo terms)
    xp = u.get('xp') if on else None
    tail = f" · TCP {peso(u['tcp'])}"
    if xp and 'cash' in xp: tail += f" · promo cash {peso(xp['cash'])}"
    elif xp and 'btcp' in xp: tail += f" · promo bank TCP {peso(xp['btcp'])}"
    if p['kind'] == 'condo':
        return f"Unit {u['u']} · {u['type']} · {u['area']:g} sqm · {u['floor']}F" + tail
    s = f"Block {u['b']} · Lot {u['l']} · {u['area']:g} sqm"
    if p['kind'] == 'hl': s += f" · {u.get('model','Opal')}"
    return s + tail

def hampton_facts(S, L, units, on):
    """Plain-HTML questions and answers for the Hampton page (Dec 15, 2026).
    Gives the page its own text: Google had filed it as a duplicate of the home page.
    It also answers "is Hampton sold out?" (an old Facebook page says so). Every figure comes from the data files."""
    pr = S['project']; dist = {x['n']: x['d'] for x in pr['access']['places']}
    tcps = [u['tcp'] for u in units]; areas = [u['area'] for u in units]; asof = L.get('priceListAsOfText', '')
    if units:
        avail = (f"No. As of the {asof} Filinvest price list, {len(units)} {'lot is' if len(units)==1 else 'lots are'} still available in Phase 2. "
                 "Older posts online that say Hampton Orchards is sold out are out of date.")
        cash = [u['xp']['cash'] for u in units if on and u.get('xp') and 'cash' in u['xp']]
        price = f"Lot prices run from {peso(min(tcps))} to {peso(max(tcps))} total contract price, for {min(areas):g} to {max(areas):g} sqm."
        if cash: price += f" With the exclusive promo{until_txt(L)}, spot cash starts at {peso(min(cash))}."
    else:
        avail = f"No lots are listed on the {asof} Filinvest price list. Message me and I'll tell you if one opens up."; price = None
    am = [a['n'].lower() for a in S['amenities']]
    qa = [('Is Hampton Orchards sold out?', avail)]
    if price: qa.append(('How much is a lot in Hampton Orchards?', price))
    qa += [('Where is Hampton Orchards?', f"It's in {pr['location']}, between Angeles and San Fernando. SM Telabastagan is {dist['SM Telabastagan']} away, the NLEX Angeles exit {dist['Angeles Exit (NLEX)']}, SM Clark {dist['SM Clark']} and Clark International Airport {dist['Clark International Airport']}."),
           ('How big is the subdivision?', f"The whole community covers {pr['totalArea']} with {pr['totalUnits']}. Phase 2 is {pr['phaseArea']} with {pr['phaseUnits']}, and the typical lot is {pr['typicalLot'].replace('±', '')}, more or less. The theme is {pr['theme']}."),
           ('What amenities does it have?', f"{', '.join(am[:-1])} and {am[-1]}.".capitalize())]
    items = ''.join(f'<div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in qa)
    return ('<!--seo:facts--><style>#faq{padding-block:0 48px}#faq h2{font-size:30px;margin-bottom:20px}#faq .qa{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:20px 32px}'
            '#faq h3{margin:0 0 6px;font-size:18px;line-height:1.3;color:var(--navy)}#faq p{margin:0;font-size:16px;line-height:1.6}</style>'
            f'<section id="faq" class="wrap" aria-labelledby="faqH"><h2 id="faqH">About Hampton Orchards lots</h2><div class="qa">{items}</div></section><!--/seo:facts-->\n')

def build(p):
    S = J(p['site']); L = J(p['lots']); units = L[p['key']]; pr = S['project']; ag = S['agent']; wi = S.get('websiteInfo', {})
    url = BASE + ('' if p['file'] == 'index.html' else p['file'])
    on = promo_on(L)
    tcps = [u['tcp'] for u in units]; low = min(tcps); high = max(tcps)
    areas = [u['area'] for u in units]
    promo_low = min((u['xp']['btcp'] for u in units if u.get('xp')), default=None) if on else None
    cash_low = min((u['xp']['cash'] for u in units if u.get('xp') and 'cash' in u['xp']), default=None) if on else None
    sizes = f"{min(areas):g}–{max(areas):g} sqm" if min(areas) != max(areas) else f"{min(areas):g} sqm"
    desc = f"{len(units)} available {p['what']} at {p['project']}, {p['town']}, Pampanga" if p['kind'] != 'condo' else f"{len(units)} available {p['what']} at {p['project']}, {pr['location']}"
    desc += f" from {p['brand']}" + (", an exclusive gated subdivision" if p['kind'] != 'condo' else "") + f". {sizes}, TCP from {mil(low)}."
    desc += p.get('extra', '')
    if on and cash_low: desc += f" Exclusive promo{until_txt(L)}: cash from {mil(cash_low)}."
    elif on and promo_low: desc += f" Exclusive bank promo{until_txt(L)}: from {mil(promo_low)}."
    desc += (" Prices, floor plans, drone footage, vicinity map." if p['kind']=='condo' else " Prices, site plan, drone footage, vicinity map.") + (" For homebuyers, OFWs and investors." ) + f" Inquire with Bryan Fausto, {ag['title']} (MFR Realty Corp.)."
    img = BASE + p['og']; name = p['project']
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "RealEstateAgent", "@id": BASE + "#agent", "sameAs": SAME, "name": f"{ag['name']} Fausto", "jobTitle": f"{ag['title']} under supervising broker {wi.get('brokerName') or 'MFR Realty Corp.'}",
         "telephone": ag.get('phoneE164'), "email": ag.get('email'), "url": BASE + "about.html", "image": BASE + "media/avatar.jpg",
         "parentOrganization": {"@type": "RealEstateAgent", "name": wi.get('brokerName') or 'MFR Realty Corp.', "description": f"Supervising broker, PRC License No. {wi.get('brokerPrcNo','')}"},
         "areaServed": ["Pampanga", "Clark", "Angeles City", "San Fernando", "Makati City", "Metro Manila"],
         "knowsAbout": ["Filinvest", "Hampton Orchards", "Claremont", "100 West Makati"]},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": p['title'], "description": desc,
         "inLanguage": "en-PH", "primaryImageOfPage": img, "dateModified": TODAY.isoformat(),
         "about": {"@id": url + "#product"}},
        {"@type": "Product", "@id": url + "#product", "name": f"{name} – {p['what']}", "brand": {"@type": "Brand", "name": p['brand']},
         "description": pr.get('intro') or desc, "image": [img],
         "offers": {"@type": "AggregateOffer", "priceCurrency": "PHP", "lowPrice": low, "highPrice": high,
                    "offerCount": len(units), "availability": "https://schema.org/InStock",
                    "seller": {"@id": BASE + "#agent"}, "url": url}},
        {"@type": "Place", "name": name, "address": {"@type": "PostalAddress", "streetAddress": pr['location'],
         "addressLocality": p['town'], "addressRegion": "Metro Manila" if p['kind'] == 'condo' else "Pampanga", "addressCountry": "PH"}}]}
    head = '\n'.join([
        '<!--seo:head-->',
        f'<title>{esc(p["title"])}</title>',
        f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="theme-color" content="#0F172A">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Bryan Eduard Fausto · Sales Consultant, MFR Realty Corp.">',
        '<meta property="og:locale" content="en_PH">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:title" content="{esc(p["title"])}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="Drone view of {esc(name)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(p["title"])}">',
        f'<meta name="twitter:description" content="{esc(desc)}">',
        f'<meta name="twitter:image" content="{img}">',
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>',
        '<!--/seo:head-->'])
    f = os.path.join(SITE, p['file']); h = open(f, encoding='utf-8').read()
    if '<!--seo:head-->' in h:
        h = re.sub(r'<!--seo:head-->.*?<!--/seo:head-->', lambda m: head, h, flags=re.S)
    else:
        h, n = re.subn(r'<title>[^<]*</title>', lambda m: head, h, count=1); assert n == 1
    h = h.replace('<html lang="en">', '<html lang="en-PH">')
    # plain-HTML unit list inside #grid (replaced by script on load)
    lis = ''.join(f'<li>{esc(unit_line(p, u, on))}</li>' for u in sorted(units, key=lambda u: u['tcp']))
    note = f'<p>{len(units)} available · prices from the Filinvest price list as of {esc(L.get("priceListAsOfText",""))}.</p>'
    static = f'<!--seo:list--><div class="seo-list">{note}<ul>{lis}</ul></div><!--/seo:list-->'
    if '<!--seo:list-->' in h:
        h = re.sub(r'<!--seo:list-->.*?<!--/seo:list-->', lambda m: static, h, flags=re.S)
    else:
        h, n = re.subn(r'(<div class="grid" id="grid">)<p[^>]*>Loading available [^<]*</p>', lambda m: m.group(1) + static, h, count=1); assert n == 1, p['file']
    if '.seo-list{' not in h:
        h = h.replace('</style>', '.seo-list{grid-column:1/-1;color:var(--mute);font-size:14px}.seo-list ul{margin:8px 0 0;padding-left:18px;columns:2 280px}\n</style>', 1)
    # lazy-load images below the hero (static markup and card/stage templates)
    def lazy(m):
        tag = m.group(0)
        if 'loading=' in tag or 'hero' in tag or 'logo' in tag: return tag
        return tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    parts = h.split('</section>', 1)  # first section is the hero: leave it eager
    parts[1] = re.sub(r'<img [^>]*>', lazy, parts[1])
    h = '</section>'.join(parts)
    # buyer-guide links in the project page's link row (between markers, rewritten each run)
    G = {'lot': [('affordable-lots-pampanga.html', 'Affordable lots in Pampanga')],
         'hl': [('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga')],
         'condo': [('affordable-condo-makati.html', 'Affordable condo in Makati')]}[p['kind']]
    G += [g for kk, gg in (('lot', ('affordable-lots-pampanga.html', 'Affordable lots in Pampanga')),
                           ('hl', ('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga')),
                           ('condo', ('affordable-condo-makati.html', 'Affordable condo in Makati'))) if kk != p['kind'] for g in [gg]]
    G += [('real-estate-investment-pampanga-makati.html', 'Real estate investment')]
    guides = '<!--seo:guides--><span style="display:block;margin-top:8px"><b>Buyer guides:</b> ' + ' · '.join(f'<a href="{a}" style="color:#fff;font-weight:600">{t} →</a>' for a, t in G) + '</span><!--/seo:guides-->'
    if '<!--site:footer-->' in h:
        pass  # guide links now live in the site footer (tools/sitefoot.py)
    elif '<!--seo:guides-->' in h:
        h = re.sub(r'<!--seo:guides-->.*?<!--/seo:guides-->', lambda m: guides, h, flags=re.S)
    else:
        h, nn = re.subn(r'(<p class="xlink"[^>]*>.*?)(</p>)', lambda m: m.group(1) + guides + m.group(2), h, count=1, flags=re.S); assert nn == 1, p['file']
    if p['file'] == 'hampton-orchards.html':
        h = re.sub(r'<!--seo:facts-->.*?<!--/seo:facts-->\n', '', h, flags=re.S)
        assert h.count('<style>\n#contact{') == 1
        h = h.replace('<style>\n#contact{', hampton_facts(S, L, units, on) + '<style>\n#contact{', 1)
    open(f, 'w', encoding='utf-8').write(h)
    og_image(p['heroV'], p['og'], p['project'], p['cardSub'], p.get('yc', .45))
    return url, desc

def build_home():
    """Main page: SEO head + plain-HTML project list (index.html, built by make_home.py)."""
    rows = []; total = 0; lows = []
    for p in PAGES:
        L = J(p['lots']); u = L[p['key']]; total += len(u); low = min(x['tcp'] for x in u); lows.append(low)
        extra = ''
        if promo_on(L):
            c = [x['xp']['cash'] for x in u if x.get('xp') and 'cash' in x['xp']]; b = [x['xp']['btcp'] for x in u if x.get('xp')]
            extra = f" · exclusive promo{until_txt(L)}: " + (f"cash from {mil(min(c))}" if c else f"bank from {mil(min(b))}")
        rows.append((p, len(u), low, extra))
    title = 'Filinvest Lots, House and Lot and Condos in Pampanga and Makati | Bryan Eduard Fausto'
    desc = (f"{total} available Filinvest units: lots at Hampton Orchards (Bacolor) and Claremont Phase 5 (Mabalacat), "
            f"Opal house and lot at Claremont Phase 4, and condos at 100 West Makati. TCP from {mil(min(lows))}. "
            "For homebuyers, OFWs and investors. Updated prices, promos, site plans and drone footage. Bryan Eduard Fausto, Sales Consultant (MFR Realty Corp.).")
    S = J('data/site.json'); ag = S['agent']; wi = S.get('websiteInfo', {})
    img = BASE + 'media/og-claremont-ph4.jpg'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "RealEstateAgent", "@id": BASE + "#agent", "sameAs": SAME, "name": f"{ag['name']} Fausto",
         "jobTitle": f"{ag['title']} under supervising broker {wi.get('brokerName') or 'MFR Realty Corp.'}",
         "telephone": ag.get('phoneE164'), "email": ag.get('email'), "url": BASE + "about.html", "image": BASE + "media/avatar.jpg",
         "parentOrganization": {"@type": "RealEstateAgent", "name": wi.get('brokerName') or 'MFR Realty Corp.', "description": f"Supervising broker, PRC License No. {wi.get('brokerPrcNo','')}"},
         "areaServed": ["Pampanga", "Clark", "Angeles City", "San Fernando", "Makati City", "Metro Manila"]},
        {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "Bryan Eduard Fausto · Filinvest properties", "inLanguage": "en-PH"},
        {"@type": "ItemList", "name": "Filinvest projects", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": BASE + p['file'], "name": p['project']} for i, (p, *_ ) in enumerate(rows)]}]}
    head = '\n'.join(['<!--seo:head-->', f'<title>{esc(title)}</title>', f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{BASE}">', '<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="theme-color" content="#0F172A">',
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Bryan Eduard Fausto · Sales Consultant, MFR Realty Corp.">',
        '<meta property="og:locale" content="en_PH">', f'<meta property="og:url" content="{BASE}">', f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">', f'<meta property="og:image" content="{BASE}media/og-home.jpg">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(desc)}">', f'<meta name="twitter:image" content="{BASE}media/og-home.jpg">',
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', '<!--/seo:head-->'])
    lis = ''.join(f'<li><a href="{p["file"]}">{esc(p["project"])}</a> · {esc(p["what"])} · {esc(p["town"])} · {n} available · TCP from {peso(low)}{esc(x)}</li>' for p, n, low, x in rows)
    static = f'<!--seo:list--><div class="seo-list"><ul>{lis}</ul></div><!--/seo:list-->'
    f = os.path.join(SITE, 'index.html'); h = open(f, encoding='utf-8').read()
    h = re.sub(r'<!--seo:head-->.*?<!--/seo:head-->', lambda m: head, h, flags=re.S)
    h = re.sub(r'<!--seo:list-->.*?<!--/seo:list-->', lambda m: static, h, flags=re.S)
    open(f, 'w', encoding='utf-8').write(h)
    og_image('media/claremont-ph4/houses_0440_s011.jpg', 'media/og-home.jpg', 'Filinvest lots, homes and condos', 'Pampanga and Makati · Bryan Eduard Fausto, Sales Consultant', .30)
    return BASE, desc

out = [build_home()] + [build(p) for p in PAGES]
open(os.path.join(SITE, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
out.append((BASE + 'about.html', ''))
out.append((BASE + 'affordable-lots-pampanga.html', ''))
out.append((BASE + 'affordable-house-and-lot-pampanga.html', ''))
out.append((BASE + 'affordable-condo-makati.html', ''))
out.append((BASE + 'real-estate-investment-pampanga-makati.html', ''))
out.append((BASE + 'guides.html', ''))
for (u, _), pr in zip(out, [1.0, 0.9, 0.9, 0.9, 0.9, 0.8, 0.9, 0.9, 0.9, 0.9, 0.7]):
    sm.append(f'  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>daily</changefreq><priority>{pr}</priority></url>')
sm.append('</urlset>')
open(os.path.join(SITE, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
for u, d in out: print(u, '\n  ', d)
import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_about.py')], cwd=SITE, check=True)
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_lots_pampanga.py')], cwd=SITE, check=True)
for b in ('make_house_lot_pampanga.py', 'make_condo_makati.py', 'make_investment.py', 'make_guides_hub.py', 'sitefoot.py'):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), b)], cwd=SITE, check=True)
# Site plans with available lots pinned (sent by the Messenger bot). Never fails the sync.
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_pinned_plans.py')], cwd=SITE, check=False)
