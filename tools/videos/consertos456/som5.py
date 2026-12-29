import numpy as np,subprocess,glob,os
SR=48000;M='/home/claude/pipocacomfeijao/tools/videos/assets/musicas/'
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
a=np.load('a5.npy').astype(np.float64)
def casa(p,ini,t0,r0,r1):       # acha deslocamento e ganho da trilha dentro da mixagem
    x=rd(p);x/=np.abs(x).max();m=a[int(r0*SR):int(r1*SR)].mean(1);s0=int((ini+r0-t0-.15)*SR);s0=max(0,s0);y=x[s0:s0+len(m)+int(.3*SR)].mean(1);n=2**int(np.ceil(np.log2(len(y)+len(m))))
    c=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(m,n)),n)[:int(.3*SR)];k=int(np.argmax(np.abs(c)));yy=y[k:k+len(m)];g=(yy*m[:len(yy)]).sum()/(yy**2).sum();r=(yy*m[:len(yy)]).sum()/np.sqrt((yy**2).sum()*(m[:len(yy)]**2).sum());return round(float(r),3),round(float(g),4),(s0+k)/SR-r0
if __name__=='__main__':
    print('tango',casa(M+'sintese/tango-sombrio.mp3',0,.9,1.5,9.5))
    for p in sorted(glob.glob(M+'eleven/*')):
        q=casa(p,4.0,137.3,139.0,147.5)
        if abs(q[0])>.1:print(os.path.basename(p),q)
    db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1)
    t=rd(M+'sintese/tango-sombrio.mp3');t/=np.abs(t).max();print(len(t)/SR,[db(t[int(s*SR):int((s+.25)*SR)]) for s in np.arange(0,14,.25)])
