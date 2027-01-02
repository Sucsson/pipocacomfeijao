# Parecer · cartao-link-2

## 1. Resultado: APROVADO COM RESSALVAS
Serve para o teste acompanhado com uma pessoa. **Não vale como aprovação para abrir a todos**: isso depende do teste com cartão real.

## 2. O que foi aberto e medido
- **Aberto:** os 11 arquivos, que conferem com o manifesto.
- **Medido:** os testes do pacote em Node, até antes do bloco "tela": todos passaram. Mais 6 cenários meus (E1 a E6) e contraste na imagem. Mercado Pago e banco são simulados; criei substitutos mínimos para os módulos ausentes (webhook, créditos, analítica e outros).
- **Não avaliado:** formulário real do Mercado Pago, cobrança, estorno, webhook real, etapa21.sql aplicada no banco, `index.html`, `app.js` completo, tela de cancelamento, `claimPurchase`, e-mails. A imagem mostra só o estado inicial: não vi recusa, erro, espera nem sucesso.

## 3. Por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Dados do cartão | 9 | Ao servidor só chegam token e código do aparelho; token não é gravado | Medido e observado no código |
| Valor e plano | 9 | Valor vem do servidor; Anual pelo link dá 403; valor divergente é desfeito | Medido |
| Cobrança dupla (mesmo e-mail) | 8,5 | Duas abas: uma assinatura; resposta perdida: não duplica | Medido, simulado |
| Link: prazo e desligamento | 9 | Vence em 08/01/2027; `off` e `desligado` funcionam | Medido |
| Link: uma só assinatura | 6 | Vale no caminho normal; falha em E1, E2, E3 e E6 | Medido |
| Cancelamento | 8,5 | Exige login e confirmação; só confirma após reler no Mercado Pago | Medido |
| Mensagens | 7 | Claras, mas a da devolução promete algo que o código não faz | Observado |
| Experiência da convidada | 6,5 | Link vencido ou usado não avisa nada | Observado no código |
| Legibilidade | 8 | Textos de 5,6:1 a 14,4:1; exemplo do e-mail no escuro 3,26:1 | Medido |
| Identidade | 8 | Coerente nos dois modos | Opinião; depende do André |

## 4. Pontos fortes
- O pedido é anotado antes de chamar o Mercado Pago, com índice único no banco.
- Na dúvida, o site não cria outra assinatura nem afirma que nada foi cobrado.
- O servidor confere o link de novo na hora de pagar; não confia na tela.
- O aviso diz que a cobrança é real.

## 5. Problemas, por gravidade
**Médios**
1. **O link pode render mais de uma assinatura.** `testeValido` (`_cartao.js`, linhas 17 a 22) só conta pedidos já `aprovado`, sem reservar a vez.
   - **E1:** a resposta se perde e a convidada tenta de novo. Ela recebe o acesso, mas `jaTem` (`subscribe.js`, linha 58) não fecha o pedido. O link segue vivo e uma segunda pessoa assinou.
   - **E2:** duas pessoas ao mesmo tempo: as duas aprovadas.
   - **E3:** pedido da primeira sem resposta: outra pessoa assinou.
   - **E6:** falha ao gravar `aprovado` é ignorada (linha 150): link vivo.
   - **Consequência:** fura o critério, mas exige que outra pessoa tenha o link e pague os próprios R$ 14,90. Não cobra a mesma pessoa duas vezes. Por isso não reprovo.
2. **"Depois você cancela em Meu Perfil, e o valor é devolvido"** (`t.png`). `cancelar.js` não devolve dinheiro. A frase sugere devolução automática ao cancelar.
3. **O teste pode terminar sem provar a cobrança.** Assinatura autorizada não é o mesmo que cobrança feita; o próprio código guarda dados "para conferir a 1ª cobrança". Nada orienta a convidada a esperar antes de cancelar.

**Leves**

4. **Link vencido, usado ou não conferido:** `/api/config` devolve vazio e a tela abre o caminho comum, com o **Anual marcado** (`tela.js`, linhas 117 e 118), sem explicar.
5. **Assinatura do próprio dono gasta o link** (E4): a consulta conta qualquer pedido aprovado desde 01/01, 22h.
6. Exemplo do campo de e-mail no escuro: 3,26:1, abaixo de 4,5:1.
7. Apagar a variável `CARTAO_TESTE_HASH` não desliga o link: volta o hash do código (E5). Só `off` desliga.

## 6. Correções exigidas
**Antes de mandar o link**
- Trocar a frase por algo como: "Depois do teste, cancele em Meu Perfil. A devolução dos R$ 14,90 é feita por nós." O André confirma que fará o estorno.
- Combinar o roteiro: pagar, conferir a cobrança no Mercado Pago, só então cancelar e estornar.
- Mandar a uma única pessoa e pôr `CARTAO_TESTE_HASH=off` assim que ela terminar.

**Antes de reutilizar o link ou abrir a todos**
- Fechar o pedido em `jaTem`; marcar no pedido que veio do link e reservar o uso de forma única no banco.
- Avisar "este link já foi usado ou venceu".
- Corrigir o contraste e mostrar imagens de recusa, espera e sucesso.

## 7. O que faria a entrega ser memorável
É segura, mas ainda é um formulário comum. Uma recepção com os passos da convidada (pagar, entrar, cancelar) daria confiança e um teste mais útil.

## 8. Contaminação recebida
Vieram no contexto, sem uso no veredito:
- falas do André: a falta de conta no Mercado Pago poderia ser a causa de um problema e não deveria impedir; ele não consegue testar na própria conta porque o cartão costuma dar erro;
- uma chave do Mercado Pago, igual à chave pública que está em `_cartao.js`;
- memória e preferências dele; instruções do repositório.
