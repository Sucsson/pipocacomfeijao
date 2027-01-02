# As duas imagens dos planos do Meu Pé de Feijão (02/01/2027, André): a árvore trancada, cheia de galhos novos, e o trailer trancado.
# uso: python3 vitrine.py  ->  arvore/vitrine-arvore.webp e arvore/vitrine-trailer.webp
import math,random,os
from playwright.sync_api import sync_playwright as P
from PIL import Image
A=os.path.abspath('arvore')+'/';FT=os.path.abspath('../../../public/fonts')+'/'
FO="<style>@font-face{font-family:BC;font-weight:800;font-style:italic;src:url(file://%sbarlow-condensed-latin-800-italic.woff2)}@font-face{font-family:BC;font-weight:800;src:url(file://%sbarlow-condensed-latin-800-normal.woff2)}*{box-sizing:border-box;margin:0}body{background:#120e0b;overflow:hidden;position:relative}"%(FT,FT)
CAD=lambda s:f'<svg viewBox="0 0 20 20" width="{s}" height="{s}"><path d="M6 9V6.500a4 4 0 018 0V9" fill="none" stroke="#1b130b" stroke-width="2.300"/><rect x="4" y="8.600" width="12" height="8.400" rx="2" fill="#1b130b"/></svg>'
FL='M0 0C8 -13 26 -13 36 0C26 9 9 9 0 0Z'
W,H=640,600
def arvore():
    R=random.Random(5);tx=lambda y:322+math.sin(y/80)*12
    F=[(6,118,470,98),(8,522,462,98),(9,226,368,84),(7,418,352,84),(10,62,330,80),(1,580,318,80),(11,152,226,68),(4,486,212,68),(5,262,200,0),(3,390,120,54),(2,238,112,54)]
    F=[(n,x,y,d or 62) for n,x,y,d in F]
    B=[(22,216,40),(618,206,40),(78,140,34),(566,122,34),(150,74,28),(486,58,28),(316,44,30),(20,92,24),(622,48,24),(74,38,22),(414,26,22),(236,26,20),(560,30,18),(24,430,40),(618,402,40)]
    s='';cp=''
    for i in range(620):
        x=R.uniform(-20,W+20);y=R.uniform(-20,H-70);k=R.uniform(.32,.8);s+=f'<path transform="translate({x:.0f} {y:.0f}) rotate({R.uniform(0,360):.0f}) scale({k:.2f})" d="{FL}" fill="{R.choice(["#1d2413","#242d17","#2d371b","#33401e"])}"/>'
    def galho(x,y,g,x0=None,y0=None):
        y0=y0 or min(H-60,y+62+abs(x-322)*.16);x0=x0 or tx(y0);sg=1 if x>x0 else -1
        D=f'M{x0:.0f} {y0:.0f}C{x0+sg*30:.0f} {y0-34:.0f} {x-sg*40:.0f} {y+16:.0f} {x:.0f} {y:.0f}'
        return f'<path d="{D}" fill="none" stroke="#39401d" stroke-width="{g+5}" stroke-linecap="round"/><path d="{D}" fill="none" stroke="#8a9a42" stroke-width="{g}" stroke-linecap="round"/>'
    for x,y,d in B:
        n=min(F,key=lambda f:math.hypot(f[1]-x,(f[2]-y)*.9)+(300 if f[2]<y-10 else 0));s+=galho(x,y,2.2) if abs(x-322)<60 else galho(x,y,2,n[1],n[2])
    for n,x,y,d in F:s+=galho(x,y,4.5)
    L=[(tx(y),y,2.5+(max(y,0)/H)**1.5*19+(max(y,0)/H)**14*18) for y in range(-10,H+12,12)]
    s+='<path fill="url(#t)" d="M'+'L'.join(f'{x-w:.1f} {y}' for x,y,w in L)+'L'+'L'.join(f'{x+w:.1f} {y}' for x,y,w in L[::-1])+'Z"/>'
    for i,y in enumerate(range(60,520,38)):
        g=1 if i%2 else -1;s+=f'<path transform="translate({tx(y)+g*4:.0f} {y}) rotate({-28 if g>0 else 208}) scale(.72)" d="{FL}" fill="{"#647f35" if i%3 else "#7d9a42"}"/>'
    C=['#c9b06a','#4f9a98','#c0504d','#7a62b8','#c96a8d','#c9b06a'];h=''
    for x,y,d in B:
        r=d/2;s+=f'<circle cx="{x}" cy="{y}" r="{r+9}" fill="#f2c038" opacity=".10"/><circle cx="{x}" cy="{y}" r="{r}" fill="#1f1a10" stroke="#f2c038" stroke-opacity=".8" stroke-width="1.800" stroke-dasharray="3 4"/>'+''.join(f'<path transform="translate({x} {y+r*.2}) rotate({a}) scale({d/64:.2f})" d="{FL}" fill="{c}"/>' for a,c in((-42,'#c2de72'),(222,'#a8c65a')))+f'<path d="M{x} {y+r*.2}V{y+r*.72}" stroke="#a8c65a" stroke-width="{d/16:.1f}"/>'
    for n,x,y,d in F:
        k=R.randint(4,6)
        for j in range(k):
            a=-90+(j-(k-1)/2)*34+R.uniform(-5,5);h+=f'<i style="left:{x}px;top:{y}px;width:{d*.36}px;height:{d*.23}px;margin-top:{-d*.115}px;transform:rotate({a}deg) translateX({d*.48}px) skewX(-6deg);background:linear-gradient(160deg,color-mix(in srgb,{R.choice(C)},#fff 20%),{C[(n+j)%6]})"></i>'
        h+=f'<b style="left:{x-d/2}px;top:{y-d/2}px;width:{d}px;height:{d}px"><u style="background-image:url(file://{A}f{n}.jpg)"></u><em style="width:{d*.46}px;height:{d*.46}px">{CAD(d*.3)}</em></b>'
    return FO+f'''svg.g{{position:absolute;inset:0}}i{{position:absolute;border-radius:100% 0 100% 0;transform-origin:0 50%}}b{{position:absolute;border-radius:50%;border:3px solid #f2c038;overflow:hidden;display:grid;place-items:center;box-shadow:0 5px 16px #000c;background:#241d10}}
u{{position:absolute;inset:-4px;background-size:cover;background-position:50% 30%;filter:brightness(.62) blur(1.6px)}}em{{position:relative;border-radius:50%;background:#f2c038;display:grid;place-items:center;box-shadow:0 2px 10px #000b}}body:before{{content:"";position:absolute;inset:0;background:radial-gradient(60% 60% at 50% 45%,#3d4a1f88,#2a2a1230 60%,#0000)}}
body:after{{content:"";position:absolute;inset:0;background:linear-gradient(#120e0b 0,#120e0b00 17%,#120e0b00 88%,#120e0bcc)}}</style><svg class="g" width="{W}" height="{H}"><defs><linearGradient id="t" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#7a5a22"/><stop offset=".5" stop-color="#6c7030"/><stop offset="1" stop-color="#8fae4a"/></linearGradient></defs>{s}</svg>{h}'''
def trailer():
    REEL='<svg viewBox="0 0 40 40" style="width:.82em;height:.82em;vertical-align:-.08em"><circle cx="20" cy="20" r="18" fill="currentColor"/><g fill="#2b0d0c"><circle cx="20" cy="20" r="3.400"/><circle cx="20" cy="9.500" r="5"/><circle cx="20" cy="30.500" r="5"/><circle cx="9.500" cy="20" r="5"/><circle cx="30.500" cy="20" r="5"/></g></svg>'
    def tela(n,pos,cls,mi=''):return f'<div class="t {cls}"><u style="background-image:url(file://{A}f{n}.jpg);background-position:{pos}"></u>{mi}<em>{CAD(50 if cls=="c" else 26)}</em><s></s></div>'
    meio=f'<div class="ab"><small>Uma produção</small><p>Pipoca<br><span>c{REEL}m Feijão</span></p></div>'
    return FO+f'''body:before{{content:"";position:absolute;inset:0;background:radial-gradient(55% 62% at 50% 46%,#8c2a2266,#3a141033 60%,#0000)}}
.t{{position:absolute;border-radius:22px;overflow:hidden;background:#1a0f0c;border:3px solid #6b5527;box-shadow:0 18px 40px #000c}}.t u{{position:absolute;inset:-8px;background-size:cover;filter:brightness(.5) blur(2px)}}
.t em{{position:absolute;left:50%;top:50%;translate:-50% -50%;border-radius:50%;background:#f2c038;display:grid;place-items:center;width:46px;height:46px;box-shadow:0 4px 18px #000b}}
.t s{{position:absolute;left:16px;right:16px;bottom:16px;height:5px;border-radius:3px;background:#fff3}}
.c{{left:205px;top:18px;width:230px;height:408px;border-color:#f2c038;z-index:3}}.c em{{width:88px;height:88px;top:57%}}.c s:before{{content:"";position:absolute;left:0;top:-4px;width:13px;height:13px;border-radius:50%;background:#f2c038}}
.l1{{left:86px;top:62px;width:180px;height:320px;rotate:-5deg;z-index:2}}.r1{{right:86px;top:62px;width:180px;height:320px;rotate:5deg;z-index:2}}.l1 em{{left:31%}}.r1 em{{left:69%}}
.l2{{left:-12px;top:108px;width:140px;height:250px;rotate:-10deg;opacity:.7}}.r2{{right:-12px;top:108px;width:140px;height:250px;rotate:10deg;opacity:.7}}.l2 em{{left:40%}}.r2 em{{left:60%}}.l2 em,.r2 em{{width:36px;height:36px}}.l2 em svg,.r2 em svg{{width:21px}}
.ab{{position:absolute;left:0;right:0;top:44px;text-align:center;color:#f6ead2}}.ab small{{font:800 19px/1 BC;letter-spacing:.06em;text-transform:uppercase;color:#f0dca6}}.ab p{{font:italic 800 42px/.94 BC;text-transform:uppercase;margin-top:8px;text-shadow:0 3px 12px #000}}.ab span{{color:#f2c038;white-space:nowrap}}</style>'''+tela(8,'50% 60%','l2')+tela(1,'50% 30%','r2')+tela(7,'50% 20%','l1')+tela(9,'20% 40%','r1')+tela(6,'50% 25%','c',meio)
if __name__=='__main__':
    with P() as p:
        b=p.chromium.launch()
        for nome,ht,h in(('arvore',arvore(),H),('trailer',trailer(),444)):
            open('tmp.html','w').write('<!doctype html><meta charset=utf-8>'+ht);g=b.new_page(viewport={'width':W,'height':h},device_scale_factor=2);g.goto('file://'+os.path.abspath('tmp.html'));g.wait_for_timeout(700);g.screenshot(path='tmp.png')
            Image.open('tmp.png').convert('RGB').save(f'arvore/vitrine-{nome}.webp',quality=80,method=6);print(nome,os.path.getsize(f'arvore/vitrine-{nome}.webp')//1024,'KB')
    os.remove('tmp.html');os.remove('tmp.png')
