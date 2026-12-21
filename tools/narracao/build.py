import json, re
roteiro = open('docs/roteiros/video5-rocky-all-in.txt', encoding='utf-8').read()
paras = [p.strip() for p in roteiro.split('\n\n')]
paras = [p for p in paras if p and not p.startswith('[') and not p.startswith('VÍDEO')]
gancho = paras[:3]   # frase de choque, "E um de vocês...", "Vem comigo..."
resto = paras[3:]

cells = []
def md(s): cells.append({"cell_type":"markdown","metadata":{},"source":s})
def code(s): cells.append({"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s})

md("""# Teste de narração · VoxCPM2 (grátis e com uso comercial) × ElevenLabs

Roteiro do **vídeo 5 "A mesa do all in"**, para comparar com a narração do Rafael no ElevenLabs.

**Antes de rodar:** no painel da direita, em *Session options*, escolha **Accelerator → GPU T4 x2** e ligue **Internet** (precisa do celular verificado no Kaggle). Depois, *Run All*.

Passos:
1. Instala e carrega o VoxCPM2 (licença Apache-2.0: uso comercial liberado).
2. Cria **3 vozes candidatas** por descrição (nenhuma é clone de ninguém).
3. Você escolhe uma no campo `VOZ_ESCOLHIDA` e roda o resto: o vídeo inteiro é narrado com a mesma voz.
4. Baixe o `narracao_voxcpm.zip` na aba *Output*.""")

code("""!nvidia-smi --query-gpu=name,memory.total --format=csv
!pip install -q voxcpm soundfile
import torch; print('torch', torch.__version__, '| GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NENHUMA (ligue a GPU T4!)')""")

code("""import os, json, time, re, numpy as np, soundfile as sf
from IPython.display import Audio, display
from huggingface_hub import snapshot_download
from voxcpm import VoxCPM

OUT = '/kaggle/working/narracao'; os.makedirs(OUT, exist_ok=True)
pasta = snapshot_download('openbmb/VoxCPM2', local_dir='/kaggle/working/VoxCPM2')

def carregar():
    # optimize=False: o torch.compile costuma falhar na T4
    return VoxCPM.from_pretrained(pasta, load_denoiser=False, optimize=False)

model = carregar()
SR = model.tts_model.sample_rate
try:
    t = model.generate(text='Teste rápido de voz.', cfg_value=2.0, inference_timesteps=10)
    assert np.isfinite(t).all() and len(t) > SR * 0.3
    print('OK em bfloat16')
except Exception as e:
    # A T4 não tem bfloat16 nativo: se der erro, troca para float16
    print('bfloat16 falhou na T4 (', e, ') → trocando para float16')
    cfg = json.load(open(f'{pasta}/config.json')); cfg['dtype'] = 'float16'
    json.dump(cfg, open(f'{pasta}/config.json', 'w'))
    del model; torch.cuda.empty_cache(); model = carregar()
print('Taxa de amostragem:', SR)""")

md("""## 1. Três vozes candidatas
A descrição vai entre parênteses no começo do texto. Ouça as três e escolha.""")

amostra = "Você acaba de se sentar numa mesa de pôquer com Walt Disney, Sylvester Stallone e Francis Ford Coppóla. Todos têm algo em comum: estão prestes a apostar tudo!"
code(f"""AMOSTRA = {json.dumps(amostra, ensure_ascii=False)}

VOZES = {{
  1: "(Adult Brazilian man from Rio de Janeiro, carioca accent, warm and charismatic storyteller voice, curious and engaging, medium pitch, natural Brazilian Portuguese)",
  2: "(Brazilian Portuguese male narrator, deep and smooth documentary voice, carioca accent, intriguing and confident, clear diction)",
  3: "(Young adult Brazilian man, carioca accent, energetic and friendly social media storyteller, lively rhythm, expressive Brazilian Portuguese)",
}}
for n, desc in VOZES.items():
    wav = model.generate(text=desc + AMOSTRA, cfg_value=2.0, inference_timesteps=10)
    sf.write(f'{{OUT}}/voz{{n}}.wav', wav, SR)
    print(f'Voz {{n}}  ({{len(wav)/SR:.1f}} s)'); display(Audio(wav, rate=SR))""")

md("""Nenhuma agradou? Rode a célula de cima de novo (cada rodada sai diferente) ou mude as descrições.
Quer testar **a sua própria voz**? Envie um áudio limpo de ~10–20 s em *Add Input* e coloque o caminho em `MINHA_VOZ` (só a sua voz ou a de quem autorizou).""")

code("""VOZ_ESCOLHIDA = 1     # 1, 2 ou 3
MINHA_VOZ = None      # ex.: '/kaggle/input/minha-voz/voz.wav' (tem prioridade se preenchido)

REF = MINHA_VOZ or f'{OUT}/voz{VOZ_ESCOLHIDA}.wav'
display(Audio(REF))""")

md("""## 2. Narração do vídeo 5
Igual ao ElevenLabs: **gancho** mais vivo e variado, **resto** mais estável. Aqui isso é feito com uma instrução de estilo (entre parênteses) e o `cfg_value`.
Pronúncias corrigidas no dicionário `PRONUNCIA`.""")

code(f"""GANCHO = {json.dumps(gancho, ensure_ascii=False, indent=1)}
RESTO = {json.dumps(resto, ensure_ascii=False, indent=1)}

PRONUNCIA = {{'Coppola': 'Coppóla'}}
ESTILO_GANCHO = '(intense, lively and varied intonation, building suspense)'
ESTILO_RESTO = '(steady, clear storytelling, natural pace)'

def ajustar(t):
    for a, b in PRONUNCIA.items(): t = t.replace(a, b)
    return t

def frases(p, limite=35):
    # quebra parágrafos longos em blocos de até ~35 palavras (mais estável)
    partes, atual = [], ''
    for f in re.split(r'(?<=[.!?])\\s+', p):
        if atual and len((atual + ' ' + f).split()) > limite:
            partes.append(atual); atual = f
        else:
            atual = (atual + ' ' + f).strip()
    if atual: partes.append(atual)
    return partes

def narrar(paragrafos, estilo, cfg, nome):
    pedacos = []
    for p in paragrafos:
        for bloco in frases(ajustar(p)):
            w = model.generate(text=estilo + bloco, reference_wav_path=REF,
                               cfg_value=cfg, inference_timesteps=10)
            pedacos += [w, np.zeros(int(SR * 0.25), dtype=np.float32)]
        pedacos.append(np.zeros(int(SR * 0.35), dtype=np.float32))
    wav = np.concatenate(pedacos)
    wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
    sf.write(f'{{OUT}}/{{nome}}.wav', wav, SR)
    palavras = sum(len(p.split()) for p in paragrafos)
    print(f'{{nome}}: {{len(wav)/SR:.1f}} s · {{palavras / (len(wav)/SR):.2f}} palavras/s (meta do PCF: 3,0)')
    display(Audio(wav, rate=SR))
    return wav

t0 = time.time()
g = narrar(GANCHO, ESTILO_GANCHO, 1.6, 'gancho')
r = narrar(RESTO,  ESTILO_RESTO,  2.2, 'resto')
sf.write(f'{{OUT}}/video5_completo.wav', np.concatenate([g, np.zeros(int(SR*0.5), dtype=np.float32), r]), SR)
print(f'Tempo de geração: {{(time.time()-t0)/60:.1f}} min')""")

code("""!cd /kaggle/working && zip -qr narracao_voxcpm.zip narracao && ls -lh narracao_voxcpm.zip
print('Pronto: baixe narracao_voxcpm.zip na aba Output (à direita).')""")

md("""## Como comparar
- Ouça `video5_completo.wav` ao lado da narração do Rafael (ElevenLabs) do mesmo vídeo.
- Pontos que decidem: sotaque brasileiro (não lusitano), naturalidade das pausas, nomes próprios, números por extenso e se a voz se mantém igual do começo ao fim.
- Se ficar lento, a velocidade se ajusta na edição, como já é feito hoje.""")

nb = {"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
      "language_info":{"name":"python"},"kaggle":{"accelerator":"nvidiaTeslaT4","isInternetEnabled":True,"isGpuEnabled":True}},
      "nbformat":4,"nbformat_minor":5}
json.dump(nb, open('tools/narracao/teste_narracao_voxcpm2.ipynb','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(gancho), len(resto), sum(len(p.split()) for p in paras))
