#!/usr/bin/env python3
"""Imagens da prévia do link (WhatsApp, Instagram, etc.) de cada filme: public/og/<chave>.jpg (1200x630) e a versão escura <chave>-e.jpg (14/12/2026).

11/12/2026 (André): o link /f/<código> de um filme compartilhado mostra, na conversa, o card do filme.
O card é desenhado pela MESMA função do site (shImage, em public/app.js), num Chrome sem tela, e encaixado
numa imagem larga com a marca. Ao final, grava functions/_og.js com a lista de filmes que têm imagem
(filme sem imagem usa a imagem geral do site).

Uso (rodar de novo quando entrarem filmes novos ou mudar o Grau de Feijão publicado):
  node scripts/og-linhas.mjs > /tmp/rows.json   # linhas do catálogo como o site recebe
  python3 scripts/og-imagens.py /tmp/rows.json  # precisa de playwright e de um Chrome
Opcional: SO="Título (ano)" gera só esse filme.
"""
import base64, hashlib, http.server, json, os, sys, threading, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
OUT = os.path.join(PUB, 'og')
rows = json.load(open(sys.argv[1]))
so = os.environ.get('SO')
if so: rows = [r for r in rows if r[0] == so]
os.makedirs(OUT, exist_ok=True)

def chave(t):  # o mesmo cálculo de functions/_filme_link.js (ogChave)
    return hashlib.sha256(('pcf-og|' + t).encode()).hexdigest()[:16]

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PUB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_address[1]}'
app = open(os.path.join(PUB, 'app.js'), encoding='utf8').read() + '\nwindow.__og = { shImage, last: () => SH_LAST };\n'

COMPOE = """async ([row, tema]) => {
  // 14/12/2026 (André): duas versões, clara e escura (link compartilhado do modo escuro usa a escura, <chave>-e.jpg)
  const dk = tema === 'dark', T = dk ? { b0: '#26211c', b1: '#121012', card: '#2a2622', ink: '#f3e7cf', red: '#ff9a85', soft: '#b9ad9c', sel: '#ffd76a', veu: 'rgba(28,26,23,.14)', sh: 'rgba(0,0,0,.55)' } : { b0: '#fdf8ee', b1: '#f1e4cb', card: '#fffaf2', ink: '#25221f', red: '#a51d26', soft: '#6b6157', sel: '#8a3a24', veu: 'rgba(253,248,238,.12)', sh: 'rgba(90,50,20,.25)' };
  const blob = await window.__og.shImage(row, { tema: dk ? 'dark' : 'light' }); const r = window.__og.last();
  const img = await createImageBitmap(blob);
  const W = 1200, H = 630, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d');
  const g = c.createRadialGradient(W * 0.72, H / 2, 40, W * 0.72, H / 2, 900); g.addColorStop(0, T.b0); g.addColorStop(1, T.b1); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const pad = 34, s = Math.min((H - 2 * pad - 44) / r.CH, 540 / r.CW);
  const cw = r.CW * s, hh = r.CH * s, x = W - cw - 44, y = (H - hh - 44) / 2;
  c.save(); c.shadowColor = T.sh; c.shadowBlur = 36; c.shadowOffsetY = 12; c.fillStyle = T.card;
  c.beginPath(); c.roundRect(x, y, cw, hh, 14 * (1000 / 351) * s); c.fill(); c.restore();
  // 13/12/2026 (André): card com um leve desfoque, para instigar a abrir o link; no meio, o convite para descobrir
  c.save(); c.beginPath(); c.roundRect(x, y, cw, hh, 14 * (1000 / 351) * s); c.clip(); c.filter = 'blur(7.5px)'; c.drawImage(img, r.X, r.Y, r.CW, r.CH, x - 4, y - 4, cw + 8, hh + 8); c.filter = 'none';
  c.fillStyle = T.veu; c.fillRect(x, y, cw, hh); c.restore();
  // (13/12/2026: sem selo por cima; só o desfoque)
  const L = 54, TW = x - L - 30;
  c.fillStyle = T.ink; c.font = 'italic 800 64px "Barlow Condensed"'; c.fillText('PIPOCA', L, 200);
  c.fillStyle = T.red; c.fillText('COM FEIJÃO', L, 262);
  c.fillStyle = T.soft; c.font = '400 25px Inter'; c.fillText('Critério na curadoria', L, 312); c.fillText('e caos na combinação', L, 344);
  // 11/12/2026 (André): sem a frase de toque (parecia que o filme ia tocar); no lugar, o selo do Instagram, como nos stories
  c.font = '700 26px "Barlow Condensed"'; c.letterSpacing = '1px'; const sg = 'SIGA @PIPOCACOMFEIJAO1', sw = c.measureText(sg).width + 44, sh = 46, sy = 400;
  c.beginPath(); c.roundRect(L, sy, sw, sh, sh / 2); c.fillStyle = 'rgba(201,154,28,.10)'; c.fill(); c.lineWidth = 2; c.strokeStyle = '#c99a1c'; c.stroke();
  c.fillStyle = T.sel; c.fillText(sg, L + 22, sy + 32); c.letterSpacing = '0px';
  // 11/12/2026 (André): o site fica logo abaixo do card, como assinatura dele; sem o @ (a prévia já leva ao site)
  c.fillStyle = T.red; c.font = '700 24px Inter'; c.textAlign = 'right'; c.fillText('pipocacomfeijao.com.br', x + cw, y + hh + 36); c.textAlign = 'left';
  return cv.toDataURL('image/jpeg', 0.84);
}"""

feitos = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
    pg = b.new_page()
    def rota(route):
        u = route.request.url
        if '/app.js' in u: return route.fulfill(body=app, content_type='text/javascript')
        if '/api/' in u: return route.fulfill(body='{}', content_type='application/json')
        if not u.startswith(base): return route.abort()
        return route.continue_()
    pg.route('**/*', rota)
    pg.goto(base + '/', wait_until='load')
    pg.wait_for_function('window.__og')
    pg.evaluate("document.fonts.load('italic 800 40px \"Barlow Condensed\"')")
    pg.evaluate("Promise.all([document.fonts.load('700 24px Inter'), document.fonts.load('400 25px Inter'), document.fonts.load('700 26px \"Barlow Condensed\"')])")
    for i, row in enumerate(rows):
        for tema, suf in (('light', ''), ('dark', '-e')):
            url = pg.evaluate(COMPOE, [row, tema])
            open(os.path.join(OUT, chave(row[0]) + suf + '.jpg'), 'wb').write(base64.b64decode(url.split(',', 1)[1]))
        feitos.append(row[0])
        if i % 50 == 0: print(i, row[0], flush=True)
    b.close()
srv.shutdown()

# 11/12/2026: com SO, junta o filme novo à lista que já existe (antes a lista só era gravada na geração completa)
if so:
    import re
    atual = open(os.path.join(ROOT, 'functions', '_og.js'), encoding='utf8').read()
    feitos = sorted(set(json.loads(re.search(r'new Set\((\[.*\])\)', atual, re.S).group(1))) | set(feitos))
if True:
    lista = json.dumps(sorted(feitos), ensure_ascii=False)
    open(os.path.join(ROOT, 'functions', '_og.js'), 'w', encoding='utf8').write(
        '// Gerado por scripts/og-imagens.py: filmes com imagem de prévia do link em public/og/<chave>.jpg.\n'
        f'export default new Set({lista});\n')
print('ok', len(feitos))
