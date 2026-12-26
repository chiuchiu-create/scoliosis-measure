import math
from PIL import Image, ImageDraw, ImageFilter
import xmas_icon as X
N, P = X.N, X.P

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)

def poly_grad(im, pts, c1, c2):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    g = Image.new('RGBA', (w, h))
    gd = ImageDraw.Draw(g)
    for y in range(h):
        t = y / h
        gd.line([(0, y), (w, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([(p[0] - x0, p[1] - y0) for p in pts], fill=255)
    im.paste(g, (x0, y0), m)

class Box:
    def __init__(s, cx, by, w, d, h, yaw, col, rib, tilt=.42):
        s.cx, s.by, s.w, s.d, s.h, s.yaw, s.col, s.rib, s.t = cx, by, w, d, h, math.radians(yaw), col, rib, tilt
    def pr(s, x, y, z):
        c, sn = math.cos(s.yaw), math.sin(s.yaw)
        X_ = x * c - z * sn; Z = x * sn + z * c
        return (P(s.cx + X_), P(s.by - y - Z * s.t))
    def draw(s, im):
        w, d, h = s.w / 2, s.d / 2, s.h
        # shadow
        sh = Image.new('RGBA', (N, N), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        foot = [s.pr(x, 0, z) for x, z in [(-w, -d), (w, -d), (w, d), (-w, d)]]
        sd.polygon([(x + P(4), y + P(3)) for x, y in foot], fill=(30, 50, 80, 90))
        if not getattr(s, 'ns', False): im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(4))))
        lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
        c, sn = math.cos(s.yaw), math.sin(s.yaw)
        faces = []
        # front (z=-d) normal (0,0,-1) -> view dir; visible if rotated normal z<0
        for nx, nz, quad, light in [
            (0, -1, [(-w, 0, -d), (w, 0, -d), (w, h, -d), (-w, h, -d)], None),
            (1, 0, [(w, 0, -d), (w, 0, d), (w, h, d), (w, h, -d)], None),
            (-1, 0, [(-w, 0, d), (-w, 0, -d), (-w, h, -d), (-w, h, d)], None),
            (0, 1, [(w, 0, d), (-w, 0, d), (-w, h, d), (w, h, d)], None)]:
            rz = nx * sn + nz * c
            if rz < 0:
                rx = nx * c - nz * sn
                f = .98 - .3 * (rx + 1) / 2   # lit from the left
                faces.append((quad, f, (nx, nz)))
        for quad, f, n in faces:
            pts = [s.pr(*q) for q in quad]
            poly_grad(lay, pts, shade(s.col, f + .08), shade(s.col, f - .12))
            # vertical ribbon across face centre
            if n[0] == 0:
                a = [(-s.rw(), 0, quad[0][2]), (s.rw(), 0, quad[0][2]), (s.rw(), h, quad[0][2]), (-s.rw(), h, quad[0][2])]
            else:
                a = [(quad[0][0], 0, -s.rw()), (quad[0][0], 0, s.rw()), (quad[0][0], h, s.rw()), (quad[0][0], h, -s.rw())]
            poly_grad(lay, [s.pr(*q) for q in a], shade(s.rib, f + .1), shade(s.rib, f - .15))
        # lid band line
        top = [(-w, h, -d), (w, h, -d), (w, h, d), (-w, h, d)]
        poly_grad(lay, [s.pr(*q) for q in top], shade(s.col, 1.12), shade(s.col, 1.0))
        r = s.rw()
        poly_grad(lay, [s.pr(*q) for q in [(-r, h, -d), (r, h, -d), (r, h, d), (-r, h, d)]], shade(s.rib, 1.15), shade(s.rib, 1.0))
        poly_grad(lay, [s.pr(*q) for q in [(-w, h, -r), (w, h, -r), (w, h, r), (-w, h, r)]], shade(s.rib, 1.15), shade(s.rib, 1.0))
        im.alpha_composite(lay)
        bx, byy = s.pr(0, h, 0)
        bow(im, bx / X.S, byy / X.S, max(14, s.w * .27), s.rib, s.yaw)
    def rw(s): return max(3.5, s.w * .07)

class Cyl(Box):
    def draw(s, im):
        r, h, t = s.w / 2, s.h, s.t
        cx, by = s.cx, s.by
        e = r * t
        sh = Image.new('RGBA', (N, N), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.ellipse([P(cx - r + 4), P(by - e + 3), P(cx + r + 4), P(by + e + 3)], fill=(30, 50, 80, 90))
        if not getattr(s, 'ns', False): im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(4))))
        lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
        # body: horizontal shading via thin vertical strips
        steps = int(P(2 * r))
        for i in range(steps):
            u = i / steps * 2 - 1
            f = 1.05 - .35 * ((u + .55) ** 2) / 2.4
            x = P(cx - r) + i
            yb = P(by) + P(e) * math.sqrt(max(0, 1 - u * u))
            dr.line([(x, P(by - h)), (x, yb)], fill=shade(s.col, f))
        # ribbon on the body, slightly off-centre as if turned
        off = math.sin(s.yaw) * .5
        for i in range(-int(P(s.rw())), int(P(s.rw()))):
            u = off + i / P(r)
            if abs(u) >= 1: continue
            x = P(cx) + P(r) * u
            yb = P(by) + P(e) * math.sqrt(1 - u * u)
            dr.line([(x, P(by - h)), (x, yb)], fill=shade(s.rib, 1.0 - .25 * abs(u) - (.12 if i > 0 else 0)))
        # lid rim
        dr.ellipse([P(cx - r - 2), P(by - h - e), P(cx + r + 2), P(by - h + e)], fill=shade(s.col, 1.16))
        dr.ellipse([P(cx - r * .92), P(by - h - e * .8), P(cx + r * .92), P(by - h + e * .7)], fill=shade(s.col, 1.07))
        x = cx + r * off
        dr.polygon([(P(x - s.rw()), P(by - h - e * .95)), (P(x + s.rw()), P(by - h - e * .95)), (P(x + s.rw()), P(by - h + e * .95)), (P(x - s.rw()), P(by - h + e * .95))], fill=shade(s.rib, 1.12))
        im.alpha_composite(lay)
        bow(im, x, by - h, max(14, s.w * .29), s.rib, s.yaw)

def bow(im, cx, cy, sz, col, yaw=0):
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sq = .55 + .45 * abs(math.cos(yaw))
    for sgn, ang in ((-1, -25), (1, 25), (-1, -70), (1, 70)):
        L = sz * (1.0 if abs(ang) < 40 else .8)
        a = math.radians(ang - 90)
        ex, ey = cx + math.cos(a) * L * sq * (1 if abs(ang) < 40 else .9), cy + math.sin(a) * L * .7
        # loop as a rotated ellipse built from points
        pts = []
        for k in range(24):
            tt = k / 24 * 2 * math.pi
            px, py = math.cos(tt) * L * .5, math.sin(tt) * L * .26
            ca, sa = math.cos(a), math.sin(a)
            pts.append((P((cx + ex) / 2 + px * ca - py * sa), P((cy + ey) / 2 + px * sa + py * ca)))
        d.polygon(pts, fill=shade(col, .92 if sgn < 0 else 1.05))
        d.line(pts + [pts[0]], fill=shade(col, .7), width=int(P(1)))
    for sgn in (-1, 1):
        d.polygon([(P(cx), P(cy)), (P(cx + sgn * sz * .55), P(cy + sz * .9)), (P(cx + sgn * sz * .28), P(cy + sz * .95))], fill=shade(col, .85))
    d.ellipse([P(cx - sz * .22), P(cy - sz * .2), P(cx + sz * .22), P(cy + sz * .2)], fill=shade(col, .8))
    d.ellipse([P(cx - sz * .1), P(cy - sz * .12), P(cx + sz * .04), P(cy - sz * .02)], fill=shade(col, 1.25))
    im.alpha_composite(lay)

def pine(im, x, y, ang, L, flip=1):
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = math.radians(ang)
    for k in range(3):
        aa = a + (k - 1) * .35 * flip
        ex, ey = x + math.cos(aa) * L * (1 - .2 * abs(k - 1)), y + math.sin(aa) * L * (1 - .2 * abs(k - 1))
        d.line([P(x), P(y), P(ex), P(ey)], fill=(92, 70, 40, 255), width=int(P(2)))
        n = 14
        for i in range(1, n):
            t = i / n; px, py = x + (ex - x) * t, y + (ey - y) * t
            for s in (-1, 1):
                na = aa + s * .9
                nl = 9 * (1 - t * .5)
                d.line([P(px), P(py), P(px + math.cos(na) * nl), P(py + math.sin(na) * nl)], fill=(46, 92, 58, 255) if s < 0 else (64, 118, 74, 255), width=int(P(1.6)))
    im.alpha_composite(lay)

GOLD, RED, WHITE, GREEN, BLUE = (226, 176, 50), (206, 36, 44), (240, 242, 246), (44, 138, 88), (66, 128, 198)
R_RED, R_GOLD, R_WHITE = (214, 30, 40), (240, 194, 64), (250, 250, 252)

def gifts(im):
    pine(im, 4, 470, -40, 60); pine(im, 508, 470, -140, 60, -1)
    items = [  # back row first (higher, smaller), then front row
        Box(112, 452, 54, 40, 40, 30, GREEN, R_GOLD),
        Cyl(258, 456, 48, 0, 40, 15, RED, R_WHITE),
        Box(392, 450, 58, 42, 46, -28, BLUE, R_GOLD),
        Cyl(46, 488, 74, 0, 58, 20, GOLD, R_RED),
        Box(168, 494, 66, 46, 42, -34, WHITE, R_RED),
        Box(326, 496, 72, 50, 50, 26, RED, R_GOLD),
        Box(458, 490, 78, 56, 62, -40, GOLD, R_WHITE),
    ]
    for g in items: g.draw(im)

from PIL import ImageChops
def soft(g, im, r=2.2):
    g.ns = True
    t = Image.new('RGBA', (N, N), (0, 0, 0, 0)); g.draw(t)
    a = t.getchannel('A')
    hard = a.point(lambda v: 255 if v > 95 else 0)
    rnd = hard.filter(ImageFilter.GaussianBlur(P(r))).point(lambda v: 255 if v > 140 else 0).filter(ImageFilter.GaussianBlur(P(.6)))
    t.putalpha(Image.composite(rnd, a, hard))
    bb = rnd.getbbox()
    sh = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([bb[0] + P(2), bb[3] - P(7), bb[2] + P(8), bb[3] + P(6)], fill=(30, 50, 80, 95))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(4)))); im.alpha_composite(t)
