#!/usr/bin/env python3
"""Draw the available lots on each site plan, for the Messenger bot.

Run from the site root:  python3 tools/make_pinned_plans.py
(seo.py runs it after every sync, so the pins follow the lots.json files.)
Writes media/.../site-plan-available.jpg next to each site-plan.jpg (all available lots, for the site),
plus the Messenger bot's sets in media/pins/ (the bot never sends the all-lots plan on its own):
  <key>-<a>-<b>.jpg  lots from a sqm up to b sqm, for every range of the available sizes up to MAX_SPAN wide
  <key>-options.jpg  5 options when the client has no size in mind: lowest, median, nearest the average, highest, plus one between
  index.json         which lots each image pins, so the bot lists exactly those
Pins use each lot's x/y (percent of the image), the same positions the project pages use.
If Pillow is missing it prints a warning and exits 0, so the sync never fails on it.
"""
import json, os, sys

SITE = '.'
PLANS = [  # (bot key, site plan image, lots file, output)
    ('hampton', 'media/site-plan.jpg', 'data/lots.json', 'media/site-plan-available.jpg'),
    ('claremont-ph4', 'media/claremont-ph4/site-plan.jpg', 'data/claremont-ph4/lots.json', 'media/claremont-ph4/site-plan-available.jpg'),
    ('claremont-ph5', 'media/claremont-ph5/site-plan.jpg', 'data/claremont-ph5/lots.json', 'media/claremont-ph5/site-plan-available.jpg'),
]
PINS = 'media/pins'
BOT_WIDTH = 2400  # full detail so the plan's own lot numbers stay sharp on a phone
MAX_SPAN = 40  # size ranges up to 40 sqm wide (e.g. 150 to 190); wider asks get the closest range  # bot images are smaller so Messenger loads them fast
GREEN, DARK = (22, 163, 74), (20, 83, 45)

try:
    from PIL import Image, ImageDraw, ImageFont, ImageEnhance
except ImportError:
    print('make_pinned_plans: Pillow not installed, skipped (pip install pillow)')
    sys.exit(0)


def font(size):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/Library/Fonts/Arial Bold.ttf',
              '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size=size)


def price(x):
    """(amount, label) the bot quotes: Excel spot cash first, then the other promo prices."""
    xp = x.get('xp') or {}
    for v, lab in ((xp.get('cash'), 'spot cash'), (x.get('cash'), 'spot cash'), (xp.get('btcp'), 'promo price'), (x.get('tcp'), 'TCP')):
        if v:
            return v, lab
    return None, ''


def render(plan, lots, out, width=None, sizes=False):
    im = Image.open(os.path.join(SITE, plan)).convert('RGB')
    # Soften the map a little so the pins stand out.
    im = ImageEnhance.Color(im).enhance(0.6)
    im = Image.blend(im, Image.new('RGB', im.size, 'white'), 0.25)
    W, H = im.size
    d = ImageDraw.Draw(im)
    s = W / 2400
    f = font(int(30 * s))
    pins = [(x['x'] / 100 * W, x['y'] / 100 * H, x) for x in lots if 'x' in x and 'y' in x]
    # Ring around each lot; the lot number and size stay readable inside it.
    # Narrow lots (e.g. 88 sqm rows) get a smaller ring so it doesn't spill onto the next lot.
    def ring(i):
        cx, cy, _ = pins[i]
        near = min([((cx - a) ** 2 + (cy - b) ** 2) ** 0.5 for j, (a, b, _) in enumerate(pins) if j != i] or [1e9])
        return max(14 * s, min(34 * s, near * 0.46))
    radii = [ring(i) for i in range(len(pins))]
    placed = []
    for (cx, cy, _), r in zip(pins, radii):
        placed.append((cx - r, cy - r, cx + r, cy + r))

    def hit(b):
        return any(not (b[2] < q[0] or b[0] > q[2] or b[3] < q[1] or b[1] > q[3]) for q in placed)

    px, py = 10 * s, 6 * s
    lw = max(2, int(3 * s))
    for (cx, cy, x), r in zip(pins, radii):
        label = f"B{x['b']} L{x['l']} · {x['area']} sqm" if sizes else f"B{x['b']} L{x['l']}"
        tw = d.textlength(label, font=f)
        bw, bh = tw + 2 * px, f.size + 2 * py
        g = r + 10 * s
        cands = [(cx - bw / 2, cy - g - bh), (cx - bw / 2, cy + g), (cx + g, cy - bh / 2), (cx - g - bw, cy - bh / 2)]
        # Crowded rows: walk outward in 16 directions until a free spot turns up.
        import math
        for k in range(1, 10):
            dist = g + k * bh * 0.9
            for a in range(16):
                t = a * math.pi / 8
                ox, oy = cx + math.cos(t) * dist, cy - math.sin(t) * dist
                cands.append((ox - bw / 2, oy - bh / 2))
        ok = lambda a, b: 0 <= a and a + bw <= W and 0 <= b and b + bh <= H and not hit((a - 3 * s, b - 3 * s, a + bw + 3 * s, b + bh + 3 * s))
        lx, ly = next(((a, b) for a, b in cands if ok(a, b)), cands[0])
        bx = (lx, ly, lx + bw, ly + bh)
        ex, ey = min(max(cx, bx[0]), bx[2]), min(max(cy, bx[1]), bx[3])
        dd = max(1, ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5)
        if dd > r:
            d.line([cx + (ex - cx) * r / dd, cy + (ey - cy) * r / dd, ex, ey], fill=DARK, width=lw)
        d.rounded_rectangle(bx, radius=10 * s, fill='white', outline=DARK, width=lw)
        d.text((lx + px, ly + py - 2 * s), label, font=f, fill=DARK)
        placed.append((bx[0] - 3 * s, bx[1] - 3 * s, bx[2] + 3 * s, bx[3] + 3 * s))
    # See-through green fill plus a solid ring, so the printed lot size is not covered.
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for (cx, cy, _), r in zip(pins, radii):
        od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (55,))
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))
    d = ImageDraw.Draw(im)
    for (cx, cy, _), r in zip(pins, radii):
        d.ellipse([cx - r - 2 * s, cy - r - 2 * s, cx + r + 2 * s, cy + r + 2 * s], outline='white', width=int(3 * s))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GREEN, width=max(3, int(min(6 * s, r / 4))))
    if sizes and placed:
        # Bot images: crop to the pinned lots so they show up large after Messenger shrinks the image.
        x0 = min(b[0] for b in placed); y0 = min(b[1] for b in placed)
        x1 = max(b[2] for b in placed); y1 = max(b[3] for b in placed)
        pad = 140 * s
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        for lo, hi, full, minspan in ((0, 2, W, 0.38 * W), (1, 3, H, 0.38 * H)):
            box = [x0, y0, x1, y1]
            if box[hi] - box[lo] < minspan:  # never zoom in so far the client loses the context
                c = (box[lo] + box[hi]) / 2
                box[lo], box[hi] = c - minspan / 2, c + minspan / 2
            if box[lo] < 0: box[hi] -= box[lo]; box[lo] = 0
            if box[hi] > full: box[lo] -= box[hi] - full; box[hi] = full
            box[lo] = max(0, box[lo])
            x0, y0, x1, y1 = box
        im = im.crop((int(x0), int(y0), int(x1), int(y1)))
        W, H = im.size
    # Legend in a white band above the plan, so it never covers the logo.
    lg = font(int(40 * s))
    band = int(120 * s)
    out_im = Image.new('RGB', (W, H + band), 'white')
    out_im.paste(im, (0, band))
    d2 = ImageDraw.Draw(out_im)
    d2.ellipse([40 * s, band / 2 - 20 * s, 80 * s, band / 2 + 20 * s], fill=(200, 235, 210), outline=GREEN, width=int(6 * s))
    d2.text((100 * s, band / 2 - 24 * s), 'Available lots (green circle)', font=lg, fill=DARK)
    d2.line([0, band - lw, W, band - lw], fill=(210, 220, 214), width=lw)
    im = out_im
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(SITE, out), quality=85)
    pass


def options(lots, n=5):
    """At least n lots spread across the price range (Bryan's rule): lowest, median, closest to the
    average, highest, then the lots halfway between them until there are n."""
    by = sorted(lots, key=lambda x: (price(x)[0] or 9e12, x['area']))
    if len(by) <= n:
        return by
    vals = [price(x)[0] or 0 for x in by]
    mean = sum(vals) / len(vals)
    picks = {0, len(by) // 2, len(by) - 1, min(range(len(by)), key=lambda i: abs(vals[i] - mean))}
    while len(picks) < n:  # fill the widest gap in the price order
        idx = sorted(picks)
        a, b = max(zip(idx, idx[1:]), key=lambda p: p[1] - p[0])
        if b - a < 2:
            picks.add(next(i for i in range(len(by)) if i not in picks))
        else:
            picks.add((a + b) // 2)
    return [by[i] for i in sorted(picks)]


def entry(img, lots):
    out = []
    for x in sorted(lots, key=lambda x: (x['area'], price(x)[0] or 0)):
        v, lab = price(x)
        out.append({'b': x['b'], 'l': x['l'], 'area': x['area'], 'price': v, 'priceLabel': lab})
    return {'img': img, 'lots': out}


os.makedirs(os.path.join(SITE, PINS), exist_ok=True)
index = {}
for key, plan, data, out in PLANS:
    try:
        lots = [x for x in json.load(open(os.path.join(SITE, data), encoding='utf-8'))['lots'] if 'x' in x and 'y' in x]
        render(plan, lots, out)
        for f in os.listdir(os.path.join(SITE, PINS)):  # drop sets for sizes that are gone
            if f.startswith(key + '-') and f.endswith('.jpg'):
                os.remove(os.path.join(SITE, PINS, f))
        sizes = sorted({x['area'] for x in lots})
        ranges = []
        for i, a in enumerate(sizes):
            for b in [b for b in sizes[i:] if b - a <= MAX_SPAN]:
                sel = [x for x in lots if a <= x['area'] <= b]
                img = f'{PINS}/{key}-{a}-{b}.jpg'
                render(plan, sel, img, BOT_WIDTH, sizes=True)
                ranges.append(dict(entry(img, sel), min=a, max=b))
        opt = options(lots)
        img = f'{PINS}/{key}-options.jpg'
        render(plan, opt, img, BOT_WIDTH, sizes=True)
        index[key] = {'sizes': sizes, 'ranges': ranges, 'options': entry(img, opt)}
    except Exception as e:  # one bad project must not stop the others or the sync
        print('make_pinned_plans: skipped', key, '-', e)
json.dump(index, open(os.path.join(SITE, PINS, 'index.json'), 'w', encoding='utf-8'), indent=1)
print('make_pinned_plans: index', {k: len(v['ranges']) + 1 for k, v in index.items()}, 'bot images')
