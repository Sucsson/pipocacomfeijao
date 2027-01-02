# Parecer do Agente 10 · cartao-site-3

## 1. Resultado
**APROVADO COM RESSALVAS**, só para esta etapa: cartão visível apenas ao dono e cancelamento para todos. **Não vale para abrir o cartão ao público**: os itens 1 a 3 impedem isso.

## 2. O que foi aberto e medido
- **Medido:** hashes conferem. O teste da entrega passou inteiro (Mercado Pago simulado; troquei os módulos ausentes por substitutos vazios). Rodei cenários extras, medi contraste nas imagens e renderizei o formulário escuro com iframes reais.
- **Observado:** todo o código, SQL, termos e as 6 imagens.
- **Não avaliado:** formulário e respostas reais do Mercado Pago; `/api/me` (entrega a chave ao dono e não está no pacote nem na lista de ausentes); cabeçalhos de segurança do site, que podem bloquear o script do Mercado Pago; cancelamento real.

## 3. Por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Dados do cartão | 9 | Servidor só recebe o token; CPF e nome não entram no pedido | Observado e medido |
| Valor, plano e acesso | 9 | Definidos e reconferidos no servidor | Medido |
| Cobrança dupla | 7 | Duas abas de cartão: uma assinatura. Cartão + Mercado Pago: falha | Medido |
| Só o dono vê | 8 | Servidor recusa os demais (403); `/api/me` não visto | Medido, parcial |
| Cancelamento | 8 | Própria conta, confirmação, prazo mantido; falta conferir o resultado | Medido |
| Mensagens | 8 | Separa recusa, erro e incerteza; há exceções | Observado |
| Visual e celular | 7 | Claro e hierárquico; risco no modo escuro | Medido e opinião |
| Estratégia e experiência | 8 | Tira a exigência de conta no Mercado Pago e mantém a alternativa | Opinião |

## 4. Pontos fortes
- O pedido é anotado antes da cobrança, com trava no banco. A resposta perdida é tratada com honestidade: "ainda não sabemos".
- Recusa do cartão (n2) diz o que houve e dá duas saídas.
- O cancelamento não faz chantagem, informa os 7 dias, alcança a renovação agendada e não atinge e-mail parecido.

## 5. Problemas, por gravidade
**Antes de abrir ao público**
1. **Alta · `subscribe.js` 59–62 e 124–131: corrida entre cartão e Mercado Pago (medido).** Uma aba abre o Mercado Pago enquanto a outra conclui o cartão. A assinatura paga é sobrescrita por uma "pendente", sem acesso. Nova tentativa abriu outro checkout. Pagando o link, ficaram **duas autorizadas** até chegar o aviso da primeira. O aviso não desfaz cobrança já feita.
2. **Alta, condicional · `janela.html`, `.ckf iframe`: cartão ilegível no modo escuro.** Com iframe sem esquema de cor próprio, o navegador pinta fundo branco e o texto claro some (`escuro-iframe-atual.png`). Com `color-scheme: light`, resolve (`escuro-iframe-corrigido.png`). Não sei se a página do Mercado Pago declara o esquema.
3. **Média · `_cartao.js` 54–59: resposta perdida depende da busca por e-mail (medido).** Se a busca não achar a assinatura e o aviso não chegar em 15 minutos, a nova tentativa cria a segunda. O teste da entrega não pega: a busca simulada ignora o filtro.

**Já vale para o público**

4. **Média · `cancelar.js` 10 e 31: não confere se cancelou (medido).** Se o Mercado Pago responder 200 sem mudar a situação, a tela diz "Assinatura cancelada" com ela autorizada. Não provei que isso ocorra de verdade, mas o critério diz "nunca".
5. **Média · Termos × retenção (medido).** Prometem guardar a tentativa com e-mail "por até 90 dias". Pedidos `aberto` e avisos de recusa, com e-mail, não são apagados. A limpeza só roda quando alguém tenta pagar.
6. **Baixa · n6:** atrás de "Assinatura cancelada" continua "Assinatura ativa! O acervo completo já está liberado". A imagem também não mostra até quando vai o acesso.
7. **Baixa · n4 e n6:** janela de cancelar clara sobre o site escuro; legível (14,9:1), mas destoa.

**Menores, no cartão**

8. Visitante recebe **dois** e-mails "Sua assinatura está ativa" (medido); pelo código, o segundo link invalida o primeiro.
9. `tela.js` 80–81: queda de internet ao gerar o token vira "O Mercado Pago não aceitou os dados do cartão".
10. Bordas dos campos quase somem (1,2:1 no escuro; 1,3:1 no claro).

## 6. Correções exigidas
**Nesta publicação, de preferência no mesmo envio:** só responder `ok` depois de reler a assinatura e confirmar `cancelled` (4); alinhar limpeza e Termos (5); apagar o aviso antigo ao cancelar (6).

**Antes de mudar para "todos":**
- Os dois caminhos usam a mesma trava, e "pendente" nunca sobrescreve "autorizada" (1).
- `color-scheme: light` nos iframes e foto do formulário real nos dois modos (2).
- Procurar também pela referência do pedido e testar com busca vazia (3).
- No teste com cartão real, conferir: validação dos campos, identificação do aparelho, 1ª cobrança, busca por e-mail, recusa e cancelamento.
- Itens 8 e 9.

## 7. O que faria ser memorável
Terminar o pagamento já com o primeiro filme revelado, como ingresso destacado, em vez de uma faixa de texto. Gosto: **depende do André**.

## 8. Contaminação recebida
- Mensagens do André no contexto: hipótese de que faltar conta no Mercado Pago impediria o pagamento, o que "n deveria" ocorrer.
- Memória e preferências dele, incluindo autorização geral para publicar PRs testados.
- O sufixo "-3" sugere rodadas anteriores; não as procurei.

Nada disso serviu de prova.
