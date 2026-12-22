# Pipoca com Feijão · instruções do repositório
Comece por `docs/LEIA-PRIMEIRO.md`. Agentes: `docs/AGENTES-STATUS.md` diz o que existe de fato e como acionar.

## Carregar os agentes (toda conversa nova que vá usar o 09 ou o 10)
1. `add_repo` com `access: push`; clonar em `/home/claude/pipocacomfeijao` (caminho exato).
2. `register_repo_root` (sucsson / pipocacomfeijao). É esse registro que carrega `.claude/agents/`, uma vez por conversa e com atraso.
3. Provar com um acionamento real, pelo nome do tipo. "Not found" = não carregou: siga outro trabalho e tente de novo; não troque por um agente genérico nem diga que o Crítico avaliou.
Mudou o arquivo de um agente? Não vale na mesma resposta: recarrega na mensagem seguinte ou em conversa nova; acione de novo para provar. Não pôr `hooks` no arquivo do agente: com hook, o 10 deixou de carregar.

## Versão final de vídeo
Nenhum arquivo é "final" sem `python3 tools/agentes/pacote_critico.py portao --arquivo X.mp4` responder LIBERADO. Vale para o arquivo exato: qualquer nova exportação, até para tirar um traço, precisa de parecer novo. Bloqueado = escreva "sem parecer do Agente 10".
