# Vídeo 4 — animação "duas notas" do Tubarão: mar escuro, duas notas surgindo como ondas,
# cada vez mais rápidas, e a barbatana cortando a água no fim.
# uso: python3 duas_notas.py saida.mp4 [duracao=5.6]
import sys, math, subprocess
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1]; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 5.6
SURF = 1080  # linha do mar
GOLD = (0.89, 0.74, 0.42); CREAM = (0.95, 0.90, 0.80)
# batidas: nota 1 (grave) e nota 2 (meio tom acima), acelerando
BEATS = [0.15, 1.10, 1.95, 2.55, 3.05, 3.45, 3.78, 4.04, 4.25, 4.42, 4.56, 4.68, 4.79]
import os, json
if os.environ.get('BEATS'): BEATS = json.loads(os.environ['BEATS'])
FIN0 = float(os.environ.get('FIN0', 3.6))

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def bg(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, SURF)
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.06); g.add_color_stop_rgb(1, 0.09, 0.07, 0.10)
    ctx.set_source(g); ctx.rectangle(0, 0, W, SURF); ctx.fill()
    # lua/brilho quente atrás (identidade: brilho vinho)
    r = cairo.RadialGradient(540, 620, 0, 540, 620, 620)
    r.add_color_stop_rgba(0, 0.45, 0.12, 0.14, 0.35); r.add_color_stop_rgba(1, 0.45, 0.12, 0.14, 0)
    ctx.set_source(r); ctx.rectangle(0, 0, W, SURF); ctx.fill()
    g = cairo.LinearGradient(0, SURF, 0, H)
    g.add_color_stop_rgb(0, 0.04, 0.10, 0.13); g.add_color_stop_rgb(1, 0.01, 0.02, 0.03)
    ctx.set_source(g); ctx.rectangle(0, SURF, W, H - SURF); ctx.fill()
    # reflexo do brilho na água
    for i in range(26):
        y = SURF + 12 + i * i * 1.25
        a = 0.22 * (1 - i / 26)
        w = 260 + i * 14
        off = 30 * math.sin(t * 1.7 + i * 0.9)
        ctx.set_source_rgba(0.75, 0.30, 0.28, a); ctx.set_line_width(2 + i * 0.12)
        ctx.move_to(540 - w / 2 + off, y); ctx.line_to(540 + w / 2 + off * 0.6, y); ctx.stroke()
    # ondas
    for k in range(14):
        y0 = SURF + 8 + k * k * 4.2
        amp = 3 + k * 1.1; fr = 0.010 - k * 0.0003; sp = 1.4 + k * 0.15
        ctx.set_source_rgba(0.45, 0.62, 0.66, 0.16 - k * 0.009); ctx.set_line_width(1.5 + k * 0.2)
        ctx.move_to(0, y0)
        for x in range(0, W + 20, 20):
            ctx.line_to(x, y0 + amp * math.sin(x * fr + t * sp + k))
        ctx.stroke()

def note(ctx, cx, cy, s, a, glow):
    # nota musical (colcheia) desenhada
    if a <= 0: return
    rg = cairo.RadialGradient(cx + s * 0.3, cy - s * 0.7, 0, cx + s * 0.3, cy - s * 0.7, s * 2.6)
    rg.add_color_stop_rgba(0, *GOLD, a * glow * 0.32); rg.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(rg); ctx.arc(cx + s * 0.3, cy - s * 0.7, s * 2.6, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.35); ctx.scale(1.0, 0.72)
    ctx.arc(0, 0, s * 0.5, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*GOLD, a); ctx.fill()
    sx = cx + s * 0.44
    ctx.set_line_width(s * 0.11); ctx.move_to(sx, cy - s * 0.1); ctx.line_to(sx, cy - s * 1.9); ctx.stroke()
    ctx.move_to(sx, cy - s * 1.9)
    ctx.curve_to(sx + s * 0.15, cy - s * 1.3, sx + s * 0.95, cy - s * 1.25, sx + s * 0.62, cy - s * 0.55)
    ctx.curve_to(sx + s * 0.70, cy - s * 1.05, sx + s * 0.20, cy - s * 1.30, sx, cy - s * 1.45)
    ctx.close_path(); ctx.fill()

def ripple(ctx, cx, age, strength):
    for j in range(3):
        aa = age - j * 0.12
        if aa < 0: continue
        r = 40 + aa * 520
        al = max(0, 0.55 * strength * (1 - aa / 1.1))
        if al <= 0: continue
        ctx.save(); ctx.translate(cx, SURF + 6); ctx.scale(1, 0.16)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*CREAM, al); ctx.set_line_width(3); ctx.stroke()

def fin(ctx, t):
    t0, t1 = FIN0, DUR + 0.3
    if t < t0: return
    p = (t - t0) / (t1 - t0)
    x = -160 + p * (W + 320)
    y = SURF + 20
    ctx.set_source_rgba(0.02, 0.03, 0.04, 0.96)
    k = 1.6
    ctx.move_to(x - 70 * k, y); ctx.curve_to(x - 40 * k, y - 60 * k, x + 10 * k, y - 150 * k, x + 30 * k, y - 190 * k)
    ctx.curve_to(x + 40 * k, y - 120 * k, x + 60 * k, y - 40 * k, x + 95 * k, y); ctx.close_path(); ctx.fill()
    # rastro na água
    ctx.set_source_rgba(*CREAM, 0.35); ctx.set_line_width(2.5)
    for k in range(4):
        ctx.move_to(x - 80 - k * 60, y + 4 + k * 3); ctx.line_to(x - 140 - k * 70, y + 10 + k * 5); ctx.stroke()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    # leve aproximação lenta
    z = 1.0 + 0.05 * ease(t / DUR)
    ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-540, -960)
    bg(ctx, t)
    for i, b in enumerate(BEATS):
        age = t - b
        if age < 0: continue
        hi = i % 2 == 1
        cx = 400 if not hi else 680
        strength = 1.0 if i < 2 else 0.8
        ripple(ctx, cx, age, strength)
        # a nota sobe da água e se apaga
        life = 0.95 if i < 2 else max(0.35, 0.9 - i * 0.06)
        if age < life:
            p = age / life
            rise = ease(min(1, p * 2.2))
            cy = SURF - 30 - rise * (380 if hi else 320)
            a = min(1, p * 6) * (1 - ease((p - 0.55) / 0.45))
            sc = 120 + 40 * rise
            note(ctx, cx, cy, sc, a, 1.0)
    fin(ctx, t)
    # vinheta
    v = cairo.RadialGradient(540, 960, 500, 540, 960, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    ctx.identity_matrix(); ctx.set_source(v); ctx.rectangle(0, 0, W, H); ctx.fill()
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data())
    return buf[:, :, :3].copy()  # BGRA -> BGR

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
n = int(DUR * FPS)
for i in range(n):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
print('ok', OUT, n, 'quadros')
