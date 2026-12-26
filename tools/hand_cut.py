# 把 GPT 生成的手拿指揮棒圖去背、重做白色貼紙邊、縮小，輸出 icons/hand.png 與棒尖/手心座標
from PIL import Image, ImageFilter, ImageChops
from collections import deque
import os
D=os.path.dirname(os.path.abspath(__file__))
im=Image.open(os.path.join(D,'src/hand-gpt.jpg')).convert('RGB'); W,H=im.size; px=im.load()
def bg(c): return min(c)>=215 and max(c)-min(c)<=14
seen=bytearray(W*H); q=deque()
for s in [(0,0),(W-1,0),(0,H-1),(W-1,H-1)]: q.append(s); seen[s[1]*W+s[0]]=1
while q:
    x,y=q.popleft()
    for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if 0<=nx<W and 0<=ny<H and not seen[ny*W+nx] and bg(px[nx,ny]):
            seen[ny*W+nx]=1; q.append((nx,ny))
m=Image.frombytes('L',(W,H),bytes(0 if v else 255 for v in seen))
m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))  # 去掉殘留白邊、柔化
border=m.point(lambda v:255 if v>100 else 0).filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(1.5))
out=Image.new('RGBA',(W,H),(0,0,0,0))
white=Image.new('RGBA',(W,H),(255,255,255,255)); out.paste(white,(0,0),border)
art=im.convert('RGBA'); out.paste(art,(0,0),m)
# 半透明陰影讓白邊在亮處也看得出
bb=out.getbbox(); out=out.crop(bb)
# 棒尖：深色像素中 x+y 最小者
ax,ay=None,None; best=1e9
for y in range(H):
    for x in range(0,min(W,400)):
        c=px[x,y]
        if max(c)<120 and x+y<best: best=x+y; ax,ay=x,y
S=0.3; o=out.resize((round(out.width*S),round(out.height*S)),Image.LANCZOS)
o.save(os.path.join(D,'../icons/hand.png'),optimize=True)
print('size',o.size,'tip',round((ax-bb[0]+3)*S,1),round((ay-bb[1]+3)*S,1))
