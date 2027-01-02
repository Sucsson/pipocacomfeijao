import numpy as np,subprocess,sys,re
from scipy.signal import butter,sosfilt,fftconvolve
from tv import S,E0,RJ,PA,RI,TI,FI,D,b
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos/lib');import pcf_som as s
src=open('/home/claude/pipocacomfeijao/tools/videos/trailers/trailer_toni_audio.py').read();i=src.index('SR=48000');j=src.index('# vinheta')
exec(src[i:j])
def faz(op):
    global mus,fx,rng
    rng=np.random.default_rng(3);mus=np.zeros((N,2));fx=np.zeros((N,2))
    t=T(3.4);put(fx,np.exp(-((t*24%1))*16)*hp(rng.normal(0,1,len(t)),900)*.05*np.minimum(1,t/.3)*np.clip((3.2-t)/.5,0,1),0,.8)
    c=s.clique();c=c/np.abs(c).max();put(fx,c,.25,.25);pk=s.st(s.picote());put(fx,pk/np.abs(pk).max(),1.2,.55);put(fx,boom(44,2.2),1.33,.42)
    ped=sum(np.sin(2*np.pi*f*t+k)*a for k,(f,a) in enumerate([(73.4,1),(110,.6),(146.8,.5),(220,.3),(293.7,.18)]))*np.minimum(1,t/2.6)**1.6*np.clip((3.25-t)/.12,0,1);put(mus,ped,0,.10)
    d1=RJ-E0;d2=PA-RJ;tt=T(d1)
    def ks(f,d=.5,br=.5):                     # corda beliscada
        n=int(SR/f);x=rng.uniform(-1,1,n);o=np.zeros(int(d*SR));o[:n]=lp(x,2600)
        for k in range(n,len(o),n):
            m=min(n,len(o)-k);p=o[k-n:k];o[k:k+m]=(.994*(.5*p+.5*np.roll(p,1)))[:m]
        return o*np.minimum(1,np.arange(len(o))/90)*np.clip((len(o)-np.arange(len(o)))/2000,0,1)
    if op=='A':   # orquestra séria que perde a compostura
        x=nor(Lo('epico-orquestral-tragico-A.mp3',0,d1+.3),-17);n=len(x);e=np.interp(np.arange(n)/SR,[0,d1*.5,d1],[.35,.7,1]);put(mus,(lp(x,500)*1.5*(1-e[:,None])+x*e[:,None])*np.clip((d1-np.arange(n)/SR)/.06,0,1)[:,None],E0)
        y=nor(Lo('orquestra-desenho-anos-30-B.mp3',0,d2+.4),-12)
        z=nor(Lo('orquestra-desenho-anos-30-B.mp3',14.6,TI-RI+.9),-11)
    elif op=='B': # jazz desconfiado que vira festa
        x=nor(Lo('noir-jazz-tensao-B.mp3',0,min(d1,16)),-18);n=len(x);put(mus,x*np.clip((d1-np.arange(n)/SR)/.06,0,1)[:,None],E0)
        y=nor(Lo('superacao-anos-70-fanfarra-C.mp3',8.55,d2+.4),-12);z=nor(Lo('superacao-anos-70-fanfarra-C.mp3',14.1,TI-RI+.9),-11)
    else:         # cordas beliscadas que aceleram como quem prende o riso (síntese própria)
        esc=[146.8,174.6,220,207.7,146.8,233.1,220,174.6];u=0;k=0
        while u<d1-.05:
            p=u/d1;put(mus,ks(esc[k%8]*(2 if p>.6 and k%2 else 1),.55),E0+u,.20+.16*p);
            if k%4==0:put(mus,ks(73.4 if k%8 else 55,.9),E0+u,.34)
            u+=b/2 if p<.55 else b/4 if p<.85 else b/6;k+=1
        def circo(d,tom=1):
            o=np.zeros((int((d+1)*SR),2));bt=b/2;k=0;mel=[587,554,587,659,587,494,440,494,554,587,740,659]
            def nota(f,dd,g,duro=1):
                q=T(dd);v=sum(np.sin(2*np.pi*f*tom*h*q*(1+.004*np.sin(2*np.pi*6*q)))/h**1.1 for h in(1,2,3,4,5,6));return np.tanh(v*duro)*np.minimum(1,q/.008)*np.clip((dd-q)/.05,0,1)*g
            while k*bt<d:
                j=int(k*bt*SR)
                for f,dd,g in([(73.4 if k%6<3 else 55,bt*.9,.34)] if k%3==0 else [(293.7,bt*.5,.10),(370,bt*.5,.10),(440,bt*.5,.10)])+[(mel[k%12],bt*.92,.17),(mel[k%12]*2,bt*.9,.06)]:
                    v=nota(f,dd,g);m=min(len(v),len(o)-j);o[j:j+m]+=v[:m,None]
                if k%3:v=hp(rng.normal(0,1,2400),5000)*np.exp(-np.arange(2400)/500)*.05;o[j:j+2400]+=v[:,None]
                k+=1
            return o[:int((d+.4)*SR)]
        y=nor(circo(d2),-13);z=nor(circo(TI-RI+.5,1.122),-11.5)
    n=len(y);put(mus,y*np.clip((d2+.05-np.arange(n)/SR)/.05,0,1)[:,None],RJ)
    n=len(z);put(mus,z*np.clip((TI-RI+.05-np.arange(n)/SR)/.05,0,1)[:,None],RI)
    for c0 in S:
        a=c0['a']
        if a<RJ-.01:put(fx,taiko(58),a,.34)
        elif a<PA-.01:put(fx,taiko(70,.7),a,.34)
    r0=2.6;r=T(r0);ris=hp(rng.normal(0,1,(len(r),2)),700)*((r/r0)**3)[:,None]*.16;put(fx,ris,RJ-r0);put(fx,boom(42,2.2),RJ,.45);put(fx,prato(2),RJ,.35)
    # riso preso: nota aguda que treme, coração, e a explosão
    g=PA;dd=RI-PA;q=T(dd);tr=np.sin(2*np.pi*(587+14*np.sin(2*np.pi*(5+5*q/dd)*q))*q)*(.25+.75*(q/dd)**2);put(mus,lp(tr,2400),g,.07)
    put(mus,np.sin(2*np.pi*73.4*q)+.5*np.sin(2*np.pi*110*q),g,.05)
    for h in(.05,.32,.85,1.10,1.50,1.70):put(fx,taiko(48,.5),g+h,.32)
    put(fx,ris[-int(1.0*SR):],RI-1.0,.9);put(fx,boom(38,2.6),RI,.6);put(fx,prato(2.2),RI,.5)
    put(fx,boom(36,3.4),TI,.8);put(fx,metais(36.7,2.6),TI,.42)
    cx=nor(Lo('misterio-caixa-de-musica-A.mp3',0,D-FI+1.2),-24) if op!='C' else None
    if cx is None:
        cx=np.zeros((int((D-TI)*SR),2));
        for k,f in enumerate([587,554,587,659,587,494,440]):
            v=sum(np.sin(2*np.pi*f*h*T(1.4))*np.exp(-T(1.4)*(3+h))/h for h in(1,2.76,5.4))*.12;j=int((.9+k*.5)*SR);m=min(len(v),len(cx)-j)
            if m>0:cx[j:j+m]+=v[:m,None]
        put(mus,cx,TI)
    else:put(mus,cx,FI-.9)
    ir=rng.normal(0,1,(int(1.7*SR),2))*np.exp(-T(1.7)*3.6)[:,None];ir=lp(hp(ir,180),5200);ir/=np.sqrt((ir**2).sum(0))
    mix=mus+fx;mix=mix+np.stack([fftconvolve(mix[:,c],ir[:,c])[:N] for c in(0,1)],1)*.16;tt=np.arange(N)/SR;mix=hp(mix,26)*np.clip((D-tt)/.7,0,1)[:,None];mix=np.tanh(mix*1.25)/1.1
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.8:LRA=14,volume=-0.6dB','-ar','48000',f'a_{op}.wav'],input=mix.tobytes())
    m=mix.mean(1);print(op,[int(20*np.log10(np.sqrt((m[i:i+SR//2]**2).mean())+1e-6)) for i in range(0,N,SR//2)])
for o in sys.argv[1:] or 'ABC':faz(o)
