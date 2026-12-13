#!/usr/bin/env python3
"""Build affordable-lots-pampanga.html: a plain-HTML landing page for the search
"affordable lot in Pampanga" (and "lot for sale Pampanga", "murang lote Pampanga").

Run from the site root:  python3 tools/make_lots_pampanga.py
(seo.py runs it after every sync, so prices follow data/*.json automatically.)
Sources: data/lots.json (Hampton Orchards Ph2) and data/claremont-ph5/lots.json.
Rules: no competitor project names; Bryan is a Sales Consultant under MFR Realty Corp.;
promo price shown with the official TCP crossed out; payments only to Filinvest.
No JavaScript: search engines and visitors see the same text.
"""
import json, os, html, datetime

SITE = '.'
BASE = 'https://bryanfaustorealty.github.io/'
FILE = 'affordable-lots-pampanga.html'
URL = BASE + FILE
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()

def J(p): return json.load(open(os.path.join(SITE, p), encoding='utf-8'))
def esc(s): return html.escape(str(s), quote=True)
def peso(n): return '₱' + f'{round(n):,}'
def mil(n): return '₱' + (f'{n/1e6:.2f}'.rstrip('0').rstrip('.')) + 'M'
def k(n): return '₱' + f'{round(n/100)*100:,}'

PROJ = [
    dict(key='hampton', file='hampton-orchards.html', name='Hampton Orchards Phase 2', short='Hampton Orchards',
         town='Bacolor', site='data/site.json', lots='data/lots.json', brand='Aspire by Filinvest',
         near='between Angeles and San Fernando, 2.3 km to SM Telabastagan, 7.5 km to NLEX Angeles Exit'),
    dict(key='claremont', file='claremont-phase-5.html', name='Claremont Phase 5', short='Claremont Ph5',
         town='Mabalacat City', site='data/claremont-ph5/site.json', lots='data/claremont-ph5/lots.json', brand='Futura by Filinvest',
         near='near Clark, 10.2 km to Clark International Airport, 11.6 km to SM Clark'),
]

S0 = J('data/site.json'); ag = S0['agent']; wi = S0.get('websiteInfo', {})
BROKER = wi.get('brokerName') or 'MFR REALTY CORP.'; PRC = wi.get('brokerPrcNo', '')
MSG = 'https://m.me/' + (wi.get('messengerPage') or 'bryanfausto.filinvest')

rows = []; allunits = []
for p in PROJ:
    L = J(p['lots']); S = J(p['site']); u = L['lots']; pr = S['project']
    ex = L.get('exclusive'); on = bool(ex and TODAY <= datetime.date.fromisoformat(ex['until']))
    for x in u: allunits.append((p, L, x, on))
    persqm = [x['tcp'] / x['area'] for x in u]
    cash_lo = min(x['cash'] for x in u)
    xcash = [x['xp']['cash'] for x in u if on and x.get('xp') and 'cash' in x['xp']]
    xb15 = [x['xp']['b15'] for x in u if on and x.get('xp') and 'b15' in x['xp']]
    p.update(L=L, pr=pr, n=len(u), on=on, ex=ex,
             area=(min(x['area'] for x in u), max(x['area'] for x in u)),
             tcp=(min(x['tcp'] for x in u), max(x['tcp'] for x in u)),
             sqm=(min(persqm), max(persqm)), cash=cash_lo,
             bank=min(x['bank'] for x in u), dp=min(x['dp'] for x in u),
             xcash=min(xcash) if xcash else None, xb15=min(xb15) if xb15 else None,
             asof=L.get('priceListAsOfText', ''), rf=L.get('reservationFee', 20000))

total = sum(p['n'] for p in PROJ)
tcp_lo = min(p['tcp'][0] for p in PROJ)
sqm_lo = min(p['sqm'][0] for p in PROJ); sqm_hi = max(p['sqm'][1] for p in PROJ)
bank_lo = min(p['bank'] for p in PROJ)
promo = [p for p in PROJ if p['on'] and p['xcash']]
xcash_lo = min((p['xcash'] for p in promo), default=None)
xb15_lo = min((p['xb15'] for p in PROJ if p['xb15']), default=None)
until = next((p['ex']['untilText'] for p in promo), '')
rf = PROJ[0]['rf']

# cheapest lots across both projects (promo cash when on, else official TCP)
def eff(t): p, L, x, on = t; return x['xp']['cash'] if on and x.get('xp') and 'cash' in x['xp'] else x['tcp']
cheap = sorted(allunits, key=eff)[:1] + []
best = sorted([t for p in PROJ for t in sorted([u for u in allunits if u[0] is p], key=eff)[:4]], key=eff)
def tag(x):
    t = x.get('tags') or []
    return {'corner': 'Corner', 'edge': 'Edge', 'park': 'Near park', 'quiet': 'Inner, quiet'}.get(t[0], '') if t else ''

trs = []
for p, L, x, on in best:
    xp = x.get('xp') or {}
    if on and 'cash' in xp:
        cash = f'<s>{peso(x["cash"])}</s> <b>{peso(xp["cash"])}</b>'
        mo = f'{peso(xp["b15"])}/mo' if 'b15' in xp else f'{peso(x["bank"])}/mo'
    else:
        cash = f'<b>{peso(x["cash"])}</b>'; mo = f'{peso(x["bank"])}/mo'
    trs.append(f'<tr><td><a href="{p["file"]}">{esc(p["short"])}</a><br><span>{esc(p["town"])}</span></td>'
               f'<td data-l="Lot">Blk {x["b"]} Lot {x["l"]}<br><span>{x["area"]:g} sqm{(" · " + tag(x)) if tag(x) else ""}</span></td>'
               f'<td data-l="TCP">{peso(x["tcp"])}<br><span>{k(x["tcp"]/x["area"])}/sqm</span></td><td data-l="Cash">{cash}</td><td data-l="Bank est.">{mo}</td></tr>')

cards = []
for p in PROJ:
    pr = p['pr']
    promo_line = (f'<li><b>Exclusive promo until {esc(p["ex"]["untilText"])}:</b> cash from {mil(p["xcash"])}'
                  + (f', bank from about {peso(p["xb15"])}/mo' if p['xb15'] else '') + '</li>') if p['on'] and p['xcash'] else ''
    cards.append(f'''<article class="pc"><h3><a href="{p["file"]}">{esc(p["name"])}</a></h3>
<p class="loc">{esc(pr["location"])} · {esc(p["brand"])}</p>
<ul>
<li><b>{p["n"]} lots available</b>, {p["area"][0]:g}–{p["area"][1]:g} sqm (typical {esc(pr.get("typicalLot","").replace(" sqm±"," sqm"))})</li>
<li>TCP {mil(p["tcp"][0])}–{mil(p["tcp"][1])} · {k(p["sqm"][0])}–{k(p["sqm"][1])} per sqm</li>
<li>Spot cash (official promo) from {mil(p["cash"])}</li>
{promo_line}
<li>Bank financing from about {peso(p["bank"])}/mo (official price list)</li>
<li>{esc(p["near"])}</li>
</ul>
<p class="more"><a href="{p["file"]}">See all {p["n"]} lots, site plan and drone video →</a></p></article>''')

cheap_area = f'{min(allunits, key=lambda t: t[2]["tcp"])[2]["area"]:g}'
faq = [
    ('How much is an affordable lot in Pampanga?',
     f'It depends on what kind of land you buy. Raw or farm land costs less per square meter but often comes without roads or utilities. '
     f'Lots in a developed Filinvest subdivision start at {mil(tcp_lo)} total contract price (TCP) for a {cheap_area} sqm lot, about {k(sqm_lo)}–{k(sqm_hi)} per sqm. '
     f'That TCP already includes miscellaneous fees and VAT.'
     + (f' With the exclusive cash promo until {until}, lots start at {mil(xcash_lo)}.' if xcash_lo else '')),
    ('What is the cheapest Filinvest lot in Pampanga right now?',
     (lambda t: f'{t[0]["name"]}, Block {t[2]["b"]} Lot {t[2]["l"]} ({t[2]["area"]:g} sqm), TCP {peso(t[2]["tcp"])}'
      + (f', or {peso(t[2]["xp"]["cash"])} cash with the exclusive promo' if t[3] and t[2].get("xp", {}).get("cash") else '')
      + f'. Prices are from the Filinvest price list as of {t[1].get("priceListAsOfText","")} and change when units are sold.')(cheap[0])),
    ('How much is the monthly payment for a lot in Pampanga?',
     f'With bank financing, monthly amortization starts at about {peso(bank_lo)} on the official price list'
     + (f', or about {peso(xb15_lo)} with the exclusive bank promo (87.5% loan at 6.75% over 15 years)' if xb15_lo else '')
     + '. Final rates depend on the bank on approval. Deferred cash over 36 months with no bank is also available.'),
    ('How much is the reservation fee?', f'{peso(rf)} for all lots at Hampton Orchards and Claremont Phase 5. It is deducted from your price.'),
    ('Where are these lots located?',
     'Hampton Orchards Phase 2 is in Brgy. Calibutbut, Bacolor, between Angeles City and San Fernando. '
     'Claremont Phase 5 is in Brgy. Sta. Maria, Mabalacat City, near Clark and Clark International Airport.'),
    ('Magkano ang lote sa Pampanga?',
     f'Sa Filinvest, nagsisimula sa {mil(tcp_lo)} TCP ang lote ({cheap_area} sqm)'
     + (f', o {mil(xcash_lo)} cash gamit ang exclusive promo hanggang {until}' if xcash_lo else '')
     + f'. Puwede rin bank financing, mga {peso(bank_lo)} kada buwan. Reservation fee: {peso(rf)}.'),
    ('Who do I pay?',
     "Only Filinvest Land, Inc., through its official payment channels and official receipts. Agents and brokers can't accept payments."),
]
faq_html = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)

title = 'Affordable Lots in Pampanga for Sale' + (f' from {mil(xcash_lo)}' if xcash_lo else f' from {mil(tcp_lo)}') + ' | Filinvest'
desc = (f'{total} Filinvest lots for sale in Pampanga: Hampton Orchards (Bacolor) and Claremont Phase 5 (Mabalacat, near Clark). '
        f'{min(p["area"][0] for p in PROJ):g}–{max(p["area"][1] for p in PROJ):g} sqm, TCP from {mil(tcp_lo)}, {k(sqm_lo)}–{k(sqm_hi)}/sqm'
        + (f', cash promo from {mil(xcash_lo)} until {until}' if xcash_lo else '')
        + f', bank from {peso(bank_lo)}/mo. Updated prices.')

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "@id": URL + "#page", "url": URL, "name": title, "description": desc, "inLanguage": "en-PH",
     "dateModified": TODAY.isoformat(), "isPartOf": {"@id": BASE + "#site"}, "primaryImageOfPage": BASE + "media/og-claremont-ph5.jpg"},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "All projects", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "Affordable lots in Pampanga", "item": URL}]},
    {"@type": "ItemList", "name": "Affordable Filinvest lots in Pampanga", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {
            "@type": "Product", "name": f'{p["name"]} residential lots, {p["town"]}, Pampanga', "url": BASE + p['file'],
            "brand": {"@type": "Brand", "name": p['brand']}, "image": BASE + ("media/og-hampton.jpg" if p['key'] == 'hampton' else "media/og-claremont-ph5.jpg"),
            "offers": {"@type": "AggregateOffer", "priceCurrency": "PHP", "lowPrice": p['tcp'][0], "highPrice": p['tcp'][1],
                       "offerCount": p['n'], "availability": "https://schema.org/InStock", "seller": {"@id": BASE + "#agent"}}}}
        for i, p in enumerate(PROJ)]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}

GA = open(os.path.join(SITE, 'hampton-orchards.html'), encoding='utf-8').read().split('<!--ga-->')[1].split('<!--/ga-->')[0]
asof = ' and '.join(f'{p["short"]}: {p["asof"]}' for p in PROJ)

page = f'''<!DOCTYPE html>
<html lang="en-PH">
<head>
<!--ga-->{GA}<!--/ga-->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{URL}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0F172A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Bryan Eduard Fausto · Sales Consultant, MFR Realty Corp.">
<meta property="og:locale" content="en_PH">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}media/og-claremont-ph5.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}media/og-claremont-ph5.jpg">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F8FAFC,#0B1220);--card:light-dark(#FFFFFF,#111A2B);--ink:light-dark(#1F2937,#E5E7EB);--mute:light-dark(#4B5563,#A3AEC2);--line:light-dark(#E5E7EB,#24314A);--navy:light-dark(#1E3A5F,#9CC2EE);--teal:#0F766E;--tealSoft:light-dark(#CCFBF1,#123D3A);--tealInk:light-dark(#134E4A,#99F6E4)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}}
a{{color:var(--navy)}}
:focus-visible{{outline:3px solid #F59E0B;outline-offset:2px}}
.wrap{{max-width:960px;margin:0 auto;padding:0 20px}}
header{{background:var(--card);border-bottom:1px solid var(--line)}}
header .wrap{{max-width:1200px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding-block:12px}}
.brand{{display:flex;flex-direction:column;line-height:1.15;text-decoration:none}}.brand b{{color:var(--navy);font-size:20px}}.brand span{{font-size:13px;color:var(--mute)}}
nav{{display:flex;gap:20px;align-items:center;font-size:15px}}nav a{{text-decoration:none}}
.cta{{background:var(--teal);color:#fff!important;padding:12px 18px;border-radius:8px;font-weight:600;text-decoration:none;display:inline-block}}
.hero{{position:relative;height:320px;overflow:hidden;background:#1E3A5F}}
.hero img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.hero .cap{{position:absolute;inset:auto 0 0;padding:80px 0 28px;background:linear-gradient(transparent,rgba(15,23,42,.88));color:#fff}}
.crumb{{font-size:14px;color:#CBD5E1;margin:0 0 8px}}.crumb a{{color:#fff}}
h1{{font-size:44px;line-height:1.05;margin:0}}
.sub{{margin:8px 0 0;font-size:17px;color:#E2E8F0}}
h2{{font-size:26px;line-height:1.15;margin:40px 0 12px;color:var(--navy)}}
.stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:24px 0 0}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}}.stat b{{display:block;font-size:22px;color:var(--navy)}}.stat span{{font-size:13px;color:var(--mute)}}
.badge{{margin:16px 0 0;background:var(--tealSoft);color:var(--tealInk);border-radius:12px;padding:12px 16px;font-size:15px}}
.pcs{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
.pc{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px}}.pc h3{{margin:0;font-size:20px}}.pc h3 a{{text-decoration:none}}
.pc .loc{{margin:2px 0 8px;color:var(--mute);font-size:14px}}.pc ul{{margin:0;padding-left:18px;font-size:15px}}.pc li{{margin:3px 0}}.more{{margin:10px 0 0;font-weight:600}}
.tw{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:14px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top;white-space:nowrap}}
th{{font-size:13px;color:var(--mute);font-weight:600}}td span{{font-size:13px;color:var(--mute)}}td s{{color:var(--mute);font-size:13px}}tr:last-child td{{border-bottom:0}}
.note{{font-size:13px;color:var(--mute);margin:8px 0 0}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px}}.card p{{margin:0 0 10px}}.card p:last-child{{margin:0}}
details{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:0 0 8px}}
summary{{cursor:pointer;font-weight:600}}details p{{margin:8px 0 0}}
.contact{{display:flex;flex-wrap:wrap;gap:10px}}
.contact a{{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);text-decoration:none;font-weight:600}}
.contact .solid{{background:var(--teal);border-color:var(--teal);color:#fff}}
footer{{margin-top:48px;background:#1E3A5F;color:#CBD5E1}}footer .wrap{{padding-block:28px;font-size:12px;line-height:1.6}}footer a{{color:#fff}}
@media(max-width:700px){{h1{{font-size:32px}}.hero{{height:300px}}.stats{{grid-template-columns:repeat(2,minmax(0,1fr))}}thead{{display:none}}table,tbody,tr,td{{display:block}}tr{{padding:10px 14px;border-bottom:1px solid var(--line)}}tr:last-child{{border-bottom:0}}td{{border:0;padding:2px 0;white-space:normal}}td[data-l]{{display:flex;align-items:baseline;gap:6px}}td[data-l]::before{{content:attr(data-l);color:var(--mute);font-size:13px;flex:0 0 72px}}td[data-l] br{{display:none}}td[data-l] span{{margin-left:6px}}td:first-child{{font-weight:600}}td:first-child br{{display:none}}td:first-child span{{margin-left:6px;font-weight:400}}.pcs{{grid-template-columns:minmax(0,1fr)}}}}
</style>
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="./"><b>Bryan Eduard</b><span>Sales Consultant · MFR Realty Corp.</span></a>
  <nav><a href="./">All projects</a><a class="cta" href="{MSG}" target="_blank" rel="noopener">Message me</a></nav>
</div></header>
<section class="hero" aria-label="Drone view of Claremont, Mabalacat">
  <img src="media/claremont-ph5/hero-wide.jpg" alt="Drone view of Filinvest residential lots in Pampanga">
  <div class="cap"><div class="wrap">
    <p class="crumb"><a href="./">All projects</a> › Affordable lots in Pampanga</p>
    <h1>Affordable Lots in Pampanga</h1>
    <p class="sub">Filinvest subdivision lots in Bacolor and Mabalacat (near Clark). Updated prices, promos and monthly payments.</p>
  </div></div>
</section>
<main class="wrap">
  <div class="stats">
    <div class="stat"><b>{mil(xcash_lo) if xcash_lo else mil(tcp_lo)}</b><span>{"lowest cash price (promo)" if xcash_lo else "lowest TCP"}</span></div>
    <div class="stat"><b>{peso(xb15_lo or bank_lo)}/mo</b><span>lowest bank estimate</span></div>
    <div class="stat"><b>{k(sqm_lo)}–{k(sqm_hi)}</b><span>per sqm (TCP)</span></div>
    <div class="stat"><b>{total} lots</b><span>available in 2 projects</span></div>
  </div>
  {f'<p class="badge"><b>Exclusive promo until {esc(until)}.</b> Discounted cash and bank prices below are from my promo computation and may not appear on the official price list.</p>' if xcash_lo else ''}

  <h2>Two Filinvest lot projects in Pampanga</h2>
  <div class="pcs">{''.join(cards)}</div>

  <h2>Lowest-priced lots in each project</h2>
  <div class="tw"><table>
    <thead><tr><th>Project</th><th>Lot</th><th>TCP</th><th>Cash price</th><th>Bank est.</th></tr></thead>
    <tbody>{''.join(trs)}</tbody>
  </table></div>
  <p class="note">TCP includes miscellaneous fees and VAT. Crossed-out price: official spot cash; bold: exclusive promo cash, net of the {peso(rf)} reservation fee. Bank estimate: 87.5% loan at 6.75% over 15 years, subject to bank approval. Price lists as of {esc(asof)}. Units sell fast, so message me to confirm availability.</p>

  <h2>Why lot prices in Pampanga vary so much</h2>
  <div class="card">
    <p>When you search for an affordable lot in Pampanga, you'll see prices from a few thousand pesos per square meter to over ₱30,000. The difference is mostly what comes with the land.</p>
    <p><b>Raw or farm land</b> is cheaper per sqm, but you usually buy a big area, and you may need to pay for land conversion, road access, water and power, fencing and title work before you can build.</p>
    <p><b>A developed subdivision lot</b> costs more per sqm, but the price covers paved roads, drainage, water and power lines, a guarded gate, amenities and a title processed by the developer. You can also pay in installments or through a bank, which is hard to do with raw land.</p>
    <p>So compare the total cost of getting to a house you can live in, not just the price per sqm.</p>
  </div>

  <h2>Frequently asked questions</h2>
  {faq_html}

  <h2>Ask about a lot</h2>
  <p style="margin:0 0 12px">Tell me your budget and preferred location, and I'll send you the lots that fit, with a sample computation.</p>
  <div class="contact">
    <a class="solid" href="{MSG}" target="_blank" rel="noopener">Message me on Messenger</a>
    <a href="tel:{esc(ag.get('phoneE164',''))}">Call {esc(ag.get('phone',''))}</a>
    <a href="mailto:{esc(ag.get('email',''))}">{esc(ag.get('email',''))}</a>
  </div>
</main>
<footer><div class="wrap">
  <p style="margin:0 0 8px"><a href="./">← All projects</a> · <a href="hampton-orchards.html">Hampton Orchards</a> · <a href="claremont-phase-5.html">Claremont Phase 5</a> · <a href="about.html">About Bryan</a></p>
  <p style="margin:0">Bryan Eduard Fausto, Sales Consultant. Supervising broker: {esc(BROKER)}, PRC License No. {esc(PRC)}. Prices and availability are subject to change without notice. All payments are made to Filinvest Land, Inc's official payment channels.</p>
</div></footer>
</body>
</html>
'''
open(os.path.join(SITE, FILE), 'w', encoding='utf-8').write(page)
print(FILE, len(page), 'bytes;', total, 'lots;', title)
