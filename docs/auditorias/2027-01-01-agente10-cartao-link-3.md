# Parecer do Agente 10 · cartao-link-3

## 1. Resultado: REPROVADO
Reproduzi quatro situações com duas assinaturas vivas para a mesma pessoa. Uma (P1) está no caminho pelo Mercado Pago, usado por todos. O critério é "sem cobrança dupla". O link com e-mail novo passou.

## 2. O que foi aberto e medido
- **Abertos:** todos os arquivos do pacote (hashes conferem).
- **Rodado:** 62 verificações do teste recebido, todas certas, com Mercado Pago e banco simulados. Os módulos ausentes viraram substitutos vazios meus. Somei 7 cenários (`saida/sim/tests/b.mjs`).
- **Medido:** contraste na imagem.
- **Não avaliado:** formulário e cobrança reais, `mp-webhook.js` (o teste dele ficou de fora), `/api/me`, `/api/checkout`, HTML/CSS, as 4 verificações de tela e as telas de recusa, espera e sucesso. Não sei se o SQL já rodou em produção, nem se P1 é anterior a esta entrega.

## 3. Por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Dados do cartão | 9 | Servidor só recebe token; CPF e nome vão ao Mercado Pago | observado no código |
| Sem cobrança dupla | 5 | Abas e caminhos simultâneos corretos; P1 a P4 falham | medido em simulação |
| Link de teste | 8 | Código, prazo, uso por plano e desligamento funcionam | medido em simulação |
| Cancelamento | 8 | Confirma no Mercado Pago antes de dizer que cancelou; ver P6 | medido em simulação |
| Mensagens | 7 | Claras; algumas não correspondem ao fato | observado |
| Visual, claro e escuro | 8 | Menor contraste medido: 5,64:1 | medido na imagem |
| Estratégia do teste | 7 | Cobrança real avisada; falta roteiro | opinião |

## 4. Pontos fortes
- O pedido é anotado antes da cobrança, com índice único no banco: duas abas geram uma só assinatura.
- Resposta perdida não vira "nada foi cobrado".
- O teste registra se a busca do Mercado Pago encontra a assinatura.

## 5. Problemas, por gravidade
**Graves**
- **P1. Assinatura vencida, mas ainda autorizada, pelo Mercado Pago** (`subscribe.js` 133-140). Ocorre, por exemplo, quando a renovação falha e a pessoa assina de novo. O banco troca o id antigo pelo novo e mantém "authorized". Quando a nova é paga, `syncPreapproval` já não vê a antiga. Resultado: `velha` e `pre3` autorizadas, sem aviso ao dono.
- **P2. Mesma pessoa, pelo cartão, com falha na leitura após aprovar** (linhas 158-161). O pedido fecha como aprovado, mas o banco segue com a antiga. A nova tentativa criou a segunda: `pre1` e `pre2` autorizadas.
- **P3. Valor divergente que o site não conseguiu desfazer** (linha 117). A tela pede para não tentar de novo, mas o pedido é fechado e o servidor aceita: `pre4` e `pre5` autorizadas.

**Condicionado ao teste real**
- **P4. Resposta perdida, sem aviso e com busca que não encontra** (`_cartao.js` 68-70). Depois de 15 minutos, libera e cria a segunda. Se o teste registrar "busca NÃO achou", a proteção não serve para abrir a todos.

**Médios**
- **P5. Aviso de link usado ou vencido some** (`tela.js` 163 e 171-174). Pelos botões de plano, `abrirPlano` chama `mostraPlano`, que apaga a mensagem. O botão segue para o Mercado Pago, e a convidada pode pagar fora do teste.
- **P6. Cancelamento com banco atrasado** (`cancelar.js` 21). Assinatura autorizada no Mercado Pago e pendente no banco recebe "Não há assinatura ativa". A pessoa fica sem como cancelar.
- **P7. Os dois planos com o mesmo e-mail.** O Anual é recusado depois do Mensal. Só passou com o Mensal cancelado e a pessoa logada, e `abrirPlano` barra quem tem acesso completo. A tela não explica isso.

**Menores**
- **P8.** Falha do banco ao anotar o pedido vira "Já existe um pagamento em andamento", o que é falso (linhas 76-78). Atinge também o Mercado Pago.
- **P9.** Uma assinatura do dono pelo cartão gasta o plano do link (`_cartao.js` 21).

## 6. Correções exigidas
1. P1: antes de abrir o checkout, guardar ou resolver a assinatura antiga, de modo que a aprovação da nova sempre cancele a anterior. Não cancelar a antiga antes de a nova ser paga.
2. P2: conferir também o último pedido aprovado do e-mail antes de criar outro.
3. P3: manter o pedido bloqueado até a divergência ser resolvida.
4. P5: preservar o aviso e desativar o botão de assinar quando o link não valer.
5. P6: consultar o Mercado Pago quando o banco disser "pending".
6. P8: mensagem própria para falha interna.
7. P7: roteiro escrito, com um e-mail para cada plano.
8. Acrescentar P1, P2, P3 e P6 ao teste automático.

Antes de abrir a todos: cartão real nos dois planos, resultado da busca (P4) e telas de recusa e sucesso vistas num celular.

**Alternativa para o André decidir:** se P1 já existir no site atual, esta entrega não o cria, mas também não cumpre a trava que promete. Um teste restrito a e-mails novos não passa por P1 nem P2.

## 7. O que faria ser memorável
Uma confirmação com a cara do site: um ingresso com plano, valor, próxima cobrança e onde cancelar.

## 8. Contaminação recebida
O contexto trouxe mensagens do André: não consegue testar na própria conta porque o cartão costuma dar erro; quer os dois planos e, se funcionar, abrir a todos. Trouxe também a chave pública (igual à do código), preferências e memória do projeto. Nenhum parecer anterior. Nada disso serviu de prova.
