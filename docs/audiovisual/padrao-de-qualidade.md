# Padrão de qualidade dos vídeos (ler antes de qualquer vídeo)

O André não deveria ter de repetir nada disto. Vale para todo vídeo novo, desde o briefing.

0. **Roteiro começa pelo ponto de vista** (André, 21/12/2026): antes de desenvolver, escolher uma perspectiva interessante sobre o tema (não o tema em si) e dizê-la em uma frase; a abertura sempre fala com o espectador. Detalhes em `docs/videos-instagram.md`.
1. **Cada vídeo tem a sua história e a sua estética.** Antes de qualquer cena, definir a direção de arte: época, paleta, texturas, luz, referências e emblemas de cada história do vídeo (ex.: 1937 = art déco e desenho a lápis; 1976 = grão dos anos 70 e Filadélfia; 2024 = mármore e cidade dourada). Essa direção vai no briefing e é aprovada antes da narração.
2. **Animação nunca é literal.** Não se desenha o que a frase diz nem se repete em tela o valor falado. Cada cena nasce de uma ideia (metáfora, ponto de vista subjetivo, referência ao universo da história) que acrescenta sentido ao que se ouve.
3. **O conteúdo tem o nível da capa.** Nada de formas genéricas, ícones soltos ou fundos lisos repetidos. Cada cena tem composição, profundidade, textura e luz.
4. **Uma metáfora vai até o fim da ideia.** Não é cortada por uma animação redundante.
5. **Variar.** Nada de usar o mesmo fundo em várias cenas (ex.: o feltro verde em todas as aberturas).
6. **Ilustração quando a ideia pede.** O André gera imagens no ChatGPT Go: mandar os pedidos num bloco único (`modelo-imagem-chatgpt.md`) e animar as imagens (paralaxe, luz, grão, partículas). Desenho por código fica para o que o código faz bem (Remotion: tinta, partículas, tipografia, metáforas abstratas).
7. **Som com dinâmica, nunca vácuo.** A trilha acompanha o vídeo inteiro: baixa sob a voz, cresce nas pausas e viradas, troca por fusão. Silêncio total só como acento muito pontual.
8. **Efeitos e ambiência dosados, nunca omitidos.** Para criar imersão e puxar a atenção, ajustar o volume (abaixo da voz na faixa de 1–4 kHz) em vez de tirar o som. Toda cena tem algum som: ambiente do lugar, ação, música.
9. **Trechos reais de filmes em moldura** (aprovado pelo André no vídeo 5): o trecho nítido no tamanho certo, com borda dourada, sobre o próprio trecho desfocado e escurecido, com crédito. Tela cheia só quando a fonte tem resolução para isso.
10. **Vídeo real onde ele existe; ilustração só onde não há imagem real** (André, 21/12/2026, vídeo 1 v52). Nunca trocar um trecho real que mostra exatamente o que a voz diz (o Nasubi comendo ração) por uma ilustração. Dosar vídeo e imagem: nem uma sequência longa só de ilustração, nem um vídeo vazio.
11. **Trechos de filme sempre no perfil do vídeo 5**: moldura nítida com borda dourada sobre o próprio trecho desfocado e escurecido, dando amplitude; crédito embaixo.
12. **Cortes sem cara de colagem**: fusão entre imagens em movimento, sem quadro congelado; mesmo plano com mesmo enquadramento, sem pulo de zoom.
13. **Ao trocar uma cena, trocar o som dela**: nenhum efeito pode sobrar de uma cena que saiu (separar a voz da trilha e limpar); cada cena nova ganha o som da própria ação.
14. **Poucas etiquetas, nunca amarelas** (André, 29/12/2026): só nomes ou dados que a voz e a imagem não dão. Encher de etiquetas cansa.
15. **Ao revisar um vídeo pronto, mexer só no que reprova** (André, 21/12/2026): trocar o trecho, não remontar o vídeo; ilustração demais e cortes demais deixam o vídeo confuso.
16. **Teste antes de mostrar.** Para cada cena, perguntar: qual é a ideia? Ela acrescenta algo à frase ou só a repete? Está à altura da capa? O crítico independente reprova animação literal, redundante ou genérica (`checklist-qualidade.md`).

**Referência aprovada pelo André (21/12/2026): vídeo 5 v8.** É esse o nível esperado em todo vídeo: cada história com sua estética (1937 art déco e lápis, 1976 grão dos anos 70, 2024 mármore e ouro), ilustrações do ChatGPT animadas com luz, partículas, tremor de lápis, revelações por máscara e troca entre variações da mesma imagem; metáforas que vão até o fim (o esboço cercado pelas caricaturas e pelo nanquim, as janelas que viram a luz do projetor, o cachorro que vira coleira, o cabo de guerra pelo roteiro, o vinho que ergue a cidade que desaba). Ilustrações em `tools/videos/video5/arte/`, cenas em `arte5.py` e `arte5b.py`.

Origem: lições do vídeo 5 (21/12/2026), em que o André apontou animações literais (chapéu cheio de dinheiro, barras de valor, portas com X), fundos repetidos e cenas pobres (Butkus).

- **Não desenhar traços por código em cima de ilustração pintada** (21/12, vídeo 6): rachadura ou linha feita com polilinha não tem a textura nem a luz da imagem e lê como rabisco. O efeito vem de luz e movimento; se a ideia pede a marca, pedir ao ChatGPT a ilustração já com ela e fazer a transição entre as duas.
