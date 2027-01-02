# Parecer do Agente 10 · cartao-link-4

## 1. Resultado: APROVADO COM RESSALVAS
Vale para publicar com o cartão restrito ao dono e ao link de teste. **Não** vale para abrir o cartão a todos: faltam o teste real e as correções da seção 6.

## 2. Aberto e medido
- Lidos: os 11 arquivos de material e os critérios. Hashes conferem.
- Executado: testes do pacote, linhas 1 a 145, em cópia temporária: 0 falhas. Módulos ausentes (créditos, webhook e outros) viraram substitutos vazios; o teste "conferência não entra nas vendas" passou sem provar nada.
- Sondas próprias, com Mercado Pago (MP) e banco simulados, e contraste medido na captura.
- **Não avaliado:** formulário real do MP, cobrança real, webhook, rotas /api/me e /api/checkout, tela de cancelar, index.html, política de segurança da página (CSP), Termos; telas do Mensal, de recusa e de resposta incerta; execução do SQL. Os testes de tela (linhas 146 a 151) não rodaram.

## 3. Dimensões
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Dados do cartão | 9 | Só o token chega ao servidor; nome e CPF vão ao MP; nada disso é gravado | observado e medido |
| Valor e plano | 9 | Definidos no servidor e conferidos na resposta | medido |
| Cobrança dupla | 7 | Duas abas e cartão × MP: uma só. Restam P1 a P3 | medido |
| Link de teste | 8 | Um por plano, prazo, desliga por variável | medido |
| Cancelamento (servidor) | 9 | Só a própria conta; confirma no MP antes de dizer que cancelou | medido |
| Mensagens | 7 | Claras; P5 contradiz o teste | medido |
| Tela | 8 | Contraste mínimo medido de 5,6:1, claro e escuro; só o Anual | medido |
| Roteiro do teste | 5 | Faltam saída da conta e critério de sucesso | observado |
| Estratégia | 8 | Resolve o atrito do login no MP com risco contido | opinião |

## 4. Pontos fortes
- O pedido é anotado antes da cobrança e serve de trava única aos dois caminhos.
- Na dúvida, espera e diz que não sabe.

## 5. Problemas, por gravidade
**P1 · Média (rara, grave) · subscribe.js:162 e 180.** Afeta o caminho do MP, já usado por todos. Cliente com assinatura vencida mas ainda autorizada abre o checkout; se a gravação "checkout" falhar, o pedido é apagado, mas o link de pagamento segue para a pessoa. Na sonda, ela pagou: o banco ficou com a assinatura antiga vencida, sem acesso novo, e a antiga continuou autorizada. Depende de falha pontual do banco e de o MP não devolver o e-mail do pagador.

**P2 · Média · _cartao.js:69 a 73.** Resposta perdida, aviso do MP ausente e busca sem resultado: após 15 minutos nasce a segunda assinatura. Na sonda, duas ficaram autorizadas até o aviso atrasado chegar. Isso fere "uma tentativa nunca gera duas" se a busca real do MP não achar. O teste registra "busca achou / NÃO achou", mas o roteiro não manda olhar. Essa busca roda na hora: um "NÃO achou" pode ser só atraso.

**P3 · Média · subscribe.js:121.** Para o mesmo cliente vencido, um checkout aberto não é cancelado quando ele paga com cartão. Na sonda, o link antigo seguiu pagável; pago depois, trocou a assinatura: duas cobranças possíveis.

**P4 · Média · roteiro-teste.md, passo 4.** Depois do Mensal, a pessoa fica logada. Com sessão aberta, o campo de e-mail some (tela.js:72) e, com acesso ativo, os botões de plano nem abrem a janela (tela.js:173). Repetir exige sair da conta.

**P5 · Média · subscribe.js:54.** Link usado, ou oscilação do banco, no momento de pagar: "Use o Mercado Pago". A tela.js:3 diz o oposto: "Não pague por aqui". A convidada pode pagar fora do teste. O atalho do MP também fica visível na sessão de teste (tela.js:69).

**P6 · Baixa · _cartao.js:70.** Valor errado que o site não conseguiu desfazer: dois minutos depois, nova tentativa responde "já foi aprovada" e libera o acesso.

**P7 · Baixa.** Duas pessoas ao mesmo tempo no mesmo plano passam pelo link (sonda: duas aprovadas). Os critérios preveem uso em sequência.

**P8 · Baixa · t.png.** "Falta só o cartão" encabeça um formulário que também pede e-mail, nome e CPF. O e-mail não tem rótulo fixo. (opinião)

## 6. Correções exigidas
**Antes de enviar o link:**
1. Roteiro: sair da conta ou usar janela anônima antes do Anual (P4).
2. Roteiro: dizer o que é sucesso: uma assinatura, uma cobrança, valor certo, acesso liberado, cancelamento confirmado, devolução feita. Repetir a busca do MP alguns minutos depois (P2).
3. Mensagem própria no link de teste, sem mandar ao MP (P5).

**P1:** corrigir já, de preferência nesta publicação: não apagar o pedido depois que o MP criou a assinatura.

**Antes de abrir a todos:** P3, P6, busca real comprovada (P2) e telas de recusa, incerteza e cancelamento auditadas.

## 7. O que a tornaria memorável
Uma confirmação com a cara do site: um ingresso com plano, valor, próxima cobrança e onde cancelar. Depende do André.

## 8. Contaminação recebida
O contexto trouxe mensagens do André (não consegue testar na própria conta; quer Mensal e Anual; se funcionar, abrir a todos), a chave pública do MP e memória com preferências. Nenhum parecer anterior. Nada usado como prova.
