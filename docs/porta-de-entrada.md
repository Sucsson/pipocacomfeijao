# Porta de entrada do site: 1 ingresso + 12 títulos (decisão do André, 28/12/2026)

Vale para a conta grátis. Substitui a Maratona dos 3 ingressos. A /historias (`historias.md`) continua sendo a entrada planejada de quem vem do Instagram.

## O caminho
1. **Quiz de 7 perguntas → e-mail → 1 ingresso** com o filme escolhido.
2. No ingresso, **👍 / 👎**. Com 👍 ou sem tocar em nada, fica como está. Com **👎** (já viu ou não combina), aparece "Quero uma nova descoberta". Limite: **1 nova descoberta** por conta, uma única vez (`DEGUSTA.TROCAS`).
3. Junto do ingresso, o botão **"Descobertas ilimitadas"** leva à assinatura.
4. **12 títulos do acervo, encontrados pelos filtros** (28/12, 03h41). Nada aparece antes de filtrar: são 9 botões, um por premissa, e dá para marcar vários, mais a barra original do acervo com busca, Emoção, Grau de Feijão e todos os avançados, valendo só sobre os 12. Combinação sem resultado convida para "Descobertas ilimitadas". Cada premissa abre 1 filme; as 3 mais próximas do quiz abrem 2 (o site tem 9 premissas, por isso 9 + 3). Contador "x de 12 descobertos". São escolhidos pelas respostas do quiz **uma vez só**: refazer o quiz ou marcar filmes nunca abre um 13º.
5. **Meu Perfil Cinematográfico aberto**, com o quiz, o ingresso, os 12 e as marcas 👍/👎 (até 3 atualizações por dia, dentro do teto diário de IA).
6. **Chat fechado** na conta grátis (só quem comprou indicações antes ainda usa). Os sorteios e o 2º/3º ingresso são do assinante.

## Filme já marcado (👍 ou 👎), em todo o site
- Nunca é a primeira indicação: fica fora do quiz, das novas rodadas, das "3 primeiras descobertas", do chat e dos dois sorteios.
- Nos filtros e na busca aparece **em cinza, com "Você já viu", no fim da lista**. O que a pessoa acabou de marcar fica no lugar até a próxima busca ou filtro. Em "avaliados", "minha lista" e "descobertas", aparece normal.

## Técnico
- `functions/_degusta.js` (regras), `functions/api/degusta.js` (GET os 12 · POST troca), `gratDraw` em `public/app.js`, `tests/porta-de-entrada.test.mjs`.
- Sem SQL novo: `events` guarda `gratis_doze9` e `gratis_troca` com o e-mail em hash. **Não apagar esses eventos**: sem eles a conta ganharia outros 12.
- O 2º e o 3º ingresso seguem reservados (`trilha:N:p`): se a pessoa assinar, continua em "Suas 3 primeiras descobertas".
- Bônus de +5 do Anual: 24 h contadas do resgate do ingresso (`promo_credits.maratona_at`; no Painel, "Completaram a Maratona" passa a contar esses resgates). Crédito de recuperação desligado (`PROMO.ativo`), os já concedidos valem até vencer.
- Quem já tinha resgatado 2 ou 3 ingressos continua vendo todos.
