# Recorta os trechos da gravação de tela do André (celular, 2532x1170 @60) para janelas 1224x900 a 30 qps.
import cv2,subprocess,numpy as np,sys
C={ # nome: (gravação, início, fim, foco x)
 'av_caos':(1,1.15,3.6,.5),'av_loki':(1,28.2,30.6,.52),'av_surra':(1,31.25,38.7,.52),
 'nl_mesa':(6,14.6,17.5,.74),'nl_grita':(6,28.3,30.6,.5),'nl_apres':(6,124.55,128.3,.5),   # foco à direita: o logo do canal que postou fica fora do corte
 'dl_banda1':(2,0,1.4,.45),'dl_banda2':(2,3.45,4.2,.45),'dl_duelo':(2,4.65,17.75,.52),
 'pl_time':(5,7.35,9.85,.45),'pl_bomb':(4,18.75,21.45,.45),'pl_rega':(5,3.35,4.1,.5),
 'pl_tv':(5,26.07,28.32,.5),'pl_casa':(5,28.4,29.95,.5),'pl_carro':(5,52.5,54.05,.5),'pl_moca':(5,55.0,56.5,.45),'pl_beijo':(5,61.1,61.85,.5),'pl_olha':(5,71.0,71.62,.55),'pl_rosa':(5,71.9,72.7,.5)}
for n,(k,a,b,fx) in C.items():
    if len(sys.argv)>1 and not n.startswith(sys.argv[1]): continue      # python3 cortes8.py nl_  recorta só esses
    c=cv2.VideoCapture(f'cl/c{k}.mp4');c.set(0,(a+b)/2*1000);_,f=c.read();H,W=f.shape[:2]
    acc=np.zeros((H,W),np.uint8)
    for t in np.linspace(a,b-.05,8):
        c.set(0,t*1000);ok,f=c.read()
        if ok and f.shape[:2]==(H,W): acc=np.maximum(acc,f.max(2))
    m=acc>24; xs=np.where(m.mean(0)>.25)[0]; ys=np.where(m.mean(1)>.25)[0]; x0,x1,y0,y1=xs[0]+4,xs[-1]-4,ys[0]+3,ys[-1]-3
    x0,x1,y0,y1=(397,2139,3,1165) if k==5 else (106,2425,97,1069) if k==6 else (x0,x1,y0,y1); w,h=x1-x0,y1-y0; cw=min(w,int(h*1.36)); X=int(x0+min(max(fx*w-cw/2,0),w-cw)); cw=cw//2*2;h=h//2*2
    if n=='pl_time': X,y0,cw,h=X+int(.115*cw),y0+int(.272*h),int(.728*cw)//2*2,int(.728*h)//2*2     # corta a faixa do ginásio: ela mostra o nome do filme em mistério
    print(n,(W,H),(x0,y0,w,h),'->',cw,h)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',f'cl/c{k}.mp4','-an','-vf',f'fps=30,crop={cw}:{h}:{X}:{y0},scale=1224:900:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'seg/{n}.mp4'],check=True)
