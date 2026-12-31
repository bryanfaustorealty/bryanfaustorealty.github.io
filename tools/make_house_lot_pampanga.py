#!/usr/bin/env python3
"""Build affordable-house-and-lot-pampanga.html: landing page for the search
"affordable house and lot in Pampanga" (also "house and lot for sale Pampanga",
"house and lot near Clark", "murang bahay at lupa Pampanga").

Run from the site root:  python3 tools/make_house_lot_pampanga.py
(seo.py runs it after every sync, so prices follow data/claremont-ph4/lots.json.)
Rules: no competitor project names; Bryan is a Sales Consultant under MFR Realty Corp.;
promo price shown with the official TCP crossed out; payments only to Filinvest.
Prices: official TCP from the price list; promo figures (btcp, spot, dp, b15) only
from Bryan's Excel promo computation (lots.json "xp"), never the price list's own
promo terms. Non-RFO units are labelled, with their advantages.
"""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_common import J, esc, peso, mil, k, TODAY, page

FILE = 'affordable-house-and-lot-pampanga.html'
PFILE = 'claremont-phase-4.html'
L = J('data/claremont-ph4/lots.json'); S = J('data/claremont-ph4/site.json'); pr = S['project']
u = L['lots']; n = len(u); rf = L.get('reservationFee', 20000); asof = L.get('priceListAsOfText', '')
ex = L.get('exclusive'); on = bool(ex and (not ex.get('until') or TODAY <= datetime.date.fromisoformat(ex['until'])))
X = [x for x in u if on and x.get('xp')]
tcp_lo = min(x['tcp'] for x in u); tcp_hi = max(x['tcp'] for x in u)
btcp_lo = min((x['xp']['btcp'] for x in X), default=None)
b15_lo = min((x['xp']['b15'] for x in X), default=None)
dp_lo = min((x['xp']['dp'] for x in X), default=None)
spot_lo = min((x['xp']['spot'] for x in X), default=None)
save_hi = max((x['xp']['save'] for x in X), default=None)
until = f" until {ex['untilText']}" if on and ex.get('untilText') else ''
hanggang = until.replace('until', 'hanggang')
area = f"{min(x['area'] for x in u):g}"
model = pr.get('houseModel', 'Opal Single Attached')
line = pr.get('houseLine', '')  # "Opal Single Attached · Modern Asian · 2 storeys, 3 bedrooms, 2 T&B · 54 sqm floor area"
floor = f"{u[0].get('floor', 54):g}"
vic = dict(pr.get('vicinity', []))
picks = [n_ for n_ in ['SM Clark', 'New Clark International Airport', 'Robinsons Angeles', 'Don Bosco Academy', 'Mabalacat City Hall'] if n_ in vic]
near = ', '.join(f'{vic[p]} to {p}' for p in picks)
rfo = ex.get('rfoText', 'Non-RFO · not yet ready for occupancy') if on else ''
plus = ex.get('rfoPlus', []) if on else []

def tag(x):
    t = x.get('tags') or []
    return {'corner': 'Corner', 'edge': 'Edge', 'park': 'Near park', 'quiet': 'Inner, quiet'}.get(t[0], '') if t else ''

def eff(x): return x['xp']['btcp'] if on and x.get('xp') else x['tcp']
best = sorted(u, key=eff)[:8]
trs = []
for x in best:
    xp = x.get('xp') if on else None
    price = f'<s>{peso(x["tcp"])}</s> <b>{peso(xp["btcp"])}</b>' if xp else f'{peso(x["tcp"])}'
    trs.append(f'<tr><td>Blk {x["b"]} Lot {x["l"]}<br><span>{x["area"]:g} sqm lot{(" · " + tag(x)) if tag(x) else ""}</span></td>'
               f'<td data-l="Price">{price}</td>'
               f'<td data-l="Spot">{peso(xp["spot"]) if xp else "Ask me"}</td>'
               f'<td data-l="5% DP">{(peso(xp["dp"]) + "/mo") if xp else "Ask me"}</td>'
               f'<td data-l="Bank est.">{(peso(xp["b15"]) + "/mo") if xp else "Ask me"}</td></tr>')
cheap = min(u, key=eff)

faq = [
    ('How much is an affordable house and lot in Pampanga?',
     f'At Claremont Phase 4 in Mabalacat City, near Clark, a 2-storey {model} house on an {area} sqm lot has a total contract price (TCP) of {mil(tcp_lo)}–{mil(tcp_hi)}, '
     'including miscellaneous fees and VAT.'
     + (f' With the exclusive bank promo{until}, prices start at {mil(btcp_lo)} (20% off).' if btcp_lo else '')),
    ('What is the cheapest Filinvest house and lot in Pampanga right now?',
     f'Claremont Phase 4, Block {cheap["b"]} Lot {cheap["l"]}: TCP {peso(cheap["tcp"])}'
     + (f', or {peso(cheap["xp"]["btcp"])} with the exclusive bank promo' if on and cheap.get('xp') else '')
     + f'. Prices are from the Filinvest price list as of {asof} and change when units are sold.'),
    ('How much is the monthly payment?',
     (f'With the exclusive bank promo, about {peso(b15_lo)} a month (85% bank loan at 6.75% over 15 years). '
      f'Before that, 5% of the price is spread over 12 months, from {peso(dp_lo)} a month. Final rates depend on the bank on approval.')
     if b15_lo else 'Message me for a computation; final rates depend on the bank on approval.'),
    ('What does the house look like?',
     f'{line}. It sits on an {area} sqm lot in Claremont Phase 4, a {pr.get("theme","Modern Asian")}-themed Futura by Filinvest community in Brgy. Sta. Maria, Mabalacat City.'),
    ('What does Non-RFO mean?',
     'Non-RFO means the house is not yet ready for occupancy. You reserve now and move in once Filinvest completes and turns over the unit. '
     + (' '.join(plus) + '.' if plus else '')),
    ('How much is the reservation fee?', f'{peso(rf)}. It is deducted from your price.'),
    ('Is this house and lot near Clark?', f'Yes. Claremont is in Mabalacat City: {near}. Distances are from the developer vicinity map.'),
    ('Magkano ang house and lot sa Pampanga?',
     f'Sa Claremont Phase 4 (Mabalacat, malapit sa Clark), nagsisimula sa {mil(tcp_lo)} TCP ang 2-storey, 3-bedroom na bahay at lupa'
     + (f', o {mil(btcp_lo)} gamit ang exclusive bank promo{hanggang}, mga {peso(b15_lo)} kada buwan sa bangko' if btcp_lo else '')
     + f'. Reservation fee: {peso(rf)}.'),
    ('Puwede bang hulugan ang bahay at lupa?',
     (f'Oo. Pagkatapos ng {peso(rf)} reservation, 10% sa loob ng 30 araw, tapos ang 5% hulugan sa loob ng 12 buwan simula {peso(dp_lo)} kada buwan, '
      f'at ang 85% sa bank loan na mga {peso(b15_lo)} kada buwan.') if b15_lo else f'Oo. Pagkatapos ng {peso(rf)} reservation, message me para sa computation.'),
    ('Is a house and lot in Pampanga a good investment?',
     'It can be, if you plan to live in it or rent it out and can hold it for several years. A finished home near Clark can be leased after turnover. '
     'No one can guarantee future prices or rents, so make sure the monthly payments fit your budget.'),
    ('Is Claremont an exclusive subdivision?',
     'Yes. Claremont is a gated Filinvest subdivision with a guarded entrance, a clubhouse and adult and kiddie pools, among the exclusive subdivisions in Pampanga in this price range.'),
    ('Who do I pay?',
     "Only Filinvest Land, Inc., through its official payment channels and official receipts. Agents and brokers can't accept payments."),
]

from guide_common import faq_html, faq_ld
HMAX = max(x['area'] for x in J('data/lots.json')['lots'])
title = (f'Affordable House and Lot in Pampanga Near Clark, from {peso(b15_lo)}/mo' if b15_lo
         else f'Affordable House and Lot in Pampanga Near Clark, from {mil(tcp_lo)}')
desc = (f'{n} Filinvest house and lot units for sale at Claremont Phase 4, Mabalacat City, Pampanga, near Clark. '
        f'2-storey {model}, 3 bedrooms, 2 T&B, {floor} sqm floor area on {area} sqm lots. TCP from {mil(tcp_lo)}'
        + (f'; exclusive bank promo from {mil(btcp_lo)}{until}, about {peso(b15_lo)}/mo' if btcp_lo else '') + '. Exclusive gated subdivision for families, OFWs and investors.')

ld_graph = [
    {"@type": "Product", "name": f"Claremont Phase 4 {model} house and lot, Mabalacat City, Pampanga", "url": "https://bryanfaustorealty.github.io/" + PFILE,
     "brand": {"@type": "Brand", "name": "Futura by Filinvest"}, "image": "https://bryanfaustorealty.github.io/media/og-claremont-ph4.jpg",
     "description": line,
     "offers": {"@type": "AggregateOffer", "priceCurrency": "PHP", "lowPrice": tcp_lo, "highPrice": tcp_hi, "offerCount": n,
                "availability": "https://schema.org/InStock", "seller": {"@id": "https://bryanfaustorealty.github.io/#agent"}}},
    faq_ld(faq)]

badge = (f'<p class="badge"><b>Exclusive bank promo{esc(until)}: 20% off.</b> {esc(rfo)}. Promo prices below are from my promo computation and may not appear on the official price list.</p>' if on else '')
plus_html = ''.join(f'<li>{esc(p)}</li>' for p in plus)
body = f'''  <div class="stats">
    <div class="stat"><b>{mil(btcp_lo) if btcp_lo else mil(tcp_lo)}</b><span>{"lowest price (bank promo)" if btcp_lo else "lowest TCP"}</span></div>
    <div class="stat"><b>{peso(b15_lo) + "/mo" if b15_lo else "Ask me"}</b><span>lowest bank estimate</span></div>
    <div class="stat"><b>3BR · 2 T&amp;B</b><span>{floor} sqm, 2 storeys</span></div>
    <div class="stat"><b>{n} units</b><span>available now</span></div>
  </div>
  {badge}

  <h2>The house: {esc(model)} at Claremont Phase 4</h2>
  <div class="pcs"><article class="pc"><h3><a href="{PFILE}">Claremont Phase 4</a></h3>
<p class="loc">{esc(pr["location"])} · Futura by Filinvest</p>
<ul>
<li><b>{esc(line)}</b></li>
<li>{area} sqm lot · {esc(pr.get("phaseArea",""))} phase, {esc(pr.get("phaseUnits",""))}</li>
<li>TCP {mil(tcp_lo)}–{mil(tcp_hi)}{f" · bank promo from {mil(btcp_lo)}" if btcp_lo else ""}</li>
<li>{esc(near)}</li>
</ul>
<p class="more"><a href="{PFILE}">See all {n} units, site plan and drone video →</a></p></article>
<article class="pc"><h3>What you get</h3>
<ul>
<li>A finished house and the land under it, in one purchase</li>
<li>One bank loan covers both house and lot</li>
<li>An exclusive gated Filinvest subdivision with clubhouse and pools, and the title processed by the developer</li>
<li>No separate construction to manage</li>
</ul></article></div>

  <h2>Lowest-priced house and lot units</h2>
  <div class="tw"><table>
    <thead><tr><th>Unit</th><th>Price</th><th>10% spot</th><th>5% over 12 mos</th><th>Bank est.</th></tr></thead>
    <tbody>{''.join(trs)}</tbody>
  </table></div>
  <p class="note">Crossed-out price: official TCP (includes miscellaneous fees and VAT); bold: exclusive bank promo price. Spot is net of the {peso(rf)} reservation fee. Bank estimate: 85% loan at 6.75% over 15 years, subject to bank approval. Price list as of {esc(asof)}. Units sell fast, so message me to confirm availability.</p>

  {f"""<h2>Non-RFO: why it can work in your favor</h2>
  <div class="card">
    <p>These units are <b>Non-RFO</b>, meaning not yet ready for occupancy. You reserve today and move in once Filinvest completes and turns over your home.</p>
    <ul>{plus_html}</ul>
  </div>""" if on else ""}

  <h2>House and lot near Clark</h2>
  <div class="card">
    <p><b><a href="{PFILE}">Claremont Phase 4</a>, Mabalacat City:</b> {esc(near)}.</p>
    <p>The PNR Clark station and terminal hub, now under construction, is at SM Clark.</p>
  </div>

  <h2>Hulugang bahay at lupa: how payments work</h2>
  <div class="card">
    <p>You don't need the full amount in cash. With the exclusive bank promo:</p>
    <ul>
      <li><b>Reservation:</b> {peso(rf)}, deducted from your price.</li>
      {f'<li><b>10% within 30 days:</b> from {peso(spot_lo)} after reservation.</li>' if spot_lo else ''}
      {f'<li><b>5% over 12 months:</b> from {peso(dp_lo)}/mo.</li>' if dp_lo else ''}
      {f'<li><b>85% by bank loan:</b> from about {peso(b15_lo)}/mo over 15 years.</li>' if b15_lo else ''}
    </ul>
    <p>Message me your target monthly budget and I'll send the units that fit, with a sample computation.</p>
  </div>

  <h2>Lot only or house and lot?</h2>
  <div class="card">
    <p><b>A lot</b> costs less upfront and lets you build on your own timeline and design, but you'll pay for and manage the construction separately.</p>
    <p><b>A house and lot</b> costs more upfront, but one loan covers everything and you move in after turnover, without managing a contractor.</p>
    <p>Upgrading and want more space? <a href="hampton-orchards.html">Hampton Orchards</a> has big lots (up to {HMAX:g} sqm) in a low-density community where you can build your own bigger home. If a lot fits your plans better, see <a href="affordable-lots-pampanga.html">affordable lots in Pampanga</a>.</p>
  </div>

  <h2>For OFWs, families abroad and investors</h2>
  <div class="card">
    <p>If you're abroad, message me and I'll send the available units, house photos, site plan, drone video and a computation, and explain the reservation steps. Every payment goes straight to Filinvest Land, Inc. through its official channels, with official receipts.</p>
    <p>Buying to invest? A house and lot can be lived in or leased out after turnover. Compare it with lots and condos in <a href="real-estate-investment-pampanga-makati.html">real estate investment in Pampanga and Makati</a>.</p>
  </div>

  <h2>Frequently asked questions</h2>
  {faq_html(faq)}'''

page(FILE, title, desc, 'media/og-claremont-ph4.jpg', ld_graph, 'Affordable house and lot in Pampanga',
     'Affordable House and Lot in Pampanga',
     f'Filinvest {model} homes in Mabalacat City, near Clark. Updated prices, promos and monthly payments.',
     'media/claremont-ph4/hero-wide.jpg', 'Drone view of Filinvest house and lot units at Claremont, Mabalacat, Pampanga',
     'Drone view of Claremont Phase 4 homes', body,
     'Ask about a house and lot', "Tell me your budget and how you plan to pay, and I'll send you the units that fit, with a sample computation.",
     [(PFILE, 'Claremont Phase 4'), ('affordable-lots-pampanga.html', 'Affordable lots in Pampanga')])
