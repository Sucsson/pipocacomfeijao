# Funções e skills audiovisuais (método da casa)

Revisado em 20/12/2026. Custos fixos e únicos: ElevenLabs Starter, plano do Claude e ChatGPT Go. Nenhuma ferramenta paga nova; tudo o mais tem de ser gratuito (ver `docs/DECISOES.md`). **Os créditos do ElevenLabs são só para a narração.**

**Ler primeiro `padrao-de-qualidade.md`.**

**Atualizado em 21/12/2026:** a hierarquia geral está em `docs/AGENT_PROTOCOL.md`. O som passou para o **Agente 09** (`AUDIO_DIRECTION_GUIDELINES.md`) e o crítico é o **Agente 10** (`docs/INDEPENDENT_CRITIC_PROTOCOL.md`). As funções abaixo continuam valendo para o resto.

Três funções dividem o trabalho:
- **Diretor criativo** (Claude na conversa): ponto de vista, viradas, tom; escreve o briefing (`briefing-modelo.md`).
- **Diretor técnico** (Claude na conversa): escolhe a técnica de cada cena; anima, monta, mixa, exporta.
- **Crítico audiovisual** (subagente separado, que não viu o vídeo ser feito): aplica `checklist-qualidade.md` e pode reprovar. O André só assiste a uma versão que o crítico aprovou.

Fluxo: pauta → briefing aprovado → narração e imagens → montagem e trilhas → crítico → André → entrega.

---

## 1. Roteiro e ponto de vista (criativo)
- O ponto de vista é o que faz o vídeo: a ideia pode ser esperada, a forma de contar gera a curiosidade.
- Gancho conversa com o espectador e cria curiosidade nos 3 primeiros segundos.
- Molde do vídeo 1: algo familiar → a curiosidade → o filme do acervo que nasceu disso.
- Várias histórias por vídeo; reaproveitar os encaixes dos vídeos anteriores.
- Narração a 3 palavras por segundo; fatos checados com fonte.
- Erros frequentes: gravar antes de fechar a narrativa; frase de efeito que soa "coach"; autopromoção solta.

## 2. Edição e cinematografia (criativo)
- Cada cena acompanha a frase narrada; nada repetido; nada que some e volta.
- Ritmo: trocar de plano a cada frase ou meia frase; segurar só onde há revelação.
- Toda imagem parada ganha movimento de câmera (`ken_burns` da biblioteca).
- Erros frequentes: imagem genérica; etiqueta que repete a narração.

## 3. Motion design e animação (técnico)
- **Primeiro a ideia, depois o desenho:** nunca ilustrar literalmente a frase nem repetir valores falados. Metáfora, ponto de vista subjetivo ou referência da história; design no nível da capa, com identidade de época por história. Ver a regra em `docs/videos-instagram.md`.
- Animação explicativa sempre que houver pergunta, linha do tempo, valor ou contagem.
- Duas ferramentas: o compositor Python (`tools/videos/lib`) para cenas simples e o **Remotion** (`tools/videos/remotion`) para animações ricas: molas (`spring`), curvas (`Easing`), contagem, camadas com profundidade, partículas.
- Princípios: entrar com mola ou curva, nunca "aparecer"; algo sempre se mexendo (partículas, zoom lento, brilho); um foco por vez; conteúdo acima da faixa da legenda (y < 1250).
- Checklist rápido: tem fundo? tem movimento contínuo? cabe sem cortar nas bordas, inclusive girado ou ampliado?

## 4. Som e mixagem (técnico)
- **Agente 09 dirige e mede; a conversa principal executa a mixagem; o 09 confere** (ver `AUDIO_DIRECTION_GUIDELINES.md`). Medir com `tools/videos/lib/medir_mix.py`.
- Trilhas: primeiro o **banco de trilhas** (`banco-trilhas.md`), depois **síntese própria** (scripts `opcoes*.py`) ou a **Meta Sound Collection** (`tools/videos/assets/musicas/`). Eleven Music só com OK explícito do André, porque gasta os créditos da narração (cerca de 150 por opção de 20 s).
- Sempre 3 opções por virada para o André escolher; descrever o som (gênero, instrumentos, andamento, energia), nunca a cena.
- Dinâmica, nunca vácuo: a trilha baixa sob a voz, cresce nas pausas e viradas e troca por fusão; mapa de intensidade por vídeo (onde sobe, onde desce). Corte seco só como acento.
- Efeitos por função, da biblioteca `pcf_som.py` (mesmo tique para toda contagem, mesmo carimbo, mesmo baque para elementos equivalentes); sem som em etiqueta.
- Mixagem com abaixamento sob a voz; −14 LUFS, pico −1,5 dB (`Mix.salvar`).

## 5. Cor e composição (técnico)
- Paleta: fundo escuro, dourado, amarelo, vermelho, preto e branco.
- Trechos de origens diferentes passam pela mesma `grade_cor` para parecerem do mesmo filme.
- Tela cheia por padrão; moldura só se distorcer. Marca no topo sempre; etiquetas com respiro.

## 6. Imagem e vídeo com IA (técnico)
- Ilustrações no ChatGPT Go com `modelo-imagem-chatgpt.md` (sem nomes reais, sem personagens de estúdio, sem texto).
- Vídeo com IA pelo conector do ElevenLabs (Kling, Veo, Seedance): fora, salvo OK explícito do André com a estimativa de créditos na mão.
- Kling grátis (66 créditos/dia) continua como opção manual do André.

## 7. Produção e entregas (técnico)
- Nomes: `video-N-tema-vX.mp4`, `capa-video-N.png`; scripts em `tools/videos/videoN/`; mídia em `/home/claude/videoN/`.
- Exportar com `pcf_render.exportar` (1080×1920, 30 fps, H.264 crf 23 teto 12M, AAC 192k).
- Cada versão: arquivo na conversa + página "Vídeos prontos" (substitui a anterior, com capa e "Baixar capa").
- Fechamento: `videos-instagram.md`, `STATUS.md`, Painel; meta de versões até a aprovação: no máximo 5.

## 8. Controle de qualidade (crítico)
- Roda como subagente (Agente 10) com as entradas da lista única em `docs/INDEPENDENT_CRITIC_PROTOCOL.md` §2.
- Usa `pcf_render.folha_contato` e `medir_audio`; entrega veredito + falhas com tempo + conserto em uma linha.
- O diretor técnico corrige e chama o crítico de novo até aprovar.
