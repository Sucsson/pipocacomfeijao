import json,html,re,asyncio,unicodedata
from playwright.async_api import async_playwright as P
h=html.escape
T=json.load(open('/home/claude/vis/tf/d.json'));D=json.load(open('/home/claude/vis/cat.json'))
PN=dict(E=('E se…?','vermelho-tijolo','#a93424'),T=('Tempo fora de ordem','azul-petróleo','#284f55'),R=('Realidades alternativas','dourado','#c99a1c'),A=('Amores incomuns','rosa-antigo','#c8607e'),I=('Jogos de identidade','roxo','#6c5aa8'),X=('O impossível acontece','laranja','#d9682b'),S=('Experimentos psicológicos','verde','#4f7a3a'),D=('Destinos improváveis','azul','#2f6f8f'),M=('Mundos imaginários','verde-água','#3e8a7e'))
EM=dict(r='dar boas risadas',a='se apaixonar',i='sair inspirado',p='pensar na vida',n='dar um nó na cabeça',s='viver reviravoltas insanas',g='roer as unhas',d='não dormir à noite',e='se emocionar',v='viajar sem sair do lugar',b='ficar de boca aberta',c='ver abraçado')
CSS='''@page{size:A4;margin:17mm 16mm 16mm}*{box-sizing:border-box;margin:0}@font-face{font-family:BC;font-weight:800;src:url(../arv/barlow-condensed-latin-800-normal.woff2)}@font-face{font-family:IN;src:url(../arv/inter-latin-400-normal.woff2)}
body{font:10.5pt/1.5 IN,Arial,sans-serif;color:#1b1510;-webkit-print-color-adjust:exact}h1{font:800 42pt/.95 BC;text-transform:uppercase;margin-bottom:10pt}h2{font:800 20pt/1.05 BC;text-transform:uppercase;margin:18pt 0 6pt}h3{font:800 14pt/1.1 BC;margin:12pt 0 4pt}p{margin:0 0 7pt;orphans:3;widows:3}ol,ul{padding-left:18pt;margin-bottom:8pt}li{margin:4pt 0}h2,h3{break-after:avoid}
.fx{color:#fff;padding:11pt 14pt 12pt;border-radius:7pt;margin-bottom:11pt}.fx b{display:block;font:800 27pt/1 BC;margin:3pt 0}.fx span{font-size:10pt}.fi{break-before:page}.pd p{margin-bottom:6pt}
.cf{break-inside:avoid;padding:8pt 0 9pt 11pt;border-left:5pt solid var(--c);margin-bottom:9pt}.cf h3{margin:0 0 3pt;font-size:15pt}.cf p{margin:0 0 2pt;font-size:10pt;line-height:1.42}table{border-collapse:collapse;width:100%;margin:4pt 0 10pt}td,th{text-align:left;padding:4pt 8pt 4pt 0;border-bottom:.6pt solid #b9ab95;vertical-align:top}.ix{columns:2;column-gap:20pt;font-size:10pt}.ix p{margin:0 0 3pt;break-inside:avoid}'''
REG=[re.sub(r'\*\*','',re.sub(r'^\d+\. ','',l)) for l in open('/home/claude/vis/tf/reg.md').read().split('\n') if re.match(r'\d+\.',l)]
def grad(c):
    c=c if len(c)>1 else c*2;return f'background:linear-gradient(100deg,color-mix(in srgb,{c[0]} 78%,#1b1510),color-mix(in srgb,{c[1]} 78%,#1b1510))'
tab='<table><tr><th>Premissa</th><th>Cor do trailer</th></tr>'+''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a,b,_ in PN.values())+'</table>'
# 1) os 16
a=f'''<h1>Trailers: 16 filmes</h1><h2>ChatGPT, leia primeiro</h2><p>Este PDF traz a direção de arte de 16 trailers de até 30 segundos do Pipoca com Feijão. Cada filme tem um pedido de imagens completo.</p>
<ol><li>Quando eu disser o nome de um filme, abra a seção dele e siga só o pedido de imagens dessa seção.</li><li>Gere apenas a imagem 1. Espere eu escrever "próxima" para gerar a seguinte.</li><li>Nunca junte duas cenas numa imagem só e nunca misture filmes.</li><li>Mantenha em todas as imagens do filme os mesmos rostos, as mesmas cores e a mesma fotografia da imagem 1.</li><li>Se eu pedir ajuste, refaça a mesma imagem antes de seguir.</li></ol>
<h2>Filmes</h2><div class="ix">'''+''.join(f'<p>{i}. {h(f["t"])} ({f["a"]}), {f["n"]} imagens</p>' for i,f in enumerate(T,1))+'</div>'
for i,f in enumerate(T,1):
    a+=f'''<section class="fi"><div class="fx" style="{grad(f['c'])}"><span>{h(f['pn'])}</span><b>{i}. {h(f['t'])} ({f['a']})</b><span>{f['n']} imagens</span></div><h3>A direção</h3><p><b>Faz sentir:</b> {h(f['sentir'])}</p><p><b>Ideia do trailer:</b> {h(f['motor'])}</p><p><b>Corta em:</b> {h(f['corte'])}</p><p><b>Trilha:</b> {h(f['som'])}</p><h3>Pedido de imagens: {h(f['t'])}</h3><div class="pd">'''+''.join(f'<p>{re.sub(r"^(Imagem [0-9]+[.])",r"<b>\1</b>",h(x))}</p>' for x in f['ped'].split('\n') if x.strip())+'</div></section>'
# 2) catálogo
k=lambda d:unicodedata.normalize('NFD',re.sub(r'^(O|A|Os|As|The|Um|Uma) ','',d[0])).encode('ascii','ignore').decode().lower()
D.sort(key=k);tem={(f['t'].split(' (')[0],f['a']) for f in T}
NM={'Coherence (2013)','Toni Erdmann (2016)','Mais Estranho que a Ficção (2006)','A Onda (2008)','A Vida em Preto e Branco (Pleasantville, 1998)','Tokyo Sonata (2008)','Vidas em Jogo (The Game, 1997)','Berberian Sound Studio (2012)','Alquimia das Almas (2022)','Reality (2012)','Metrópolis (1927)','Ela (2013)','Experimenter (2015)','Megalópolis (2024)','O Show de Truman (1998)','The Contestant (2023)'}
ex=next(f for f in T if f['s']=='a-onda')
b=f'''<h1>Catálogo completo para trailers</h1><h2>ChatGPT, leia primeiro</h2><p>Este PDF traz as fichas dos {len(D)} títulos do acervo do Pipoca com Feijão, em ordem alfabética e numerados. Você é o diretor de arte dos trailers.</p>
<p>Quando eu disser o nome ou o número de um título, faça nesta ordem:</p><ol><li>Leia a ficha inteira dele neste PDF. Some o que você sabe com segurança sobre o filme e diga quando não souber.</li><li>Escreva a direção no formato abaixo, seguindo as regras.</li><li>Espere o meu OK.</li><li>Gere a imagem 1. Só passe para a seguinte quando eu escrever "próxima".</li></ol>
<h2>Formato da direção</h2><ol><li><b>Faz sentir:</b> uma frase.</li><li><b>Ideia do trailer:</b> uma tensão simples, que se entende sem narração.</li><li><b>Corta em:</b> o instante antes de a tensão se resolver.</li><li><b>Trilha:</b> uma frase, na emoção do filme.</li><li><b>Mundo visual:</b> cenários, luz, cores e personagens inventados.</li><li><b>7 imagens numeradas:</b> uma cena completa por imagem, em 2 a 4 frases, cada uma com uma ideia própria. A imagem 7 repete o enquadramento da 1 com tudo mudado, ou é o instante do corte.</li></ol>
<h2>Regras</h2><ol>{''.join(f'<li>{h(x)}</li>' for x in [*REG[:3],'Imagens inéditas, feitas só para o assinante.',*REG[4:7],'Só trilha e imagem: sem narração e sem spoiler.',REG[10]])}<li>Imagens verticais 9:16, com aparência de cena filmada com atores e cenários reais, película 65 mm, uma fonte de luz principal por cena. Nada de ilustração, 3D ou foto publicitária.</li><li>Nenhum texto, letra, número, logotipo ou moldura. Nada de sangue, nudez ou violência, mesmo em filmes de terror: o medo vem do que não se vê.</li></ol>
<h2>Cor por premissa</h2><p>Com duas premissas, use as duas cores.</p>{tab}<h2>Exemplo pronto: {h(ex['t'])}</h2><p><b>Faz sentir:</b> {h(ex['sentir'])}</p><p><b>Ideia do trailer:</b> {h(ex['motor'])}</p><p><b>Corta em:</b> {h(ex['corte'])}</p><p><b>Trilha:</b> {h(ex['som'])}</p>'''+''.join(f'<p><b>Imagem {i}.</b> {h(x)}</p>' for i,x in enumerate(ex['im'],1))+'<h1 class="fi">Fichas</h1>'
for i,d in enumerate(D,1):
    t=d[20] if isinstance(d[20],dict) else {};L=[]
    L.append('<b>Premissa:</b> '+' + '.join(PN[c][0] for c in d[13])+f' (cor: {" e ".join(PN[c][1] for c in d[13])}) · <b>Emoções:</b> '+', '.join(EM[c] for c in d[12])+' · <b>Grau de Feijão:</b> '+(f'{d[22]}/10' if d[22] else 'em revisão'))
    L.append('<b>Ficha:</b> '+h(' · '.join(x for x in [d[5],d[8],f'{d[11]} min' if d[11] else '',f'título original: {d[10]}' if d[10] and d[10] not in d[0] else ''] if x)))
    eq=[f'{n}: {t[q]}' for q,n in(('di','direção'),('ro','roteiro'),('el','elenco'),('ba','baseado em'),('pr','prêmios')) if t.get(q)]
    if eq:L.append('<b>Equipe:</b> '+h('; '.join(eq)))
    L.append('<b>Sinopse:</b> '+h(d[7]))
    if d[15]:L.append('<b>Pergunta:</b> '+h(d[15]))
    if d[16]:L.append('<b>Sacada:</b> '+h(d[16]))
    if d[19]:L.append('<b>Bastidor:</b> '+h(d[19]))
    if d[0] in NM:L.append('<b>Direção já pronta</b> no PDF dos 16 filmes.')
    b+=f'<section class="cf" style="--c:{PN[d[13][0]][2]}"><h3>{i}. {h(d[0])}</h3>'+''.join(f'<p>{x}</p>' for x in L)+'</section>'
async def m():
  async with P() as p:
    br=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n,c,t in(('Trailers - 16 filmes prontos',a,'Trailers: 16 filmes'),('Trailers - catalogo completo',b,'Catálogo completo para trailers')):
        open('x.html','w').write(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{t}</title><style>{CSS}</style></head><body>{c}</body></html>')
        g=await br.new_page();await g.goto('file:///home/claude/vis/pdf/x.html');await g.wait_for_timeout(800)
        await g.pdf(path=n+'.pdf',prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="font-size:8pt;width:100%;text-align:center;color:#555"><span class="pageNumber"></span></div>')
    await br.close()
asyncio.run(m())
