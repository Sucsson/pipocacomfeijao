# Respostas automáticas do Instagram (palavra no comentário → link por direct)

01/01/2027. Ferramenta sugerida: **Meta Business Suite** (grátis, só no computador): Caixa de Entrada → Automações → Criar automação → "Comentar para enviar mensagem". Uma automação por palavra.

Os endereços curtos são do próprio site (`functions/_palavras.js`); no ar e testados um a um em 01/01/2027. Valem com ou sem acento, abrem o card do filme e marcam a origem. Palavra nova: uma linha nesse arquivo + uma aqui.

**Resposta pública (igual em todas, sem o nome do filme):** Te mandei no direct! 🍿 Se não chegou, olha em "Solicitações".

**Quando a prévia da árvore entrar no ar** (OK do André em 01/01/2027): os mesmos endereços passam a abrir a prévia já no vídeo certo, que pede o e-mail antes de revelar o filme (`arvore-das-descobertas.md`). O texto abaixo serve para antes e depois: cadastrar uma vez só. Mudança em `functions/_palavras.js` e `functions/_middleware.js`. Até lá, o link segue abrindo o filme direto.

| Vídeo | Palavras a cadastrar (com e sem acento, maiúscula e minúscula) | Mensagem privada |
|---|---|---|
| 3 | FEIJÃO | Oi! Sua descoberta te espera: o filme do jantar que sai do controle quando um cometa passa. https://pipocacomfeijao.com.br/feijao Depois volta e me conta o que você entendeu do final. |
| 5 | FICHA | Oi! Sua descoberta te espera: o filme do milionário que ganha um jogo de presente e perde o controle da própria vida. https://pipocacomfeijao.com.br/ficha Depois volta e me conta: você entrava nesse jogo? |
| 8 | COR | Oi! Sua descoberta te espera: o filme dos irmãos que vão parar dentro de uma série em preto e branco. https://pipocacomfeijao.com.br/cor Depois volta e me conta qual filme sempre colore o seu dia. |
| 10 | PRÍNCIPE | Oi! Sua descoberta te espera: o filme do homem que começa a ouvir uma voz narrando a própria vida. https://pipocacomfeijao.com.br/principe Depois volta e me conta: você tá vivendo o papel que escolheu? |
| 11 | PALHAÇO | Oi! Sua descoberta te espera: o filme do pai de peruca e dentadura falsa que aparece de surpresa na vida da filha. https://pipocacomfeijao.com.br/palhaco Depois volta e me conta quem é a sexta-feira da sua casa. |

**Teste antes de postar:** comentar a palavra de outra conta e conferir a resposta pública, o direct e se o link abre o filme certo.
