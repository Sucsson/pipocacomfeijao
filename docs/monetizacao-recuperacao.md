> **SUPERADO em 20/12/2026:** o crédito de recuperação sai junto com a Maratona da conta grátis e vira um e-mail com mais uma história revelada (ver `docs/historias.md` › Bônus do Anual e recuperação).

Pipoca com Feijão — Especificação de monetização e recuperação de conversão

1. Objetivo estratégico

Ajustar a lógica de aquisição, conversão e recuperação de usuários do Pipoca com Feijão, utilizando a jornada dos três ingressos como mecanismo de entrada e demonstração de valor da plataforma.

A estratégia deve preservar a percepção de valor da assinatura Premium, evitando oferecer benefícios gratuitos recorrentes que reduzam o incentivo à contratação.

A proposta trabalha com dois momentos distintos:

* Aquisição e conversão inicial: a jornada dos três ingressos desperta o interesse do usuário pela experiência completa do PCF.
* Recuperação de conversão: usuários que completaram a jornada, mas não assinaram, recebem posteriormente um incentivo pontual para retornar à plataforma.

2. A jornada dos três ingressos

A jornada de escolha dos três ingressos é um mecanismo de aquisição e conversão do funil. Não deve ser tratada como um produto independente ou como uma funcionalidade comercial recorrente.

Seu objetivo é fazer o usuário experimentar a proposta de curadoria do Pipoca com Feijão, despertar sua curiosidade cinematográfica e gerar desejo de explorar o acervo completo.

Durante essa jornada:

1. O usuário conhece a proposta da plataforma.
2. Escolhe e resgata três ingressos, conforme a experiência já definida no funil.
3. Suas escolhas são utilizadas para identificar suas preferências cinematográficas.
4. Essas informações alimentam seu Perfil Cinematográfico.
5. Ao concluir a jornada, é apresentada a possibilidade de assinar o Premium para acessar a experiência completa.

Importante: a maratona não deve ser apresentada como um benefício permanente ou um produto independente da assinatura. É o mecanismo de experiência e conversão utilizado para conduzir o usuário até a proposta Premium.

3. Perfil Cinematográfico

As escolhas realizadas durante a jornada dos três ingressos devem alimentar automaticamente o Perfil Cinematográfico do usuário.

Esse perfil deve armazenar informações sobre suas preferências, afinidades e interesses cinematográficos, permitindo personalizar futuras recomendações.

O perfil também será utilizado como base para o sorteio personalizado oferecido na campanha de recuperação.

É importante preservar essas informações mesmo quando o usuário não conclui a assinatura.

4. Estratégia de recuperação de conversão

Não oferecer créditos gratuitos recorrentes para usuários da conta gratuita.

Em vez disso, implementar uma campanha automatizada de recuperação para usuários que:

* Concluíram integralmente a jornada dos três ingressos.
* Informaram seus dados e possuem cadastro na plataforma.
* Não contrataram a assinatura Premium.
* Permaneceram cinco dias sem conversão.

4.1. Momento do disparo

O email deve ser enviado após cinco dias completos da conclusão da jornada, desde que não tenha ocorrido uma assinatura nesse intervalo.

Situação	Ação
Usuário concluiu a jornada	Inicia contagem de cinco dias
Assinou antes do quinto dia	Retirado automaticamente da régua
Completou cinco dias sem assinar	Recebe email promocional
Assinou depois do recebimento	Não recebe novos emails dessa campanha
Já recebeu o bônus anteriormente	Não recebe novamente

4.2. Benefício promocional

O usuário elegível recebe um bônus pontual de:

1 crédito para realizar um sorteio personalizado de filme.

O sorteio deve utilizar as informações do Perfil Cinematográfico, construído a partir dos três filmes escolhidos durante a jornada.

O objetivo é oferecer uma nova experiência personalizada, demonstrando a capacidade de curadoria e recomendação do Pipoca com Feijão.

Regras do benefício:

* Apenas um crédito promocional por usuário.
* Concessão automática após o disparo da campanha.
* Crédito válido por sete dias após o recebimento.
* Não acumulável.
* Não recorrente.
* Não convertível em dinheiro.
* Não disponível para compra na conta gratuita.
* Não concedido novamente a quem já recebeu esse benefício.

O crédito deve ser identificado internamente como promocional, permitindo diferenciá-lo dos créditos normais da assinatura.

5. Comunicação por email

O email deve ter uma abordagem pessoal, convidativa e alinhada à identidade visual e verbal do Pipoca com Feijão.

Não utilizar um personagem, mascote ou personalidade fictícia como remetente ou interlocutor. A comunicação deve ser feita em nome da própria plataforma.

Assunto: Você ganhou um presente do Pipoca com Feijão 🍿

Corpo do email:

Tem uma surpresa esperando por você!

Lembra dos três filmes que você escolheu durante sua jornada no Pipoca com Feijão?

Com base nas suas escolhas, preparamos uma recomendação personalizada para o seu gosto cinematográfico.

Você ganhou 1 crédito para sortear um filme que combina com você!

Volte à plataforma, utilize seu bônus e descubra qual será sua próxima surpresa cinematográfica.

E se quiser ir além, no Premium você tem acesso ao nosso acervo completo e a muito mais possibilidades de descobrir filmes fora da caixa.

Seu próximo filme pode estar a um sorteio de distância.

Equipe Pipoca com Feijão 🍿

5.1. Botão do email

O botão deve direcionar o usuário diretamente para a experiência de utilização do crédito, com autenticação quando necessária.

Sugestão de texto:

RESGATAR MEU CRÉDITO

6. Diferenciação entre conta gratuita e Premium

A conta gratuita não deve oferecer créditos mensais, compra avulsa de créditos ou acesso recorrente às funcionalidades Premium.

O único benefício promocional gratuito adicional será o crédito pontual da campanha de recuperação, destinado exclusivamente aos usuários elegíveis.

A estrutura comercial deve preservar a seguinte divisão:

Funcionalidade	Conta gratuita	Premium
Jornada inicial dos três ingressos	Sim	Sim
Construção do Perfil Cinematográfico	Sim	Sim
Visualização do Perfil Cinematográfico	Sim	Sim
Sorteio personalizado	Somente com bônus promocional elegível	Conforme créditos disponíveis
Chat com IA	Não	Sim
Acesso ao acervo	Não	Sim
Exploração de filmes e categorias	Não	Sim
Acesso à experiência completa de curadoria	Não	Sim
Compra de créditos	Não	Sim

A conta gratuita deve funcionar como porta de entrada e demonstração de valor, enquanto a assinatura Premium oferece a experiência completa de descoberta cinematográfica.

7. Diretrizes técnicas de implementação

Implementar os seguintes controles:

1. Registrar a data e hora de conclusão da jornada dos três ingressos.
2. Registrar o status de assinatura do usuário.
3. Criar uma rotina que identifique usuários que completaram cinco dias sem conversão.
4. Antes do envio, verificar novamente se o usuário continua sem assinatura.
5. Garantir que o bônus seja concedido apenas uma vez por usuário.
6. Registrar a data de concessão e expiração do crédito promocional.
7. Permitir que o usuário utilize o crédito dentro do prazo de sete dias.
8. Impedir a utilização após a expiração.
9. Garantir que a campanha não seja disparada novamente para usuários que já receberam o bônus.
10. Registrar eventos de envio, abertura, utilização do crédito e conversão em assinatura, respeitando as permissões de comunicação e privacidade aplicáveis.

A concessão do crédito e o registro de seu consumo devem ser transacionais, evitando duplicidade em caso de reprocessamento de eventos ou falhas no disparo.

8. Indicadores para avaliar os resultados

Acompanhar:

* Quantidade de usuários que concluem a jornada dos três ingressos.
* Taxa de conversão em assinatura durante os primeiros cinco dias.
* Quantidade de emails enviados na campanha de recuperação.
* Taxa de abertura dos emails.
* Taxa de utilização do crédito promocional.
* Conversão em assinatura após o recebimento do bônus.
* Conversão total da jornada, incluindo a recuperação.
* Custo dos créditos promocionais concedidos.
* Receita gerada pelas assinaturas recuperadas.

Se possível, manter um grupo de controle de usuários elegíveis que não recebe o bônus, para avaliar se o incentivo realmente aumenta a conversão.

9. Princípio estratégico que deve orientar a implementação

A lógica comercial deve respeitar esta sequência:

A jornada dos três ingressos desperta o desejo.

A assinatura Premium entrega acesso ao universo completo do Pipoca com Feijão.

O crédito promocional recupera usuários que demonstraram interesse, mas não converteram.

Não transformar o crédito promocional em um benefício gratuito mensal ou permanente.

A intenção é preservar o valor percebido da assinatura e utilizar a personalização como instrumento adicional de conversão, sem enfraquecer a oferta principal.

10. Escopo da implementação

Implementar essa lógica de monetização e recuperação preservando a identidade visual, os cards, a página inicial e os demais elementos já definidos para o Pipoca com Feijão.

Não redesenhar a plataforma nem alterar funcionalidades que não estejam diretamente relacionadas às mudanças descritas neste documento.

Antes de implementar, verificar a estrutura atual do sistema de créditos, do Perfil Cinematográfico, do funil dos três ingressos e da integração de emails, reaproveitando os componentes existentes sempre que possível.

Não criar personagens, mascotes ou funcionalidades de interação associadas a um personagem chamado Feijão. Pipoca com Feijão é o nome da marca.

O objetivo é ajustar a estratégia comercial e a automação de conversão, não reconstruir a plataforma.