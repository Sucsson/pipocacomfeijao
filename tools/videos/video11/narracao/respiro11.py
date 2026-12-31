import json,subprocess,re,difflib,numpy as np,wave
SR=44100
L=lambda f:np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f}.mp3 -ar {SR} -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32).copy()
R=open('/home/claude/pipocacomfeijao/docs/roteiros/video11-segunda-comeca-na-sexta.txt').read()
g,r=R.split('[RESTO')
norm=lambda w:re.sub(r'\W','',w.lower())
def script(t,skip):
    out=[]  # (palavra, pausa extra depois)
    for l in t.split('\n')[skip:]:
        if l.startswith('['):
            if out: out[-1]=(out[-1][0],.6)
            continue
        ws=l.split()
        for i,w in enumerate(ws):
            p=0
            if re.search(r'[.!?]["”]?$',w): p=.12 if i<len(ws)-1 else .27
            elif w.endswith(':'): p=.12
            out.append((w,p))
    return out
def go(f,S):
    a=L(f);W=json.load(open(f+'.json'))
    sm=difflib.SequenceMatcher(None,[norm(w) for w,_ in S],[norm(w[2]) for w in W],autojunk=False)
    mp={}
    for o,i,i2,j,j2 in sm.get_opcodes():
        if i2-i==j2-j:
            for k in range(i2-i): mp[i+k]=j+k
    env=np.convolve(a**2,np.ones(int(.03*SR))/int(.03*SR),'same')
    parts=[];last=0;miss=[];add=0;out=[]
    for i,(w,p) in enumerate(S[:-1]):
        if not p: continue
        if i not in mp or i+1 not in mp: miss.append(w);continue
        e,s=W[mp[i]][1],W[mp[i+1]][0]
        lo=int(max(e-.12,0)*SR);hi=int((s+.12)*SR)
        c=lo+int(np.argmin(env[lo:hi]));q=20*np.log10(env[c]**.5+1e-9)
        if q>-38: miss.append((w,round(q)));continue
        # largura do silêncio já existente
        l=c
        while l>0 and env[l]<1e-4: l-=200
        h=c
        while h<len(a)-1 and env[h]<1e-4: h+=200
        gap=(h-l)/SR; x=max(0,p+.25-gap) if gap<p+.25 else 0
        n=int(x*SR); f1=int(.008*SR)
        seg=a[last:c].copy();seg[-f1:]*=np.linspace(1,0,f1) if len(seg)>f1 else 1
        parts+= [seg,np.zeros(n,np.float32)];a[c:c+f1]*=np.linspace(0,1,f1);last=c;add+=x;out.append((w,round(gap,2),round(x,2)))
    parts.append(a[last:]);print(f,'+',round(add,1),'faltou',miss);print(out)
    return np.concatenate(parts)
G=go('gancho',script(g.split('[GANCHO')[1],1));T=go('resto',script(r,1))
x=np.concatenate([G,np.zeros(int(.7*SR),np.float32),T])
w=wave.open('n.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
print('total',round(len(x)/SR,1),'s ·',round(446/(len(x)/SR),2),'palavras/s')
subprocess.run('ffmpeg -v error -y -i n.wav -b:a 192k narracao-video11.mp3'.split());import os;os.remove('n.wav')
