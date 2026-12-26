import sys
bell='''<path d="M0 0C-9 0-13 8-13 18C-13 27-16 31-19 34H19C16 31 13 27 13 18C13 8 9 0 0 0Z" fill="#f7bd32" stroke="#c98a12" stroke-width="1.6"/><path d="M-7 7C-9 13-9 21-11 28" fill="none" stroke="#ffe48f" stroke-width="3" stroke-linecap="round"/><path d="M-10 22H10" stroke="#e2a01e" stroke-width="2" stroke-linecap="round"/><rect x="-21" y="32" width="42" height="6" rx="3" fill="#eaa520" stroke="#c98a12" stroke-width="1.4"/><circle cy="41" r="4.5" fill="#c98a12"/>'''
svg=('<svg class="bells" viewBox="0 0 100 100" aria-hidden="true">'
 '<g class="bel bl1"><g transform="translate(37 27) rotate(14)">'+bell+'</g></g>'
 '<g class="bel bl2"><g transform="translate(63 27) rotate(-14)">'+bell+'</g></g>'
 '<g><path d="M48 21C40 10 28 12 30 19C32 25 42 24 48 22Z" fill="#e23b3b" stroke="#a82222" stroke-width="1.4"/><path d="M52 21C60 10 72 12 70 19C68 25 58 24 52 22Z" fill="#e23b3b" stroke="#a82222" stroke-width="1.4"/>'
 '<path d="M48 23L42 34L46 33L48 37L50 24Z" fill="#c92d2d"/><path d="M52 23L58 34L54 33L52 37L50 24Z" fill="#c92d2d"/><circle cx="50" cy="22" r="4.5" fill="#f04848" stroke="#a82222" stroke-width="1.4"/></g></svg>')
css='''.sp-lg{position:relative}.sp-lg .sp-b{width:100%;height:100%;display:block}
.bells{position:absolute;left:35%;top:57%;width:30%;height:30%;overflow:visible;pointer-events:none;animation:belin .55s 1.45s both cubic-bezier(.25,1.35,.5,1)}
#splash:not(.xmas) .bells{display:none}
.bel{transform-box:view-box;transform-origin:50px 22px;animation:ring .5s 2s ease-in-out infinite alternate}
.bl1{--a:-12deg;--b:10deg}.bl2{--a:12deg;--b:-10deg;animation-delay:2.25s}
@keyframes ring{from{transform:rotate(var(--a))}to{transform:rotate(var(--b))}}
@keyframes belin{from{opacity:0;transform:translateY(-60px) rotate(-18deg)}60%{opacity:1}to{opacity:1;transform:none}}
'''
for f in sys.argv[1:]:
    s=open(f,encoding='utf-8').read()
    import re
    m=re.search(r'<img class="sp-b" src="([^"]*logo.png)" alt="勁好物理治療所">',s); assert m
    s=s.replace(m.group(0),'<div class="sp-lg"><img class="sp-b" src="%s" alt="勁好物理治療所">%s</div>'%(m.group(1),svg))
    a='.sp-a{overflow:visible}\n'; assert s.count(a)==1; s=s.replace(a,a+css)
    m=re.search(r'版本 2026\.12\.26-45',s); assert m; s=s.replace('版本 2026.12.26-45','版本 2026.12.26-46')
    open(f,'w',encoding='utf-8').write(s)
print('ok')
