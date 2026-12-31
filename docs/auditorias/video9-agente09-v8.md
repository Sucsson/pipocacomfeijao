# Vídeo 9 · versão com a abertura mais tarde (2:51) · parecer sonoro do Agente 09 · 31/12/2026

**Veredito sonoro: APROVADO. Nenhuma palavra cortada; nada a corrigir.**

Arquivo medido: `/home/claude/v9/revisao09/video-9.mp4`
sha256: `35169ec3ac0390a45ca5f710470c7b05a5277435860ebc9ba15012ffb5937fd6`

Vale só para este arquivo; substitui o parecer v8. A aprovação do vídeo é do Agente 10. Eu medi e li o código; não ouvi.

## 1. "Janela" e a abertura
| Ponto | Versão anterior | Agora |
|---|---|---|
| Voz no "-la" final (0:13,41 a 0:13,47) | −28 a −31 dBFS | −25 a −28 dBFS |
| Trilha no mesmo ponto | −29 a −32 dBFS | −34 a −37 dBFS |
| Voz sobre trilha ali | perto de 0 dB | cerca de 6 a 12 dB |
| Entrada da abertura | 0:13,58, logo após a palavra | 0:13,83; a voz já caiu a −61 dBFS em 0:13,56 |
| Primeiro ataque forte da abertura | 0:13,65 | 0:13,88 |

- No "-la" (0:13,36 a 0:13,48), a voz fica 15 dB acima da trilha em 1–4 kHz e 11 dB acima de 200 Hz. A sílaba agora se destaca.
- Entre a palavra e a abertura, a trilha segura o ambiente entre −19 e −31 dBFS: não há buraco.
- Na saída, a música desce até −49 dBFS por cerca de 0,1 s, em 0:16,7, e "Você entra numa sala" começa inteiro em 0:16,8.

## 2. Voz × gravações originais, vídeo inteiro
Mesmo método do v8, sem transcrição: forma da onda e nível a cada 0,01 s, na voz da mixagem e na voz tirada do MP4. O corte antigo, simulado, voltou a ser acusado.
- Toda a fala está no vídeo, começos e fins de frase incluídos.
- Só faltam os 14 sopros retirados e o trecho de "Quer descobrir qual filme é esse?" em diante, trocado de propósito pela gravação nova.

## 3. Outras conferências (no MP4)
| Item | Medido |
|---|---|
| Vácuo (abaixo de −45 dBFS por mais de 0,4 s) | nenhum, em cinco alinhamentos |
| Loudness / true peak | −14,1 LUFS / −1,8 dBTP |
| Formato | AAC, 198 kbps |
| Voz sobre trilha, 1–4 kHz | mediana 18,8 dB; 3 de 658 janelas abaixo de 10, a pior com 8,1 (2:26,0) |
| Voz sobre trilha, acima de 200 Hz | mediana 14,4 dB |
| Respirações isoladas e estalos nos cortes | nenhum |
| Último segundo | desce sem interrupção até −63 dBFS |

O `palavras-no-tempo-do-video.json` agora bate com o MP4.

## 4. Depende da escuta do André
- Se a espera de 0,3 s entre "janela" e a abertura tem o peso certo.
