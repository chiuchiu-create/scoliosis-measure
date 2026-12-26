import math
from PIL import Image, ImageDraw, ImageFilter
import xmas_icon as X, gifts3d as G
N,P=X.N,X.P

def soft_shadow(im, box, a=80):
    sh=Image.new('RGBA',(N,N),(0,0,0,0));ImageDraw.Draw(sh).ellipse([P(v) for v in box],fill=(30,50,80,a))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(4))))

def tree(im, cx, by, h):
    soft_shadow(im,(cx-h*.36,by-8,cx+h*.4,by+8))
    lay=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(lay)
    d.rectangle([P(cx-h*.04),P(by-h*.16),P(cx+h*.04),P(by-h*.08)],fill=(122,78,44,255))
    d.polygon([(P(cx-h*.14),P(by-h*.1)),(P(cx+h*.14),P(by-h*.1)),(P(cx+h*.11),P(by)),(P(cx-h*.11),P(by))],fill=(150,98,60,255))
    d.rectangle([P(cx-h*.15),P(by-h*.12),P(cx+h*.15),P(by-h*.08)],fill=(170,114,72,255))
    tiers=[(by-h*.15,h*.34,h*.32),(by-h*.36,h*.29,h*.3),(by-h*.6,h*.21,h*.3)]
    for i,(y,hw,th) in enumerate(tiers):
        # tier: wavy bottom edge
        pts=[(cx,y-th)]
        pts+= [(cx+hw,y)]
        for k in range(7,-1,-1):
            x=cx-hw+2*hw*k/7; pts.append((x,y+ (4 if k%2 else 0)*h/150))
        pts+= [(cx-hw,y)]
        d.polygon([(P(a),P(b)) for a,b in pts],fill=(104,152,112,255))
        d.polygon([(P(cx),P(y-th)),(P(cx+hw),P(y)),(P(cx+hw*.15),P(y+3))],fill=(82,128,92,255))
        # snow on tier edge
        for k in range(8):
            x=cx-hw*.92+2*hw*.92*k/7
            d.ellipse([P(x-h*.035),P(y-h*.02),P(x+h*.035),P(y+h*.028)],fill=(250,252,255,255))
    # garland of lights
    random=__import__('random');random.seed(7)
    cols=[(204,74,76),(230,190,100),(112,150,176),(250,246,236)]
    for i,(y,hw,th) in enumerate(tiers):
        for k in range(4):
            t=(k+.5)/4; yy=y-th*.35+th*.15*math.sin(k)
            x=cx-hw*.6+hw*1.2*t
            r=h*.028; c=cols[(i*4+k)%4]
            d.ellipse([P(x-r),P(yy-r),P(x+r),P(yy+r)],fill=c+(255,))
            d.ellipse([P(x-r*.45),P(yy-r*.55),P(x-r*.05),P(yy-r*.15)],fill=(255,255,255,200))
    # star
    sx,sy,R=cx,by-h*.9-h*.02,h*.075
    pts=[]
    for k in range(10):
        a=-math.pi/2+k*math.pi/5; rr=R if k%2==0 else R*.45
        pts.append((P(sx+rr*math.cos(a)),P(sy+rr*math.sin(a))))
    d.polygon(pts,fill=(232,192,100,255),outline=(206,160,70,255))
    im.alpha_composite(lay)

def arm(cx,by,h,s):
    lay=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(lay)
    rb=h*.25;yb=by-rb
    x0,y0=cx+s*rb*.9,yb-rb*.45; x1,y1=cx+s*rb*1.75,yb-rb*1.15
    d.line([P(x0),P(y0),P(x1),P(y1)],fill=(110,74,44,255),width=int(P(2.6)))
    d.line([P(x0+(x1-x0)*.65),P(y0+(y1-y0)*.65),P(x0+(x1-x0)*.65+s*7),P(y0+(y1-y0)*.65-9)],fill=(110,74,44,255),width=int(P(2.1)))
    d.line([P(x1),P(y1),P(x1+s*6),P(y1-3)],fill=(110,74,44,255),width=int(P(1.8)))
    d.line([P(x1),P(y1),P(x1+s*2),P(y1-7)],fill=(110,74,44,255),width=int(P(1.8)))
    return lay,(x0,y0)

def snowman(im, cx, by, h):
    soft_shadow(im,(cx-h*.36,by-7,cx+h*.36,by+7))
    lay=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(lay)
    rb,rh=h*.25,h*.25
    yb=by-rb; yh=yb-rb-rh*.55
    for (y,r) in [(yb,rb),(yh,rh)]:
        d.ellipse([P(cx-r),P(y-r),P(cx+r),P(y+r)],fill=(252,253,255,255))
        d.ellipse([P(cx+r*.05),P(y-r*.2),P(cx+r*.95),P(y+r*.95)],fill=(232,240,248,255))
        d.ellipse([P(cx-r*.95),P(y-r*.95),P(cx+r*.6),P(y+r*.6)],fill=(252,253,255,255))
    # buttons
    for k in range(3):
        y=yb-rb*.55+k*rb*.42; d.ellipse([P(cx-2.6),P(y-2.6),P(cx+2.6),P(y+2.6)],fill=(50,56,66,255))
    # scarf
    d.rounded_rectangle([P(cx-rh*.95),P(yh+rh*.6),P(cx+rh*.95),P(yh+rh*1.05)],P(5),fill=(196,72,70,255))
    d.polygon([(P(cx+rh*.3),P(yh+rh*.9)),(P(cx+rh*.75),P(yh+rh*.9)),(P(cx+rh*.85),P(yh+rh*1.9)),(P(cx+rh*.42),P(yh+rh*1.85))],fill=(168,58,58,255))
    for k in range(3):
        x=cx+rh*.48+k*rh*.12;d.line([P(x),P(yh+rh*1.86),P(x),P(yh+rh*2.02)],fill=(168,58,58,255),width=int(P(1.6)))
    # face
    for s in(-1,1):
        d.ellipse([P(cx+s*rh*.36-3),P(yh-rh*.22-3.4),P(cx+s*rh*.36+3),P(yh-rh*.22+3.4)],fill=(40,44,52,255))
        d.ellipse([P(cx+s*rh*.58-5),P(yh+rh*.12-3),P(cx+s*rh*.58+5),P(yh+rh*.12+3)],fill=(236,160,160,200))
    d.polygon([(P(cx-2),P(yh-rh*.06)),(P(cx+2),P(yh+rh*.12)),(P(cx+rh*.62),P(yh+rh*.08))],fill=(232,140,70,255))
    d.arc([P(cx-rh*.28),P(yh+rh*.05),P(cx+rh*.28),P(yh+rh*.42)],20,160,fill=(60,60,70,255),width=int(P(1.6)))
    # knit beanie with pompom
    hy=yh-rh*.72
    d.chord([P(cx-rh*.9),P(hy-rh*.85),P(cx+rh*.9),P(hy+rh*.75)],180,360,fill=(196,72,70,255))
    d.rounded_rectangle([P(cx-rh*.98),P(hy-rh*.08),P(cx+rh*.98),P(hy+rh*.26)],P(6),fill=(252,252,252,255))
    d.ellipse([P(cx-rh*.2),P(hy-rh*1.0),P(cx+rh*.2),P(hy-rh*.6)],fill=(252,252,252,255))
    im.alpha_composite(lay)

im=Image.new('RGBA',(N,N),(0,0,0,0))
X.ground(im)
tree(im,70,488,150)
for g in [G.Box(200,456,50,36,36,28,G.GREEN,G.R_GOLD),G.Cyl(300,458,44,0,36,15,G.RED,G.R_WHITE),
          G.Cyl(142,494,62,0,48,20,G.GOLD,G.R_RED),G.Box(230,498,62,44,40,-34,G.WHITE,G.R_RED),
          G.Box(326,498,66,48,46,26,G.BLUE,G.R_GOLD)]: G.soft(g,im)
snowman(im,440,492,130)
d=ImageDraw.Draw(im); d.ellipse([P(-60),P(500),P(580),P(570)],fill=(248,251,254,255))
def fin(img,name):
    c=img.crop((0,P(320),N,N));w=1100;c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS)
    if name!='xmas-ground':c=c.crop(c.getbbox())
    c.save('xm/'+name+'.png',optimize=True);return c
c=fin(im,'xmas-ground');print(c.size)
for s_,nm in((-1,'arm-l'),(1,'arm-r')):
    lay,(x0,y0)=arm(440,492,130,s_)
    full=lay.crop((0,P(320),N,N)).resize((1100,412),Image.LANCZOS);bb=full.getbbox()
    full.crop(bb).save('xm/'+nm+'.png',optimize=True)
    sx=x0*1100/512; sy=(y0-320)*1100/512
    print(nm,'box%',[round(bb[0]/11,2),round(bb[1]/4.12,2),round((bb[2]-bb[0])/11,2)],'pivot%',[round((sx-bb[0])/(bb[2]-bb[0])*100,1),round((sy-bb[1])/(bb[3]-bb[1])*100,1)])
