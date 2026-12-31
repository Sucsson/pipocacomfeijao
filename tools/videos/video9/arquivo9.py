# Vídeo 9 · planos de arquivo do julgamento (André, 31/12: poucos cortes, dá tempo de acompanhar).
# O trailer traz quadros repetidos e um quadro misturado a cada quatro (conversão do filme antigo): os dois saem antes da câmera lenta, para não sobrar imagem dupla.
import subprocess,cv2,numpy as np
D='/home/claude/v9/trechos/manson.mp4'; S='/home/claude/v9/seg/'; T='/home/claude/v9/manson/'
def limpos(ini,dur):
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ini),'-t',str(dur),'-i',D,'-an','-vf','crop=2000:950:300:58,fps=60','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(-1,950,2000,3)
    o=[]
    for i,f in enumerate(q):
        g=cv2.cvtColor(cv2.resize(f,(500,238),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if not o or np.abs(g-o[-1][2]).mean()>.9: o.append((i/60,f,g))
    def mist(a,b,c):       # quanto o quadro b é a mistura de a com c
        d=(c-a).ravel(); n=(d*d).sum()+1e-6; k=float(np.clip(((b-a).ravel()*d).sum()/n,0,1)); return float(((b-a-k*(c-a))**2).mean()/((c-a)**2).mean()+0) ,k
    m=[9.]+[mist(o[i-1][2],o[i][2],o[i+1][2])[0] for i in range(1,len(o)-1)]+[9.]
    fase=min(range(4),key=lambda r:np.median(m[r::4]) if len(m[r::4]) else 9); print(len(o),'quadros; mistura por fase',[round(float(np.median(m[r::4])),2) for r in range(4)])
    return [x for i,x in enumerate(o) if i%4!=fase or i in(0,len(o)-1)]
def faz(n,ini,dur,sai,x):       # x(s): canto esquerdo do recorte no instante s da saída
    o=limpos(ini,dur); fps=(len(o)-1)/sai; bruto=T+n+'.mkv'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2000x950','-r',f'{fps:.5f}','-i','-','-c:v','ffv1',bruto],stdin=subprocess.PIPE)
    for _,f,_ in o: p.stdin.write(f.tobytes())
    p.stdin.write(o[-1][1].tobytes()); p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i',bruto,'-an','-vf',f"minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,crop=1140:950:'{x}':0,scale=1240:-2:flags=lanczos",'-t',str(sai),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p',S+n+'.mp4'],check=True)
if __name__=='__main__':
    faz('ma_ele',28.22,1.58,3.6,'440')
    P='min(max((t-1.55)/1.15,0),1)'; faz('ma_elas',34.5,2.88,3.6,f'442-(442-34)*({P}*{P}*(3-2*{P}))')
