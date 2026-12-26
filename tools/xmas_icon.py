import math, random
from PIL import Image, ImageDraw, ImageFilter

S = 4            # supersample
N = 512 * S
def P(v): return v * S

def bg_layer():
    im = Image.new('RGBA', (N, N))
    d = ImageDraw.Draw(im)
    top, bot = (92, 170, 228), (196, 230, 248)
    for y in range(N):
        t = y / N
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (N, y)], fill=c + (255,))
    return im

def flake(d, cx, cy, r, a=200, w=2.2):
    col = (255, 255, 255, a)
    for k in range(6):
        ang = math.pi / 3 * k + math.pi / 6
        ex, ey = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.line([P(cx), P(cy), P(ex), P(ey)], fill=col, width=int(P(w)))
        for f in (0.45, 0.72):
            bx, by = cx + r * f * math.cos(ang), cy + r * f * math.sin(ang)
            bl = r * (0.32 if f < .6 else 0.22)
            for s in (-1, 1):
                a2 = ang + s * math.pi / 4
                d.line([P(bx), P(by), P(bx + bl * math.cos(a2)), P(by + bl * math.sin(a2))], fill=col, width=int(P(w * .8)))
    d.ellipse([P(cx - w), P(cy - w), P(cx + w), P(cy + w)], fill=col)

def snow_bg(im):
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y, r, a) in [(52, 60, 22, 170), (455, 52, 26, 180), (470, 250, 18, 150), (40, 250, 16, 140),
                         (120, 150, 10, 130), (400, 170, 11, 130), (330, 40, 9, 120), (175, 30, 8, 110),
                         (480, 340, 10, 120), (30, 360, 12, 120)]:
        flake(d, x, y, r, a, 2.4 if r > 15 else 1.8)
    random.seed(4)
    for _ in range(45):
        x, y, r = random.uniform(0, 512), random.uniform(0, 400), random.uniform(1.5, 3.6)
        d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 255, 255, random.randint(120, 220)))
    im.alpha_composite(lay)

def ground(im):
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([P(-120), P(418), P(300), P(640)], fill=(226, 240, 250, 255))
    d.ellipse([P(180), P(402), P(640), P(640)], fill=(236, 246, 252, 255))
    d.rectangle([0, P(470), N, N], fill=(244, 249, 253, 255))
    im.alpha_composite(lay)

def shadow(im, shape_fn, off=(0, 6), blur=10, alpha=70):
    sh = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    shape_fn(d, (20, 40, 70, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(P(blur) / 2))
    o = Image.new('RGBA', (N, N), (0, 0, 0, 0)); o.paste(sh, (P(off[0]), P(off[1])))
    im.alpha_composite(o)

def bow(d, cx, cy, s, col, dark):
    for sgn in (-1, 1):
        d.polygon([P(cx), P(cy), P(cx + sgn * s * 1.25), P(cy - s * .75), P(cx + sgn * s * 1.35), P(cy + s * .25)], fill=col)
        d.polygon([P(cx), P(cy), P(cx + sgn * s * .7), P(cy - s * .45), P(cx + sgn * s * .8), P(cy + s * .05)], fill=dark)
        d.polygon([P(cx), P(cy), P(cx + sgn * s * .55), P(cy + s * .95), P(cx + sgn * s * .15), P(cy + s * .9)], fill=col)
    d.ellipse([P(cx - s * .3), P(cy - s * .28), P(cx + s * .3), P(cy + s * .28)], fill=dark)

def gift(im, x0, y0, w, h, box, boxd, rib, ribd, lid=True):
    def shp(d, c): d.rounded_rectangle([P(x0), P(y0), P(x0 + w), P(y0 + h)], P(4), fill=c)
    shadow(im, shp, (3, 5), 8, 80)
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([P(x0), P(y0), P(x0 + w), P(y0 + h)], P(4), fill=box)
    d.rectangle([P(x0 + w * .62), P(y0 + 2), P(x0 + w - 2), P(y0 + h - 2)], fill=boxd)
    if lid:
        d.rounded_rectangle([P(x0 - 4), P(y0 - 6), P(x0 + w + 4), P(y0 + h * .2)], P(4), fill=box)
        d.rectangle([P(x0 + w * .62), P(y0 - 4), P(x0 + w + 2), P(y0 + h * .2 - 2)], fill=boxd)
    rw = max(7, w * .14)
    d.rectangle([P(x0 + w * .42 - rw / 2), P(y0 - (6 if lid else 0)), P(x0 + w * .42 + rw / 2), P(y0 + h)], fill=rib)
    d.rectangle([P(x0 + w * .42 + rw * .15), P(y0 - (6 if lid else 0)), P(x0 + w * .42 + rw / 2), P(y0 + h)], fill=ribd)
    d.rectangle([P(x0), P(y0 + h * .55 - rw / 2), P(x0 + w), P(y0 + h * .55 + rw / 2)], fill=rib)
    bow(d, x0 + w * .42, y0 - (6 if lid else 0) - 2, max(14, w * .2), rib, ribd)
    im.alpha_composite(lay)

# spine geometry from the current icon (512 space), compressed upward
BARS = [(188, 290, 82), (221, 327, 125), (247, 356, 169), (255, 369, 212), (242, 360, 256),
        (212, 333, 299), (175, 300, 343), (145, 274, 386), (133, 266, 430)]
KY, KX = .7, .82
def T(x, y): return 256 + (x - 251) * KX, 118 + (y - 82) * KY
LINES = [((100, 184), (411, 119), (36, 161, 174)), ((102, 315), (410, 391), (232, 84, 98))]

def spine(im):
    bh = 28 * .78
    def shp(d, c):
        for x0, x1, y in BARS:
            a, b = T(x0, y), T(x1, y)
            d.rounded_rectangle([P(a[0]), P(a[1] - bh / 2), P(b[0]), P(a[1] + bh / 2)], P(7), fill=c)
    shadow(im, shp, (0, 4), 6, 90)
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x0, x1, y in BARS:
        a, b = T(x0, y), T(x1, y)
        d.rounded_rectangle([P(a[0]), P(a[1] - bh / 2), P(b[0]), P(a[1] + bh / 2)], P(7), fill=(255, 255, 255, 255),
                            outline=(58, 96, 130, 255), width=P(2))
    im.alpha_composite(lay)
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for a, b, c in LINES:
        A, B = T(*a), T(*b)
        d.line([P(A[0]), P(A[1]), P(B[0]), P(B[1])], fill=(255, 255, 255, 235), width=P(15))
        d.line([P(A[0]), P(A[1]), P(B[0]), P(B[1])], fill=c + (255,), width=P(9))
    im.alpha_composite(lay)

def hat(im):
    # hat drawn upright in its own box, then rotated and placed on the top vertebra
    HS = 260 * S
    h = Image.new('RGBA', (HS, HS), (0, 0, 0, 0)); d = ImageDraw.Draw(h)
    q = lambda v: v * S
    cone = [(40, 190), (60, 120), (90, 70), (130, 42), (170, 40), (200, 58), (214, 92), (216, 130),
            (204, 122), (196, 104), (184, 98), (176, 120), (178, 190)]
    d.polygon([(q(x), q(y)) for x, y in cone], fill=(214, 32, 40, 255))
    d.polygon([(q(x), q(y)) for x, y in [(120, 190), (130, 120), (150, 70), (170, 48), (186, 60), (176, 110), (178, 190)]],
              fill=(176, 18, 28, 255))
    d.polygon([(q(x), q(y)) for x, y in [(66, 170), (80, 118), (104, 80), (132, 58), (112, 90), (92, 130), (84, 170)]],
              fill=(240, 80, 80, 255))
    # fur band
    d.rounded_rectangle([q(22), q(168), q(198), q(214)], q(23), fill=(252, 252, 252, 255), outline=(210, 220, 230, 255), width=q(2))
    for i in range(9):
        cx = 36 + i * 19.5
        d.ellipse([q(cx - 6), q(178 + (i % 2) * 6), q(cx + 4), q(188 + (i % 2) * 6)], fill=(230, 236, 242, 255))
    # pompom
    d.ellipse([q(196), q(118), q(238), q(160)], fill=(252, 252, 252, 255), outline=(210, 220, 230, 255), width=q(2))
    d.ellipse([q(206), q(130), q(220), q(144)], fill=(232, 238, 244, 255))
    h = h.rotate(14, resample=Image.BICUBIC, center=(q(110), q(190)))
    sc = .5
    h = h.resize((int(HS * sc), int(HS * sc)), Image.LANCZOS)
    a = T(188, 82); b = T(290, 82)
    cx = (a[0] + b[0]) / 2
    x = int(P(cx) - 110 * S * sc); y = int(P(a[1] - 3) - 192 * S * sc)
    sh = Image.new('RGBA', (N, N), (0, 0, 0, 0)); sh.paste(h, (x, y + P(4)), h)
    r, g, bb, al = sh.split(); dark = Image.merge('RGBA', (r.point(lambda _: 20), g.point(lambda _: 40), bb.point(lambda _: 70), al.point(lambda v: v * 70 // 255)))
    im.alpha_composite(dark.filter(ImageFilter.GaussianBlur(P(4))))
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); lay.paste(h, (x, y), h)
    im.alpha_composite(lay)

def rgift(im, x0, y0, w, h, box, boxd, rib, ribd):
    e = w * .16
    def shp(d, c):
        d.rectangle([P(x0), P(y0), P(x0 + w), P(y0 + h)], fill=c); d.ellipse([P(x0), P(y0 + h - e), P(x0 + w), P(y0 + h + e)], fill=c)
    shadow(im, shp, (3, 5), 8, 80)
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([P(x0), P(y0 + h - e), P(x0 + w), P(y0 + h + e)], fill=boxd)
    d.rectangle([P(x0), P(y0), P(x0 + w), P(y0 + h)], fill=box)
    d.rectangle([P(x0 + w * .66), P(y0), P(x0 + w), P(y0 + h)], fill=boxd)
    d.pieslice([P(x0), P(y0 + h - e), P(x0 + w), P(y0 + h + e)], 0, 180, fill=boxd)
    d.pieslice([P(x0), P(y0 + h - e), P(x0 + w * .66 * 2 - w * .32), P(y0 + h + e)], 90, 180, fill=box)
    # lid
    d.rectangle([P(x0 - 3), P(y0 - 4), P(x0 + w + 3), P(y0 + h * .18)], fill=box)
    d.ellipse([P(x0 - 3), P(y0 + h * .18 - e * .8), P(x0 + w + 3), P(y0 + h * .18 + e * .8)], fill=boxd)
    d.ellipse([P(x0 - 3), P(y0 - 4 - e), P(x0 + w + 3), P(y0 - 4 + e)], fill=tuple(min(255, v + 22) for v in box[:3]) + (255,))
    rw = max(7, w * .14); cx = x0 + w * .45
    d.rectangle([P(cx - rw / 2), P(y0 - 4), P(cx + rw / 2), P(y0 + h + e * .9)], fill=rib)
    d.rectangle([P(cx + rw * .15), P(y0 - 4), P(cx + rw / 2), P(y0 + h + e * .9)], fill=ribd)
    bow(d, cx, y0 - 6, max(14, w * .22), rib, ribd)
    im.alpha_composite(lay)

def gifts(im):
    GD=(226,178,52,255),(196,148,32,255)
    RD=(212,44,50,255),(176,26,32,255)
    WH=(246,248,250,255),(214,220,228,255)
    GR=(40,140,90,255),(26,108,66,255)
    BL=(70,130,200,255),(48,100,164,255)
    rR=(204,30,40,255),(160,18,26,255)
    rG=(240,196,70,255),(204,154,40,255)
    rW=(250,250,252,255),(206,214,222,255)
    rgift(im, 10, 418, 80, 66, *GD, *rR)
    gift(im, 96, 438, 66, 50, *WH, *rR)
    gift(im, 166, 430, 64, 58, *GR, *rG)
    rgift(im, 236, 446, 56, 40, *RD, *rW)
    gift(im, 296, 428, 66, 60, *BL, *rG)
    rgift(im, 368, 444, 54, 42, *WH, *rR)
    gift(im, 426, 408, 80, 80, *GD, *rW)

def render():
    im = bg_layer(); snow_bg(im); ground(im)
    spine(im); hat(im)
    import gifts3d; gifts3d.gifts(im)
    # a thin snow drift in front of the gifts
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([P(-60), P(500), P(580), P(570)], fill=(248, 251, 254, 255))
    im.alpha_composite(lay)
    return im

if __name__ == '__main__':
    import sys
    out = sys.argv[1]
    big = render()
    base = big.resize((512, 512), Image.LANCZOS).convert('RGB')
    base.save(out + '/icon-512.png')
    base.resize((192, 192), Image.LANCZOS).save(out + '/icon-192.png')
    base.resize((180, 180), Image.LANCZOS).save(out + '/apple-touch-icon.png')
    bgi = bg_layer(); snow_bg(bgi); ground(bgi)
    m = bgi.resize((512, 512), Image.LANCZOS)
    inner = base.resize((420, 420), Image.LANCZOS)
    m.paste(inner, (46, 46)); m.convert('RGB').save(out + '/maskable-512.png')
    print('ok')
