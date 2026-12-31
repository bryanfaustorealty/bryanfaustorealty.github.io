#!/usr/bin/env python3
"""Build real-estate-investment-pampanga-makati.html: landing page for investment
searches ("real estate investment Pampanga", "lot investment Pampanga", "condo
investment Makati", "property investment near Clark", "investment property Philippines").

Run from the site root:  python3 tools/make_investment.py  (seo.py runs it after every sync.)
Covers every project Bryan handles. Rules: no competitor names; no promised returns,
rental yields or appreciation figures (none are in the data); promo prices only from
Bryan's Excel ("xp"), official TCP crossed out; 100 West has no Excel, so it shows the
official TCP only; payments only to Filinvest.
"""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_common import J, esc, peso, mil, k, TODAY, page, faq_html, faq_ld

FILE = 'real-estate-investment-pampanga-makati.html'

def on(L):
    x = L.get('exclusive'); return bool(x and (not x.get('until') or TODAY <= datetime.date.fromisoformat(x['until'])))

P = []
for key, file, name, kind, town, sitef, lotsf, lk, brand in [
    ('hampton', 'hampton-orchards.html', 'Hampton Orchards Phase 2', 'Lot only', 'Bacolor, Pampanga', 'data/site.json', 'data/lots.json', 'lots', 'Aspire by Filinvest'),
    ('ph5', 'claremont-phase-5.html', 'Claremont Phase 5', 'Lot only', 'Mabalacat City, Pampanga (near Clark)', 'data/claremont-ph5/site.json', 'data/claremont-ph5/lots.json', 'lots', 'Futura by Filinvest'),
    ('ph4', 'claremont-phase-4.html', 'Claremont Phase 4', 'House and lot', 'Mabalacat City, Pampanga (near Clark)', 'data/claremont-ph4/site.json', 'data/claremont-ph4/lots.json', 'lots', 'Futura by Filinvest'),
    ('100w', '100west.html', '100 West Makati', 'Condo (RFO)', 'Gil Puyat Ave., Makati City', 'data/100west/site.json', 'data/100west/units.json', 'units', 'Aspire by Filinvest')]:
    L = J(lotsf); S = J(sitef); u = L[lk]; o = on(L)
    promo = None; plabel = ''
    xs = [x['xp'] for x in u if o and x.get('xp')]
    if xs and any('cash' in x for x in xs): promo = min(x['cash'] for x in xs if 'cash' in x); plabel = 'promo cash'
    elif xs: promo = min(x['btcp'] for x in xs); plabel = 'bank promo'
    P.append(dict(key=key, file=file, name=name, kind=kind, town=town, brand=brand, n=len(u),
                  tcp=min(x['tcp'] for x in u), promo=promo, plabel=plabel,
                  until=f" until {L['exclusive']['untilText']}" if o and L['exclusive'].get('untilText') else '', rf=L.get('reservationFee', 20000), pr=S['project']))
Pd = {p['key']: p for p in P}
HMAX = max(x['area'] for x in J('data/lots.json')['lots'])
total = sum(p['n'] for p in P)
entry = min(P, key=lambda p: p['promo'] or p['tcp'])

def price_cell(p):
    return (f'<s>{peso(p["tcp"])}</s> <b>{peso(p["promo"])}</b><br><span>{p["plabel"]}{esc(p["until"])}</span>'
            if p['promo'] else f'{peso(p["tcp"])}<br><span>official TCP</span>')

GOAL = {
    'hampton': f'Upgraders and land banking: big lots (typical 156 sqm, up to {HMAX:g}) in a low-density community',
    'ph5': 'Lowest entry price: smaller lots near Clark, cash or bank terms',
    'ph4': 'Own or rent out a finished 3-bedroom home near Clark',
    '100w': 'Ready-for-occupancy unit you can use or lease right after turnover, in Makati',
}
trs = ''.join(
    f'<tr><td><a href="{p["file"]}">{esc(p["name"])}</a><br><span>{esc(p["town"])}</span></td>'
    f'<td data-l="Type">{esc(p["kind"])}<br><span>{p["n"]} available</span></td>'
    f'<td data-l="From">{price_cell(p)}</td>'
    f'<td data-l="Suits" style="white-space:normal;min-width:220px">{esc(GOAL[p["key"]])}</td></tr>' for p in P)

h, c5, c4, w = Pd['hampton'], Pd['ph5'], Pd['ph4'], Pd['100w']
faq = [
    ('Is buying a lot in Pampanga a good investment?',
     'It can be, if you plan to hold it for several years and can afford the payments. Lots in developed subdivisions near Clark are easier to resell or build on '
     'than raw land, because roads, utilities and titles are already handled by the developer. No one can guarantee future prices, so buy within your budget.'),
    ('What is the cheapest way to start investing in real estate here?',
     f'{entry["name"]}: from {peso(entry["promo"] or entry["tcp"])}'
     + (f' ({entry["plabel"]}{entry["until"]})' if entry['promo'] else '')
     + f', with a reservation fee of {peso(entry["rf"])}. Bank financing spreads the rest over up to 15 years.'),
    ('Lot, house and lot, or condo: which is better for investment?',
     'A lot costs less and has no building to maintain, but earns nothing until you build or sell. A house and lot can be lived in or rented out after turnover. '
     'A ready-for-occupancy condo in Makati can be used or leased right away but has monthly association dues. Pick based on your budget, timeline and whether you want rental income.'),
    ('Can I rent out the unit?',
     f'Yes. A Claremont Phase 4 house can be leased after turnover, and 100 West Makati is already ready for occupancy. I don\'t quote rental income figures; ask me and I\'ll walk you through what to check.'),
    ('Can OFWs invest?', 'Yes. You can reserve and pay from abroad. I send the units, videos and computation online, and every payment goes straight to Filinvest Land, Inc.'),
    ('Why invest near Clark?',
     'Both Pampanga projects are within reach of Clark, New Clark International Airport and the PNR Clark station and terminal hub, now under construction at SM Clark.'),
    ('Magandang investment ba ang lupa sa Pampanga?',
     'Puwede, kung kaya mong hawakan nang ilang taon at pasok sa budget ang hulog. Mas madaling ibenta o tayuan ang lote sa developed subdivision kaysa raw land. Walang makakapag-garantiya ng presyo sa hinaharap.'),
    ('Is this an exclusive subdivision?', 'Yes. Hampton Orchards and Claremont are gated Filinvest subdivisions with a guarded entrance, a clubhouse and adult and kiddie pools, which makes them among the exclusive subdivisions in Pampanga in this price range.'),
    ('Who do I pay?', "Only Filinvest Land, Inc., through its official payment channels and official receipts. Agents and brokers can't accept payments."),
]

title = 'Real Estate Investment in Pampanga and Makati: Lots, House and Lot, Condo'
desc = (f'{total} Filinvest properties for investors: lots in Bacolor and Mabalacat near Clark, house and lot in Mabalacat, and RFO condos in Makati. Big lots in a low-density community for upgraders. '
        f'Investment from {mil(entry["promo"] or entry["tcp"])}, with cash and bank terms. For OFWs, first-time investors and land banking.')

ld_graph = [{"@type": "ItemList", "name": "Filinvest investment properties in Pampanga and Makati", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "url": "https://bryanfaustorealty.github.io/" + p['file'], "name": f'{p["name"]} ({p["kind"]})'} for i, p in enumerate(P)]},
    faq_ld(faq)]

body = f'''  <div class="stats">
    <div class="stat"><b>{mil(entry["promo"] or entry["tcp"])}</b><span>lowest entry price</span></div>
    <div class="stat"><b>4 projects</b><span>lots, house and lot, condo</span></div>
    <div class="stat"><b>{total} units</b><span>available now</span></div>
    <div class="stat"><b>Near Clark + Makati</b><span>two markets</span></div>
  </div>

  <h2>Investment properties I handle</h2>
  <div class="tw"><table>
    <thead><tr><th>Project</th><th>Type</th><th>Price from</th><th>Suits this goal</th></tr></thead>
    <tbody>{trs}</tbody>
  </table></div>
  <p class="note">Crossed-out price: official TCP (includes miscellaneous fees and VAT); bold: exclusive promo price from my promo computation, which may not appear on the official price list. Prices change when units are sold, so message me to confirm.</p>

  <h2>Lot investment in Pampanga</h2>
  <div class="card">
    <p><b><a href="hampton-orchards.html">Hampton Orchards Phase 2</a></b> (Bacolor) and <b><a href="claremont-phase-5.html">Claremont Phase 5</a></b> (Mabalacat, near Clark) are lot-only, exclusive gated Filinvest subdivisions, each with a guarded entrance, clubhouse and pools. A lot has no building to maintain, and you can build when you're ready or hold it as land.</p>
    <p><b>Upgrading to a bigger property?</b> Hampton Orchards is the low-density choice, with bigger lots and fewer homes per hectare.</p>
    <p>See prices and payment terms in <a href="affordable-lots-pampanga.html">affordable lots in Pampanga</a>.</p>
  </div>

  <h2>House and lot investment near Clark</h2>
  <div class="card">
    <p><b><a href="claremont-phase-4.html">Claremont Phase 4</a></b> has 2-storey, 3-bedroom Opal homes in Mabalacat City. You can live in it or lease it out after turnover.{f" Current units are Non-RFO, and the exclusive bank promo gives 20% off{esc(c4['until'])}." if c4['promo'] else ""}</p>
    <p>See prices and payments in <a href="affordable-house-and-lot-pampanga.html">affordable house and lot in Pampanga</a>.</p>
  </div>

  <h2>Condo investment in Makati</h2>
  <div class="card">
    <p><b><a href="100west.html">100 West Makati</a></b> is a completed, ready-for-occupancy tower on Gil Puyat Ave., minutes from Makati CBD offices, schools and hospitals. You can use or lease the unit right after turnover.</p>
    <p>See units and prices in <a href="affordable-condo-makati.html">affordable condo in Makati</a>.</p>
  </div>

  <h2>Before you invest: what to check</h2>
  <div class="card">
    <ul>
      <li><b>Hold period:</b> real estate works best when you can hold it for years. Selling quickly can cost you fees and a lower price.</li>
      <li><b>Cash flow:</b> make sure the down payment and bank amortization fit your monthly income, with room to spare.</li>
      <li><b>Running costs:</b> real property tax, and association dues for condos and subdivisions.</li>
      <li><b>No guaranteed returns:</b> future prices and rents aren't promised by anyone. Be careful with anyone who does.</li>
      <li><b>Pay only Filinvest:</b> all payments go to Filinvest Land, Inc.'s official channels, with official receipts.</li>
    </ul>
  </div>

  <h2>For OFWs and first-time investors</h2>
  <div class="card">
    <p>Tell me your budget, your goal (land banking, a home to rent out, or a condo to use or lease) and how you plan to pay. I'll send the units that fit, with videos and a sample computation, and explain the reservation steps.</p>
  </div>

  <h2>Frequently asked questions</h2>
  {faq_html(faq)}'''

page(FILE, title, desc, 'media/og-home.jpg', ld_graph, 'Real estate investment in Pampanga and Makati',
     'Real Estate Investment in Pampanga and Makati',
     'Filinvest lots, house and lot, and condos for investors, OFWs and first-time buyers. Updated prices and terms.',
     'media/claremont-ph5/hero-wide.jpg', 'Drone view of Filinvest investment properties in Pampanga',
     'Drone view of Claremont, Mabalacat', body,
     'Ask about investing', "Tell me your budget and investment goal, and I'll send you the units that fit, with a sample computation.",
     [('affordable-lots-pampanga.html', 'Affordable lots in Pampanga'), ('affordable-house-and-lot-pampanga.html', 'Affordable house and lot in Pampanga'), ('affordable-condo-makati.html', 'Affordable condo in Makati')])
