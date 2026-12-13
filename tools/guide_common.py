"""Shared shell for the keyword guide pages (plain HTML, no JavaScript).

Used by make_house_lot_pampanga.py and make_condo_makati.py. Same look as
affordable-lots-pampanga.html. GUIDES is the list every page links to, so a
new guide only needs adding here (and in seo.py's sitemap list).
"""
import json, os, html, datetime

SITE = '.'
BASE = 'https://bryanfaustorealty.github.io/'
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()

GUIDES = [
    ('affordable-lots-pampanga.html', 'Affordable lots in Pampanga'),
    ('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga'),
    ('affordable-condo-makati.html', 'Affordable condo in Makati'),
    ('real-estate-investment-pampanga-makati.html', 'Real estate investment in Pampanga and Makati'),
]

def J(p): return json.load(open(os.path.join(SITE, p), encoding='utf-8'))
def esc(s): return html.escape(str(s), quote=True)
def peso(n): return '₱' + f'{round(n):,}'
def mil(n): return '₱' + (f'{n/1e6:.2f}'.rstrip('0').rstrip('.')) + 'M'
def k(n): return '₱' + f'{round(n/100)*100:,}'

S0 = J('data/site.json'); AG = S0['agent']; WI = S0.get('websiteInfo', {})
BROKER = WI.get('brokerName') or 'MFR REALTY CORP.'; PRC = WI.get('brokerPrcNo', '')
MSG = 'https://m.me/' + (WI.get('messengerPage') or 'bryanfausto.filinvest')
GA = open(os.path.join(SITE, 'hampton-orchards.html'), encoding='utf-8').read().split('<!--ga-->')[1].split('<!--/ga-->')[0]

CSS = """:root{color-scheme:light dark;--bg:light-dark(#F8FAFC,#0B1220);--card:light-dark(#FFFFFF,#111A2B);--ink:light-dark(#1F2937,#E5E7EB);--mute:light-dark(#4B5563,#A3AEC2);--line:light-dark(#E5E7EB,#24314A);--navy:light-dark(#1E3A5F,#9CC2EE);--teal:#0F766E;--tealSoft:light-dark(#CCFBF1,#123D3A);--tealInk:light-dark(#134E4A,#99F6E4)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}
a{color:var(--navy)}
:focus-visible{outline:3px solid #F59E0B;outline-offset:2px}
.wrap{max-width:960px;margin:0 auto;padding:0 20px}
header{background:var(--card);border-bottom:1px solid var(--line)}
header .wrap{max-width:1200px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding-block:12px}
.brand{display:flex;flex-direction:column;line-height:1.15;text-decoration:none}.brand b{color:var(--navy);font-size:20px}.brand span{font-size:13px;color:var(--mute)}
nav{display:flex;gap:20px;align-items:center;font-size:15px}nav a{text-decoration:none}
.cta{background:var(--teal);color:#fff!important;padding:12px 18px;border-radius:8px;font-weight:600;text-decoration:none;display:inline-block}
.hero{position:relative;height:320px;overflow:hidden;background:#1E3A5F}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero .cap{position:absolute;inset:auto 0 0;padding:80px 0 28px;background:linear-gradient(transparent,rgba(15,23,42,.88));color:#fff}
.crumb{font-size:14px;color:#CBD5E1;margin:0 0 8px}.crumb a{color:#fff}
h1{font-size:44px;line-height:1.05;margin:0}
.sub{margin:8px 0 0;font-size:17px;color:#E2E8F0}
h2{font-size:26px;line-height:1.15;margin:40px 0 12px;color:var(--navy)}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:24px 0 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}.stat b{display:block;font-size:22px;color:var(--navy)}.stat span{font-size:13px;color:var(--mute)}
.badge{margin:16px 0 0;background:var(--tealSoft);color:var(--tealInk);border-radius:12px;padding:12px 16px;font-size:15px}
.pcs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.pc{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px}.pc h3{margin:0;font-size:20px}.pc h3 a{text-decoration:none}
.pc .loc{margin:2px 0 8px;color:var(--mute);font-size:14px}.pc ul{margin:0;padding-left:18px;font-size:15px}.pc li{margin:3px 0}.more{margin:10px 0 0;font-weight:600}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:14px}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top;white-space:nowrap}
th{font-size:13px;color:var(--mute);font-weight:600}td span{font-size:13px;color:var(--mute)}td s{color:var(--mute);font-size:13px}tr:last-child td{border-bottom:0}
.note{font-size:13px;color:var(--mute);margin:8px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px}.card p{margin:0 0 10px}.card p:last-child{margin:0}.card ul{margin:0 0 10px;padding-left:20px}.card li{margin:4px 0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:0 0 8px}
summary{cursor:pointer;font-weight:600}details p{margin:8px 0 0}
.contact{display:flex;flex-wrap:wrap;gap:10px}
.contact a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);text-decoration:none;font-weight:600}
.contact .solid{background:var(--teal);border-color:var(--teal);color:#fff}
.guides{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}.guides a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);text-decoration:none;font-weight:600}
footer{margin-top:48px;background:#1E3A5F;color:#CBD5E1}footer .wrap{padding-block:28px;font-size:12px;line-height:1.6}footer a{color:#fff}
@media(max-width:700px){h1{font-size:32px}.hero{height:300px}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}thead{display:none}table,tbody,tr,td{display:block}tr{padding:10px 14px;border-bottom:1px solid var(--line)}tr:last-child{border-bottom:0}td{border:0;padding:2px 0;white-space:normal}td[data-l]{display:flex;align-items:baseline;gap:6px}td[data-l]::before{content:attr(data-l);color:var(--mute);font-size:13px;flex:0 0 72px}td[data-l] br{display:none}td[data-l] span{margin-left:6px}td:first-child{font-weight:600}td:first-child br{display:none}td:first-child span{margin-left:6px;font-weight:400}.pcs{grid-template-columns:minmax(0,1fr)}}"""

def faq_html(faq):
    return ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)

def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

def guides_html(current):
    return '<ul class="guides">' + ''.join(f'<li><a href="{f}">{esc(t)} →</a></li>' for f, t in GUIDES if f != current) + '</ul>'

def page(file, title, desc, og, ld_graph, crumb, h1, sub, hero, hero_alt, hero_label, body, ask_h, ask_p, footer_links):
    url = BASE + file
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "en-PH",
         "dateModified": TODAY.isoformat(), "isPartOf": {"@id": BASE + "#site"}, "primaryImageOfPage": BASE + og},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "All projects", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}] + ld_graph}
    flinks = ' · '.join([f'<a href="./">← All projects</a>'] + [f'<a href="{f}">{esc(t)}</a>' for f, t in footer_links] + ['<a href="about.html">About Bryan</a>'])
    html_ = f'''<!DOCTYPE html>
<html lang="en-PH">
<head>
<!--ga-->{GA}<!--/ga-->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0F172A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Bryan Eduard Fausto · Sales Consultant, MFR Realty Corp.">
<meta property="og:locale" content="en_PH">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}{og}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
{CSS}
</style>
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="./"><b>Bryan Eduard</b><span>Sales Consultant · MFR Realty Corp.</span></a>
  <nav><a href="./">All projects</a><a class="cta" href="{MSG}" target="_blank" rel="noopener">Message me</a></nav>
</div></header>
<section class="hero" aria-label="{esc(hero_label)}">
  <img src="{hero}" alt="{esc(hero_alt)}">
  <div class="cap"><div class="wrap">
    <p class="crumb"><a href="./">All projects</a> › {esc(crumb)}</p>
    <h1>{esc(h1)}</h1>
    <p class="sub">{esc(sub)}</p>
  </div></div>
</section>
<main class="wrap">
{body}

  <h2>Other buyer guides</h2>
  {guides_html(file)}

  <h2>{esc(ask_h)}</h2>
  <p style="margin:0 0 12px">{esc(ask_p)}</p>
  <div class="contact">
    <a class="solid" href="{MSG}" target="_blank" rel="noopener">Message me on Messenger</a>
    <a href="tel:{esc(AG.get('phoneE164',''))}">Call {esc(AG.get('phone',''))}</a>
    <a href="mailto:{esc(AG.get('email',''))}">{esc(AG.get('email',''))}</a>
  </div>
</main>
<footer><div class="wrap">
  <p style="margin:0 0 8px">{flinks}</p>
  <p style="margin:0">Bryan Eduard Fausto, Sales Consultant. Supervising broker: {esc(BROKER)}, PRC License No. {esc(PRC)}. Prices and availability are subject to change without notice. All payments are made to Filinvest Land, Inc's official payment channels.</p>
</div></footer>
</body>
</html>
'''
    open(os.path.join(SITE, file), 'w', encoding='utf-8').write(html_)
    print(file, len(html_), 'bytes;', title)
