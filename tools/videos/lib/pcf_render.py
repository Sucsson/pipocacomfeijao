# Renderização e entrega: quadros -> mp4 em partes paralelas, junção, áudio e exportação no padrão da casa.
# uso:
#   from pcf_render import render_paralelo, exportar, folha_contato
#   render_paralelo('meu_video.py', dur_s, 'mudo.mp4')        # roda o script com F0/F1 em 2 processos e junta
#   exportar('mudo.mp4', 'mix.wav', 'video-6-tema-v1.mp4')    # 1080x1920, 30 fps, H.264 crf 23 (teto 12M), AAC 192k
#   folha_contato('video.mp4', 'folha.png', passo=1.5)        # para conferir (e para o crítico)
import subprocess, os, sys, tempfile, cv2, numpy as np
W, H, FPS = 1080, 1920, 30

def escritor(out, crf=19):
    """Abre um ffmpeg que recebe quadros BGR crus. Use p.stdin.write(fr.tobytes()); p.stdin.close(); p.wait()."""
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)

def faixa():
    """Faixa de quadros desta parte (variáveis F0/F1), para scripts renderizados em paralelo."""
    return int(os.environ.get('F0', 0)), int(os.environ.get('F1', 10 ** 9))

def render_paralelo(script, dur, saida, partes=2, args=()):
    n = int(dur * FPS); cortes = [n * k // partes for k in range(partes + 1)]; pedacos = []; procs = []
    for k in range(partes):
        p = f'{saida}.parte{k}.mp4'; pedacos.append(p)
        env = dict(os.environ, F0=str(cortes[k]), F1=str(cortes[k + 1]))
        procs.append(subprocess.Popen([sys.executable, script, p, *args], env=env))
    for p in procs:
        if p.wait() != 0: raise SystemExit('falhou uma parte da renderização')
    lst = tempfile.mktemp(suffix='.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in pedacos))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', saida], check=True)
    for p in pedacos: os.remove(p)
    return saida

def exportar(video, audio, saida):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '192k',
                    '-ar', '48000', '-movflags', '+faststart', '-shortest', saida], check=True)
    return saida

def medir_audio(arquivo):
    """Volume integrado (LUFS) e pico real (dBTP) do áudio final."""
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', arquivo, '-af', 'loudnorm=I=-14:TP=-1.5:print_format=summary', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    li = [l for l in r.splitlines() if 'Input Integrated' in l or 'Input True Peak' in l]
    return ' | '.join(l.strip() for l in li)

def folha_contato(video, saida, passo=1.5, colunas=8, larg=180):
    """Grade de quadros a cada `passo` segundos, com o tempo escrito, para revisão rápida."""
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout)
    alt = int(larg * H / W); ts = np.arange(0, dur, passo); ims = []
    for t in ts:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-vf', f'scale={larg}:{alt}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(p, np.uint8), cv2.IMREAD_COLOR) if p else np.zeros((alt, larg, 3), np.uint8)
        cv2.putText(im, f'{int(t // 60):02d}:{t % 60:04.1f}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 0), 3); cv2.putText(im, f'{int(t // 60):02d}:{t % 60:04.1f}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (60, 200, 240), 1)
        ims.append(im)
    while len(ims) % colunas: ims.append(np.zeros((alt, larg, 3), np.uint8))
    linhas = [np.hstack(ims[i:i + colunas]) for i in range(0, len(ims), colunas)]
    cv2.imwrite(saida, np.vstack(linhas)); return saida
