# Parecer do Agente 10 · cartao-link-1

## 1. Resultado
**INSUFICIENTE PARA AVALIAÇÃO.** O servidor faz o que promete na simulação. A ligação entre a tela e o servidor, que é o centro desta entrega, não está no pacote, e o trecho de tela recebido não funcionaria com o convidado.

**O que falta, exatamente:**
- `ckPagar` atual, com o código indo no corpo do pedido.
- O trecho do `app.js` que chama `/api/config?teste=…` e preenche `CARTAO`.
- Um teste com código válido, do link até a assinatura aprovada.

## 2. Aberto e medido
**Aberto:** os 8 arquivos de `material/`, o pedido e os critérios. Os 10 itens do manifesto conferem.

**Medido na caixa:**
- Testes do pacote: todos os que rodei passaram. Usei substitutos para os módulos ausentes. Retirei as 4 verificações que dependem de SQL, HTML, `app.js` e termos. A da conferência do cartão passou com webhook substituto, portanto não prova nada.
- Teste próprio, com o hash trocado por um código conhecido:

| Cenário | Resposta |
|---|---|
| `/api/config` sem código ou com código errado | `null` |
| `/api/config` com código certo | chave pública |
| Pagamento com código certo | 200, aprovada |
| Mesma pessoa repete | 409 |
| 2ª e 3ª pessoas, mesmo código | 200, aprovadas |
| Código vencido | 403 |
| Corpo como está em `tela.js`, sem código | **403** |

**Não avaliado:** formulário real do Mercado Pago, cobrança real, aparência no celular e nos modos claro e escuro, banco real, webhook, `/api/me`, e se o código do link publicado corresponde ao hash.

## 3. Dimensões
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Liberação no servidor | 9 | código certo, errado e vencido | medido |
| Ligação tela–servidor | sem nota | envio do código ausente em `tela.js` | observado |
| Dados do cartão | 9 | só o token chega; formato conferido | medido/observado |
| Cobrança dupla | 8 | duas abas e resposta perdida, simuladas | medido |
| Alcance do link | 6 | várias pessoas com o mesmo código | medido |
| Cancelamento | 9 | só confirma após reler no Mercado Pago | medido |
| Experiência do convidado | 5 | nada indica teste; abre no Anual | observado |
| Estratégia | 8 | testar com outra pessoa faz sentido | opinião |

## 4. Pontos fortes
- O repositório guarda só o hash do código, e o link vence sozinho em 08/01/2027.
- A permissão é conferida de novo no pagamento: ver o formulário não basta.
- O convidado assina com o próprio e-mail.
- Valor, limite de tentativas e proteção contra duplicidade continuam valendo com o link.

## 5. Problemas, por gravidade
1. **Essencial · `tela.js`, `ckPagar`.** O corpo leva `token` e `device`, mas não o código. Nessa versão, o convidado preenche o cartão e recebe "não está disponível agora". O pedido diz que a versão atual envia o código; não pude confirmar.
2. **Alta · `cartao-no-site.test.mjs`.** Não há teste do caminho feliz do link: só a função isolada e o código errado. O defeito do item 1 passaria com "todos ok".
3. **Média · `_cartao.js`, `TESTE`.** O link não é de uma pessoa: quem o receber encaminhado pode assinar, até o prazo. O teto é o limite geral de 40 tentativas por hora no site.
4. **Média · desligamento.** `CARTAO_MODO` não desliga o link, e esvaziar `MP_PUBLIC_KEY` também não (medido), pois vale a chave fixa no código. É preciso editar e publicar.
5. **Média · tela do convidado.** A janela abre com o Anual marcado (R$ 119,90; o botão mostra o valor). No trecho recebido, nada avisa que é teste com cobrança real.
6. **Média · critérios.** A folha diz "só o dono vê" e pede teste "feito pelo dono". A entrega usa um convidado, e a folha precisa registrar isso.
7. **Baixa · teste "sem chave pública".** A condição `|| K.PUBLIC_KEY` faz passar sempre, agora que há chave fixa.

**Risco a confirmar no teste real:** após 15 minutos sem achar a assinatura na busca por e-mail, o site libera nova tentativa. O simulador ignora o filtro dessa busca.

## 6. Correções exigidas
Para reavaliar:
1. Enviar o `ckPagar` atual e o carregamento do `/api/config`.
2. Incluir teste com código válido: configuração, pagamento e acesso, com e sem login.

Antes de mandar o link:
3. Limitar o código a uma assinatura ou a um e-mail, ou o dono aceitar por escrito esse alcance.
4. Criar um desligamento por variável.
5. Abrir no Mensal com o link, ou avisar o valor ao convidado.
6. Registrar nos critérios quem faz o teste.

## 7. O que tornaria memorável
Uma faixa discreta, "Sessão de teste: a cobrança é real", com o valor e como cancelar ou pedir o dinheiro de volta. E um roteiro curto: assinar, ver o acesso, conferir a cobrança, cancelar e confirmar.

## 8. Contaminação recebida
Vieram no contexto, e não foram usados como prova:
- Mensagens do André: que não consegue testar na própria conta porque usa o cartão dele e costuma dar erro; a dúvida se não ter conta no Mercado Pago impediria o pagamento; "vamos fazer assim"; pedidos de passo a passo; e a chave pública (também no material).
- Instruções do repositório, memória e preferências dele, inclusive autorização para publicar mudanças testadas.
