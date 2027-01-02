# Roteiro do teste com cartão real
1. Uma pessoa por vez, em janela anônima, com um e-mail diferente para cada plano (quem acabou de assinar fica logado).
2. Mensal: assinar, mandar print do resultado e esperar. Em erro ou demora, não tentar de novo.
3. Conferir: uma assinatura só, uma cobrança só, valor certo, acesso liberado, evento `cartao_assinatura` com "busca achou".
4. Só depois do aviso do dono: cancelar em Meu Perfil e conferir "cancelled" no Mercado Pago. O dono devolve o valor pelo Painel.
5. Repetir com o Anual, em outra janela anônima e com outro e-mail.
6. No fim, desligar o link (apagar `TESTE.hash` em `functions/_cartao.js` ou `CARTAO_TESTE_HASH=off`).
