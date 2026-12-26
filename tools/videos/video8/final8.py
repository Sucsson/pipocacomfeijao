# Vídeo 8 · fecha o arquivo final: mix da trilha (mix8.py K) + só o clique da tela final + 2 passadas (limite de 32 MiB da página).
# uso: python3 final8.py mudo.mp4 video8-trilha-K.mp3 saida.mp4
import sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ+'/../lib')
from pcf_som import rd, st
SR = 48000; T_FIN = 140.025; mudo, mus, sai = sys.argv[1:4]
y = st(rd(mus)).copy(); c = st(rd(AQ+'/../assets/tela_final_clique_audio.flac'))
# do arquivo do clique usa só 1,14 a 1,20 s: o resto traz sobra da música de outro vídeo
k = sosfilt(butter(2, 1000, 'high', fs=SR, output='sos'), c, axis=0)[int(1.13*SR):int(1.21*SR)].copy(); f = int(.005*SR); k[:f] *= np.linspace(0, 1, f)[:, None]; k[-f*3:] *= np.linspace(1, 0, f*3)[:, None]
k *= 10**(-14/20)/np.abs(k).max(); i = int((T_FIN+1.13)*SR); g = np.ones(len(y)); a = int(.03*SR); g[i-a:i+len(k)] = .6; w = int(.03*SR); g = np.convolve(g, np.ones(w)/w, 'same'); y *= g[:, None]
y[i:i+len(k)] += k; y *= min(1, .84/np.abs(y).max()); wav = sai[:-4]+'.wav'; sf.write(wav, y, SR)
A = '-c:v libx264 -b:v 1640k -maxrate 6M -bufsize 12M -pix_fmt yuv420p -r 30'.split(); log = ['-passlogfile', sai[:-4]]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, *A, '-pass', '1', *log, '-an', '-f', 'null', '-'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', wav, '-map', '0:v', '-map', '1:a', *A, '-pass', '2', *log, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sai], check=True)
