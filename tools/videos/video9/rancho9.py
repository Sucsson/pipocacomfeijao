# Vídeo 9 · abertura da história da Califórnia (aprovada pelo André, 31/12): chegada ao rancho e o homem ao violão (trailer de Charlie Says, 2018).
import subprocess,cv2,numpy as np
D='/home/claude/v9/manson/cs.mp4'; S='/home/claude/v9/seg/'; T='/home/claude/v9/manson/'
def faz(n,ini,dur,sai,x):
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ini),'-t',str(dur),'-i',D,'-an','-vf','crop=2560:1050:0:0,fps=60','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(-1,1050,2560,3)
    o=[]; g0=None
    for f in q:
        g=cv2.cvtColor(cv2.resize(f,(640,262),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if g0 is None or np.abs(g-g0).mean()>.7: o.append(f); g0=g
    m=np.zeros((1050,2560),np.uint8); m[505:568,1255:1405]=1; w=o[0]      # marcas do player da gravação de tela, no centro
    o=[f.copy() for f in o]
    med=np.stack([np.abs(cv2.cvtColor(f[505:568,1255:1405],cv2.COLOR_BGR2GRAY).astype(float)-cv2.GaussianBlur(cv2.cvtColor(f[505:568,1255:1405],cv2.COLOR_BGR2GRAY),(0,0),9)) for f in o]).mean(0)
    k=np.zeros_like(m); k[505:568,1255:1405]=cv2.dilate((med>22).astype(np.uint8),np.ones((9,9),np.uint8)); print(n,len(o),'quadros; máscara',int(k.sum()))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2560x1050','-r',f'{(len(o)-1)/sai:.5f}','-i','-','-c:v','ffv1',T+n+'.mkv'],stdin=subprocess.PIPE)
    for f in o+[o[-1]]: p.stdin.write(cv2.inpaint(f,k,5,cv2.INPAINT_TELEA).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i',T+n+'.mkv','-an','-vf',f'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,crop=1248:1040:{x}:0,scale=1240:-2:flags=lanczos','-t',str(sai),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p',S+n+'.mp4'],check=True)
if __name__=='__main__': faz('cs_rancho',44.68,1.14,2.4,540); faz('cs_violao',46.06,.82,3.5,860)
