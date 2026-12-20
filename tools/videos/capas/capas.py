import cairocffi as cairo, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=760,620
def surf(): 
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); return s,cairo.Context(s)
def to_np(s):
    a=np.ndarray((H,W,4),np.uint8,s.get_data()).copy(); return a[:,:,:3]  # BGR order (cairo is BGRA little endian)

def tela1():
    s,c=surf()
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.20,.22,.24); g.add_color_stop_rgb(.62,.13,.14,.16); g.add_color_stop_rgb(.62,.17,.15,.13); g.add_color_stop_rgb(1,.09,.08,.07)
    c.set_source(g); c.paint()
    # canto da parede
    c.set_source_rgba(0,0,0,.35); c.move_to(250,0); c.line_to(250,385); c.line_to(0,560); c.set_line_width(3); c.stroke()
    c.move_to(250,385); c.line_to(W,385); c.stroke()
    # janela de luz na parede
    lg=cairo.RadialGradient(470,200,10,470,200,330); lg.add_color_stop_rgba(0,1,.95,.8,.22); lg.add_color_stop_rgba(1,1,.95,.8,0); c.set_source(lg); c.paint()
    # pilhas de cartões no chão
    import random; random.seed(4)
    for bx,by,n in [(330,470,9),(420,500,13),(530,460,7),(610,520,11)]:
        for i in range(n):
            x=bx+random.uniform(-6,6); y=by-i*7
            c.save(); c.translate(x,y); c.rotate(random.uniform(-.12,.12))
            c.rectangle(-40,-14,80,28); c.set_source_rgb(.93,.90,.82); c.fill_preserve(); c.set_source_rgba(0,0,0,.25); c.set_line_width(1); c.stroke()
            c.set_source_rgba(.75,.15,.12,.8); c.rectangle(20,-10,14,12); c.fill(); c.restore()
    # câmera no teto (canto direito)
    c.save(); c.translate(560,175); c.scale(1.25,1.25)
    c.set_source_rgb(.55,.56,.58); c.rectangle(25,-140,18,150); c.fill()
    c.rotate(.42)
    gr=cairo.LinearGradient(0,-35,0,35); gr.add_color_stop_rgb(0,.86,.87,.88); gr.add_color_stop_rgb(1,.48,.49,.52)
    c.set_source(gr); c.rectangle(-150,-34,190,68); c.fill()
    c.set_source_rgb(.15,.15,.17); c.rectangle(-175,-28,30,56); c.fill()
    c.set_source_rgb(.05,.06,.08); c.arc(-176,0,22,0,2*math.pi); c.fill()
    c.set_source_rgba(.4,.6,.9,.5); c.arc(-182,-6,7,0,2*math.pi); c.fill()
    # luz vermelha
    rg=cairo.RadialGradient(-110,-18,0,-110,-18,60); rg.add_color_stop_rgba(0,1,.15,.1,.9); rg.add_color_stop_rgba(1,1,.1,.1,0)
    c.set_source(rg); c.arc(-110,-18,60,0,2*math.pi); c.fill()
    c.set_source_rgb(1,.25,.2); c.arc(-110,-18,7,0,2*math.pi); c.fill()
    c.restore()
    a=to_np(s)
    # tom de vigilância + linhas
    a=cv2.addWeighted(a,0.85,np.full_like(a,(70,60,30)),0.15,0)
    a[::4]=(a[::4]*0.82).astype(np.uint8)
    return a

def tela2():
    s,c=surf()
    # esquerda: novela (quente)
    g=cairo.LinearGradient(0,0,W/2,H); g.add_color_stop_rgb(0,.45,.22,.08); g.add_color_stop_rgb(1,.18,.08,.03)
    c.set_source(g); c.rectangle(0,0,W/2,H); c.fill()
    # TV de tubo
    c.save(); c.translate(190,330)
    c.set_source_rgb(.36,.22,.12); rr(c,-150,-120,300,230,26); c.fill()
    c.set_source_rgb(.08,.06,.05); rr(c,-125,-98,205,185,30); c.fill()
    tg=cairo.RadialGradient(-22,-5,5,-22,-5,130); tg.add_color_stop_rgb(0,.98,.72,.35); tg.add_color_stop_rgb(1,.55,.25,.1)
    c.set_source(tg); rr(c,-113,-86,181,161,26); c.fill()
    for k in range(3): c.set_source_rgb(.85,.7,.45); c.arc(115,-60+k*45,11,0,2*math.pi); c.fill()
    c.set_source_rgb(.25,.15,.08); c.set_line_width(7); c.move_to(-60,-120); c.line_to(-110,-200); c.move_to(-20,-120); c.line_to(40,-205); c.stroke()
    c.set_source_rgb(.3,.18,.1); c.rectangle(-120,110,22,40); c.fill(); c.rectangle(98,110,22,40); c.fill()
    heart(c,-22,-10,46,(1,1,1,.85))
    c.restore()
    # direita: dorama (noite de Seul)
    g=cairo.LinearGradient(W/2,0,W,H); g.add_color_stop_rgb(0,.20,.10,.32); g.add_color_stop_rgb(1,.06,.04,.14)
    c.set_source(g); c.rectangle(W/2,0,W/2,H); c.fill()
    import random; random.seed(7)
    for i in range(60):
        c.set_source_rgba(1,1,1,random.uniform(.2,.7)); c.arc(random.uniform(W/2,W),random.uniform(0,250),random.uniform(.8,2),0,7); c.fill()
    x=W/2
    while x<W:
        w=random.uniform(30,60); h=random.uniform(120,330)
        c.set_source_rgb(.09,.06,.16); c.rectangle(x,H-h,w,h); c.fill()
        for yy in range(int(H-h+12),H-10,18):
            for xx in range(int(x+6),int(x+w-8),12):
                if random.random()<.45: c.set_source_rgba(1,.75,.85,.7); c.rectangle(xx,yy,5,7); c.fill()
        x+=w+random.uniform(2,8)
    # torre
    c.set_source_rgb(.12,.08,.2); c.rectangle(590,170,10,300); c.fill(); c.arc(595,190,18,0,7); c.fill()
    # celular com coração
    c.save(); c.translate(570,340)
    c.set_source_rgb(.06,.05,.08); rr(c,-70,-130,140,260,22); c.fill()
    pg=cairo.LinearGradient(0,-115,0,115); pg.add_color_stop_rgb(0,1,.45,.62); pg.add_color_stop_rgb(1,.55,.2,.6)
    c.set_source(pg); rr(c,-60,-118,120,236,14); c.fill()
    heart(c,0,-5,48,(1,1,1,.95))
    c.restore()
    # divisória
    c.set_source_rgb(.91,.76,.29); c.rectangle(W/2-3,0,6,H); c.fill()
    return to_np(s)

def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def heart(c,x,y,s,col):
    c.save(); c.translate(x,y); c.scale(s/40,s/40)
    c.move_to(0,15); c.curve_to(-40,-10,-20,-40,0,-20); c.curve_to(20,-40,40,-10,0,15); c.close_path()
    c.set_source_rgba(*col); c.fill(); c.restore()

QUAD=np.float32([[280,396],[1013,318],[1027,1000],[281,998]])
def monta(base,tela,sessao,selo,l1,l2,saida):
    im=cv2.imread(base)
    # apaga selo e título (inpaint)
    m=np.zeros(im.shape[:2],np.uint8)
    m[190:258,400:680]=255; m[112:162,185:425]=255; m[1045:1232,115:965]=255
    im=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
    # cabeçalho: cobre "SESSÃO 003" e regrava
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),QUAD)
    t=cv2.warpPerspective(tela,M,(1080,1920)); mk=cv2.warpPerspective(np.full((H,W),255,np.uint8),M,(1080,1920))
    mk=cv2.GaussianBlur(mk,(3,3),0)[...,None]/255.0
    im=(im*(1-mk)+t*mk).astype(np.uint8)
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(p)
    # sessão
    fb=ImageFont.truetype('Barlow800.ttf',34)
    sp(d,(193,118),sessao,fb,(232,210,170),9.6)
    # selo
    fs=ImageFont.truetype('Barlow800.ttf',30)
    tw=spw(d,selo,fs,3)+56; x0=540-tw//2
    d.rounded_rectangle([x0,196,x0+tw,251],8,fill=(240,196,61))
    sp(d,(x0+28,205),selo,fs,(40,26,10),3)
    # títulos com sombra
    f1=fit(d,l1,'Fraunces800.ttf',54,850); f2=fit(d,l2,'Fraunces800.ttf',70,760)
    sh=Image.new('RGBA',p.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
    w1=d.textlength(l1,font=f1); ds.text((540-w1/2+3,1052+4),l1,font=f1,fill=(0,0,0,220))
    sh=sh.filter(ImageFilter.GaussianBlur(4)); p.paste(sh,(0,0),sh); d=ImageDraw.Draw(p)
    d.text((540-w1/2,1052),l1,font=f1,fill=(246,236,214))
    w2=d.textlength(l2,font=f2); b=f2.getbbox(l2)
    d.rectangle([540-w2/2-28,1130,540+w2/2+28,1225],fill=(186,30,36))
    d.text((540-w2/2,1177-(b[1]+b[3])/2),l2,font=f2,fill=(255,255,255))
    p.save(saida)
def spw(d,t,f,s): return sum(d.textlength(ch,font=f)+s for ch in t)-s
def sp(d,xy,t,f,col,s):
    x,y=xy
    for ch in t: d.text((x,y),ch,font=f,fill=col); x+=d.textlength(ch,font=f)+s
def fit(d,t,font,size,maxw):
    while True:
        f=ImageFont.truetype(font,size)
        if d.textlength(t,font=f)<=maxw: return f
        size-=2

monta('capa3.png',tela1(),'SESSÃO 001','NÃO É FICÇÃO','Ele viveu O Show de Truman','De Verdade','capa-video-1.png')
monta('capa3.png',tela2(),'SESSÃO 002','POR QUÊ?','Por que o Brasil trocou','A Novela pelo Dorama','capa-video-2.png')

def corta(src,box,size):
    im=cv2.imread(src)[box[1]:box[3],box[0]:box[2]]
    return cv2.resize(im,size,interpolation=cv2.INTER_AREA)
def tela1b():
    return cv2.imread('s1.png')
def tela2b():
    L=corta('fr2/t0.5.png',(234,330,847,1330),(380,620))
    R=corta('fr2/ri.png',(234,330,847,1330),(380,620))
    a=np.hstack([L,R]); a[:,377:383]=(74,193,232)
    return a
monta('capa3.png',tela1b(),'SESSÃO 001','NÃO É FICÇÃO','Ele viveu O Show de Truman','De Verdade','capa-video-1.png')
monta('capa3.png',tela2b(),'SESSÃO 002','POR QUÊ?','O Brasil trocou a novela','Pelo Dorama','capa-video-2.png')
