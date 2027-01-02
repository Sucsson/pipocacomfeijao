import cv2,numpy as np,subprocess,sys,os
from multiprocessing import Pool
os.environ.setdefault('COR','I');os.environ.setdefault('FAMI','11')
import v2;from v2 import vinh,sm,ov,T,fund,DX,DY,r,W,H,F
P='/home/claude/z/toni/';E0=3.2;S=[];t=E0
def add(n,d,z0,z1,x=.5,y=.5,tx=0,ty=0,k='mov'):
    global t;S.append(dict(n=n,a=t,b=t+d,z0=z0,z1=z1,x=x,y=y,tx=tx,ty=ty,k=k));t+=d
b=.43
add('olhar',4*b,1.02,1.13,.5,.32,0,8)
add('celular',3*b,1.02,1.14,.45,.45,-18,0)
add('assinam',3*b,1.02,1.18,.45,.42,0,-10)
add('plateia',3*b,1.02,1.20,.5,.45,0,0)
add('bola',4*b,1.0,1.28,.5,.68,0,-24)
add('foto',4*b,1.30,1.0,.52,.38,0,0,'sai')
add('dente',4*b,1.02,1.24,.55,.74,26,0)
add('aperto',3*b,1.04,1.18,.5,.36,0,6)
RJ=t
for n,z,x,y,d in [('assinam',2.6,.38,.42,b),('bola',2.1,.5,.66,b),('olhar',2.3,.5,.26,b),('dente',2.3,.58,.80,b),('foto',2.3,.52,.93,b),('celular',2.5,.75,.58,b/2),('dente',3.1,.60,.80,b/2),('aperto',2.6,.5,.26,b/2),('bola',3.0,.5,.66,b/2),('plateia',2.3,.5,.9,b/2),('olhar',3.0,.42,.26,b/2)]:add(n,d,z,z*1.12,x,y)
PA=t;add('aperto',1.9,1.75,2.15,.5,.38,0,0,'seg')
RI=t;add('riso',2.0,1.02,1.25,.5,.36,0,0,'ri')
TI=t;FI=TI+2.5;D=FI+2.9
C={}
def im(n):
    if n not in C:
        if len(C)>2:C.clear()
        I=cv2.resize(cv2.imread(P+n+'_7.png'),(W,H),interpolation=cv2.INTER_LANCZOS4);I=cv2.addWeighted(I,1.45,cv2.GaussianBlur(I,(0,0),2.2),-.45,0)
        d=cv2.imread(P+n+'_7_d.png',0);C[n]=(I,(d/255.).astype(np.float32) if d is not None else np.full((H,W),.5,np.float32))
    return C[n]
X0=DX+W/2;Y0=DY+H/2
def cena(s,t,ex=0):
    I,d=im(s['n']);p=min(1,max(0,(t-s['a'])/(s['b']-s['a'])));u=t-s['a'];e=p if s['k']!='sai' else 1-(1-sm(p*1.15))**1.2
    z=s['z0']+(s['z1']-s['z0'])*e+ex;cx,cy=s['x']*W,s['y']*H;hw,hh=W/2/z,H/2/z
    fx,fy=min(max(cx,hw),W-hw),min(max(cy,hh),H-hh)
    mx=fx+DX/z;my=fy+DY/z;q=cv2.remap(d,mx.astype(np.float32),my.astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
    k=(q-.45);a=.075*(e-.5)*(1 if s['k']!='sai' else -1.4)          # o que está perto anda mais que o fundo
    mx=mx-(mx-fx)*k*a*1.6-s['tx']*(e-.5)*k*2;my=my-(my-fy)*k*a*1.6-s['ty']*(e-.5)*k*2
    o=cv2.remap(I,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if s['n'] in('plateia','foto'):g=o.mean(2,keepdims=True);o=o*.62+g*np.float32([1.14,.86,1.02])*.38     # aproxima da cor da premissa
    return o
def quadro(i):
    t=i/F
    if t<E0:f=vinh(t)
    elif t<TI:
        s=[s for s in S if s['a']<=t+1e-6][-1];u=t-s['a'];pu=.05*np.exp(-12*u)
        if s['k']=='seg':pu+=.006*np.sin(t*52)*sm(u/1.6)*1.5
        if s['k']=='ri':pu=.22*np.exp(-9*u)
        f=cena(s,t,pu)
        if t>=RJ and s['k']!='seg':
            sh=(14 if s['k']=='mov' else 26)*np.exp(-12*u);f=cv2.warpAffine(f,np.float32([[1,0,sh*np.sin(t*90)],[0,1,sh*np.cos(t*77)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        g=f.mean(2,keepdims=True);sa=.9 if t<RJ else 1.12;f=(g+(f-g)*sa)*v2.vg*1.07
        if s['k']=='seg':f*=1-.25*sm(u/1.5)*np.clip(r*1.8,0,1)[...,None]
        if s['k']=='ri' and u<.09:f+=70*(1-u/.09)
        if t>TI-.06:f*=.25
    elif t<FI:
        u=t-TI;f=fund*1.9*v2.vg*(1-np.clip((DY+960-1330)/220,0,1))[...,None];f=f*sm(u/.1);f=ov(f,T['b'],sm(u/.07),1+.30*np.exp(-16*u)+.012*u);f=ov(f,T['a'],sm((u-.45)/.35))
        if u<.1:f+=90*(1-u/.1)
        f*=1-sm((t-FI+.3)/.28)
    else:
        u=t-FI;f=cena(dict(n='camarim',a=FI,b=D,z0=1.0,z1=1.16,x=.5,y=.5,tx=0,ty=0,k='mov'),t)*v2.vg*1.03*sm(u/.5)*(1-sm((t-D+.6)/.5))
    if t>=E0:f=(f-128)*1.05+128 if t<FI else f
    n=cv2.resize(np.random.default_rng(i).normal(0,4.2,(H//2,W//2)).astype(np.float32),(W,H))
    return np.clip(f+n[...,None],0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    print('RJ',RJ,'PA',PA,'RI',RI,'TI',TI,'FI',FI,'D',D)
    if len(sys.argv)>1:
        A=[cv2.resize(np.frombuffer(quadro(int(float(x)*F)),np.uint8).reshape(H,W,3),(270,480)) for x in sys.argv[1:]]
        while len(A)%7:A.append(A[0]*0)
        cv2.imwrite('q.png',np.vstack([np.hstack(A[i:i+7]) for i in range(0,len(A),7)]));sys.exit()
    cv2.setNumThreads(1);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','23','-preset','medium','-maxrate','9M','-bufsize','14M','-pix_fmt','yuv420p','m.mp4'],stdin=subprocess.PIPE)
    with Pool(2) as k:
        for x in k.imap(quadro,range(int(D*F)),chunksize=6):p.stdin.write(x)
    p.stdin.close();p.wait()
