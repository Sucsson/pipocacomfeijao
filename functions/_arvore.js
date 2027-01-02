// 02/01/2027 (André): A Árvore das Descobertas, só na área do assinante. Cada vídeo do Instagram é um fruto (família); cada filme, uma folha.
// Quem responde é /api/arvore, só para assinante: a ligação entre o vídeo e o filme em mistério nunca vai para o navegador de quem não assina.
// Vídeo novo: acrescente aqui (e em _insta.js / CITADOS de public/app.js) e ponha a arte em public/arvore/fN.webp. tests/arvore.test.mjs confere.
// f: [título do catálogo, frase que liga, frase de efeito, 1 = em mistério até a pessoa tocar]. cit: nomes de CITADOS. ig: link do post, quando sair.
// p/z: enquadramento da arte no círculo. lados: [arte, nome, pergunta, [títulos]].
export const GALHOS = [
  ['O mundo mudou e ninguém avisou', [2, 7, 8]],
  ['Gente que vive um personagem', [6, 10, 11]],
  ['Até onde uma pessoa vai', [5, 1, 9]],
  ['O que um filme faz com a sua cabeça', [4, 3]],
];
export const VIDEOS = {
  1: { t: 'O Truman de verdade', p: '50% 9%', z: 166, ig: '', f: [
    ['O Show de Truman (1998)', 'O cinema inteiro saiu aliviado', 'Ainda bem que era ficção. Era?'],
    ['The Contestant (2023)', 'Um homem trancado num quarto', 'Aqui é o próprio Nasubi quem conta'],
    ['Reality (2012)', 'De quem não sabia da câmera', 'para quem faria de tudo por uma']] },
  2: { t: 'Por que o Brasil trocou a novela pelo dorama', c: 'A novela e o dorama', p: '50% 40%', ig: '', f: [
    ['Alquimia das Almas (2022)', 'Uma feiticeira perde o próprio corpo', 'E acorda no de uma jovem cega', 1]], cit: ['Jurassic Park'] },
  3: { t: 'Essa frase nunca foi dita', p: '50% 45%', ig: '', f: [
    ['Coherence (2013)', 'Um cometa passa e a luz cai', 'Tem outra casa igual à sua, logo ali', 1]], cit: ['O Império Contra-Ataca', 'Forrest Gump', 'Casablanca', 'Apollo 13'] },
  4: { t: 'O segredo do medo', p: '52% 45%', ig: '', f: [
    ['Berberian Sound Studio (2012)', 'O monstro quase nunca está na imagem', 'Aqui, o filme de terror você só escuta']], cit: ['Curtindo a Vida Adoidado', 'Psicose', 'Tubarão', 'O Iluminado'] },
  5: { t: 'A mesa do all in', p: '50% 24%', z: 104, ig: '', f: [
    ['Megalópolis (2024)', 'Coppola apostou a fortuna', 'Foi esta a cidade que ele sonhou'],
    ['Vidas em Jogo (The Game, 1997)', 'Há quem aposte tudo', 'E quem entrou no jogo sem saber?', 1]], cit: ['Branca de Neve e os Sete Anões', 'Rocky: Um Lutador', 'O Poderoso Chefão'] },
  6: { t: 'A história que faz todo homem chorar', p: '88% 4%', z: 142, ig: '', f: [
    ['Tokyo Sonata (2008)', 'Todo dia ele sai de casa na mesma hora', 'Mas para onde ele vai?']], cit: ['Aftersun', 'À Procura da Felicidade', 'A Vida é Bela'] },
  7: { t: 'O futuro tem 188 anos', p: '52% 62%', ig: '', f: [
    ['Ela (2013)', 'O pedido era um amor tranquilo', 'Ela ri das suas piadas e não ronca'],
    ['Metrópolis (1927)', 'O pedido era morar bem', 'Mas quem mora embaixo dessa cidade?']], cit: ['De Volta para o Futuro 2', 'O Planeta dos Macacos', '100 Years'] },
  8: { t: 'O mundo está ficando cinza', p: '50% 66%', ig: '', f: [
    ['A Vida em Preto e Branco (Pleasantville, 1998)', 'Uma cidade inteira vive sem cor', 'Até que uma flor aparece vermelha', 1]], cit: ['Os Vingadores', 'Não Olhe para Cima', 'Debi & Lóide'] },
  9: { t: 'Pra variar, sua mãe estava certa', p: '12% 46%', z: 210, ig: '', f: [
    ['A Onda (2008)', 'Era só uma linha na parede', 'E se a prova fosse uma camisa branca?'],
    ['Zelig (1983)', 'De se vestir igual', 'para virar, de corpo e tudo, igual a quem está do lado'],
    ['Experimenter (2015)', 'Era só apertar um botão', 'Aqui você conhece o homem que inventou a máquina'],
    ['A Experiência (2001)', 'De um botão', 'para um uniforme. Metade vira guarda, metade vira preso'],
    ['Sound of My Voice (2011)', 'De fora, parece loucura', 'E se você entrasse só para desmascarar?']],
  lados: [['pertencer', 'Pertencer', 'E quando ninguém quer ser o único?', ['A Onda (2008)', 'Zelig (1983)']],
    ['obedecer', 'Obedecer', 'E quando alguém pede por favor?', ['Experimenter (2015)', 'A Experiência (2001)']],
    ['acreditar', 'Acreditar', 'E quando a dúvida vira fé?', ['Sound of My Voice (2011)']]], cit: ['Nascido para Matar', 'Charlie Says'] },
  10: { t: 'Todo mundo quer ser galã', p: '50% 26%', ig: '', f: [
    ['Mais Estranho que a Ficção (2006)', 'Uma voz narra tudo o que ele faz', 'E se a sua vida já estivesse sendo escrita?', 1]], cit: ['Branca de Neve e os Sete Anões', 'A Bela e a Fera', 'Barbie'] },
  11: { t: 'Sua segunda-feira começa na sexta', p: '50% 16%', z: 190, ig: '', f: [
    ['Toni Erdmann (2016)', 'Ela morre de vergonha. Ele sabe', 'E põe a peruca mesmo assim', 1]], cit: ['O Palhaço', 'Patch Adams: O Amor É Contagioso'] },
};
