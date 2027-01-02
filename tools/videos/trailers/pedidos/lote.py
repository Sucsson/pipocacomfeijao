import json,re,sys,html,asyncio
s=open('/home/claude/vis/pdf/faz.py').read();exec(s[:s.index('# 1) os 16')].replace("'../arv","'/home/claude/vis/arv"))
V='/home/claude/vis/';N=json.load(open(V+'pdf/num.json'));BY={N[d[0]]:d for d in D}
def le(fs):
    o=[]
    for f in fs:
        B=re.split(r'^#(\d+)\n',open(f).read(),flags=re.M)[1:]
        for n,b in zip(B[::2],B[1::2]):
            L=b.strip().split('\n');k={l[0]:l[2:].strip() for l in L if re.match(r'[GSMCTW]:',l)};k['im']=[re.sub(r'^\d\. ','',l) for l in L if re.match(r'\d\. ',l)];o.append((int(n),k))
    return o
BASE={'roxo':'roxo profundo e violeta','verde':'verde fundo e verde-acinzentado','dourado':'dourado, âmbar e mostarda','rosa-antigo':'rosa-antigo e vinho','laranja':'laranja queimado e cobre','azul-petróleo':'azul-petróleo','vermelho-tijolo':'vermelho-tijolo e terracota','azul':'azul noturno','verde-água':'verde-água e azul-esverdeado'}
def ped(d,k):
    c=' com '.join(BASE[PN[x][1]] for x in d[13])
    return [f'Vou te pedir 7 imagens, uma de cada vez. Gere só a imagem 1 e, quando eu escrever "próxima", gere a seguinte, até a 7. Siga cada descrição sem inventar outra cena. Mantenha em todas os rostos, as cores e a fotografia da imagem 1, como quadros do mesmo filme.',
    f'Estilo: quadros de um longa-metragem de cinema de altíssimo nível, {k["G"]}. Aparência de cena filmada com atores e cenários reais, não de ilustração, 3D ou foto publicitária. Película 65 mm, grão fino, uma fonte de luz principal por cena, composição rigorosa, pretos profundos.',
    f'Mundo e personagens inventados: {k["W"]}',f'Cores iguais em todas: {c}, com luz quente nos rostos.',
    'Formato vertical 9:16, cena ocupando a imagem inteira. Nenhum texto, letra, número, logotipo ou moldura. Nenhuma pessoa real, ator, personagem ou enquadramento de filme existente. Nada de sangue, nudez ou violência. Mãos e rostos corretos.']
def doc(L,tit,sub):
    a=f'<h1>{tit}</h1><p>{sub}</p><h2>ChatGPT, leia primeiro</h2><ol><li>Quando eu disser o número ou o nome de um filme, siga só o pedido de imagens da página dele.</li><li>Gere apenas a imagem 1. Espere eu escrever "próxima" para gerar a seguinte.</li><li>Nunca junte duas cenas numa imagem só e nunca misture filmes.</li><li>Crie um enquadramento próprio: nenhuma imagem pode lembrar um quadro do filme original.</li><li>Se eu pedir ajuste, refaça a mesma imagem antes de seguir.</li></ol><h2>Molde de tempo</h2><p>0 a 3 s: abertura. 3 a 6 s: imagem 1. 6 a 18 s: imagens 2 a 6, cada plano mais curto. 18 a 25 s: rajada de detalhes, terminando na imagem 7. 25 a 27 s: título. 27 a 30 s: um detalhe que ainda não apareceu.</p><h2>Filmes</h2><div class="ix">'+''.join(f'<p>{n}. {h(BY[n][0])}</p>' for n,_ in L)+'</div>'
    for n,k in L:
        d=BY[n];c=[PN[x][2] for x in d[13]]
        a+=f'<section class="fi"><div class="fx" style="{grad(c)}"><span>{" + ".join(PN[x][0] for x in d[13])} · {", ".join(EM[x] for x in d[12])} · Grau de Feijão {d[22] or "em revisão"}</span><b>{n}. {h(d[0])}</b></div><p><b>Faz sentir:</b> {h(k["S"])}</p><p><b>Ideia do trailer:</b> {h(k["M"])}</p><p><b>Corta em:</b> {h(k["C"])}</p><p><b>Trilha:</b> {h(k["T"])}</p><h3>Pedido de imagens: {h(d[0])}</h3><div class="pd">'+''.join(f'<p>{h(x)}</p>' for x in ped(d,k))+''.join(f'<p><b>Imagem {i}.</b> {h(x)}</p>' for i,x in enumerate(k['im'],1))+'</div></section>'
    return a
async def pdf(c,t,out):
  async with P() as p:
    br=await p.chromium.launch(executable_path='/usr/bin/google-chrome');x=V+'pdf/x.html'
    open(x,'w').write(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{t}</title><style>{CSS}.fi p{{margin-bottom:5pt}}.fi{{font-size:10pt;line-height:1.42}}</style></head><body>{c}</body></html>')
    g=await br.new_page();await g.goto('file://'+x);await g.wait_for_timeout(800);await g.pdf(path=out,prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="font-size:8pt;width:100%;text-align:center;color:#555"><span class="pageNumber"></span></div>');await br.close()
if __name__=='__main__':
    import glob
    k=sys.argv[1];fs=sorted(glob.glob(V+f'dir/lote{int(k):02d}*.txt'));L=sorted(le(fs))
    asyncio.run(pdf(doc(L,f'Direção de arte: lote {int(k)}',f'{len(L)} títulos do acervo, com a mesma numeração do PDF do catálogo completo.'),f'Direção de arte: lote {int(k)}',V+f'pdf/Trailers - direcao de arte lote {int(k)}.pdf'))
