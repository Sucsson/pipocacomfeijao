# Estado real dos agentes
Atualizado em 22/12/2026. Só o Diretor-Geral altera este arquivo, e só com prova.

## Os cinco estados
Cada agente tem **um** estado: o mais alto que a **versão atual** do arquivo provou. Mudou o arquivo, volta para Configurado.
1. **Planejado**: existe no organograma e no plano. Quem faz o trabalho é a conversa principal.
2. **Configurado**: o arquivo do subagente está em `.claude/agents/`, na `main`; ou a skill está salva na conta do André.
3. **Disponível**: uma conversa nova reconheceu o subagente pelo nome, ou usou a skill sozinha.
4. **Testado**: fez tarefa real com as permissões previstas funcionando. Para os subagentes 02 a 08, inclui passar no teste comparado; para as skills, duas tarefas auditadas sem reprovação. Nas combinações (04 e 06), skill e subagente têm estados separados e o agente vale o menor (`PLANO-AGENTES.md` §6).
5. **Aprovado operacionalmente**: três entregas reais seguindo o fluxo inteiro, com ganho sobre a conversa principal, e OK do André.

**Ressalva sobre 09 e 10:** estão como Testado porque fizeram tarefa real, mas falta a prova de carregamento numa conversa nova com tentativas e tempo anotados, e o uso exclusivo da caixa pelo 10 só passou a ser registrado em 22/12. As duas coisas fecham na Etapa 0.

**Planejado não é abandonado:** os agentes 01 a 08 são o próximo ciclo de trabalho.

| Agente | Estado | Formato planejado | Etapa do plano |
|---|---|---|---|
| 01 Estratégia e Direção-Geral | Planejado | Skill | 1 |
| 02 Produto e UX | Planejado | Subagente | 4 |
| 03 Engenharia e Tecnologia | Planejado | Subagente | 2 |
| 04 Marketing e Growth | Planejado | Combinação | 5 |
| 05 Direção Criativa e Design | Planejado | Skill | 3 |
| 06 Audiovisual e Narrativa | Planejado (skill de vídeo: Configurada, ainda sem as duas auditorias do §6; subagente de roteiro: Planejado) | Combinação | 3 |
| 07 Curadoria e Pesquisa | Planejado | Subagente | 2 |
| 08 BI, Finanças e Qualidade | Planejado | Subagente | 4 |

| Agente | Estado | O que falta para subir |
|---|---|---|
| **09 Direção de Áudio** | **Testado** | Fluxo completo em 3 vídeos, com o controle final do mix |
| **10 Crítico Independente** | **Testado** (21/12, 22h36, auditoria da capa do vídeo 6) | Fluxo completo em 3 vídeos, a começar pelo MP4 do vídeo 6 |

## Permissões e acionamento
| | 09 | 10 |
|---|---|---|
| Arquivo | `agente-09-diretor-de-audio.md` | `agente-10-critico-independente.md` |
| Ferramentas | Read, Write, Edit, Bash, busca e páginas web | Read, Bash, busca e páginas web; sem Write/Edit |
| Leitura | tudo | só o pacote, **por instrução** |
| Gravação | tudo; por instrução, não mexe no que não foi pedido | só `saida/` do pacote quando usa a caixa; usar a caixa é **instrução**, conferida depois |
| Aciona outros agentes | não | não |
| Quem aciona | conversa principal | conversa principal, só com o caminho do pacote |

## Por que não carregavam
Na conversa das 21h04, `agente-10-critico-independente` deu "not found". O repositório tinha sido anexado só para leitura e clonado em outra pasta, sem registro. O carregamento é feito pelo ambiente **uma vez por conversa**, depois de anexar com escrita, clonar em `/home/claude/pipocacomfeijao` e chamar `register_repo_root`; chega com atraso.

| Teste (21/12) | Resultado |
|---|---|
| Acionar o 10 sem registro | not found |
| Logo após o registro | not found |
| Cópia na pasta da sessão e na pasta do usuário, segundos depois | not found |
| Cerca de 30 min depois do registro | **09 e 10 disponíveis** e executados em instâncias separadas |
| Agentes-sonda novos em 3 pastas, esperas de 30 s a 3 min | nunca apareceram |
| Registrar de novo; sair e voltar à pasta | não recarrega |
| Editar o arquivo do 10 e acionar na mesma resposta | rodou a definição **antiga** |
| Mensagens seguintes do André (22h19 e 22h35) | o ambiente recarregou as definições nas duas vezes |
| Agente 09 acionado pelo nome em 22/12, 1h40, na mesma conversa | reconhecido na primeira tentativa. Falta anotar tentativas e tempo numa conversa **nova** |

O registro é a causa mais provável, não a única possível: entre a falha e o sucesso também havia cópias em outras pastas, e o atraso exato não foi medido (houve uma pausa de 30 min no meio). A conversa nova de teste confirma ou derruba isso.

## Isolamento do Agente 10
| Teste | Resultado |
|---|---|
| Versão anterior, sem Write/Edit, gravando pelo terminal | **gravou**: a proteção antiga não existia de fato |
| Caixa: alterar, apagar ou mover o material; gravar em `/etc`; desfazer a proteção | tudo negado |
| Caixa até 23h05: ver repositório e outros pacotes | **vazava**: o caminho direto dava vazio, mas uma busca geral no disco (`find / -execdir`) lia arquivos de fora; gravar, não. Descoberto porque o próprio Crítico relatou ter visto nomes de outros pacotes nas capas |
| Caixa atual (raiz própria), mesma prova de 9 pontos | nenhum nome nem conteúdo de fora; material protegido; sem rede; ferramentas funcionando |
| Bloqueio automático (hook no arquivo do agente) | **abandonado**: com ele, o Agente 10 sumiu da lista na recarga das 22h19, enquanto o 09 continuou. O arquivo era válido. Sem o hook, ele voltou na recarga das 22h35: causa confirmada na prática |
| Definição atual, acionada só com o caminho do pacote (capa do vídeo 6) | seguiu o protocolo, declarou a contaminação e deu APROVADO COM RESSALVAS; material e repositório intactos. Não há registro dos comandos dele, então o uso exclusivo da caixa **não foi conferido** |
| Registro de comandos da caixa (22/12) | cada comando fica anotado fora do pacote; apagar o registro de dentro da caixa não funcionou; `conferir` avisa quando não houve nenhum uso. Não prova que ele não tenha usado o terminal fora da caixa |
| `conferir` com o repositório alterado durante a auditoria | acusa e anula |
| Montador recebendo parecer ou critério com histórico | recusou |
| Material adulterado depois de montado | `conferir` acusou |
| Portão com a v9, sem parecer | BLOQUEADO |

## Ensaio com o vídeo 6 (só as partes que estão no repositório)
09 e 10 acionados juntos às 21h55, trabalhando ao mesmo tempo. O 10 levou 80 s; o 09, 167 s. Material intacto e repositório sem alteração. O 10 rodou com a definição antiga e as instruções novas dentro do pacote: ficou no pacote por instrução, não por bloqueio. Por isso é ensaio, não auditoria oficial.
- Agente 10: **INSUFICIENTE PARA AVALIAÇÃO** do vídeo (`auditorias/2026-12-21-agente10-video6-partes.md`).
- Comparação com os pareceres anteriores: `auditorias/2026-12-21-video6-comparacao.md`.

## Limites técnicos
- Subagente recebe cópia de mensagens do André e das preferências salvas. Não há como bloquear daqui; o Crítico declara e desconsidera. Mais limpo: conversa nova com pedido neutro.
- Mesmo fabricante e mesma família de modelo do executor; nenhum agente ouve.
- Sem memória entre acionamentos; só agem quando acionados; gastam o limite do plano.
- O portão é um comando, não uma trava: quem publica sem rodá-lo passa por cima. O MP4 final não fica no Git, então cada auditoria precisa do arquivo.
- O caminho `/home/claude/pipocacomfeijao` está fixo nas instruções do Agente 10.
