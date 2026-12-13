#!/usr/bin/env python3
"""Build affordable-condo-makati.html: landing page for the search
"affordable condo in Makati" (also "condo for sale Makati", "RFO condo Makati",
"1BR condo Makati", "murang condo sa Makati").

Run from the site root:  python3 tools/make_condo_makati.py
(seo.py runs it after every sync, so prices follow data/100west/units.json.)
Rules: no competitor project names; Bryan is a Sales Consultant under MFR Realty Corp.;
payments only to Filinvest. There is no Excel promo computation for 100 West, so the
page shows the same figures as 100west.html: official TCP plus the Filinvest price
list's own cash price and bank estimate, labelled as such. No rental-yield claims.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_common import J, esc, peso, mil, k, page, faq_html, faq_ld

FILE = 'affordable-condo-makati.html'
PFILE = '100west.html'
U = J('data/100west/units.json'); S = J('data/100west/site.json'); pr = S['project']
u = U['units']; n = len(u); rf = U.get('reservationFee', 23000); asof = U.get('priceListAsOfText', '')
one = [x for x in u if x['type'] == '1BR']; two = [x for x in u if x['type'] == '2BR']
tcp_lo = min(x['tcp'] for x in u); tcp_hi = max(x['tcp'] for x in u)
cash_lo = min(x['cash'] for x in u)
bank_lo = min((x['bank'] for x in u if x.get('bank')), default=None)
dp_lo = min((x['dp'] for x in u if x.get('dp')), default=None)
sqm = [x['tcp'] / x['area'] for x in u]
cheap = min(u, key=lambda x: x['tcp'])
import datetime
_e = max((p['end'] for p in U.get('promos', [])), default='')
promo_end = (lambda d: d.strftime('%b ') + str(d.day) + d.strftime(', %Y'))(datetime.date.fromisoformat(_e)) if _e else ''
promos = {p['name']: p['text'] for p in U.get('promos', [])}
park_lo = min((p['from'] for p in U.get('parking', [])), default=None)
vic = dict(pr.get('vicinity', []))
picks = [p for p in ['Makati Medical Center', 'DLSU in RCBC', 'Ateneo in Salcedo Village', 'Greenbelt', 'SLEX', 'EDSA', 'NAIA'] if p in vic]
near = ', '.join(f'{vic[p]} to {p}' for p in picks)
sizes = pr.get('unitSizes', {})
legal = pr.get('legal', '')

def ordn(i): return f'{i}' + ('th' if 10 <= i % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(i % 10, 'th'))

def tag(x):
    t = x.get('tags') or []
    return {'high': 'High floor', 'parking': 'With parking', '2br': '2 bedrooms'}.get(t[0], '') if t else ''

best = sorted(one, key=lambda x: x['tcp'])[:8]
trs = ''.join(
    f'<tr><td>Unit {esc(x["u"])}<br><span>{x["type"]} · {x["area"]:g} sqm · {x["floor"]}F{(" · " + tag(x)) if tag(x) else ""}</span></td>'
    f'<td data-l="TCP">{peso(x["tcp"])}<br><span>{k(x["tcp"]/x["area"])}/sqm</span></td>'
    f'<td data-l="Cash">{peso(x["cash"])}</td>'
    f'<td data-l="DP">{(peso(x["dp"]) + "/mo") if x.get("dp") else "Ask me"}</td>'
    f'<td data-l="Bank est.">{(peso(x["bank"]) + "/mo") if x.get("bank") else "Ask me"}</td></tr>' for x in best)
two_line = (f'{len(two)} two-bedroom units ({min(x["area"] for x in two):g}–{max(x["area"] for x in two):g} sqm) from {mil(min(x["tcp"] for x in two))} TCP, on regular terms.' if two else '')

faq = [
    ('How much is an affordable condo in Makati?',
     f'At 100 West Makati, one-bedroom units start at {mil(tcp_lo)} total contract price (TCP) for {cheap["area"]:g} sqm, about {k(min(sqm))}–{k(max(sqm))} per sqm across available units. '
     f'The spot cash price on the Filinvest price list starts at {mil(cash_lo)}.'),
    ('What is the cheapest 100 West unit right now?',
     f'Unit {cheap["u"]}, {cheap["type"]}, {cheap["area"]:g} sqm on the {ordn(cheap["floor"])} floor: TCP {peso(cheap["tcp"])}, spot cash {peso(cheap["cash"])}. '
     f'Prices are from the Filinvest price list as of {asof} and change when units are sold.'),
    ('How much is the monthly payment?',
     (f'Down payment starts at {peso(dp_lo)} a month, and the bank estimate on the Filinvest price list starts at about {peso(bank_lo)} a month over 20 years. '
      'Final rates depend on the bank on approval.') if bank_lo else 'Message me for a computation; final rates depend on the bank on approval.'),
    ('Is 100 West ready for occupancy?', f'Yes. It is a completed, ready-for-occupancy (RFO) tower, so you can move in or rent it out after turnover. {legal}.'),
    ('Where is 100 West?', f'{pr["location"]}. Travel times from the developer vicinity map: {near}.'),
    ('How much is the reservation fee?', f'{peso(rf)} per unit. It is deducted from your price.'),
    ('Is parking available?', f'Yes, parking slots are sold separately, from {mil(park_lo)}.' if park_lo else 'Message me for parking availability.'),
    ('Magkano ang condo sa Makati?',
     f'Sa 100 West Makati, nagsisimula sa {mil(tcp_lo)} TCP ang 1-bedroom ({cheap["area"]:g} sqm), o {mil(cash_lo)} kung spot cash. '
     + (f'Kung bank financing, mga {peso(bank_lo)} kada buwan. ' if bank_lo else '') + f'Reservation fee: {peso(rf)}.'),
    ('Ready for occupancy na ba?', 'Oo, RFO na ang 100 West. Puwede nang tirhan o paupahan pagkatapos ng turnover.'),
    ('Is a condo in Makati a good investment?',
     'It can be, if you can hold it and cover the monthly payments and association dues. A ready-for-occupancy unit near Makati CBD offices, schools and hospitals can be used or leased right after turnover. '
     "No one can guarantee future prices or rents. I don't quote rental income figures; ask me and I'll walk you through what to check."),
    ('Who do I pay?',
     "Only Filinvest Land, Inc., through its official payment channels and official receipts. Agents and brokers can't accept payments."),
]

title = f'Affordable Condo in Makati for Investment, RFO 1BR from {mil(tcp_lo)}'
desc = (f'{n} ready-for-occupancy Filinvest condo units for sale at 100 West Makati, Gil Puyat Ave. cor. Washington St. '
        f'1BR {sizes.get("1BR","")} and 2BR {sizes.get("2BR","")}. TCP from {mil(tcp_lo)}, spot cash from {mil(cash_lo)}'
        + (f', bank est. from {peso(bank_lo)}/mo' if bank_lo else '') + '. Near Makati CBD, schools and hospitals. For homebuyers and investors.')

ld_graph = [
    {"@type": "Product", "name": "100 West Makati condo units, Makati City", "url": "https://bryanfaustorealty.github.io/" + PFILE,
     "brand": {"@type": "Brand", "name": "Aspire by Filinvest"}, "image": "https://bryanfaustorealty.github.io/media/og-100west.jpg",
     "description": pr.get('tower', ''),
     "offers": {"@type": "AggregateOffer", "priceCurrency": "PHP", "lowPrice": tcp_lo, "highPrice": tcp_hi, "offerCount": n,
                "availability": "https://schema.org/InStock", "seller": {"@id": "https://bryanfaustorealty.github.io/#agent"}}},
    faq_ld(faq)]

promo_badge = (f'<p class="badge"><b>Filinvest promos on 1-bedroom units until {esc(promo_end)}:</b> '
               + esc('; '.join(promos.values())) + '. Two-bedroom units are on regular terms.</p>') if promos else ''

body = f'''  <div class="stats">
    <div class="stat"><b>{mil(tcp_lo)}</b><span>lowest TCP (1BR)</span></div>
    <div class="stat"><b>{peso(bank_lo) + "/mo" if bank_lo else "Ask me"}</b><span>lowest bank estimate</span></div>
    <div class="stat"><b>RFO</b><span>ready for occupancy</span></div>
    <div class="stat"><b>{n} units</b><span>available now</span></div>
  </div>
  {promo_badge}

  <h2>100 West Makati at a glance</h2>
  <div class="pcs"><article class="pc"><h3><a href="{PFILE}">100 West Makati</a></h3>
<p class="loc">{esc(pr["location"])} · Aspire by Filinvest</p>
<ul>
<li><b>{len(one)} one-bedroom units</b>, {min(x["area"] for x in one):g}–{max(x["area"] for x in one):g} sqm</li>
{f"<li>{esc(two_line)}</li>" if two_line else ""}
<li>TCP {mil(tcp_lo)}–{mil(tcp_hi)} · {k(min(sqm))}–{k(max(sqm))} per sqm</li>
<li>{esc(pr.get("tower",""))}</li>
</ul>
<p class="more"><a href="{PFILE}">See all {n} units, floor plans and drone video →</a></p></article>
<article class="pc"><h3>Why buyers pick it</h3>
<ul>
<li>Ready for occupancy: no waiting for construction</li>
<li>On Gil Puyat Ave., minutes from Makati CBD offices</li>
<li>Shops and offices in the same tower</li>
<li>Near schools and hospitals: {esc(", ".join(p for p in picks[:3]))}</li>
</ul></article></div>

  <h2>Lowest-priced condo units</h2>
  <div class="tw"><table>
    <thead><tr><th>Unit</th><th>TCP</th><th>Spot cash</th><th>DP</th><th>Bank est.</th></tr></thead>
    <tbody>{trs}</tbody>
  </table></div>
  <p class="note">TCP includes miscellaneous fees and VAT. Spot cash, down payment and bank estimate (20 years) are from the Filinvest price list as of {esc(asof)}, subject to bank approval. Reservation fee {peso(rf)}. Units sell fast, so message me to confirm availability.</p>

  <h2>Condo near Makati CBD</h2>
  <div class="card">
    <p><b><a href="{PFILE}">100 West Makati</a>:</b> {esc(near)}.</p>
  </div>

  <h2>What "affordable" means for a Makati condo</h2>
  <div class="card">
    <p>Makati prices are higher than in the provinces, so compare units by <b>price per sqm</b> and by <b>when you can use the unit</b>, not just the headline price.</p>
    <p><b>Pre-selling</b> condos can look cheaper, but you wait years before you can move in or earn rent. <b>Ready-for-occupancy</b> units like 100 West can be used right after turnover.</p>
    <p>Also count parking (sold separately{f", from {mil(park_lo)}" if park_lo else ""}) and monthly dues in your budget.</p>
  </div>

  <h2>For OFWs, investors and first-time buyers</h2>
  <div class="card">
    <p>If you're abroad, message me and I'll send the available units, floor plans, video and a computation, and explain the reservation steps. Every payment goes straight to Filinvest Land, Inc. through its official channels, with official receipts.</p>
    <p>Comparing options? See <a href="real-estate-investment-pampanga-makati.html">real estate investment in Pampanga and Makati</a>.</p>
    <p>Prefer a home with land? See <a href="affordable-house-and-lot-pampanga.html">affordable house and lot in Pampanga</a> or <a href="affordable-lots-pampanga.html">affordable lots in Pampanga</a>.</p>
  </div>

  <h2>Frequently asked questions</h2>
  {faq_html(faq)}'''

page(FILE, title, desc, 'media/og-100west.jpg', ld_graph, 'Affordable condo in Makati',
     'Affordable Condo in Makati',
     'Ready-for-occupancy Filinvest units at 100 West, Gil Puyat Ave. Updated prices, promos and monthly payments.',
     'media/100west/hero-wide.jpg', 'Drone view of 100 West Makati condominium tower, Gil Puyat Ave.',
     'Drone view of 100 West Makati', body,
     'Ask about a condo unit', "Tell me your budget and whether you'll live in it or rent it out, and I'll send you the units that fit, with a sample computation.",
     [(PFILE, '100 West Makati'), ('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga')])
