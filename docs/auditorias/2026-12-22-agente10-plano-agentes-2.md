# Parecer do Agente 10 · plano-agentes-b

## 1. Resultado: APROVADO COM RESSALVAS
P11 e P15 podem ir ao André depois da correção C1. As demais vencem antes da etapa que afetam. Não reprovei: nenhum item do pedido falta e toda etapa tem critério escrito. A Etapa 5, porém, não fecha como está.

## 2. Aberto e medido
- **Lidos inteiros:** PEDIDO, 2 critérios e 8 arquivos de `material/`. Os 10 SHA-256 batem.
- **Medido:** as 8 fichas têm os 6 campos (comunicação é comum, §4); os documentos citados constam em `medicoes.md` ou no LEIA-PRIMEIRO.
- **Não verificado:** testes do site, fichas técnicas e tokens (só comparei com `medicoes.md`); conteúdo dos documentos citados; histórico do vídeo 6 (§8).

## 3. Por dimensão
| Dimensão | Nota | Evidência | Base |
|---|---|---|---|
| Atende ao pedido | 8 | Itens 1, 2, 3, 5 e 8 atendidos; 4, 6, 7 e 9 parciais | verificado |
| Verdade | 7 | Números batem com `medicoes.md`; custos e promessas do §0, não | verificado |
| Coerência | 7 | Hierarquia igual nos documentos; 04 e 08 se sobrepõem | verificado |
| Executável | 6 | Etapa 5 sem tarefas para a skill; paralelo choca com `conferir` | verificado |
| Justificativa | 8 | Motivo por agente (§3); falta o da ordem da Etapa 2 | opinião |
| Riscos | 7 | Francos, sem contaminação do teste nem duração | verificado |
| Leitura | 8 | §0 decide rápido; o resto é denso | opinião |

## 4. Pontos fortes
- Não declara nenhum dos oito implementado.
- O teste decide o formato, não a existência do agente: responde ao receio central do pedido.
- 01 e 05 ficam como skill com motivo; 02/03, 06/07 e 08/04 ficam separados.
- Admite que permissão é instrução (§4) e que o teste mostra só tendência (§6).

## 5. Problemas, por gravidade
**Altos**
- **A1 · Metade do 04 sem teste** (§6 e §7). A skill exige duas tarefas, com estado separado do subagente. A tabela separa isso no 06; no 04 lista duas, sem dizer de qual metade.
- **A2 · Custo subestimado** (§0). Etapa 3 diz quatro tarefas; o §6 soma seis (05: 2; 06: 2 roteiros e 2 montagens). Etapa 5 diz duas; pela regra seriam quatro.
- **A3 · Paralelo choca com a conferência** (§8 × STATUS, "Isolamento"). `conferir` anula o parecer se o repositório mudar na auditoria: 03 ou 07 no mesmo clone derruba o 10. Duas branches não cabem na mesma pasta de trabalho, e `git status` não diz quem mudou o quê.

**Médios**
- **M1 · Vídeo 7 disputado.** A Etapa 0 usa "o próximo vídeo que ficar pronto"; 05 e 06 têm o 7 fixo na Etapa 3. Ou ele espera, contra a prioridade 1 do ROADMAP, ou sai antes e o teste perde o material. A tarefa 2 do 03 (/historias) também não tem reserva se P15 for sim.
- **M2 · Nota sem piso** (folha de comparação). Um 4,0 contra 3,4 "vence": dois trabalhos fracos aprovam o agente.
- **M3 · Estados além da prova** (STATUS). "Disponível" pede conversa nova; o arquivo diz que falta esse teste, mas marca 09 e 10 "Testado". No 10, o uso exclusivo da caixa "não foi conferido".
- **M4 · 01 e 05 não alcançam "Aprovado operacionalmente"** (§7): pede ganho sobre a conversa principal, que é quem executa a skill.
- **M5 · Teste cego frágil.** O subagente pode ler a versão congelada e recebe mensagens do André (STATUS, "Limites"). Não está nos riscos.
- **M6 · Promessas absolutas** (§0). "Nenhum vídeo sai sem controle": o portão pode ser ignorado (STATUS). "Sem perder decisão": nada é automático (LEIA-PRIMEIRO).

**Baixos**
- **B1** 04 e 08 medem o mesmo resultado. Sem isso, o subagente do 04 só pesquisa; vale perguntar se é necessário (opinião).
- **B2** O modelo financeiro (Etapa 4) antecipa a pendência P12, que manda esperar as metas.
- **B3** Sem duração por etapa nem consumo total.

## 6. Correções exigidas
- **C1 · antes de ir ao André:** custos (A2) e promessas (M6).
- **C2 · antes de fechar a Etapa 0:** anotar o que falta provar em 09 e 10 (M3).
- **C3 · antes da Etapa 2:** clone próprio para quem altera o repositório (A3); versão congelada fora do alcance do subagente (M5); nota mínima, sugiro 7 (M2); tarefa reserva do 03 (M1).
- **C4 · antes da Etapa 3:** trocar "vídeo 7/8" por "próximo vídeo sem roteiro" (M1).
- **C5 · antes da Etapa 5:** duas tarefas por metade do 04; um dono da medição (A1, B1).
- **C6 · antes do primeiro OK operacional:** critério de ganho para skills (M4).

## 7. O que faria ser memorável
Um pedido real atravessando os agentes em uma página, com tempo e consumo, e uma meta por agente ("o 07 achou X erros que sairiam no site"). Hoje o plano prova o processo e pouco o ganho para o público.

## 8. Contaminação recebida (desconsiderada)
- Mensagens do André: "perfeito", "deixaria o titulo original", "tudo certo", "1. de boa. 3. tranqiuilo. 3. mantem", "por enquanto nao" e o pedido dos agentes (igual ao de `criterios/`).
- Perfil e preferências salvas; instruções do repositório e de conectores.
- No material: resultados anteriores do 10 sobre o vídeo 6. Nenhum parecer sobre este plano.
