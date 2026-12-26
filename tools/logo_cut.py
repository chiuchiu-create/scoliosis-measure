import sys
from collections import deque
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;px=im.load()
white=[[min(px[x,y])>200 for x in range(W)] for y in range(H)]
bg=[[False]*W for _ in range(H)];seen=[[False]*W for _ in range(H)]
for y in range(H):
  for x in range(W):
    if white[y][x] and not seen[y][x]:
      q=deque([(y,x)]);seen[y][x]=True;pts=[]
      while q:
        cy,cx=q.popleft();pts.append((cy,cx))
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
          yy,xx=cy+dy,cx+dx
          if 0<=yy<H and 0<=xx<W and white[yy][xx] and not seen[yy][xx]:seen[yy][xx]=True;q.append((yy,xx))
      ys=[p[0] for p in pts];xs=[p[1] for p in pts]
      if min(ys)==0 or min(xs)==0 or max(ys)==H-1 or max(xs)==W-1 or min(ys)>H*.68:
        for p in pts:bg[p[0]][p[1]]=True
g=[r[:] for r in bg]
for _ in range(2):
  s=[r[:] for r in g]
  for y in range(H):
    for x in range(W):
      if g[y][x]:
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
          yy,xx=y+dy,x+dx
          if 0<=yy<H and 0<=xx<W:s[yy][xx]=True
  g=s
out=Image.new('RGBA',(W,H));o=out.load()
for y in range(H):
  for x in range(W):
    r,gg,b=px[x,y]
    if bg[y][x]:o[x,y]=(255,255,255,0)
    elif g[y][x]:
      a=min(1.0,max((255-r),(255-gg),(255-b))/255*1.15)
      if a<=0:o[x,y]=(255,255,255,0)
      else:
        f=lambda c:int(max(0,min(255,(c-255*(1-a))/a)))
        o[x,y]=(f(r),f(gg),f(b),int(a*255))
    else:o[x,y]=(r,gg,b,255)
out.save(sys.argv[2],optimize=True);print('ok')
