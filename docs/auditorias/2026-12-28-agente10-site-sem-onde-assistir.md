# Parecer do Agente 10 · site-sem-onde-3

## 1. Resultado
**APROVADO COM RESSALVAS.** O pedido foi atendido em tudo o que abri. Nada impede publicar.

## 2. O que foi aberto e medido
**Medido**
- Os hashes do pacote conferem. Os seis arquivos .js passam na checagem de sintaxe.
- Busca por nomes de plataforma e por "onde assistir" em todos os .js e .html.
- Cruzamento das referências por id do app.js com os elementos existentes: nenhuma órfã.
- Site aberto no Chrome com servidor e dois filmes simulados: visitante (390 px), assinante (390 e 1280 px) e página de filme compartilhado (390 px). Zero erro de JavaScript e zero sobra lateral. Pus plataformas de propósito nos dados simulados e nenhuma apareceu.

**Observado:** as cinco telas do pacote; textos de index, Termos e base do chat; código do card, sorteio, correção, sugestão e trilha.

**Não avaliado**
- Respostas reais do chat (declarado no pedido).
- Fora do pacote, sem aviso no pedido: rota e instruções completas do chat, `_catalog.js`, `_vod.js`, e-mails e o painel. Não posso afirmar que os e-mails estão limpos.
- Sorteio, chat e comunidade: lidos no código, não abertos no navegador. Aparelho físico: não testado.

## 3. Avaliação por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Atende ao pedido | 9 | Nenhum botão, link, filtro ou nome de serviço de filmes nas telas abertas | Medido |
| Código | 8,5 | Sem erros nem órfãos; resta CSS morto | Medido |
| Textos | 7 | Honestos, com ambiguidades (seção 5) | Observado |
| Composição | 8 | Card fecha bem sem o botão retirado, no celular e no computador | Observado |
| Risco para assinantes | 7 | Nada quebra; a mudança só é dita nos Termos | Observado e opinião |
| Estratégia e narrativa | 8 | "Curadoria, não streaming" é coerente | Opinião |
| Identidade | 8,5 | Picote, cores e Grau de Feijão intactos | Observado; gosto depende do André |

## 4. Pontos fortes
- A retirada é na origem: `catalog.js` manda a posição 21 vazia e preserva os índices. Uma cópia antiga guardada no aparelho também não mostra plataforma.
- A base do chat proíbe afirmar que o filme está ou não disponível.

## 5. Problemas, por gravidade
**Médios**
1. **O chat pode cobrar pela frustração** (`_fdc.js`, linha 16). Se a pessoa não achou o filme, o chat deve oferecer outro. Pela regra do próprio site, cada filme indicado usa 1 crédito. Quem reclama pode pagar de novo. Cobrança não testada.
2. **Quem compra não é avisado de forma direta** (`index.html`, linhas 2946, 2953 e 2998). O texto diz que o site não exibe os filmes, mas só os Termos dizem que ele não informa onde estão. "Você usa os serviços da sua preferência" sugere que o filme estará no serviço que a pessoa já assina. Consequência possível: decepção depois do pagamento. Ser mais claro pode criar objeção; decisão do André.
3. **Termos com sobras e tensão** (`termos.html`, seção 2). "Você usa as plataformas oficiais" supõe que o filme está nelas; o parágrafo seguinte admite que pode não estar. "Nomes de serviços eventualmente citados" perdeu a função para os filmes. A seção 8 promete avisar no site mudanças importantes, e não encontrei aviso nos arquivos.

**Leves**

4. **Correção estreita** (`corr.png`). "Viu algo que não bate neste filme?" promete qualquer correção, mas o formulário só envia se a pessoa escolher um Grau de Feijão.
5. **"Onde você encontrou o filme?"** (`sug.png`) é obrigatório e pode receber nome de plataforma. Vai só para a curadoria; não descumpre o pedido.
6. **A disponibilidade ainda pesa na trilha** (`_trilha.js`, linha 86): filmes já achados no Brasil ganham 3 pontos. É interno, mas a lista envelhece sem manutenção.
7. **"Nunca cite plataforma, link ou preço"** (`_fdc.js`, linha 16) não diz que se refere aos filmes; o chat precisa citar o preço da assinatura.
8. **Limpeza:** cerca de 26 linhas do index ainda trazem estilos `.watch`, `.onde` ou `data-onde`; o id `chWal` está duplicado.

## 6. Correções exigidas
Nenhuma bloqueia a publicação. Pedidas para a próxima versão:
1. Chat: oferecer outro filme só se a pessoa quiser e avisar antes que usa 1 crédito, ou não cobrar nesse caso (decisão do André).
2. Chat: trocar por "nunca cite plataforma, link ou preço **para assistir a um filme**".
3. Termos: "a exibição é feita por terceiros, sob as regras e os preços deles"; retirar ou reescrever a frase dos nomes citados.
4. Correção: ajustar a chamada para falar só do Grau de Feijão, ou aceitar comentário sem nota.
5. Depois de publicar, testar o chat com "onde assisto?", "tem na Netflix?" e "não achei o filme".

## 7. O que faria a entrega ser memorável
Hoje ela é correta, não marcante. Para ir além, tornar a busca parte da descoberta, sem botão. O card já mostra título original e ano, boas pistas para achar um filme raro. O chat, que hoje sugere "título e ano", deveria incluir o **título original**: "procure por Kynodontas, 2009".

## 8. Contaminação recebida
Mensagens do André: frustração com filmes não encontrados, recusa ao JustWatch, retirada de todo "onde assistir" (site e vídeos), pergunta sobre problema legal e aviso pessoal aos fundadores. Vieram também preferências salvas. Nada serviu de prova; usei o pedido de `criterios/`.
