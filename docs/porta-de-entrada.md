# Porta de entrada do site: 1 ingresso + 9 títulos (decisão do André, 28/12/2026)

Vale para a conta grátis. Substitui a Maratona dos 3 ingressos. A /historias (`historias.md`) continua sendo a entrada planejada de quem vem do Instagram.

## O caminho
1. **Quiz de 7 perguntas → e-mail → 1 ingresso** com o filme escolhido.
2. No ingresso, **👍 / 👎**. Com 👍 ou sem tocar em nada, fica como está. Com **👎** (já viu ou não combina), aparece "Quero uma nova descoberta". Limite: **1 nova descoberta** por conta, uma única vez (`DEGUSTA.TROCAS`).
3. Junto do ingresso, o botão **"Descobertas ilimitadas"** leva à assinatura.
4. **9 títulos do acervo, 1 por premissa** (28/12, 04h11; antes, 12). Nada aparece antes de filtrar. Tocar numa premissa abre a **explicação do sentido dela** (e, abaixo das premissas, a explicação do **Grau de Feijão** em 4 faixas, `GRAUTX`) (textos em `PREMTX`, `public/app.js`) (só o texto, uma por vez; o card nunca abre ali). Cada texto tem um eixo só dele, que não pode servir para outra premissa (André, 28/12): E se = a hipótese; Tempo = o relógio; Realidades = o lugar onde se está; Amores = o vínculo; Identidade = a pessoa por dentro; Impossível = a coisa que a natureza não permite; Experimentos = quem controla; Destinos = o percurso; Mundos = o cenário inventado. O filme aparece pelos filtros: a barra original do acervo com busca, Premissa, Emoção, Grau de Feijão e todos os avançados, valendo só sobre os 9. Combinação sem resultado convida para "Descobertas ilimitadas". Desde 29/12 os títulos são **fixos, iguais para todas as contas** (lista `NOVE` em `functions/_degusta.js`, aprovada pelo André), todos pouco conhecidos: Recife Frio, Além dos Dois Minutos Infinitos, Coherence, O Homem Ideal, Homem Olhando para o Sudeste, Eega, Exam, 7 Caixas e November. O ingresso continua pessoal, pelo quiz, e nunca é um dos 9. Os 9 cards têm o mesmo tamanho e a mesma estrutura: quem não é adaptação literária leva a linha "Você sabia?" (`SABIA`, em `_degusta.js`).
5. **Meu Perfil Cinematográfico aberto**, com o quiz, o ingresso, os 9 e as marcas 👍/👎 (até 3 atualizações por dia, dentro do teto diário de IA). O acesso é só pelo botão "Meu perfil" no topo (a faixa no fim da página saiu em 28/12). A **análise detalhada** tem 4 etapas (`NIVEIS` em `functions/_perfil.js`): o texto e os sinais crescem com avaliações, conversas, resenhas e nuances; só com quiz e ingresso, é 1 parágrafo curto.
6. **Chat fechado** na conta grátis (só quem comprou indicações antes ainda usa). Os sorteios e o 2º/3º ingresso são do assinante.

## Filme já marcado (👍 ou 👎), em todo o site
- Nunca é a primeira indicação: fica fora do quiz, das novas rodadas, das "3 primeiras descobertas", do chat e dos dois sorteios.
- Nos filtros e na busca o 👎 aparece **em cinza, com "Você já viu"**, e o 👍 **com o card igual, só com o botão 👍 marcado em verde e um fade verde bem fraco nas bordas** (29/12), os dois no fim da lista. O que a pessoa acabou de marcar fica no lugar até a próxima busca ou filtro. Em "avaliados", "minha lista" e "descobertas", aparece normal.

## Técnico
- `functions/_degusta.js` (regras), `functions/api/degusta.js` (GET os 9 · POST troca), `gratDraw` em `public/app.js`, `tests/porta-de-entrada.test.mjs`.
- Sem SQL novo: `events` guarda `gratis_troca` com o e-mail em hash. **Não apagar**: sem ele a conta ganharia outra troca. (`gratis_doze9` é do modelo antigo e não é mais lido.)
- O 2º e o 3º ingresso seguem reservados (`trilha:N:p`): se a pessoa assinar, continua em "Suas 3 primeiras descobertas".
- Bônus de +5 do Anual: 24 h contadas do resgate do ingresso (`promo_credits.maratona_at`; no Painel, "Completaram a Maratona" passa a contar esses resgates). Crédito de recuperação desligado (`PROMO.ativo`), os já concedidos valem até vencer.
- Quem já tinha resgatado 2 ou 3 ingressos continua vendo todos.
