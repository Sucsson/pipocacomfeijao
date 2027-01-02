# Parecer · cartao-site-1

## 1. Resultado: REPROVADO
Há dois caminhos para cobrança dupla, um cancelamento que alcança a conta de outra pessoa e mensagens que afirmam o que o sistema não garante.

## 2. Aberto e medido
- **Aberto:** os 10 arquivos de código e texto e as 4 imagens.
- **Medido:** teste do pacote, 29 de 29 passaram, com `_creditos`, `_analitica`, `_metricas` e as bases de filmes substituídos por versões vazias. Simulações próprias em `saida/t/tests/critico_run.mjs`. Contraste nas imagens.
- **Não avaliado:** formulário e respostas reais do Mercado Pago (MP); `/api/me`, `/api/config` e `/api/checkout`; quem abre a tela do cartão; botão no Meu Perfil; janela de cancelar no escuro e já cancelada; tela de escolha do plano.

## 3. Dimensões
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Estratégia | 9 | Tira a exigência de conta no MP e mantém a alternativa | opinião |
| Privacidade do cartão | 8 | Só o token chega ao servidor; nome e CPF não vão no pedido | observado |
| Cobrança | 4 | Duas assinaturas autorizadas em dois cenários | medido (simulado) |
| Cancelamento | 5 | Exige login e confirmação, mas cancelou assinatura alheia | medido (simulado) |
| Mensagens | 5 | Recusa clara; outras em inglês ou sem garantia | medido |
| Narrativa da tela | 8 | Plano, valor, dados, botão: ordem certa | opinião |
| Identidade e leitura | 8 | Textos do site entre 5,6 e 15:1 | medido |
| Criatividade | 7 | Correta e com a cara da marca; pouco marcante | opinião |

## 4. Pontos fortes
- Valor definido no servidor e conferido na resposta.
- Sem chave, o recurso fica desligado; no modo de teste, o servidor recusa quem não é o dono.
- Recusa de cartão com duas saídas (n2); janela de cancelar com data, reembolso e botão visível (n4).

## 5. Problemas
**Graves**
1. **Resposta perdida gera assinatura órfã e cobrança dupla** (`subscribe.js` 80 e 142). Simulei o MP criando a assinatura e a resposta se perdendo. O aviso do MP chegou depois: nenhuma linha no banco, nenhum e-mail, nenhum alerta ao dono. A tela promete "avisamos por e-mail". Ao tentar de novo: duas autorizadas. O pedido não leva chave de idempotência. Se o MP real devolver o e-mail do pagador, parte se recupera; o próprio teste supõe que pode não devolver.
2. **Pedidos simultâneos** (duas abas): os dois responderam "aprovada", com duas assinaturas autorizadas. Um aviso posterior pode cancelar uma, talvez tarde.
3. **Cancelar atinge outra conta** (`cancelar.js` 21-22). No filtro `like`, o `_` do e-mail vale por qualquer caractere. Com a regra real do SQL, `ana_luz@` cancelou também a renovação de `ana.luz@`. Alcance pequeno (só quem tem registro de migração), mas viola "só a própria conta". O simulador do pacote compara texto literal e esconde a falha. O filtro se repete em `renovacaoAutorizada` e `subscribe.js` 99.

**Médios**

4. **Quem cancela logo após a cobrança pode perder o período pago.** `cancelar.js` não atualiza a data antes de cancelar. Simulado: anual já cobrado, aviso ainda não recebido, acesso ficou em 3 dias em vez de 12 meses.
5. **"Nada foi cobrado" sem garantia** (`subscribe.js` 87-89): se o valor diverge e o cancelamento falha, a assinatura continua autorizada, e a tela nega a cobrança.
6. **Erro cru na tela** (`tela.js` 101): apareceu "Invalid card_token_id". Falha interna também mostraria texto técnico.
7. **Orientação contraditória** (`subscribe.js` 33): manda cancelar "no Mercado Pago" quem pode não ter conta lá.
8. **Termos:** data de 30/12/2026, embora o código date o cancelamento pelo site de 01/01/2027. Não citam CPF e nome enviados ao MP nem o resumo irreversível de IP e e-mail guardado na trava.

**Leves**

9. Fechar a janela ou tocar em "Trocar plano" durante o pagamento não é bloqueado; uma recusa depois disso some sem aviso.
10. Os erros nos campos do MP tentam focar uma `div`, que não recebe foco.
11. Nas imagens, os campos simulados do cartão têm recuo diferente e contraste de 3,3:1 no escuro: conferir no real.

## 6. Correções exigidas
1. Chave de idempotência por tentativa (confirmar suporte do MP), registro da tentativa **antes** de chamar o MP e reconciliação: assinatura sem dono gera alerta e é ligada à pessoa ou cancelada.
2. Trava no banco por e-mail contra pedidos simultâneos.
3. Comparar o e-mail exato de cada registro antes de cancelar, nos três pontos.
4. Atualizar a data de acesso pelo MP antes de cancelar.
5. Corrigir as mensagens 5, 6 e 7; nunca mostrar texto do MP ou do banco.
6. Atualizar os Termos.
7. Testes para 1 a 5, com `like` fiel ao SQL.
8. Antes de abrir a todos: teste real de aprovação, recusa, primeira cobrança e cancelamento, com imagens do formulário verdadeiro nos dois modos.

Alternativa: o cartão em modo dono não expõe o público às falhas 1 e 2; o cancelamento precisa da correção 3 antes de ir ao ar.

## 7. Para ser memorável
Um "ingresso carimbado" ao aprovar, já com a primeira descoberta. No cancelamento, e-mail de comprovante com a data final do acesso. Depende do André.

## 8. Contaminação
O ambiente trouxe falas do André: "como resolver?" e "pode ser o fato do usuário n ter conta no mercado pago? isso n deveria ser um impediditvo", além de memória, preferências e instruções do repositório. Nada serviu de prova.
