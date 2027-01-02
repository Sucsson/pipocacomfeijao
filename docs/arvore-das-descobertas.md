# Árvore das descobertas e trailers autorais
**Caminho dos trailers (André, 02/01/2027, vale sobre o que veio antes):** o vídeo fica pronto → os filmes que fazem parte dele ganham trailer → cada trailer tem até 30 s, com referências **tanto do filme como do vídeo** do Instagram. É "uma produção PCF" porque o storytelling criado por nós é trazido para dentro do conteúdo do filme. Rostos de atores continuam fora. **Acesso antecipado (André, 02/01/2027):** o trailer não espera o Instagram. Vídeo pronto → trailer vai ao ar no site → o assinante vê antes → só depois o vídeo sai no Instagram.

**Linguagens separadas (André, 02/01/2027):** os vídeos do Instagram são desenho estilo quadrinho; os trailers são **realistas e de alto nível**, com continuidade de coisa gravada, nunca slide de fotos. É o conteúdo exclusivo que o assinante compra. A montagem do Toni Erdmann de 02/01 (trilhas A/B/C) foi **reprovada** por ele: parecia slide, a história não se entendia, ritmo e edição pobres.

**Identidade do trailer (André, 02/01/2027):** não usar o símbolo da premissa dentro das cenas (ex.: máscaras em Jogos de identidade), senão todo filme teria de repetir o símbolo. A identidade PCF está nas cores. Trailer do Toni Erdmann montado em 02/01/2027 (28 s, 3 trilhas A/B/C), **sem parecer dos Agentes 09 e 10**, aguardando a escolha da trilha; código em `tools/videos/trailers/montagem/`.

**O caminho do assinante (André, 02/01/2027):** o trailer original com acesso antecipado é um dos benefícios, e se descobre *seguindo a árvore*: começa no Meu Pé de Feijão (porta de entrada) e vai seguindo pela Árvore das Descobertas. As duas telas são etapas da mesma jornada, não páginas concorrentes.

**No site desde 02/01/2027, só para assinante** (`/#arvore`, `/#arvore/N`). Dados em `functions/_arvore.js` (entregues por `/api/arvore`, só a assinante), tela em `public/arvore.js`, artes em `public/arvore/`. O Meu Pé de Feijão (link da bio) continua na página de teste.
**Vídeo novo:** acrescentar em `functions/_arvore.js` (galho, frases, mistério, citados), pôr a **arte da capa do Instagram** (sem título) em `public/arvore/fN.webp` e em `tools/videos/trailers/arvore/fN.jpg` (`artes_das_capas.py`, que também gera a arte da abertura `aN`, 7:5, levada a `public/arvore/aN.webp`; `faixas_das_capas.py` faz a faixa dos cards). Conferir o enquadramento: o melhor da arte inteiro e rodar `tests/arvore.test.mjs`. Quando o post sair, pôr o link no campo `ig`: aparece o botão "Ver o vídeo".
**Uma página só (André, 02/01/2027):** no Meu Pé de Feijão a história escolhida ocupa sempre o mesmo espaço (`mostra(n)`), sem tela nova. Link da bio: espaço embaixo do pé, escondido até o toque. Direct: aberto, em cima do pé.
**Link do direct (André, 02/01/2027, na página de teste):** `?v=N`, um por vídeo. Comentou a palavra-chave → recebe o link → cai na história N, com o card já na primeira tela.
- 1ª história pelo direct: aberta, sem e-mail (inclusive filme em mistério). Ela continua aberta se a pessoa voltar.
- 2ª história em diante: pede o e-mail, uma vez só, mesmo que o vídeo tenha revelado o filme. Os filmes "No vídeo" ficam abertos.
- Já deu o e-mail: o card aparece sozinho.
- Embaixo da história, na mesma rolagem, vem o Meu Pé de Feijão (as 4 histórias fixas, "Puxe uma folha", premissas, curadoria e planos).
- Limite: hoje a memória é do aparelho (`pcf:pe`). Outro navegador, ou o navegador de dentro do Instagram, conta como primeira vez. No site, quem deixou o e-mail deve ser reconhecido também pelo servidor.
**Por que o vídeo não toca na árvore do site:** os arquivos passam do limite de 25 MiB do Cloudflare Pages; a trilha da Meta Sound Collection (vídeo 4) só vale em produtos da Meta; falta confirmar a licença da narração em área paga.

## Aprovado pelo André (01/01/2027)
- Objetivo atual: primeiro audiência e comunidade, depois conversão. A assinatura precisa valer mais que o card: a pessoa tem de perceber um ecossistema de histórias, nunca "um título frio".
- **Os vídeos originais do Instagram são as famílias.** Eles ficam no site, dentro da árvore, e os filmes descendem deles.
- **O card não muda de layout.** Na faixa de cima entra a arte do vídeo, em tom único na cor da premissa, entre o nome e o símbolo, e o nome do vídeo embaixo da premissa. Nome, cor, símbolo e picote ficam intactos.
- **Tocar no card abre o trailer do filme.**
- **Trailer autoral:** até 30 s, só trilha e imagens, sem narração, sem spoiler, ritmo acelerado, sem créditos do ElevenLabs.
- **Imagens inéditas no trailer** (André, 01/01/2027): o assinante merece conteúdo exclusivo, nunca um resumo do vídeo do Instagram. Pode haver referência ao vídeo da família, mas o trailer tem originalidade própria. A prova do Toni Erdmann, feita com as artes do vídeo 11, está superada.
- **Nível de cinema nos trailers** (André, 01/01/2027): design "prime", conteúdo cinematográfico de ponta, à altura de quem assina.
- **Abertura fixa dos trailers:** "Uma produção Pipoca com Feijão", com o picote se abrindo, no desenho do card real e na letra da marca. A cor é a da premissa do filme; o fundo remete à família (arte do vídeo).
- **Porta de entrada:** uma visão geral com a árvore completa, o ecossistema inteiro. Tocar num vídeo abre a família dele.
- **A árvore é um pé de feijão** (01/01/2027, "incrível"): a metáfora central da seção, ligada ao nome da marca.
- **Prévia para o link da bio** (01/01/2027): o link do Instagram abre uma versão prévia do pé de feijão, em que algumas funções só existem na assinatura.
- **Na prévia da bio** (01/01/2027): há um botão que leva direto à assinatura, com os benefícios exclusivos. **Todo título que o vídeo não revelou pede o e-mail antes** (inclusive o primeiro), e a revelação já leva à assinatura.

- **O trailer é uma experiência criativa do PCF** (André, 01/01/2027), algo que só nós podemos trazer, ligado à árvore, aos cards e a tudo o que foi construído. Nunca a simulação de um trailer real: nenhum personagem parecido com o do filme.

## Em teste (proposta do Claude, falta o OK)
- A travessia e os nove lugares por premissa (02/01/2027): **superados** pelo caminho acima.
- **Lotes 1 a 6 da direção de arte do acervo (`roteiros/trailers/acervo/`) suspensos:** recontam demais os filmes. Não gerar imagens com eles.
- Leitura do desenho: fruto = vídeo; folha acesa = filme, na cor da premissa; folha vazada = filme em mistério; folhas apagadas = o resto do acervo; broto no topo = próximo vídeo. Na chegada ela aparece inteira e depois a câmera aproxima.
- Quatro galhos: "O mundo mudou e ninguém avisou" (2, 7, 8), "Gente que vive um personagem" (6, 10, 11), "Até onde uma pessoa vai" (5, 1, 9), "O que um filme faz com a sua cabeça" (4, 3).
- Filme em mistério aparece como "???" na família; a pessoa toca para descobrir e a folha acende.
- Frases que ligam cada vídeo aos filmes.
- Tocar no nome do vídeo, na faixa, abre o vídeo original; curtir, salvar, resenhas, bastidores e compartilhar seguem como hoje. Botão dourado de play ao lado do título.
- Método de cada trailer: escolher um ponto de vista sobre o filme que o vídeo não usou, com gênero, técnica e paleta próprios (a cor é a da premissa), e uma única ponte discreta com o vídeo da família.
- Padrão visual proposto para o nível de cinema: aparência de longa-metragem filmado (não ilustração, que é a linguagem do Instagram), uma fonte de luz por cena, cenários monumentais, paleta da premissa e poucas imagens, todas fortes. Reprovar o que parecer banco de imagens.
- Trailers dos 16 filmes do filtro: leitura, direção e 113 imagens pedidas, filme a filme, em `roteiros/trailers/LEIA-ME.md`. Aguardando o OK e as imagens do André.
- ElevenLabs para gerar imagem: consultado em 01/01/2027 (cerca de 190 créditos por imagem) e recusado pelo André. O ChatGPT não gera vídeo e não tem conector.
- Descendentes do vídeo 9: Zelig (Pertencer), A Experiência (Obedecer), A Seita Misteriosa (Acreditar); ligações entre famílias.
- Com duas premissas, o nome do vídeo vai na terceira linha da faixa.
- Vídeos abertos a todos; trailers e galhos seguintes para assinantes.

### Prévia da bio (em teste)
- **Nova porta de entrada (André, 02/01/2027):** o link da bio tem de dar a entender o que a pessoa vai encontrar, ser cativante e instigante, sem excesso de informação, e trazer os benefícios da assinatura que estão no site.
- Como ficou no teste (proposta do Claude, uma página só, quatro passos):
     Topo igual em tudo (André, 02/01/2027): película, **faixa verde da folha** (#3f5524 → #24331a) com fio dourado, curador, marca e "Entrar". O vermelho do site antigo não entra no topo. Sem o curador ao pé da árvore nem o balão (saíram a pedido do André, 02/01/2027). Quem chega pelo link de um vídeo (`?v=6`) vê o fruto dele aceso com "Você veio daqui" por 3 s e entra nele.
     **Dois nomes, duas coisas (André, 02/01/2027):** *Meu Pé de Feijão* = link da bio, com **4 vídeos, dois de cada lado** (hoje 6 e 11 · 7 e 8, lista `BIO`). *Árvore das Descobertas* = no site, inteira, só para o assinante, e anunciada como vantagem acima dos planos.
     **E-mail só para o filme em mistério** (André, 02/01/2027, substitui "antes de qualquer card"): o que o vídeo já revelou ou mostrou fica aberto; quem viu já sabe. O e-mail, dado uma vez, abre as dicas dos outros vídeos também.
     **Todos os filmes do vídeo aparecem**, não só a indicação: os do acervo com o card completo; os citados com card próprio (fichas de `CITADOS`, `public/app.js`; lista por vídeo em `CIT`). Cada filme é uma folha do fruto. Vídeo novo: acrescentar em `CIT`. Quem vem de um vídeo fora dos 4 vê o galho dele.
  1. O Meu Pé de Feijão completo, com "Puxe uma folha" e, menor, "Já quero assinar" (ingresso vermelho com picote).
     No topo do pé, um fruto em formação com o broto crescendo (animação em ciclo): "O próximo vídeo está brotando" e "Para quem assina, a árvore não para de crescer" (pedido do André, 02/01/2027).
     **"Puxe uma folha"** (André, 02/01/2027): um fruto treme, solta uma folha, ela voa até o centro e o vídeo dele se abre. Sorteia entre os 4, sem repetir o último.
  2. "Uma história puxa um filme": vídeo → frase → card, com um exemplo só, o Tokyo Sonata (o botão "Puxar outra folha" saiu a pedido do André, 02/01/2027).
  3. Demonstração do site (pedido do André, 02/01/2027, para a pessoa "não cair no escuro"): "Aqui você é fisgado pela premissa" (título do André), com as 9 premissas; tocar numa abre o quadro completo dela, igual ao do site (texto inteiro, pedido do André), e só então aparece o Grau de Feijão. Textos e símbolos iguais aos do site (`PREMTX`, `GRAUTX`, `PREM`, `ICON`). Regra dele: não pode ficar confuso.
  4. Direto aos planos (André, 02/01/2027): saiu a lista de benefícios; fica só o destaque do acesso antecipado e exclusivo, depois planos, garantias, aviso de curadoria e conta grátis.
- **Cadeado na faixa do card** (André, 02/01/2027): ali fica o **Trailer Original PCF**, só para assinantes. Só o cadeado, pequeno, abaixo do nome da premissa, sem texto nem explicação do que é o trailer; tocar leva aos planos. Em destaque acima dos planos: **acesso antecipado e exclusivo** aos frutos da árvore das descobertas.
- **Antes de publicar no site:** os trailers dos filmes que aparecem com cadeado precisam estar prontos (na porta de entrada, o Tokyo Sonata).
- Saiu dos benefícios "O pé inteiro": só volta quando existir no site. Saíram também os cadeados e as nuvens.
- Link por vídeo (`?v=9`) cai direto no fruto; filme em mistério pede o e-mail e se revela no topo dos benefícios.

## Antes de ir ao site
- Decidir os filmes em mistério: hoje o filtro "Nos vídeos" não diz qual filme é de qual vídeo, e a árvore diz.
- Só mostrar o cadeado do trailer em filme que já tem trailer pronto (hoje, só Toni Erdmann).
- Junto com a prévia, trocar o destino dos links das palavras (ex.: `/palhaco`) para a prévia já no vídeo certo. Aprovado em 01/01/2027; os textos já foram trocados em `respostas-automaticas.md`.
- A prévia ocupa o lugar que a `/historias` teria no link da bio: confirmar se a substitui.
- Trilhas da Meta Sound Collection só valem em produtos da Meta: o vídeo 4 usa duas e precisa de trilha nova para tocar no site.
- Confirmar a licença das músicas do banco (ElevenLabs Starter) para área paga.
