# Abertura dos trailers: card real do site. uso: abertura.py I  (ou duas premissas: IR)
import json,sys,cv2,numpy as np
from playwright.sync_api import sync_playwright as P
d=json.load(open('prem.json'));F='/home/claude/pipocacomfeijao/public/fonts/'
h=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float);X=lambda v:'#%02x%02x%02x'%tuple(int(round(min(255,max(0,x)))) for x in v);B=np.array([40,38,34.])
def mx(c,k,o=B):return X(h(c)*k+o*(1-k))
CSS=open('c_m.html').read().split('body{')[0]
def reel(f):return f'<svg class=reel viewBox="0 0 40 40"><circle cx=20 cy=20 r=18 fill=currentColor /><g fill="{f}"><circle cx=20 cy=20 r=3.4 /><circle cx=20 cy=9.5 r=5 /><circle cx=20 cy=30.5 r=5 /><circle cx=9.5 cy=20 r=5 /><circle cx=30.5 cy=20 r=5 /></g></svg>'
def html(cod):
    cs=[d['P'][x][0] for x in cod[:2]];c=cs[0];e=cs[-1];tx=mx(c,.43,np.array([250,245,238.]))
    f=f'radial-gradient(circle at 96% 0,{mx(c,.69)},{mx(c,.48)} 78%)' if len(cs)==1 else f'linear-gradient(104deg,{mx(c,.5)} 0 80%,{mx(e,.6)} 69.2%)'
    ic=''.join(f'<svg viewBox="0 0 64 64" style="right:{58+(len(cs)-1-i)*186}px;--k:{mx(d["P"][x][0],.86,np.array([255,255,255.]))}">{d["I"][x]}</svg>' for i,x in enumerate(cod[:2]))
    b=f'linear-gradient(180deg,{mx(c,.34)},{mx(c,.21)} 32%,{mx(c,.12)} 62%,{mx(c,.07)})'
    return CSS+f'''body{{width:1500px;height:1380px}}.k{{position:absolute;left:130px;top:190px;width:1240px;height:1000px;border-radius:34px;overflow:hidden;border:5px solid #4d4334}}
.f{{height:290px;background:{f};position:relative}}.f p{{position:absolute;left:58px;top:88px;font:800 {118 if len(cs)==1 else 104}px/1 BC;letter-spacing:.03em;text-transform:uppercase;color:{tx}}}.f svg{{position:absolute;top:52px;width:176px;height:176px}}
.ln{{fill:none;stroke:var(--k);stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}}.ac{{fill:var(--k)}}.fl{{fill:#1c1a17;opacity:.55}}
.b{{height:710px;background:{b};padding:62px 0 0 62px}}.br{{display:block;width:1100px;height:38px;margin-top:22px;color:#f2c038}}.s{{font:italic 54px/1.2 FR;color:#eadcc0;margin-top:22px}}</style>
<div class=k><div class=f><p>Uma produção</p>{ic}</div><div class=b><div class=logo style="font-size:242px">Pipoca<span>C{reel(mx(c,.16))}m Feijão</span></div><svg class=br viewBox="0 0 300 14" preserveAspectRatio=none><path d="M4 9C60 4 150 2 296 6C220 8 120 10 30 12" fill=none stroke=currentColor stroke-width=3.2 stroke-linecap=round /></svg><p class=s>Critério na curadoria e caos na combinação</p></div></div>'''
def furos(n):
    Y=480;im=cv2.imread(n,-1);k=2;m=np.full((1380*k,1500*k),255,np.uint8)
    for x in np.arange(192,1320,46):cv2.circle(m,(int(x*k),Y*k),14*k,0,-1,cv2.LINE_AA)
    for x in(130,1370):cv2.circle(m,(x*k,Y*k),46*k,0,-1,cv2.LINE_AA)
    im[...,3]=(im[...,3]*(cv2.resize(m,(1500,1380),interpolation=cv2.INTER_AREA)/255.)).astype(np.uint8);a=im.copy();a[Y:]=0;c=im.copy();c[:Y]=0;return a,c
if __name__=='__main__':
    with P() as p:
        br=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=br.new_page(viewport={'width':1500,'height':1380})
        for cod in sys.argv[1:]:
            open('tmp.html','w').write(html(cod));g.goto('file://'+__import__('os').path.abspath('tmp.html'));g.wait_for_timeout(450);n=f'ab_{cod}.png';g.screenshot(path=n,omit_background=True)
            a,c=furos(n);cv2.imwrite(f'vin_s_{cod}.png',a);cv2.imwrite(f'vin_b_{cod}.png',c)
            M=cv2.getRotationMatrix2D((1370,480),3.0,1);M[1,2]-=40;s=cv2.warpAffine(a,M,(1500,1380),flags=cv2.INTER_CUBIC);o=np.full((1380,1500,3),(14,18,21),float)
            for q in(c,s):al=q[...,3:]/255.;o=o*(1-al)+q[...,:3]*al
            cv2.imwrite(f'fl_{cod}.png',o[60:1230])
