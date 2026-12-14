#!/usr/bin/env python3
"""Build guides.html: the hub page that lists every buyer guide (the footer's
"All buyer guides" link). Lists guide_common.GUIDES, so a new guide shows up here
once it is added there.

Run from the site root:  python3 tools/make_guides_hub.py  (seo.py runs it after every sync.)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_common import BASE, GUIDES, esc, page

FILE = 'guides.html'
ABOUT = {
    'affordable-lots-pampanga.html': 'Filinvest lots for sale in Bacolor and Mabalacat, Pampanga: prices, lot sizes and payment terms.',
    'affordable-house-and-lot-pampanga.html': 'Ready-made Filinvest homes near Clark: house models, prices and how bank financing works.',
    'affordable-condo-makati.html': 'Ready-for-occupancy Filinvest condo units in Makati: unit types, prices and payment options.',
    'real-estate-investment-pampanga-makati.html': 'Comparing lots, house and lot, and condos as an investment, for OFWs, investors and first-time buyers.',
}

title = 'Buyer Guides: Lots, House and Lot, and Condos in Pampanga and Makati | Bryan Eduard Fausto'
desc = ('Plain-language buyer guides for Filinvest lots and house and lot in Pampanga and condos in Makati: '
        'prices, payment terms and what to check before you reserve.')
cards = ''.join(f'<div class="pc"><h3><a href="{f}">{esc(t)}</a></h3><p class="loc">{esc(ABOUT.get(f, ""))}</p>'
                f'<p class="more"><a href="{f}">Read the guide →</a></p></div>' for f, t in GUIDES)
body = f'''  <h2>All buyer guides</h2>
  <div class="pcs">{cards}</div>'''
ld_graph = [{"@type": "ItemList", "name": "Buyer guides", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "url": BASE + f, "name": t} for i, (f, t) in enumerate(GUIDES)]}]

page(FILE, title, desc, 'media/og-home.jpg', ld_graph, 'Buyer guides',
     'Buyer Guides',
     'Lots, house and lot, and condos in Pampanga and Makati, explained in plain language.',
     'media/claremont-ph5/hero-wide.jpg', 'Drone view of a Filinvest subdivision in Pampanga',
     'Drone view of Claremont, Mabalacat', body,
     'Not sure where to start?', "Tell me your budget and how you plan to pay, and I'll suggest units to look at.",
     [(f, t) for f, t in GUIDES])
