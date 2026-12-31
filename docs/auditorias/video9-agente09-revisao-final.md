# Vídeo 9 · parecer sonoro final do Agente 09 · 31/12/2026

**Veredito sonoro: APROVADO COM RESSALVAS (uma, opcional). Nenhuma impeditiva em aberto.**

Arquivo medido: `/home/claude/v9/revisao09/video-9.mp4`
sha256: `c73887e6b0890300a50635dafbbac19609a3d5dbc4f099bfd5bb3d895dcf9b71`

Vale só para este arquivo. É parecer sonoro: a aprovação do vídeo é do Agente 10. Eu medi e li o código; não ouvi.

## Impeditivas do parecer anterior (medidas no MP4)
| Trecho | Antes | Agora | Situação |
|---|---|---|---|
| 2:58,4 até o fim | som estranho a −17,5 dBFS, cortado seco | desce sem interrupção até −73 dBFS | resolvida |
| 2:42,2–2:42,7 | mínimo de −58 dBFS | −24 a −27 dBFS | resolvida |
| 2:32,2–2:33,8 | trilha até −73; mix até −56 na pausa | trilha entre −30 e −42; pausa entre −28 e −32 | resolvida |
| 1:32,2–1:32,7 | mínimo de −58 dBFS | −25 a −31 dBFS | resolvida |

Régua de vácuo no MP4: nenhum, em cinco alinhamentos diferentes da janela.

## Medições gerais
| Item | Medido |
|---|---|
| Loudness | −14,1 LUFS |
| True peak | −1,9 dBTP |
| Formato | AAC estéreo 48 kHz, 198 kbps |
| Voz sobre trilha, 1–4 kHz | mediana 18,7 dB; 3 de 657 janelas abaixo de 10, a pior com 9,7 |
| Voz sobre trilha, acima de 200 Hz | mediana 14,5 dB; pior 5,6 (0:31,0, por causa de um golpe já fora da fala) |
| Sincronia com as faixas | 3 ms |

## Opcionais
- **Atendidas:** pausas de 0:07, 2:14 e 2:39 (2,4 a 3 dB mais baixas acima de 200 Hz); 1:50,7–1:52,0 (trilha agora entre −36 e −44 dBFS, antes até −67); exportação.
- **"Tava certa" (2:44):** retoque aplicado; o trecho saiu da lista das dez piores janelas.
- **"Antes de você" (0:31):** correção do parecer anterior. A janela de 1 s dava 5,5 dB (agora 5,6) porque incluía o golpe que entra depois da fala, em 0:31,4. Sobre as palavras, a voz fica de 15 a 21 dB acima da trilha (acima de 200 Hz). Não há problema ali.
- **Fecho:** da frase da mãe para o convite, a trilha sobe 1,4 dB (acima de 200 Hz). É pouco, não clareia: a parte em 1–4 kHz fica igual (−18,5 e −18,8 dB).

## Ressalva (não impede)
**2:56–2:58, acorde final.** Ficou menos brilhante (1–4 kHz caiu 2,4 dB), mas o nível total quase não mudou: −19,7 dBFS, antes −19,5. Segue 8,8 dB acima da trilha do convite. Baixar a força das notas na partitura rende pouco, porque a mixagem renivela o bloco do fecho inteiro. Se incomodar o André, aplicar −3 dB em `mix9.py`, de 2:55,8 ao fim, no mesmo laço dos outros retoques.

## Depende da escuta do André
- Se o acorde final continua o clima da frase da mãe.
- Se o trecho de 1:50, agora com um fundo grave, ainda dá o frio de "ele manda matar".
