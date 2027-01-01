import sys,subprocess,numpy as np,cv2; sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos/video11'); sys.argv=['x']
import video11 as V
V.CLARO['pa_festa']=V._lut(.86,1.06)
def troca(a,novas):
    i=min(range(len(V.L2)),key=lambda k:abs(V.L2[k][0]-a)); V.L2[i:i+len(novas)]=novas
base=V.mo('pa_so',44.08,47.38,rate=.53)[1]
xx,yy=np.meshgrid(np.linspace(-1,1,1080),np.linspace(0,1,1920))
def apaga(t):
    f=base(t); k=float(np.clip((t-44.62)/.35,0,1)); k=k*k*(3-2*k)       # "apaga a luz": o palco escurece, fica um resto de luz nele
    m=1-k*(1-(.10+.62*np.exp(-((xx+.02)/.26)**2-((yy-.47)/.15)**2))); m=m.copy(); x0,y0=(1080-V.MW)//2,1190-V.MH; B=np.zeros(m.shape,np.uint8); cv2.rectangle(B,(x0-2,y0-2),(x0+V.MW+1,1191),255,3); m=np.where(B>0,1.,m)   # moldura e crédito não escurecem
    q=slice(1196,1250); m[q]=np.maximum(m[q],np.clip((f[q].max(2)-120.)/60,0,1)); return (f*m[...,None]).astype(np.uint8)
apaga.mol=True; apaga.gr=V.CP_
j=min(range(len(V.CEN)),key=lambda k:abs(V.CEN[k][0]-V.v(44.08))); V.CEN[j]=(V.CEN[j][0],apaga,2)
j=min(range(len(V.CEN)),key=lambda k:abs(V.CEN[k][0]-V.v(62.02)))
V.CEN[j]=(V.v(62.02),V.mo('pa_festa',62.02,63.05,rate=.76)[1],2); V.CEN[j+1]=(V.v(63.05),V.mo('pa_ring',63.05,64.5,rate=.54)[1],2); V.INI[:]=[c[0] for c in V.CEN]
for n,(a,b) in enumerate(((43.3,51.3),(61.3,70.2))):
    V.faixa((int(a*30),int(b*30),f'/home/claude/v11/ex{n}.mp4'))
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'/home/claude/v11/ex{n}.mp4','-ss',str(a),'-t',str(b-a),'-i','/home/claude/v11/trilhas/video11-trilha-A.mp3','-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k','-shortest',f'/home/claude/v11/exa{n}.mp4'],check=True)
