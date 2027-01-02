import json
def est(genero,cor,cenario):return f"Frame from a world-class feature film, {genero}. Real filmed scene on a real built set, photorealistic, 65mm film, fine grain, one soft directional key light, deep blacks with detail in the shadows, rigorous composition. {cenario} Dominant colour in sets, props and light: {cor}; skin tones stay natural. No text, no letters, no numbers, no logos."
ING=lambda c:f"a torn {c} paper cinema ticket with a perforated edge, completely blank"
BRO="a living green bean sprout with two fresh leaves"
T={
"tokyo-sonata":{"estilo":est("a restrained surreal family drama, tender and heartbreaking","brick red and terracotta","Modest contemporary Japanese family home and city, objects slightly worn."),"imagens":[
["01","Narrow entrance hall of a small Japanese house at dawn, front door open to cold blue light. An empty dark grey business suit stands upright by itself, as if worn by an invisible man, with white shirt and tie but no head and no hands, a leather briefcase hanging next to the sleeve. A pair of polished shoes under the trousers. Quiet and dignified, not scary."],
["02","A public park on a grey weekday morning. On a long row of benches sit twelve empty business suits, upright as if worn by invisible men, no heads, no hands, each with a small lunch box wrapped in red cloth on its lap. Autumn leaves on the ground. Perfectly symmetrical, melancholic, slightly absurd."],
["03","Family dinner table seen from the front, warm red pendant lamp. Three chairs are occupied: an invented Japanese mother in her forties in a terracotta cardigan, an invented teenage son in a school shirt, and at the head of the table an empty dark grey business suit sitting upright with no head and no hands, a bowl of rice steaming in front of it. Mother and son look down at their bowls and pretend everything is normal."],
["04","Close-up of a worn kitchen wall with faded red wallpaper. A long crack runs down the plaster. "+BRO+" grows out of the crack, and "+ING("brick red")+" is stuck inside it. Next to it hangs a slightly crooked family photo frame, its glass reflecting only light."],
["05","Extreme close-up of the breast pocket of an empty grey business suit jacket on a hanger. A homemade paper medal cut out by a child, coloured with red crayon and a ribbon, is pinned on the lapel. Soft window light, dust in the air, very tender."],
["06","Rush hour on a pedestrian crossing seen from above. Hundreds of hurried commuters in motion blur, and among them one single empty grey business suit standing perfectly still in the middle, no head, holding a briefcase. Red traffic light glow on the wet asphalt."],
["07","Dark living room at night, an old upright piano lit by one warm red lamp. The empty sleeve of a grey suit jacket hovers just above the piano keys, no hand inside, about to play the first note. Dust floating in the light."],
["08","The entrance hall of the small Japanese house in the morning, front door wide open to golden light. The empty grey business suit now lies collapsed on the floor by the shoes, the briefcase open and empty beside it. Wet bare footprints lead from the suit out through the door into the light. Hopeful."]]},
"the-contestant":{"estilo":est("an unsettling dark satire about television, funny at first and then shameful","deep moss green and glass green","1990s television studio and a tiny bare apartment. Nobody in the room is ever shown."),"imagens":[
["01","A tiny bare apartment room seen from a high corner like a security camera. Empty: one floor cushion, one low table with a lamp, and a magazine rack. Everything lit by a green glow. A small red recording light glows in the dark upper corner."],
["02","A miniature city skyline at dusk built entirely from thousands of stacked blank postcards, towers of cards rising from a tatami floor, lit from within by tiny green lights, a small lamp as the moon. Monumental, shot like a real metropolis."],
["03","A television studio audience of hundreds of invented people, tightly packed in rows, all laughing at the same time with open mouths, faces lit only by flickering green television light from the front. In the middle row one single woman is not laughing; she has just understood."],
["04","Dark museum hall. On a pedestal under a large glass bell jar, a perfect miniature furnished bedroom with its tiny lamp on. Around it, blurred silhouettes of visitors lean in, their breath fogging the glass."],
["05","A shiny purple aubergine wearing a tiny golden paper party crown sits alone on a wooden stool in the centre of a huge dark television stage, hit by a single spotlight, confetti falling slowly around it. Deadpan, absurd, lonely."],
["06","Close-up of a tatami floor covered with blank postcards. "+BRO+" pushes up between the cards, lifting them, with "+ING("moss green")+" caught on its stem. Green light from a small lamp."],
["07","A wall of forty old television sets stacked in a dark electronics shop window on a rainy night, all glowing with the same plain green light and no image. Dozens of people with umbrellas, seen from behind, stand watching and glued to it."],
["08","The inside of the bare room, seen from floor level toward its only door. Intense white light leaks from under the door with the shadows of many feet waiting on the other side. The round brass door handle is starting to turn."]]},
"berberian":{"estilo":est("a hypnotic psychological thriller about sound, where nothing frightening is ever shown","very dark purple and violet","1970s analogue sound studio: acoustic foam, reel-to-reel tape, warm glowing valves and dials."),"imagens":[
["01","A 1970s recording studio in darkness. A vintage microphone hangs from above over a single green cabbage placed on a velvet stool under a spotlight, like a diva about to sing. Empty chairs around."],
["02","A narrow waiting corridor with purple wallpaper. On a row of chairs sit vegetables as if they were nervous actors waiting for an audition: a watermelon, a cabbage, a bunch of celery, a marrow, each one on its own chair under its own small lamp. Deadpan and ominous."],
["03","Close-up of an invented sound engineer, a 55 year old Black woman with a short silver afro and large round headphones, purple shirt, lit from below by glowing dials. Her eyes are wide open and fixed on something we cannot see. Reflected light of a projector flickers on her face."],
["04","A playground swing hanging on long chains in the middle of a dark sound studio, moving by itself, blurred by motion. A microphone on a boom leans toward it. Purple light, a little fog on the floor."],
["05","A whole watermelon on a metal table in a dark studio, seen from the side. On the wall behind it, a huge soft shadow of a raised hand holding a kitchen knife. Only the shadow is visible. Nothing has been cut. Microphone in the foreground."],
["06","Reel-to-reel tape machine with magnetic tape spilling out and growing over the console like climbing vines. Among the tape loops, "+BRO+" climbs, and "+ING("dark purple")+" is caught between the reels. Glowing orange dials."],
["07","A glass of water on a mixing console in close-up, perfect concentric ripples trembling on the surface although nobody is there. Behind it, out of focus, the needles of the volume meters all jump to the maximum."],
["08","Empty recording studio, one chair pushed back. A pair of headphones lies on the console, still swinging slightly by its cable. Behind the dark glass of the booth, a small violet light has just switched on, and the microphone has turned toward the camera."]]}}
json.dump({k:{"estilo":v["estilo"],"imagens":[{"id":a,"en":b} for a,b in v["imagens"]]} for k,v in T.items()},open('pedidos.json','w'),ensure_ascii=False,indent=1)
for k,v in T.items():json.dump({"estilo":v["estilo"],"imagens":[{"id":a,"en":b} for a,b in v["imagens"]]},open(k+'.json','w'))
P=json.dumps(json.load(open('pedidos.json')),ensure_ascii=False,indent=1)
md=lambda s:{"cell_type":"markdown","metadata":{},"source":s}
co=lambda s:{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s}
C=[md("""# Trailers PCF · gerador de imagens em lote
**Antes de rodar**, no painel da direita (*Session options*): **Accelerator → GPU T4 x2** e **Internet → On**. Depois, **Run All**.

No fim, baixe o `trailers.zip` na aba **Output** e mande na conversa. Se a sessão cair, rode de novo: ele pula as imagens que já estão prontas.

Modelo: Z-Image Turbo (Apache-2.0, uso comercial liberado)."""),
co("""# O QUE GERAR
TRAILERS = ['tokyo-sonata', 'the-contestant', 'berberian']   # tire da lista o que não quiser
MODO = 'rascunho'    # 'rascunho' = rápido, para escolher · 'final' = tamanho maior, para montar
VARIACOES = 1        # quantas versões de cada cena
LARG, ALT, PASSOS = (576, 1024, 7) if MODO == 'rascunho' else (864, 1536, 9)"""),
co("""import os
os.environ['HF_HOME'] = '/tmp/hf'      # fora do /kaggle/working, que só tem 20 GB
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
!pip install -q -U diffusers transformers accelerate safetensors
import torch, diffusers
N = torch.cuda.device_count(); print('GPUs:', N, '| diffusers', diffusers.__version__)
assert N, 'Ligue a GPU: Session options > Accelerator > GPU T4 x2'"""),
co("PEDIDOS = "+P),
co("""# 1) Lê os textos uma vez só e libera a memória
import gc, time
from transformers import AutoTokenizer, AutoModel
from diffusers import ZImagePipeline, ZImageTransformer2DModel, AutoencoderKL, FlowMatchEulerDiscreteScheduler
M, B = 'Tongyi-MAI/Z-Image-Turbo', torch.bfloat16
OUT = '/kaggle/working/trailers'
fila = []
for t in TRAILERS:
    os.makedirs(f'{OUT}/{t}', exist_ok=True)
    for im in PEDIDOS[t]['imagens']:
        for v in range(1, VARIACOES + 1):
            arq = f"{OUT}/{t}/{im['id']}_v{v}_{MODO}.png"
            if not os.path.exists(arq): fila.append((arq, im['en'] + ' ' + PEDIDOS[t]['estilo'], 6 + v))
print(len(fila), 'imagens a gerar')
tok = AutoTokenizer.from_pretrained(M, subfolder='tokenizer')
te = AutoModel.from_pretrained(M, subfolder='text_encoder', dtype=B).to('cuda:0')
p = ZImagePipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(M, subfolder='scheduler'), vae=None, text_encoder=te, tokenizer=tok, transformer=None)
emb = {}
with torch.no_grad():
    for _, txt, _ in fila:
        if txt not in emb:
            emb[txt] = [e.cpu() for e in p.encode_prompt(txt, device='cuda:0', do_classifier_free_guidance=False, max_sequence_length=1024)[0]]
del te, p; gc.collect(); torch.cuda.empty_cache(); print('textos prontos')"""),
co("""# 2) Gera, com uma placa trabalhando ao lado da outra
import threading, queue
q = queue.Queue(); [q.put(x) for x in fila]
pipes = []
for g in range(N):
    d = f'cuda:{g}'
    tr = ZImageTransformer2DModel.from_pretrained(M, subfolder='transformer', torch_dtype=B, low_cpu_mem_usage=True).to(d)
    vae = AutoencoderKL.from_pretrained(M, subfolder='vae', torch_dtype=torch.float32).to(d); vae.enable_tiling()
    pp = ZImagePipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(M, subfolder='scheduler'), vae=vae, text_encoder=None, tokenizer=tok, transformer=tr)
    pp.set_progress_bar_config(disable=True); pipes.append(pp); gc.collect(); print('placa', g, 'pronta')
erros = []
def trabalha(g):
    d = f'cuda:{g}'
    while True:
        try: arq, txt, s = q.get_nowait()
        except queue.Empty: return
        t = time.time()
        try:
            with torch.no_grad():
                im = pipes[g](prompt_embeds=[e.to(d) for e in emb[txt]], negative_prompt_embeds=[], height=ALT, width=LARG, num_inference_steps=PASSOS, guidance_scale=0.0, generator=torch.Generator('cpu').manual_seed(s)).images[0]
            preta = max(b for _, b in im.getextrema()) < 12
            im.save(arq); print(('PRETA ' if preta else 'ok ') + arq.split('trailers/')[1], round(time.time() - t), 's', flush=True)
        except Exception as e:
            erros.append((arq, repr(e))); print('ERRO', arq, repr(e)[:300], flush=True); torch.cuda.empty_cache()
t0 = time.time(); ths = [threading.Thread(target=trabalha, args=(g,)) for g in range(N)]
[x.start() for x in ths]; [x.join() for x in ths]
print('Total:', round((time.time() - t0) / 60, 1), 'min | erros:', len(erros))"""),
co("""# 3) Mostra tudo e prepara o arquivo para baixar
import glob, shutil
from PIL import Image
from IPython.display import display
for t in TRAILERS:
    f = sorted(glob.glob(f'{OUT}/{t}/*_{MODO}.png'))
    if not f: continue
    c = min(8, len(f)); l = -(-len(f) // c); W = Image.new('RGB', (c * 200, l * 356), '#15110c')
    for i, x in enumerate(f): W.paste(Image.open(x).resize((196, 348)), ((i % c) * 200 + 2, (i // c) * 356 + 4))
    print(t); display(W)
shutil.make_archive('/kaggle/working/trailers', 'zip', OUT); print('Pronto: baixe trailers.zip na aba Output')""")]
json.dump({"cells":C,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"},"kaggle":{"accelerator":"nvidiaTeslaT4","isGpuEnabled":True,"isInternetEnabled":True}},"nbformat":4,"nbformat_minor":5},open('trailers-pcf-kaggle.ipynb','w'),ensure_ascii=False,indent=1)
import ast
for c in C:
    if c['cell_type']=='code':ast.parse('\n'.join(x for x in c['source'].split('\n') if not x.startswith('!')))
print('ok',[len(v['imagens']) for v in T.values()])
