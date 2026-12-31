# Aproxima do nível médio as frases que ficaram baixas (só ganho, no máximo +4 dB, com rampa de 60 ms).
import numpy as np,subprocess,json
sr=48000
x=np.frombuffer(subprocess.run('ffmpeg -v error -i narracao-video9.mp3 -ar 48000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32).copy()
P=json.load(open('palavras.json')); S=[];c=[]
for w in P:
    c.append(w)
    if w[0][-1] in '.?!' or len(c)>16: S.append(c); c=[]
if c:S.append(c)
def niv(y):
    w=y[:len(y)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>.01]; return 20*np.log10(np.sqrt((r**2).mean())) if len(r)>3 else None
N=[niv(x[int(s[0][1]*sr):int(s[-1][2]*sr)]) for s in S]; m=np.median([n for n in N if n is not None]); G=np.zeros(len(x),np.float32)
for i,(s,n) in enumerate(zip(S,N)):
    if n is None: continue
    a=int(s[0][1]*sr) if i==0 else int((S[i-1][-1][2]+s[0][1])/2*sr); b=len(x) if i==len(S)-1 else int((s[-1][2]+S[i+1][0][1])/2*sr)
    G[a:b]=np.clip((m-n)*.7,-1.5,4) if n<m-1 or n>m+3 else 0
k=int(.06*sr); cs=np.cumsum(np.concatenate([np.zeros(k),G,np.zeros(k)])); G=((cs[k:]-cs[:-k])/k)[k//2:k//2+len(x)]
x=x*10**(G/20); x=np.tanh(x/.9)*.9 if abs(x).max()>.9 else x; x*=.84/abs(x).max()
x.astype(np.float32).tofile('v.raw'); subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -c:a libmp3lame -b:a 192k n.mp3'.split())
