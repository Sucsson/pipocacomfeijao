import os,json,html,re
from filmes2 import F,C
R='/home/claude/pipocacomfeijao/';D=R+'docs/roteiros/trailers/'
for f in F:
    if f['s']=='tokyo-sonata':f['coda']=5
COR=dict(E='#a93424',T='#284f55',R='#c99a1c',A='#c8607e',I='#6c5aa8',X='#d9682b',S='#4f7a3a',M='#3e8a7e')
def pedido(f):
    n=len(f['im'])
    return f'''Vou te pedir {n} imagens, uma de cada vez. Gere só a imagem 1 e, quando eu escrever "próxima", gere a seguinte, até a {n}. Siga exatamente cada descrição, sem inventar outra cena. A imagem 1 define os rostos e a fotografia de todas as outras: mantenha os dois iguais até o fim, como quadros do mesmo filme.

O que eu quero: quadros de um longa-metragem de cinema de altíssimo nível, {f['estilo']} Aparência de cena filmada com atores e cenários reais, não de ilustração, pintura, desenho ou 3D, e não de foto publicitária. {C}

Cenários: {f['cen']}

Luz: uma fonte principal por cena, direcional e justificada. Composição rigorosa, com espaço vazio em volta do assunto. Nada de luz uniforme de banco de imagens.

Cores iguais em todas: {f['cor']}

Formato vertical 9:16, a cena ocupando a imagem inteira, com o assunto principal longe das bordas. Nenhum texto, letra, número, logotipo ou moldura. Nenhuma pessoa real reconhecível, nenhum ator, personagem ou cena de filme conhecido e nenhuma marca. Mãos, rostos e proporções corretos. Nada de sangue, nudez ou violência.

Personagens inventados. {f['per']}

'''+'\n\n'.join(f'Imagem {i}. {t}' for i,t in enumerate(f['im'],1))+'\n'
toni=dict(s='toni-erdmann',t='Toni Erdmann',a=2016,v=11,p='I',pn='Jogos de identidade',g=6,e='dar boas risadas, se emocionar, pensar na vida',
 sentir='Vergonha alheia, riso e, no fim, um aperto no peito.',motor='O riso preso. Uma mulher impecável não pode rir, e ele aparece onde não devia. O rosto dela chega cada vez mais perto de explodir.',
 corte='Um segundo antes da gargalhada.',coda=8,ponte='Uma luz vermelha cai bem na ponta do nariz dela, como o palhaço do vídeo 11.',som='Cordas beliscadas que aceleram como quem prende o ar. No fim, um piano sozinho.')
# lê e regrava docs/roteiros/trailers; rodar nesta pasta
P={f['s']:pedido(f) for f in F};P['toni-erdmann']=open(D+'toni-erdmann.txt').read();toni['im']=[x for x in re.findall(r'^Imagem \d+\. (.+)$',P['toni-erdmann'],re.M)]
IND=['toni-erdmann','mais-estranho-que-a-ficcao','a-onda','preto-e-branco','tokyo-sonata','vidas-em-jogo','berberian','coerencia','alquimia','reality']
OUT=['metropolis','ela','experimenter','megalopolis','truman','contestant'];B={f['s']:f for f in F+[toni]};assert set(IND+OUT)==set(B),set(B)^set(IND+OUT)
if os.path.exists(D+'toni-erdmann-imagens-chatgpt.txt'):os.rename(D+'toni-erdmann-imagens-chatgpt.txt',D+'toni-erdmann.txt')
for s,t in P.items():
    open(D+s+'.txt','w').write(t);d=R+'tools/videos/trailers/imagens/'+s;os.makedirs(d,exist_ok=True);open(d+'/.gitkeep','w').close()
def tempos(f):
    n=len(f['im'])
    if f['s']=='toni-erdmann':return [('0 a 3 s','Abertura com o picote'),('3 a 6 s','Imagem 1'),('6 a 18 s','Imagens 2 a 6, cada plano mais curto que o anterior'),('18 a 25 s','Rajada de detalhes, terminando na imagem 7'),('25 a 27 s','Título'),('27 a 30 s','Imagem 8')]
    return [('0 a 3 s','Abertura com o picote'),('3 a 6 s','Imagem 1'),('6 a 18 s',f'Imagens 2 a {n-1}, cada plano mais curto que o anterior'),('18 a 25 s',f'Rajada de detalhes de todas, terminando na imagem {n}'),('25 a 27 s','Título'),('27 a 30 s',f'Um detalhe da imagem {f["coda"]} que ainda não apareceu')]
REG='''## As regras (André, 01/01/2027)
1. **Ler antes de criar:** ficha técnica, sinopse, premissa, sacada, emoções, Grau de Feijão, bastidores e a crítica do filme.
2. **Dizer em uma frase o que o filme faz sentir.** O trailer é uma promessa: comédia faz rir, terror dá medo. Nunca vender outro gênero.
3. **Achar o motor:** uma tensão simples, que se entende sem narração. Cortar um segundo antes de ela se resolver: a curiosidade é querer ver o que vem depois.
4. **Imagens inéditas**, feitas só para o assinante. Nunca um resumo do vídeo do Instagram. Pode haver uma ponte discreta com o vídeo da família, com originalidade própria.
5. **Nível de cinema:** direção de arte de primeiríssimo nível, aparência de longa-metragem filmado. A ilustração é a linguagem do Instagram.
6. **A cor é a da premissa** do filme, inclusive na abertura. O Grau de Feijão dosa o estranho.
7. **Até 30 segundos**, ritmo rápido, transições rápidas.
8. **Só trilha e imagem:** sem narração, sem spoiler, sem créditos do ElevenLabs (nem para imagem).
9. **Abertura fixa** "Uma produção Pipoca com Feijão", com o picote do card, a cor da premissa e a arte da família ao fundo.
10. **Trilha de cinema** que siga a emoção do filme, com 3 opções montadas no vídeo para o André escolher. Não usar músicas da Meta Sound Collection: o trailer toca no site.
11. Não usar cena, ator, cartaz ou personagem do filme. Rostos sempre inventados.
12. Nenhum trailer é final sem os pareceres dos Agentes 09 e 10 (`portao` LIBERADO).
'''
o='# Trailers autorais do Pipoca com Feijão\n\nUm trailer exclusivo para cada filme do acervo que aparece no filtro "Nos vídeos" do Instagram. Tocar no card abre o trailer.\n\n'+REG+'''
## Produção de cada trailer
1. O André gera as imagens no ChatGPT com o pedido do filme (`<filme>.txt`), em conversa nova. Manda a imagem 1 antes de seguir.
2. As imagens entram em `tools/videos/trailers/imagens/<filme>/`, com os nomes `01.jpg`, `02.jpg`…
3. Até 3 imagens ganham movimento no Wan 2.2 (Kaggle do André).
4. Montagem, 3 opções de trilha, escolha do André, Agentes 09 e 10, portão.
5. O cadeado ou play do trailer só aparece no card quando o trailer estiver pronto.

Molde de tempo: 0–3 s abertura · 3–6 s imagem 1 · 6–18 s imagens do meio, cada plano mais curto · 18–25 s rajada de detalhes até a última imagem · 25–27 s título · 27–30 s uma última imagem que muda o sentido.

**Ordem de produção** (proposta): primeiro o filme indicado em cada vídeo, do mais recente ao mais antigo; depois os outros citados que estão no acervo. Os citados que estão fora do acervo não têm trailer, porque não têm card completo.

'''
for tit,L in (('Filmes indicados nos vídeos',IND),('Outros filmes do filtro que estão no acervo',OUT)):
    o+=f'## {tit}\n\n'
    for s in L:
        f=B[s];o+=f'''### {f['t']} ({f['a']}) · vídeo {f['v']} · {len(f['im'])} imagens
- Ficha: {f['pn']} · {f['e']} · Grau de Feijão {f['g'] or 'em revisão'}
- **Faz sentir:** {f['sentir']}
- **Motor:** {f['motor']}
- **Corta em:** {f['corte']}
- **Última imagem:** imagem {f['coda']}
- **Ponte com a família:** {f['ponte']}
- **Trilha:** {f['som']}
- Pedido: `{s}.txt`

'''
open(D+'LEIA-ME.md','w').write(o)
json.dump([{**{k:B[s][k] for k in('s','t','a','v','p','pn','g','e','sentir','motor','corte','ponte','som')},'n':len(B[s]['im']),'tp':tempos(B[s]),'im':B[s]['im'],'ped':P[s],'ind':s in IND,'c':[COR[c] for c in B[s]['p']]} for s in IND+OUT],open('/tmp/trailers.json','w'),ensure_ascii=False)
print(sum(len(B[s]['im']) for s in B), [len(P[s].split()) for s in P][:5]);open('/tmp/regras.md','w').write(REG)
