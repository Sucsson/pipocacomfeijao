# Som comum dos vídeos: leitura, mixagem com abaixamento sob a voz, trilhas por virada e a biblioteca de efeitos POR FUNÇÃO
# (o mesmo som para o mesmo tipo de elemento em todos os vídeos). Extraído do vídeo 5.
# uso:
#   m = Mix(duracao_s)
#   m.voz('narr/gancho.mp3', 2.5); m.voz('narr/resto.mp3', 19.0)
#   m.efeito(carimbo(), 41.2); m.contagem(10.0, 11.2, 12)
#   m.trilha('eleven_music/gancho_A.mp3', t0=0, t1=14, g=.5)       # entra, segura e some
#   m.salvar('mix.wav')                                              # -14 LUFS, pico -1,5 dB
import numpy as np, soundfile as sf, subprocess, tempfile, os, json
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000
_rng = np.random.default_rng(5)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def st(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def rd(p):
    if not p.lower().endswith(('.wav', '.flac')):
        tmp = tempfile.mktemp(suffix='.wav')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-vn', '-ar', str(SR), tmp], check=True); p = tmp
    x, sr = sf.read(p)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0)
    return x
def fade(x, a=0.01, b=0.01):
    x = st(x).copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x

class Mix:
    def __init__(self, dur):
        n = int((dur + 0.3) * SR); self.out = np.zeros((n, 2)); self.vozb = np.zeros((n, 2)); self.mus = np.zeros((n, 2)); self._vk = None
    def _add(self, buf, x, t0, g=1.0):
        x = st(x); i = int(t0 * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]
    def voz(self, path, t0, pico=0.85):
        x = rd(path)
        if self._vk is None: self._vk = pico / (np.abs(x).max() + 1e-9)   # o mesmo ganho para todas as partes da narração
        self._add(self.vozb, fade(x, 0, .05) * self._vk, t0)
    def efeito(self, x, t0, g=1.0): self._add(self.out, x, t0, g)
    def contagem(self, t0, t1, n):
        for k in range(n): self.efeito(tick(), t0 + (t1 - t0) * k / max(1, n - 1))
    def trilha(self, path, t0, t1, ini=0.0, g=0.5, fi=0.3, fo=1.0):
        x = rd(path); x = x / (np.abs(x).max() + 1e-9)
        seg = x[int(ini * SR):int((ini + t1 - t0) * SR)]
        self._add(self.mus, fade(seg, fi, fo), t0, g)
    def salvar(self, path, abaixa=0.55):
        env = lp(np.abs(self.vozb[:, 0]), 6); env = env / (env.max() + 1e-9)
        duck = 1 - abaixa * np.clip(env * 6, 0, 1)
        o = hp(self.out + self.vozb + self.mus * duck[:, None], 30)
        tmp = tempfile.mktemp(suffix='.wav'); sf.write(tmp, o / (np.abs(o).max() + 1e-9) * .9, SR)
        r = subprocess.run(['ffmpeg', '-nostdin', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])      # 2 passadas + limitador (sem ganho automático): -14 LUFS, pico < -1,5 dB
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.74:attack=2:release=60:level=0")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), path], check=True)
        os.remove(tmp); return path

# ---------------- efeitos por função ----------------
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)
def tick():          # TODA contagem/número usa este tique
    n = int(.03 * SR); return bp(_rng.normal(0, 1, n), 2500, 7000) * np.exp(-np.arange(n) / SR * 160) * .5
def carimbo():       # TODO carimbo/selo usa este som
    n = int(.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 18) + bp(_rng.normal(0, 1, n), 300, 2500) * np.exp(-t * 45) * .6) * .8
def baque():         # entrada de personagem/elemento equivalente (todos com o mesmo baque)
    n = int(.6 * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 25)) * t) * np.exp(-t * 7)
    return (x + lp(_rng.normal(0, 1, n), 400) * np.exp(-t * 30) * .4) * .8
def clique():        # interruptor, botão
    n = int(.08 * SR); x = bp(_rng.normal(0, 1, n), 1500, 6000) * env(n, .001, 90); x[:int(.004 * SR)] *= 3; return x * .6
def deslize():       # papel/carta deslizando
    n = int(.42 * SR); t = np.arange(n) / SR; return bp(_rng.normal(0, 1, n), 800, 4500) * np.sin(np.pi * t / t[-1]) ** 1.5 * .35
def picote(d=.55):   # picote do ingresso (abertura do cinema)
    n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 90)):
        i = int(k / 90 * SR + _rng.uniform(0, .004) * SR)
        if i < n - 400: x[i:i + 400] += bp(_rng.normal(0, 1, 400), 1500, 6000) * np.exp(-np.arange(400) / 60) * _rng.uniform(.4, 1)
    return x * .6
def rasgo(d=.5):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(_rng.normal(0, 1, n), 1200, 7000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 37 * t))) * np.minimum(1, t / .03) * np.exp(-t * 3) * .5
def claquete():
    n = int(.2 * SR); t = np.arange(n) / SR; return bp(_rng.normal(0, 1, n), 1500, 8000) * np.exp(-t * 90) * 1.2 + np.sin(2 * np.pi * 700 * t) * np.exp(-t * 60) * .4
def estrondo():      # pisada, queda pesada (nada de sinos)
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (38 + 30 * np.exp(-t * 12)) * t) * np.exp(-t * 3.5) + lp(_rng.normal(0, 1, n), 250) * np.exp(-t * 6) * .8) * .9
