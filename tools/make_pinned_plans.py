#!/usr/bin/env python3
"""Draw the available lots on each site plan, for the Messenger bot.

Run from the site root:  python3 tools/make_pinned_plans.py
(seo.py runs it after every sync, so the pins follow the lots.json files.)
Writes media/.../site-plan-available.jpg next to each site-plan.jpg.
Pins use each lot's x/y (percent of the image), the same positions the project pages use.
If Pillow is missing it prints a warning and exits 0, so the sync never fails on it.
"""
import json, os, sys

SITE = '.'
PLANS = [  # (site plan image, lots file, output)
    ('media/site-plan.jpg', 'data/lots.json', 'media/site-plan-available.jpg'),
    ('media/claremont-ph4/site-plan.jpg', 'data/claremont-ph4/lots.json', 'media/claremont-ph4/site-plan-available.jpg'),
    ('media/claremont-ph5/site-plan.jpg', 'data/claremont-ph5/lots.json', 'media/claremont-ph5/site-plan-available.jpg'),
]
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


def render(plan, data, out):
    im = Image.open(os.path.join(SITE, plan)).convert('RGB')
    # Soften the map a little so the pins stand out.
    im = ImageEnhance.Color(im).enhance(0.6)
    im = Image.blend(im, Image.new('RGB', im.size, 'white'), 0.25)
    W, H = im.size
    d = ImageDraw.Draw(im)
    s = W / 2400
    f = font(int(30 * s))
    lots = json.load(open(os.path.join(SITE, data), encoding='utf-8'))['lots']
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
        label = f"B{x['b']} L{x['l']}"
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
    im.save(os.path.join(SITE, out), quality=85)
    print('make_pinned_plans:', out, len(pins), 'lots pinned')


for plan, data, out in PLANS:
    try:
        render(plan, data, out)
    except Exception as e:  # one bad file must not stop the others or the sync
        print('make_pinned_plans: skipped', out, '-', e)
