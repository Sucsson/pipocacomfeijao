import cv2,numpy as np,subprocess,sys
from multiprocessing import Pool
R='/home/claude/pipocacomfeijao/tools/videos/';W,H,F=1080,1920,30
b=5/12;q=60/92;E0=3.2;DR=13.58;AL=DR+12*q;TI=AL+2.9;D=28.7
S=[];t=E0
def add(f,d,k,a=None):
    global t
    S.append(dict(f=R+f,a=t,b=t+d,k=k,p=a));t+=d
A='video11/img/';O='video8/img/'
add(A+'06.jpg',3*b,'in',(.5,.235,.34));add(A+'03b.jpg',2*b,'in',(.5,.36,.22));add(O+'05-achados.jpg',1.5*b,'in',(.33,.27,.2));add(A+'02.jpg',1.5*b,'in',(.6,.5,.26))
add(A+'09.jpg',4*b,'whip');add(A+'11.jpg',4*b,'in',(.53,.33,.5))
add(A+'10.jpg',3*b,'bola',(665,753,2.0,2.5));add(A+'01.jpg',2*b,'bola',(470,657,1.34,1.62));add(O+'06-ferramentas.jpg',1.5*b,'bola',(468,846,1.30,1.62));add(O+'11-valvula.jpg',1.5*b+.38,'crash',(600,706,1.47,9.))
t=DR
add(A+'extra-palhaco.jpg',2*q,'sai',(458,327));add(A+'05.jpg',q,'in',(.48,.4,.2));add(A+'12.jpg',2*q,'rosto');add(O+'07-coadjuvante.jpg',q,'in',(.7,.4,.2));add(A+'04.jpg',q,'in',(.5,.3,.2));add(A+'08.jpg',q,'in',(.35,.6,.25))
for f in(A+'07.jpg',O+'04-lanchonete.jpg',O+'03-parede.jpg',A+'03.jpg',O+'12-plateia.jpg','video4/arte/9-plateia.jpg',O+'08-carro-no-palco.jpg','video10/img/05.jpg'):add(f,q/2,'in',(.5,.38,.3))
add(A+'13.jpg',TI-AL,'alg')
DX,DY=np.meshgrid(np.arange(W,dtype=np.float32)-W/2,np.arange(H,dtype=np.float32)-H/2);r=np.sqrt(DX**2+DY**2)/H
vg=(1-.42*np.clip((DX/W)**2*1.5+(DY/H)**2*1.5,0,1))[...,None]
import os
COR=os.environ.get('COR','I')
C={}
def im(f):
    if f not in C:
        if len(C)>3:C.clear()
        C[f]=cv2.imread(f)
    return C[f]
def sm(x):x=min(1,max(0,x));return x*x*(3-2*x)
def L(a,c,k):return a+(c-a)*k
def cam(I,x,y,s,dx=0,dy=0,z=0):
    h,w=I.shape[:2];s=max(s,W/w,H/h);hw,hh=W/2/s,H/2/s
    cx=min(max(x-dx/s,hw),w-hw);cy=min(max(y-dy/s,hh),h-hh)
    k=s*(1+z*(np.minimum(r,.58)-.58))if z else s
    return cv2.remap(I,(cx+DX/k).astype(np.float32),(cy+DY/k).astype(np.float32),cv2.INTER_LINEAR if s>1.6 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def shot(s,t):
    I=im(s['f']);h,w=I.shape[:2];c=max(W/w,H/h);u=t-s['a'];p=min(1,u/(s['b']-s['a']));P=.11*np.exp(-11*u);k=s['k'];a=s['p']
    if k=='in':
        g=c*(1.04+a[2]*p+P);return cam(I,a[0]*w,a[1]*h,g,(a[0]-.5)*W*.9,(a[1]-.5)*H*.9,.16)
    if k=='whip':
        m=sm((p-.44)/.12);return cam(I,L(.26,.74,m)*w,L(.33,.26,m)*h,c*(L(1.62,1.72,m)+.12*p+P),0,-120)
    if k in('bola','crash'):
        if k=='bola':g=L(a[2],a[3],p**1.3)*(1+P*.5);f=cam(I,a[0],a[1],g,0,-100);return f
        d=1.5*b;v=min(1,u/d);g=a[2]*(1+P*.5)*(a[3]/a[2])**(v**2.6);f=cam(I,a[0],a[1],g,0,-100*(1-v**2));x=sm((v-.86)/.14)
        return f*(1-x)+np.float32([16,14,150])*x*(1-.55*sm((u-d)/.35))
    if k=='sai':
        v=1-np.exp(-u*7.5);g=c*np.exp(L(np.log(9.),np.log(1.06),v))*(1+.05*p);m=sm(v*1.1);f=cam(I,a[0],a[1],g,0,-40)
        x=max(0,1-u/.1);return f*(1-x)+np.float32([40,40,225])*x
    if k=='rosto':
        if p<.5:return cam(I,.5*w,.215*h,c*(2.1+.5*p+P))
        v=(p-.5)*2;return cam(I,.5*w,.45*h,c*(1.04+.16*v+.11*np.exp(-9*v)))
    if k=='alg':return cam(I,.5*w,.56*h,c*(1.10+.20*p+.2*np.exp(-9*u)),0,0,.1)
def blur(s,t):
    u=t-s['a'];n=1
    if s['k']=='whip' and .4<u/(s['b']-s['a'])<.6:n=15
    if s['k']=='crash' and u>.3 and u<.66:n=13
    if s['k']=='sai' and u<.45:n=15
    return shot(s,t) if n==1 else sum(shot(s,max(s['a'],t-j/n/F*.8)) for j in range(n))/n
T={k:cv2.imread(f't_{k}.png',-1).astype(np.float32) for k in 'abc'};VS,VB=[cv2.imread(f'vin_{k}_{COR}.png',-1) for k in 'sb']
sala=cv2.imread(R+'assets/sala_cinema_base.png').astype(np.float32);fund=cv2.imread(R+'assets/fundo_pergunta_cinema.png').astype(np.float32)
Q=np.float32([[280,404],[1015,319],[1025,998],[280,1001]])
def ov(f,t,a,z=1,dy=0):
    if a<=0:return f
    if z!=1 or dy:t=cv2.warpAffine(t,np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)+dy]]),(W,H))
    m=t[...,3:]/255*a;return f*(1-m)+t[...,:3]*m
FAM={11:('video11/img/14-capa.jpg',.5,.31,1.0),9:('video9/img/12.jpg',.5,.27,1.0),1:('truman/arte/camera.png',.5,.25,1.0),10:('video10/img/13.jpg',.5,.19,1.0),7:('video7/arte/06_conta_desce.png',.5,.16,1.0),8:('video8/img/10-capa.jpg',.5,.55,1.15),6:('/home/claude/vis/six.jpg',.5,.4,1.0)}
def _fam(n):
    f,x,y,z=FAM[n];I=cv2.imread(f if f[0]=='/' else R+f);h,w=I.shape[:2];g=max(1500/w,1380/h)*z
    M=np.float32([[g,0,0],[0,g,0]]);ox=min(max(x*w*g-750,0),w*g-1500);oy=min(max(y*h*g-300,0),h*g-1380);M[:,2]=(-ox,-oy);a=cv2.warpAffine(I,M,(1500,1380),flags=cv2.INTER_CUBIC).astype(np.float32)
    yy=np.mgrid[0:1380,0:1500][0][...,None]/1380.;return a*(.80-.50*np.clip((yy-.36)/.3,0,1))
AR=_fam(int(os.environ.get('FAMI','11')));KS=.74;KM=np.float32([[KS,0,750*(1-KS)],[0,KS,548-190*KS]])
def vinh(t):
    f=sala.copy();on=sm((t-.25)/.25)*(1-.25*(np.sin(t*47)>.86)*(t<.9));M0=cv2.getPerspectiveTransform(np.float32([[0,0],[1500,0],[1500,1380],[0,1380]]),Q)
    lu=AR
    pz=1+.05*sm(t/3);Z=np.float32([[pz,0,750*(1-pz)],[0,pz,330*(1-pz)],[0,0,1]]);me=cv2.warpPerspective(np.ones((1380,1500),np.float32),M0,(W,H))[...,None]*on;f=f*(1-me)+cv2.warpPerspective(lu,M0@Z,(W,H),flags=cv2.INTER_AREA)*me
    rs=sm((t-1.25)/.16);cm=np.zeros((H,W,1),np.float32)
    for V,dy,ro in((VB,26*rs,.5*rs),(VS,-64*rs,3.4*rs)):
        m=cv2.getRotationMatrix2D((1370,480),ro,1);m[1,2]+=dy;m=(KM@np.vstack([m,[0,0,1]]))[:2];v=cv2.warpPerspective(cv2.warpAffine(V,m,(1500,1380),flags=cv2.INTER_AREA),M0,(W,H),flags=cv2.INTER_AREA).astype(np.float32)
        al=v[...,3:]/255*on;f=f*(1-al)+v[...,:3]*al;cm=np.maximum(cm,al)
    hz=np.exp(-(((DX-110)/420)**2+((DY+265)/420)**2))[...,None];f+=hz*np.float32([6,13,20])*on*(1-cm)
    x=sm((t-2.45)/.75);z=1.03+.31*sm(t/2.2)+5*x**3;cx,cy=L(575,650,sm(t/2)),L(860,710,sm(t/2)+0)
    cx=min(max(cx,540/z),W-540/z);cy=min(max(cy,960/z),H-960/z)
    f=cv2.warpAffine(f,np.float32([[z,0,540-cx*z],[0,z,960-cy*z]]),(W,H),flags=cv2.INTER_CUBIC);f=f*sm(t/.3)
    return f*(1-sm((t-3.0)/.2))
def quadro(i):
    t=i/F
    if t<E0:f=vinh(t)
    elif t<TI:
        s=[s for s in S if s['a']<=t+1e-6][-1];f=blur(s,t)
        if t>=DR:
            u=t-s['a'];sh=(16 if s['k']!='alg' else 24)*np.exp(-13*u);f=cv2.warpAffine(f,np.float32([[1,0,sh*np.sin(t*90)],[0,1,sh*np.cos(t*77)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        g=f.mean(2,keepdims=True);sa=.88 if t<DR-4 else 1.12;f=g+(f-g)*sa;f=f*vg*1.06
        if 0<=t-AL<.07:f+=60
        if t>TI-.5:f*=1-sm((t-TI+.5)/.4)
    else:
        u=t-TI;f=fund*1.9*vg*(1-np.clip((DY+960-1330)/220,0,1))[...,None];f*=sm(u/.1);f=ov(f,T['b'],sm(u/.07),1+.30*np.exp(-16*u)+.012*u);f=ov(f,T['a'],sm((u-.5)/.4));f=ov(f,T['c'],sm((u-1.1)/.5))
        if u<.1:f+=90*(1-u/.1)
        f*=1-sm((t-D+.5)/.45)
    f=f if t<E0 else (f-128)*1.06+128;n=cv2.resize(np.random.default_rng(i).normal(0,4,(H//2,W//2)).astype(np.float32),(W,H))
    return np.clip(f+n[...,None],0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    if len(sys.argv)>1:
        for x in sys.argv[1:]:cv2.imwrite(f'q_{float(x):05.2f}.png',cv2.resize(np.frombuffer(quadro(int(float(x)*F)),np.uint8).reshape(H,W,3),(324,576)))
        sys.exit()
    print('DR',DR,'AL',AL,'TI',TI,[round(s['a'],2) for s in S])
    cv2.setNumThreads(1);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','24','-preset','medium','-maxrate','7M','-bufsize','11M','-pix_fmt','yuv420p','m2.mp4'],stdin=subprocess.PIPE)
    with Pool() as k:
        for x in k.imap(quadro,range(int(D*F)),chunksize=6):p.stdin.write(x)
    p.stdin.close();p.wait()
