"""Fundo "arena de luta" para o gancho do vídeo 2 (Carminha, Capitão Ri e T-rex).
Remete à tela de seleção de lutador dos jogos de luta dos anos 90, com a paleta do Pipoca com Feijão
(vinho, dourado, vermelho), sem nenhum elemento de jogo real.
Fica o tempo todo atrás dos personagens: um por vez e os três juntos.
Uso no gancho.py:  from fundo_arena import fundo_arena  e trocar fundo(t) por fundo_arena(t, hit)
(hit = segundos desde a última entrada de personagem, para o pulso de luz)."""
import math, numpy as np, cv2

W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = 540.0, 820.0
ANG = np.arctan2(yy - CY, xx - CX)
RAD = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
VIG = (1 - 0.6 * np.clip(((xx - 540) / 720) ** 2 + ((yy - 860) / 1150) ** 2, 0, 1))[..., None]

# base em BGR: vinho escuro em cima, quase preto embaixo
_base = np.empty((H, W, 3), np.float32)
k = (yy / H)[..., None]
_base[:] = np.array([30, 14, 52], np.float32) * (1 - k) + np.array([16, 8, 18], np.float32) * k

# retícula (meio-tom) fixa, mais densa perto do centro
_ht = np.zeros((H, W), np.float32)
for y in range(0, H, 22):
    for x in range(0, W, 22):
        r = 4.2 * max(0.0, 1 - math.hypot(x - CX, y - CY) / 900)
        if r > 0.6: cv2.circle(_ht, (x + (11 if (y // 22) % 2 else 0), y), int(round(r)), 1.0, -1, cv2.LINE_AA)
_ht = _ht[..., None]

# linhas de TV de tubo
_scan = np.ones((H, W, 1), np.float32); _scan[::4] = 0.86

# piso em perspectiva (grade dourada) — horizonte em y=1180
HZ = 1180
def _piso(t):
    p = np.zeros((H, W), np.float32)
    for i in range(-14, 15):  # linhas que fogem para o centro
        cv2.line(p, (int(CX + i * 30), HZ), (int(CX + i * 260), H), 1.0, 2, cv2.LINE_AA)
    off = (t * 0.9) % 1.0
    for j in range(14):  # linhas horizontais vindo em direção a quem assiste
        z = (j + off) / 14.0
        y = int(HZ + (H - HZ) * z ** 2.2)
        cv2.line(p, (0, y), (W, y), 1.0, 2, cv2.LINE_AA)
    fade = np.clip((yy - HZ) / 500.0, 0, 1)
    return (p * fade)[..., None]

def fundo_arena(t, hit=99.0):
    b = _base.copy()
    # raios girando devagar (tela de "VS")
    rays = (np.sin(ANG * 18 + t * 0.6) > 0.55).astype(np.float32)
    rays *= np.clip(1 - RAD / 1500, 0, 1) * np.clip(RAD / 160, 0, 1)
    b += rays[..., None] * np.array([18, 26, 90], np.float32)
    # brilho central que pulsa a cada personagem que entra
    pulse = 0.55 + 0.15 * math.sin(t * 2.0) + 0.9 * math.exp(-hit * 4.0)
    glow = np.exp(-(RAD / 520) ** 2)[..., None]
    b += glow * np.array([30, 120, 230], np.float32) * pulse
    b += _ht * np.array([20, 60, 120], np.float32) * (0.5 + 0.3 * pulse)
    b += _piso(t) * np.array([40, 150, 230], np.float32) * 0.8
    # faíscas subindo
    rng = np.random.default_rng(7)
    for i in range(40):
        x0 = rng.uniform(0, W); sp = rng.uniform(60, 180); ph = rng.uniform(0, 30)
        y = H - ((t * sp + ph * 60) % (H + 200))
        x = x0 + 18 * math.sin(t * 2 + i)
        cv2.circle(b, (int(x), int(y)), int(rng.uniform(2, 4)), (90, 200, 255), -1, cv2.LINE_AA)
    b = b * VIG * _scan
    return np.clip(b, 0, 255).astype(np.uint8)
