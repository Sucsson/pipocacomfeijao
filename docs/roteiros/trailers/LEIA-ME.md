# Trailers autorais do Pipoca com Feijão

Um trailer exclusivo para cada filme do acervo que aparece no filtro "Nos vídeos" do Instagram. Tocar no card abre o trailer.

**Caminho dos trailers (André, 02/01/2027, vale sobre o que veio antes):** o vídeo fica pronto → os filmes que fazem parte dele ganham trailer → cada trailer tem até 30 s, com referências **tanto do filme como do vídeo** do Instagram. É "uma produção PCF" porque o storytelling criado por nós é trazido para dentro do conteúdo do filme. Rostos de atores continuam fora. **Acesso antecipado (André, 02/01/2027):** o trailer não espera o Instagram. Vídeo pronto → trailer vai ao ar no site → o assinante vê antes → só depois o vídeo sai no Instagram.

## As regras (André, 01/01/2027)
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

## Produção de cada trailer
1. O André gera as imagens no ChatGPT com o pedido do filme (`<filme>.txt`), em conversa nova. Manda a imagem 1 antes de seguir.
2. As imagens entram em `tools/videos/trailers/imagens/<filme>/`, com os nomes `01.jpg`, `02.jpg`…
3. Até 3 imagens ganham movimento no Wan 2.2 (Kaggle do André).
4. Montagem, 3 opções de trilha, escolha do André, Agentes 09 e 10, portão.
5. O cadeado ou play do trailer só aparece no card quando o trailer estiver pronto.

Molde de tempo: 0–3 s abertura · 3–6 s imagem 1 · 6–18 s imagens do meio, cada plano mais curto · 18–25 s rajada de detalhes até a última imagem · 25–27 s título · 27–30 s uma última imagem que muda o sentido.

**Ordem de produção** (proposta): primeiro o filme indicado em cada vídeo, do mais recente ao mais antigo; depois os outros citados que estão no acervo. Os citados que estão fora do acervo não têm trailer, porque não têm card completo.

## Filmes indicados nos vídeos

### Toni Erdmann (2016) · vídeo 11 · 8 imagens
- Ficha: Jogos de identidade · dar boas risadas, se emocionar, pensar na vida · Grau de Feijão 6
- **Faz sentir:** Vergonha alheia, riso e, no fim, um aperto no peito.
- **Motor:** O riso preso. Uma mulher impecável não pode rir, e ele aparece onde não devia. O rosto dela chega cada vez mais perto de explodir.
- **Corta em:** Um segundo antes da gargalhada.
- **Última imagem:** imagem 8
- **Ponte com a família:** Uma luz vermelha cai bem na ponta do nariz dela, como o palhaço do vídeo 11.
- **Trilha:** Cordas beliscadas que aceleram como quem prende o ar. No fim, um piano sozinho.
- Pedido: `toni-erdmann.txt`

### Mais Estranho que a Ficção (2006) · vídeo 10 · 7 imagens
- Ficha: Realidades alternativas · dar boas risadas, se emocionar, ver abraçado · Grau de Feijão 7
- **Faz sentir:** O carinho por um homem comum que descobre, tarde, que queria viver.
- **Motor:** A vida dele anda no ritmo de uma máquina de escrever. Cada tecla é um passo. E ele começa a ouvir.
- **Corta em:** O dedo da escritora para em cima da última tecla.
- **Última imagem:** imagem 5
- **Ponte com a família:** A folha em branco do vídeo 10: o papel que ainda não foi escrito.
- **Trilha:** Teclas de máquina de escrever como percussão, um baixo simpático por baixo e, no fim, só um piano.
- Pedido: `mais-estranho-que-a-ficcao.txt`

### A Onda (2008) · vídeo 9 · 7 imagens
- Ficha: Experimentos psicológicos · roer as unhas, pensar na vida · Grau de Feijão 4
- **Faz sentir:** A delícia de fazer parte de um grupo, e o susto de perceber até onde ela foi.
- **Motor:** A bagunça vira sincronia. Cada corte é mais bonito, mais alinhado, e mais assustador.
- **Corta em:** Todos se levantam. Uma única pessoa continua sentada.
- **Última imagem:** imagem 5
- **Ponte com a família:** O casaco vermelho do vídeo 9, esquecido num cabide.
- **Trilha:** Barulho de sala de aula que vai virando batida de pé no chão, até todos baterem juntos.
- Pedido: `a-onda.txt`

### A Vida em Preto e Branco (1998) · vídeo 8 · 7 imagens
- Ficha: Realidades alternativas · sair inspirado, viajar sem sair do lugar, ver abraçado · Grau de Feijão 6
- **Faz sentir:** A alegria de ver uma coisa bonita acontecer pela primeira vez.
- **Motor:** A cor se espalha. Em cada imagem existe um pouco mais dela, e você começa a procurar onde vai aparecer.
- **Corta em:** Uma lágrima abre um risco de cor no rosto dela.
- **Última imagem:** imagem 2
- **Ponte com a família:** Um carrinho amarelo de brinquedo, lembrança do carro amarelo do vídeo 8.
- **Trilha:** Balada romântica dos anos 1950 num rádio pequeno, que se abre numa orquestra inteira.
- Pedido: `preto-e-branco.txt`

### Tokyo Sonata (2008) · vídeo 6 · 7 imagens
- Ficha: E se…? · se emocionar, pensar na vida · Grau de Feijão 5
- **Faz sentir:** O nó na garganta de uma casa onde todo mundo finge que está tudo bem.
- **Motor:** A porta de casa. Todo dia ele sai igual, todo dia volta igual. O terno é o mesmo, o homem não.
- **Corta em:** As mãos do menino param em cima das teclas, antes da primeira nota.
- **Última imagem:** imagem 5
- **Ponte com a família:** O pai visto de costas, como na história que o vídeo 6 contou.
- **Trilha:** Uma única nota de piano, repetida com paciência. O acorde inteiro nunca chega.
- Pedido: `tokyo-sonata.txt`

### Vidas em Jogo (1997) · vídeo 5 · 7 imagens
- Ficha: Experimentos psicológicos · roer as unhas, viver reviravoltas · Grau de Feijão 6
- **Faz sentir:** A ansiedade de quem perdeu o controle e não sabe se é brincadeira.
- **Motor:** O mesmo homem, a mesma mesa. A cada volta, ele tem uma coisa a menos.
- **Corta em:** A cadeira da frente está afastada. Alguém acabou de sair dali.
- **Última imagem:** imagem 2
- **Ponte com a família:** Uma ficha de pôquer sobre a toalha, da mesa do all in do vídeo 5.
- **Trilha:** Um piano infantil de aniversário, lento, sobre o tique-taque de um relógio caro.
- Pedido: `vidas-em-jogo.txt`

### Berberian Sound Studio (2012) · vídeo 4 · 7 imagens
- Ficha: Jogos de identidade · dar um nó na cabeça, não dormir à noite · Grau de Feijão 7
- **Faz sentir:** O arrepio de ouvir o que você não consegue ver.
- **Motor:** Nunca mostrar o filme de terror. Só o rosto de quem está ouvindo, e os legumes.
- **Corta em:** Ele tira o fone. O som continua.
- **Última imagem:** imagem 4
- **Ponte com a família:** A melancia e a faca que o vídeo 4 contou sobre Psicose.
- **Trilha:** Chiado de fita, um corte úmido de repolho, um grito abafado atrás do vidro. Quase sem música.
- Pedido: `berberian.txt`

### Coerência (2013) · vídeo 3 · 7 imagens
- Ficha: Realidades alternativas · dar um nó na cabeça, viver reviravoltas, roer as unhas · Grau de Feijão 6
- **Faz sentir:** O frio na barriga de contar as pessoas da mesa e a conta não bater.
- **Motor:** Conte os convidados. A cada corte, tem alguma coisa que não bate. Quem assiste vira detetive sem ninguém pedir.
- **Corta em:** Batem à porta. E todo mundo já está na sala.
- **Última imagem:** imagem 5
- **Ponte com a família:** O cometa do vídeo 3, só um risco na janela.
- **Trilha:** Talheres, um copo que vibra, uma nota de piano sempre igual e um pulso que acelera.
- Pedido: `coerencia.txt`

### Alquimia das Almas (2022) · vídeo 2 · 7 imagens
- Ficha: O impossível acontece + Amores incomuns · viajar sem sair do lugar, ficar de boca aberta, se emocionar · Grau de Feijão 6
- **Faz sentir:** Encantamento de conto épico e um amor que você reconhece antes dos personagens.
- **Motor:** Uma guerreira presa num corpo que não obedece. O gesto é de mestra, a mão não aguenta a espada. Alguém percebe.
- **Corta em:** A venda escorrega dos olhos dela, e ele está a um palmo.
- **Última imagem:** imagem 5
- **Ponte com a família:** As pétalas do trem do vídeo 2, caindo na primeira cena.
- **Trilha:** Cordas dedilhadas asiáticas, tambores graves que crescem e, no fim, uma flauta sozinha.
- Pedido: `alquimia.txt`

### Reality (2012) · vídeo 1 · 7 imagens
- Ficha: Experimentos psicológicos · dar boas risadas, pensar na vida · Grau de Feijão 6
- **Faz sentir:** Uma festa barulhenta que vai ficando esquisita, até você rir com um pouco de medo.
- **Motor:** Ele acha que estão olhando. E nós, que assistimos, estamos mesmo. Tudo em volta dele vira um olho.
- **Corta em:** Alguém bate à porta, e ele corre para se arrumar.
- **Última imagem:** imagem 6
- **Ponte com a família:** Uma ficha de inscrição amassada no bolso do avental.
- **Trilha:** Conto de fadas de celesta com alegria de quermesse italiana, que desafina aos poucos.
- Pedido: `reality.txt`

## Outros filmes do filtro que estão no acervo

### Metrópolis (1927) · vídeo 7 · 7 imagens
- Ficha: Mundos imaginários · viajar sem sair do lugar, ficar de boca aberta, pensar na vida · Grau de Feijão em revisão
- **Faz sentir:** A vertigem de descer, descer, e descobrir que embaixo ainda tem gente.
- **Motor:** Uma descida que não acaba. Cada corte é um andar abaixo, com menos luz e mais gente.
- **Corta em:** A pálpebra de metal começa a abrir.
- **Última imagem:** imagem 1
- **Ponte com a família:** A tira de papel que desce do balcão no vídeo 7 reaparece caindo pelo poço da cidade.
- **Trilha:** Orquestra de cinema mudo, com martelo de bigorna marcando o passo, descendo de tom a cada andar.
- Pedido: `metropolis.txt`

### Ela (2013) · vídeo 7 · 7 imagens
- Ficha: Amores incomuns · se apaixonar, pensar na vida, se emocionar · Grau de Feijão 6
- **Faz sentir:** A felicidade boba de um começo de namoro, com um lugar vazio ao lado.
- **Motor:** Tudo está posto para dois. Só vemos um. E ele nunca esteve tão acompanhado.
- **Corta em:** A luzinha no ouvido dele se apaga.
- **Última imagem:** imagem 4
- **Ponte com a família:** O pedido de "amor tranquilo" que o vídeo 7 foi cobrar.
- **Trilha:** Piano abafado, quente, com uma respiração quase imperceptível por baixo.
- Pedido: `ela.txt`

### Experimenter (2015) · vídeo 9 · 7 imagens
- Ficha: Experimentos psicológicos · pensar na vida, ficar de boca aberta · Grau de Feijão em revisão
- **Faz sentir:** O desconforto de descobrir que o teste é com você.
- **Motor:** Tudo olha para nós e pede por favor. Quem assiste está sentado na cadeira do voluntário.
- **Corta em:** O dedo encosta no último interruptor.
- **Última imagem:** imagem 4
- **Ponte com a família:** O botão do vídeo 9, agora na sua mão.
- **Trilha:** Zumbido elétrico, um metrônomo educado e uma música de sala de espera, calma demais.
- Pedido: `experimenter.txt`

### Megalópolis (2024) · vídeo 5 · 7 imagens
- Ficha: Mundos imaginários · ficar de boca aberta, dar um nó na cabeça · Grau de Feijão em revisão
- **Faz sentir:** O deslumbre de um excesso sem freio, como um sonho caro demais.
- **Motor:** O tempo parou. Tudo está suspenso no ar, e só ele se mexe.
- **Corta em:** O dedo dele vai soltar o tempo.
- **Última imagem:** imagem 5
- **Ponte com a família:** Uma moeda de ouro parada no ar: a fortuna que Coppola apostou no vídeo 5.
- **Trilha:** Coro grandioso e um relógio que para no meio do compasso. Depois, só o eco.
- Pedido: `megalopolis.txt`

### O Show de Truman (1998) · vídeo 1 · 7 imagens
- Ficha: Experimentos psicológicos + Realidades alternativas · sair inspirado, pensar na vida · Grau de Feijão 7
- **Faz sentir:** O aconchego de uma vida perfeita que começa a ficar errada, e a vontade de sair correndo dela.
- **Motor:** A perfeição que se repete. Todo mundo faz tudo na hora certa, até ele perceber um detalhe fora do lugar. E depois outro.
- **Corta em:** A rua inteira para ao mesmo tempo. Só ele continua andando, e olha direto para nós.
- **Última imagem:** imagem 6
- **Ponte com a família:** Um cartão-postal caído no chão, como os que Nasubi preenchia no vídeo 1.
- **Trilha:** Valsa de caixinha de música, alegre demais, que falha como disco riscado sempre no mesmo compasso.
- Pedido: `truman.txt`

### The Contestant (2023) · vídeo 1 · 7 imagens
- Ficha: Experimentos psicológicos · ficar de boca aberta, pensar na vida, roer as unhas · Grau de Feijão em revisão
- **Faz sentir:** Espanto, e depois vergonha de ter achado graça.
- **Motor:** A risada da plateia por cima da solidão de um homem. Quanto mais alto o país ri, menor fica o quarto.
- **Corta em:** A maçaneta começa a girar por fora.
- **Última imagem:** imagem 6
- **Ponte com a família:** As pilhas de cartões de sorteio do vídeo 1, agora do tamanho de uma cidade.
- **Trilha:** Gargalhadas de auditório em repetição, cada vez mais lentas, até virarem uma respiração.
- Pedido: `contestant.txt`

