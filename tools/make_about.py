#!/usr/bin/env python3
"""Build about.html: a plain-HTML page about Bryan Eduard Fausto (for name searches).

Run from the site root:  python3 tools/make_about.py
Everything comes from the data files and the profile list in tools/seo.py (SAME).
No JavaScript: search engines and visitors see the same text.
Rule: Bryan is a Sales Consultant under supervising broker MFR Realty Corp.
Never present the page as his own realty business.
"""
import json, os, re, html

SITE = '.'
BASE = 'https://bryanfaustorealty.github.io/'
src = open(os.path.join(SITE, 'tools/seo.py'), encoding='utf-8').read()
SAME = json.loads(re.search(r"^SAME = (\[.*?\])", src, re.M).group(1).replace("'", '"'))
LABEL = {'share.google': 'Google Business Profile', 'facebook.com': 'Facebook', 'instagram.com': 'Instagram',
         'tiktok.com': 'TikTok', 'youtube.com': 'YouTube', 'linkedin.com': 'LinkedIn', 'x.com': 'X', 'threads': 'Threads'}
def label(u): return next((v for k, v in LABEL.items() if k in u), u)
def esc(s): return html.escape(str(s), quote=True)
def J(p): return json.load(open(os.path.join(SITE, p), encoding='utf-8'))

S = J('data/site.json'); ag = S['agent']; wi = S.get('websiteInfo', {})
NAME = 'Bryan Eduard Fausto'
BROKER = wi.get('brokerName') or 'MFR REALTY CORP.'; PRC = wi.get('brokerPrcNo', '')
MSG = 'https://m.me/' + (wi.get('messengerPage') or 'bryanfausto.filinvest')
PROJ = [('hampton-orchards.html', 'Hampton Orchards Phase 2', 'Residential lots', 'Bacolor, Pampanga', 'data/lots.json', 'lots'),
        ('claremont-phase-4.html', 'Claremont Phase 4', 'Opal house and lot', 'Mabalacat City, Pampanga', 'data/claremont-ph4/lots.json', 'lots'),
        ('claremont-phase-5.html', 'Claremont Phase 5', 'Residential lots', 'Mabalacat City, Pampanga', 'data/claremont-ph5/lots.json', 'lots'),
        ('100west.html', '100 West Makati', '1BR and 2BR condos', 'Gil Puyat Ave, Makati City', 'data/100west/units.json', 'units')]
rows = [(f, n, w, t, len(J(p)[k])) for f, n, w, t, p, k in PROJ]

title = 'Bryan Fausto, Filinvest Pampanga | MFR Top Sales Agent 2025'
desc = ('Bryan Fausto is a Filinvest sales consultant for lots, house and lot, and condos in Pampanga and Makati. '
        'MFR Top Sales Agent for 2025. Ask about prices.')
AWARDS = [('award-mfr-2025.jpg', 'Top 1 Sales Agent, full year 2025', 'MFR Real Estate Corporation, 2025 Annual Awards', 'March 12, 2026 · San Juan, Metro Manila',
           'Bryan Eduard Fausto holding his Top Sales Agent 2025 certificate on stage at the MFR Real Estate Corporation annual awards'),
          ('award-filinvest-q4-2025.jpg', 'Top Sales Agent, Q4 2025', 'Filinvest Land, Inc. Rockstar Awards', 'March 19, 2026 · Filinvest Mimosa+ Leisure City, Clark, Pampanga',
           'Filinvest Land Rockstar Awards certificate naming Bryan Eduard Fausto Top Sales Agent for Q4 2025')]
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ProfilePage", "@id": BASE + "about.html", "url": BASE + "about.html", "name": title, "description": desc,
     "inLanguage": "en-PH", "isPartOf": {"@id": BASE + "#site"}, "mainEntity": {"@id": BASE + "about.html#bryan"}},
    {"@type": "Person", "@id": BASE + "about.html#bryan", "name": NAME, "alternateName": ["Bryan Fausto", "Bryan Eduard"],
     "jobTitle": f"Sales Consultant under supervising broker {BROKER}", "url": BASE + "about.html", "image": BASE + "media/avatar.jpg",
     "telephone": ag.get('phoneE164'), "email": ag.get('email'), "sameAs": SAME,
     "worksFor": {"@type": "RealEstateAgent", "name": BROKER, "description": f"Supervising broker, PRC License No. {PRC}"},
     "award": [f"{t}, {o}" for _, t, o, _, _ in AWARDS],
     "knowsAbout": ["Filinvest", "Hampton Orchards", "Claremont Mabalacat", "100 West Makati", "Pampanga real estate", "bank financing"],
     "areaServed": ["Pampanga", "Clark", "Angeles City", "San Fernando", "Mabalacat City", "Bacolor", "Makati City"]},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "All projects", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": f"About {NAME}", "item": BASE + "about.html"}]}]}

_h = J('data/lots.json'); _n = len(_h['lots'])
hampton = (f' Its post saying Hampton Orchards is sold out is out of date: {_n} {"lot is" if _n == 1 else "lots are"} <a href="hampton-orchards.html">still available in Phase 2</a> as of the {esc(_h["priceListAsOfText"])} price list.' if _n else '')
awards = ''.join(f'<li><img src="media/{f}" alt="{esc(a)}" width="1200" height="760" loading="lazy" decoding="async"><div><b>{esc(t)}</b><span>{esc(o)}</span><span>{esc(d)}</span></div></li>' for f, t, o, d, a in AWARDS)
projects = ''.join(f'<li><a href="{f}"><b>{esc(n)}</b><span>{esc(w)} · {esc(t)} · {c} available</span></a></li>' for f, n, w, t, c in rows)
profiles = ''.join(f'<li><a href="{esc(u)}" rel="me noopener" target="_blank">{esc(label(u))}</a></li>' for u in SAME)

GA_TAG = open(os.path.join(SITE,'hampton-orchards.html'),encoding='utf-8').read().split('<!--ga-->')[1].split('<!--/ga-->')[0]
GA_TAG = '<!--ga-->'+GA_TAG+'<!--/ga-->'

page = f'''<!DOCTYPE html>
<html lang="en-PH">
<head>
{GA_TAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}about.html">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0F172A">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{NAME} · Sales Consultant, MFR Realty Corp.">
<meta property="og:locale" content="en_PH">
<meta property="og:url" content="{BASE}about.html">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}media/og-home.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="profile:first_name" content="Bryan Eduard"><meta property="profile:last_name" content="Fausto">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}media/og-home.jpg">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F8FAFC,#0B1220);--card:light-dark(#FFFFFF,#111A2B);--ink:light-dark(#1F2937,#E5E7EB);--mute:light-dark(#4B5563,#A3AEC2);--line:light-dark(#E5E7EB,#24314A);--navy:light-dark(#1E3A5F,#9CC2EE);--teal:#0F766E}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}}
a{{color:var(--navy)}}
:focus-visible{{outline:3px solid #F59E0B;outline-offset:2px}}
.wrap{{max-width:880px;margin:0 auto;padding:0 20px}}
header{{background:var(--card);border-bottom:1px solid var(--line)}}
header .wrap{{max-width:1200px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding-block:12px}}
.brand{{display:flex;flex-direction:column;line-height:1.15;text-decoration:none}}.brand b{{color:var(--navy);font-size:20px}}.brand span{{font-size:13px;color:var(--mute)}}
nav{{display:flex;gap:20px;align-items:center;font-size:15px}}nav a{{text-decoration:none}}
.cta{{background:var(--teal);color:#fff!important;padding:12px 18px;border-radius:8px;font-weight:600}}
.crumb{{font-size:14px;color:var(--mute);margin:24px 0 0}}
.top{{display:flex;gap:24px;align-items:center;margin:20px 0 28px}}
.top img{{width:128px;height:128px;border-radius:50%;object-fit:cover;flex:none;border:3px solid var(--card);box-shadow:0 4px 16px rgba(15,23,42,.15)}}
h1{{font-size:44px;line-height:1.05;margin:0;color:var(--navy)}}
.role{{margin:8px 0 0;font-size:18px;color:var(--mute)}}
h2{{font-size:26px;margin:36px 0 12px;color:var(--navy)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px 22px}}
.pl{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
.pl a{{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;text-decoration:none;color:inherit}}
.pl a:hover{{border-color:var(--teal)}}.pl b{{display:block;color:var(--navy);font-size:18px}}.pl span{{font-size:14px;color:var(--mute)}}
.aw{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
.aw li{{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}}
.aw img{{display:block;width:100%;height:auto;aspect-ratio:30/19;object-fit:cover}}
.aw div{{padding:14px 18px 16px}}.aw b{{display:block;color:var(--navy);font-size:18px}}.aw span{{display:block;font-size:14px;color:var(--mute)}}
.badge{{display:inline-block;margin:12px 0 0;padding:6px 12px;border-radius:999px;background:var(--navy);color:var(--card);font-size:14px;font-weight:600}}
.cl{{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:10px}}
.cl a{{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);text-decoration:none;font-weight:600;font-size:15px}}
.cl .solid{{background:var(--teal);border-color:var(--teal);color:#fff}}
footer{{margin-top:48px;background:#1E3A5F;color:#CBD5E1}}footer .wrap{{padding-block:28px;font-size:12px;line-height:1.6}}footer a{{color:#fff}}
@media(max-width:640px){{.top{{flex-direction:column;align-items:flex-start;gap:16px}}.top img{{width:104px;height:104px}}h1{{font-size:34px}}.pl,.aw{{grid-template-columns:minmax(0,1fr)}}}}
</style>
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="./"><b>Bryan Eduard</b><span>Sales Consultant · MFR Realty Corp.</span></a>
  <nav><a href="./">All projects</a><a class="cta" href="{MSG}" target="_blank" rel="noopener">Message me</a></nav>
</div></header>
<main class="wrap">
  <p class="crumb"><a href="./">All projects</a> › About</p>
  <div class="top">
    <img src="media/avatar.jpg" alt="{NAME}, Filinvest sales consultant" width="128" height="128">
    <div><h1>{NAME}</h1><p class="role">Filinvest Sales Consultant · Supervising broker: {esc(BROKER)}, PRC License No. {esc(PRC)}</p><p class="badge">MFR Top Sales Agent 2025</p></div>
  </div>
  <div class="card">
    <p style="margin:0 0 12px">Hi, I'm Bryan Fausto. I help home buyers and investors choose and pay for Filinvest properties: lots in Bacolor and Mabalacat, Pampanga, house and lot units near Clark, and condos in Makati.</p>
    <p style="margin:0 0 12px">I was MFR Real Estate Corporation's Top 1 Sales Agent for 2025. Filinvest Land also named me a Top Sales Agent for Q4 2025 at its Rockstar Awards.</p>
    <p style="margin:0 0 12px">I work as a sales consultant under the supervision of {esc(BROKER)} (PRC License No. {esc(PRC)}). Message me your budget and preferred size. I'll send the available units with a sample computation for cash or bank financing, and we can set a site visit.</p>
    <p style="margin:0">All payments are made only through Filinvest Land, Inc.'s official payment channels.</p>
  </div>
  <h2>Sales awards</h2>
  <ul class="aw">{awards}</ul>
  <h2>Filinvest projects I handle in Pampanga and Makati</h2>
  <ul class="pl">{projects}</ul>
  <h2>Contact me</h2>
  <ul class="cl">
    <li><a class="solid" href="{MSG}" target="_blank" rel="noopener">Messenger</a></li>
    <li><a href="tel:{esc(ag.get('phoneE164',''))}">Call {esc(ag.get('phone',''))}</a></li>
    <li><a href="mailto:{esc(ag.get('email',''))}">{esc(ag.get('email',''))}</a></li>
  </ul>
  <h2>My official pages</h2>
  <div class="card" style="margin-bottom:16px">
    <p style="margin:0 0 12px">My current Facebook page is <a href="https://www.facebook.com/bryanfausto.filinvest" rel="me noopener" target="_blank">Filinvest Pampanga and NCR - Bryan Fausto</a>, at facebook.com/bryanfausto.filinvest.</p>
    <p style="margin:0">My older page, Filinvest Properties by Bryan Fausto, is at facebook.com/flibryaneduard. I can't access it anymore, so please don't send inquiries there.{hampton}</p>
  </div>
  <ul class="cl">{profiles}</ul>
</main>
<footer><div class="wrap">
  <p style="margin:0 0 8px"><a href="./">← All projects</a> · <a href="affordable-lots-pampanga.html">Affordable lots in Pampanga</a> · <a href="affordable-house-and-lot-pampanga.html">Affordable house and lot in Pampanga</a> · <a href="affordable-condo-makati.html">Affordable condo in Makati</a> · <a href="real-estate-investment-pampanga-makati.html">Real estate investment</a></p>
  <p style="margin:0">{NAME}, Sales Consultant. Supervising broker: {esc(BROKER)}, PRC License No. {esc(PRC)}. Project details, prices and permits are on each project page. All payments are made to Filinvest Land, Inc's official payment channel.</p>
</div></footer>
</body>
</html>
'''
open(os.path.join(SITE, 'about.html'), 'w', encoding='utf-8').write(page)
print('about.html', len(page), 'bytes;', sum(r[4] for r in rows), 'units;', len(SAME), 'profiles')
