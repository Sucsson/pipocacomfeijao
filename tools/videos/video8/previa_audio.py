# Áudio da prévia (só voz e o som da tela final): abre 2,4 s para a abertura de cinema. uso: python3 previa_audio.py mudo.mp4 saida.mp4
import sys,os,subprocess,numpy as np,soundfile as sf
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A+'/../lib')
from pcf_som import rd,SR,st,fade,picote
AB,N1,TF=2.4,14.62,137.575+2.4+.05
v=st(rd(A+'/narracao/narracao-video8.mp3')); k=int(N1*SR); o=np.zeros((int((TF+3.45)*SR),2)); x=np.concatenate([v[:k],np.zeros((int(AB*SR),2)),v[k:]]); n=min(len(x),len(o)); o[:n]+=x[:n]
def poe(y,t,g):
    y=st(y); i=int(t*SR); j=min(len(o),i+len(y)); o[i:j]+=g*y[:j-i]
poe(picote(),N1+.55,.35); poe(rd(A+'/../assets/tela_final_clique_audio.flac'),TF,.8)
sf.write('/home/claude/v8/previa.wav',o*.95/abs(o).max(),SR)
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-i','/home/claude/v8/previa.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','25','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',sys.argv[2]],check=True)
