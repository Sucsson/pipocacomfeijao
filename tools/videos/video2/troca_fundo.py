import sys, math, subprocess, numpy as np, cv2
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos/video2')
from fundo_arena import fundo_arena
W,H,FPS=1080,1920,30
SRC='v22.mp4'; OUT='v23.mp4'
HITS=[0.0,1.3,2.2,2.87,6.5]
END_G, END_X = 9.95, 10.25     # fim do gancho / fim da fusão com o cinema
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.55*np.clip(((xx-540)/700)**2+((yy-900)/1200)**2,0,1))[...,None]
G=np.exp(-(((xx-540)/600)**2+((yy-760)/700)**2))[...,None]
def fundo_old(t):
    b=np.array([14,11,12],np.float32)*1.6+G*np.array([20,28,70],np.float32)*(0.6+0.2*math.sin(t*1.3))
    return np.clip(b*VIG,0,255)*0.82
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',SRC,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SRC,
    '-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
K=np.ones((5,5),np.uint8); i=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    t=i/FPS; i+=1
    if t<=END_X:
        fr=np.frombuffer(buf,np.uint8).reshape(H,W,3).astype(np.float32)
        old=fundo_old(t)
        diff=np.abs(fr-old).max(axis=2)
        fg=(diff>11).astype(np.uint8)*255
        fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        blob=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        blob=cv2.morphologyEx(blob,cv2.MORPH_OPEN,np.ones((45,45),np.uint8))
        cs,_=cv2.findContours(blob,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        fill=np.zeros_like(fg)
        for c in cs:
            x,y,w,h=cv2.boundingRect(c)
            if w*h>40000 and w>150 and h>150: cv2.rectangle(fill,(x,y),(x+w-1,y+h-1),255,-1)
        soft=np.clip((diff-6)/22,0,1)
        al=np.maximum(soft,fill.astype(np.float32)/255)
        al=cv2.GaussianBlur(al,(3,3),0)[...,None]
        hit=t-max(h_ for h_ in HITS if h_<=t)
        ar=fundo_arena(t,hit).astype(np.float32)
        k=1.0 if t<=END_G else max(0.0,1-(t-END_G)/(END_X-END_G))
        out=fr+(ar-old)*(1-al)*k
        buf=np.clip(out,0,255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('frames',i)
