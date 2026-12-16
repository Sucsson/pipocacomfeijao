# Página "Histórias" (/historias) — nova porta de entrada vinda do Instagram

## IMPLEMENTADO em 16/12/2026 (tarde)
- Página no ar como modo do index.html (`functions/_middleware.js` → `paginaHistorias`; `body.historias`), uma rolagem só, no tema da pessoa (claro/escuro).
- Vitrine: `functions/_historias.js` (lista `HISTORIAS`; a mais recente em cima; máx. 5). Começa só com O Lagosta. Capa em `public/historias/lagosta.jpg`.
  **Falta o MP4 do Lagosta**: salvar em `public/historias/lagosta.mp4` (≤ 720p, poucos MB) e preencher `video: '/historias/lagosta.mp4'`. Sem vídeo, aparece só a capa.
- `/api/historias`: GET devolve a lista SEM o filme; POST revela SÓ o filme da história (linha igual à do /api/catalog, via `functions/_linha.js`) + contagens. A regra do e-mail vale no servidor: cookie assinado `pcf_hs` (HttpOnly) + no máximo 3 revelações livres por rede/dia (aba anônima). Logado ou com e-mail: tudo abre.
- "Mais N histórias como esta": `maisComoEsta()` em `_historias.js` (premissa principal + qualquer emoção do filme + Grau ≥ 8 → … → só a premissa; mínimo 5). O Lagosta: 25 · 80 · 53 · 91 (bate com o exemplo).
- Card revelado = `item()` do site, com 📤 Compartilhar para visitante (o link compartilhado é `/historias?v=<id>`, cuja prévia mostra o título-isca e a capa, nunca o filme); 💬 Resenhas rola até a assinatura; 👍/👎/Salvar marcam e pedem o e-mail.
- Assinatura na própria página: botão chama `/api/subscribe` com o e-mail (o da vitrine já vem preenchido) → checkout do Mercado Pago, liberação automática como no resto do site.
- Leads: tabela `historias_leads` (`supabase/etapa20.sql`, na aba 🗄️ Supabase). Até rodar o SQL, os e-mails ficam guardados em `events` (kind `historias_lead`). Métricas: evento `historias` (0 abriu · 1 revelou · 2 viu o pedido de e-mail · 3 deixou o e-mail · 4 tocou em assinar).
- Acesso pelo site: link "🎬 Histórias dos nossos vídeos" no topo do visitante, botão "Histórias" no painel de quem está logado e no rodapé. Bio do Instagram: `https://pipocacomfeijao.com.br/historias?utm_source=instagram&utm_medium=bio`.
- Atenção: em /historias o `?v=` é a história; o código de confirmação do e-mail (`?v=` na página inicial) continua só fora dela.
- Testes: `tests/historias.test.mjs`.
- **Ainda NÃO feito**: "Suas 3 primeiras descobertas" (Maratona vira iniciação do assinante, seção abaixo). Fica para a próxima conversa.


Aprovada pelo André em 16/12/2026 (madrugada), a partir do protótipo navegável:
https://claude.ai/artifact/PGNgs75mJ97aBhuDQUyfx2 (telas "Porta de entrada" e "Depois de 'Quero descobrir mais histórias'").
Vale junto com `docs/posicionamento.md` (o produto é a descoberta; IA nos bastidores; comunicação humana).

## Atualização 16/12/2026 (11h47, André): TUDO NUMA PÁGINA SÓ
- Não existe mais tela separada de assinatura: a página é uma rolagem única.
- Ordem: topo (título e subtítulo) → **5 histórias em sequência** ("História 1 · último vídeo", "História 2"… "História 5"), cada uma com vídeo + título-isca + "Revelar a história" e o card ao lado (computador) ou abaixo (celular); regra do e-mail igual (1ª livre, 2ª pede e-mail) → bloco vermelho "Sua jornada começa agora!" → no lugar do botão, o texto **"Descubra todas as histórias" com setas animadas para baixo** (não é botão; leva à parte seguinte) → logo abaixo, na mesma página, a parte da assinatura (Acervo Completo, título, aviso da curadoria, benefícios na horizontal, planos e botão para o Mercado Pago) → rodapé.
- O "💬 Resenhas" do card leva à parte da assinatura na própria página.
- Todas as histórias, inclusive a 1ª, começam **fechadas**: o botão "Revelar a história" tem um cadeado e o card só aparece depois do toque (não existe mais "Esconder a história"). A 1ª revelação (qualquer uma) é livre; a partir da 2ª pede o e-mail.
- As seções "Tela de assinatura" e "Vitrine" acima continuam valendo para o conteúdo; muda só a organização.

## Maratona vira iniciação do assinante: "Suas 3 primeiras descobertas" (decisão do André, 16/12/2026, 12h)
- Lógica nova: a pessoa entra pelo desejo (vídeo → /historias), assina por ele, e só DEPOIS de assinar encontra a gamificação, como forma de entender a plataforma. A Maratona deixa de ser porta de entrada da conta grátis.
- Nome para o assinante: **"Suas 3 primeiras descobertas"** (linguagem de iniciação, não de prêmio; nada de "resgatar ingressos grátis").
- Logo depois do pagamento: boas-vindas com botão em destaque para começar e opção "fazer depois" visível. Pode ser feita a qualquer momento por um atalho fixo na área do assinante, com o progresso salvo (1 de 3, 2 de 3…).
- Cada descoberta apresenta uma ferramenta: 1ª o quiz, 2ª a conversa com o curador, 3ª os filtros (Premissa, Emoção e Grau de Feijão). Reaproveitar o visual e a mecânica atuais da Maratona.
- Fechamento: os 3 filmes vão para a lista da pessoa e ela recebe o primeiro retrato do Meu Perfil Cinematográfico ("agora a plataforma já te conhece").
- Sai da conta grátis: a Maratona e o que depende dela (inclusive o crédito único de recuperação de quem não assina em 5 dias). Quem não assinou fica com a /historias (1ª revelação livre, e-mail na 2ª).
- Implementar na mesma leva da /historias.

## Depois da revelação: "Mais N histórias como esta te esperam" (decisão do André, 16/12/2026, 12h22)
- Objetivo: a revelação não pode parecer tudo o que a plataforma oferece. Logo abaixo do card revelado, mostrar os pontos relevantes do card e QUANTOS filmes do acervo têm essas características (vale como exceção à decisão de 10/12 de esconder quantidades: o total do acervo continua escondido, só "mais de 500").
- Título: "Mais N histórias como esta te esperam", onde N = filmes com a combinação mais completa que tenha pelo menos 5 filmes, nesta ordem: premissa + emoção + Grau de Feijão alto (≥ 8) → premissa + emoção → premissa + Grau → só a premissa. A frase de apoio acompanha o critério usado ("Com a mesma premissa, a mesma emoção e Grau de Feijão alto. E isso é só uma das combinações:"). Nunca mostrar combinações com menos de 5.
- Linhas com cada característica do card e sua contagem (cor da premissa + nome + "N filmes"): cada premissa do card e "Grau de Feijão X ou mais".
- Tem que apelar ao visual (André): cada premissa aparece com a FAIXA REAL do card (cor, nome e símbolo, com o picote) e a contagem embaixo em destaque; o Grau de Feijão aparece com o selo real dos feijões dourados (ex.: 9/10) e a contagem.
- (Os 3 cards desfocados e o botão "Descobrir quais são" foram RETIRADOS pelo André em 16/12, 12h35.)
- Logo abaixo do selo do Grau de Feijão de CADA filme revelado: botão dourado "Descobrir todas as histórias" (com seta para baixo) que rola a página até a parte de pagamento (assinatura). O selo do Grau aparece sem moldura, direto sobre o cartão.
- Contagens calculadas pelo site, filme a filme, a partir do acervo (`_curadoria.js` e `_grau.js`), excluindo o próprio filme. Exemplo real em 16/12 (O Lagosta): Experimentos psicológicos 80, Amores incomuns 53, Grau 9+ 91, combinação premissa + emoção + Grau ≥ 8 = 25.

## A lógica (funil)
Instagram (a história capta, sem dizer o filme) → link da bio (a revelação) → site (o universo de histórias) → assinatura.
A página deve parecer continuação do vídeo, não página de vendas.

## Endereço e acesso
- Página nova em **pipocacomfeijao.com.br/historias**. A página inicial atual continua como está.
- O **link da bio do Instagram aponta direto para /historias** (com `?utm_source=instagram&utm_medium=bio`).
- Quem entra pelo site encontra uma aba/link **"Histórias"** que leva para lá (visitante e logado).
- Deep link por vídeo: `/historias?v=<id>` abre a página já com aquela história em destaque e revelada (para o futuro "comente e receba o link").
- Implementar como modo do index.html (igual a /assinatura via `functions/_middleware.js`), para reaproveitar o card real (`item()` em app.js), os estilos e as funções dos botões.

## Conteúdo da página (textos aprovados, sem mudar)
1. Topo: marca "PIPOCA COM FEIJÃO" com **"COM FEIJÃO" em amarelo**; link "Entrar".
2. Rótulo pequeno: "Você viu no Instagram".
3. Título (sem ponto final): **Toda história tem um filme por trás**
4. Subtítulo (sem ponto final): **Um convite para sair do óbvio e descobrir histórias que vão além do esperado**
5. "Último vídeo": vídeo da história mais recente (toca na página), com o título-isca por cima e o botão **"Revelar a história"** (alterna com "Esconder a história").
6. Ao revelar: linha "A história do vídeo é deste filme:" + **o card real do site** do filme (mesma função `item()`, mesmo visual), com TODOS os botões funcionando e **com o botão 📤 Compartilhar** (hoje ele só aparece para assinante; aqui deve aparecer).
7. "Outras histórias dos nossos vídeos" + linha "A primeira revelação é por nossa conta. Para as próximas, é só deixar seu e-mail." + as demais histórias da vitrine (imagem/vídeo + título-isca + botão).
8. Bloco vermelho final:
   - rótulo: **Sua jornada começa agora!**
   - título (sem ponto final): **A história que te trouxe até aqui é só o começo**
   - texto: **No Pipoca com Feijão, você explora narrativas surpreendentes, descobre novas perspectivas e encontra filmes que talvez nunca chegassem até você.**
   - ✦ Descubra filmes a partir de suas emoções e sensações.
   - ✦ Encontre histórias por meio de premissas que despertam sua curiosidade.
   - ✦ Saia do óbvio com o Grau de Feijão: roteiros que desafiam o convencional e surpreendem pela originalidade.
   - botão **Quero descobrir mais histórias** → tela de assinatura (abaixo).
9. Rodapé: "Critério na curadoria e caos na combinação." · Termos · Contato.

## Vitrine e regra do e-mail
- Até **5 histórias** na vitrine. **Começa só com O Lagosta** (decisão do André); as outras entram conforme os vídeos ficam prontos (pilotos seguintes: Vivarium e Sombras da Vida).
- **A pessoa pode revelar 1 história sem nada. Na 2ª, pede o e-mail** ("Deixe seu e-mail para revelar a próxima história" · "Libera todas as histórias da vitrine. Sem spam."). Depois do e-mail, todas abrem direto.
- Títulos-isca (o André gostou: criativos e sem entregar o filme). Regra: contar a situação estranha, nunca o gênero nem pistas do título. Usar o MESMO título na capa do reel, na legenda e na vitrine.
  - O Lagosta (2015): "O hotel onde ficar sozinho é proibido"
  - Vivarium (2019): "A casa perfeita da qual ninguém consegue sair"
  - Sombras da Vida: "Um fantasma que se recusa a ir embora"
- Lista da vitrine num arquivo só (ex.: `functions/_historias.js`: id, título-isca, filme (chave do catálogo), vídeo, imagem de capa, data), ordenada da mais recente para a mais antiga.
- Endpoint público que devolve as linhas do catálogo SÓ dos filmes da vitrine (o catálogo completo continua só para assinantes). A revelação e o controle da 2ª revelação devem valer no servidor (não só no navegador), para não abrir o acervo.
- Guardar os e-mails como leads (origem "historias", história revelada, data), com evento nas Métricas. Se precisar de tabela nova, o SQL entra em `SQLS` de `functions/_avisos.js` (regra do projeto).

## Botões do card para o visitante
- 👍 Gostei / 👎 Não gostei: marca e explica que ensina o curador; pede o e-mail para guardar a avaliação.
- Salvar: salva e pede o e-mail para não perder a lista.
- 🎬 Bastidores: abre a curiosidade (dado real do acervo).
- ▶ Onde assistir: abre as plataformas confirmadas (só nomes com ✅, como no site).
- 💬 Resenhas: explica que fazem parte do Acervo Completo e leva à assinatura.
- 📤 Compartilhar: o mesmo compartilhamento do site (imagem igual ao card, Stories 9:16 / Feed 4:5, copiar link).
- ✏️ Sugerir correção: o mesmo formulário do site.

## Tela de assinatura (depois de "Quero descobrir mais histórias")
- Rótulo "Acervo Completo"; título (sem ponto final) "Chega de rolar o catálogo por horas sem achar nada com a sua cara"; aviso da curadoria ("Cada título passa pela nossa curadoria. Só entra o que foge do óbvio — de qualquer gênero, de qualquer país.").
- O parágrafo "As histórias dos nossos vídeos são só a porta…" foi RETIRADO pelo André.
- Benefícios em **fileira horizontal de cartões, com rolagem para o lado** (para ganhar espaço): O Acervo Completo · Descubra do seu jeito ("Combine **P**remissa, **E**moção e Grau de Feijão para achar a história certa para hoje.") · Onde assistir cada filme · Meu Perfil Cinematográfico · Resenhas de quem também descobriu. O chat com IA fica fora da lista (IA é objeção).
- Planos (valores de `functions/_lib.js`, não mudar): **Anual R$ 9,99/mês ("R$ 119,90 por ano, cobrado à vista")**, pré-selecionado, selo "Mais vantajoso"; **Mensal R$ 14,90/mês** ("Cancele quando quiser").
- Botão "Assinar o plano Anual/Mensal" → **direto para o checkout do Mercado Pago**, sem tela no meio: usar o e-mail que a pessoa já deu na vitrine e chamar `/api/subscribe` (que cria o checkout ligado ao e-mail e libera sozinho depois do pagamento). Se ainda não deu e-mail, pedir num campo dentro do mesmo quadro. NÃO usar link fixo de plano do Mercado Pago (cobra no e-mail da conta do MP e quebra a liberação automática).
- Rodapé do quadro: "Pagamento seguro pelo Mercado Pago · cartão de crédito".

## Vídeo do Lagosta
- Versão de trabalho: cenas 1–4 animadas + 5–10 com movimento de câmera, legenda embaixo, sem títulos, ~1:11, sem nome do filme; encerramento "Quer saber qual é essa história e descobrir muitas outras? Link na bio."
- A versão final terá a narração gravada por uma amiga do André (voz real, doce e convidativa) e as cenas animadas (Kling/Wan 2.2). Na página, usar MP4 leve (≤ 720p, poucos MB) e imagem de capa.
