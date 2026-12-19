"""3 opções de trilha para a abertura do vídeo 1 (0–6 s), mixadas com a voz e o picote originais."""
import numpy as np, soundfile as sf, subprocess, sys
from scipy.signal import butter, lfilter
sr=44100
full,_=sf.read('full.wav'); voc,_=sf.read('sep/head_(Vocals)_UVR-MDX-NET-Voc_FT.wav'); ins,_=sf.read('sep/head_(Instrumental)_UVR-MDX-NET-Voc_FT.wav')
T_CUT,XF=(7.55,0.35) if (len(sys.argv)>1 and sys.argv[1]=='final') else (6.0,0.12); n=int((T_CUT+XF)*sr); t=np.arange(n)/sr
def lp(x,f,o=2): b,a=butter(o,f/(sr/2)); return lfilter(b,a,x)
def hp(x,f,o=2): b,a=butter(o,f/(sr/2),'high'); return lfilter(b,a,x)
def bp(x,f1,f2): b,a=butter(2,[f1/(sr/2),f2/(sr/2)],'band'); return lfilter(b,a,x)
def env(m,a,r): x=np.arange(m)/sr; return np.minimum(x/a,1)*np.exp(-x/r)
def hz(m): return 440*2**((m-69)/12)
def saw(f,m): x=np.arange(m)/sr; return 2*((x*f)%1)-1
def sq(f,m): x=np.arange(m)/sr; return np.sign(np.sin(2*np.pi*f*x))
def hit(rng):
    m=int(1.2*sr); x=np.arange(m)/sr
    return np.sin(2*np.pi*(60+90*np.exp(-x*20))*x)*env(m,0.002,0.4)+bp(rng.standard_normal(m),300,4000)*env(m,0.001,0.08)*0.8
def put(mus,s,t0,g):
    i=int(t0*sr); j=min(n,i+len(s))
    if i<n: mus[i:j]+=g*s[:j-i]

def op_A():  # choque: cordas dissonantes em trêmulo + coração acelerando
    rng=np.random.default_rng(5); mus=np.zeros(n); k=np.clip((t-0.85)/4.5,0,1)
    dr=sum(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2*f*t) for f in [110,111.3,164.8])
    cl=sum(np.sin(2*np.pi*f*(1+0.004*np.sin(2*np.pi*6*t+i))*t) for i,f in enumerate([220,233.1,246.9,329.6,349.2]))
    trem=0.55+0.45*np.sin(2*np.pi*(7+5*k)*t)
    mus+=(0.15*dr+0.55*cl*(0.35+0.65*k**1.2)*trem)*np.clip((t-0.8)/0.4,0,1)
    tt=0.9; per=0.62
    while tt<5.55:
        for d,g in ((0,1),(0.16,0.7)):
            m=int(0.25*sr); x=np.arange(m)/sr
            put(mus,(np.sin(2*np.pi*(90+60*np.exp(-x*25))*x)+0.4*lp(rng.standard_normal(m),1200)*np.exp(-x*60))*env(m,0.002,0.07),tt+d,0.8*g)
        tt+=per; per=max(0.40,per*0.94)
    put(mus,hit(rng),2.0,0.9); put(mus,hit(rng),4.4,0.7)
    return mus

def op_B():  # programa de auditório que enlouquece: jingle alegre de TV que vai desafinando e acelerando
    rng=np.random.default_rng(7); mus=np.zeros(n)
    mel=[72,76,79,84,79,76,72,79, 74,77,81,86,81,77,74,81]
    tt=0.85; step=0.16; i=0
    while tt<5.6:
        det=1+0.035*np.clip((tt-2.0)/3.0,0,1)*np.sin(i*1.7)       # desafina com o tempo
        m=int(step*0.9*sr); f=hz(mel[i%16])*det
        put(mus,(sq(f,m)*0.5+np.sin(2*np.pi*f*np.arange(m)/sr))*env(m,0.003,0.08),tt,0.32)
        if i%4==0:
            mb=int(0.3*sr); put(mus,lp(saw(hz(mel[i%16]-24),mb),600)*env(mb,0.003,0.12),tt,0.45)
            put(mus,bp(rng.standard_normal(int(0.05*sr)),1500,8000)*env(int(0.05*sr),0.001,0.02),tt,0.35)
        tt+=step; step=max(0.11,step*0.985); i+=1
    # metais de auditório (fanfarra) que viram dissonantes em "de verdade"
    for t0,ch in [(0.9,[60,64,67]),(2.0,[61,65,68]),(4.4,[59,62,66,70])]:
        m=int(0.7*sr); put(mus,sum(lp(saw(hz(c),m),2500) for c in ch)*env(m,0.01,0.25),t0,0.22)
    put(mus,hit(rng),2.0,0.7); put(mus,hit(rng),4.4,0.6)
    return mus

def op_C():  # thriller pulsante: arpejo de sintetizador nervoso + baixo e batidas
    rng=np.random.default_rng(9); mus=np.zeros(n)
    arp=[57,60,64,69,64,60]; tt=0.85; i=0; s16=60/132/4
    while tt<5.6:
        m=int(s16*0.95*sr); f=hz(arp[i%6]+(5 if 3.3<tt<4.4 else 0))
        cut=900+2500*np.clip((tt-0.85)/4.6,0,1)
        put(mus,lp(saw(f,m)+saw(f*1.005,m),cut)*env(m,0.002,0.09),tt,0.22)
        tt+=s16; i+=1
    tt=0.85; be=60/132
    while tt<5.6:
        m=int(be*0.9*sr); put(mus,lp(saw(hz(33),m)+sq(hz(45),m)*0.3,350)*env(m,0.004,0.25),tt,0.5); tt+=be
    pad=sum(np.sin(2*np.pi*hz(mm)*t) for mm in [57,60,64])*np.clip((t-0.85)/3,0,1)
    mus+=0.12*pad
    put(mus,hit(rng),2.0,0.9); put(mus,hit(rng),4.4,0.8)
    return mus

def mix(mus,name):
    mus=mus*np.clip((5.75-t)/0.5,0,1)
    b_=bp(mus,250,5000); ib=bp(ins[:n].mean(1),250,5000)
    rm=lambda x:np.sqrt(np.mean(x[int(1*sr):int(5.5*sr)]**2))
    mus=mus*rm(ib)/rm(b_)*1.4                              # no nível da bossa original (faixa média), um pouco acima
    v=voc[:n].mean(1); e=lp(np.abs(v),6); e=np.clip(e/(e.max()+1e-9)*5,0,1); e=lp(e,2); mus*=1-0.3*np.clip(e*2.5,0,1)
    new=np.stack([mus,mus],1)+voc[:n]; pk=int(0.85*sr); new[:pk]=full[:pk]
    w=np.clip((t-T_CUT)/XF,0,1)[:,None]; out=full.copy(); out[:n]=new*(1-w)+full[:n]*w
    sf.write(f'aud_{name}.wav',np.clip(out,-1,1),sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','v40.mp4','-i',f'aud_{name}.wav','-map','0:v','-map','1:a','-t','9','-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-b:a','192k',f'Opcao {name} - abertura video 1.mp4'])
import sys
if len(sys.argv)>1 and sys.argv[1]=='final':
    # escolhida: C, mais baixa (no nível da bossa original menos 4 dB) e sumindo aos poucos (4,2 s → 5,9 s)
    mus=op_C(); mus*=np.clip((7.1-t)/2.6,0,1)**1.1      # some devagar, atravessando o começo de "Todo mundo conhece" 
    b_=bp(mus,250,5000); ib=bp(ins[:n].mean(1),250,5000)
    rm=lambda x:np.sqrt(np.mean(x[int(1*sr):int(4.2*sr)]**2))
    mus=mus*rm(ib)/rm(b_)*10**(-4/20)
    v=voc[:n].mean(1); e=lp(np.abs(v),6); e=np.clip(e/(e.max()+1e-9)*5,0,1); e=lp(e,2); mus*=1-0.35*np.clip(e*2.5,0,1)
    # a trilha do vídeo (instrumental separado) volta por baixo a partir de 5,8 s, entrando devagar
    fin=np.clip((t-5.8)/1.0,0,1)**1.5
    new=np.stack([mus,mus],1)+voc[:n]+ins[:n]*fin[:,None]; pk=int(0.85*sr); new[:pk]=full[:pk]
    w=np.clip((t-T_CUT)/XF,0,1)[:,None]; out=full.copy(); out[:n]=new*(1-w)+full[:n]*w
    sf.write('aud_final.wav',np.clip(out,-1,1),sr)
else:
    for nm,f in [('A choque',op_A),('B auditorio enlouquecendo',op_B),('C thriller pulsante',op_C)]: mix(f(),nm)
