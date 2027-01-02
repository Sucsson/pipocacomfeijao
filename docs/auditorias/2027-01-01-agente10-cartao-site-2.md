# Parecer do Agente 10 · cartao-site-2

## 1. Resultado: **REPROVADO**
O critério "uma tentativa nunca gera duas assinaturas, mesmo com resposta perdida" falha em dois caminhos reproduzidos. O cancelamento, sozinho, seria APROVADO COM RESSALVAS e pode sair separado.

## 2. Aberto e medido
- **Lido:** todos os arquivos de código, SQL, termos e testes; as 6 imagens.
- **Medido:** testes da entrega (todos passam) e 6 sondas minhas, com Mercado Pago, banco e módulos ausentes simulados (`saida/lab/tests/sonda.mjs` e `sonda2.mjs`); contraste nas imagens.
- **Não avaliado:** campos reais do Mercado Pago; cobrança real; `/api/me`, que entrega a chave ao dono; o clique de Assinar que abre o formulário (a chamada de `ckAbre` não veio). Não há imagem do cancelamento nem do erro de cartão no modo escuro.

## 3. Por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Privacidade do cartão | 9 | Servidor só lê token e aparelho; token não é gravado | medido |
| Valor, plano e acesso | 9 | Valor do servidor, conferido na resposta | medido |
| Cobrança dupla | 4 | Duas abas: ok. Falha em P1 e P2 | medido |
| Só o dono / desligado | 8 | Servidor devolve 403 aos demais; `/api/me` não veio | medido em parte |
| Cancelamento | 8 | Própria conta, confirmação, falha não vira sucesso | medido |
| Mensagens | 6 | Recusa ótima; há texto técnico e data desatualizada | medido |
| Visual e identidade | 8 | Resumo do plano e botão claros | observado |
| Estratégia | 9 | Tira a exigência de conta no Mercado Pago e mantém a alternativa | opinião |

## 4. Pontos fortes
- O pedido é anotado antes da cobrança, com índice único no banco: duas abas criam uma só assinatura.
- O aviso do Mercado Pago encontra a dona pela referência, mesmo com a resposta perdida.
- O cancelamento também alcança a renovação agendada do fundador e não toca e-mail parecido.
- A tela de recusa diz o que houve e oferece saída.

## 5. Problemas, por gravidade
**P1 · Grave · `subscribe.js`, caminho sem cartão (medido).** Depois de "incerto", o servidor segura outro cartão, mas não o caminho pelo Mercado Pago, cujo link continua logo abaixo do aviso. Na sonda: a 1ª assinatura ficou autorizada, o site abriu o segundo checkout e, concluído ele, as duas ficaram autorizadas ao mesmo tempo. A primeira só é cancelada depois, e nada no código devolve o que ela já tiver cobrado.

**P2 · Grave · `subscribe.js` (medido).** Cartão aprovado, mas a leitura seguinte no Mercado Pago falha: o banco fica "pending" e o pedido é fechado como "aprovado". Se a pessoa tentar antes do aviso do Mercado Pago, o site cria outra assinatura e cancela a primeira como "checkout não pago", sem avisar o dono. É raro, mas envolve dinheiro.

**P3 · Médio · `subscribe.js`, segunda conferência (medido).** Se o banco falha ali, a tela recebe "falha interna: db GET subscriptions?email=eq...". O pedido fica aberto e a tentativa seguinte ouve "já existe um pagamento em andamento", embora nada tenha sido enviado.

**P4 · Médio · `termos.html`, item 7 (observado).** Diz que as tentativas guardam um código embaralhado do e-mail. Mas `cartao_pedidos` guarda o e-mail aberto, e os avisos de recusa também, sem prazo de descarte.

**P5 · Médio · tela de cancelamento (medido em parte).** O servidor devolve a data atualizada e a tela a ignora. Na sonda: 05/01 na data antiga, 04/02 na correta.

**P6 · Médio · busca após 15 minutos (observado).** A proteção depende de a busca por e-mail achar a assinatura. O simulador ignora os filtros dessa busca, então o teste não prova que ela funciona no Mercado Pago real.

**P7 · Menor.**
- Assinatura pausada: o servidor cancela, mas o botão só aparece para "authorized".
- 40 tentativas no site em uma hora bloqueiam todos, e um inocente lê "muitas tentativas seguidas" (medido).
- Modo escuro: texto de exemplo do cartão com contraste 3,26:1 e borda quase invisível. Os campos são simulados: conferir no real.
- "Falta só o cartão" aparece acima de um pedido de e-mail e CPF.

## 6. Correções exigidas
1. Com pedido de cartão aberto, resolver ou segurar também o caminho pelo Mercado Pago; no "incerto", esconder o link.
2. Antes de criar ou cancelar, consultar a situação real da assinatura "pending" anterior. Se autorizada, sincronizar e não criar outra.
3. Na falha antes do envio, fechar o pedido e mostrar mensagem em português, sem texto técnico.
4. Corrigir o item 7 dos termos e definir prazo de descarte.
5. Usar na tela a data devolvida pelo cancelamento.
6. Incluir testes de P1, P2 e P3.

Antes de abrir a todos: validar a busca com a API real, rever o botão para pausadas e fotografar os campos reais nos dois modos.

## 7. O que faria ser memorável
A aprovação poderia ser um momento da marca: o ingresso carimbado, a data da renovação e o primeiro filme a um toque. Depende do André.

## 8. Contaminação recebida
Vieram no contexto: falas curtas do André, uma delas supondo que a falta de conta no Mercado Pago impedia o pagamento; memória com preferências, inclusive autorização para publicar após testes; e instruções do repositório. Nenhum defeito desta entrega foi informado. Nada disso serviu de prova.
