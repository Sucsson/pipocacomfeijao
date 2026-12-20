exec(open('capas.py').read().split("monta('capa3.png',tela1()")[0])
def corta(src,box,size):
    im=cv2.imread(src)[box[1]:box[3],box[0]:box[2]]
    return cv2.resize(im,size,interpolation=cv2.INTER_AREA)
Minv=cv2.getPerspectiveTransform(QUAD,np.float32([[0,0],[W,0],[W,H],[0,H]]))
t3=cv2.warpPerspective(cv2.imread('capa3.png'),Minv,(W,H))
L=corta('fr2/t0.5.png',(234,330,847,1330),(380,620)); R=corta('fr2/ri.png',(234,330,847,1330),(380,620))
t2=np.hstack([L,R]); t2[:,377:383]=(74,193,232)
t1=cv2.imread('s1.png')

def monta2(tela,sessao,selo,l1,l2,saida):
    im=cv2.imread('capa3.png')
    m=np.zeros(im.shape[:2],np.uint8)
    m[190:258,400:680]=255; m[112:162,185:425]=255; m[1045:1232,115:965]=255
    im=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),QUAD)
    t=cv2.warpPerspective(tela,M,(1080,1920)); mk=cv2.warpPerspective(np.full((H,W),255,np.uint8),M,(1080,1920))
    mk=cv2.GaussianBlur(mk,(3,3),0)[...,None]/255.0
    im=(im*(1-mk)+t*mk).astype(np.uint8)
    # escurece a faixa do título para leitura
    g=np.zeros((1920,1,1),np.float32); 
    for y in range(1000,1400): g[y]=0.55*math.sin(math.pi*(y-1000)/400)
    im=(im*(1-g)).astype(np.uint8)
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(p)
    fb=ImageFont.truetype('Barlow800.ttf',34); sp(d,(193,118),sessao,fb,(232,210,170),9.6)
    # selo logo abaixo da tela
    fs=ImageFont.truetype('Barlow800.ttf',36)
    tw=spw(d,selo,fs,3)+60; x0=540-tw//2; y0=1030
    d.rounded_rectangle([x0,y0,x0+tw,y0+60],9,fill=(240,196,61)); sp(d,(x0+30,y0+9),selo,fs,(40,26,10),3)
    f1=fit(d,l1,'Fraunces800.ttf',80,1000); f2=fit(d,l2,'Fraunces800.ttf',118,940)
    y1=1112; w1=d.textlength(l1,font=f1)
    sh=Image.new('RGBA',p.size,(0,0,0,0)); ds=ImageDraw.Draw(sh); ds.text((540-w1/2+3,y1+4),l1,font=f1,fill=(0,0,0,230))
    sh=sh.filter(ImageFilter.GaussianBlur(5)); p.paste(sh,(0,0),sh); d=ImageDraw.Draw(p)
    d.text((540-w1/2,y1),l1,font=f1,fill=(246,236,214))
    b1=f1.getbbox(l1); top2=y1+b1[3]+22
    w2=d.textlength(l2,font=f2); b=f2.getbbox(l2); hb=b[3]-b[1]+44
    d.rectangle([540-w2/2-30,top2,540+w2/2+30,top2+hb],fill=(186,30,36))
    d.text((540-w2/2,top2+22-b[1]),l2,font=f2,fill=(255,255,255))
    p.save(saida); print(saida,f1.size,f2.size,top2+hb)
monta2(t1,'SESSÃO 001','NÃO É FICÇÃO','Ele viveu O Show de Truman','De Verdade','n1.png')
monta2(t2,'SESSÃO 002','POR QUÊ?','O Brasil trocou a novela','Pelo Dorama','n2.png')
monta2(t3,'SESSÃO 003','VOCÊ LEMBRA?','A frase mais famosa do cinema','Nunca Foi Dita','n3.png')
tiles=[Image.open(f).convert('RGB').crop((0,240,1080,1680)).resize((260,347),Image.LANCZOS) for f in ['n1.png','n2.png','n3.png']]
c=Image.new('RGB',(788,347),(255,255,255))
for i,t in enumerate(tiles): c.paste(t,(i*264,0))
c.save('grade2.png')
full=Image.new('RGB',(1080,640)); [full.paste(Image.open(f).resize((360,640)),(i*360,0)) for i,f in enumerate(['n1.png','n2.png','n3.png'])]; full.save('full2.jpg')
